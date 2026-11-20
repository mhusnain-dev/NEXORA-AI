# Tests — method-sentiment

Static test cases for the planning pass. Use recorded page captures and candle fixtures only; no live data and no runnable harness exists yet.

## AT-02 / SE-01 to SE-05 — all checks pass, buy at the first support line
- **Given** gates passed; a recorded Coinglass 1H RSI heatmap reads 24; the TradingView Technicals Summary reads Strong Sell on both 1H and 4H (1D Buy); a support line sits below price and a second line sits at the liquidation-heatmap price; the 1H recheck still reads Strong Sell; and basic price action is present.
- **When** the worker evaluates the vote.
- **Then** SE-01 to SE-05 are recorded `passed: true`; verdict is `buy` and `entry.price` = first support line high + 0.1% (NR-16). The liquidation-heatmap line is kept as evidence only and is never used as the entry reference (Q-13). [AT-02, SE-01, SE-02, SE-03, SE-04, SE-05, NR-16, Q-13]

## AT-12 / SE-01 — Coinglass heatmap unreadable raises SessionProblem
- **Given** a recorded fixture where the Coinglass RSI heatmap returns a login wall instead of a 1H RSI value.
- **When** the worker tries to read the RSI.
- **Then** it raises `SessionProblem`, alarms the owner, stops using the site and emits no vote. It never bypasses the hurdle and never guesses an RSI value. [AT-12, SE-01, NR-13, Q-08 part 2, SY-03]

## AT-06 / SE-02, C-05 — 4H rating not Strong Sell
- **Given** the 1H Technicals Summary reads Strong Sell but the 4H Summary reads Neutral on the recorded fixture.
- **When** the worker reads the two ratings.
- **Then** verdict is `none` and SE-02 is `passed: false`. "Strong Sell" means the TradingView technical rating, not a supply zone; an unreadable rating is not treated as Strong Sell. [AT-06, SE-02, C-05]

## AT-13 / SE-02, Q-10 — TradingView unreadable, no calculated fallback
- **Given** a recorded fixture where the TradingView Technicals Summary cannot be read when the rating is needed.
- **When** the worker needs the SE-02 rating.
- **Then** it does not substitute a Binance-calculated rating and does not set `fallback_used` to a calculated value; the fallback is OPEN — not implemented (Q-10). It raises SessionProblem and fails closed with no vote. [AT-13, SE-02, Q-10, SY-03]

## AT-06 / SE-05, Q-13 — price action absent and the panic variant is skipped
- **Given** all sentiment readings pass but basic price action is absent at the level; a second fixture shows the book's "massive selling panic" wording.
- **When** the worker evaluates each fixture.
- **Then** the first gives verdict `none` with SE-05 `passed: false`; the second adds no "massive selling panic" buy rule because the owner chose to skip it (Q-13 part 2) — it has no numeric definition. [AT-06, SE-05, NR-09, Q-13]
