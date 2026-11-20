# Tests — method-swing-fear-greed

Static test cases only. No runnable harness exists in this planning pass. Use recorded fixtures (captured 1M Insider Trend charts and Fear & Greed dial readings), never live data.

## AT-25 — first buy at index 19, then the DCA condition at 9
- **Given** a coin that passed coin hunting with a valid Bullish Insider Trend, a recorded Fear & Greed reading of 19, and then a later reading of 9.
- **When** the swing Fear & Greed method runs on each reading.
- **Then** at 19 it reports a `buy` vote at the current price sized 30% of capital with take profits at 8%, 9%, 10%; at 9 it reports the DCA condition (a further 30%). No stop is emitted. [AT-25, SF-01, NR-20, FG-01, PR-05, PR-07, PR-08]

## AT-24 — Insider Trend zone permits or blocks the swing buy
- **Given** 18 monthly candles with price at or above M1 (Bullish), and separately a fixture with price between M2 and M1 (Middle), and separately one with price below M2 (Bearish). Fear & Greed is <= 19 in each case.
- **When** the method classifies the Insider Trend zone.
- **Then** Bullish and Middle each permit a swing spot buy (Middle is recorded as transitional, with caution); Bearish blocks the buy and gives `none`. A futures short is only a note — this worker never votes on futures. The Insider Trend is a filter only, never an entry by itself. [AT-24, IT-01, SF-01, CH-06]

## AT-06 — a failed mandatory condition gives no vote
- **Given** a valid Bullish Insider Trend and coin hunting passed, but the recorded Fear & Greed index is 22 (not <= 19).
- **When** the method evaluates the conditions.
- **Then** it returns verdict `none` with the reason "Fear & Greed above 19"; no partial credit, no relaxed threshold. [AT-06, SF-01, NR-20, CF-06]

## AT-24 — fewer than 18 monthly candles fails closed
- **Given** a coin with only 15 monthly candles, so no Insider Trend reading exists.
- **When** the method tries to read the zone.
- **Then** it returns `none` with no vote. No zone is guessed and no entry is invented. [AT-24, IT-01, SY-03, CF-06]

## AT-25 — E2 is a condition, not a fixed price
- **Given** Fear & Greed reaches 9 and the DCA condition is true.
- **When** the method reports watch level E2.
- **Then** it reports only the condition "index <= 9" as a watch condition (RESOLVED — Q-16) and no fixed price, so no price is invented until the condition is true. [AT-25, SF-01, NR-20, Q-16]
