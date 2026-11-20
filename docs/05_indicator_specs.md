# 05. Indicator specifications

TradingView is the analytical source of truth for indicator values, states and chart levels (Q-10 / C-13). Read its displayed values through Playwright on **closed candles only**, in UTC; code calculates risk/sizing maths from the values it reads and never silently substitutes an independently calculated indicator value or invents a state. A result is evaluated "as of" a candle close time (see `schemas/worker_task.schema.json`). The calculation notes below describe what the indicators mean; they are not a replacement engine.

## EMA
alpha = 2 / (n + 1). EMA(t) = alpha x value(t) + (1 - alpha) x EMA(t-1). The first EMA value equals the first source value. Use at least several hundred candles of history so start-up effects settle. Compare with TradingView on at least three coins before trusting the library (see "Validation against TradingView").

## RSI (COURSE: length 14, source close)
Wilder smoothing (RMA). Up = max(change, 0), Down = max(-change, 0). RS = RMA(Up, 14) / RMA(Down, 14). RSI = 100 - 100 / (1 + RS). The owner's chart shows "RSI 14 close", so the length is 14. The chart bands 70, 30 and 20 are display lines only.

## Smoothed Heiken Ashi Candles ("VI") - exact calculation (source code supplied by the owner)

Original Pine code (defaults len = 10, len2 = 10; the owner's chart shows "Smoothed Ha Candles 10 10"):

```
len=input(10)
o=ema(open,len)
c=ema(close,len)
h=ema(high,len)
l=ema(low,len)

haclose = (o+h+l+c)/4
haopen = na(haopen[1]) ? (o + c)/2 : (haopen[1] + haclose[1]) / 2
hahigh = max (h, max(haopen,haclose))
halow = min (l, min(haopen,haclose))

len2=input(10)
o2=ema(haopen, len2)
c2=ema(haclose, len2)
h2=ema(hahigh, len2)
l2=ema(halow, len2)

col=o2>c2 ? red : lime
plotcandle(o2, h2, l2, c2, title="heikin smoothed", color=col)
```

Algorithm:
1. o, h, l, c = EMA(len) of open, high, low, close.
2. haclose = (o + h + l + c) / 4. haopen = (o + c) / 2 for the first candle, then (previous haopen + previous haclose) / 2. hahigh = max(h, haopen, haclose). halow = min(l, haopen, haclose).
3. o2, h2, l2, c2 = EMA(len2) of haopen, hahigh, halow, haclose.
4. Colour: red if o2 > c2, otherwise green.

State per candle (rule IDs VI-01, VI-02):

- body_ratio = abs(c2 - o2) / (h2 - l2). If h2 == l2, body_ratio = 0.
- TRANSPARENT if body_ratio < `vi_transparent_body_ratio` (PROPOSED default 0.10). The owner's chart shows the latest candle with open 64,886, high 65,196, low 64,561, close 64,881: body 5 on a range of 635 (0.8%), drawn as a thin line. The code has only two colours, so "transparent" is this near-flat candle. The threshold must be reviewed by the owner.
- Otherwise RED (o2 > c2) or GREEN (c2 >= o2).

## Futures VI cross (APPROVED reading: "Option B")
Two EMAs of the close: EMA(34) and EMA(55). Bearish cross: EMA(34) crosses below EMA(55), so EMA(55) is above EMA(34) after the cross. The Smoothed Heiken Ashi colour is the confirmation: RED for a short. Long mirror: EMA(34) crosses above EMA(55) with GREEN (PROPOSED, part of D18).
Resolved 2026-11-19 (Q-11): the price source is the **close** (APPROVED) and the cross must be on the **latest closed candle** (APPROVED, following NR-01 and CF-06). The timeframe is **15 minutes** as a named configurable PROPOSED parameter; do not read the cross from an unapproved timeframe.

## Momentum (COURSE, APPROVED wording)
Positive momentum: the RSI of the lower timeframe is greater than the RSI of the main timeframe (example: 1H RSI 55, 30-minute RSI 56). Pairs: 30-minute versus 1H (scalp), 2H versus 4H (DCA-1), 4H versus 1D (DCA-2). Use the latest closed candle of each timeframe at `as_of` so the value does not change after release (PROPOSED). Strictly greater; equal is false. Parameter `momentum_min_diff` default 0.

## Engulfing (standard definition, COURSE text corrected in the study book's Corrections chapter)
- Bullish engulfing: candle is bullish, previous candle is bearish, open <= previous close, close > previous open.
- Bearish engulfing: candle is bearish, previous candle is bullish, open >= previous close, close < previous open.

## Hidden bullish / bearish as the course defines them (HB-01)
Implement the course procedure and keep the course name `hidden_bullish` in the vote. Add the standard name in the vote notes (`standard_name: regular_bullish_divergence`).
- Bullish: two pivot lows of price where the second low is lower than the first (line pointing down) and the RSI at the same two candles has a second value higher than the first (line pointing up). RSI must be between 25 and 40 at both points. Number of candles between the lows and the pivot rule: see NR-15.
- Bearish (futures, mirrored, PROPOSED): two pivot highs where the second is higher while the RSI is lower; RSI zone mirrored (PROPOSED 60 to 75).

## Insider Trend (IT-01, from the owner's graphic)
On the 1M chart of the coin/USDT pair, take the latest 18 **closed** candles (NR-01 APPROVED; the earlier proposal to include the current candle is OPEN — not implemented, C-16).
- S = lowest low, R = highest high of the 18 candles.
- M1 = (S + R) / 2. M2 = (S + M1) / 2.
- Price >= M1: Bullish. M2 <= price < M1: Bullishing-Bearishing. Price < M2: Bearish.
- A coin with fewer than 18 monthly candles has no reading and cannot vote.
- "ST Bearish" (short term) is undefined in the book and is **ignored** (owner decision, Q-04). Only the full Bearish zone (price < M2) votes short.

## Fear & Greed (CoinMarketCap)
Levels: Extreme Fear 0-24, Fear 25-49, Neutral 50, Greed 51-74, Extreme Greed 75-100. Swing Method 1: first buy when the index is <= 19, DCA when it is <= 9 (APPROVED reading). The index is market-wide, not per coin.

## Weighted average and take profit from the average
average = sum(price_i x size_pct_i) / sum(size_pct_i) over filled entries. Take profits from the average: average x (1 + pct) with pct from the style (scalp 1, 2, 3%; swing 8, 9, 10%).

## Futures sizing
- Signals show risk and position size as **percentages only** (Q-18). No dollar account value is used or invented; the read-only Binance balance stays reserved for Loss Guard (docs/06). This narrows a literal reading of D17's "1% risk".
- Defaults used in the maths: `risk_pct` = 1% (never above 5%), `leverage_cap` = 5 (absolute maximum 20).
- stop_distance = abs(entry - stop). Leverage is derived from size and stop and must be <= `leverage_cap`.
- The exact liquidation price comes from official Binance maintenance-margin tier data (FU-10, APPROVED — Q-17 part 3 / OI-14 part 3), read either via Playwright/official docs (default) or via the read-only Binance API key as an alternative method inside the same rule. Evidence records which method was used; the cache is per-scan. No formula, tier table, URL, endpoint or data field is invented — official addresses and fields come from official docs during discovery. When a reading is missing, stale, unreadable or ambiguous, the exact price is UNVERIFIED and not shown, and the signal falls back to the PROPOSED 2x-stop distance estimate (FU-04, reviewed under Q-29), labelled "estimate, not exact" with a flag. No threshold is relaxed and the signal can still be released. Do not present the estimate as an exact liquidation price. The CoinGlass liquidation heatmap is market-wide context under NR-13, not this exact price; CoinMarketCap stays out of liquidation.
- With several entries, calculate the combined risk as if every entry fills and the stop is hit.
- No maximum stop distance is applied: NR-23 `stop_max_pct` was REMOVED (Q-17 part 2 / OI-14 part 2). The book's 5% is risk per trade (FU-02), not stop distance.

## Validation against TradingView
- The owner will provide chart exports or screenshots. The only reference so far (Bitstamp BTCUSD 1h, 17 Nov 2026): Smoothed Ha Candles 10 10 = 64,886 / 65,196 / 64,561 / 64,881 and RSI 14 = 48.08. Note it is Bitstamp data, so compare on the same exchange data.
- Acceptance (revised under Q-10 / C-15): Phase 0 proves **data-extraction accuracy** on at least three coins and two timeframes — the system reads correctly what TradingView displays, with actual screenshots and extracted values, and documents what is accessible, inaccessible and failure cases. No arbitrary indicator tolerance is introduced and no independently calculated value is silently substituted.
