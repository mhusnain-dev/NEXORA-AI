---
name: method-fut-vi-ema-cross
description: Use this skill to vote a futures scalp SHORT when EMA(34) crosses below EMA(55) on the latest closed candle and the Smoothed Heiken Ashi colour is RED, or to vote LONG when it crosses above with GREEN (mirror, owner approved as a proposal for shadow mode). Do not use for spot trading, for a stale cross, when the colour confirmation is missing, for an unapproved timeframe or independently calculated indicator, to place an order, or when a gate has failed; this skill emits one Vote only and never a signal.
---

# Futures method: VI EMA cross

## Source and status
- Source: study book chapter 8 point 4 (verbatim in `references/book-ch8-futures.md`), chapter 3.2 (`references/book-3-2-vi.md`), Correction 11 and Caution 8 (`references/book-correction-11-caution-8.md`) and `docs/05` "Futures VI cross (Option B)" plus EMA (`references/docs-05-futures-vi-cross.md`). The Smoothed Heiken Ashi calculation is copied for understanding only in `references/docs-05-smoothed-heiken-ashi.md` (see Q-10 below). Definitions: `docs/04` NR-01 (candles), NR-14 (VI transparent — not a vote rule here). Confirmation: `docs/11` CF-05 (Q-09).
- Status:
  - FU-14 (EMA(34)/EMA(55) cross with VI colour confirmation) is APPROVED — owner Option B (D19). The book's "VI 55 crossing 34" and Correction 11 ("VI is the Smoothed Heiken Ashi indicator, not an EMA") conflict; the owner decision wins (conflict C-01). Implement: EMA(34) and EMA(55) of the close cross, confirmed by the Smoothed Heiken Ashi colour.
  - Short vote: EMA(34) crosses below EMA(55) and the Smoothed Heiken Ashi colour is RED. APPROVED. Implement.
  - Long vote (mirror): EMA(34) crosses above EMA(55) and the colour is GREEN. PROPOSED (part of D18; owner approved it as a proposal). Implement as the named configurable parameter `fut_vi_long_mirror_enabled` = `true`, flagged for review, shadow mode.
  - EMA periods 34 and 55 are APPROVED (D19). Price source `close` is APPROVED (Q-11, 2026-11-19) and is a named configurable parameter `fut_vi_ema_source` = `close`.
  - The cross is counted at the latest closed candle — APPROVED (Q-11); parameter `fut_vi_cross_lookback_candles` = `1`. A larger lookback is not implemented (OI-03/Q-11).
  - Timeframe: **15 minutes**, a named configurable PROPOSED parameter `fut_vi_ema_timeframe` = `15m` (Q-11). Do not read the cross from an unapproved timeframe.
  - CF-05 and gates CF-01/CF-02 are APPROVED (Q-09). This skill supplies one vote; it never creates a signal.
  - Q-10 (TradingView is the analytical source of truth) applies: the EMA cross and the VI colour must be read from TradingView. Do not build or substitute an independent indicator engine as a replacement (conflicts C-13/C-14). The copied calculation is reference only.
- All defaults live in the shared config file, never inline in the skill.

## Data required
- A coin/USDT chart from TradingView read with Playwright. TradingView is the analytical source of truth for the EMA values, the cross and the Smoothed Heiken Ashi colour (owner Q-10); the AI interprets what it displays and applies these rules in plain English. Never silently substitute an independently calculated EMA, cross or VI colour.
- Two EMAs of the close: EMA(34) and EMA(55), read on the same chart/timeframe. EMA definition in `docs/05` is reference only. Closed candles only, UTC, evaluated "as of" a candle close (NR-01); store the chart capture and the two EMA values with the vote for replay.
- The Smoothed Heiken Ashi ("VI") colour at the cross candle: RED for the short, GREEN for the long mirror. Colours are read as TradingView displays them; do not invent a state. Heikin Ashi open/close are not traded prices, so entries come from the normal price chart (book Caution 8).
- Gate results: Gate 1 coin hunting (CF-01, NR-18) and Gate 2 news (CF-02) must both pass.
- Respect the throttle: at most 6 Playwright page loads per minute (`docs/06`). On a login wall, captcha or any hurdle: raise SessionProblem, alarm the owner, stop reading the site and fail closed; never bypass (Q-08 part 2, AT-12, SY-11).

