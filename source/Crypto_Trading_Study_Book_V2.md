# Crypto Trading Study Book: Spot Methods

*Version 2. Based on the course notes (Lectures 1 and 2) and the supplementary course material.*

*The diagrams are in the online version of this book; this file contains the text and tables.*

## About this book

This book teaches the spot trading methods of the course. Chapters 1 to 7 present the course content. Chapter 8 collects the futures material, which must not be mixed with spot trading. Chapter 9 holds corrections and cautions, kept apart from the course content.

Terms used throughout:

- **Spot** means buying the coin itself, not a futures contract.
- **DCA** (dollar cost averaging) means buying more as price falls, to lower the average entry price.
- **TP** means take profit.
- **1 point** means 0.1%.
- **SNR** means support and resistance.

This book is a study aid, not financial advice. Crypto trading can lose most or all of the capital committed.

**Contents**

1. Zones, Order Blocks and Candles
2. Trend and Insider Trend
3. Indicators and Tools
4. Coin Hunting and Coin Math
5. Scalping
6. Swing Trading
7. Compounding and Position Sizes
8. Futures (kept separate from spot)
9. Corrections and Cautions

## At a glance

Every trade starts with three checks, then follows either the scalping or the swing rules. The table summarises each method; the chapters explain them.

| Method (chapter) | Entry trigger | Size | Target | If price falls |
|---|---|---|---|---|
| Scalp 1: Price action (5.4) | 1D trend up or sideways, engulfing candle, RSI about 30, 30-minute momentum positive | 30% | 1–3% | DCA-1 on 4H (30%), DCA-2 on 1D (40%) |
| Scalp 2: Hidden bullish (5.4) | 1H chart, RSI in the 25–40 zone, price and RSI lines pointing in opposite directions | 30% | at least 1% | DCA-1 on 4H, DCA-2 on 1D |
| Scalp 3: VI (5.4) | 1D and 1H uptrend, RSI crosses 55, VI green after a transparent candle | 30% | at least 1% | DCA on 1H, then on 4H |
| Scalp 4: Sentiment (5.4) | RSI at or below 25 on the 1H heatmap, technicals Strong Sell, support plus liquidation line | 30% | at least 1% | DCA-1 on 4H, DCA-2 on 1D |
| Scalp 5: Gains (5.4) | Top-7 Binance gainer with six conditions, basic price action | 30% | at least 1% | DCA on 1H, then on 4H |
| Scalp 6: Blind trade (5.4) | No signal: five fixed price steps | $200 per step ($1000 total) | each lot sold one step higher; lot 1 at 1–3% | buy at each step down |
| Swing 1: Fear and Greed (6) | Coin hunting, Insider Trend, index at 19 | 30% of capital | 8–10% | DCA 30% more at index 9 |
| Swing 2: Order block (6) | Coin hunting, then an order block on 1D, 1W or 1M | 30% of capital | 8–10% | 30% of the rest, then 40% of the rest at a second order block |

## Chapter 1: Zones, Order Blocks and Candles

### 1.1 Zones

- A zone is an area on the chart where price reacts strongly. It is an area, not a single line. Big traders and institutions buy in ranges, so areas are marked, not exact lines.
- Finding important areas on the chart is called zonal study: support, resistance, supply zone and demand zone. The course calls this analysis.
- **Demand (buyer) zone:** price falls, reaches an area, buyers enter strongly and price rises. **Supply (seller) zone:** the area where sellers fight and dominate.
- A seller zone forms when a strong bearish move starts, a big red candle appears and price drops aggressively. The area before the drop is the seller zone, and it often becomes resistance later. A buyer zone is the mirror: price falls slowly, a huge green candle forms and a strong rally follows. The area before the rally is the buyer zone.
- An **active zone** is a zone where price is reacting now. Price enters the demand zone, candles start rejecting and volume increases. This is where traders look for entries.
- Buy at buyer zones and sell at seller zones. Never buy at a seller zone, because sellers are strong there and price will drop.
- **Role reversal:** old resistance can become new support and vice versa.
- Auto support/resistance indicators help beginners find zones, but they must not be trusted blindly.

### 1.2 Order blocks

- Order block theory is a smart money concept. Big institutions do not buy all at once. They create traps, manipulate price, collect liquidity, and then move the market. The last candle before a big move often becomes the order block.
- **Bullish order block:** the last red candle before a strong upward move. Price often returns there later, and the area becomes a support/buy zone.
- **Bearish order block:** the last green candle before a strong downward move. Price often returns there later, and the area becomes a resistance/sell zone.

