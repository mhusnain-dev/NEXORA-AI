# Tests — method-hidden-bullish

Static test cases for the planning pass. Use recorded fixtures only; no live data and no runnable harness exists yet.

## AT-02 / HB-01, HB-02, NR-15 — course pattern with RSI 25-40 gives a buy vote
- **Given** coin hunting and news gates passed, 1H two pivot lows 5 candles apart, second price low lower than the first, RSI 30 at the first low and 32 at the second, and 30m RSI 33 with 1H RSI 32.
- **When** the worker evaluates the vote.
- **Then** verdict is `buy`, `entry.price` is the close of the candle confirming the second pivot, and notes contain `course_name: hidden_bullish` and `standard_name: regular_bullish_divergence`.

## AT-06 / HB-01, NR-15 — RSI outside 25-40 fails
- **Given** the same pivot geometry but RSI 45 at the second low.
- **When** the worker evaluates the vote.
- **Then** verdict is `none` and HB-01 is recorded as `passed: false`. RSI 25 and RSI 40 are inside the band.

## AT-06 / HB-01 — opposite line directions fail
- **Given** price makes a lower low but RSI also makes a lower low (both lines point down).
- **When** the worker evaluates the vote.
- **Then** verdict is `none`: the course pattern requires price down with RSI up.

## AT-06 / HB-02 — momentum not positive
- **Given** every HB-01 condition true and 30m RSI equal to 1H RSI.
- **When** the worker evaluates the vote.
- **Then** verdict is `none`; momentum is strictly greater, so equal is false.

## AT-17 / PA-07, PR-03 — E3 1D RSI sub-check not implemented
- **Given** the settled DCA-2 points are true and no exact 1D RSI band has been supplied.
- **When** the worker builds E3.
- **Then** the 1D RSI check is marked "OPEN — not implemented (Q-06 / OI-10 follow-up)" and no numeric 1D RSI check is emitted.
