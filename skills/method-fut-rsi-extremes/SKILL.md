---
name: method-fut-rsi-extremes
description: Use this skill to vote a futures scalp SHORT when RSI (length 14, close) is between 80 and 90, or LONG when RSI is between 10 and 20, on the 15-minute chart (the maximum timeframe named in the book). Do not use for spot trading, for RSI outside those two exact bands, for 5-minute or 1-minute charts (OPEN, not implemented), to place an order, or when a gate has failed; this skill emits one Vote only and never a signal.
---

# Futures method: RSI extremes

## Source and status
- Source: study book chapter 8 point 3 and point 5 (verbatim in `references/book-ch8-futures.md`), chapter 3.1 (`references/book-3-1-rsi.md`), Correction 12 (`references/book-correction-12-rsi.md`) and `docs/05` "RSI" (`references/docs-05-rsi.md`). Definitions: `docs/04` NR-01 (candles), NR-08 (spot RSI only — not used here). Confirmation: `docs/11` CF-05 (Q-09).
- Status:
  - FU-13 (RSI 80-90 votes short, RSI 10-20 votes long on the 15-minute chart only) is COURSE (study book chapter 8) + APPROVED (Q-12, 2026-11-19). Implement both directions.
  - RSI length 14, source close, is COURSE (docs/05; book 3.1 says the course changes only Style, so length stays at 14). The 70/30/20 chart bands are display lines only, not rules.
  - The book's RSI guide (0-20 strongly oversold, 80-100 strongly overbought) is background; only the exact 80-90 and 10-20 bands from chapter 8 vote. Values outside those bands do not vote (no band is widened).
  - Timeframe 15m is APPROVED (Q-12, 2026-11-19), held as the named configurable parameter `fut_rsi_extremes_timeframe` = `15m`. The 5m and 1m variants stay OPEN — not implemented (OI-04/Q-12); the book's "maximum 15-minute" is a ceiling, not a list.
  - CF-05 and gates CF-01/CF-02 are APPROVED (Q-09). This skill supplies one vote; it never creates a signal.
  - Q-10 (TradingView is the analytical source of truth) applies to how RSI is read (see OPEN items).
- All defaults live in the shared config file, never inline in the skill.

## Data required
- A coin/USDT chart with RSI (14, close) read from TradingView with Playwright on `fut_rsi_extremes_timeframe`. TradingView is the analytical source of truth for the RSI value (owner Q-10); the AI reads and interprets it and applies these rules in plain English. Do not silently substitute an independently calculated RSI value.
- Closed candles only, UTC, evaluated "as of" a candle close (NR-01). Store the RSI value, its read time and a chart capture with the vote for replay. The RSI of the current candle keeps changing until it closes (book Caution 10), so use the latest closed candle.
- Gate results: Gate 1 coin hunting (CF-01, NR-18) and Gate 2 news (CF-02) must both pass.
- Respect the throttle: at most 6 Playwright page loads per minute (`docs/06`). On a login wall, captcha or any hurdle: raise SessionProblem, alarm the owner, stop reading the site and fail closed; never bypass (Q-08 part 2, AT-12, SY-11).

## Steps
1. Confirm Gate 1 (coin hunting) and Gate 2 (news) both pass for this pair. If either fails, return no vote. [CF-01, CF-02, NR-18]
2. Read RSI (length 14, close) on the latest closed candle of `fut_rsi_extremes_timeframe` (default 15m) from TradingView. If the value cannot be read, return verdict `none` (fail closed). [FU-13, NR-01]
3. Short vote: if 80 <= RSI <= 90, set `direction: short` and `verdict: sell`. Do not extend the band above 90. [FU-13]
4. Long vote: if 10 <= RSI <= 20, set `direction: long` and `verdict: buy`. Do not extend the band below 10. [FU-13]
5. If RSI is between the two bands (or exactly on a display line such as 70, 30 or 20 that is outside a voting band), return verdict `none`. No band is widened and no partial credit is given. [FU-13, CF-06]
6. If the requested timeframe is 5m or 1m, do not vote from it: that variant is OPEN — not implemented (OI-04/Q-12). Only the approved 15m timeframe is implemented. [FU-13, OI-04, Q-12]
7. Store every condition with `required`, `actual`, `passed` and `data_time`; the vote counts only if all conditions are still true at release (the orchestrator re-checks with code and rejects failed votes). [CF-06, CF-07, CF-08]
8. Report `invalidation` (the stop) from the values the orchestrator/risk worker supplies. Do not invent an entry price or a stop: report the RSI value, its timeframe, its read time and the latest closed price as evidence; the signal engine sets E1 and the futures stop under PR-01 and FU-01/FU-05 (PROPOSED parameters). [FU-01, FU-05, NR-23]
9. Emit one Vote only. A futures signal is created when 3 of the 4 futures skills agree and both gates pass; with 2 or fewer votes, no signal. [CF-05, CF-01, CF-02]

## Output
- A `schemas/vote.schema.json` object with `market: futures`, `style: scalp`, `direction: short` or `long`, `verdict: sell`/`buy`/`none`, `timeframes` containing the RSI timeframe, `rule_ids` including FU-13, and a short plain-English `reasoning`.
- `evidence`: the recorded TradingView capture of the RSI value, the length (14), the source (close), the timeframe, the `as_of` time and the latest closed price. `invalidation`: the stop supplied by the risk worker.
- No signal, no take profits and no order. Take profits (1R/2R/3R) and sizing are added by the signal engine (FU-02 to FU-06).

## Safety
- Signals only. No order placement, wallet or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, a timed-out worker, no valid LLM model, or an unreadable chart. [SY-03]
- Never bypass a captcha or site verification; alarm the owner, stop and fail closed. [AT-12]
- Do not widen the 80-90 / 10-20 bands, use the spot RSI values, relax a threshold, give partial credit, or let AI override a failed orchestrator re-check. [CF-06, CF-08]
- A futures signal without a stop is invalid; every entry must have at least three take profits. [FU-01, PR-08, AT-15]
- Every signal carries the disclaimer; never promise or imply profit. Use simple English. [SY-07, AT-31]

## Schemas
- Output: `schemas/vote.schema.json`.
- Task input: `schemas/worker_task.schema.json` (carries `as_of` and the pair).
- Downstream (not written here): `schemas/signal.schema.json`.

## OPEN items
- OPEN — not implemented: 5-minute and 1-minute variants (OI-04 / Q-12). Only the approved 15m timeframe is implemented; do not vote from 5m or 1m.
- OPEN — not implemented: the exact TradingView RSI-extraction method (Q-10), pending Phase 0. Do not finalize an independent extraction engine or introduce arbitrary RSI tolerances.
- RESOLVED (Q-12, 2026-11-19): `fut_rsi_extremes_timeframe` = `15m` is approved, not PROPOSED. No owner review flag remains on this value.
- No entry price or stop is invented; the book gives neither for this method.
