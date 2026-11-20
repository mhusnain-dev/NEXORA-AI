# QUESTIONS.md — conflicts, gaps and assumptions for the owner

Living document. Update it whenever the owner answers: record the answer, then update
`docs/10_open_items_and_risks.md`, `docs/11_traceability_matrix.md` and any spec or skill
that used the open item.

## How to use this file
- Write in simple words. Do not decide for the owner; ask.
- Ask **one topic at a time**. Follow the order in "Ask order" below.
- Rank = how much it blocks work: **BLOCKING** (the thing cannot be built correctly until answered), **HIGH**, **MEDIUM**, **LOW**.
- "Source" points to the file/rule that raised it. Nothing here is invented.

## Resolution status (updated 2026-11-19)

Questions marked RESOLVED were decided by the owner; their full answers are in the Answers log
at the end of this file. "PARTLY OPEN" means part of the question is decided and the rest stays
OPEN. Items marked OPEN or DEFERRED are not implemented.

| Q | Topic | Status | Decision in short |
|---|---|---|---|
| Q-01…Q-10 | First decision batch | RESOLVED | See Answers log |
| Q-11 | Futures VI cross | RESOLVED | Price source = close and cross age = latest closed candle APPROVED; timeframe = 15m, named PROPOSED parameter |
| Q-12 | Futures RSI timeframes | RESOLVED | 15m only; 5m/1m not implemented |
| Q-13 | Sentiment reference line | RESOLVED | First support line (below current price); "massive selling panic" variant skipped, not implemented |
| Q-14 | Gains method | RESOLVED | Three-pair rule approved; GA-07 timeframe = 1H PROPOSED; monitoring-tag / delisting source = official Binance pages via Playwright, rule GA-08 (APPROVED), test AT-36 |
| Q-15 | Blind trade steps | RESOLVED | Owner supplies five explicit prices per pair in config; rule BT-02 (APPROVED), test AT-37; no generated or suggested steps |
| Q-16 | Swing E2/E3 | RESOLVED | Condition-based watch entries, no fixed price (index <= 9; second order block). Method 2 needs Insider Trend + Fear & Greed |
| Q-17 | Futures stop | RESOLVED | 0.5×ATR buffer approved; 5% max stop distance REMOVED (no cap; risk per trade still ≤5%); exact liquidation price from official Binance data (FU-10, APPROVED), flagged 2× fallback; 2× proxy stays PROPOSED |
| Q-18 | Futures account size | RESOLVED | Signal shows percentages only; read-only balance stays Loss Guard only |
| Q-19 | Region and secrets | PARTLY OPEN | Singapore first, tested in Phase 0; secrets supplied as env vars at deployment |
| Q-20 | Models / rate limit | MEASUREMENT | Self-test decides models; real limit read from owner's account; no pre-decision |
| Q-21 | Technology choices | RESOLVED | Approved as drafted; real-time transport = server-sent events (SSE) |
| Q-22 | Spot signal expiry | RESOLVED | 2 candles (already approved in Q-01 group 4); status corrected |
| Q-23 | Exchange order | RESOLVED | Binance, then Bybit, Bitget, OKX — approved |
| Q-24 | Level 3 pop-up | RESOLVED | Include it behind a named configurable flag |
| Q-25 | Level 2 timeout | RESOLVED | 6 hours (already approved in Q-01 group 4); status corrected |
| Q-26 | News interval | RESOLVED | 5 minutes |
| Q-27 | Browser throttle | RESOLVED | 6 page loads per minute |
| Q-28 | Scan-start candle | RESOLVED | 15-minute UTC candle close starts the scan; no invented delay |
| Q-29 | Other futures parameters | RESOLVED as PROPOSED | Keep 50/30/20, 1R/2R/3R + 40/30/30, 2× proxy and expiry as named PROPOSED parameters, flagged |
| Q-30 | Telegram sharing | RESOLVED | Owner checks local rules before sharing the channel; no system change |
| Q-31 | Decision-log schema | RESOLVED (split) | Part A: decision log stays plain-English, no schema. Part B: new structured trading recommendation schema created — rule CF-11, test AT-35 |
| Q-33 | Investment-pair scan for blind trade | RESOLVED | Reuses coin-hunting gate CH-01…06; shortlist only, no derived prices |
| Q-34 | Continuous monitoring / "never sleeps" | RESOLVED | Always-on worker; checks at 15-min candle close (SY-09/NR-01), no new cadence |
| Q-35 | Telegram alerts on every step | RESOLVED | One alert per step touch at 15-min candle close; shared channel; retry once then Discord webhook fallback |
| Q-32 | Throttle rule ID | RESOLVED | Add traceability rule SY-11 with a test |

---

## BLOCKING

### Q-01 — May we use the numeric rules as drafted? (OI-13, D22)
The numbers behind the rules (NR-01 to NR-26 in `docs/04`) were written by the assistant, not by you. Do you approve them as they are, or will you change any default?
- **Why it blocks:** every rule, skill, indicator and test uses these numbers.
- **Source:** `docs/04` header, `docs/01` D22, `docs/10` OI-13.

### Q-02 — Insider Trend: which zones allow a swing buy? (OI-01)
The Insider Trend gives five levels (S, M2, M1, R and price). The book does not say which of these zones means "buy". Which zones are allowed?
- **Why it blocks:** the swing fear-and-greed method cannot decide "buy" or "wait" (rule SF-02).
- **Source:** `docs/03` SF-02, `docs/10` OI-01, book ch. 2.2 / Caution 6.

### Q-03 — Futures: may the Bullish Insider Trend zone vote long? (OI-02)
Right now only the Bearish reading votes short. You approved the mirrored confirmations as a proposal. Do you allow the Bullish reading to vote long?
- **Why it blocks:** without it, a futures long signal needs all three of the other futures skills to agree.
- **Source:** `docs/01` D18, `docs/10` OI-02, `docs/03` futures section.

### Q-04 — What does "ST Bearish" mean? (OI-01)
The futures tips say "bearish or ST (short term) bearish". The book never defines "ST Bearish". What is it?
- **Why it blocks:** the futures Insider Trend short vote is incomplete without it.
- **Source:** book ch. 8 point 1, `docs/05` IT-01, `docs/10` OI-01.

