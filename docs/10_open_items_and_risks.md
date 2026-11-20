# 10. Open items, risks and questions for the human

Status updated 2026-11-19 after the owner validated the recommendations in
`questions/QUESTIONS.md`. Full answers are in the Answers log of that file.

## Open items (still need the owner)

None. All owner decision items (OI-01…OI-17, OI-20…OI-23 and the gap questions) are resolved.
OI-18/OI-19 are runtime gates, not decisions (see below).

## Runtime gates — no owner decision pending (do not re-ask)

These are tracked here so they stay visible, but the owner decision is already recorded in
`questions/QUESTIONS.md` (Q-20 / Q-19). They are measurements or deployment values, not rules; no
value, region result or secret is invented in this planning repo.

| ID | What remains | When / note |
|---|---|---|
| OI-18 (Q-20) | Measure the account's real NVIDIA rate limit and usable models with `skills/llm-model-selftest`; store the measured value and timestamp, then size queues from it. | Phase 0. D03 / Q-20 approves the mechanism; no pre-decision. No valid model → no signal. [SY-10, AT-29] |
| OI-19 (Q-19) | Run the simple Binance call from Singapore and record the result; at deployment supply the NVIDIA, Binance read-only, CMC, Telegram bot token / channel id values and the Playwright session files. | Phase 0 (region + Binance call) and Phase 4 (Telegram). Singapore first (D20, PROPOSED); on failure report and propose another region — never switch silently. Secrets only as env vars / uploaded session state, never in the repo. [AT-30] |

## Resolved items (do not re-ask)

