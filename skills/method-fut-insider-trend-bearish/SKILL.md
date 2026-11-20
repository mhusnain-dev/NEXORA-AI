---
name: method-fut-insider-trend-bearish
description: Use this skill to vote a futures scalp SHORT when the Insider Trend reading on the 1M chart is in the full Bearish zone (price < M2), or to vote LONG when it is in the Bullish zone (price >= M1, owner-approved Q-03). It needs 18 monthly candles and an existing reading. Do not use for spot trading, for the Middle zone, for the undefined "ST Bearish" label, for fewer than 18 monthly candles, to place an order, or when a gate has failed; this skill emits one Vote only and never a signal.
---

# Futures method: Insider Trend bearish

## Source and status
- Source: study book chapter 8 point 1 (verbatim in `references/book-ch8-futures.md`), chapter 2.2 (verbatim in `references/book-2-2-insider-trend.md`), Caution 6 (`references/book-caution-6-insider-trend.md`) and `docs/05` "Insider Trend" (`references/docs-05-insider-trend.md`, IT-01). Definitions: `docs/04` NR-01. Confirmation rule: `docs/11` CF-05 (owner answer Q-09).
- Status:
  - FU-11 (Insider Trend Bearish votes short) is COURSE (study book chapter 8). Implement.
  - IT-01 (18 monthly candles, S, M2, M1, R zones) is APPROVED (owner). Implement.
  - Q-04 / OI-01: "ST Bearish" is IGNORED. Only the full Bearish zone (price < M2) votes short. This is an owner decision and overrides the book phrase "bearish or ST bearish".
  - Q-03 / OI-02: the Bullish zone MAY vote long — APPROVED by the owner. Implement as the named configurable parameter `fut_it_bullish_long_enabled` (default `true`), flagged for owner review because OI-02 ties this to the mirror; shadow mode.
  - Middle zone (M2 <= price < M1) is transitional (owner Q-02): no directional vote from this skill.
  - CF-05 (a futures signal needs 3 of the 4 futures skills) and the two gates CF-01/CF-02 are APPROVED (Q-09). This skill supplies one vote; it never creates a signal.
  - Conflict C-01/C-13 do not apply here; the Q-10 architecture applies to the reading method (see OPEN items).
- All defaults live in the shared config file, never inline in the skill.

## Data required
- 1M (monthly) coin/USDT chart read from TradingView with Playwright. TradingView is the analytical source of truth for the reading (owner Q-10); the AI interprets what it displays and applies these rules in plain English. Do not silently substitute an independently calculated value or invent a zone.
- The latest 18 closed monthly candles, UTC, evaluated "as of" a candle close (NR-01); store the raw candle data with the vote for replay. A coin with fewer than 18 monthly candles has no reading (IT-01, book Caution 6).
- The Insider Trend values as read: S (lowest low), R (highest high), price, and the derived M1 and M2. Configurable parameter `it_candle_count` = 18 (APPROVED IT-01). docs/05 proposes `it_include_current_candle` = true, but that conflicts with the APPROVED closed-candles-only rule NR-01; use closed candles only and keep this parameter OPEN (see OPEN items).
- Gate results: Gate 1 coin hunting (CF-01, NR-18) and Gate 2 news (CF-02) must both pass.
- Respect the throttle: at most 6 Playwright page loads per minute (`docs/06`). On a login wall, captcha or any hurdle: raise SessionProblem, alarm the owner, stop reading the site and fail closed; never bypass (Q-08 part 2, AT-12, SY-11).

