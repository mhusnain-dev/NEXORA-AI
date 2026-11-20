# Tests — method-vi-smoothed-ha

Static test cases for the planning pass. Use recorded fixtures only; no live data and no runnable harness exists yet.

## AT-02 / VI-03, VI-04, NR-21 — cross with VI green gives a buy vote
- **Given** gates passed, 1D and 1H trend up, RSI was 48 and crossed up through 55, the cross candle's VI state is GREEN, and 30m RSI is strictly greater than the read RSI.
- **When** the worker evaluates the vote.
- **Then** verdict is `buy`, `entry.price` is the close of the signal candle on the normal price chart, and the rule IDs include VI-03, VI-04 and NR-21.

## AT-06 / VI-03 — cross while VI is red fails
- **Given** the same fixtures but the cross candle's VI state is RED with no transparent-after-red sequence.
- **When** the worker evaluates the vote.
- **Then** verdict is `none` and VI-03 is `passed: false`.

## AT-23 / VI-02, NR-14, NR-21 — transparent-after-red sequence
- **Given** a recorded series where the cross candle is TRANSPARENT with body_ratio 0.008, the previous candle is RED, and a transparent candle sits between a red and a green candle within the last 6 candles.
- **When** the worker reads the VI states.
- **Then** the cross passes VI-03. A body_ratio of 0.5 is not TRANSPARENT and is classified RED or GREEN by colour.

## AT-05 / CF-06 — VI colour changes before release
- **Given** a buy vote was produced and the VI state at release is RED instead of GREEN.
- **When** the orchestrator re-checks key numbers.
- **Then** the vote is dropped and no signal is released; the reason is logged.

## AT-06 / VI-04 — trend or momentum fails
- **Given** 1D trend up but 1H trend not up, or 30m RSI equal to the main RSI.
- **When** the worker evaluates the vote.
- **Then** verdict is `none` with the failing condition recorded as `passed: false`.