**How the course draws an order block.** An order block comes from a one-sided pump (a strong move in one direction). Before the pump, look for the candle after which the pump starts, especially a red candle, and mark that candle's zone. On the TradingView chart, click the brush icon in the left column, choose the rectangle, mark the zone of that candle and stretch the rectangle to the right to a length of about 20–30 candles.

**The two trades.** Draw the resistance by looking at the previous candles. The course calls this resistance line the FVG line (see Corrections 6).

1. **Trade 1:** wait for price to touch the FVG line, then buy at once and book profit of 1–3%. The course expects the market to test the FVG line and bounce back.
2. **Trade 2:** if price drops to the order block and touches it, buy there as well, expecting a bounce for profit of 1–3%.

On the 1-day chart the profit target is 1–3%. On the 1-hour chart the method is used for scalping at 1% profit. Old resistance becomes support, and the course waits for key level retests before entering.

### 1.3 Breakouts and false moves

- When big traders need liquidity, they push price above resistance or below support to trigger stop losses and create panic. After this they reverse the price.
- Professionals wait for confirmation, a candle close and a retest.
- Support breaks when sellers are stronger than buyers, and resistance breaks when buyers are stronger than sellers. A real break requires confirmation.
- **Good breakout:** big candles, high volume, a strong close and momentum.
- **Weak (false) breakout:** small candles, long wicks and low volume.

### 1.4 Engulfing candles and the engulfing candle method

- An engulfing candle completely covers the previous candle (up or down). Support lines are drawn where a green engulfing candle appears, and resistance where a red one appears.
- **Bullish engulfing:** buyers take control. A bullish candle opens at or below the previous candle's close and closes above the previous candle's open.
- **Bearish engulfing:** sellers take control. A bearish candle opens at or above the previous candle's close and closes below the previous candle's open (see Corrections 1).

**Engulfing candle method, buy setup:**

1. The market is in an uptrend.
2. Price returns to a demand zone.
3. A bullish engulfing candle appears.
4. Enter the buy.
5. Place the stop below the zone.
6. Take profit at, or 1 point (0.1%) below, the resistance.

**Sell setup:** the market is in a downtrend, price returns to a supply zone, a bearish engulfing candle appears, enter the sell, place the stop above the zone, and take profit at, or 1 point above, the support. The stop belongs to the engulfing candle method.

## Chapter 2: Trend and Insider Trend

### 2.1 Trend and structure break

- An **uptrend** is a gradual increase in price: higher highs and higher lows. A **downtrend** is lower highs and lower lows. **Consolidation** is price moving between a support and a resistance.
- An uptrend changes to down only after a **structure break**, which is a break of the previous low. After a structure break the market can go back to uptrend, move into consolidation, or turn down. A trend changes only after a clear structure break, not after a small pullback.
- A structure break counts by wick and by close.

### 2.2 Insider Trend: the 1M method

Insider Trend assesses the overall market direction before individual coins are picked. It is read on the 1M (monthly) chart of a coin/USDT pair on TradingView, on exchanges such as Binance, Bybit, Bitget and OKX.

1. Open the cryptocurrency chart on the 1M timeframe.
2. Identify the latest 18 candles.
3. Find the support level, where the coin started building its price structure. This is the lowest low of the 18 candles.
4. Identify the maximum top, which is the resistance: the highest high of the 18 candles.
5. Draw the first middle line halfway between support and resistance.
6. Draw a second middle line halfway between support and the first middle line.
7. Use the four levels to classify the trend zones.

- **Resistance to the first middle line:** Bullish.
- **First middle line to the second middle line:** Bullishing-Bearishing.
- **Second middle line to support:** Bearish.

The zone where price sits now shows the market trend: bullish, bullishing-bearishing or bearish.

Key points: use the 1M timeframe, the latest 18 candles and four horizontal levels. Insider Trend gives the big picture, the overall market direction. Use it along with the Fear & Greed Index to plan trades. It is one of the three compulsory points for swing trading (Chapter 6) and is also used in futures (Chapter 8).

The preliminary workflow is: Insider Trend, then the Fear & Greed Index, then coin hunting, then analysis of the individual coin, then trade planning (entry, exit, profit target and risk management). A bullish Insider Trend does not mean every coin will follow the broader market, because individual coins can move independently.

## Chapter 3: Indicators and Tools

### 3.1 RSI

**Setting up RSI.** Open the TradingView chart, click the indicators tab and search for “Relative Strength Index”. Mark it as a favourite and click it once to apply it. On the left, where RSI is written, click the small settings button and open Style. Uncheck the RSI-based MA and the RSI background. Set the RSI upper band at 70, the middle band at 30 and the lower band at 20. Click the default option at the bottom left, save as default and click OK. The course changes only the Style settings, so the RSI length stays at TradingView's default of 14.

