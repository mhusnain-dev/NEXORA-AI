# Tests — support-market-context

Static test cases only. No runnable harness exists in this planning pass; use recorded fixtures (18 monthly candles, Fear and Greed captures, page captures).

## Test 1 — Insider Trend levels and Bullish zone
- Rule IDs: IT-01, NR-01. Acceptance test: AT-24.
- Given: 18 closed 1M candles with S = 100, R = 300 and price = 220, read from a recorded TradingView capture at a UTC candle close.
- When: the context skill runs.
- Then: levels are S = 100, M2 = 150, M1 = 200, R = 300, price = 220; zone is Bullish (price >= M1); `swing_spot_buy_permitted` is true as a filter result only, with no entry and no vote created.

## Test 2 — Middle zone is allowed with caution, Bearish zone blocks
- Rule IDs: IT-01. Acceptance test: AT-24 (owner decision Q-02/OI-01).
- Given: the same 18 candles with S = 100, R = 300. First price = 180, then price = 140.
- When: the context skill classifies each price.
- Then: 180 gives Middle (M2 <= price < M1) and permits a swing spot BUY with a caution note; 140 gives Bearish (price < M2), blocks a swing spot BUY and points to a futures SHORT. The zone is never reported as an entry signal.

## Test 3 — Fewer than 18 monthly candles
- Rule IDs: IT-01. Acceptance test: AT-24.
- Given: a recorded chart with only 17 monthly candles.
- When: the context skill reads the chart.
- Then: `reading_present` is false, zone and permissions are empty, and no vote is produced. No level is estimated from the shorter window.

## Test 4 — Fear and Greed value, level and triggers
- Rule IDs: FG-01, NR-20, SF-01. Acceptance test: AT-25.
- Given: recorded CoinMarketCap values 19 and then 9, market-wide.
- When: the context skill reports the index.
- Then: 19 maps to Extreme Fear and gives the first-buy condition; 9 gives the DCA condition. The value is reported separately from the Insider Trend zone and no entry price is invented.

## Test 5 — Session problem fails closed
- Rule IDs: SY-03, NW-05, IT-01. Acceptance test: AT-12.
- Given: the TradingView page returns a login wall or verification request in a recorded capture.
- When: the context skill tries to read the 1M chart.
- Then: a `SessionProblem` event is raised, no reading is returned, no vote is produced, and the event is passed to the notifier for a pop-up with sound and a Telegram alert. Nothing bypasses the wall.
