---
name: method-swing-order-block
description: Run swing Method 2 on a coin that passed coin hunting — require a valid 1M Insider Trend (Bullish or Middle permits, Bearish blocks) and the mandatory Fear & Greed reading, then buy 30% at the high of an order block zone touched on the 1D, 1W or 1M chart, with DCA at 30% and 40% of the rest. Use for spot swing order-block entries after both gates pass. Do not use for scalp votes, futures shorts, price-action or Fear & Greed swing entries, or when the Insider Trend reading is missing; the Insider Trend is a filter only and never creates an entry by itself.
---

# Method: swing order block

## Source and status
- Source: study book chapter 6 "Method 2: Order block" and the swing rules above it, copied verbatim in `references/study_book_swing_order_block.md`; order-block drawing from study book 1.2; Insider Trend from study book 2.2; Fear & Greed from study book 3.5. Numeric definitions: `docs/04` NR-12, NR-18, NR-01, NR-16, NR-20. Rule IDs: `docs/11` SO-01, IT-01, FG-01, CH-06, PR-05, PR-07, PR-08. Behaviour: `docs/03` section C.
- Status:
  - SO-01 (order block on 1D, 1W or 1M with price touching the zone): COURSE (book 6 Method 2). NR-12 APPROVED as drafted (owner Q-01 group 3).
  - Coin Hunting + Insider Trend on 1M + Fear & Greed are all MANDATORY for swing trades: APPROVED owner decision (Q-02 follow-up and OI-08 part; C-17). The book's Method 2 lists only Coin Hunting and an order block; the owner's decision overrides that omission. Insider Trend Bullish (price >= M1) or Middle (M2 <= price < M1, transitional — caution) permits; Bearish (price < M2) blocks and points to a futures short. A reading must exist; it is a filter only, never an entry.
  - Fear & Greed numeric trigger: the only approved swing F&G triggers are NR-20 (<= 19 first buy, <= 9 DCA, from Method 1). Applied here as the mandatory swing F&G condition per the owner's swing-wide decision. The book gives no separate F&G threshold for Method 2 — do not invent one.
  - Entry at the order-block zone high: COURSE, NR-16 APPROVED. Sizes 30% of capital, then 30% and 40% of the rest: COURSE (book 6, PR-05).
  - Take profits 8%, 9%, 10%: APPROVED (PR-07). No stop: COURSE (book 6 and 5.3). DCA is the response to a falling price.
  - DCA entries E2/E3: RESOLVED (Q-16, 2026-11-19) — condition-based watch entries with no fixed price. E2 = "price falls"; E3 = "a second order block". Report the conditions; emit no price until each becomes true. This refines D11's "watch prices" so no price is invented.
  - Extraction of TradingView / CoinMarketCap readings: OPEN — not implemented pending Phase 0 (Q-10). TradingView is the analytical source of truth.
- All approved numeric defaults live in the shared configuration file, never inline (`docs/04` rule 2).

## Data required
- Closed UTC candles for the coin/USDT pair on the chosen 1D, 1W or 1M timeframe, as of the scan candle close [NR-01].
- Coin Hunting result: rank, followers, total supply, circulating supply, max supply, Binance listing [NR-18, CH-01–CH-05].
- Insider Trend on the 1M chart: latest 18 candles, S, R, M1 = (S + R) / 2, M2 = (S + M1) / 2 and the current price; a reading must exist [IT-01].
- CoinMarketCap Fear & Greed Index value with its read time [NR-20, FG-01].
- Order block: last bearish candle before an impulsive rise of at least 3 x ATR(14) within 5 candles; zone = that candle's high to low; valid for 30 candles; invalid after a candle closes below the zone low; touch = a later candle's low reaches the zone high. ATR(14) is Wilder (NR-03). [NR-12]
- Chart zones and levels come from TradingView through Playwright; the extraction method is OPEN pending Phase 0 (Q-10). Do not substitute an independently calculated value or invent a state.

