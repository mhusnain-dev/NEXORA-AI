# 11. Traceability matrix

Status: COURSE (study book), APPROVED (owner), PROPOSED (assistant, needs approval), OPEN (undecided). "Book" refers to `source/Crypto_Trading_Study_Book_V2.md`. Keep this table up to date. Every rule needs at least one test (see `docs/09_acceptance_tests.md`).

| Rule ID | Rule | Source | Status | Skill | Test |
|---|---|---|---|---|---|
| CH-01 | Rank within the top 500 | Book 4.1 | COURSE | gate-coin-hunting | AT-01 |
| CH-02 | More than 200k followers (CMC star count) | Book 4.1 | COURSE | gate-coin-hunting | AT-01 |
| CH-03 | Total supply in the millions up to 50 billion | Book 4.1 | COURSE | gate-coin-hunting | AT-01 |
| CH-04 | At least 70% circulating | Book 4.1 | COURSE | gate-coin-hunting | AT-01 |
| CH-05 | Max supply locked (finite max supply listed) | Book 4.1 | COURSE | gate-coin-hunting | AT-01 |
| CH-06 | Coin hunting applies in every method | Owner | APPROVED | orchestrator-scan-and-confirm | AT-02 |
| NW-01 | News Watch-Dog runs continuously with 3 levels; checks every 5 minutes | Owner (Q-26) | APPROVED | gate-news-watchdog | AT-09, AT-10 |
| NW-02 | Level 2 blocks the coin's new signals | Owner | APPROVED | gate-news-watchdog | AT-09 |
| NW-03 | Level 3 pauses all new signals until cleared | Owner | APPROVED (clear rule PROPOSED) | gate-news-watchdog | AT-10 |
| NW-04 | News alerts go to the app and Telegram | Owner | APPROVED | support-notifier | AT-10 |
| NW-05 | Session problems: pop-up with sound and Telegram | Owner | APPROVED | support-notifier | AT-12 |
| NW-06 | Level 3 alert also shows a pop-up with sound | Owner (Q-24) | APPROVED (named configurable flag) | support-notifier | AT-10 |
| NW-07 | On notifier delivery failure: retry once (`telegram_send_retries` = 1, NR-27), then send via Discord webhook as a secondary fallback; the Discord message states in plain English that Telegram delivery failed and that is why it appears there. Retry count is owner-specified (1), not invented; no URL/endpoint/field invented — Discord endpoint from official docs at implementation, secret name `DISCORD_WEBHOOK_URL` in docs/07 only. No change to the six event types or SY-07 disclaimer | Owner (Q-35 / OI-23) | APPROVED | support-notifier | AT-44 |
| CF-01 | Gate 1 coin hunting must pass | Owner | APPROVED | orchestrator-scan-and-confirm | AT-02 |
| CF-02 | Gate 2 news must pass | Owner | APPROVED | orchestrator-scan-and-confirm | AT-09 |
| CF-03 | Scalp signal needs at least 3 valid votes | Owner | APPROVED | orchestrator-scan-and-confirm | AT-02 |
| CF-04 | Swing signal needs the two swing votes | Owner | APPROVED | orchestrator-scan-and-confirm | AT-03 |
| CF-05 | Futures signal needs 3 of 4 futures skills | Assistant | APPROVED (Q-09) | orchestrator-scan-and-confirm | AT-04 |
| CF-06 | A valid vote is fully true and still true at release | Owner | APPROVED | orchestrator-scan-and-confirm | AT-05, AT-06 |
| CF-07 | Each vote carries proof | Owner | APPROVED | all method workers | AT-06 |
| CF-08 | Orchestrator re-checks key numbers with code | Assistant | APPROVED (Q-09) | orchestrator-scan-and-confirm | AT-08 |
| CF-09 | Scalp and swing votes are not mixed | Assistant | APPROVED (Q-09) | orchestrator-scan-and-confirm | AT-07 |
| CF-10 | Blind trade does not vote | Owner | APPROVED | method-blind-trade | AT-02 |
| CF-11 | Orchestrator emits a separate structured trading recommendation (WHAT / WHERE / AT WHAT PRICE / ≥3 TPs) from validated signals; `not_ready` with missing_fields when data is missing; `no_auto_execution: true`; confidence always `not_available`; decision log stays separate | Owner (Q-31 part B) | APPROVED | orchestrator-scan-and-confirm | AT-35 |
| PR-01 | E1 is the method's trigger price | Book / NR-16 | COURSE + PROPOSED | signal-engine-lifecycle | AT-14 |
| PR-02 | E2 is a 4H support passing the DCA-1 check | Book 5.4 | COURSE | method-price-action | AT-17 |
| PR-03 | E3 is a 1D support passing the DCA-2 check | Book 5.4 | COURSE | method-price-action | AT-17 |
| PR-04 | E2 and E3 are watch entries re-checked on arrival | Owner | APPROVED | support-loss-guard | AT-17 |
| PR-05 | Sizes 30%, 30%, 40% (percent only) | Book 5.3 | COURSE | support-risk-sizing | AT-14 |
| PR-06 | Scalp take profits 1, 2, 3% per entry | Owner | APPROVED | signal-engine-lifecycle | AT-14 |
| PR-07 | Swing take profits 8, 9, 10% per entry | Owner | APPROVED | signal-engine-lifecycle | AT-14 |
| PR-08 | Every entry has at least 3 take profits (spot and futures) | Owner | APPROVED | signal-engine-lifecycle | AT-14, AT-15 |
| PR-09 | Take profits from the weighted average after a DCA fill | Book 5.3 | COURSE (display PROPOSED) | support-loss-guard | AT-18 |
| PR-10 | Exchange list: Binance first, then Bybit, Bitget, OKX | Owner (D10, Q-23) | APPROVED | support-exchange-listing | AT-16 |
| PR-11 | Spot signal expiry 2 candles | Assistant / NR-17 | APPROVED (Q-22; already in Q-01 group 4) | signal-engine-lifecycle | AT-33 |
| LG-01 | Spot down 1%: re-check and "watch" message | Owner | APPROVED | support-loss-guard | AT-19 |
| LG-02 | Spot down 3%: DCA checks, "buy now" or "skip" | Book 5.3 / Owner | APPROVED | support-loss-guard | AT-19 |
| LG-03 | After DCA: new average and take profits | Owner | APPROVED | support-loss-guard | AT-18 |
| LG-04 | After DCA-2: hold until recovery, keep watching news | Book 5.3 / Owner | APPROVED | support-loss-guard | AT-19 |
| LG-05 | Futures stop hit: close, cooldown | Owner | APPROVED (cooldown PROPOSED) | support-loss-guard | AT-20 |
| LG-06 | Futures after TP1: stop to break-even | Owner | APPROVED | support-loss-guard | AT-21 |
| FU-01 | Stop-loss on every futures signal | Owner | APPROVED | support-risk-sizing | AT-15 |
| FU-02 | Risk 1% default, never above 5% | Owner / Book ch. 8 | APPROVED | support-risk-sizing | AT-15 |
| FU-03 | Leverage cap 5x, never above 20x | Owner / Book ch. 8 | APPROVED | support-risk-sizing | AT-15 |
| FU-04 | Liquidation at least 2x the stop distance, isolated margin | Assistant | PROPOSED | support-risk-sizing | AT-15 |
| FU-05 | Up to 3 futures entries sized 50/30/20 | Assistant | PROPOSED | support-risk-sizing | AT-15 |
| FU-06 | Futures take profits 1R, 2R, 3R, close 40/30/30 | Assistant | PROPOSED | signal-engine-lifecycle | AT-15 |
| FU-08 | No extra buying on a losing futures trade | Owner | APPROVED | support-loss-guard | AT-20 |
| FU-09 | Futures expiry | Assistant | PROPOSED (Q-29 accepted as parameter) | signal-engine-lifecycle | AT-33 |
| FU-10 | Exact futures liquidation price from official Binance maintenance-margin tier data, read by one of two alternative methods inside this rule: Playwright/official docs (default) or the read-only Binance API key. Modular source layer, evidence (including which method was used) and a per-scan cache keyed by `as_of`. Missing/stale/unreadable/ambiguous reading or a session hurdle => exact price UNVERIFIED and not shown, signal falls back to the PROPOSED FU-04 2x estimate with a flag (no threshold relaxed). Official endpoint and fields come from official docs into config during discovery — no invented formula, tier table, URL or data field; the API key is read-only, IP-restricted, env vars only, never logged. CoinGlass heatmap is a separate market-wide input under NR-13; CoinMarketCap has no liquidation field. | Owner (Q-17 part 3 / OI-14 part 3, source clarified 2026-11-19) | APPROVED | support-risk-sizing | AT-38 |
| FU-11 | Insider Trend full Bearish (price < M2) votes short; Bullish may vote long; "ST Bearish" ignored | Book ch. 8 | COURSE + APPROVED (Q-03/Q-04) | method-fut-insider-trend-bearish | AT-04 |
| FU-12 | Hidden bearish votes short; mirror votes long | Book ch. 8 / Owner | COURSE + APPROVED proposal | method-fut-hidden-bearish | AT-04 |
| FU-13 | RSI 80-90 short, RSI 10-20 long on the 15-minute chart only | Book ch. 8 / Owner (Q-12) | COURSE + APPROVED (5m/1m not implemented) | method-fut-rsi-extremes | AT-04 |
| FU-14 | EMA 34/55 cross with VI colour confirmation | Owner (Option B) | APPROVED | method-fut-vi-ema-cross | AT-04 |
| PA-01 | 1D trend up or consolidation, with 1D S/R | Book 5.4 M1 | COURSE | method-price-action | AT-02 |
| PA-02 | Engulfing candle at the support (1H) | Book 5.4 M1 | COURSE | method-price-action | AT-02 |
| PA-03 | Liquidity valid at 12h, 24h, 48h | Book 5.4 M1 / 3.5 | COURSE | method-price-action | AT-02 |
| PA-04 | RSI: exact book values only — 4H 30-33; 1H 30-32 or 34-35; entry 30 | Book 5.4 M1 | COURSE + APPROVED (Q-06; 27-33 band dropped) | method-price-action | AT-02 |
| PA-05 | Momentum: 30m RSI > 1H RSI | Book 3.3 | COURSE | method-price-action | AT-02 |
| PA-06 | DCA-1 7-point check (4H) | Book 5.4 M1 | COURSE | method-price-action | AT-17 |
| PA-07 | DCA-2 6-point check (1D) | Book 5.4 M1 | COURSE | method-price-action | AT-17 |
| HB-01 | Course hidden bullish, RSI 25-40 at both lows (1H) | Book 3.4, 5.4 M2 | COURSE | method-hidden-bullish | AT-02 |
| HB-02 | 30-minute momentum positive | Book 5.4 M2 | COURSE | method-hidden-bullish | AT-02 |
| VI-01 | Smoothed Heiken Ashi calculation, defaults 10 and 10 | Owner (code) | APPROVED | method-vi-smoothed-ha | AT-22 |
| VI-02 | Transparent candle = near-flat body (ratio < 0.10) | Assistant | PROPOSED | method-vi-smoothed-ha | AT-23 |
| VI-03 | RSI crosses 55 with VI green or transparent-after-red | Book 5.4 M3 | COURSE | method-vi-smoothed-ha | AT-02 |
| VI-04 | 1D and 1H trend up; 30m momentum positive | Book 5.4 M3 | COURSE | method-vi-smoothed-ha | AT-02 |
| SE-01 | Coinglass RSI heatmap 1H shows RSI <= 25 | Book 5.4 M4 | COURSE | method-sentiment | AT-12 |
| SE-02 | TradingView summary Strong Sell on 1H and 4H | Book 5.4 M4 | COURSE | method-sentiment | AT-13 |
| SE-03 | Support line plus liquidation-heatmap line | Book 5.4 M4 | COURSE | method-sentiment | AT-02 |
| SE-04 | 1H summary still Strong Sell; buy 1 point above the first support line | Book 5.4 M4 / NR-16 | COURSE + APPROVED (Q-13; panic variant skipped) | method-sentiment | AT-02 |
| SE-05 | Basic price action mandatory | Book 5.4 M4 / NR-09 | COURSE (NR-09 definition APPROVED) | method-sentiment | AT-02 |
| GA-01 | The six Binance gainer conditions | Owner / Book 5.4 M5 | APPROVED | method-gains | AT-02 |
| GA-07 | Basic price action (1H timeframe is a PROPOSED parameter, Q-14) | Book 5.4 M5 | COURSE + PROPOSED | method-gains | AT-02 |
| GA-08 | Gains method reads Monitoring Tag and delisting status from official Binance pages via Playwright; checks the base asset (not only the pair); distinguishes token delisting from pair removal; per-scan cache only; fail closed / UNVERIFIED when unreadable, stale or ambiguous; no buy vote; modular source layer, API only after official-doc verification | Owner (Q-14 part 2 / OI-06 part 2) | APPROVED | method-gains | AT-36 |
| BT-01 | Blind trade ladder tracker, $1000, lot 1 at 1-3% | Book 5.4 M6 | COURSE (steps from owner via BT-02) | method-blind-trade | AT-02 |
| BT-02 | Blind trade five steps are supplied by the owner as five explicit prices per pair in the config file; the tracker never derives or suggests them; exactly five positive, strictly decreasing prices required, else no ladder and fail closed | Owner (Q-15 / OI-07) | APPROVED | method-blind-trade | AT-37 |
| BT-03 | Blind trade candidate-pair scan selects pairs by the existing coin-hunting gate (CH-01…CH-06) only; it emits a shortlist of candidate pairs, not prices, votes or signals. It adds no new investment criterion, derives no price steps (BT-02 unchanged) and casts no vote (CF-10 unchanged); no ladder or alert is built until the owner supplies five steps for a pair | Owner (Q-33 / OI-21) | APPROVED | method-blind-trade, orchestrator-scan-and-confirm | AT-41 |
| BT-04 | Blind trade ladder monitoring is always-on (continuous worker with no scheduled sleep/shutdown — a deployment property, not a trading rule) and checks price steps only at each 15-minute UTC candle close, reusing the approved SY-09/NR-01 cadence and closed candles. No new cadence number, no faster or unclosed-price polling, and no change to SY-11 or NR-01; each alert stays tied to its candle-close time | Owner (Q-34 / OI-22) | APPROVED | method-blind-trade | AT-42 |
| BT-05 | Blind trade step alerts are delivered one alert per ladder step actually touched, checked at the 15-minute UTC candle close (reconciles Q-34/BT-04). No continuous or "every moment" spam alerts; each alert stays tied to its candle-close time and goes to the existing shared `TELEGRAM_CHANNEL_ID` (no new channel field). Delivery and failure fallback are handled by `support-notifier` (NW-04, NW-07) | Owner (Q-35 / OI-23) | APPROVED | method-blind-trade, support-notifier | AT-43 |
| SF-01 | Swing Method 1: index <= 19 first buy, <= 9 DCA | Owner / Book 6 | APPROVED | method-swing-fear-greed | AT-25 |
| SO-01 | Swing Method 2: order block on 1D, 1W or 1M | Book 6 | COURSE | method-swing-order-block | AT-03 |
| EN-01 | Engulfing method: uptrend, demand zone, bullish engulfing | Book 1.4 | COURSE | method-engulfing-candle | AT-02 |
| SR-01 | Support and RSI confirmation steps | Book 5.1 | COURSE | method-support-rsi | AT-02 |
| CO-01 | Consolidation method | Book 5.2 | COURSE | method-consolidation | AT-02 |
| OT-01 | Order block trades (FVG line and order block) | Book 1.2 | COURSE | method-order-block-trades | AT-02 |
| IT-01 | Insider Trend: 18 monthly candles, S, M2, M1, R zones | Owner (graphic) | APPROVED | support-market-context | AT-24 |
| FG-01 | CoinMarketCap Fear & Greed levels | Book 3.5 | COURSE | support-market-context | AT-25 |
| SY-01 | Signals only, no order placement | Owner | APPROVED | all | AT-31 |
| SY-02 | Read-only Binance key | Owner | APPROVED | support-loss-guard | AT-30 |
| SY-03 | Fail closed | Assistant | PROPOSED | orchestrator-scan-and-confirm | AT-12, AT-29 |
| SY-04 | TradingView is source of truth for indicators; code calculates risk/sizing from values it reads; AI interprets; no silent substitution | Owner (Q-10) | APPROVED | all | AT-08 |
| SY-05 | Shadow mode first | Owner | APPROVED | support-validator | AT-26 |
| SY-06 | Evidence targets 100 / 100 / 50 | Assistant | APPROVED (Q-07) | support-validator | AT-27 |
| SY-07 | Disclaimer on every signal | Assistant | PROPOSED | signal-engine-lifecycle | AT-31 |
| SY-08 | Deployed on Railway | Owner | APPROVED | deployment | AT-28 |
| SY-09 | Scan every 15 minutes just after the 15-minute UTC candle close (00, 15, 30, 45 past the hour), all Binance USDT pairs passing coin hunting; evaluate as of that close (NR-01). No fixed delay or other trigger timeframe is specified or invented (Q-28, APPROVED 2026-11-19). | Owner (D09, Q-28) | APPROVED | orchestrator-scan-and-confirm | AT-02, AT-40 |
| SY-10 | LLM model self-test | Assistant / Owner (D03) | APPROVED mechanism (Q-20); parameters PROPOSED | llm-model-selftest | AT-29 |
| SY-11 | Browser reads throttled to at most 6 page loads per minute | Owner (Q-27) / Assistant (Q-32) | APPROVED | all browser-dependent skills | AT-34 |

