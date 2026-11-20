# 03. Skill catalog

Create one skill per entry below with the skill-creator skill. Each skill folder contains `SKILL.md` (frontmatter `name` and `description`, then instructions), references to the study book section it comes from, the schemas it uses, and test cases. Rules are written in plain, checkable steps. Every rule cites its ID from `docs/11_traceability_matrix.md` and the numeric definitions from `docs/04_numeric_rules_draft.md`.

Method workers answer with `schemas/vote.schema.json`. Study book chapter numbers refer to `source/Crypto_Trading_Study_Book_V2.md`.

Common outputs for method workers: `entry`, `watch_levels` (E2 and E3), `invalidation`, `evidence`, `rule_ids`, a short plain-English `reasoning`. Take profits are added by the signal engine from the style (scalp 1, 2, 3%; swing 8, 9, 10%).

Total: 28 skills (1 orchestrator, 2 gates, 12 spot methods, 4 futures methods, 7 support, 1 signal engine, 1 model self-test).

---

## A. Orchestrator

### orchestrator-scan-and-confirm
- Purpose: run the scan, dispatch workers, collect votes, apply the confirmation rule, control caution mode, rank and hand confirmed signals to the signal engine. Duties in `docs/02_architecture.md`.
- Inputs: pair list, cached coin-hunting results, News Watch-Dog state, worker results.
- Output: confirmed signal requests; a decision log with a reason for every rejection (Q-31 part A, no schema); and one separate structured trading recommendation per published signal validated against `schemas/trading_recommendation.schema.json` (CF-11, AT-35; Q-31 part B) — WHAT / WHERE / AT WHAT PRICE / ≥3 take profits, `not_ready` + missing_fields when data is missing, `no_auto_execution: true`.
- Must: re-calculate key numbers of each vote with code; drop incomplete, late or failed votes; never create a vote; never relax a rule; respect the LLM call budget.
- Tests: a coin with 3 valid scalp votes is confirmed; with 2 it is not; a vote that stops being true before release is dropped; Level 2 news blocks the coin; Level 3 pauses everything; one worker timing out does not stop the scan.

## B. Gates

### gate-coin-hunting
- Source: study book 4.1. Rules NR-18. Applies to every method.
- Conditions: rank <= 500; followers > 200,000; total supply 1M to 50B; circulating/total >= 70%; max supply listed (finite). Also confirms the pair trades on Binance.
- Data: CoinMarketCap API and page read for the star count (see `docs/06`). Cache and refresh daily.
- Output: pass or fail with the five values.
- Tests: BNB example from the book passes the supply check (70% of 131.51M = 92.06M); a coin with 60% circulating fails.

### gate-news-watchdog
- Source: `docs/02_architecture.md` (News Watch-Dog).
- Behaviour: every 5 minutes open the TradingView crypto news pages with Playwright, read new headlines, classify each with the AI using `schemas/news_alert.schema.json`, raise alerts by level, notify the owner (web app and Telegram), tell the orchestrator.
- Must: show headline and link; merge duplicates; never present a level as a fact about the market; Level 3 stays until cleared.
- Tests: a hack headline about one coin gives Level 2 and blocks that coin only; a market-wide crash headline gives Level 3 and pauses all; a duplicate headline creates no second alert; an expired session raises a SessionProblem event (pop-up with sound and Telegram).

## C. Spot method workers (12)

### method-price-action (scalp, votes) - book 5.4 Method 1
- Conditions: PA-01 1D trend up or consolidation (NR-04) with 1D support and resistance (NR-06). PA-02 on the 1H chart an engulfing candle at that support (NR-07). PA-03 liquidity valid at 12h, 24h and 48h (NR-13, via `support-liquidity`). PA-04 RSI approximately 30 (NR-08) on the 1H chart (the timeframe the method ends on; to be confirmed). PA-05 momentum: 30-minute RSI > 1H RSI.
- Entry: NR-16. Size 30%.
- E2 (DCA-1): a 4H support passing the 7-point check: 1D trend up or consolidation; 1D S/R; 4H chart; engulfing on 4H; 4H RSI near 30; momentum 2H RSI > 4H RSI; liquidity at 12h/24h/48h.
- E3 (DCA-2): a 1D support passing the 6-point check: 1D trend up or consolidation; 1D S/R; engulfing on 1D; liquidity at 12h/24h/48h; 1D RSI near 30; momentum 4H RSI > 1D RSI.
- Tests: all five conditions true gives a buy vote; liquidity failing at 48h gives none.