## Steps
1. Confirm Gate 1 (coin hunting) and Gate 2 (news) both pass for this pair. If either fails, return no vote. [CF-01, CF-02, NR-18]
2. Read EMA(34) and EMA(55) of `fut_vi_ema_source` (default `close`) and the Smoothed Heiken Ashi colour from the latest closed candle on TradingView. If any value is missing or unreadable, return verdict `none` (fail closed). [FU-14, NR-01]
3. Confirm a fresh cross at the latest closed candle: on the previous closed candle EMA(34) was >= EMA(55), and on the latest closed candle EMA(34) is < EMA(55). A cross older than `fut_vi_cross_lookback_candles` = 1 does not vote. [FU-14, NR-01]
4. Short vote: if the cross in step 3 is bearish and the VI colour at the cross candle is RED, set `direction: short` and `verdict: sell`. If the colour is not RED, return verdict `none`. [FU-14]
5. Long vote: if EMA(34) crossed above EMA(55) at the latest closed candle, the VI colour is GREEN, and `fut_vi_long_mirror_enabled` is true (default true, PROPOSED/shadow), set `direction: long` and `verdict: buy`. Otherwise return verdict `none`. [FU-14, D18]
6. Do not use an independently calculated EMA, cross or VI colour in place of the TradingView reading, and do not read the cross from a timeframe other than the 15m parameter (Q-11). [Q-10, OI-03, Q-11]
7. Store every condition with `required`, `actual`, `passed` and `data_time`; the vote counts only if all conditions are still true at release (the orchestrator re-checks with code and rejects failed votes). [CF-06, CF-07, CF-08]
8. Report `invalidation` (the stop) from the values the orchestrator/risk worker supplies. Do not invent an entry price or a stop: report both EMA values, the cross candle, the VI colour, the latest closed price and the chart capture as evidence; the signal engine sets E1 and the futures stop under PR-01 and FU-01/FU-05 (PROPOSED parameters), on the normal price chart. [FU-01, FU-05, NR-23, C-12]
9. Emit one Vote only. A futures signal is created when 3 of the 4 futures skills agree and both gates pass; with 2 or fewer votes, no signal. [CF-05, CF-01, CF-02]

## Output
- A `schemas/vote.schema.json` object with `market: futures`, `style: scalp`, `direction: short` or `long`, `verdict: sell`/`buy`/`none`, `timeframes` containing the chart timeframe, `rule_ids` including FU-14, and a short plain-English `reasoning`.
- `evidence`: the recorded TradingView capture, EMA(34) and EMA(55) on the previous and cross candles, the VI colour at the cross candle, the `as_of` time and the latest closed price. `invalidation`: the stop supplied by the risk worker.
- No signal, no take profits and no order. Take profits (1R/2R/3R) and sizing are added by the signal engine (FU-02 to FU-06).

## Safety
- Signals only. No order placement, wallet or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, a timed-out worker, no valid LLM model, or an unreadable chart. [SY-03]
- Never bypass a captcha or site verification; alarm the owner, stop and fail closed. [AT-12]
- Do not count a stale cross, ignore a missing colour confirmation, widen the parameters, relax a threshold, give partial credit, or let AI override a failed orchestrator re-check. [CF-06, CF-08]
- A futures signal without a stop is invalid; every entry must have at least three take profits. [FU-01, PR-08, AT-15]
- Every signal carries the disclaimer; never promise or imply profit. Use simple English. [SY-07, AT-31]

## Schemas
- Output: `schemas/vote.schema.json`.
- Task input: `schemas/worker_task.schema.json` (carries `as_of`, the pair and the timeframe).
- Downstream (not written here): `schemas/signal.schema.json`.

## OPEN items
- RESOLVED (Q-11, 2026-11-19): price source = close and cross age = latest closed candle. Implement as approved.
- OPEN — not implemented: the exact TradingView indicator-reading method (Q-10), pending the Phase 0 feasibility investigation. Do not finalize an independent extraction engine, introduce arbitrary EMA/colour tolerances, or silently substitute a calculated value.
- PROPOSED (flagged, named parameters): `fut_vi_ema_timeframe` = `15m` (Q-11), `fut_vi_long_mirror_enabled` = true (D18, shadow mode). The price source and lookback are APPROVED, not PROPOSED. Owner review of the PROPOSED parameters required.
- No entry price or stop is invented; the book gives neither for this method.