## Flagged tests and conflicts (Q-10 decision, 2026-11-19)

- **AT-22** ("Smoothed Heiken Ashi matches TradingView within a tolerance") is **flagged, not
  implemented**. The owner decided TradingView is the analytical source of truth and no
  independent indicator engine or arbitrary tolerance is to be used. Phase 0 proves data-extraction
  accuracy instead. Replaced by the Phase 0 feasibility PoC; await owner decision. [C-13, C-15]
- **AT-13** ("Binance-based fallback rating") is **flagged, not implemented**. A locally calculated
  rating would conflict with TradingView being the source of truth; if an indicator cannot be read,
  document the limitation and fail closed rather than substitute a value. Await owner decision. [C-13]
- **C-16** — `docs/05` proposes including the current candle in Insider Trend; NR-01 (APPROVED)
  requires closed candles. Implemented as closed candles only.
- **C-17** — Book swing Method 2 omits Fear & Greed and Insider Trend; owner made both mandatory for
  all swing trades.

Status changes recorded 2026-11-19: CF-05, CF-08, CF-09 → APPROVED (Q-09); SY-06 → APPROVED (Q-07);
SY-04 reworded and approved (Q-10); PA-04 exact-values-only (Q-06); FU-11 "ST Bearish" ignored (Q-04).