**RSI guide** (this table can also be used for spot trading):

| RSI value | Meaning |
|---|---|
| 0–20 | Strongly oversold |
| 20–50 | Weak |
| 50 | Neutral |
| 50–80 | Strong |
| 80–100 | Strongly overbought |

In spot trading RSI at 30 on a support is the best time to enter, and an RSI above 50 means price is away from support (see 5.1).

### 3.2 VI: Smoothed Heiken Ashi Candles v1

- “VI” in the course is the TradingView indicator **Smoothed Heiken Ashi Candles v1** by jackvmk, used with its default settings. It displays smoothed Heikin Ashi candles in red and green.
- Transparent candle(s) appear between the red candles and the green candles. A buy entry is taken only after confirming these transparent candles (Method 3 in 5.4).
- The same indicator appears in the futures tips (Chapter 8).

### 3.3 Momentum

- **Positive momentum** means the RSI on the lower timeframe is higher than the RSI on the main timeframe. Example: the 1-hour RSI is 55 and the 30-minute RSI is 56.
- The same comparison is used for DCA. For DCA-1 the 2-hour RSI must be higher than the 4-hour RSI. For DCA-2 the 4-hour RSI must be higher than the 1-day RSI.

### 3.4 Hidden bullish and bearish

1. Apply the RSI on the chart. The RSI must stay between 25 (from below) and 40 (from above). This is a mandatory condition for finding a real bullish or bearish pattern.
2. Find a point or candle from where the market is going down. Draw a line between the lows of two candles that fulfil the criteria. There may be several candles between the two candles that the line connects.
3. Draw the same line on the RSI, on the two points exactly below the two candle points.
4. Look at the direction of the two lines. If the line on the candles points down and the line on the RSI points up, it is a **hidden bullish** setup, and the reverse is **hidden bearish**.
5. At this point go for the buy, book at least 1% profit and exit.
6. For practice, use an RSI divergence indicator on TradingView. It displays all previous hidden bullish and bearish zones and lines.

See Corrections 4 for how these names compare with the standard definitions.

### 3.5 Fear & Greed Index, Technicals and Coinglass

**CoinMarketCap Fear & Greed Index** (coinmarketcap.com/charts/fear-and-greed-index). It measures overall cryptocurrency market sentiment on a scale from 0 to 100. Lower readings mean fear and higher readings mean greed. It is built from price momentum, volatility, derivatives market data, market composition and CoinMarketCap proprietary data.

| Level | Score | General condition |
|---|---|---|
| Extreme Fear | 0–24 | Panic and extreme pessimism |
| Fear | 25–49 | Caution and uncertainty |
| Neutral | 50 | Balanced sentiment |
| Greed | 51–74 | Optimism and buying confidence |
| Extreme Greed | 75–100 | Euphoria and excessive optimism |

The course's “20–10” means extreme fear. The index is a reading of market psychology, not a standalone trading signal. Extreme fear does not guarantee a bottom and extreme greed does not guarantee a top.

**TradingView Technicals.** Open a coin/USDT chart and click “switch data type” (the two candles icon between the symbol search and compare buttons). Choose Technicals to see the Summary, Oscillators and Moving Averages gauges, each rated from Strong Sell to Strong Buy, for any timeframe you select. Under Financials you can see market cap, circulating supply, total supply and fully diluted market cap. The Social tab shows ranks, and the Derivatives tab shows interest, liquidations and funding rate (see Corrections 5).

**Reading the technical ratings.** The ratings can be viewed on these timeframes: 1 minute, 5 minutes, 15 minutes, 30 minutes, 1 hour, 2 hours, 4 hours, 1 day, 1 week and 1 month. The reading changes with the timeframe because the calculations run over different intervals, and the readings are not necessarily contradictory: a short-term bullish move can occur inside a broader daily downtrend. Do not decide from a single timeframe. The Summary combines the oscillators and moving averages. The Oscillators gauge uses indicators such as RSI, Stochastic, CCI and MACD, and the Moving Averages gauge uses SMA and EMA of different periods. A Buy rating does not guarantee that price will increase.

| Feature | Fear & Greed Index | TradingView Technicals |
|---|---|---|
| Scope | Overall cryptocurrency market | Individual trading pair |
| Purpose | Measures market psychology | Evaluates technical conditions |
| Measurement | Numerical scale of 0–100 | Five technical classifications |
| Data | Market sentiment and related factors | Oscillators and moving averages |
| Time analysis | Historical daily sentiment | Multiple chart timeframes |

