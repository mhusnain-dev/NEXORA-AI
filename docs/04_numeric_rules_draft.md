# 04. Numeric rules (reviewed by the owner 2026-11-19, Q-01)

The study book uses terms that code cannot read. This file gives each a numeric definition. The
rules were drafted by the assistant and reviewed group-by-group by the owner on 2026-11-19
(see the Answers log in `questions/QUESTIONS.md`). Approved defaults are named parameters with the
values shown. No numeric item remains OPEN: NR-23's 5% maximum stop distance was REMOVED (Q-17 part
2 / OI-14 part 2), and the Binance monitoring tag and delisting source in NR-19 is RESOLVED
(Q-14 part 2 / OI-06 part 2, GA-08, AT-36). NR-15's bearish RSI 60-75 stays a configurable PROPOSED
default. A change to an approved default needs the owner's approval.

| ID | Term | Proposed definition and defaults | Used by |
|---|---|---|---|
| NR-01 | Candle data | Closed candles only. UTC. Evaluate "as of" the candle close that starts the scan — defined as the **15-minute UTC candle close** (00, 15, 30, 45 minutes past the hour), approved under Q-28. No fixed delay after the close is specified or invented. | all |
| NR-02 | Pivot | A pivot high has a higher high than the `pivot_n` candles on each side. A pivot low is the mirror. `pivot_n` = 2. | NR-04, NR-15 |
| NR-03 | ATR | ATR(14), Wilder smoothing. | NR-04, NR-12, NR-24 |
| NR-04 | Uptrend, downtrend, consolidation | Uptrend: the last two pivot highs and the last two pivot lows are each higher than the one before (higher highs and higher lows). Downtrend: the mirror. Consolidation: neither, and the highest high and lowest low of the last `consol_lookback` candles (default 20) are within `consol_range_pct` of each other (default 5% on 1D, 2% on 1H, to be tuned per timeframe). The study book defines an uptrend as a gradual increase in price. | trend checks |
| NR-05 | Structure break | A break of the previous pivot low in an uptrend counts by wick or by close (APPROVED: "by wick and by close"). Parameter `break_mode` = `either`. Log which type happened. Note the book also calls long-wick breakouts false (study book 1.3). | trend checks |
| NR-06 | Support and resistance zones | Support zone = from the low of a bullish engulfing candle to the lower of its open and close. Resistance zone = from the higher of the open and close of a bearish engulfing candle to its high. The book draws lines where engulfing candles appear. | most spot methods |
| NR-07 | "At support" | Price is inside the support zone or within `at_level_pct` of it (default 0.3%). | spot methods |
| NR-08 | "RSI approximately / nearly 30" | Where the book gives exact values (4H: 30-33, 1H: 30-32 or 34-35, entry at 30) use them exactly. Where it says approximately or nearly 30, use `rsi_near_30_low` = 27 to `rsi_near_30_high` = 33. | price-action, DCA checks, support-rsi |
| NR-09 | "Basic price action" | At the level (NR-07) at least one of: a bullish engulfing candle that closes in or above the zone; a rejection candle (lower wick >= 2 x body and close in the top third of the range) at the zone; a close back above the zone after a wick below it. Evaluated on the timeframe the method names. | sentiment, gains, grains-style checks |
| NR-10 | "Real resistance pattern" (consolidation) | At least two pivot highs within `resistance_cluster_pct` (default 0.3%) of each other between the support and the top line, each followed by a close below the level. | consolidation |
| NR-11 | "FVG line" (the course's name for a resistance line) | The level of the most recent pivot-high cluster (NR-10 style, last 50 candles) that price has since closed above (role reversal: old resistance becomes support). A touch = price returns to within `at_level_pct` of it from above. Do not implement the standard fair-value-gap definition unless the owner asks. | order-block-trades |
| NR-12 | Order block | Bullish: the last bearish candle before an impulsive move up. Impulse: price rises at least `ob_impulse_atr` x ATR (default 3) within `ob_impulse_bars` candles (default 5). Zone = that candle's high to low. The zone stays valid for `ob_valid_bars` candles (default 30, the book stretches the rectangle 20-30 candles) and is invalid after a candle closes below the zone low. A touch = a later candle's low reaches the zone high. Bearish: mirror. | order-block methods |
| NR-13 | Liquidity valid ("darker area", "in the millions") | On the Coinglass liquidation heatmap, the support level (+/- `at_level_pct`) lies in the top third of the colour scale and the displayed amount there is at least 1,000,000 USD on the 12-hour range. The price action method also requires it on the 24-hour and 48-hour ranges. The reading method (page data or image) is decided during the discovery task in `docs/06_data_sources_and_tools.md`. | price-action, sentiment |
| NR-14 | Transparent candle | body_ratio < 0.10 on the smoothed candle (see `docs/05_indicator_specs.md`). | vi methods |
| NR-15 | Hidden bullish pivots | Two pivot lows (NR-02) between `hb_min_bars` = 3 and `hb_max_bars` = 50 candles apart. Course conditions in `docs/05_indicator_specs.md`. Bearish zone for futures: 60 to 75 (PROPOSED). | hidden-bullish, fut-hidden-bearish |
| NR-16 | Entry prices | Support-based methods: support zone high + 1 point (0.1%) when the book says "1 point above support" (sentiment); otherwise the close of the confirming candle. Consolidation: support. Order block trades: the FVG line or the order block zone high. Engulfing method: the close of the engulfing candle. VI method: the close of the signal candle. | all spot methods |
| NR-17 | Signal expiry (spot) | 2 candles of the trigger timeframe. APPROVED (Q-01 group 4; status corrected under Q-22). | signal engine |
| NR-18 | Coin hunting numbers | Rank <= 500. Followers > 200,000 (CoinMarketCap star count, read from the page if the API does not give it). Total supply between 1,000,000 and 50,000,000,000. Circulating / total >= 0.70. "Max supply locked" = a finite max supply is listed (it cannot be proven from a listing; see study book Cautions 11). | gate-coin-hunting |
| NR-19 | Gains method numbers | Top 7 by 24h change on Binance spot USDT. The base asset is listed on Binance spot against USDT, FDUSD and USDC. 24h change between 10% and 40%. Listed at least 8 months (from the first trading date). No Binance monitoring tag. The asset is not named in a Binance delisting announcement. The three-pair rule is APPROVED (Q-14 part 3). The source for the tag and announcements is APPROVED (Q-14 part 2 / OI-06 part 2): Playwright reads of official Binance pages under GA-08; mark a condition UNVERIFIED and fail closed when the reading is missing, stale or ambiguous. | method-gains |
| NR-20 | Fear & Greed triggers | First buy when the index <= 19. DCA when <= 9. | swing-fear-greed |
| NR-21 | VI sequence (method 3) | At the candle where RSI crosses up through 55, the VI state is GREEN, or TRANSPARENT with the previous candle RED. A transparent candle must exist between a red and a green candle within the last `vi_window` = 6 candles (the book requires transparent candles after red and before green). | method-vi-smoothed-ha |
| NR-22 | Watch arrival | A watch level triggers its re-check when price is within `watch_arrival_pct` (default 0.2%) of it. | loss-guard |
| NR-23 | Futures stop | Beyond the nearest zone by `stop_buffer_atr` x ATR (default 0.5, APPROVED — Q-01 group 5). The former maximum stop distance `stop_max_pct` (default 5%) is **REMOVED** (Q-17 part 2 / OI-14 part 2): the book's 5% is risk per trade (FU-02), not stop distance; no stop-distance cap is applied. | futures workers |
| NR-24 | Cooldown after a stop-out | `cooldown_hours` = 24 on that coin and direction. | loss-guard |
| NR-25 | Duplicate suppression | The same pair, direction and style is not signalled again within `dedupe_hours` = 1. | orchestrator |
| NR-26 | Level 2 news timeout | 6 hours without a new related headline. APPROVED (Q-01 group 4; status corrected under Q-25). | news-watchdog |
| NR-27 | Notifier send retries | Number of retries after a failed Telegram send: `telegram_send_retries` = 1 (owner-specified, Q-35 / OI-23). No backoff delay is specified. After the configured retries fail, the Discord webhook fallback applies (NW-07). All other notifier numbers stay unchanged. | support-notifier |

## How to use this file

1. Each skill must cite the NR IDs it uses.
2. All defaults live in one configuration file, not in code.
3. The Validator reports results per parameter set so the owner can tune them.
4. A change to a default needs the owner's approval and a new skill version.
