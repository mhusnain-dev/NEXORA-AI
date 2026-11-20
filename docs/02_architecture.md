# 02. Architecture

## Layers

| Layer | Parts | Job |
|---|---|---|
| 1. Data | Binance service, CoinMarketCap service, browser service (Playwright: TradingView, Coinglass), database, cache | Fetch and store data. TradingView is the analytical source of truth for indicator values, states and chart levels (Q-10); code calculates risk/sizing maths from the values it reads. No independent indicator engine as a replacement. |
| 2. Gates | Coin Hunter, News Watch-Dog | Decide whether a coin and the market may be considered at all. |
| 3. Method workers | 12 spot skills, 4 futures skills | Each checks one method and returns a Vote. |
| 4. Support workers | Market Context, Liquidity, Exchange Listing, Risk and Sizing, Loss Guard, Validator, Notifier | Shared services. |
| 5. Orchestrator | one | Scan, dispatch, count votes, confirm or reject, caution mode. |
| 6. Signal engine | one | Build the signal, track its life, hand it to delivery. |
| 7. Delivery | Web app, Telegram | Real-time signals and alerts. |

Workers are AI agents, each with one skill and a small set of code tools. The AI interprets TradingView information and applies the skill's documented rules in plain English; code performs the risk/sizing maths on the values read from TradingView and never silently substitutes an independently calculated indicator value (Q-10; see `AGENTS.md` and `specs/constitution.md`).

## The scan (every 15 minutes, just after the 15-minute UTC candle close)

The trigger is the close of the **15-minute UTC candle** (00, 15, 30 and 45 minutes past the hour),
approved under Q-28 on 2026-11-19. "Just after" means that close boundary itself: no fixed delay and
no other trigger timeframe is specified or invented. All values are evaluated "as of" that close
(NR-01). [SY-09, NR-01, AT-40]

1. List all Binance USDT pairs.
2. **Coin hunting** (rules in the study book, chapter 4). Slow fields (rank, supply, followers) are cached and refreshed daily.
3. **Shortlist**: keep the pairs where a method could apply. The exact shortlist mechanism is OPEN pending the Phase 0 feasibility work (Q-10). Do not silently substitute an independently calculated indicator value for a TradingView reading.
4. **Finalists only** go to Playwright (TradingView technical summary, Coinglass heatmaps). Browser work is slow and must never run for every pair.
5. Relevant method workers vote.
6. The orchestrator applies the confirmation rule.
7. The signal engine builds the signal and the notifier delivers it.

The News Watch-Dog runs separately and continuously.

## Confirmation rule (D06, D07, D08)

A signal is released only if all of these pass:

1. Gate 1: the coin passes coin hunting.
2. Gate 2: no Level 2 alert on the coin and no Level 3 alert on the market.
3. Votes, for the same pair, same market and same direction:
   - scalp (spot): at least 3 valid votes among the scalp-style voters;
   - swing (spot): both swing votes (`method-swing-fear-greed`, `method-swing-order-block`);
   - futures: at least 3 of the 4 futures skills (APPROVED, Q-09).
4. A valid vote: every condition passed, no relaxed threshold, still true at release time.
5. Each vote carries proof (the numbers behind each condition).
6. The orchestrator re-calculates the key numbers. A failed check removes the vote.
7. Scalp votes and swing votes are never mixed (APPROVED, Q-09).

Style of each voter: scalp = price-action, hidden-bullish, vi-smoothed-ha, sentiment, gains, engulfing-candle, support-rsi, consolidation, order-block-trades (the last four are PROPOSED as scalp, see open items). Swing = swing-fear-greed, swing-order-block. Blind trade does not vote.

Some methods cannot be true together (for example RSI near 30 versus RSI crossing 55). Signals may be rare. The Validator counts how often the rule is met. The rule is never loosened without the owner's approval.

## Orchestrator duties

1. Run the scan on schedule.
2. Send each coin only to workers that can apply.
3. Collect votes. Reject incomplete, late or code-check-failed votes.
4. Apply gates and the confirmation rule.
5. Handle a failed or slow worker: retry once, then continue without it and record the failure.
6. Control caution mode and tell every worker.
7. Remove duplicate signals, rank confirmed ones.
8. Log every decision with its reason.
9. Manage the LLM call budget (queue, cache, batch headlines).
10. Never create a vote itself and never relax a rule.
11. For every published signal, emit one separate structured trading recommendation that answers
    WHAT to trade, WHERE to trade, AT WHAT PRICE to enter and WHERE to take at least three profits.
    It is validated against `schemas/trading_recommendation.schema.json` (rule CF-11) and keeps
    `no_auto_execution: true`; prices are copied from validated signals, never invented. This duty is
    an owner decision recorded in Q-31 part B (2026-11-19). It is separate from the plain-English
    decision log of duty 8, which keeps no schema (Q-31 part A).

## Signal life

States: candidate, voting, confirmed, published, active, watching_dca, closed, withdrawn, expired, blocked_by_news. A signal closes by a take profit, the stop, expiry, withdrawal (a vote stopped being true before entry) or a news block. Every outcome is recorded for the Validator.

Entries 2 and 3 are `watch` entries. When price arrives, the Loss Guard re-runs the DCA checks and sends "buy now" or "skip".