## Steps
1. Confirm Coin Hunting passed (Gate 1). If it failed or its data is stale, return `none` with no vote. [SO-01, CH-06, NR-18]
2. Read Insider Trend on 1M from the latest 18 candles: S = lowest low, R = highest high, M1 = (S + R) / 2, M2 = (S + M1) / 2. If fewer than 18 candles exist or the reading cannot be read, fail closed — no vote. [IT-01, NR-01]
3. Classify the zone: Bullish if price >= M1; Middle if M2 <= price < M1 (transitional — caution); Bearish if price < M2. Permit the swing buy only in Bullish or Middle. Bearish blocks it and points to a futures short, which this skill does not create. The Insider Trend is a filter only. [IT-01, SO-01]
4. Read Fear & Greed; it is a separate mandatory condition. Proceed with the first buy only while the index is <= 19. No Method-2-specific F&G number is specified — do not invent one. [SO-01, NR-20, FG-01]
5. Identify a bullish order block on 1D, 1W or 1M using NR-12 and mark its zone high and zone low. Discard a zone that is older than 30 candles or already invalidated by a candle closing below its low. [SO-01, NR-12, NR-03]
6. Require price to touch the order block zone: a later candle's low reaches the zone high. If it has not touched, return `none`. [SO-01, NR-12]
7. Set entry to the zone high and size the first buy at 30% of capital. [SO-01, NR-16, PR-05]
8. Record the E2/E3 DCA conditions without prices (RESOLVED — Q-16): E2 = price falls, invest 30% of the rest; E3 = a second order block, invest 40% of the rest. Report these as `watch_conditions`; emit no watch-level price until each condition is true. [SO-01, NR-12, PR-05, Q-16]
9. Publish take profits at 8%, 9% and 10% from the entry price. There is no stop; DCA is the response to a falling price. [SO-01, PR-07, PR-08]
10. Emit a `buy` vote only if every condition is fully true and still true at release, with evidence attached; otherwise `none`. AI interpretation never overrides a failed code check. [CF-06, CF-07, NR-01]

## Output
- `schemas/vote.schema.json`: market `spot`, style `swing`, direction `long`, verdict `buy` or `none`, `entry` (order-block zone high), `rule_ids` (at least SO-01, IT-01, FG-01, NR-12, NR-20), and short plain-English `reasoning` naming the Insider Trend zone, the Fear & Greed value and the order-block zone.
- `evidence`: captured order-block candle and zone high/low with candle time, Insider Trend levels, Fear & Greed reading, and the extraction method used or the OPEN Phase 0 limitation (Q-10).
- `watch_levels`: E2 and E3 as conditions only (RESOLVED — Q-16: "price falls" and "second order block"); no fixed price is emitted until each condition is true.
- Take profits (8/9/10%) and the absence of a stop are added by `signal-engine-lifecycle` from the swing style, not by this worker.

## Safety
- Signals only: no order placement, wallet access, transfer or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, fewer than 18 monthly candles, a timed-out worker, a session problem, or no valid LLM model. [SY-03, CF-06]
- No relaxed threshold, no partial credit; a vote is valid only while every condition remains true at release. The orchestrator re-checks key numbers in code. [CF-06, CF-08]
- Never bypass a captcha or site verification; on a hurdle alarm the owner, stop using the site and fail closed. Respect <= 6 Playwright page loads per minute (rule SY-11, test AT-34).
- Never promise or imply profit; every signal carries the disclaimer. No secrets in the vote or logs. [SY-07]
- A Bearish Insider Trend blocks the spot buy. Pointing to a futures short is informational only — this worker never votes on futures.

## Schemas
- Input: `schemas/worker_task.schema.json`. Output: `schemas/vote.schema.json`.
- The signal built later validates against `schemas/signal.schema.json` (every entry has >= 3 take profits; swing needs no stop).

## OPEN items
- RESOLVED (Q-16): E2 = "price falls" and E3 = "second order block", reported as watch conditions with no fixed price until true. No prices are invented (D11 "watch prices" refined).
- OPEN — not implemented (Q-10; conflicts C-13–C-15): how TradingView and CoinMarketCap readings are extracted. Phase 0 feasibility is pending owner review. TradingView stays the analytical source of truth; no independent indicator engine, no arbitrary tolerance, no silent substitution.
- The book's Method 2 omits Fear & Greed (C-17); the owner made it mandatory for all swing trades. Only the established NR-20 trigger is used; no new threshold is invented.