### Q-05 — The four proposed scalp methods have their own targets. Show both? (OI-09)
Engulfing, support-RSI, consolidation and order-block-trades are PROPOSED as scalp voters. The book gives them their own 1–3% targets. We plan to show the approved take profits (1%, 2%, 3% from entry) and show the method's own target only as information. Is that what you want?
- **Why it blocks:** four skills cannot be finished.
- **Source:** `docs/10` OI-09, `docs/03` methods EN/CO/OT, `docs/01` D13.

### Q-06 — Two method details: RSI timing and the RSI band (OI-10)
1. In the price-action method, which chart's RSI counts for "approximately 30"? We assumed the 1-hour chart.
2. For hidden bullish, the book's own notes say RSI 25–40; the original notes say 30–40. Which one?
- **Why it blocks:** price-action and hidden-bullish cannot be finished.
- **Source:** `docs/10` OI-10, `docs/11` PA-04, `docs/05` HB-01.

### Q-07 — Do you approve the shadow-mode evidence targets? (OI-12, D21)
The targets are: spot scalp 100 completed signals and 4 weeks; futures 100 and 4 weeks; spot swing 50 and 12 weeks. These are PROPOSED. Approved as written, or changed?
- **Why it blocks:** the Validator cannot know when a method may be called reliable.
- **Source:** `docs/01` D21, `docs/10` OI-12, `docs/11` SY-06.

### Q-08 — How do we read TradingView and Coinglass, and is it allowed? (OI-16)
Should we read the pages' own data responses, or read screenshots as images? Do the sites' terms allow this kind of automated reading?
- **Why it blocks:** the browser service, News Watch-Dog, Sentiment and Liquidity all depend on it.
- **Source:** `docs/10` OI-16, `docs/06` discovery tasks, `docs/11` R-04.

### Q-09 — Approve the proposed confirmation rules? (CF-05, CF-08, CF-09)
Three rules are PROPOSED: the orchestrator re-checks key numbers in code (CF-08); scalp and swing votes are never counted together (CF-09); a futures signal needs 3 of the 4 futures skills (CF-05). Approve all three, or change any?
- **Why it blocks:** the orchestrator's core decision logic.
- **Source:** `docs/11` CF-05, CF-08, CF-09; `docs/02` confirmation rule.

### Q-10 — RESOLVED by owner architectural decision: TradingView is the analytical source of truth
The owner directed (2026-11-19): **do NOT build an independent indicator-calculation engine as a replacement for TradingView.** TradingView's real web app is the analytical source of truth; Playwright is the browser-interaction layer; NVIDIA is the AI brain; our agents read/interpret TradingView information and apply the owner's documented rules.

Consequences:
- Do not finalize the indicator-integration architecture or build complete indicator agents until a **Phase 0 feasibility investigation** is complete and owner-reviewed. Keep unresolved technical decisions OPEN.
- Keep two things separate: (A) **data-extraction accuracy** — does the system correctly read what TradingView displays; (B) **independent-calculation tolerance** — only relevant if TradingView's real output cannot be accessed. Do not introduce arbitrary RSI/MACD/price tolerances now. Do not silently substitute an independently calculated value or invent an indicator state; document the limitation and investigate alternatives.
- Phase 0 deliverable: a proof of concept on ≥3 coins, ≥2 timeframes, multiple indicators, with actual TradingView screenshots and extracted information; document what is reliably accessible, what needs screenshot interpretation, what is inaccessible, extraction accuracy and failure cases, account/platform limits, and the recommended approach.
- This **overrides** assistant-drafted PROPOSED rules (docs/02 in-code indicator library; docs/05 "all indicators calculated in code"; AT-22 tolerance exit test; SY-04 "code calculates numbers"). AGENTS.md and `specs/constitution.md` need a matching update — proposed in the Phase 0 plan, pending owner approval.
- **Source:** owner answer to Q-10, 2026-11-19; conflicts C-13…C-16 below.

---

## HIGH

### Q-11 — Futures VI cross: timeframe, price source, age (OI-03)
For the EMA(34)/EMA(55) cross: which timeframe, is the price the candle close (we assumed yes), and how many candles back may the cross be counted (we proposed: the latest closed candle)?
- **Source:** `docs/10` OI-03, `docs/05` "Futures VI cross", `docs/01` D19.

### Q-12 — Futures RSI extremes: which timeframes? (OI-04)
The book says "maximum 15-minute timeframe". Do we use only 15 minutes, or also 5 and 1 minute? We defaulted to 15 minutes.
- **Source:** `docs/10` OI-04, `docs/03` method-fut-rsi-extremes, book ch. 8 point 3.

### Q-13 — Sentiment method: which support line, and the panic variant (OI-05)
1. The method draws two support lines. Which one is the entry reference?
2. The book also describes a "massive selling panic" version with no numeric definition. Should we skip it?
- **Source:** `docs/10` OI-05, `docs/03` method-sentiment SE-04.

### Q-14 — Gains method: timeframe, tag source, delisting source (OI-06)
1. Which timeframe for "basic price action"?
2. Where do we read the Binance "monitoring tag" and delisting announcements?
3. Confirm the rule that the asset must be listed against USDT, FDUSD and USDC (three pairs).
- **Source:** `docs/10` OI-06, `docs/04` NR-19, `docs/06` discovery task.
- **Owner decision (2026-11-19):** part 1 = 1H (PROPOSED parameter `gains_price_action_timeframe`);
  part 3 = three-pair rule already approved with NR-19. Part 2 is now RESOLVED: read both facts
  from official Binance pages with Playwright — Markets Overview / Monitoring section for an active
  Monitoring Tag on the **base asset**, and Support Center → Announcements → Delisting for a
  relevant announced delisting (token delisting distinguished from single-pair removal). Recorded as
  **GA-08** (APPROVED) with test **AT-36**; config keys `gains_monitoring_tag_source`,
  `gains_delisting_source`, `gains_source_cache_scope` = `scan`. Respect SY-11 (≤6 page loads/min),
  capture evidence per decision, cache only within a scan, and fail closed with UNVERIFIED and no buy
  vote when data is missing, stale or ambiguous. The source layer is modular for a future verified
  official API. The Gains method's other conditions are unchanged. Status: RESOLVED.