The two complement each other. A trader can see extreme fear in the market while a pair shows Strong Buy, or the reverse, and neither is an error or a guaranteed opportunity. Combine market psychology, the pair's technical rating, price structure and momentum, and do not let any one of them override the others.

**Coinglass RSI heatmap** (coinglass.com/pro/i/RsiHeatMap). Used to find coins. Set it to the 1-hour timeframe and focus on coins at or below an RSI of 25 for spot trades.

**Coinglass liquidation heatmap** (coinglass.com/pro/futures/LiquidationHeatMap). Search for the coin and note the price on the yellowish (light green) line on, or closest to, the current price.

**The liquidity rule.** Liquidity is used to check whether a marked support is good or bad. A support is valid when the liquidity sits in the darker area of the heatmap and is in the millions on the 12-hour timeframe. In the price action method the liquidity is checked up to 48 hours, because the position is held. If liquidity exists up to 48 hours, it is valid and the support is called a valid support.

## Chapter 4: Coin Hunting and Coin Math

### 4.1 Coin hunting criteria

Coin hunting applies in every method. A coin must meet all five criteria:

1. It is ranked within the top 500 coins.
2. It has more than 200k followers (the star count next to the coin name on CoinMarketCap).
3. Its total supply is in the millions or at the lower end of the billions, 50 billion tokens at most.
4. At least 70% of the total or max supply is already released into the market.
5. The max supply is locked.

Example from the CoinMarketCap page of BNB: rank #4, 2 million followers, total supply 131.51M, maximum supply 131.51M (locked). The circulating supply must be at least 70% of the total supply, and 70% of 131.51M is 92.06M. Always read the live figures on the page (see Cautions 11).

### 4.2 Market cap and price

- Price = market cap ÷ circulating supply.
- If the supply stays exactly the same, the price can double only if the market cap doubles first.
- Percentage of circulating supply = circulating supply ÷ total supply × 100.
- For a coin priced under $1 to reach $1, its market cap must equal its circulating supply × $1 (see Corrections 2). The fully diluted market cap (FDV) is the total supply × the price.

### 4.3 Order book priority

A limit order does not execute instantly. It waits in a queue called the order book.

- **Price priority:** the best price comes first. The buyer willing to pay the highest price goes to the front of the line, and the seller willing to accept the lowest price goes to the front of the line. Example: if seller A wants to sell BTC at $60K and seller B at $59.9K, seller B moves to the front.
- **Time priority:** when several traders want to buy or sell at the same price, the order submitted first is filled first. If you modify an order, you lose your place and go to the back of the queue at that price level (see Corrections 8).

## Chapter 5: Scalping

### 5.1 Support and RSI confirmation (Lecture 2)

1. Open SOLUSDT on TradingView and draw the support on the 1-day timeframe.
2. Check whether the market is on the support or away from it. Confirm this with the RSI: if the RSI value is above 50, the market is away from the support line, and you wait for it to move toward the support.
3. Practice the same on other random coins, such as DNTUSDT.
4. If the market has come to the support and you cannot tell whether it is a good support, draw the RSI. An RSI value of 30 is the best time to enter.
5. If the market is on the support and the RSI is at 54, it is not a good support, and you do not buy.
6. If the market is on the support and the RSI is at 45–50, 55 and so on, shift the chart to the 4-hour timeframe (the support stays the same). If the RSI is 30, 31, 32 or 33, buy. Otherwise shift to the 1-hour timeframe, and buy if the RSI is 30, 31, 32 or 34, 35.
7. If both the market and the RSI are away from the support, do not move to smaller timeframes. If either the market or the RSI is near the support, look at the smaller timeframes.

Dual confirmation (support plus RSI) is compulsory, and the support is more important than the RSI.

### 5.2 Consolidation method

When the market is consolidating, price fluctuates between a support and a resistance, and you trade using those lines.

1. Mark a horizontal resistance at a point near the top where an engulfing candle is shown.
2. Mark a horizontal support at a point near the bottom where an engulfing candle is shown.
3. Draw another line between the two lines, at a point where a real resistance pattern is shown. This line becomes the new resistance.
4. Buy when the market comes to the support and sell 1 point (0.1%) below the resistance line.

### 5.3 Rules common to the scalping methods

