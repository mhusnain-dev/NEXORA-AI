# Tests — method-swing-order-block

Static test cases only. No runnable harness exists in this planning pass. Use recorded fixtures (captured 1D/1W/1M order-block charts, 1M Insider Trend charts and Fear & Greed dial readings), never live data.

## AT-03 — touched order block with all mandatory swing conditions gives a buy vote
- **Given** a coin that passed coin hunting, a valid Bullish Insider Trend, Fear & Greed <= 19, and a drawn order block on the 1D chart whose zone a later candle has touched (its low reached the zone high).
- **When** swing Method 2 runs.
- **Then** it returns a `buy` vote with entry at the zone high sized 30% and take profits at 8%, 9%, 10%, with no stop. [AT-03, SO-01, NR-12, NR-16, PR-05, PR-07, PR-08]

## AT-24 — a Bearish Insider Trend blocks the swing buy
- **Given** a touched order block and Fear & Greed <= 19, but the 1M Insider Trend reading puts price below M2 (Bearish).
- **When** the method applies the mandatory swing filter.
- **Then** it returns `none`; the buy is blocked. A futures short is a note only — this worker never votes on futures. The Insider Trend is a filter only. [AT-24, IT-01, SO-01]

## AT-06 — an untouched or invalid order block gives no vote
- **Given** all mandatory swing conditions pass, but the order block has not been touched (no candle low reached the zone high), and separately a fixture where a candle closed below the zone low.
- **When** the method checks the order block.
- **Then** each fixture returns `none`: no entry before the touch, and a closed-below-low zone is discarded. No partial credit. [AT-06, SO-01, NR-12, CF-06]

## AT-24 — fewer than 18 monthly candles fails closed
- **Given** a coin with fewer than 18 monthly candles, so no Insider Trend reading exists.
- **When** the method tries to read the zone.
- **Then** it returns `none` with no vote; no zone is guessed. [AT-24, IT-01, SY-03, CF-06]

## AT-03 — E2/E3 are conditions, not fixed prices
- **Given** a valid buy vote and a later price fall to a second order block.
- **When** the method reports watch levels E2 and E3.
- **Then** it reports only the conditions (E2 = price falls, invest 30% of the rest; E3 = a second order block, invest 40% of the rest) as watch conditions (RESOLVED — Q-16) and no fixed prices, so no price is invented until each condition is true. Fear & Greed stays a separate mandatory condition with no Method-2-specific number invented. [AT-03, SO-01, NR-20, NR-12, Q-16]
