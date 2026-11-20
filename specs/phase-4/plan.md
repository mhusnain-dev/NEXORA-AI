# Phase 4 plan — Railway deployment and shadow run

Owner-approved 2026-11-19. Inherits `specs/constitution.md` and the Q-07 decision on evidence
targets (recorded in `questions/QUESTIONS.md`).

## Goal (why)

Deploy the finished spot pipeline on Railway in shadow mode, make failures visible without exposing
secrets, and collect per-method evidence until the approved D21 targets are met so the owner can
decide pass levels. Signals are logged and followed but never published as live. [SY-05, SY-06,
SY-08, D21]

## Services to deploy (from docs/07)

- `web` — JavaScript (Next.js), dashboard with login.
- `api` — Python (FastAPI), API for the dashboard and real-time updates.
- `engine` — Python, scheduler, orchestrator, workers, signal engine, Loss Guard, Validator,
  Notifier.
- `browser` — Python with Playwright in the official Playwright container image, plus a persistent
  volume for saved sessions; TradingView, Coinglass and News Watch-Dog access.
- `postgres` — signals, votes, outcomes, decisions, logs.
- `redis` — job queue and cache.

The technology choices and the split are APPROVED (Q-21), including server-sent events (SSE) for
real-time updates: record them as named, configurable choices. Do not add an order-placement
service, a wallet or a withdrawal service. [SY-08, SY-01, docs/07, Q-21]

## Region and access (OI-19)

- Use Singapore first (D20, PROPOSED). Repeat the simple Binance call from that region and record
  the outcome.
- If the call fails, report it and propose another region; do not switch silently. [R-06, OI-19]
- Region result and secret values are runtime gates (OI-19 / Q-19), not design decisions: the owner
  supplies the Telegram bot token, channel id and Discord webhook URL at deployment (task A5). No live
  channel is wired until then; the alert routes stay named configuration items. [OI-19, Q-35]

## Environment and secrets

- Use only the variable names listed in `docs/07`: `NVIDIA_API_KEY`, `NVIDIA_BASE_URL`,
  `BINANCE_API_KEY`, `BINANCE_API_SECRET`, `CMC_API_KEY`, `TELEGRAM_BOT_TOKEN`,
  `TELEGRAM_CHANNEL_ID`, `DATABASE_URL`, `REDIS_URL`, `DASHBOARD_ADMIN_USER`,
  `DASHBOARD_ADMIN_PASSWORD_HASH`, `SESSION_STATE_DIR`, `SCAN_INTERVAL_MINUTES`,
  `NEWS_INTERVAL_MINUTES`, `APP_ENV`. Values come from the owner through Railway settings.
- Binance keys are read-only and IP-restricted. NVIDIA, CMC and Telegram values, and session files,
  live only in environment variables or the protected volume — never in the repo, a config file, a
  log or a report. Test with AT-30. [SY-02, AT-30, OI-19]
- `APP_ENV` selects shadow mode. `SCAN_INTERVAL_MINUTES` is 15 (D09); `NEWS_INTERVAL_MINUTES` is 5
  (APPROVED — Q-26). Both stay named parameters, never inline numbers.

## Sessions and site access

- A helper script on the owner's computer lets the owner log in by hand and saves the Playwright
  storage state; the owner uploads the file to the protected `browser` volume through a protected
  admin route or the Railway CLI.
- On expiry, a login wall or verification: raise `SessionProblem`, show the pop-up with sound, send
  the Telegram alert, alarm the owner, stop using the site and fail closed. Never bypass a captcha
  or verification. Page loads are throttled to at most six per minute. [NW-05, AT-12, SY-03]
- Until the owner supplies the Telegram credentials (OI-19), the app alert and the fail-closed
  behaviour apply; no secret value is invented or hard-coded.

## Monitoring, backups and alerts

