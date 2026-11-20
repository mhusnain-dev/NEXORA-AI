---
name: method-price-action
description: "Spot scalp buy vote from the price-action method (study book 5.4 Method 1). Use when a scalp signal needs a vote for a coin that passed coin hunting: 1D uptrend or consolidation with support and resistance, a bullish engulfing candle at 1H support, valid liquidity at 12h/24h/48h, the book's exact RSI values, and positive 30-minute momentum. Do not use for swing trades or futures, do not use to place an order, and do not use when a reading is missing, stale or cannot be read from TradingView/Coinglass - fail closed with verdict none."
---

# Method: Price action (spot scalp voter)

## Source and status
- Study book 5.4 Method 1, verbatim in `references/book-5-4-method-1.md`. Momentum wording: study book 3.3. Liquidity rule: study book 3.5.
- Status: COURSE for PA-01 to PA-07, PR-02 and PR-03 (`docs/11_traceability_matrix.md`).
- APPROVED owner decision 2026-11-19 (Q-06 part 1 / OI-10, answers log): use only the book's exact RSI values - 4H 30-33, 1H 30-32 or 34-35, entry at 30. Drop the generic "approximately 30" and the 27-33 band (NR-08 exact-values-only). PA-04's timeframe was OPEN; it is now fixed to the 1H chart with those exact values.
- APPROVED numeric rules NR-01, NR-04, NR-06, NR-07, NR-08, NR-13, NR-16 (Q-01 groups 1, 2a, 2b, 4). All defaults live in the config file, never in this skill.

## Data required
- Closed candles only, UTC, one shared `as_of` candle-close time for every reading (NR-01).
- TradingView readings: 1D and 1H trend and support/resistance zones (NR-04, NR-06), 1H engulfing (docs/05), 1H RSI, 30m RSI, and 2H/4H RSI for the DCA checks (NR-08).
- Coinglass liquidation heatmap readings at 12h, 24h and 48h, obtained through `support-liquidity` (NR-13).
- Recorded raw readings with each vote so it can be replayed.
- OPEN — not implemented (Q-10 / OI-16, Phase 0 feasibility pending): how TradingView and Coinglass values are extracted. TradingView is the analytical source of truth. Do not hard-code an extraction method and do not substitute an independently calculated RSI or an invented state.

## Steps
1. Confirm coin hunting and news gates passed; otherwise stop with verdict `none`. Read only closed candles at one shared `as_of` time. [CF-01, CF-02, NR-01]
2. On the 1D chart confirm the trend is up or consolidation and draw support and resistance. If the trend is a downtrend, give no vote. [PA-01, NR-04, NR-06]
3. On the 1H chart find a bullish engulfing candle that closes inside the 1D support zone or within the at-support tolerance. [PA-02, NR-06, NR-07]
4. Ask `support-liquidity` to check that support on the 12h, 24h and 48h Coinglass ranges. All three must be valid; failure on any one gives no vote. [PA-03, NR-13]
5. Read the 1H RSI. A buy needs 30-32 or 34-35 exactly; entry reference is 30. Reject 27-33, "approximately 30" and every value outside the two exact bands. [PA-04, NR-08]
6. Read momentum: the latest closed 30m RSI must be strictly greater than the latest closed 1H RSI. Equal is false. [PA-05, docs/05 "Momentum"]
7. If all six checks pass, set the entry to the close of the confirming 1H candle and the size to 30 percent. [NR-16, PR-05]
8. Add E2 (DCA-1, 4H) only when all seven points pass: 1D up or consolidation, 1D support/resistance, 4H chart, engulfing on 4H, 4H RSI 30-33 exactly, 2H RSI strictly greater than 4H RSI, and liquidity valid at 12h/24h/48h. Otherwise omit E2. [PA-06, PR-02, NR-08]
9. Draft E3 (DCA-2, 1D) with its six points: 1D up or consolidation, 1D support/resistance, engulfing on 1D, liquidity valid at 12h/24h/48h, 1D RSI near 30, 4H RSI strictly greater than 1D RSI. The numeric 1D RSI band is OPEN — not implemented (Q-06 / OI-10 follow-up): the 27-33 band was dropped and the owner gave no exact 1D band. Do not emit the 1D RSI sub-check or treat E3 as validated until the value is supplied. [PA-07, PR-03, NR-08]
10. Re-check every key number immediately before release. If a reading changed or went stale, drop the vote. [CF-06, CF-08]

## Output
- A `vote.schema.json` object: `market: spot`, `style: scalp`, `direction: long`, `verdict: buy` only when every required condition is true, otherwise `none`.
- `entry.price` = close of the confirming 1H candle; `entry.rule` cites NR-16.
- `watch_levels`: E2 = the 4H support price with its seven checks; E3 = the 1D support price with its six checks, with the 1D RSI check marked "OPEN — not implemented".
- `conditions`: one entry per check with `name`, `rule_id`, `required`, `actual`, `passed` and `data_time`. No partial credit: a `buy` verdict requires every condition `passed: true`.
- `evidence`: raw candle times, RSI values and heatmap captures for replay. `rule_ids`: PA-01 to PA-07 and every NR ID used. `reasoning`: short, plain English.
- `invalidation`: not specified by the book for spot scalp. Do not invent a stop.

## Safety
- Signals only. Never place an order, use a wallet or withdraw. [SY-01, AT-31]
- Binance keys are read-only; no secret, key, cookie or token in files or logs. [SY-02, AT-30]
- Fail closed on missing, stale or unreadable data, a timed-out worker or no valid LLM model: verdict `none`. [SY-03, AT-12, AT-29]
- Never relax a threshold or give partial credit; one failed condition means no vote. [CF-06, AT-06]
- TradingView is the source of truth; never silently substitute an independent indicator value or invent a state. Document the gap. [Q-10, C-13, C-14]
- At most 6 Playwright page loads per minute (rule SY-11, test AT-34). On captcha or any hurdle raise SessionProblem, stop, alarm the owner, never bypass. [Q-08 part 2, SY-11]
- Every signal carries the disclaimer and no promise of profit. [SY-07, AT-31]

## Schemas
- `schemas/vote.schema.json` (worker output).
- `schemas/worker_task.schema.json` (task and `as_of` input).
- `schemas/signal.schema.json` (downstream; three take profits per entry, added by the signal engine). [PR-08]

## OPEN items
- Q-10 / OI-16 - indicator and heatmap extraction method: OPEN — not implemented, Phase 0 feasibility pending.
- Q-06 / OI-10 follow-up - exact 1D RSI band for DCA-2 (E3): OPEN — not implemented. The old 27-33 band is dropped.
- No OI id yet - spot invalidation/stop: not specified by the book; no stop is emitted. Report to the owner rather than inventing one.
- C-13 / C-14 - docs/02 and docs/05 describe an in-code indicator library; owner decision 2026-11-19 overrides it. Do not build an independent replacement engine.
