## docs/05 Indicator specifications, weighted average (verbatim)

## Weighted average and take profit from the average
average = sum(price_i x size_pct_i) / sum(size_pct_i) over filled entries. Take profits from the average: average x (1 + pct) with pct from the style (scalp 1, 2, 3%; swing 8, 9, 10%).

## docs/05 Indicator specifications, Futures sizing (verbatim)

## Futures sizing
- risk_amount = account x risk_pct (default 1%, cap 5%).
- stop_distance = abs(entry - stop). quantity = risk_amount / stop_distance.
- notional = quantity x entry. leverage = notional / margin, and must be <= `leverage_cap` (default 5, absolute maximum 20).
- Exact liquidation price comes from official Binance maintenance-margin tier data (FU-10, APPROVED), read via Playwright/official docs (default) or the read-only Binance API key as an alternative method inside the same rule. No invented endpoint, field or tier. When the source is missing, stale, unreadable or ambiguous, the exact price is UNVERIFIED and not shown; use the PROPOSED 2x-stop distance estimate (FU-04) with a flag, no threshold relaxed. CoinGlass heatmap is market-wide context (NR-13); CoinMarketCap has no liquidation field. No maximum stop-distance cap (NR-23 5% removed).
- With several entries, calculate the combined risk as if every entry fills and the stop is hit.