## Steps
1. Confirm Gate 1 (coin hunting) and Gate 2 (news) both pass for this pair. If either fails, return no vote. [CF-01, CF-02, NR-18]
2. Read the latest 18 closed monthly candles of the coin/USDT pair from TradingView. If the reading is missing, fewer than 18 candles are available, or the page cannot be read, return verdict `none` (fail closed). [IT-01, NR-01]
3. From the 18 candles take S = lowest low and R = highest high. Compute M1 = (S + R) / 2 and M2 = (S + M1) / 2. Report S, M2, M1, R and price as evidence. [IT-01, NR-01]
4. Classify the zone: price >= M1 = Bullish; M2 <= price < M1 = Middle; price < M2 = Bearish. [IT-01, FU-11]
5. If the zone is Bearish, set `direction: short` and `verdict: sell`. Do not vote short from "ST Bearish" or from any other label; that term is ignored (Q-04). [FU-11]
6. If the zone is Bullish and `fut_it_bullish_long_enabled` is true (default true; APPROVED decision Q-03, implemented as a flagged parameter), set `direction: long` and `verdict: buy`. If the parameter is false, return verdict `none`. [FU-11, Q-03]
7. If the zone is Middle, or no zone can be read from the data, return verdict `none`. Middle is transitional and is not a vote. [IT-01, Q-02]
8. Store every condition with `required`, `actual`, `passed` and `data_time`. A vote counts only if every condition is fully true, with no relaxed threshold and no partial credit, and is still true at release (the orchestrator re-checks with code and rejects failed votes). [CF-06, CF-07, CF-08]
9. Report `invalidation` (the stop) from the values the orchestrator/risk worker supplies. Do not invent an entry price or a stop: the book gives no separate futures entry level for this method, so report the Insider Trend levels and the latest closed price as evidence and let the signal engine set E1 and the futures stop under PR-01 and FU-01/FU-05 (PROPOSED parameters). [FU-01, FU-05, NR-23]
10. Emit one Vote only. A futures signal is created by the orchestrator when 3 of the 4 futures skills agree and both gates pass; with 2 or fewer votes, no signal. [CF-05, CF-01, CF-02]

## Output
- A `schemas/vote.schema.json` object with `market: futures`, `style: scalp`, `direction: short` (Bearish) or `long` (Bullish), `verdict: sell`/`buy`/`none`, `timeframes: ["1M"]`, `rule_ids` including FU-11 and IT-01, and a short plain-English `reasoning`.
- `evidence`: the recorded TradingView capture of the 1M Insider Trend, the values S, M2, M1, R and price, the candle count, and the `as_of` time. `invalidation`: the stop supplied by the risk worker (no stop = no valid futures signal).
- No signal, no take profits and no order. Take profits (1R/2R/3R) and sizing are added by the signal engine (FU-02 to FU-06).

## Safety
- Signals only. No order placement, wallet or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, a timed-out worker, no valid LLM model, or an unreadable chart. [SY-03]
- Never bypass a captcha or site verification; alarm the owner, stop and fail closed. [AT-12]
- Do not treat "ST Bearish" as a short vote and do not treat the Middle zone as fully bullish. Do not relax a threshold or give partial credit; AI cannot override a failed orchestrator re-check. [CF-06, CF-08]
- A futures signal without a stop is invalid; every entry must have at least three take profits. [FU-01, PR-08, AT-15]
- Every signal carries the disclaimer; never promise or imply profit. Use simple English. [SY-07, AT-31]

## Schemas
- Output: `schemas/vote.schema.json`.
- Task input: `schemas/worker_task.schema.json` (carries `as_of` and the pair).
- Downstream (not written here): `schemas/signal.schema.json`.

## OPEN items
- OPEN — not implemented: "ST Bearish" (Q-04 / OI-01). The book names it but it has no definition. Ignore it; it never produces a vote.
- OPEN — not implemented: the exact TradingView/Coinglass indicator-extraction method (Q-10), pending the Phase 0 feasibility investigation. Read and interpret what TradingView displays; do not finalize an independent extraction engine or introduce arbitrary tolerances.
- OPEN — not implemented: `it_include_current_candle` (docs/05 PROPOSED true). It conflicts with NR-01 (closed candles only, APPROVED); use closed candles only and add the conflict to `questions/QUESTIONS.md` and `docs/10`. Do not silently choose.
- Configurable parameter, flagged for review: `fut_it_bullish_long_enabled` = true (APPROVED decision Q-03/OI-02, implemented as a named parameter).
- No other rule, threshold or entry price is invented. A futures entry level for this method is not specified in the book; it is set by the orchestrator/signal engine under PR-01 and FU-05, not by this skill.
