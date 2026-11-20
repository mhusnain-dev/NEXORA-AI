# Tests — support-validator

Static test cases only. No runnable harness exists in this planning pass; use recorded votes, signals and price paths, never live data.

## Test 1 — Shadow mode follows every signal without publishing
- Rule IDs: SY-05. Acceptance test: AT-26.
- Given: three recorded signals with full vote proofs in shadow mode.
- When: the validator processes them.
- Then: none is published as live, and each signal is followed to a recorded outcome (take profit, stop, expiry, withdrawal or news block).

## Test 2 — Outcomes recorded per entry
- Rule IDs: SY-05, PR-08, LG-05. Acceptance test: AT-26.
- Given: a recorded price path where TP1 and TP3 of E1 are hit, E2 is hit and E3 is never reached, then price stops out.
- When: the validator follows the path.
- Then: it records the exact take profits hit per entry, the DCA level hit, the stop hit, the time taken and the drawdown. No hit is inferred or invented.

## Test 3 — Evidence targets reported
- Rule IDs: SY-06. Acceptance test: AT-27.
- Given: a method with 99 completed spot scalp signals and 4 weeks of data, then a 100th signal.
- When: the validator builds the report.
- Then: before the 100th signal the method is not marked reliable; after it, and only with 4 weeks of data, the target is reported as reached. Futures uses 100 and 4 weeks, spot swing 50 and 12 weeks.

## Test 4 — Separate rows per parameter set
- Rule IDs: SY-06, NR-01. Acceptance test: AT-27.
- Given: two recorded runs of the same method with different `watch_arrival_pct` values.
- When: the validator reports results.
- Then: the results appear in two separate parameter-set rows with their skill versions and config values; they are never merged into one reliability verdict.

## Test 5 — Missing price path is unknown, rules are not loosened
- Rule IDs: SY-03, CF-06. Acceptance test: AT-27.
- Given: a signal whose recorded price path stops halfway, and a method short of its target.
- When: the validator reports.
- Then: the outcome is `unknown` and is not counted as a success or a completed signal; no threshold or rule is changed to make the target appear reached.
