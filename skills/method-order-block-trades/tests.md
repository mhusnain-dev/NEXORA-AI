# Tests — method-order-block-trades

Static test cases only. No runnable harness exists in this planning pass. Use recorded chart fixtures, never live data. "FVG line" is the course's resistance line, not the standard fair-value gap; the book's own targets are information only.

## AT-02 — Trade 1 retest of the FVG line gives a buy
- **Given** `methods.scalp.order_block_trades.enabled` is on for review, coin hunting passed, a valid order block was drawn, the course's FVG line is drawn from the latest pivot-high cluster price has closed above, and price returns to within 0.3% of that line from above.
- **When** the method runs.
- **Then** it returns a `buy` scalp vote naming Trade 1, with entry at the touched FVG line and size 30%. The book's 1–3% (1D) / 1% (1H) targets are information only. [AT-02, OT-01, NR-11, NR-07, NR-16, PR-05, PR-06]

## AT-02 — Trade 2 touch of the order block gives a buy
- **Given** a valid drawn order block and price drops so a candle's low reaches the zone high, while the FVG line has not been retested.
- **When** the method checks Trade 2.
- **Then** it returns a `buy` scalp vote naming Trade 2 with entry at the touched order-block zone high. [AT-02, OT-01, NR-12, NR-16]

## AT-06 — neither level touched gives no vote
- **Given** a valid order block and FVG line, but price has neither come within 0.3% of the FVG line from above nor reached the order-block zone high.
- **When** the method checks for a trigger.
- **Then** it returns `none`; there is no entry before a retest. No partial credit. [AT-06, OT-01, NR-11, NR-12, CF-06]

## AT-06 — invalid order block and non-course FVG give no vote
- **Given** a fixture where a candle closed below the order-block zone low (invalidating it), and separately a level that is a standard fair-value gap rather than the course's resistance line from a pivot-high cluster.
- **When** the method validates the levels.
- **Then** each fixture returns `none` with no vote. The standard fair-value-gap definition is never implemented. [AT-06, OT-01, NR-12, NR-11, NR-10, CF-06]

## AT-14 — book targets are information only
- **Given** a valid buy vote from Trade 1 or Trade 2 with the book target at 1–3% on the 1D chart or 1% on the 1H chart.
- **When** the downstream signal is built.
- **Then** the book targets appear only in `evidence` and `reasoning` as information, while the signal carries the approved scalp take profits 1%, 2%, 3% (entry x 1.01, 1.02, 1.03). A disabled proposal flag emits no vote. [AT-14, OT-01, PR-06, CF-06]
