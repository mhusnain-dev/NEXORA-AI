# Tests — method-blind-trade

Static test cases for the planning pass. Use recorded price-step and price-feed fixtures supplied by the owner only; no live data and no runnable harness exists yet. This skill emits alerts, never a vote.

## AT-37 / BT-02 — owner supplies five valid steps, ladder is built
- **Given** a config entry `blind_trade_steps.<pair>` with exactly five positive prices in strictly decreasing order (for example a test fixture such as 90, 70, 50, 30, 10 — a fixture, not a project default).
- **When** the tracker loads the steps for the pair.
- **Then** the ladder uses exactly those five prices, step 1 highest to step 5 lowest, with $200 per step. The tracker never generates, derives or suggests a step, and no book example is used as a default. [AT-37, BT-02]

## AT-37 / BT-02 — missing or invalid steps fail closed
- **Given** config cases: the pair is absent; four or six prices are listed; a price is zero or negative; or the prices are not strictly decreasing.
- **When** the tracker validates the steps for the pair.
- **Then** no ladder is built, no alerts are raised, and a plain-English fail-closed reason names the problem. No step is invented or corrected to make the ladder valid. [AT-37, BT-02, SY-03]

## AT-02 / BT-01, CF-10 — buy alert at step 3, no vote
- **Given** the owner supplied five valid config steps and $200 per step ($1000 total); price has degraded to step 3 and lots 1 and 2 are already bought.
- **When** the tracker processes the step-3 touch.
- **Then** a buy alert is raised for the third $200 lot with its step number, lot number, price, data time and a plain-English reason; no `vote.schema.json` is emitted and the orchestrator counts zero votes from this skill. [AT-02, BT-01, CF-10, NR-01]

## AT-02 / BT-01 — price rising from step 5 to step 4 sells lot 5
- **Given** all five $200 lots were bought as price fell to step 5 (five purchases of $200, $1000 in total; conflict C-09).
- **When** price turns up and reaches step 4, then keeps rising one step at a time to step 1.
- **Then** a sell alert is raised for lot 5 first, then one lot per step up to step 1. No buy is added while price is rising. [AT-02, BT-01]

## BT-01 — lot 1 sold at 1 to 3 percent profit, no stop, cycle repeats
- **Given** price has climbed back to step 1 and lots 5 through 2 are sold.
- **When** lot 1 is sold and the trend reverses again.
- **Then** the alert states lot 1 is sold at a 1 to 3 percent profit; no stop and no extra take-profit rule are added (not specified for this tracker, Caution 15), and the cycle restarts with five new $200 buys from step 1. [BT-01]

## AT-02 / BT-01 — alerts use only the configured steps and carry their data
- **Given** a valid config ladder, a price feed and a recorded step touch.
- **When** a buy or sell alert is raised.
- **Then** the alert uses only the configured price for that step and carries step number, lot number, price, data time and a plain-English reason; no vote is emitted (CF-10) and no step is altered after the fact. [AT-02, BT-01, BT-02, CF-10, NR-01]

## AT-41 / BT-03 — candidate-pair scan reuses coin hunting, shortlist only
- **Given** a recorded fixture of Binance USDT pairs with their coin-hunting fields (rank, followers, total/max supply, circulating percentage, max-supply lock).
- **When** the blind-trade candidate-pair scan runs.
- **Then** it selects pairs by the existing coin-hunting gate (CH-01…CH-06) only and emits a shortlist of candidate pairs. It invents no new investment criterion, derives or suggests no price steps (BT-02 unchanged), casts no vote (CF-10 unchanged) and builds no ladder/alert until the owner supplies five valid steps. A pair failing any CH criterion is excluded. [AT-41, BT-03, CH-01…CH-06, BT-02, CF-10]

## AT-41 / BT-03 — missing or stale coin-hunting data fails closed
- **Given** a recorded fixture where a pair's coin-hunting fields are missing or stale.
- **When** the blind-trade candidate-pair scan runs.
- **Then** no candidate is produced for that pair, with a plain-English fail-closed reason; no criterion is relaxed and no price step is invented. [AT-41, BT-03, SY-03]

## AT-42 / BT-04 — always-on worker checks steps only at the 15-minute candle close
- **Given** a recorded fixture of closed-candle price readings at 15-minute UTC boundaries (00, 15, 30, 45 past the hour) for a tracked pair with a valid owner-supplied ladder.
- **When** the always-on ladder monitor runs.
- **Then** it checks price steps only at each 15-minute UTC candle close, reusing the SY-09/NR-01 cadence and closed candles; each alert is tied to its candle-close time. The worker stays up continuously (no scheduled sleep/shutdown — a deployment property). No new cadence number, no faster or unclosed-price polling, and no change to SY-11 or NR-01. [AT-42, BT-04, SY-09, NR-01, SY-11]

## AT-43 / BT-05 — one alert per step touch at the candle close, shared channel
- **Given** a recorded ladder with owner-supplied steps (BT-02) and closed-candle price touches at 15-minute UTC boundaries, plus one sub-candle (unclosed) touch.
- **When** the ladder monitor checks steps and alerts are delivered.
- **Then** exactly one alert is delivered per step actually touched at a 15-minute UTC candle close, tied to its candle-close time and sent to the existing shared `TELEGRAM_CHANNEL_ID`; the unclosed touch sends no alert and no "every moment" alert is sent when no step is touched. No new channel field is invented. [AT-43, BT-05, BT-04, NR-01, Q-35]

## AT-44 / NW-07 — retry once then Discord webhook fallback with plain-English reason
- **Given** a recorded Telegram send failure for a step alert, `telegram_send_retries` = 1 (NR-27), and a recorded Discord webhook response.
- **When** `support-notifier` delivers the alert.
- **Then** it retries exactly once (no invented backoff); if Telegram still fails, the alert is sent through the Discord webhook with a plain-English `fallback_reason` stating that Telegram delivery failed and that is why it appears there. No URL/endpoint/field is invented, the secret is only the env-var name `DISCORD_WEBHOOK_URL`, and no vote or signal is created. [AT-44, NW-07, NR-27, BT-05, SY-01]

## AT-42 / BT-04 — no sub-candle or unclosed-price check, stale data fails closed
- **Given** a recorded fixture where an unclosed (sub-15-minute) price would touch a step, or where price data at a candle close is missing or stale.
- **When** the always-on ladder monitor runs.
- **Then** no alert is raised from the unclosed price (NR-01 closed candles only), and missing or stale data at a check fails closed with no alert. No cadence is relaxed and no LLM call is used for the deterministic step check. [AT-42, BT-04, NR-01, SY-03]

## SY-03 / SY-01 — stale feed fails closed and no order is placed
- **Given** a recorded fixture where the price feed for the tracked pair is missing or stale.
- **When** the tracker checks for touched steps.
- **Then** it raises no alert and never places an order, uses a wallet or withdraws; owner-facing alerts always carry the disclaimer and no promise of profit. [SY-03, SY-01, SY-07, BT-01, AT-31]