Second review recorded 2026-11-19 (owner validated the recommendations for Q-11…Q-32):

- PR-11 → APPROVED (Q-22); its test reference was wrong (AT-26 tested shadow mode), so AT-33
  now tests expiry directly. PR-10 now carries the full approved exchange order (Q-23).
- NW-01 interval 5 min APPROVED (Q-26); new NW-06 Level 3 pop-up APPROVED (Q-24); new SY-11
  browser throttle APPROVED (Q-27/Q-32), tested by new AT-34. AT-16 now tests the full order.
- FU-13 → 15m only (Q-12); FU-14 price source = close and cross age = latest closed candle,
  with 15m timeframe as a PROPOSED parameter (Q-11).
- SE-04 → first support line APPROVED (Q-13); GA-07 → 1H PROPOSED parameter (Q-14).
- SY-10 → APPROVED self-test mechanism (Q-20), parameters still PROPOSED.
- FU-04, FU-05, FU-06, FU-09: reviewed by the owner and accepted as named PROPOSED parameters
  (Q-29); they keep their PROPOSED status and flags.
- Still OPEN (not implemented): no owner decision remains in this list. OI-18/OI-19 are runtime gates
  (measurement and deployment values), not owner decisions — their answers are already logged under
  Q-20/Q-19; see `docs/10` "Runtime gates" and `SPINE.md` §4. Q-28 is RESOLVED (15-minute UTC candle
  close, no invented delay).

