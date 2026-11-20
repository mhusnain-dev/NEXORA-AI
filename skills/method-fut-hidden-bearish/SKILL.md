---
name: method-fut-hidden-bearish
description: Use this skill to vote a futures scalp SHORT on the course's hidden bearish pattern (two pivot highs where the second is higher while RSI is lower, with RSI in the proposed 60-75 zone) and to vote LONG on the mirrored hidden bullish pattern (two pivot lows where the second is lower while RSI is higher, RSI 25-40), owner approved as a proposal for shadow mode. Do not use for spot trading, for a pattern outside the stated RSI zone, when a pivot rule fails, to place an order, or when a gate has failed; this skill emits one Vote only and never a signal.
---

# Futures method: hidden bearish

## Source and status
- Source: study book chapter 8 point 2 (verbatim in `references/book-ch8-futures.md`), chapter 3.4 (`references/book-3-4-hidden.md`), Corrections 4 and 12 (`references/book-corrections-4-and-12.md`) and `docs/05` "Hidden bullish / bearish as the course defines them" (`references/docs-05-hidden-bearish.md`, HB-01). Definitions: `docs/04` NR-02 (pivot), NR-15 (pivots and bearish zone), NR-01 (candles). Confirmation: `docs/11` CF-05 (Q-09).
- Status:
  - FU-12 (hidden bearish votes short; mirror votes long) is COURSE for the short side and APPROVED as a proposal for the long side. Implement; run the long mirror in shadow mode (D18).
  - The course procedure is kept as written in `docs/05` HB-01. Keep the course name `hidden_bearish` (or `hidden_bullish`) in the vote and put the standard name in the reasoning/evidence: the course pattern is `regular_bearish_divergence` on the short side and `regular_bullish_divergence` on the long side (book Correction 4, conflict C-02).
  - Bearish RSI zone 60-75 is PROPOSED (NR-15 last line, confirmed by owner Q-01 group 3). Implement as the named configurable parameters `fut_hidden_bearish_rsi_low` = 60 and `fut_hidden_bearish_rsi_high` = 75, flagged for review.
  - Bullish mirror RSI zone 25-40 is the study book value (COURSE, owner Q-06 part 2), used at both pivot lows.
  - `pivot_n` = 2 (NR-02, APPROVED Q-01 group 1); `hb_min_bars` = 3 and `hb_max_bars` = 50 (NR-15, APPROVED Q-01 group 3).
  - CF-05 and gates CF-01/CF-02 are APPROVED (Q-09). This skill supplies one vote; it never creates a signal.
  - Conflict C-13/C-14 and Q-10 apply to how the chart and RSI are read (see OPEN items).
- All defaults live in the shared config file, never inline in the skill.

## Data required
- A coin/USDT chart and its RSI read from TradingView with Playwright. TradingView is the analytical source of truth for RSI values and chart pivots (owner Q-10); the AI interprets what it displays and applies these rules in plain English. Do not substitute an independently calculated RSI value or invent a pivot.
- RSI length 14, source close (docs/05 RSI specification); closed candles only, UTC, evaluated "as of" a candle close (NR-01). Store the raw candles/RSI values behind each pivot with the vote for replay.
- The timeframe for this futures pattern is not specified in the book. Use the timeframe supplied by the task; choosing a default is OPEN (see OPEN items) — do not assume the spot method's 1H without owner approval.
- Gate results: Gate 1 coin hunting (CF-01, NR-18) and Gate 2 news (CF-02) must both pass.
- Respect the throttle: at most 6 Playwright page loads per minute (`docs/06`). On a login wall, captcha or any hurdle: raise SessionProblem, alarm the owner, stop reading the site and fail closed; never bypass (Q-08 part 2, AT-12, SY-11).

