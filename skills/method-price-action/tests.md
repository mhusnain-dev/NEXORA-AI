# Tests — method-price-action

Static test cases for the planning pass. Use recorded fixtures only; no live data and no runnable harness exists yet.

## AT-02 / PA-01 to PA-05 — all conditions true gives a buy vote
- **Given** coin hunting and news gates passed, 1D trend up with support drawn, a bullish 1H engulfing candle closing in that support, liquidity valid at 12h, 24h and 48h, 1H RSI 31, and 30m RSI 32.
- **When** the worker evaluates the vote.
- **Then** verdict is `buy`, `entry.price` is the 1H candle close, `conditions` are all `passed: true`, and the rule IDs list PA-01 to PA-05.

## AT-06 / PA-03, NR-13 — 48h liquidity fails
- **Given** the same fixtures as above but the 48h liquidity reading is invalid.
- **When** the worker evaluates the vote.
- **Then** verdict is `none`, no entry is emitted, and PA-03 is recorded as `passed: false`. No partial credit.

## AT-06 / PA-04, NR-08 — exact RSI values only
- **Given** all other checks pass and the 1H RSI reads 27, 33, or "approximately 30" with no exact value.
- **When** the worker evaluates the vote.
- **Then** verdict is `none`. The 27-33 band is not accepted. A reading of 30-32 or 34-35 passes this check.

## AT-17 / PA-06, PA-07, PR-02, PR-03 — E2 and E3 watch levels
- **Given** the main vote passes, 4H RSI 31, all other six DCA-1 points true, a 4H support below price, the five settled DCA-2 points true, and no owner-supplied exact 1D RSI band.
- **When** the worker builds watch levels.
- **Then** E2 is listed at the 4H support with all seven checks (with 4H RSI 34 it is omitted), and E3's 1D RSI sub-check is marked "OPEN — not implemented (Q-06 / OI-10 follow-up)" so E3 is not treated as validated.

## AT-05 / CF-06 — vote no longer true at release
- **Given** a buy vote was produced and, at release re-check, the 1H RSI has moved to 36.
- **When** the orchestrator re-checks key numbers.
- **Then** the vote is dropped and no signal is released; the reason is logged.
