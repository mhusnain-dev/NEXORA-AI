# Phase 4 tasks — Railway deployment and shadow run

Ordered, small and testable. Derived from `specs/phase-4/spec.md` and `plan.md`. Stop and wait for
the owner's approval at the phase gate. No production application code in the planning pass; these
tasks describe the work to be built in the implementation pass.

## A. Deployment preparation

- [ ] A1. Confirm the six-service split from `docs/07` (`web`, `api`, `engine`, `browser`,
  `postgres`, `redis`) and record the technology choices as APPROVED (Q-21; real-time transport =
  SSE).
  Do not add an order, wallet or withdrawal service. Test: each documented service has a deploy
  entry; no extra service invented. [SY-08, SY-01, docs/07, Q-21]
- [ ] A2. Use only the environment variable names in `docs/07`; no secret value in the repo, config
  file, log or report. Test: AT-30. [SY-02, AT-30]
- [ ] A3. Confirm the Binance key is read-only and IP-restricted and is supplied only through
  environment variables. Test: no key appears in any log output. [SY-02, AT-30]
- [ ] A4. Runtime gate OI-19 / Q-19 (region — not a decision, do not re-ask): record the simple Binance
  call result from the Singapore region (D20, PROPOSED). If it fails, report it and propose another
  region; do not switch silently. No region result is invented in the planning repo. Test: discovery
  result recorded. [D20, OI-19, R-06]
- [ ] A5. Runtime gate OI-19 / Q-19 (secrets — owner supplies values at deployment, never in the
  repo): wire the Telegram bot token (`TELEGRAM_BOT_TOKEN`), channel id (`TELEGRAM_CHANNEL_ID`) and the
  Discord webhook fallback URL (`DISCORD_WEBHOOK_URL`, Q-35/OI-23) from the env-var names in `docs/07`.
  No live channel is wired and no token/webhook value is hard-coded at build time. The alert routes are
  named configuration items awaiting owner values; until then the app alert and fail-closed behaviour
  apply. Test: AT-30 — no secret in any log or file. [OI-19, Q-35, SY-02, AT-30]
- [ ] A6. Keep `APP_ENV` in shadow mode and keep `SCAN_INTERVAL_MINUTES` (15, D09) and
  `NEWS_INTERVAL_MINUTES` (5, APPROVED — Q-26) as named parameters, never inline numbers.
  [SY-05, D09, Q-26]

## B. Railway deployment

- [ ] B1. Deploy all six `docs/07` services on Railway. Test: each service is reachable and no
  trading-action service exists. [SY-08, SY-01]
- [ ] B2. Mount the persistent volume for the `browser` service session state and protect the upload
  route; never commit a session file. Test: volume present; no storage state in the repo.
  [docs/07, SY-02]
- [ ] B3. Configure health checks and automatic restarts for every service. Test: each service
  reports healthy in a recorded check. [SY-08, docs/07]
- [ ] B4. Put the dashboard behind a login, keep signals private, and verify the manual pause stops
  new signals at once. Test: AT-32. [AT-32, docs/07]
- [ ] B5. Record the usage-based Railway cost estimate for the deployment. [docs/07]

## C. Monitoring, backups and alerts

- [ ] C1. Write one log line per decision (scan id, pair, worker, reason); keep the format "not
  specified" and invent no fields (Q-31 part A, RESOLVED). The separate trading recommendation is
  validated against `schemas/trading_recommendation.schema.json` (CF-11, AT-35). Test: AT-30 — no
  secret in log output. [docs/07, Q-31, CF-11, AT-30, AT-35]
- [ ] C2. Configure a daily PostgreSQL backup and one documented restore check. Test: backup file
  and restore record exist. [docs/07]
- [ ] C3. On a worker timeout, let the scan continue, record the failure and retry once. Test: AT-28
  on a recorded failure fixture. [AT-28, SY-03]