### Q-15 — Blind trade: how are the five price steps chosen? (OI-07)
You supply five steps and $200 each ($1000 total). We will not generate ladders until you tell us how the steps are picked.
- **Source:** `docs/10` OI-07, `docs/03` method-blind-trade, book Corrections 12.
- **Owner decision (2026-11-19):** option 1 — the owner supplies five explicit prices per pair in the
  single config file. The tracker only reads them; it never derives, generates or suggests a step.
  Exactly five positive prices in strictly decreasing order (step 1 highest to step 5 lowest) are
  required; a missing pair, wrong count, non-positive price or non-decreasing order gives no ladder,
  no alerts and a plain-English fail-closed reason. Recorded as **BT-02** (APPROVED) with test
  **AT-37**. The book's 600/400/300/200/100 remains an example, never a default. The $200 × 5 =
  $1000 amount, the one-lot-per-step-up selling, lot 1 at 1–3%, the absence of a stop and CF-10
  (blind trade does not vote) are unchanged. Status: RESOLVED.

### Q-16 — Swing methods: entries 2 and 3, and Method 2 conditions (OI-08)
1. Entry 2 is "index <= 9" and Entry 3 is "a second order block" — what prices do we show?
2. Does swing Method 2 also need Insider Trend and Fear & Greed, or only the order block?
- **Source:** `docs/10` OI-08, `docs/03` swing methods.

### Q-17 — Futures stop and liquidation (OI-14)
The stop buffer (0.5 ATR), the maximum stop distance (5%) and the liquidation formula (Binance margin tiers) were PROPOSED or OPEN. What values and formula should we use?
- **Source:** `docs/10` OI-14, `docs/04` NR-23, `docs/05` "Futures sizing".
- **Owner decision (2026-11-19):** part 1 (buffer 0.5×ATR) was already approved. Part 2: the 5%
  maximum **stop distance** is REMOVED — the book's 5% is risk per trade (FU-02), not stop distance;
  no stop-distance cap is applied. Part 3: the exact liquidation price is read from official Binance
  maintenance-margin tier data via Playwright/official docs — **FU-10** (APPROVED) with test **AT-38**,
  config keys `futures_liquidation_source` and `futures_liquidation_cache_scope` = `scan`, evidence and
  per-scan cache, modular source layer; no formula, tier table or URL is invented. When the reading is
  missing, stale, unreadable or ambiguous, the exact price is UNVERIFIED and not shown; the signal uses
  the PROPOSED 2×-stop estimate (FU-04) with a flag and can still be released — no threshold relaxed.
  The removal is checked by **AT-39**.
- **Owner source clarification (2026-11-19):** the owner recommended collecting liquidation data from CoinGlass, Binance and CoinMarketCap. Resolved into three parts: (a) the **exact position liquidation price** stays inside FU-10 and is read from official Binance maintenance-margin tier data by either Playwright/official docs (default) or the **read-only Binance API key** as an alternative method — same evidence, per-scan cache and fail-closed fallback; (b) the **CoinGlass liquidation heatmap** is a separate **market-wide** level input under NR-13, not a source for the exact price; (c) **CoinMarketCap has no documented liquidation field and stays out of liquidation**. No endpoint, field, formula or tier is invented. Status: RESOLVED.

### Q-18 — Futures account size (OI-15)
For the 1% risk calculation, do we read the balance from the read-only Binance key, use a setting, or show percentages only?
- **Source:** `docs/10` OI-15, `docs/05` "Futures sizing".

### Q-19 — Region and secrets (D20, OI-19)
Confirm Singapore as the Railway region (we will test Binance access from there first). Before deployment, provide the secrets: NVIDIA, Binance (read-only), CMC, Telegram bot token and channel id. We never store them in the repo.
- **Source:** `docs/01` D20, `docs/07`, `docs/10` OI-19.
- **Status note (2026-11-19):** the owner decision is already logged (answer log below). What remains is a **runtime gate, not a decision**: the Singapore Binance-call result in Phase 0 and the actual values / session files supplied at deployment in Phase 4. Do not re-ask as a design question and do not invent a region, value or secret.

### Q-20 — Which AI models and what is the real rate limit? (OI-18)
The model self-test will report which NVIDIA models answer, which support tool calls and images, and the real request limit. We need your account's real limit before we can set the queue sizes.
- **Source:** `docs/10` OI-18, `docs/06` NVIDIA section.
- **Status note (2026-11-19):** the owner decision is already logged (answer log below). What remains is a **measurement, not a decision**: run `skills/llm-model-selftest` in Phase 0 and size queues from the measured value. No model or limit is pre-decided; no valid model → no signal.

### Q-21 — Approve the proposed technology choices? (docs/07)
Next.js dashboard, FastAPI API, Python engine, Playwright browser service, PostgreSQL and Redis are all PROPOSED. Keep them or change any?
- **Source:** `docs/07` "Services" (note: "The technology choices and the split are PROPOSED").

---

## MEDIUM

### Q-22 — Spot signal expiry (OI-11)
We proposed 2 candles of the trigger timeframe. Approved?
- **Source:** `docs/10` OI-11, `docs/04` NR-17.

### Q-23 — Exchange order after Binance (OI-17)
Binance is first (approved). We proposed Bybit, Bitget, OKX after it. Confirm the order?
- **Source:** `docs/01` D10, `docs/10` OI-17.

### Q-24 — Level 3 pop-up with sound (OI-20)
The app pop-up with sound for Level 3 news alerts is PROPOSED. Include it?
- **Source:** `docs/10` OI-20, `docs/02` News Watch-Dog.

### Q-25 — Level 2 news timeout: 6 hours? (NR-26)
A Level 2 alert ends after you clear it, or after 6 hours with no new related headline (PROPOSED). Confirm 6 hours?
- **Source:** `docs/04` NR-26, `docs/02` News Watch-Dog.

### Q-26 — News check interval: 5 minutes?
The News Watch-Dog is planned to check every 5 minutes (PROPOSED). Confirm?
- **Source:** `docs/02` News Watch-Dog, `docs/07` env vars.

### Q-27 — Browser throttle: 6 page loads per minute?
We proposed at most 6 Playwright page loads per minute in total (PROPOSED). Confirm the number?
- **Source:** `docs/06` TradingView throttle.

### Q-28 — Which candle close starts the 15-minute scan? (gap)
The scan runs "every 15 minutes, just after the candle closes", but the book does not say which timeframe's close triggers it. Is it the 15-minute candle?
- **Source:** `docs/02` "The scan", `docs/01` D09, `docs/04` NR-01.
- **Owner decision (2026-11-19):** the trigger is the **15-minute UTC candle close** (00, 15, 30 and
  45 minutes past the hour). "Just after" means that close boundary itself; **no fixed delay is
  invented** and no other timeframe triggers the scan. All values are evaluated as of that close
  (NR-01). SY-09 and NR-01 were updated and **AT-40** was added. Status: RESOLVED.