Third review recorded 2026-11-19 (owner resolved Q-31):

- Q-31 is split into two parts. Part A: the plain-English decision log stays as-is with **no schema**
  (format "not specified") — it is not removed or weakened. Part B: **new CF-11** requires the
  orchestrator to emit a separate structured trading recommendation, validated by `AT-35` against
  the new `schemas/trading_recommendation.schema.json`. This schema and rule are APPROVED.
- CF-11 and AT-35 were verified unused and consistent with the existing CF / AT numbering before
  being added. All prices in the recommendation are copied from validated signals and votes; none
  is invented. Confidence is fixed to `not_available` until a documented, validated methodology
  exists. `no_auto_execution` is always `true`.

Fourth review recorded 2026-11-19 (owner resolved Q-14 part 2 / OI-06 part 2):

- The owner chose Playwright reads of official Binance pages as the source for the Monitoring Tag and
  delisting announcements. **New GA-08** (APPROVED, test AT-36) records the rule: check the base
  asset for an active Monitoring Tag on Binance's Markets Overview / Monitoring section; check
  Binance Support Center → Announcements → Delisting for a relevant announced delisting, separating
  token delisting from single-pair removal; cache within one scan only; capture evidence; and fail
  closed with UNVERIFIED and no buy vote whenever a reading is missing, stale or ambiguous.
