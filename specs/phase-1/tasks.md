# Phase 1 tasks — core pipeline

Ordered, small and testable. Derived from `specs/phase-1/spec.md` and `specs/phase-1/plan.md`. Stop
and wait for the owner's approval at the phase gate. No production application code in the planning
pass; these tasks describe the work to be built in the implementation pass. Tests use recorded
fixtures only, never live data.

## A. Database schema and shared plumbing

- [ ] A1. Add stores for scanner runs, the daily coin-hunting cache (five values plus read times),
  news alerts, votes with raw readings for replay, signals, the dedupe history and validator
  outcomes. Use the five JSON schemas (the four originals plus
  `schemas/trading_recommendation.schema.json`); describe gate outputs and the validator report in
  words. Test: each store accepts a recorded fixture and replays it. [NR-01, CF-07, CF-11, SY-05]
- [ ] A2. Put every PROPOSED default in the one config file, never inline: the two scalp proposal
  flags, the 5-minute news interval, the 6-hour Level 2 timeout, the 2-candle expiry and the news
  dedupe fields. Keep OPEN items absent or disabled. Test: config matches `docs/04` and the skills'
  named parameters. [NR-17, NR-18, NR-25, NR-26, Q-05, Q-26]
- [ ] A3. Wire in logging that emits no key, cookie or token, with secrets only from environment
  variables. Test: AT-30. [SY-02, AT-30]
- [ ] A4. Record a plain-English reason for every decision (scan id, pair, worker, reason) without
  creating a schema. Q-31 part A is RESOLVED: the decision log deliberately has no schema and stays
  separate from the trading recommendation. Test: every rejection in a fixture run has a reason; no
  `decision_log.schema.json` exists. [CF-08, Q-31]

## B. Orchestrator — scan, dispatch, confirmation, decision log

- [ ] B1. Run the scan every 15 minutes on closed UTC candles at one shared `as_of`. The trigger is
  the 15-minute UTC candle close (00, 15, 30, 45 past the hour), approved under Q-28; "just after"
  is that boundary itself with no invented delay. Test: a replay never reads a future candle; AT-40
  checks the trigger. [SY-09, NR-01, AT-40, Q-28]
- [ ] B2. List Binance USDT pairs, apply cached coin-hunting results, shortlist with code, and send
  only finalists to Playwright; broadcast the news caution level to each worker task. Test: fixture
  shows no browser page for a non-finalist. [SY-09, CH-06, NW-01, NW-02, NW-03]
- [ ] B3. Collect votes; reject late, incomplete and proof-less votes; retry a failed worker once,
  continue the scan and record the failure; a timed-out worker gives no vote. Test: AT-05, AT-06 and
  the retry path on fixtures. [CF-06, CF-07, SY-03]
- [ ] B4. Re-calculate key numbers of each vote in code and reject a mismatch with a logged reason;
  never substitute an independently calculated value or invented state. Test: AT-08. [CF-08,
  SY-04, C-13]
- [ ] B5. Apply Gate 1 and Gate 2 before any confirmation. Test: a coin with no coin-hunting pass
  or an active Level 2/Level 3 alert yields no signal. [CF-01, CF-02, NW-02, NW-03]
- [ ] B6. Implement the scalp confirmation rule: at least three valid scalp votes on the same pair,
  market and direction; test three votes → signal, two → none with recorded vote fixtures. [CF-03,
  AT-02]
- [ ] B7. Implement swing confirmation (both swing votes) and futures confirmation (3 of 4) at the
  decision layer with recorded vote fixtures; the workers arrive in later phases. Test: AT-03,
  AT-04. [CF-04, CF-05, AT-03, AT-04, Q-09]
- [ ] B8. Re-check at release that every counted vote is still fully true; drop a vote that changed
  and do not release (or withdraw) the signal; no relaxed threshold, no partial credit. Test:
  AT-05, AT-06. [CF-06, AT-05, AT-06]
- [ ] B9. Never count scalp and swing votes together and never let blind trade vote. Test: AT-07.
  [CF-09, CF-10, AT-07]
- [ ] B10. Dedupe same pair/direction/style within the config window and rank survivors; log a
  reason for every rejection, including a duplicate and a no-model outcome. Test: dedupe fixture and
  decision-log reasons. [NR-25, CF-08, SY-03]
- [ ] B11. Manage the LLM call budget from `llm-model-selftest`; with no valid model release no
  signal. Test: AT-29. [SY-10, SY-03, AT-29]
- [ ] B12. For every published signal, emit one structured trading recommendation validated against
  `schemas/trading_recommendation.schema.json`: pair, type (spot_buy/futures_long/futures_short),
  entry and at least TP1/TP2/TP3 copied from the validated signal, exchanges in the exact order
  Binance → Bybit → Bitget → OKX (only real listings), stop where supported, signal status,
  confidence `not_available`, reasoning from validated outputs, disclaimer and `no_auto_execution:
  true`. On missing data emit `not_ready` with `missing_fields` and no invented price. Test: AT-35,
  including the not_ready and stop cases. [CF-11, PR-08, PR-10, FU-01, Q-23, AT-35]