### Q-29 — Other proposed futures parameters (docs/02)
Up to 3 entries sized 50/30/20, take profits 1R/2R/3R with closes 40/30/30, liquidation at least 2x the stop distance, expiry rules. These are PROPOSED and need your review with Q-17.
- **Source:** `docs/02` "Prices — Futures", `docs/11` FU-04, FU-05, FU-06, FU-09.

---

## LOW

### Q-30 — Sharing the Telegram channel (R-10)
If other people will read the channel, rules about publishing trading signals may apply where you and they live. Please check before sharing.
- **Source:** `docs/10` R-10.

### Q-32 — No rule ID for the browser throttle (gap found while writing the Phase 0 spec)
The constitution requires at most 6 Playwright page loads per minute, but `docs/11` has no rule ID
for it. Should we add a rule ID (for example a new SY rule) so it can be traced and tested, or keep
it only as a constitution principle? Not invented — recorded here until you decide.
- **Source:** `specs/constitution.md` safety principle; gap flagged while writing `specs/phase-0/spec.md`, 2026-11-19.

### Q-31 — Decision-log format and trading recommendation (gap found while building the orchestrator skill)
The orchestrator must write one log line for every decision (scan id, pair, worker, reason),
but `schemas/` had no schema for it. Should we add a `decision_log.schema.json` with those fields,
or leave the format "not specified"? Not invented — recorded here until you decide.
- **Source:** `docs/07` "Operations", `docs/02` orchestrator duty 8; gap flagged by the orchestrator skill build, 2026-11-19.
- **Owner decision (2026-11-19):** split into two parts. **Part A:** the decision log stays plain
  English with no schema — format "not specified"; nothing is removed or weakened. **Part B:** a
  separate structured trading recommendation is REQUIRED and answers WHAT / WHERE / AT WHAT PRICE /
  at least THREE take profits. Created `schemas/trading_recommendation.schema.json` with rule CF-11
  (APPROVED) and test AT-35 (APPROVED). All prices are copied from validated signals and votes;
  confidence is `not_available`; `not_ready` with `missing_fields` when data is missing;
  `no_auto_execution: true`. Exchange order is Binance → Bybit → Bitget → OKX. See the answer log
  entries for Q-31 part A and part B below. Status: RESOLVED.

### Q-33 — Investment-pair scan for blind trade (new, OI-21)
The owner said the blind-trade method is for long investment and asked the agent to start a scan of
pairs that meet "the requirements of investments". No source defines those requirements. Which exact
criteria select the pairs? Not invented — recorded here until decided.
- **Source:** owner answer to OI-07, 2026-11-19; `docs/10` OI-21.
- **Owner decision (2026-11-19):** the "requirements of investments" are the **existing coin-hunting
  criteria (CH-01…CH-06)** already used by every method — no new investment criterion is invented.
  The scan emits **only a shortlist of candidate pairs**: it derives or suggests no price steps
  (BT-02 unchanged), casts no vote (CF-10 unchanged) and builds no ladder or alert until the owner
  supplies five valid steps for that pair. A pair failing any CH criterion is excluded; missing or
  stale coin-hunting data fails closed (SY-03). New rule **BT-03** (APPROVED) with test **AT-41**.
  Domain discovery found no separately defined "investment requirements" in the study book; this
  decision deliberately reuses coin hunting rather than inventing criteria. Status: RESOLVED.

### Q-34 — Continuous monitoring / "never sleeps" (new, OI-22)
The owner asked the agent to never sleep and continuously monitor the ladder. No cadence, wake/sleep
rule or price-feed reading frequency is defined. This must be reconciled with the 15-minute scan
cadence (NR-01/SY-09), the ≤6 page loads per minute throttle (SY-11) and the LLM/cost budget before
anything is built. Not invented — recorded here until decided.
- **Source:** owner answer to OI-07, 2026-11-19; `docs/10` OI-22.
- **Owner decision (2026-11-19):** "never sleeps" means an **always-on worker** — the ladder monitor
  runs continuously on Railway with no scheduled sleep or shutdown. This is a **deployment property**,
  not a new trading rule. The worker checks price steps **only at each 15-minute UTC candle close**,
  reusing the already-approved SY-09/NR-01 cadence and closed candles; each alert stays tied to its
  candle-close time. **No new cadence number, no faster or unclosed-price polling**, and no change to
  SY-11 or NR-01 (sub-15-minute reads would be unclosed and conflict with NR-01 "closed candles only").
  Ladder step-checking is deterministic price comparison, not an LLM call. New rule **BT-04**
  (APPROVED) with test **AT-42**. Status: RESOLVED.

### Q-35 — Telegram alerts on every step (new, OI-23)
The owner asked to be alerted at every moment via the Telegram channel and bot. The step alerts
already exist as a `support-notifier` output, but "every moment" cadence, the channel target and a
delivery/retry rule are not specified; Telegram delivery belongs to Phase 3. Not invented — recorded
here until decided.
- **Source:** owner answer to OI-07, 2026-11-19; `docs/10` OI-23; `docs/03` support-notifier.
- **Owner decision (2026-11-20):**
  - Cadence: **one alert per ladder step actually touched**, checked at the 15-minute UTC candle
    close — reconciles with Q-34/BT-04. No continuous or "every moment" spam; each alert stays tied to
    its candle-close time. New rule **BT-05** (APPROVED), test **AT-43**.
  - Channel: the **existing shared `TELEGRAM_CHANNEL_ID`** — no new channel field or secret. The value
    stays a deployment secret under runtime gate OI-19.
  - Delivery/failure: **retry once, then a Discord webhook fallback**. The retry count is the
    owner-specified value 1 (`telegram_send_retries` = 1, NR-27); no backoff delay is invented. If
    Telegram still fails after the retry, the alert is sent via a **Discord webhook**, and the Discord
    message states in plain English that Telegram delivery failed and that is why it appears there.
    The Discord webhook endpoint comes from official Discord docs at implementation time — no URL,
    endpoint or data field is invented or stored; the only new field is the env-var **name**
    `DISCORD_WEBHOOK_URL` in `docs/07` (value at deployment, never in the repo). The six event types
    and the SY-07 disclaimer are unchanged. New rule **NW-07** (APPROVED), test **AT-44**.
  - This also resolves the long-standing notifier retry-gap recorded in the Phase 3 spec/tasks.
    Status: RESOLVED.

---

## Study book vs owner decisions — differences to list (rule 9 of the mission)