| ID | Resolution |
|---|---|
| OI-01, OI-02 | Insider Trend zones decided: Bullish or Middle permits a swing spot BUY; Bearish blocks it and points to a futures short. "ST Bearish" is ignored. Bullish may vote long in futures (configurable). |
| OI-03 | VI cross: price source = close and cross age = latest closed candle APPROVED; timeframe = 15m as a named PROPOSED parameter. |
| OI-04 | Futures RSI: 15m only. 5m/1m not implemented. |
| OI-05 | Sentiment entry reference = first support line; "massive selling panic" variant skipped (no numeric definition). |
| OI-06 (part 1) | GA-07 basic price action timeframe = 1H, PROPOSED parameter. |
| OI-07 | Blind-trade steps RESOLVED: the owner supplies five explicit prices per pair in the single config file; the tracker never derives or suggests steps. Rule BT-02 (APPROVED), test AT-37. Exactly five positive, strictly decreasing prices required; otherwise no ladder, no alerts, fail closed. $200 × 5 = $1000, one-lot-per-step-up selling, lot 1 at 1–3%, no stop and CF-10 (no vote) unchanged. |
| OI-06 (part 2) | Monitoring Tag and delisting source RESOLVED: official Binance Markets Overview / Monitoring section and Support Center → Announcements → Delisting, read with Playwright. Rule GA-08 (APPROVED), test AT-36, config in the single config file. Check the base asset; distinguish token delisting from pair removal; cache one scan only; fail closed / UNVERIFIED with no buy vote when data is missing, stale or ambiguous. Modular layer for a future verified API. |
| OI-06 (part 3) | Three-pair rule (USDT, FDUSD, USDC) confirmed — already approved with NR-19. |
| OI-08 | Swing E2/E3 are condition-based watch entries with no fixed price; Method 2 needs Insider Trend + Fear & Greed. |
| OI-09, OI-10 | Approved TPs are main, method target info-only; exact RSI values only; hidden-bullish RSI 25-40. |
| OI-11 | Spot expiry 2 candles — already approved with NR-17; status corrected. |
| OI-12 | Evidence targets 100/100/50 approved. |
| OI-13 | Numeric rules NR-01…NR-26 approved group-by-group; NR-23 5% max stop distance REMOVED (Q-17 part 2), stop buffer 0.5×ATR still approved. |
| OI-14 (part 1) | Stop buffer 0.5×ATR — already approved with NR-23; status corrected. |
| OI-14 (parts 2-3) | RESOLVED (Q-17). Part 2: 5% maximum stop distance REMOVED — no stop-distance cap; the book's 5% is risk per trade (FU-02). Rule note in NR-23, test AT-39. Part 3: exact liquidation price from official Binance maintenance-margin tier data — FU-10 (APPROVED), test AT-38; read by Playwright/official docs (default) or the read-only Binance API key as an alternative method inside the same rule. Config `futures_liquidation_read_method` (`playwright` default / `binance_readonly_api`), `futures_liquidation_source`, `futures_liquidation_cache_scope` = `scan`; evidence and per-scan cache, modular layer, no invented endpoint/field. Missing/stale/ambiguous source => exact price UNVERIFIED and not shown; flagged fallback to the PROPOSED 2x-stop estimate (FU-04), no threshold relaxed. CoinGlass heatmap is a separate market-wide input under NR-13; CoinMarketCap has no liquidation field and stays out of liquidation (owner clarified 2026-11-19). |
| OI-15 | Futures signals show percentages only; read-only balance stays Loss Guard only. |
| OI-16 | Playwright reads TradingView and Coinglass; alarm owner on any hurdle and fail closed. TradingView is the analytical source of truth; extraction method stays OPEN for Phase 0. |
| OI-17 | Exchange order Binance, Bybit, Bitget, OKX — approved. |
| Q-28 | Scan trigger RESOLVED (2026-11-19): the scan starts just after the **15-minute UTC candle close** (00, 15, 30, 45 past the hour); no fixed delay or other timeframe invented. SY-09 and NR-01 updated; new test AT-40. |
| OI-21 (Q-33) | RESOLVED (2026-11-19): the blind-trade candidate-pair scan reuses the existing coin-hunting gate (CH-01…CH-06) as "the requirements of investments"; no new criterion invented. It emits a shortlist of candidate pairs only — no derived prices (BT-02 unchanged), no vote (CF-10), no ladder/alert until five owner steps exist. New rule BT-03 (APPROVED) with test AT-41. |
| OI-22 (Q-34) | RESOLVED (2026-11-19): "never sleeps" = an always-on ladder-monitor worker (deployment property, not a trading rule), checking price steps only at each 15-minute UTC candle close via the existing SY-09/NR-01 cadence and closed candles; no new cadence, no faster/unclosed polling, no change to SY-11 or NR-01. New rule BT-04 (APPROVED) with test AT-42. |
| OI-23 (Q-35) | RESOLVED (2026-11-20): one alert per ladder step touched at the 15-minute UTC candle close (BT-05/AT-43, reconciles Q-34) to the existing shared `TELEGRAM_CHANNEL_ID`; retry once (`telegram_send_retries` = 1, NR-27 — owner value, no invented backoff), then Discord webhook fallback with a plain-English note that Telegram delivery failed (NW-07/AT-44). Discord endpoint from official docs at implementation; only new field is env-var name `DISCORD_WEBHOOK_URL` in docs/07. Resolves the Phase 3 notifier-retry gap. |
| OI-20 | Level 3 pop-up with sound included behind a named configurable flag. |
| Q-21 | Technology choices approved as drafted; real-time transport = SSE. |
| Q-26 | News check interval 5 minutes. |
| Q-27, Q-32 | Throttle 6 page loads/min confirmed and given traceability rule SY-11 with a test. |
| Q-29 | Other futures parameters accepted as named PROPOSED parameters, still flagged. |
| Q-30 | Owner checks local rules before sharing the Telegram channel; no system change. |
| Q-31 part A | Decision logging stays plain-English with no schema — unchanged, nothing weakened. |
| Q-31 part B | Separate structured trading recommendation: new `schemas/trading_recommendation.schema.json`, rule CF-11 and test AT-35 (APPROVED). Answers WHAT / WHERE / AT WHAT PRICE / ≥3 TPs. Prices copied from validated signals only, confidence `not_available`, `not_ready` + missing_fields when data missing, `no_auto_execution: true`. Decision log stays separate. |

## Risks