| Item | Rule |
|---|---|
| Duration | 60 minutes to 2 days |
| First entry | 30% of the total trading wallet balance |
| DCA-1 | 30% more, on the DCA-1 settings |
| DCA-2 | 40% more, on the DCA-2 settings |
| Take-profit | 1–3%. The first 100 trades are taken at 1% and the next 200 trades at 2%. These percentages are varied after gaining enough confidence in real trading on exchanges, especially Binance |
| The 3% level | The percentage stop-loss level is 3%. When it is hit, the course goes for DCA. Nothing is sold, and the position is averaged down |
| After DCA-2 | When DCA-2 is also spent, wait and hold until the price bounces back and all recoveries are made |
| Take-profit after DCA | Measured from the average entry price |
| Stop-loss in swing trades | None. The percentage stop-loss level is used in scalping only |
| Coin selection | Coin hunting applies (Chapter 4) |

**Average entry price.** When the three buys are 30%, 30% and 40%, the average entry price is the average of the three prices weighted by the amount bought (see Corrections 3).

**The percentage TP/SL tool on Binance.** On the exchange, the TP and SL rows can be set by percentage of the entry price.

1. In the TP and SL rows, select “%” from the dropdown.
2. Enter the TP percentage, for example 1%. TP price = entry × (1 + %).
3. Enter the SL percentage, for example 3%. SL price = entry × (1 − %).
4. Tap Confirm, and the TP and SL are set automatically.

Example with an entry price of 0.06169:

| TP % | TP price | SL % | SL price |
|---|---|---|---|
| 1% | 0.06231 | 3% | 0.05984 |
| 2% | 0.06292 | 3% | 0.05984 |
| 5% | 0.06477 | 5% | 0.05861 |

After DCA, the TP is measured from the average entry price, so it is entered as a price: the average price × 1.01 for a 1% target (see Corrections 7 and Cautions 3).

### 5.4 The scalping methods

#### Method 1: Price action

1. On the 1-day chart the trend should be up or in consolidation. Draw the support and resistance lines.
2. Convert to the 4-hour chart and then to the 1-hour chart.
3. Find an engulfing candle and apply the liquidity rule (3.5) at 12 hours, 24 hours and 48 hours (three zones).
4. Set the RSI at approximately 30. The momentum on the 30-minute chart must be positive.
5. Invest 30% and exit after taking the profit (1% to start with).

**DCA-1 settings (7 points), invest 30%:**

1. The 1-day trend is up or in consolidation.
2. Draw support and resistance lines on the 1-day chart.
3. Convert to the 4-hour chart.
4. Find an engulfing candle on the 4-hour chart.
5. The RSI on the 4-hour chart is nearly 30.
6. The momentum on the 2-hour chart is positive.
7. Check the liquidity on the 12-hour, 24-hour and 48-hour charts.

**DCA-2 settings (6 points), invest 40%:**

1. The 1-day trend is up or in consolidation.
2. Draw support and resistance lines on the 1-day chart.
3. Find an engulfing candle on the 1-day chart.
4. Check the liquidity on the 12-hour, 24-hour and 48-hour charts.
5. The RSI on the 1-day chart is nearly 30.
6. The momentum on the 4-hour chart is positive.

#### Method 2: SMC-based (hidden bullish)

1. Open the 1-hour chart.
2. Use the RSI in the 25–40 zone (see Cautions 12).
3. Find a hidden bullish setup (3.4).
4. Invest 30% and exit after 1% profit.

A hidden bullish setup also needs positive momentum on the 30-minute chart (3.3).

If the market goes down, do DCA-1 on the 4-hour chart settings (30%). If it goes even lower, do DCA-2 on the 1-day chart settings (40%).

#### Method 3: VI-based

1. The trend on the 1-day and the 1-hour chart is up (price gradually rising).
2. Check where the RSI is. If its value is at 45 or 50, mark a line at 55 on the RSI and wait for the RSI to cross 55. At that moment the VI candles will be green.
3. Buy on the spot market only after confirming that transparent candle(s) exist on the VI candles, just after the red candles and before the green candles.
4. The momentum on the 30-minute chart is positive.
5. Invest 30%, take at least 1% profit and exit.
6. If the market behaviour changes, do DCA on 1-hour price action. If it goes even lower, do DCA-2 on 4-hour price action.

#### Method 4: Sentiment-based

In this method you buy where the TradingView technical summary reads Strong Sell.