### method-hidden-bullish (scalp, votes) - book 3.4 and 5.4 Method 2
- Conditions: HB-01 on the 1H chart the course's hidden bullish pattern (NR-15) with RSI between 25 and 40 at both lows; HB-02 30-minute momentum positive.
- Entry: close of the candle that confirms the second pivot (NR-15, NR-16). Size 30%.
- E2: Method 1's DCA-1 (4H) settings. E3: Method 1's DCA-2 (1D) settings.
- Notes field: `course_name: hidden_bullish`, `standard_name: regular_bullish_divergence`.
- Tests: price lower low with RSI higher low and RSI inside 25-40 gives a buy; RSI 45 at a low fails.

### method-vi-smoothed-ha (scalp, votes) - book 5.4 Method 3
- Conditions: VI-01 trend up on 1D and 1H (NR-04). VI-02 RSI was around 45-50 and crosses up through 55 (NR-21). VI-03 VI state GREEN at the cross, or TRANSPARENT with the previous candle RED, and a transparent candle exists between red and green within the last 6 candles (NR-14, NR-21). VI-04 30-minute momentum positive.
- Entry: close of the signal candle. Size 30%.
- E2: 1H price action (NR-09) at a support below. E3: 4H price action.
- Tests: cross with red, transparent, green sequence gives a buy; cross while VI is red fails.

### method-sentiment (scalp, votes) - book 5.4 Method 4
- Conditions: SE-01 Coinglass RSI heatmap on 1H shows RSI <= 25 (NR-13 reading via browser). SE-02 TradingView technical summary reads Strong Sell on 1H and 4H (1D Buy is preferred, not required). SE-03 a support line below price and a second support line at the liquidation-heatmap price nearest the current price. SE-04 the 1H summary still reads Strong Sell. SE-05 basic price action (NR-09).
- Entry: 1 point (0.1%) above the **first** support line (below current price), NR-16 / Q-13. The liquidation-heatmap line stays evidence only. Size 30%.
- E2: 4H price action. E3: 1D price action.
- "Strong Sell" means the technical rating, not a supply zone. If TradingView cannot be read, fail closed — no locally calculated Binance fallback is substituted (Q-10 / C-13).
- The book's "massive selling panic" variant is skipped (owner decision Q-13); no numeric definition exists.

### method-gains (scalp, votes) - book 5.4 Method 5
- Conditions: GA-01 to GA-06 are the six Binance conditions in NR-19 (top 7 gainer; three pairs; pump 10-40%; at least 8 months old; no monitoring tag; not about to be delisted). GA-07 basic price action on 1H (NR-09; PROPOSED parameter, Q-14). GA-08 reads the Monitoring Tag (base asset, Binance Markets Overview / Monitoring) and delisting status (Binance Support Center → Announcements → Delisting) from official pages via Playwright; token delisting is distinct from single-pair removal; fail closed / UNVERIFIED with no buy vote on missing, stale or ambiguous data (Q-14 part 2 / OI-06 part 2, APPROVED, AT-36).
- Entry: close of the confirming candle. Size 30%. E2: 1H price action. E3: 4H price action.