## C. Gate 1 — coin hunting

- [ ] C1. Implement the five criteria — rank ≤ 500, followers > 200,000, total supply 1M–50B,
  circulating/total ≥ 70%, finite max supply — with the approved `docs/04` numbers. Test: AT-01
  pass case and the 60%-circulating fail case. [CH-01, CH-02, CH-03, CH-04, CH-05, NR-18, AT-01]
- [ ] C2. Confirm the pair trades on Binance with a USDT market; fail closed on a missing, stale or
  failed read and emit no vote. Test: fixture with a missing field returns `fail data_unavailable`.
  [CH-06, NR-18, SY-03]
- [ ] C3. Cache the five values with their read times and refresh daily; do not reuse a value older
  than one day. Test: cached fixture carries `read_time`. [CH-01…CH-05, NR-18]

## D. Gate 2 — first News Watch-Dog

- [ ] D1. Read TradingView crypto news pages with Playwright at the named 5-minute default, within
  6 page loads per minute; capture headline, provider, link and coins named. Test: fixture read with
  throttle recorded. [NW-01, Q-26, SY-11, AT-34]
- [ ] D2. Merge duplicate headlines before classifying; a stored headline or link creates no second
  alert. Test: AT-11. [NW-01, AT-11]
- [ ] D3. Classify new headlines into `schemas/news_alert.schema.json` with levels 1/2/3, showing
  the headline and link and never stating a level as market fact; with no valid model publish no new
  alert. Test: fixture classifications validate against the schema. [NW-01, SY-03, AT-29]
- [ ] D4. Level 2 blocks only the named coin's new signals and marks its open signals; other coins
  are unaffected. Test: AT-09. [NW-02, AT-09]
- [ ] D5. Level 3 pauses all new signals until the owner clears it; the system never clears it
  itself. Test: AT-10. [NW-03, AT-10]
- [ ] D6. Clear Level 2 on owner action or after the named 6-hour default with no related headline.
  Test: timeout fixture clears with `cleared_by: timeout`. [NW-02, NR-26, Q-25]
- [ ] D7. On a login wall, captcha or block raise `SessionProblem`, stop using the site, fail
  closed and record the app/Telegram alert event; never bypass a hurdle. Test: AT-12 event and
  fail-closed portion. [NW-05, SY-03, AT-12, Q-08]

## E. First three method workers

- [ ] E1. Build `method-hidden-bullish`: two 1H pivot lows 3–50 candles apart, lower price low with
  higher RSI low, RSI 25–40 at both lows, 30m RSI strictly greater than 1H RSI; entry at the
  confirming close; record both names (`hidden_bullish` / `regular_bullish_divergence`). Test: AT-02
  buy case, plus RSI 45 fails. [HB-01, HB-02, NR-02, NR-15, NR-16, C-02, AT-02, AT-06]
- [ ] E2. Add this worker's E2 (4H DCA-1) and E3 (1D DCA-2) watch levels from the Method 1 settings;
  leave the exact 1D RSI band out. Test: E3 check marked "OPEN — not implemented". [PA-06, PA-07,
  PR-02, PR-03]
- [ ] E3. Build `method-support-rsi` with SR-01 and the book's exact RSI values only; gate it behind
  `methods.scalp.support_rsi.enabled` (default `disabled`, flagged); entry at the confirming close.
  Test: AT-02 with the flag enabled; no vote when disabled; no approximate band. [SR-01, NR-06,
  NR-07, NR-08, NR-16, Q-05, Q-06]
- [ ] E4. Build `method-engulfing-candle` with EN-01 (uptrend, demand zone, bullish engulfing),
  entry at the confirming close, `invalidation` below the zone and its own target as information
  only; gate behind `methods.scalp.engulfing.enabled` (default `disabled`, flagged). Leave the
  uptrend timeframe OPEN: no `buy` vote until the owner fixes it. Test: AT-02 buy case with a
  supplied test timeframe and flag; no vote when disabled. [EN-01, NR-04, NR-06, NR-07, NR-16,
  PR-06, Q-05]
- [ ] E5. Make each worker emit `schemas/vote.schema.json` with one condition per check (`passed`
  true only if fully true), evidence for replay and plain-English reasoning; use the 30% first-entry
  size; no worker adds take profits. Test: schema validation and AT-06 one-failed-condition case.
  [CF-06, CF-07, PR-05, PR-06, AT-06]
- [ ] E6. Read all indicator values, states and chart levels from TradingView through Playwright;
  mark the extraction method "OPEN — not implemented" pending Phase 0, and never substitute or
  invent a value or state. Test: no independent indicator engine is referenced. [SY-04, Q-10,
  C-13, C-15]

