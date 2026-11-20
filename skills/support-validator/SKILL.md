---
name: support-validator
description: Use when a vote, signal or completed trade must be recorded and followed to its real outcome, when shadow mode results are reported, or when evidence targets per method and parameter set are checked. Do not use to generate a signal, to loosen a rule so counts rise, or to declare a method reliable before its target is reached.
---

# Support: validator

## Source and status
- `docs/02_architecture.md` (signal life, confirmation rule), `docs/01_project_brief.md` D21, `docs/09_acceptance_tests.md` AT-26 and AT-27, `docs/11_traceability_matrix.md` (SY-05, SY-06, CF-07), study book Cautions 1 and 17. Verbatim extracts: `references/reference-validator.md`.
- Status: APPROVED (SY-05 shadow mode first, and the evidence targets approved by the owner on 2026-11-19 under Q-07). Note: `docs/11` still labels SY-06 PROPOSED; the owner's approval wins and the matrix should be updated outside this skill folder.
- No method is called reliable until its evidence target is reached. The rules are never loosened to produce more signals.

## Data required
- Every vote (scan id, worker, rule IDs, numbers, verdict) and every signal (all entries, take profits, stop, parameter set).
- The real price path after release, from closed candles in UTC, stored as raw data for replay.
- Recorded outcomes: which take profits were reached per entry, whether E2/E3 DCA levels were hit, whether the stop was hit, expiry, withdrawal, news block, time taken and drawdown.
- Evidence targets: spot scalp 100 completed signals and 4 weeks; futures 100 and 4 weeks; spot swing 50 and 12 weeks.
- Shadow-mode flag and a parameter-set label (skill version plus configuration values).

## Steps
1. Record every vote and signal with its numbers, rule IDs, timestamps and raw source data, so any decision can be replayed. [SY-05, CF-07, NR-01]
2. In shadow mode, publish no signal as live. Still follow every recorded signal all the way to its outcome. [SY-05]
3. Follow the real price path on closed candles in UTC. Record which take profits were reached for each entry, which DCA levels were hit, whether the stop was hit, and the close state (take profit, stop, expiry, withdrawal or news block). [PR-08, LG-05, SY-05]
4. Record the time taken from signal to close and the drawdown, measured from the relevant entry or weighted average. [SY-05]
5. Report per method and per parameter set. Keep different skill versions or configuration values in separate rows; never merge them. [SY-06]
6. Check the evidence targets and report whether each is reached: 100 signals and 4 weeks for spot scalp, 100 and 4 weeks for futures, 50 and 12 weeks for spot swing. Do not mark a method reliable before both numbers are met (tested by AT-27). [SY-06]
7. Count how often the confirmation rule is actually met. Do not relax or reinterpret a rule to raise the count. [CF-06]
8. If price-path data are missing, mark the outcome `unknown` and do not count it as a success or a completed signal. Fail closed. [SY-03]
9. Show the report in the Performance page of the web app (login required). Never promise or imply profit. [SY-01, SY-07]

## Output
`records` (one per vote and signal, with outcome data) and `report` with `per_method`, `per_parameter_set`, `targets_reached` and `reliable` (true or false per method), plus `rule_ids`. No vote and no signal are created here.

## Safety
- Signals only. No order placement, wallet or withdrawal.
- Use recorded data and fixtures, not live guesses. Never invent an outcome, a price path or a take-profit hit.
- Fail closed on missing data; keep raw data per vote for replay.
- Never promise or imply profit. Use simple English. Never log a secret, cookie or session file.

## Schemas
- Inputs: `schemas/vote.schema.json`, `schemas/signal.schema.json`, `schemas/worker_task.schema.json`.
- No dedicated validator-report schema is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- Outcome replay depends on TradingView and Coinglass readings whose extraction method is OPEN — not implemented (Q-10, OI-16). Record the limitation; do not silently substitute an independently calculated value.
- No dedicated report schema is specified (not specified).