1. Hunt coins with the Coinglass RSI heatmap on the 1-hour timeframe, and take coins at or below an RSI of 25.
2. Open each coin on TradingView. In the right-hand column click the first icon (watchlist, details and news), scroll to the technicals section and click more technicals. Check the summary on the 1-hour and 4-hour timeframes. The coin should read Strong Sell on both, and it is better if the 1-day reads Buy.
3. Draw a horizontal line below the current price as a support line.
4. Open the Coinglass liquidation heatmap, search for the coin and note the price on the yellowish line on, or closest to, the current price. Draw a second horizontal support line at exactly that value. It will be below the first one.
5. Check the technicals summary on the 1-hour timeframe again. If it still reads Strong Sell, buy (it is convenient to buy 1 point above the support line) and sell at a minimum of 1% profit.
6. Basic price action is mandatory. Invest 30% at a 1% target. If the market goes down, do DCA-1 on 4-hour price action, and DCA-2 on 1-day price action if it goes lower.

The sentiment scalp also says: when the market shows massive selling panic, go ahead and buy, sell at 1% profit, and confirm the trade with basic price action such as support/resistance levels or candlestick patterns.

#### Method 5: Gains (on Binance)

Open the Binance app. All six conditions must be met:

1. The coin is in the top 7 gainers of the Binance spot gainers list.
2. Write the coin name only (for example SOL, not SOLUSDT) in the Binance search bar. The coin must be listed in three pairs (for example SOLUSDT, SOLFDUSD and SOLUSDC).
3. The coin's pumping percentage is between 10% and 40%.
4. The coin is at least 8 months old. It must never be a newly listed coin.
5. There is no monitoring tag on the coin.
6. The coin must not be about to be delisted from Binance.

Then use basic price action. Invest 30% at a 1% profit. Do DCA-1 on 1-hour price action and DCA-2 on 4-hour price action.

#### Method 6: Blind trade ($1000)

The blind trade uses a total of $1000 in five serial purchases of $200. The coin prices below are an example.

| Sr. No. | Coin price (example) | Investment |
|---|---|---|
| 1 | 600 | $200 |
| 2 | 400 | $200 |
| 3 | 300 | $200 |
| 4 | 200 | $200 |
| 5 | 100 | $200 |

As the price degrades step by step from Sr. No. 1 to 5, you buy $200 at each step. When the price turns and moves up from Sr. No. 5 to 4, you sell the coin purchased at Sr. No. 5. You continue selling as the price moves up, selling the coin purchased at each step, up to Sr. No. 1. The coin purchased at Sr. No. 1 is sold at a 1–3% profit. The cycle is then repeated: you buy again as the trend reverses.

## Chapter 6: Swing Trading

- Spot trading has three styles: scalping/day trade/intraday, swing trade/moderate, and long-term/investing/holding. The course follows swing trading.
- A swing trade is held for 1 day to 100 days, the take-profit target is 8–10%, and the charts followed are the 1-day, weekly and monthly charts.
- The principle is to buy in fear and sell in greed: buy when everyone is scared and prices are low, and sell when everyone is greedy and prices are higher.
- **Compulsory strategic points:** coin hunting, Insider Trend on the monthly chart, and the Fear & Greed Index. These three are mandatory and can never be compromised.
- Swing trades use no stop-loss. DCA is the response when price falls, and when DCA is also spent you wait and hold until price recovers.

### Method 1: Fear & Greed

1. After coin hunting, wait for the Fear & Greed Index to fall into extreme fear. When it drops to 19 (the 20–10 band), buy with 30% of the total capital.
2. Take profit at 8–10% and exit the market.
3. If the market goes down, do DCA: when the index drops to 9 (the 10–0 band), invest another 30% of the total capital.
4. Exit after taking 8–10% profit.

### Method 2: Order block

1. After coin hunting, apply an order block on the 1-day, 1-week or 1-month chart (drawing method in 1.2).
2. Invest 30% of the capital and exit after taking 8–10% profit.
3. If the market behaviour changes and goes down, do DCA with 30% of the rest of the capital and exit at 8–10% profit.
4. If the market goes down even further, do another DCA at a second order block with 40% of the rest of the capital, and exit at 8–10% profit.

## Chapter 7: Compounding and Position Sizes

**Compounding** means re-investing the money you earned from a previous investment together with the previous investment, to earn even more over time. It is slow at the beginning and explosive at the end. The longer you leave your money untouched, the more dramatic the growth.

**How the course sizes positions:**

| Method | Position sizes |
|---|---|
| Scalping methods 1 to 5 | 30% first entry, 30% DCA-1, 40% DCA-2 |
| Blind trade | five buys of $200 ($1000 in total) |
| Swing Method 1 | 30% of total capital, then another 30% of total capital |
| Swing Method 2 | 30% of capital, then 30% of the rest, then 40% of the rest |

## Chapter 8: Futures (kept separate from spot)

These tips belong to futures trading. The RSI values here differ from those used in spot trading, so do not mix them with the spot methods. The RSI guide (3.1) may also be used for spot.