## F. Signal engine and Validator in shadow mode

- [ ] F1. Build E1 from the selected vote entry, E2/E3 as `watch` entries with DCA checks, sizes
  30/30/40, Binance first in the exchange list, and a named 2-candle expiry parameter. Test: AT-14
  entry build. [PR-01, PR-02, PR-03, PR-04, PR-05, PR-10, PR-11, NR-16, NR-17, NR-22]
- [ ] F2. Add scalp take profits 1/2/3% and swing 8/9/10%, at least three per entry; keep a
  PROPOSED method's own target as information only. Test: AT-14 for scalp and swing. [PR-06,
  PR-07, PR-08, AT-14, Q-05]
- [ ] F3. Add the disclaimer to every signal and validate against `schemas/signal.schema.json` plus
  explicit checks (three take profits, disclaimer, percentage sizes); reject with a reason on
  failure. Test: AT-31 and schema validation. [SY-07, PR-08, AT-31]
- [ ] F4. Keep every signal in shadow state — never `published` — and run the state machine to an
  outcome on closed UTC candles; no order, wallet or withdrawal. Test: AT-26. [SY-05, SY-01,
  AT-26]
- [ ] F5. Record every vote and signal with raw data, follow the real price path, and report per
  method and per parameter set against the approved evidence targets (100/4wk spot scalp, 100/4wk
  futures, 50/12wk spot swing); do not mark a method reliable early. Test: a fixture report with
  `targets_reached` false. [SY-05, SY-06, CF-07, NR-01, AT-26]
- [ ] F6. Verify the manual pause blocks new signals and no signal is released with no valid model;
  verify no log contains a secret. Test: AT-32, AT-29, AT-30. [AT-32, AT-29, AT-30, SY-02]

## G. Deliverables and gate

- [ ] G1. Run every Phase 1 acceptance test from recorded fixtures: AT-01…AT-08, AT-11, AT-12,
  AT-14, AT-26, AT-29…AT-35 and AT-40. Record that AT-22 and AT-13 remain flagged, not implemented.
  [docs/09, C-13, C-15]
- [ ] G2. Check the traceability entries for every rule used here (CH, NW, CF, PR, SR, EN, HB, SY)
  have a status and a test; Q-28 is resolved in SY-09/NR-01 with test AT-40, Q-31 is resolved as rule
  CF-11 with test AT-35, and Q-32 is resolved as rule SY-11 with test AT-34.
  [docs/11, Q-28, Q-31, Q-32, CF-11, AT-35, SY-11, AT-34, AT-40]
- [ ] G3. Confirm every vote validates against `schemas/vote.schema.json`, every signal against
  `schemas/signal.schema.json` and every trading recommendation against
  `schemas/trading_recommendation.schema.json`; confirm no signal was published as live and no key,
  cookie or token appears in logs. [CF-07, CF-11, SY-05, AT-30, AT-35]
- [ ] G4. Owner reviews the Phase 1 work against `specs/phase-1/spec.md`. **Phase gate — stop and
  wait for approval.**

## Not implemented in this phase

- Decision-log schema: format **not specified (Q-31 part A)** — reasons are logged, no schema is
  created; RESOLVED, no longer OPEN. The structured trading recommendation is a separate output with
  its own schema (Q-31 part B, CF-11, AT-35).
- Indicator-extraction method from TradingView/Coinglass: **OPEN — not implemented** pending the
  Phase 0 feasibility result (Q-10 / OI-16). No independent indicator engine, arbitrary tolerance
  or silent substitution. `AT-22` and `AT-13` are flagged, not implemented (C-13, C-15).
- Browser throttle: implemented as rule SY-11 (APPROVED, Q-27/Q-32), test AT-34 — not an OPEN item.
- Engulfing uptrend timeframe and the hidden-bullish E3 1D RSI band — **OPEN — not implemented**.
  Q-28 is RESOLVED (15-minute UTC candle close starts the scan, no invented delay — AT-40). Q-17 /
  OI-14 is RESOLVED (NR-23 5% max stop removed; FU-10 exact liquidation from official Binance data).
- PROPOSED scalp voters `method-support-rsi` and `method-engulfing-candle` run only behind their
  named config flags, default `disabled`, flagged for owner review (Q-05 / OI-09); a real three-vote
  scalp signal is therefore not produced in this phase.
- Other spot methods, swing and futures workers, the other support workers (`support-liquidity`,
  `support-market-context`, `support-exchange-listing`, `support-risk-sizing`, `support-notifier`),
  Loss Guard (`LG-01`…`LG-06`), full News Watch-Dog delivery (app/Telegram pop-up and sound), the
  web app, Railway deployment and any live signal. [SY-05, SY-08]
