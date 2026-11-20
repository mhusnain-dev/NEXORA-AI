# Tests — method-engulfing-candle

Static test cases only. No runnable harness exists in this planning pass. Use recorded chart fixtures, never live data. This method is a PROPOSED scalp voter behind a named configuration flag; its own book target is information only.

## AT-02 — full buy setup with the proposal enabled
- **Given** `methods.scalp.engulfing.enabled` is on for review, coin hunting passed, the recorded chart shows an uptrend, price back at a demand zone, and a new bullish engulfing candle (bullish, previous candle bearish, open <= previous close, close > previous open).
- **When** the method runs.
- **Then** it returns a `buy` scalp vote with entry at the engulfing candle's close, `invalidation` below the demand zone, size 30%, and short plain-English reasoning. `invalidation` is the method's own stop, not a futures stop. [AT-02, EN-01, NR-04, NR-06, NR-07, NR-16, PR-05]

## AT-06 — a failed engulfing condition gives no vote
- **Given** an uptrend and price at the demand zone, but the latest candle is not a valid bullish engulfing candle.
- **When** the method checks the candle.
- **Then** it returns `none` with reason "no bullish engulfing at the zone"; no partial credit and no relaxed candle definition. [AT-06, EN-01, NR-06, CF-06]

## AT-02 — proposal disabled gives no vote
- **Given** a chart that otherwise satisfies every buy condition, but `methods.scalp.engulfing.enabled` is `disabled` (the proposed default).
- **When** the method starts.
- **Then** it emits no vote. The method is not treated as an approved rule. [AT-02, EN-01, CF-06]

## AT-14 — book target is information only; approved scalp TPs are main
- **Given** a valid buy setup whose book target sits at, or 1 point (0.1%) below, resistance.
- **When** the vote and downstream signal are built.
- **Then** the book target appears only in `evidence` and `reasoning` as information, while the signal carries the approved scalp take profits 1%, 2%, 3% (entry x 1.01, 1.02, 1.03). The book target never replaces them. [AT-14, EN-01, PR-06]

## AT-02 — uptrend timeframe stays OPEN — not implemented
- **Given** the proposal enabled and a chart that appears to be in an uptrend on the task's timeframe.
- **When** the method evaluates the uptrend.
- **Then** it records the trend state but emits no `buy` vote until the owner fixes the uptrend timeframe. The timeframe is OPEN — not implemented (docs/03 EN-01); do not pick one. [AT-02, EN-01, NR-04]