- GA-08 and AT-36 were verified unused and consistent with the existing GA / AT numbering before
  being added. The Gains method's other conditions (GA-01, GA-07) are unchanged. The source layer is
  modular so a verified official API can replace it later; no URL or endpoint is invented here.

Fifth review recorded 2026-11-19 (owner resolved Q-15 / OI-07):

- The owner chose explicit owner-supplied prices. **New BT-02** (APPROVED, test AT-37): five literal
  prices per pair in the single config file, step 1 highest to step 5 lowest; the tracker never
  derives or suggests a step. Missing, incomplete or invalid steps produce no ladder and no alerts
  (fail closed). The book's 600/400/300/200/100 stays an example only and is never a default.
- BT-02 and AT-37 were verified unused and consistent with the existing BT / AT numbering before
  being added. The $200 × 5 = $1000 amount, the one-lot-per-step-up sell rule, the lot-1 1–3% rule,
  the absence of a stop, and CF-10 (blind trade does not vote) are unchanged.
- New owner workflow requirements (investment-pair scan, continuous monitoring, Telegram alerts on
  every step) are recorded as OPEN items OI-21, OI-22 and OI-23 with questions Q-33, Q-34 and Q-35.
  They are not implemented here — no cadence, criteria or delivery rule is invented. OI-21 / Q-33 was
  later resolved by the owner in the tenth review below (BT-03 / AT-41); OI-22 was resolved in the
  eleventh review below (BT-04 / AT-42), and OI-23 in the twelfth review below (BT-05 / NW-07).

