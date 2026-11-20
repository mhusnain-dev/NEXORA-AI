# Tests — support-risk-sizing

Static test cases only. No runnable harness exists in this planning pass; use recorded entry, stop and ATR fixtures, never live data.

## Test 1 — Spot sizes and take profits
- Rule IDs: PR-05, PR-08, NR-16. Acceptance test: AT-14.
- Given: a confirmed scalp spot signal with E1, E2, E3.
- When: the sizing skill runs.
- Then: sizes are 30%, 30%, 40% shown as percentages only, and each entry has three take profits at entry x 1.01, x 1.02, x 1.03. No dollar amount is invented.

## Test 2 — Futures stop, risk, leverage and liquidation checks pass
- Rule IDs: FU-01, FU-02, FU-03, FU-04, NR-23. Acceptance test: AT-15.
- Given: a recorded futures setup with entry 100, stop 97, ATR(14) = 6, `risk_pct` 1%, `leverage_cap` 5 and isolated margin; the estimated liquidation distance is at least 2 x the stop distance.
- When: the sizing skill computes the checks.
- Then: stop is present and beyond the nearest zone by 0.5 x ATR; `risk_pct` is 1% (not above 5%), leverage is at or below 5 (never above 20), margin mode is isolated, the liquidation check passes, and `checks_passed` is true.

## Test 3 — Futures signal without a stop is rejected
- Rule IDs: FU-01, PR-08. Acceptance test: AT-15.
- Given: a futures signal with no stop price.
- When: the sizing skill validates it.
- Then: the signal is rejected. No size, leverage or take profit is added and no order is created.

## Test 4 — Combined risk with all entries filled
- Rule IDs: FU-05, FU-06. Acceptance test: AT-15.
- Given: three futures entries sized 50%, 30%, 20%, all before the stop, with 1R, 2R, 3R take profits and 40/30/30 closes.
- When: the sizing skill computes risk.
- Then: the combined risk is calculated as if every entry fills and the stop is hit, and each entry still has at least three take profits. The 50/30/20 and 40/30/30 values carry a PROPOSED flag.

## Test 5 — percentages only; account size is not invented
- Rule IDs: FU-02, SY-03. Acceptance test: AT-15.
- Given: a futures signal with a resolved sizing approach (Q-18/OI-15: percentages only).
- When: the sizing skill handles the signal.
- Then: `risk_pct` and size are shown as percentages, no account balance is read or guessed, and no live futures signal carries a dollar size. The read-only balance is not used here (it stays with Loss Guard). No maximum stop-distance cap is applied (NR-23 5% removed — AT-39).

## Test 6 — AT-38 / FU-10 — exact liquidation from official Binance data
- **Given** a recorded official Binance maintenance-margin tier fixture for the pair and a futures setup with entry, stop and ATR.
- **When** the risk worker computes liquidation.
- **Then** it uses the official tiers to produce an exact liquidation price, captures evidence (source, read method, timestamp, symbol, tier data) and caches within one scan keyed by `as_of`, never across scans. With `futures_liquidation_read_method` = `playwright` (default), page loads stay ≤6/min (SY-11). With `binance_readonly_api`, the read-only key is used from env vars only, no secret is logged, and no endpoint or field is invented. `liquidation_source` records the official source and no fallback flag is set. [AT-38, FU-10, SY-11]

## Test 7 — AT-38 / FU-10 — missing/stale/ambiguous source uses flagged 2x fallback
- **Given** recorded cases where the official tier reading is missing, stale, unreadable or ambiguous, and a session-hurdle case.
- **When** the risk worker computes liquidation.
- **Then** the exact price is UNVERIFIED and not shown; `liquidation_source` = `estimate`, `liquidation_price` carries the PROPOSED 2x-stop estimate, and `flags` includes "estimate, not exact". The signal can still be released because no threshold is relaxed. A session hurdle raises `SessionProblem` and uses the same flagged fallback. No formula, tier table or URL is invented. [AT-38, FU-10, FU-04, AT-12]

## Test 8 — AT-39 — no stop-distance cap; risk-per-trade cap still enforced
- **Given** a futures signal whose stop distance is greater than 5% with `risk_pct` = 1%.
- **When** the sizing skill validates it.
- **Then** it is not rejected for the stop distance (no `stop_max_pct` cap; NR-23 5% removed); the signal is rejected only if `risk_pct` exceeds 5% (FU-02). [AT-39, NR-23, FU-02, AT-15]

## Test 9 — AT-38 — both read methods share the same fail-closed behaviour
- **Given** the same recorded tier fixture, first with `futures_liquidation_read_method` = `playwright` and then `binance_readonly_api`, plus a missing/stale case for each method.
- **When** the risk worker computes liquidation in each case.
- **Then** both methods produce the same exact price and the same evidence shape (with the read method recorded). Both UNVERIFIED cases hide the exact price and use the flagged 2x estimate with no threshold relaxed. The CoinGlass heatmap and CoinMarketCap fields are never substituted for the exact price. [AT-38, FU-10, FU-04, NR-13]