## Steps
1. Confirm Gate 1 (coin hunting) and Gate 2 (news) both pass for this pair. If either fails, return no vote. [CF-01, CF-02, NR-18]
2. Read the price pivots and the RSI values at those pivots from TradingView on the task timeframe. If the pattern or a value cannot be read, return verdict `none` (fail closed). [NR-02, NR-01]
3. Short vote: find two pivot highs (NR-02) between `hb_min_bars` and `hb_max_bars` candles apart where the second high is higher than the first and the RSI at the second is lower than the RSI at the first. [FU-12, NR-15, NR-02]
4. Short vote: require the RSI at BOTH pivots to be inside the bearish zone `fut_hidden_bearish_rsi_low` (default 60) to `fut_hidden_bearish_rsi_high` (default 75), inclusive. Outside the zone, return verdict `none`. [FU-12, NR-15]
5. Long vote (mirror, shadow mode): find two pivot lows between `hb_min_bars` and `hb_max_bars` apart where the second low is lower than the first and the RSI at the second is higher than at the first, with RSI between 25 and 40 at BOTH lows. [FU-12, NR-15]
6. Set `direction: short` and `verdict: sell` for step 3-4, or `direction: long` and `verdict: buy` for step 5. Otherwise set `verdict: none`. No partial credit: every condition must be fully true. [FU-12, CF-06]
7. Store every condition with `required`, `actual`, `passed` and `data_time`; the vote counts only if all conditions are still true at release (the orchestrator re-checks with code and rejects failed votes). [CF-06, CF-07, CF-08]
8. Report `invalidation` (the stop) from the values the orchestrator/risk worker supplies. Do not invent an entry price or a stop: report the two pivots, their RSI values and the latest closed price as evidence; the signal engine sets E1 and the futures stop under PR-01 and FU-01/FU-05 (PROPOSED parameters). [FU-01, FU-05, NR-23]
9. Emit one Vote only. A futures signal is created when 3 of the 4 futures skills agree and both gates pass; with 2 or fewer votes, no signal. [CF-05, CF-01, CF-02]

## Output
- A `schemas/vote.schema.json` object with `market: futures`, `style: scalp`, `direction: short` or `long`, `verdict: sell`/`buy`/`none`, `rule_ids` including FU-12 and NR-15, and a short plain-English `reasoning` that includes the standard divergence name.
- `evidence`: the recorded TradingView capture of the two pivots and their RSI values, the number of candles between them, the RSI zone checked, and the `as_of` time. `invalidation`: the stop supplied by the risk worker.
- No signal, no take profits and no order. Take profits (1R/2R/3R) and sizing are added by the signal engine (FU-02 to FU-06).

## Safety
- Signals only. No order placement, wallet or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, a timed-out worker, no valid LLM model, or an unreadable chart. [SY-03]
- Never bypass a captcha or site verification; alarm the owner, stop and fail closed. [AT-12]
- Do not widen the 60-75 / 25-40 RSI zones, relax the pivot rule, give partial credit, or let AI override a failed orchestrator re-check. [CF-06, CF-08]
- A futures signal without a stop is invalid; every entry must have at least three take profits. [FU-01, PR-08, AT-15]
- Every signal carries the disclaimer; never promise or imply profit. Use simple English. [SY-07, AT-31]

## Schemas
- Output: `schemas/vote.schema.json`.
- Task input: `schemas/worker_task.schema.json` (carries `as_of`, the pair and the timeframe).
- Downstream (not written here): `schemas/signal.schema.json`.

## OPEN items
- OPEN — not implemented: the timeframe to use for this futures pattern (no OI id yet; add a question to the owner). The book does not give one for chapter 8 point 2. Use the task's timeframe; do not assume 1H.
- OPEN — not implemented: the exact TradingView indicator/pivot-extraction method (Q-10), pending Phase 0. Do not finalize an independent extraction engine or introduce arbitrary RSI tolerances.
- PROPOSED (flagged, named parameters): `fut_hidden_bearish_rsi_low` = 60, `fut_hidden_bearish_rsi_high` = 75 (NR-15, Q-01 group 3). Owner review required.
- The long mirror is APPROVED as a proposal (D18) and must be tested in shadow mode before it is relied on.