- [ ] C4. With no valid LLM model, release no signal. Test: AT-29. [AT-29]
- [ ] C5. On a login wall or verification, raise `SessionProblem`, show the pop-up with sound, send
  the Telegram alert (once OI-19 credentials exist), alarm the owner, stop using the site and fail
  closed. Never bypass a captcha; page loads ≤6/min. Test: AT-12 with a recorded page capture.
  [AT-12, NW-05, SY-03]
- [ ] C6. On missing, stale or failed data, release no signal. Test: recorded stale-data fixture
  gives no signal. [SY-03]

## D. Shadow run and evidence

- [ ] D1. Run the signal engine in shadow mode: log and follow every signal to its outcome and
  publish no live signal. Test: AT-26. [SY-05, AT-26]
- [ ] D2. Validate every vote against `schemas/vote.schema.json` and every signal against
  `schemas/signal.schema.json`; at least three take profits per entry, a mandatory stop on every
  futures signal, disclaimer and no profit promise. Test: AT-14, AT-15, AT-31. [AT-14, AT-15,
  AT-31]
- [ ] D3. Configure the approved D21 evidence targets as named parameters: spot scalp 100 completed
  signals and 4 weeks; futures 100 and 4 weeks; spot swing 50 and 12 weeks. Both count and period
  must be met. Test: AT-27; config matches Q-07. [SY-06, AT-27, Q-07]
- [ ] D4. Have the Validator report reached / not reached per method and parameter set, and mark no
  method reliable before its target. Test: AT-27 with a recorded fixture. [SY-06, AT-27]
- [ ] D5. Run until the spot scalp target is reached; keep the futures and swing counters running
  and report their progress. Full futures evaluation remains Phase 5. [SY-06, AT-27, docs/08]
- [ ] D6. Store raw data per vote and follow outcomes using closed candles in UTC evaluated "as of"
  the candle close that starts the scan. Test: replay fixture has no look-ahead. [NR-01, SY-06]

## E. Reports and owner review

- [ ] E1. Produce a per-method shadow report in simple English: counts, weeks, outcomes, failure
  cases, session problems and parameter sets. No win-rate claim and no profit promise. [R-01,
  SY-06]
- [ ] E2. Produce a deployment report: region test result, restarts, backups, alerts, cost and the
  no-secret-in-logs check. [OI-19, docs/07, AT-30]
- [ ] E3. Present the reports to the owner; the owner decides pass levels. Do not relax a vote,
  threshold or confirmation rule, and do not invent a pass level, without a new owner decision.
  [R-03, AT-27]

## Not implemented in this phase

- OI-19 — runtime gate, not a decision: the Singapore region test result and the secret values
  (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `DISCORD_WEBHOOK_URL`) are supplied by the owner at
  deployment, never pre-decided or invented here. Tasks A4/A5 perform the wiring; no live channel is
  wired in the planning pass.
- Q-28 — RESOLVED: the 15-minute UTC candle close starts the scan with no invented delay (AT-40);
  applied through SY-09 / NR-01 in Phase 1, not implemented here.
- Q-21 — technology choices and service split are APPROVED (real-time transport = SSE).
- Q-31 — RESOLVED: part A keeps the decision-log schema absent / format "not specified"; part B adds
  the structured trading recommendation (CF-11, AT-35, new schema).
- NR-23 — futures 5% maximum stop distance REMOVED (Q-17 part 2); no stop-distance cap. [NR-23, AT-39]
- C-13 — AT-22 and AT-13 are flagged, not implemented; no independent indicator engine, no
  arbitrary tolerance and no silent substitution. TradingView remains the source of truth. [C-13,
  SY-04]
- Live signal publication, order placement, wallets and withdrawals. [SY-01, SY-05]

## F. Owner-approval gate

- [ ] F1. Owner reviews the per-method shadow results, the deployment report and this spec, and
  decides the pass levels. **Phase gate — stop and wait for owner approval. Publish no live signal
  and do not advance to Phase 5 until the owner decides.** [SY-05, SY-06, AT-27]
