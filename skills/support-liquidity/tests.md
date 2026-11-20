# Tests — support-liquidity

Static test cases only. No runnable harness exists in this planning pass; use recorded Coinglass page captures and fixtures, never live data.

## Test 1 — Valid support at all three ranges
- Rule IDs: NR-13, PA-03. Acceptance test: AT-02.
- Given: a marked support at 100, a recorded heatmap capture where the level (+/- 0.3%) sits in the top third of the colour scale and shows 2,500,000 USD on each of 12h, 24h and 48h.
- When: the liquidity skill checks the three requested ranges.
- Then: `valid` is true, with one data entry per range including the source reference, and the caller may use the result as a passed condition.

## Test 2 — 48-hour check fails
- Rule IDs: NR-13, PA-03, SY-03. Acceptance test: AT-02.
- Given: the same fixture, but the 48h capture shows the level outside the top third.
- When: the price-action method asks for 12h, 24h and 48h.
- Then: `valid` is false and PA-03 has no passed condition. No partial credit is given for the two passing ranges.

## Test 3 — Amount below one million
- Rule IDs: NR-13. Acceptance test: AT-02.
- Given: a fixture where the level is in the top third on 12h but the displayed amount is 900,000 USD.
- When: the liquidity skill applies the numeric test.
- Then: `valid` is false. The skill does not round the amount up or relax the threshold.

## Test 4 — Session problem returns no result
- Rule IDs: SY-03, NW-05, NR-13. Acceptance test: AT-12.
- Given: a recorded Coinglass page that asks for verification.
- When: the liquidity skill tries to read the heatmap.
- Then: a `SessionProblem` event is raised, no result is returned, the dependent workers stop voting, and no captcha or verification is bypassed.

## Test 5 — Reading method stays marked OPEN
- Rule IDs: SY-04, NR-13. Acceptance test: AT-02.
- Given: a fixture that can only be read as an image and no Phase 0 decision on the reading method.
- When: the skill returns its data object.
- Then: `reading_method` says "OPEN — not implemented", no colour zone or amount is invented, and the result is not used to pass a vote.