1. **Insider Trend:** when the overall trend is bearish or ST (short term) bearish, go for sell/short.
2. **Hidden bearish:** a hidden bearish signal confirms weakness. Wait for a proper setup and short it.
3. **RSI (maximum 15-minute timeframe):** RSI is a momentum indicator from 0 to 100. When the RSI is between 80 and 90 the market is overbought and the price may be overheated and fall, so sell/short. When the RSI is between 10 and 20 the market is oversold and the price may bounce, so buy.
4. **VI:** VI is the Smoothed Heiken Ashi indicator. VI 55 crossing over 34, mostly red, is a bearish signal. Use it as a confirmation for a short entry.
5. **RSI guide:** see 3.1.
6. **Risk management:** the risk per trade must not exceed 5%. Apply leverage up to 20x only. Higher leverage means higher profit and higher risk. Keep the liquidation price far away from the entry point. Protect capital first and profit will follow.

**Key points:** follow the trend, confirm signals, protect capital, stay disciplined and always manage risk. In the course's words: trend + RSI + indicator + risk management = a high-probability setup.

## Chapter 9: Corrections and Cautions

This chapter is kept apart from the course content. The first part lists where the course material differs from standard definitions or from other parts of the material. The second part lists cautions that apply when using the methods.

### Corrections

| No. | Topic | What the course material says | The correct or standard statement |
|---|---|---|---|
| 1 | Bearish engulfing | A bearish candle opens at, or lower than, the previous candle's close | A bearish engulfing candle opens at or above the previous candle's close and closes below the previous candle's open |
| 2 | Price of $1 | Market cap must equal total supply | Market cap must equal circulating supply × $1. Total supply × $1 is the fully diluted valuation (FDV) |
| 3 | Average cost | Add the three prices and divide by three | Weight each price by the amount bought: the sum of (price × share of capital) divided by the total share. A simple average is right only when every buy is the same size |
| 4 | Hidden bullish and bearish | A price line pointing down with an RSI line pointing up is hidden bullish, and the reverse is hidden bearish | That pattern is a regular bullish divergence (price lower low, RSI higher low), a possible reversal. Hidden bullish is price higher low with RSI lower low, a trend continuation. Regular bearish is price higher high with RSI lower high, and hidden bearish is price lower high with RSI higher high. Divergence indicators label regular and hidden separately. The 25–40 RSI zone fits only the bullish side |
| 5 | TradingView Technicals | Called the fear and greed index of the coin | A technical rating (Strong Sell to Strong Buy) built from oscillators and moving averages. It is separate from the market-wide Fear & Greed Index |
| 6 | FVG | The resistance line drawn from previous candles | A fair value gap is a price gap left between the first and third of three consecutive candles. The course uses the term for a resistance line |
| 7 | Binance TP/SL graphic | Example prices of 0.06173 (TP 1%) and 0.05895 (SL 3%), and “you will exit if price drops by 3%” | For the entry 0.06169, TP 1% is 0.06231 and SL 3% is 0.05984. A stop entered in the exchange's SL field places an exit, while the course rule at the 3% level is to do DCA, so a price alert at -3% matches the rule |
| 8 | Order book priority | Modifying an order always sends it to the back of the queue | On many exchanges changing the price or increasing the size loses your place, while reducing the size can keep it, depending on the exchange |
| 9 | Momentum | Positive momentum means the lower-timeframe RSI is above the higher-timeframe RSI | This compares two RSI values. Momentum indicators in the standard sense measure the rate of change of price |
| 10 | Structure break | A structure break counts by wick and by close | In smart money vocabulary a break of the previous higher low is called a change of character (CHoCH), and a break of structure (BOS) means a continuation break. Section 1.3 treats a long-wick breakout with a weak close as false, which differs from counting a wick break |
| 11 | VI on the futures page | Described as an indicator, MA or EMA 55 crossing 34 | VI is the Smoothed Heiken Ashi indicator (3.2) |
| 12 | Blind trade title | The title says $2000 while the table adds up to $1000 | The blind trade amount is $1000, as confirmed |

In the online version, a diagram next to this table compares the course pattern (price lower low, RSI higher low) with hidden bullish.

### Cautions

**1. No data behind the methods.** No backtest, trade journal or win-rate data was supplied for any method. Treat every method as untested until you have recorded results yourself, ideally on a demo account or with very small size.

**2. The loss is not capped.** Nothing is sold at the 3% level and swing trades have no stop, so up to 100% of capital can end up in one coin and be held until it recovers, which may take a long time or never happen. The 5% risk rule belongs to futures. Averaging down lowers the average cost but raises the amount at risk. A loss of x needs a gain of x ÷ (1 − x) to recover:

