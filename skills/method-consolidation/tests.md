# Tests — method-consolidation

Static test cases only. No runnable harness exists in this planning pass. Use recorded chart fixtures, never live data. The method's own sell level is information only.

## AT-02 — full consolidation setup with the proposal enabled
- **Given** `methods.scalp.consolidation.enabled` is on for review, coin hunting passed, and the recorded chart shows consolidation with an engulfing support at the bottom, an engulfing resistance at the top, a middle real-resistance line, and price come to the support.
- **When** the method runs.
- **Then** it returns a `buy` scalp vote with entry at the support price, size 30%, and reasoning naming the consolidation, support and two resistance lines. The method's own sell level (1 point / 0.1% below resistance) is recorded as information only. [AT-02, CO-01, NR-04, NR-06, NR-10, NR-07, NR-16, PR-05, PR-06]

## AT-06 — a trending market gives no vote
- **Given** the proposal enabled and a chart in an uptrend or downtrend by the pivot rule (higher highs/higher lows or the mirror).
- **When** the method checks the trend state.
- **Then** it returns `none`; the consolidation method is not used in a trending market. [AT-06, CO-01, NR-04]

## AT-06 — a missing middle real-resistance line gives no vote
- **Given** consolidation and engulfing support/resistance are present, but only one pivot high exists between the lines (no cluster of two pivot highs within 0.3%, each followed by a close below the level).
- **When** the method tries to draw the middle resistance.
- **Then** it returns `none`; the real-resistance pattern fails. No partial credit. [AT-06, CO-01, NR-10, NR-02, CF-06]

## AT-06 — price not at support gives no vote
- **Given** a fully drawn consolidation with support and both resistance lines, but price is away from the support (outside the zone and further than 0.3%).
- **When** the method checks price position.
- **Then** it returns `none`; there is no entry before price reaches the support. [AT-06, CO-01, NR-07]

## AT-14 — book sell level is information only; approved scalp TPs are main
- **Given** a valid buy vote whose book sell level is 1 point below the resistance line.
- **When** the downstream signal is built.
- **Then** the book sell level appears only in `evidence` and `reasoning` as information, while the signal carries the approved scalp take profits 1%, 2%, 3% (entry x 1.01, 1.02, 1.03). A disabled proposal flag emits no vote. [AT-14, CO-01, PR-06, CF-06]
