---
name: method-hidden-bullish
description: "Spot scalp buy vote from the course's hidden bullish method (study book 3.4 and 5.4 Method 2). Use when a scalp signal needs a vote for a coin that passed coin hunting: on the 1H chart a course hidden bullish setup (price lower low, RSI higher low) with RSI between 25 and 40 at both pivot lows, plus positive 30-minute momentum. Do not use for futures, do not use to place an order, and do not use when a pivot, RSI value or momentum reading is missing, stale or unreadable - fail closed with verdict none."
---

# Method: Hidden bullish (spot scalp voter)

## Source and status
- Study book 5.4 Method 2, verbatim in `references/book-5-4-method-2.md`; procedure in study book 3.4, verbatim in `references/book-3-4.md`.
- Status: COURSE for HB-01 and HB-02; PR-02/PR-03 DCA settings come from Method 1 (PA-06, PA-07).
- APPROVED owner decision 2026-11-19 (Q-06 part 2 / OI-10, answers log): the RSI band is 25-40 at both lows (the study book value, Cautions 12), not 30-40.
- Conflict C-02 resolved by the owner: keep the course name `hidden_bullish` in the vote and put the standard name `regular_bullish_divergence` in the notes. The course pattern is a regular bullish divergence under standard definitions.
- APPROVED numeric rules NR-01, NR-02, NR-15, NR-16 (Q-01 groups 1, 3, 4).

## Data required
- Closed candles only, UTC, one shared `as_of` candle-close time (NR-01).
- TradingView 1H price and RSI to locate two pivot lows (NR-02, NR-15) and read the RSI at both lows; 30m RSI for momentum.
- TradingView 4H and 1D readings for the DCA-1/DCA-2 checks (PA-06, PA-07).
- Recorded raw readings with each vote for replay.
- OPEN — not implemented (Q-10 / OI-16, Phase 0 feasibility pending): how the TradingView values are extracted. TradingView is the analytical source of truth; never substitute an independently calculated RSI or an invented pivot/state.

## Steps
1. Confirm coin hunting and news gates passed; otherwise stop with verdict `none`. Use closed candles at one shared `as_of` time. [CF-01, CF-02, NR-01]
2. On the 1H chart find two price pivot lows between 3 and 50 candles apart, using the pivot rule. [HB-01, NR-02, NR-15]
3. Confirm the second price low is lower than the first (line pointing down) and the RSI at the second low is higher than at the first (line pointing up). [HB-01, NR-15]
4. Confirm the RSI is between 25 and 40 inclusive at both lows. Reject 45 and any value outside the band. [HB-01, NR-15]
5. Confirm positive momentum: the latest closed 30m RSI is strictly greater than the latest closed 1H RSI. Equal is false. [HB-02, docs/05 "Momentum"]
6. If all checks pass, set the entry to the close of the candle that confirms the second pivot and the size to 30 percent. [NR-16, PR-05]
7. In the vote notes write `course_name: hidden_bullish` and `standard_name: regular_bullish_divergence`. Keep the course name as the worker's rule identity. [HB-01, C-02]
8. Add E2 (DCA-1, 4H) and E3 (DCA-2, 1D) using Method 1's DCA settings. E3's 1D RSI sub-check is OPEN — not implemented (Q-06 / OI-10 follow-up): the old 27-33 band is dropped and no exact 1D band was supplied, so do not emit that check until the owner supplies it. [PA-06, PA-07, PR-02, PR-03]
9. Re-check every key number immediately before release. If a reading changed or went stale, drop the vote. [CF-06, CF-08]

## Output
- A `vote.schema.json` object: `market: spot`, `style: scalp`, `direction: long`, `verdict: buy` only when every required condition is true, otherwise `none`.
- `entry.price` = close of the candle confirming the second pivot; `entry.rule` cites NR-15 and NR-16.
- `watch_levels`: E2 from the 4H DCA-1 support, E3 from the 1D DCA-2 support, with their checks; E3's 1D RSI check marked "OPEN — not implemented".
- `conditions`: one per check with `name`, `rule_id`, `required`, `actual`, `passed` and `data_time`. No partial credit: a `buy` verdict requires every condition `passed: true`.
- `evidence`: the two pivot candles, both RSI readings and the 30m reading for replay. `rule_ids`: HB-01, HB-02, NR-02, NR-15, NR-16, PA-06, PA-07. `reasoning`: short, plain English.
- `invalidation`: not specified by the book for spot scalp. Do not invent a stop.

## Safety
- Signals only. Never place an order, use a wallet or withdraw. [SY-01, AT-31]
- Binance keys are read-only; no secret, key, cookie or token in files or logs. [SY-02, AT-30]
- Fail closed on missing, stale or unreadable data, a timed-out worker or no valid LLM model. [SY-03, AT-12, AT-29]
- Never relax the RSI band or pivot rule; one failed condition means no vote. [CF-06, AT-06]
- TradingView is the source of truth; never silently substitute an independent value, a renamed pattern or an invented state. [Q-10, C-02, C-13]
- At most 6 Playwright page loads per minute (rule SY-11, test AT-34). On captcha or any hurdle raise SessionProblem, stop, alarm the owner, never bypass. [Q-08 part 2, SY-11]
- Every signal carries the disclaimer and no promise of profit. [SY-07, AT-31]

## Schemas
- `schemas/vote.schema.json` (worker output; docs/03 asks for a notes field with the two names).
- `schemas/worker_task.schema.json` (task and `as_of` input).
- `schemas/signal.schema.json` (downstream; three take profits per entry). [PR-08]

## OPEN items
- Q-10 / OI-16 - TradingView extraction method: OPEN — not implemented, Phase 0 feasibility pending.
- Q-06 / OI-10 follow-up - exact 1D RSI band for Method 1 DCA-2, reused as E3: OPEN — not implemented.
- No OI id yet - `vote.schema.json` does not declare a `notes` field while docs/03 requires one for the two names: report the schema gap to the owner; if the worker is limited to declared fields, put both names in `reasoning` and flag it.
- No OI id yet - spot invalidation/stop: not specified by the book; no stop is emitted.