We follow the owner's decision in every case below. Each is listed so you can see the difference.

| ID | What the book says | What we follow | Source |
|---|---|---|---|
| C-01 | "VI 55 crossing 34, mostly red" and "VI is an indicator / MA or EMA" | Your D19: EMA(34)/EMA(55) cross **plus** the Smoothed Heiken Ashi colour as confirmation (Option B) | book ch. 8 pt 4, Corrections 11; `docs/01` D19 |
| C-02 | Calls price-down + RSI-up "hidden bullish" | Your choice: keep the course name `hidden_bullish` in the vote, write the standard name `regular_bullish_divergence` in the notes | book Corrections 4; `docs/05` "Hidden bullish" |
| C-03 | Bearish engulfing opens at or below the previous close | The corrected definition: opens at or above the previous close, closes below the previous open | book Corrections 1; `docs/05` "Engulfing" |
| C-04 | Average cost = add the three prices, divide by three | The corrected weighted average (price × share of capital) | book Corrections 3; `docs/05` "Weighted average" |
| C-05 | Calls the TradingView Technicals the coin's "fear and greed index" | The corrected reading: a technical rating (Strong Sell…Strong Buy), separate from the market-wide Fear & Greed Index | book Corrections 5; `docs/03` SE-02 |
| C-06 | Calls a resistance line "FVG" | The course meaning (resistance line), **not** the standard fair-value gap, unless you ask | book Corrections 6; `docs/04` NR-11 |
| C-07 | The Binance graphic's example TP/SL prices; "exit when price drops 3%" | The corrected prices; and -3% is a **DCA trigger**, not a stop | book Corrections 7; `docs/02` Loss Guard |
| C-08 | Counts a structure break by wick; also calls long-wick breakouts false | NR-05 is APPROVED as "by wick and by close" — the two book statements disagree; confirm with Q-01 | book 1.3, Corrections 10; `docs/04` NR-05 |
| C-09 | Blind-trade title says $2000; the table adds to $1000 | Your confirmation: $1000 (5 × $200) | book Corrections 12; `docs/03` method-blind-trade |
| C-10 | Calls lower-RSI-higher-than-higher-RSI "momentum" | Keep that course meaning (a comparison of two RSI values), not the standard rate-of-change momentum | book Corrections 9; `docs/05` "Momentum" |
| C-11 | "Price of $1": market cap = total supply × $1 | The corrected version: circulating supply × $1; total supply × $1 is FDV | book Corrections 2; book ch. 4 |
| C-12 | Heikin Ashi candles are used for VI signals | Their open/close are not real prices, so entries and targets come from the normal price chart | book Caution 8; `docs/02` "Prices" |
| C-13 | docs/02 + docs/05: an in-code indicator library calculates every indicator; AT-22 checks it against TradingView within a tolerance | Owner decision 2026-11-19: TradingView is the analytical source of truth; no independent indicator engine as a replacement; no arbitrary tolerances now | Q-10 owner answer; `docs/02` Layer 1; `docs/05` header; `docs/09` AT-22 |
| C-14 | AGENTS.md 4b + constitution: "Code calculates every number" | Revised: code still calculates risk/sizing maths from values READ from TradingView; TradingView supplies indicator values/states and never gets silently substituted | Q-10 owner answer; `docs/11` SY-04 (PROPOSED) |
| C-15 | docs/08 Phase 0 exit: "indicators match TradingView within agreed tolerance" | Revised exit: Phase 0 feasibility PoC delivered and owner-reviewed; extraction accuracy proven; no arbitrary indicator tolerances | Q-10 owner answer; `docs/08` Phase 0 |
| C-16 | `docs/05` Insider Trend: "PROPOSED: including the current candle" | NR-01 is APPROVED: closed candles only, evaluated as of a candle close. Current candle stays **OPEN — not implemented**; the 18 candles must be closed | `docs/05` "Insider Trend"; `docs/04` NR-01; flagged by futures skill build |
| C-17 | Book swing Method 2 lists only Coin Hunting and the order block (no Fear & Greed, no Insider Trend) | Owner decision: Coin Hunting + Insider Trend (1M) + Fear & Greed are MANDATORY for every swing trade, including Method 2 | Q-02 follow-up, OI-08 part; book ch. 6 Method 2; `skills/method-swing-order-block/SKILL.md` |

**Implementation note (documentation conflict, no new decision topic):** the signal-engine skill
step 8 derives leverage using an account value, while Q-18 / OI-15 resolved that signals show risk
and size as percentages only and that no account value may be used or invented. The owner decision
wins. Phase 1 emits the named PROPOSED `futures_leverage` default and enforces the approved 20x cap;
the derivation formula stays **not implemented** and no formula is invented. Recorded as
`docs/10` R-12. If a percentages-only formula is wanted later, it needs an owner decision first.

**Implementation note (Phase 5 documentation conflict, no new decision topic):** the per-worker text
in `specs/phase-5/spec.md`, `plan.md` and `tasks.md` says the futures VI cross "trading timeframe is
OPEN — not implemented". That is stale and disagrees with the owner's own decision in Q-11 / OI-03
(2026-11-19): "Timeframe: use 15 minutes as a named configurable PROPOSED parameter; do not read the
cross from an unapproved timeframe." It also disagrees with the "Resolved" lists inside those same
documents, `docs/10` OI-03 and `docs/05` "Futures VI cross". The owner decision wins: Phase 5
implements the named PROPOSED parameter `fut_vi_ema_timeframe` = `15m`, flagged for owner review, and
returns no vote from any other timeframe. The stale "OPEN" wording in the three planning documents
is corrected to say "PROPOSED — not a confirmed rule, flagged for review". No rule is invented, no
threshold is relaxed and no new rule ID is created. Recorded as `docs/10` R-13.

**Implementation note — dual config/skill parameter names (docs/10 R-14):** two Phase 5 skills name
an approved parameter differently from the existing single-config key for the same value. The
Insider Trend skill uses `it_candle_count` where the config already holds `insider_trend_candles` = 18;
the shared `insider_levels` helper therefore takes an optional `count_key`. No value, threshold or
data field changes and no new rule ID is created. The skill's exact name is added to
`src/nexora/config/defaults.yaml` with the same approved value/source and the futures worker reads it,
while spot callers keep the unchanged default. Recorded so the dual name is visible, never silently
substituted.

