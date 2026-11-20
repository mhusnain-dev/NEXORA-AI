# Tests — method-support-rsi

Static test cases only. No runnable harness exists in this planning pass. Use recorded chart and RSI fixtures, never live data. RSI values are the book's EXACT values only; the 27–33 band is dropped.

## AT-02 — on 1D support with RSI 30 gives a buy
- **Given** `methods.scalp.support_rsi.enabled` is on for review, coin hunting passed, price is on the 1D support (inside the zone or within 0.3%), and the support-chart RSI is exactly 30.
- **When** the method runs.
- **Then** it returns a `buy` scalp vote with entry at the close of the confirming candle, size 30%, and reasoning naming the support and RSI 30. [AT-02, SR-01, NR-07, NR-08, NR-16, PR-05]

## AT-06 — RSI 54 on a support gives no buy
- **Given** price is on the 1D support but the RSI on that chart is 54.
- **When** the method checks the confirmation.
- **Then** it returns `none` with reason "RSI 54 is not a good support". No buy on RSI alone. [AT-06, SR-01, NR-08]

## AT-02 — RSI 45–50 shifts to 4H then 1H with exact values
- **Given** price on support with RSI 45 (or 55), and separately 4H RSI 32, and separately 4H RSI 40 with 1H RSI 34.
- **When** the method shifts to the smaller timeframes.
- **Then** 4H RSI 32 gives a `buy` vote (4H values 30, 31, 32, 33); 4H RSI 40 with 1H RSI 34 gives a `buy` vote (1H values 30, 31, 32, 34, 35). The support line stays the same. [AT-02, SR-01, NR-08, NR-16]

## AT-06 — values outside the exact sets fail
- **Given** price on support with RSI 45, 4H RSI 40, and 1H RSI 28 (a value in the dropped 27–33 band).
- **When** the method checks the 1H reading.
- **Then** it returns `none`. RSI 28 is not 30, 31, 32, 34 or 35; the approximate "27–33" band is dropped per Q-06 / Q-01. No approximate threshold is applied. [AT-06, SR-01, NR-08]

## AT-02 — wait away from support, and dual confirmation is required
- **Given** RSI above 50 with price away from support (no smaller timeframes), and separately RSI 30 with price away from support, and separately the proposal flag disabled.
- **When** the method evaluates each fixture.
- **Then** each returns `none` or "wait": dual confirmation (price at support AND a qualifying RSI) is compulsory and support is more important; a disabled proposal emits no vote. [AT-02, SR-01, NR-07, NR-08, CF-06]