- Health checks and automatic restarts for every service. [SY-08, docs/07]
- One log line for every decision (scan id, pair, worker, reason). The format has no schema
  (Q-31 part A, RESOLVED): keep it "not specified" and do not invent fields. The separate trading
  recommendation is validated against `schemas/trading_recommendation.schema.json` (CF-11, AT-35).
  [docs/07, Q-31]
- Daily PostgreSQL backup plus one documented restore check. [docs/07]
- Worker timeout: scan continues, failure recorded, one retry [AT-28]; no valid LLM model: no signal
  [AT-29]; missing, stale or failed data: no signal [SY-03]; session problem: pop-up with sound and
  Telegram alert [AT-12].
- Dashboard behind a login with private signals; a manual pause stops new signals at once [AT-32].
- Record the usage-based Railway cost for the deployment. [docs/07]

## Shadow run (no live signal)

- `signal-engine-lifecycle` logs and follows every signal to its outcome; `support-validator`
  checks evidence; nothing is published as live. [SY-05, AT-26]
- Every vote validates against `schemas/vote.schema.json` and every signal against
  `schemas/signal.schema.json`: at least three take profits per entry [AT-14], a mandatory stop on
  every futures signal [AT-15], disclaimer on every signal and no promise of profit [AT-31].
- Store raw data per vote; use closed candles in UTC evaluated "as of" the candle close that starts
  the scan. [NR-01]
- No order placement, wallet or withdrawal at any point. [SY-01]

## Evidence targets and per-method report (APPROVED Q-07)

| Style | Completed signals | Minimum period | Status |
|---|---|---|---|
| Spot scalp | 100 | 4 weeks | APPROVED Q-07 / SY-06 |
| Futures | 100 | 4 weeks | APPROVED Q-07 / SY-06 |
| Spot swing | 50 | 12 weeks | APPROVED Q-07 / SY-06 |

- Both the count and the minimum period must be met before a method may be called reliable. [AT-27]
- The Validator reports reached / not reached per method and per parameter set; no early reliable
  label and no relaxed threshold. [SY-06, AT-27, R-03]
- Phase 4 runs until the spot scalp target is reached. The futures and swing counters also run and
  are reported, with the full futures evaluation left to Phase 5. [docs/08, Phase 4 and Phase 5]

## Runtime gates (owner-supplied; not design decisions)

- OI-19 / Q-19 — region test result and the Telegram bot token / channel id / Discord webhook URL:
  executed and supplied by the owner at deployment (tasks A4/A5); no value pre-decided or invented.
- Q-28 — RESOLVED: the 15-minute UTC candle close starts the scan with no invented delay (AT-40).
  Applied through SY-09 / NR-01 in Phase 1, not implemented here.
- Q-21 — technology choices and service split are APPROVED (real-time transport = SSE).
- Q-31 — RESOLVED: part A keeps the decision-log format "not specified" with no schema; part B adds
  the structured trading recommendation (CF-11, AT-35, `schemas/trading_recommendation.schema.json`).
- NR-23 — futures 5% maximum stop distance REMOVED (Q-17 part 2); no stop-distance cap.
- C-13 — AT-22 and AT-13 are flagged, not implemented: no independent indicator engine, no
  arbitrary tolerance and no silent substitution. TradingView remains the source of truth [SY-04].

## Exit criteria

- All services deployed on Railway with health checks, restarts, backups, alerts and no secret in
  logs.
- Spot scalp evidence target (100 completed signals and 4 weeks) reached; futures and swing
  counters reported.
- Per-method and deployment reports delivered; owner reviews the results and decides pass levels.
- Stop and wait for owner approval before any live signal publication or Phase 5 work.

## Verification (against the spec)

- Region test result recorded; if Singapore could not reach Binance, an alternative region is
  proposed.
- AT-26, AT-27, AT-28, AT-29, AT-30, AT-31 and AT-32 pass against recorded fixtures, never live
  data.
- Config shows the three approved targets; no method is marked reliable before its target; no
  signal was published as live.
- A human has reviewed the deployment and shadow-run artifacts against this plan before the phase is
  called done.
