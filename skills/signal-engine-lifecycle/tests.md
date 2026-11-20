# Tests — signal-engine-lifecycle

Static artifacts only. Use recorded fixtures (votes, exchange lists, sizing values), never live data. No runnable harness exists in this planning pass.

## AT-14 — every entry has three take profits

- **Given** a confirmed spot scalp signal with E1, E2 and E3 built from recorded votes.
- **When** the signal object is built.
- **Then** each of the three entries has at least 3 take profits at entry x 1.01, x 1.02 and x 1.03; sizes are 30 / 30 / 40 percent only. [AT-14, PR-05, PR-06, PR-08, NR-16]

## AT-14 — swing take profits

- **Given** a confirmed spot swing signal.
- **When** the signal object is built.
- **Then** each entry has at least 3 take profits at entry x 1.08, x 1.09 and x 1.10, and the method's own book target is information only. [AT-14, PR-07, PR-08]

## AT-15 — futures fields are complete

- **Given** a confirmed futures signal with a stop, sizing and a liquidation value from `support-risk-sizing` (exact price under FU-10, or the flagged 2x estimate as fallback).
- **When** the signal object is built and validated.
- **Then** it has `stop_loss`, `futures.risk_pct` <= 1% by default (never above 5%), `futures.leverage` <= 5 by default (never above 20), isolated margin, take profits at 1R / 2R / 3R with closes 40 / 30 / 30 per entry, `stop_after_tp1` = `break_even`, and the liquidation distance is at least 2x the stop distance. No stop-distance cap is applied (NR-23 5% removed — AT-39). [AT-15, FU-01, FU-02, FU-03, FU-04, FU-10, FU-06, LG-06, FU-08, AT-38]

## AT-15 — futures signal without a stop is rejected

- **Given** a confirmed futures request whose vote has no stop price.
- **When** the engine builds the signal.
- **Then** it rejects the request with a plain-English reason, creates no signal, and logs the rejection. [AT-15, FU-01, SY-03]

## AT-16 / AT-31 — exchange order, sizes and disclaimer

- **Given** a pair listed on Binance, Bybit, Bitget and OKX, with all other fields valid.
- **When** the signal object is built.
- **Then** `exchanges` is ordered Binance, Bybit, Bitget, OKX, sizes are percentages only, the disclaimer is present, and the object passes `schemas/signal.schema.json`. [AT-16, AT-31, PR-10, Q-23, PR-05, SY-07]

## AT-33 / AT-26 — expiry and state changes

- **Given** a signal in shadow mode that reaches 2 candles of the trigger timeframe without a fill, and a vote that stops being true before entry in a second fixture.
- **When** expiry and the release re-check run.
- **Then** the first signal's status becomes `expired`, the second becomes `withdrawn`, both outcomes are recorded for the Validator, and neither is published live. [AT-33, AT-26, PR-11, NR-17, CF-06, SY-05]