Sixth review recorded 2026-11-19 (owner resolved Q-17 / OI-14 parts 2-3):

- Part 2 — the 5% maximum **stop distance** (NR-23 `stop_max_pct`) is REMOVED, not implemented. The
  book's only 5% is risk per trade (FU-02, still enforced). No stop-distance cap is applied; a stop
  beyond 5% is not rejected for that reason alone. **AT-39** checks the removal.
- Part 3 — **new FU-10** (APPROVED, test AT-38): the exact futures liquidation price is read from
  official Binance maintenance-margin tier data via Playwright/official docs, with evidence, a
  per-scan cache and a modular source layer. No formula, tier table or URL is invented.
- Fallback: when the official reading is missing, stale, unreadable or ambiguous, the exact price is
  UNVERIFIED and not shown; the signal uses the existing PROPOSED FU-04 2x-stop estimate, labelled
  "estimate, not exact" with a flag, and can still be released. No threshold is relaxed.
- FU-10, AT-38 and AT-39 were verified unused and consistent with the existing FU / AT numbering
  before being added. All other futures rules (FU-01…FU-06, FU-08, FU-09, NR-23 stop buffer 0.5 ATR)
  are unchanged.

Seventh review recorded 2026-11-19 (owner clarified liquidation data sources):

- The owner recommended CoinGlass, Binance and CoinMarketCap as liquidation data sources. This was
  resolved without inventing any field: the **exact position liquidation price** stays in FU-10 and is
  read from official Binance maintenance-margin tier data by one of two alternative methods inside the
  rule — Playwright/official docs (default) or the **read-only Binance API key**. Both keep the same
  evidence, per-scan cache and fail-closed flagged fallback; the key is read-only, IP-restricted and
  env-vars only (D04, `docs/07`), and no endpoint, field or secret is logged or invented.
- The **CoinGlass liquidation heatmap** is a separate **market-wide** level input under NR-13 (D05,
  `docs/06`), not a source for the exact position price. **CoinMarketCap has no documented liquidation
  field and stays out of liquidation**; its documented fields are unchanged.
- FU-10 keeps its APPROVED status and AT-38 test; no new rule ID was needed. No trading rule,
  threshold or data field was added.

Eighth review recorded 2026-11-19 (resume spine; OI-18/OI-19 classification):

- `SPINE.md` was added as the resume point (pointer in `AGENTS.md`). It records the done ledger, the
  exact open items, and where to start; it is a status file, not a source of new rules.