| ID | Risk | Response |
|---|---|---|
| R-01 | No backtest or win-rate data exists for any method. | Shadow mode first; evidence targets; per-method reports. |
| R-02 | In spot, nothing is sold at the 3% level and swing trades have no stop, so a loss is not capped and up to 100% of capital can sit in one coin. | Show the money already in the coin; do not suggest extra buying on futures; the owner decides. |
| R-03 | Methods are correlated and some cannot be true together, so three agreeing votes are weaker evidence and signals may be rare. | The Validator counts how often the rule is met. No loosening without approval. |
| R-04 | Reading TradingView and Coinglass through Playwright is fragile (sessions expire, verification, blocks, page changes) and may be restricted by the sites' terms. | Session handling, pop-up and Telegram alert, fail closed, throttle ≤6 page loads/min, never bypass verification. |
| R-05 | The NVIDIA free rate limit is low. | Code-first design, queue, cache, AI for finalists only. |
| R-06 | Binance may block some server regions. | Region test first (Singapore attempt). |
| R-07 | The study book contains items that differ from standard definitions (see its Corrections chapter). | Keep the course behaviour in code and record the standard name in the vote notes. |
| R-08 | Heikin Ashi candles are not real prices and the smoothing lags. | Entries and targets come from the normal price chart. |
| R-09 | Futures use leverage; a small move against the position can approach liquidation. | Mandatory stop, caps, isolated margin; exact liquidation price from official Binance data (FU-10) with a flagged 2× fallback. No stop-distance cap (NR-23 5% removed). |
| R-10 | If the Telegram channel is shared with other people, rules about publishing trading signals may apply where the owner and the readers live. | The owner checks before sharing. |
| R-11 | The owner extended D14 on 2026-11-20 (Q-35 / OI-23) with a Discord webhook fallback when Telegram delivery fails after one retry. Telegram and the web app remain primary; the new channel is only a secondary delivery path. | Recorded in `docs/01` D14, `questions/QUESTIONS.md` Q-35 and rule NW-07/AT-44. Webhook endpoint from official Discord docs at implementation (no invented URL/field); only the env-var name `DISCORD_WEBHOOK_URL` is in the repo. No change to the six event types or the disclaimer. |
| R-12 | The signal-engine skill's leverage step uses an account value to derive leverage, but Q-18 / OI-15 resolved that signals show percentages only and no account value may be used or invented. | Implementation note, not a new owner decision: Phase 1 emits the named PROPOSED `futures_leverage` default and enforces the approved 20x cap. Derivation is **not implemented**; no formula is invented. Logged in `questions/QUESTIONS.md` after the conflict table. |
| R-13 | The Phase 5 `spec.md`, `plan.md` and `tasks.md` per-worker text calls the VI cross "trading timeframe OPEN — not implemented", but the same documents' "Resolved" lists, Q-11 / OI-03 in `questions/QUESTIONS.md`, `docs/10` OI-03 and `docs/05` "Futures VI cross" all resolve it to **15 minutes as a named PROPOSED parameter**. | Documentation conflict, not a new owner decision: the owner decision wins. Phase 5 implements the named PROPOSED parameter `fut_vi_ema_timeframe` = `15m` (flagged for review) and does not read the cross from any other timeframe. The stale "OPEN" wording in the three planning documents is corrected to match Q-11. No silent choice, no new rule ID. Logged in `questions/QUESTIONS.md`. |
| R-14 | A few Phase 5 skills name a parameter differently from the existing single-config key for the same approved value: `insider_trend_candles` (config) vs `it_candle_count` (skill), and the spot DCA/RSI helpers need a call-time key override. | Implementation note, not a new owner decision or a new rule/field: **no value or threshold changes**. The skill's exact name is added to `src/nexora/config/defaults.yaml` with the same approved value and source, and the worker reads that key; spot callers keep their unchanged default. `insider_levels` takes an optional `count_key` so both callers share one implementation. Recorded so the dual name is visible, never silently substituted. |

## Questions for the human

`questions/QUESTIONS.md` is the live record. Ask in simple words, one topic at a time, in this
order: the items still OPEN above, then any new gap as each phase needs it.