| Loss from your average | Gain needed to recover |
|---|---|
| 10% | 11.1% |
| 20% | 25% |
| 30% | 42.9% |
| 50% | 100% |
| 80% | 400% |

Hypothetical example, not a course figure: buy at 100 (30%), DCA-1 at 90 (30%) and DCA-2 at 80 (40%). The average is 0.3×100 + 0.3×90 + 0.4×80 = 89. A 1% target from the average is 89.89, about 12.4% above the last buy.

**3. Take-profit after DCA, and break-even win rates.** The exchange's percentage fields work from the entry price of the order they are set on, so after DCA enter the take-profit as a price (average × 1.01 for 1%). If the 3% level were used as a real stop, the break-even win rate before fees is risk ÷ (risk + reward):

| Take-profit | Reward : risk | Break-even win rate |
|---|---|---|
| 1% | 1 : 3 | 75% |
| 2% | 2 : 3 | 60% |
| 3% | 1 : 1 | 50% |

**4. Fees and slippage.** One point (0.1%) is about the size of typical spot fees per side on many exchanges (check your own tier). A round trip pays fees twice. On thinly traded coins the spread can be wider than 0.1%, and a stop or market exit can fill worse than the trigger price.

**5. Fear & Greed.** Extreme fear can last a long time. CoinMarketCap's calculation is proprietary, so read the live dial for the exact cutoffs.

**6. Insider Trend.** It shows where price sits inside a range of 18 monthly candles, not a trend in the Dow sense. A coin that has fallen for a year can still sit in the upper zone. A coin with fewer than 18 monthly candles does not have the full window.

**7. RSI in uptrends.** In strong uptrends the RSI tends to stay well above 30, so an uptrend with an RSI near 30 may be rare on higher timeframes. Test it on your own charts.

**8. Heikin Ashi candles.** Their open and close are averaged from earlier candles and are not real traded prices, and the smoothing adds lag. Take entries and targets from the normal price chart.

**9. Liquidation heatmaps** are estimates of where liquidations may cluster, not actual orders.

**10. Momentum comparison.** A one-point gap between two RSI values is within noise, and the RSI of the current candle keeps changing until the candle closes.

**11. Coin hunting.** Follower counts can be inflated. A max supply shown on a listing does not prove it is locked in the contract, so verify it. The criteria do not check volume, liquidity, exchange listings, the token unlock schedule or an audit. The two BNB screenshots in the supplementary material show circulating supply of 131.51M and 92.06M, and only 131.51M is consistent with the $90.46B market cap at $687.91. Use the live data.

**12. RSI ranges differ across the material.** The original notes give 30–40 for Method 2, while the hidden bullish procedure gives 25–40. This book uses 25–40. The futures RSI levels (80–90 and 10–20) belong to futures.

**13. Claims no setup can guarantee.** That price will “definitely” bounce, that big traders always buy in ranges, and that stop hunts happen whenever big traders need liquidity are market hypotheses.

**14. Gains method.** A coin that has already risen 10–40% can reverse. The conditions on age, pairs, monitoring tag and delisting screen out some risks but not a price reversal.

**15. Blind trade.** It needs the price to recover and has no stop. With the example prices, each lot sells one step higher: lot 5 gains 100% (100 to 200), lot 4 50%, lot 3 about 33%, lot 2 50% and lot 1 1–3%. At a price of 100 the five lots hold about 4.5 coins worth $450 against $1000 invested (-55%), with an average cost of about $222.

**16. Futures.** At 20x leverage a move of roughly 5% against the position can approach liquidation (the exact level depends on the exchange and margin settings), so any stop must sit well inside that. Risking 5% of the account per trade is high compared with the 1–2% often quoted as a rule of thumb. The “high-probability setup” claim is not backed by data.

**17. Swing trades** have no stop and no time exit. A trade that does not reach 8–10% ties up capital for up to 100 days or more.

**18. Not specified by the course.** Validity and invalidation rules for order blocks beyond marking the candle zone; numeric thresholds for “high volume”, “big candle” and “strong close”; what comes after the first 300 scalping trades; an RSI zone for the bearish side of hidden bearish; the maximum acceptable loss for a spot trade; and the lecture or slide source of each method.

**19. Compulsory points and Method 2.** The course calls coin hunting, Insider Trend and Fear & Greed mandatory for swing trades, but swing Method 2 lists only coin hunting and an order block.

**20. RSI background.** The written steps say to uncheck the RSI background, while the settings screenshot shows it ticked. This is cosmetic.