- OI-18/OI-19 were classified as **runtime gates, not design decisions**: the owner answers are already
  logged (Q-20 measurement, Q-19 region/secrets). Remaining work is Phase 0 measurement and Phase 0/4
  deployment values. No region, value, model, limit or secret was invented, and no rule or test was
  added. They stay visible in `docs/10` under "Runtime gates" and are not re-asked.
- At that review the remaining owner decisions were Q-28 and the new OI-21/OI-22/OI-23
  (Q-33/34/35) workflow items. Q-28 was resolved in the ninth review below.

Ninth review recorded 2026-11-19 (owner resolved Q-28):

- Q-28: the scan starts just after the **15-minute UTC candle close** (00, 15, 30, 45 past the hour).
  "Just after" is that close boundary itself; no fixed delay and no other trigger timeframe is
  invented. All values are evaluated as of that close (NR-01).
- No new rule ID was needed: SY-09 and NR-01 were updated, and **AT-40** was added as the trigger
  test. Q-28 is removed from the OPEN list and recorded as resolved in `docs/10` and
  `questions/QUESTIONS.md`.
- At that review the remaining owner topics were OI-21 (Q-33), OI-22 (Q-34), OI-23 (Q-35). OI-21 was
  resolved in the tenth review below. OI-18/OI-19 stay runtime gates.

Tenth review recorded 2026-11-19 (owner resolved OI-21 / Q-33):

- Q-33: "the requirements of investments" are the existing coin-hunting criteria (CH-01…CH-06) —
  no new investment criterion is invented. The blind-trade scan emits a shortlist of candidate pairs
  only: no derived price steps (BT-02 unchanged), no vote (CF-10 unchanged), and no ladder or alert
  until the owner supplies five valid steps. A pair failing any CH criterion is excluded; missing or
  stale coin-hunting data fails closed (SY-03).
- New rule **BT-03** (APPROVED, owner Q-33) with test **AT-41**; it is owned by `method-blind-trade`
  and `orchestrator-scan-and-confirm`. Coin-hunting criteria (CH-01…CH-05) and CH-06 are unchanged.
- At that review the remaining owner topics were OI-22 (Q-34) and OI-23 (Q-35). OI-22 was resolved
  in the eleventh review below. OI-18/OI-19 stay runtime gates.

Eleventh review recorded 2026-11-19 (owner resolved OI-22 / Q-34):

- Q-34: "never sleeps" is an **always-on ladder-monitor worker** (no scheduled sleep/shutdown) — a
  deployment property, not a new trading rule. Price steps are checked only at each 15-minute UTC
  candle close, reusing the approved SY-09/NR-01 cadence and closed candles; alerts stay tied to
  their candle-close time. No new cadence number, no faster or unclosed-price polling, and no change
  to SY-11 or NR-01. Ladder checking is deterministic price comparison, not an LLM call.
- New rule **BT-04** (APPROVED, owner Q-34) with test **AT-42**, owned by `method-blind-trade`.
  SY-09, NR-01 and SY-11 are unchanged.
- At that review the remaining owner topic was OI-23 (Q-35). It was resolved in the twelfth review
  below. OI-18/OI-19 stay runtime gates.

Twelfth review recorded 2026-11-20 (owner resolved OI-23 / Q-35):

- Q-35 cadence: one alert per ladder step actually touched, checked at the 15-minute UTC candle
  close (reconciles Q-34/BT-04). No continuous "every moment" spam; each alert stays tied to its
  candle-close time and goes to the existing shared `TELEGRAM_CHANNEL_ID` (no new channel field).
  New rule **BT-05** (APPROVED) with test **AT-43**, owned by `method-blind-trade` and
  `support-notifier`.
- Q-35 delivery/failure: retry once (`telegram_send_retries` = 1, new **NR-27**, owner-specified,
  no invented backoff delay), then a **Discord webhook** secondary fallback whose message states in
  plain English that Telegram delivery failed and that is why it appears there. The Discord endpoint
  comes from official docs at implementation (no invented URL/endpoint/field); the only new field is
  the env-var **name** `DISCORD_WEBHOOK_URL` in `docs/07` (value at deployment, never in the repo).
  New rule **NW-07** (APPROVED) with test **AT-44**, owned by `support-notifier`.
- This closes the long-standing notifier delivery retry gap in the Phase 3 spec/tasks. The six
  notifier event types and SY-07 disclaimer are unchanged.
- No owner decision topics remain. OI-18/OI-19 stay runtime gates (Phase 0 measurement / deployment).