## Prices

Spot (D11, D12, D13):

- E1 = the method's trigger price. E2 = DCA-1 level (a 4H support that passes the 7-point check). E3 = DCA-2 level (a 1D support that passes the 6-point check).
- Sizes: 30%, 30%, 40% of planned capital, shown as percentages only.
- Take profits for each entry: scalp entry x 1.01, x 1.02, x 1.03. Swing entry x 1.08, x 1.09, x 1.10.

Futures (D17, D18, D19). Values marked PROPOSED are parameters:

- Stop-loss on every signal, beyond the nearest resistance or support zone plus a buffer of 0.5 x ATR (APPROVED, NR-23 / Q-01 group 5).
- Risk 1% default (never above 5%). Signals show percentages only — no dollar account value is used (Q-18). Leverage derived from size and stop, cap 5x (never above 20x). Isolated margin.
- Exact liquidation price from official Binance maintenance-margin tier data (FU-10, APPROVED), read by Playwright/official docs (default) or the read-only Binance API key as an alternative method inside the same rule; when that source is unavailable, the price is UNVERIFIED and not shown and the signal uses the PROPOSED 2x-stop estimate with a flag (no threshold relaxed). CoinGlass heatmap is separate market-wide context (NR-13); CoinMarketCap has no liquidation field. No maximum stop-distance cap: NR-23 `stop_max_pct` was removed — the book's 5% is risk per trade (FU-02).
- Up to 3 entries sized 50%, 30%, 20% (PROPOSED, reviewed and accepted as a parameter under Q-29). Entry 1 is the trigger. Entries 2 and 3 are the next zones before the stop — in futures these are price zones, not the spot DCA support levels, even though the glossary uses E2/E3 for both. Risk is calculated as if all three fill.
- Take profits for each entry: 1R, 2R, 3R (R is that entry's distance to the stop). Close 40%, 30%, 30% (PROPOSED, reviewed under Q-29).
- After TP1 move the stop to break-even. No extra buying on a losing futures trade.
- Expiry: 2 candles of the trigger timeframe, or price runs past entry 1 by more than half the stop distance before filling (PROPOSED, reviewed under Q-29).

## News Watch-Dog (D15)

- Runs continuously. Checks the TradingView crypto news pages (Markets, News, Crypto, top providers) every 5 minutes (interval APPROVED, Q-26).
- The AI classifies each new headline using `schemas/news_alert.schema.json`.

| Level | Example | Action |
|---|---|---|
| 1 Watch | Normal news worth knowing | Show in the app. Note to workers. |
| 2 Warning | Bad news about one coin (hack, delisting notice, lawsuit) | Alert the owner. Block the coin's new signals. Mark its open signals. |
| 3 Danger | Serious market-wide news | Alert at once. Orchestrator tells every worker to be careful. Pause all new signals. |

- Level 3 stays until the owner clears it. Level 2 ends when the owner clears it or after 6 hours with no new related headline (NR-26 APPROVED).
- Every alert shows the headline and link. The system never presents a news level as a fact about the market.

## Loss Guard (D16)

Follows open signals and, through the read-only Binance key, the owner's real fills.

| Situation | Action |
|---|---|
| Spot, down 1% | Course has no action. Re-check the setup and the news. Send a "watch" message. |
| Spot, down 3% | Run the DCA checks. Send "buy now" or "skip". |
| After a DCA buy | Show the new average price and new take profits. |
| After DCA-2 is used | Remind to hold until recovery (COURSE). Keep watching the news. |
| Futures, stop hit | Close at the planned loss. Wait before another signal on that coin. |
| Futures, after TP1 | Move the stop to break-even. |

No step promises to turn a loss into a profit. The Loss Guard also shows how much money is already in the coin.

## Session and access problems (D14)

If TradingView or Coinglass cannot be read (session expired, verification asked, page blocked):

- Web app: pop-up with a sound. Telegram: the same alert.
- Do not substitute a locally calculated rating for the TradingView reading. The Binance-based fallback (AT-13) is flagged, not implemented (Q-10 / C-13).
- Workers that need the Coinglass heatmaps (Sentiment, Liquidity) stop voting until it works.
- Fail closed.

## LLM use (D03)

- OpenAI-style client, base URL and key from environment variables.
- Model self-test at first start and then daily: list the models the key can use, test each candidate for plain chat, tool calling and image input, and store the result. Choose models per role from the result. Use a vision model only if the heatmaps cannot be read from page data.
- The free rate limit is reported as about 30 to 40 requests per minute and differs by source. Read the real limit from the owner's account. Queue calls, cache, batch headlines, use the AI for finalist coins only.
- If a model fails, try the next. If none works, release no signals.

## Web app

Pages: Live signals, Signal detail (proof per vote), News alerts and caution level, Open signals (Loss Guard), Performance (Validator), Settings and health (key status, sessions, manual pause). Login required. Real-time updates by server-sent events (SSE; chosen over websocket under Q-21). Pop-up with sound for session problems and for Level 3 alerts (the Level 3 pop-up is APPROVED under Q-24, behind a named configurable flag).

## Telegram

Messages: new signal, DCA result, news alert, withdrawn signal, session expired, system error. The bot must be an admin of the channel. The bot token and channel id are secrets.
