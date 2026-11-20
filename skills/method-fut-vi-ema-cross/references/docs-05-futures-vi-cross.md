# docs/05 — Futures VI cross (APPROVED reading: Option B) and EMA (verbatim)

## EMA
alpha = 2 / (n + 1). EMA(t) = alpha x value(t) + (1 - alpha) x EMA(t-1). The first EMA value equals the first source value. Use at least several hundred candles of history so start-up effects settle. Compare with TradingView on at least three coins before trusting the library (see "Validation against TradingView").

## Futures VI cross (APPROVED reading: "Option B")
Two EMAs of the close: EMA(34) and EMA(55). Bearish cross: EMA(34) crosses below EMA(55), so EMA(55) is above EMA(34) after the cross. The Smoothed Heiken Ashi colour is the confirmation: RED for a short. Long mirror: EMA(34) crosses above EMA(55) with GREEN (PROPOSED, part of D18).
Resolved 2026-11-19 (Q-11): the price source is the close (APPROVED) and the cross must be on the latest closed candle (APPROVED, following NR-01 and CF-06). The timeframe is 15 minutes as a named configurable PROPOSED parameter; do not read the cross from an unapproved timeframe.