### method-blind-trade (does not vote) - book 5.4 Method 6
- A ladder tracker, not a signal source. The owner supplies five explicit prices per pair in the config file (`blind_trade_steps.<pair>`) and $200 per step ($1000 in total). BT-02 (APPROVED, AT-37): exactly five positive, strictly decreasing prices (step 1 highest to step 5 lowest); missing or invalid steps give no ladder and no alerts (fail closed). Never generate or suggest steps; the book's 600/400/300/200/100 is an example, not a default.
- Candidate-pair scan BT-03 (APPROVED, AT-41, Q-33/OI-21): "the requirements of investments" are the existing coin-hunting criteria CH-01…CH-06 — no new criterion invented. The scan emits a shortlist of candidate pairs only: no derived price (BT-02 unchanged), no vote (CF-10 unchanged) and no ladder/alert until five owner steps exist; failing pairs are excluded and missing/stale data fails closed.
- Monitoring BT-04 (APPROVED, AT-42, Q-34/OI-22): "never sleeps" = an always-on ladder-monitor worker (deployment property, not a trading rule). Steps are checked only at each 15-minute UTC candle close via the existing SY-09/NR-01 cadence and closed candles, with each alert tied to its candle-close time; no new cadence, no faster/unclosed polling, no change to SY-11 or NR-01.
- Step alerts BT-05 (APPROVED, AT-43, Q-35/OI-23): one alert per step actually touched at the 15-minute candle close, delivered to the existing shared `TELEGRAM_CHANNEL_ID` (no new field, no "every moment" spam). Delivery, retry-once and Discord fallback are handled by `support-notifier` (NW-07/NR-27/AT-44).
- Behaviour: alert at each buy step; when price turns up from step 5 to 4 alert to sell the lot bought at step 5; continue up to step 1; lot 1 sells at a 1-3% profit; repeat the cycle when the trend reverses. No stop (COURSE).
- Tests: valid config builds the ladder; missing/invalid steps fail closed (AT-37); price touching step 3 alerts a buy of the third lot; price rising from 5 to 4 alerts the sale of lot 5.

### method-swing-fear-greed (swing, votes) - book 6 Method 1
- Conditions: SF-01 coin hunting passed. SF-02 Insider Trend reading available on 1M (IT-01); Bullish or Middle permits a buy, Bearish blocks it (Q-02). SF-03 Fear & Greed index <= 19 (NR-20). Coin Hunting, Insider Trend and Fear & Greed are all mandatory.
- Entry: current price when the index first reaches <= 19. Size 30% of capital. DCA: another 30% when the index <= 9. E2 is a condition-based watch entry (`index <= 9`), no fixed price (Q-16).
- Take profits 8, 9, 10%. No stop.

### method-swing-order-block (swing, votes) - book 6 Method 2
- Conditions: SO-01 coin hunting passed. SO-02 an order block (NR-12) on 1D, 1W or 1M with price touching its zone.
- Entry: the zone high. Size 30% of capital. DCA: 30% of the rest if price falls; then 40% of the rest at a second order block. Take profits 8, 9, 10%. No stop. The book does not list Fear & Greed for this method.

### method-engulfing-candle (scalp PROPOSED, votes) - book 1.4
- Conditions: EN-01 uptrend (timeframe OPEN). EN-02 price back at a demand zone (NR-06, NR-07). EN-03 a bullish engulfing candle.
- Entry: close of the engulfing candle. The method's own stop sits below the zone (COURSE) and is reported as `invalidation`, not as a futures stop. The method's own target (at or 1 point below resistance) is shown as information next to the approved take profits (conflict listed in open items).

### method-support-rsi (scalp PROPOSED, votes) - book 5.1
- Conditions: SR-01 price at a 1D support (NR-07). SR-02 RSI at 30 on the support chart, or if RSI is 45-55: 4H RSI at 30-33, otherwise 1H RSI at 30-32 or 34-35. SR-03 dual confirmation: support and RSI both true. If RSI is above 50 and away from support, wait. RSI 54 on a support is not a good support.
- Entry: close of the confirming candle.

### method-consolidation (scalp PROPOSED, votes) - book 5.2
- Conditions: CO-01 consolidation (NR-04). CO-02 support and resistance at engulfing candles (NR-06) with a middle resistance (NR-10). CO-03 price at the support.
- Entry: the support. The method's own sell level (1 point below the resistance line) is shown as information next to the approved take profits.

### method-order-block-trades (scalp PROPOSED, votes) - book 1.2
- Conditions: OT-01 an order block (NR-12) was drawn. OT-02 Trade 1: price retests the FVG line (NR-11). OT-03 Trade 2: price drops to the order block and touches it.
- Targets: 1-3% on the 1D chart, 1% on the 1H chart (COURSE). Entry: the touched level.

## D. Futures method workers (4)

For all four: market futures, style scalp, direction long or short. Signals need 3 of the 4 and both gates. Values marked PROPOSED are parameters.