**Owner change to an earlier owner decision (not a book difference):** D14 originally named only the
web app and Telegram as alert channels. On 2026-11-20 the owner extended D14 under Q-35 / OI-23 with
a **Discord webhook secondary fallback** when a Telegram alert still fails after one retry. Telegram
and the web app remain primary; the six event types and the disclaimer are unchanged. This follows
the owner over the earlier wording; the endpoint comes from official Discord docs at implementation
(no invented URL/field), and only the env-var name `DISCORD_WEBHOOK_URL` is in `docs/07`. Recorded as
rule NW-07 / test AT-44 and in `docs/01` D14 and `docs/10` R-11.

---

## Ask order (from `docs/10`, section "Questions for the human")

1. Q-02 and Q-03 (Insider Trend) — also Q-04.
2. Q-05 and Q-06 (method details).
3. Q-01 (review of the numeric rules).
4. Q-07 (evidence targets).
5. Q-08 (how the two sites are read).
6. The rest, as each phase needs them.

## Answers log

| Question | Owner's answer | Date | Updated files |
|---|---|---|---|
| Q-02 (OI-01) | "Coin Hunting, Insider Trend at one Month, Fear and greed Index are mandatory for swing trades." | 2026-11-18 | questions/QUESTIONS.md |
| Q-02 follow-up (OI-01) | RESOLVED — Bullish OR Middle permits a swing spot BUY; Bearish blocks it. Zone rule: Bullish = price ≥ M1; Middle = M2 ≤ price < M1 (transitional — caution, do NOT treat as fully bullish); Bearish = price < M2 (block swing spot BUY, look for futures short instead). Mandatory: check Insider Trend on the 1M chart, latest 18 candles, reading must exist before proceeding. Fear & Greed is a separate mandatory condition. Insider Trend is a directional filter only — it never generates an entry signal by itself. | 2026-11-19 | questions/QUESTIONS.md |
| Q-03 (OI-02) | Yes — the Insider Trend Bullish zone MAY vote long in futures (approved; implement as a named, configurable parameter). | 2026-11-18 | questions/QUESTIONS.md |
| Q-04 (OI-01) | Ignore "ST Bearish" — only the full Bearish zone (price < M2) votes short. | 2026-11-18 | questions/QUESTIONS.md |
| OI-08 (part) | Swing trades require Coin Hunting + Insider Trend (1M) + Fear & Greed Index, so swing Method 2 needs Insider Trend and F&G too. | 2026-11-18 | questions/QUESTIONS.md |
| Q-05 (OI-09) | Approved TPs (1/2/3%) are the main take profits; show the method's own target as information only. | 2026-11-19 | questions/QUESTIONS.md |
| Q-06 part 1 (OI-10) | Price action: use the book's exact RSI values only (4H 30–33; 1H 30–32 or 34–35). Drop "approximately 30". | 2026-11-19 | questions/QUESTIONS.md |
| Q-06 part 2 (OI-10) | Hidden bullish RSI band = 25–40 (the study book value), at both lows. | 2026-11-19 | questions/QUESTIONS.md |
| Q-01 group 1 (NR-01, NR-02, NR-03) | Approved as drafted: closed candles/UTC, pivot_n=2, ATR(14) Wilder. | 2026-11-19 | questions/QUESTIONS.md |
| Q-01 group 2a (NR-04…NR-07) | Approved as drafted: trend HH/HL + 20-candle 5%/2% consolidation; break by wick OR close; engulfing-based S/R zones; at-support 0.3%. | 2026-11-19 | questions/QUESTIONS.md |
| Q-01 group 2b (NR-08…NR-11) | Approved: NR-08 = exact book RSI values only (27–33 band dropped, per Q-06); NR-09 basic price-action definition; NR-10 two pivot highs within 0.3%; NR-11 FVG = course meaning, not standard gap. | 2026-11-19 | questions/QUESTIONS.md |
| Q-01 group 3 (NR-12, NR-13, NR-14, NR-15, NR-21) | Approved as drafted; NR-15 bearish RSI 60–75 remains a configurable PROPOSED default. | 2026-11-19 | questions/QUESTIONS.md |
| Q-01 group 4 (NR-16, NR-17, NR-22, NR-25, NR-26) | Approved as drafted: entry prices, expiry 2 candles, watch arrival 0.2%, dedupe 1h, Level 2 news timeout 6h. | 2026-11-19 | questions/QUESTIONS.md |
| Q-01 group 5 (NR-18, NR-19, NR-20, NR-23, NR-24) | Approved as drafted: coin-hunting numbers, gainer numbers, F&G 19/9, futures stop 0.5×ATR (the former max 5% stop distance was later REMOVED under Q-17 part 2), cooldown 24h. | 2026-11-19 | questions/QUESTIONS.md |
| Q-07 (D21, OI-12) | Approved all three evidence targets: spot scalp 100 signals + 4 weeks; futures 100 + 4 weeks; spot swing 50 + 12 weeks. | 2026-11-19 | questions/QUESTIONS.md |
| Q-08 part 1 (OI-16) | The system will use Playwright to read TradingView and Coinglass for implementing the methods and strategies. (docs/06 reading method: capture page network data first, screenshots as last resort.) | 2026-11-19 | questions/QUESTIONS.md |
| Q-08 part 2 (OI-16) | Automation is allowed, but the system must alarm the owner on any issue (captcha or any hurdle): raise SessionProblem, stop using the site, fail closed. Never bypass a captcha/verification. | 2026-11-19 | questions/QUESTIONS.md |
| Q-09 (CF-05, CF-08, CF-09) | Approved all three: orchestrator re-checks key numbers in code; scalp and swing votes never mixed; futures needs 3 of 4 skills. | 2026-11-19 | questions/QUESTIONS.md |
| Q-10 (architectural) | TradingView is the analytical source of truth, Playwright the browser layer, NVIDIA the AI brain. No independent indicator engine as a replacement. Phase 0 feasibility investigation first; unresolved decisions stay OPEN; no arbitrary tolerances or silent substitution. Requires matching updates to AGENTS.md, constitution, docs/02, docs/05, docs/08, docs/09, docs/11 (SY-04). | 2026-11-19 | questions/QUESTIONS.md |
| Q-11 (OI-03) | Price source = close and cross age = latest closed candle: APPROVED. Timeframe: use 15 minutes as a named configurable PROPOSED parameter; do not read the cross from an unapproved timeframe. | 2026-11-19 | questions/QUESTIONS.md; docs/05; docs/11; skills/method-fut-vi-ema-cross; specs/phase-5 |
| Q-12 (OI-04) | Use 15 minutes only. 5m and 1m variants stay OPEN — not implemented. The book's "maximum 15-minute" is a ceiling, not a list. | 2026-11-19 | questions/QUESTIONS.md; docs/11 FU-13; skills/method-fut-rsi-extremes; specs/phase-5 |
| Q-13 (OI-05) | Entry reference = the first support line (the horizontal line drawn below current price; entry = line high + 0.1% per NR-16). The liquidation-heatmap line stays evidence only. "Massive selling panic" variant: skip it (no numeric definition). | 2026-11-19 | questions/QUESTIONS.md; docs/11 SE-04; skills/method-sentiment |
| Q-14 part 3 (OI-06) | Three-pair rule (USDT, FDUSD, USDC) already approved with NR-19 in Q-01 group 5; status corrected. | 2026-11-19 | questions/QUESTIONS.md; skills/method-gains |
| Q-14 part 1 (OI-06) | GA-07 basic price action timeframe = 1 hour, named PROPOSED parameter. | 2026-11-19 | questions/QUESTIONS.md; docs/04 NR-19; docs/11 GA-07; skills/method-gains |
| Q-14 part 2 (OI-06) | Source for the Binance Monitoring Tag and delisting announcements = official Binance pages read with Playwright: Markets Overview / Monitoring section (check the base asset, not only the pair) and Support Center → Announcements → Delisting (distinguish token delisting from single-pair removal). New rule GA-08 (APPROVED) with test AT-36 and config keys `gains_monitoring_tag_source`, `gains_delisting_source`, `gains_source_cache_scope` = `scan`. Respect SY-11 (≤6 page loads/min); capture evidence (source, timestamp, asset/pair, announcement details); cache one scan only; fail closed with UNVERIFIED and no buy vote when data is missing, stale or ambiguous; never treat missing data as safe. Modular source layer; a verified official API may replace it later. Other Gains conditions unchanged. | 2026-11-19 | questions/QUESTIONS.md; docs/04 NR-19; docs/06; docs/11 GA-08; docs/09 AT-36; skills/method-gains |
| Q-15 (OI-07) | RESOLVED — option 1: owner supplies five explicit prices per pair in the single config file; the tracker never generates or suggests steps. New rule BT-02 (APPROVED) with test AT-37. Exactly five positive, strictly decreasing prices (step 1 highest → step 5 lowest) required; otherwise no ladder, no alerts and a fail-closed reason. Book example 600/400/300/200/100 is not a default. $200 × 5 = $1000, one-lot-per-step-up selling, lot 1 at 1–3%, no stop and CF-10 (no vote) unchanged. | 2026-11-19 | questions/QUESTIONS.md; docs/10 OI-07; docs/11 BT-02; docs/09 AT-37; skills/method-blind-trade |
| Q-16 (OI-08) | E2/E3 are condition-based watch entries, not fixed prices: E2 = index <= 9 (Method 1) / price falls (Method 2); E3 = second order block (Method 2). Report the condition; emit no price until it becomes true. Method 2 also requires Insider Trend + Fear & Greed (already answered). This refines D11 "watch prices" — no price is invented. | 2026-11-19 | questions/QUESTIONS.md; docs/11 PR-04; skills/method-swing-* |
| Q-17 part 1 (OI-14) | Stop buffer 0.5×ATR already approved in Q-01 group 5; status corrected. | 2026-11-19 | questions/QUESTIONS.md; docs/04 NR-23; docs/02 |
| Q-17 part 2 (OI-14) | REMOVE the 5% maximum stop distance — no stop-distance cap. The book's 5% is risk per trade only (FU-02, still enforced). NR-23 `stop_max_pct` removed; test AT-39. | 2026-11-19 | questions/QUESTIONS.md; docs/04 NR-23; docs/05; docs/11; skills/support-risk-sizing |
| Q-17 part 3 (OI-14) | Exact liquidation price from official Binance maintenance-margin tier data via Playwright/official docs: new rule FU-10 (APPROVED), test AT-38, config keys `futures_liquidation_source` / `futures_liquidation_cache_scope` = `scan`, evidence and per-scan cache, modular layer, no invented formula/tier/URL. Missing/stale/ambiguous => exact price UNVERIFIED and not shown; flagged fallback to PROPOSED 2×-stop estimate (FU-04), no threshold relaxed, signal still released. Read-method sources later clarified by the owner in the "Q-17 sources" row below. | 2026-11-19 | questions/QUESTIONS.md; docs/05; docs/06; docs/11 FU-10; docs/09 AT-38; skills/support-risk-sizing |
| Q-17 sources (OI-14 clarification) | Exact price: official Binance tier data only, read by either Playwright/official docs (default) or the read-only Binance API key as an alternative method inside FU-10 — same evidence, per-scan cache, fail-closed fallback; config `futures_liquidation_read_method` default `playwright`, alternative `binance_readonly_api`; no invented endpoint/field. CoinGlass heatmap stays a separate **market-wide** input under NR-13, not the exact price. CoinMarketCap has no liquidation field and stays out of liquidation. | 2026-11-19 | questions/QUESTIONS.md; docs/06; docs/11 FU-10; docs/09 AT-38; skills/support-risk-sizing |
| Q-18 (OI-15) | Futures signals show risk and size as percentages only. The read-only Binance balance stays reserved for Loss Guard (as docs/06 states). No dollar account value is used or invented. This narrows a literal reading of D17's "1% risk". | 2026-11-19 | questions/QUESTIONS.md; docs/05; skills/support-risk-sizing |
| Q-19 (D20, OI-19) | Keep Singapore as the first region attempt and test Binance access in Phase 0. Secret values (including Playwright session files) are provided as environment variables / uploaded session state at deployment; never stored in the repo. If Singapore fails, owner chooses an alternative. | 2026-11-19 | questions/QUESTIONS.md; docs/07 |
| Q-20 (OI-18) | No pre-decision. D03 already approves the self-test mechanism; record measured models, capabilities and the real account rate limit, and set queue sizes from that. Runtime gate only — do not re-ask as a design decision. | 2026-11-19 | questions/QUESTIONS.md; skills/llm-model-selftest |
| OI-18 / OI-19 status (Q-20 / Q-19) | Classified as runtime gates, not owner decisions: measurement (models / rate limit) and deployment values (region result, secrets, session files). Already covered by the Q-20 and Q-19 answers above; no value, region result or secret is invented in this planning repo. | 2026-11-19 | SPINE.md §3/§4; docs/10 "Runtime gates"; docs/11 |
| Q-21 (docs/07) | Approve the technology choices as drafted (Next.js, FastAPI, Python engine, Playwright browser service, PostgreSQL, Redis) — they match D02 and D05. Real-time transport = server-sent events (SSE), not websocket. | 2026-11-19 | questions/QUESTIONS.md; docs/07; docs/02 |
| Q-22 (OI-11) | 2 candles of the trigger timeframe — already approved in Q-01 group 4. PR-11 status corrected to APPROVED and its test reference fixed. | 2026-11-19 | questions/QUESTIONS.md; docs/11; docs/09 |
| Q-23 (OI-17) | Approve the order: Binance first, then Bybit, Bitget, OKX. D10 status corrected. | 2026-11-19 | questions/QUESTIONS.md; docs/01 D10; docs/11; docs/09 AT-16 |
| Q-24 (OI-20) | Include the Level 3 pop-up with sound, behind a named configurable flag (default as already drafted). | 2026-11-19 | questions/QUESTIONS.md; docs/02; docs/11; skills/support-notifier |
| Q-25 (NR-26) | 6 hours — already approved in Q-01 group 4. Stale PROPOSED labels removed. | 2026-11-19 | questions/QUESTIONS.md; docs/02; docs/04 |
| Q-26 (docs/02) | Confirm 5 minutes for News Watch-Dog checks. | 2026-11-19 | questions/QUESTIONS.md; docs/02; docs/11 NW-01 |
| Q-27 (docs/06) | Confirm at most 6 Playwright page loads per minute in total. | 2026-11-19 | questions/QUESTIONS.md; docs/06; docs/11 SY-11 |
| Q-28 (gap) | The scan starts just after the **15-minute UTC candle close** (00, 15, 30, 45 past the hour). "Just after" is the close boundary itself; no fixed delay or other timeframe is invented. SY-09 and NR-01 updated; new test AT-40. | 2026-11-19 | questions/QUESTIONS.md; docs/02; docs/04 NR-01; docs/09 AT-40; docs/11 SY-09 |
| Q-29 (docs/02) | Reviewed and accepted as named PROPOSED parameters (50/30/20 entries; 1R/2R/3R with 40/30/30 closes; 2× liquidation proxy; expiry rules). Keep flagged; fix the spot vs futures wording of "entry 2/3". | 2026-11-19 | questions/QUESTIONS.md; docs/11; docs/02 |
| Q-30 (R-10) | No system change. Owner checks local rules before sharing the Telegram channel. | 2026-11-19 | questions/QUESTIONS.md |
| Q-31 part A (gap) | Decision logging stays exactly as-is: plain-English reasons for every decision, no schema, format "not specified". Nothing removed or weakened. | 2026-11-19 | questions/QUESTIONS.md; skills/orchestrator-scan-and-confirm; docs/11 CF-11 |
| Q-31 part B (gap) | Owner requires a **separate structured trading recommendation** answering WHAT / WHERE / AT WHAT PRICE / ≥3 TPs. Created `schemas/trading_recommendation.schema.json` with dedicated rule CF-11 (APPROVED) and test AT-35 (APPROVED): pair, type spot_buy/futures_long/futures_short, entry, TP1/TP2/TP3, exchanges Binance → Bybit → Bitget → OKX, stop where supported, signal status, confidence `not_available`, reasoning, `not_ready` + missing_fields when data missing, `no_auto_execution: true`. Exchange order, TP direction and entry/TP provenance come from validated signals only; no invented prices or confidence. Decision log remains separate. | 2026-11-19 | questions/QUESTIONS.md; schemas/trading_recommendation.schema.json; docs/11 CF-11; docs/09 AT-35; skills/orchestrator-scan-and-confirm |
| Q-32 (gap) | Add a traceability rule SY-11 "Browser throttle ≤6 page loads/min", APPROVED, with a dedicated test. | 2026-11-19 | questions/QUESTIONS.md; docs/11; docs/09 |
| Q-33 (OI-21) | "Requirements of investments" = the existing coin-hunting criteria (CH-01…CH-06); no new criterion invented. The blind-trade scan emits a shortlist of candidate pairs only — no derived price steps (BT-02 unchanged), no vote (CF-10 unchanged), no ladder/alert until the owner supplies five steps. Failing a CH criterion excludes the pair; missing/stale data fails closed. New rule BT-03 (APPROVED) with test AT-41. | 2026-11-19 | questions/QUESTIONS.md; docs/10 OI-21; docs/11 BT-03; docs/09 AT-41; skills/method-blind-trade |
| Q-34 (OI-22) | "Never sleeps" = an always-on ladder-monitor worker on Railway with no scheduled sleep/shutdown (deployment property, not a trading rule). Price steps are checked only at each 15-minute UTC candle close, reusing approved SY-09/NR-01 cadence and closed candles; alerts stay tied to candle-close time. No new cadence number, no faster/unclosed-price polling, no change to SY-11 or NR-01; ladder checking is deterministic, not an LLM call. New rule BT-04 (APPROVED) with test AT-42. | 2026-11-19 | questions/QUESTIONS.md; docs/10 OI-22; docs/11 BT-04; docs/09 AT-42; skills/method-blind-trade |
| Q-35 (OI-23) | Cadence: one alert per ladder step actually touched, checked at the 15-minute UTC candle close (reconciles Q-34/BT-04); no continuous or "every moment" spam, each alert tied to its candle-close time. New rule BT-05 (APPROVED), test AT-43. Channel: the existing shared `TELEGRAM_CHANNEL_ID`, no new field (value stays a deployment secret under OI-19). Delivery/failure: retry once (`telegram_send_retries` = 1, NR-27 — owner-specified, no invented backoff), then a Discord webhook fallback whose message states in plain English that Telegram delivery failed and that is why it appears there. Discord endpoint from official docs at implementation (no invented URL/endpoint/field); only new field is env-var name `DISCORD_WEBHOOK_URL` in docs/07 (value at deployment, never in repo). Six event types and SY-07 disclaimer unchanged. New rule NW-07 (APPROVED), test AT-44. Resolves the Phase 3 notifier retry gap. | 2026-11-20 | questions/QUESTIONS.md; docs/10 OI-23; docs/11 BT-05, NW-07; docs/04 NR-27; docs/09 AT-43, AT-44; docs/06; docs/07; skills/method-blind-trade; skills/support-notifier; specs/phase-3 |