### method-fut-insider-trend-bearish
- Condition: the Insider Trend reading (IT-01) is Bullish, MAY vote long through a named configurable parameter; only the full Bearish zone (price < M2) votes short (Q-01/Q-04). "ST Bearish" has no definition and is ignored.

### method-fut-hidden-bearish
- Condition: hidden bearish (mirror of NR-15, RSI zone PROPOSED 60-75), vote short. Mirror hidden bullish is the long vote (APPROVED as a proposal).

### method-fut-rsi-extremes
- Conditions: RSI between 80 and 90 on the 15-minute chart votes short; RSI between 10 and 20 votes long (Q-12). 5m and 1m variants are OPEN — not implemented; "maximum 15-minute" is a ceiling, not a list.

### method-fut-vi-ema-cross
- Conditions: EMA(34) crosses below EMA(55) with the Smoothed Heiken Ashi colour RED votes short. The mirror votes long (PROPOSED). Price source = close and cross age = latest closed candle (Q-11); timeframe = 15m as a named PROPOSED parameter. See `docs/05_indicator_specs.md`.

## E. Support workers (7)

### support-market-context
- Returns the Insider Trend zone and levels (S, M2, M1, R, price) and the Fear & Greed value and level. Needs 18 monthly candles.

### support-liquidity
- Applies NR-13 to a price level and a list of ranges (12h, 24h, 48h) using the Coinglass liquidation heatmap through Playwright. Returns valid or not with the data used and the reading method. On a session problem it raises SessionProblem and returns no result (fail closed).

### support-exchange-listing
- Returns the exchanges where the pair trades, ordered Binance, Bybit, Bitget, OKX, with each symbol. Uses public market-data endpoints of each exchange (read the official docs; no keys).

### support-risk-sizing
- Spot: 30/30/40 sizes as percentages. Futures: stop, size, leverage, combined risk with all entries filled, caps 1% risk (max 5%) and 5x leverage (max 20x). Exact liquidation price from official Binance maintenance-margin tier data (FU-10, APPROVED) via Playwright/official docs (default) or the read-only Binance API key as an alternative method inside the same rule; missing/stale/ambiguous => exact price UNVERIFIED and not shown, flagged fallback to the PROPOSED 2x-stop estimate (FU-04). CoinGlass heatmap is separate market-wide context (NR-13); CoinMarketCap has no liquidation field. No maximum stop-distance cap (NR-23 5% removed — AT-39).

### support-loss-guard
- Follows open signals and the owner's fills (read-only key). Applies the loss steps, runs the watch-level re-checks and sends "buy now" or "skip", recalculates the average and the average-based take profits, applies the cooldown after a stop-out. Never suggests extra buying on a losing futures trade.

### support-validator
- Records every vote and signal, follows the real price path, and records which take profits were reached, whether DCA levels or the stop were hit, time taken, drawdown. Reports per method and per parameter set. Runs shadow mode. Evidence targets in D21.

### support-notifier
- Delivers events to the web app and Telegram: new signal, DCA result, news alert, withdrawn signal, session problem (pop-up with sound), system error, plus blind-trade step alerts (BT-05). Retries failed sends.
- Retry/fallback (NW-07, NR-27, Q-35/OI-23, AT-44): retry once (`telegram_send_retries` = 1, no invented backoff), then a Discord webhook secondary fallback whose message states in plain English that Telegram delivery failed and that is why it appears there. Endpoint from official Discord docs at implementation (no invented URL/field); only new field is env-var name `DISCORD_WEBHOOK_URL` in docs/07. Six event types and SY-07 disclaimer unchanged.

## F. Engine and utility

### signal-engine-lifecycle
- Builds a `signal.schema.json` object from confirmed votes: orders exchanges, builds E1 to E3 with sizes, adds at least three take profits for every entry (D13, D17), adds the stop and futures fields, sets expiry (NR-17), tracks the state machine and outcome.
- Tests: every entry has 3 take profits; a futures signal without a stop is rejected; expiry sets the state to expired.

### llm-model-selftest
- At first start and daily: list the models the NVIDIA key can use, test each candidate for plain chat, tool calling and image input, save the result and the measured rate limit, and recommend a model per role. Never print the key.
