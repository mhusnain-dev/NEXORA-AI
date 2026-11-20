# Phase 4 specification — Railway deployment and shadow run

Status: planning artifact. Inherits `specs/constitution.md` and the owner's Q-07 decision on evidence
targets (recorded in the answers log of `questions/QUESTIONS.md`). This spec says **what** and
**why**; `specs/phase-4/plan.md` says how; `specs/phase-4/tasks.md` lists the ordered work.

## Why

D01 puts the whole system on Railway. SY-08 records that decision and SY-05 requires shadow mode
first: signals are logged and followed to their outcomes, never published as live. No method has
backtest or win-rate evidence yet (R-01), so the owner approved the D21 evidence targets (Q-07) and
will decide pass levels personally. This phase must make the deployment observable and safe —
health checks, backups, alerts, no secret in logs — and then collect enough per-method evidence that
the owner can judge reliability without any rule being loosened (R-03). TradingView stays the
analytical source of truth (SY-04); deployment does not change how signals are decided.
[SY-05, SY-06, SY-08, D01, D21; R-01, R-03]

## What is in scope

1. Deploy the six services documented in `docs/07` on Railway: `web`, `api`, `engine`, `browser`,
   `postgres` and `redis`. The technology choices and the split are APPROVED (Q-21), including
   server-sent events (SSE) for real-time updates; record them as named, configurable choices. No
   order-placement, wallet or withdrawal service is added. [SY-08, SY-01, docs/07, Q-21]
2. Use the Singapore region first (D20, PROPOSED). Run the simple Binance access test from that
   region and record the result (task A4). If Binance is unreachable, report it and propose another
   region. This result and the secret values are runtime gate OI-19 / Q-19 — not a design decision;
   the owner supplies them at deployment, none is pre-decided or invented. [D20, OI-19, R-06]
3. Configure environment variables by the names in `docs/07` only. Secrets (NVIDIA, read-only
   Binance, CMC, the Telegram bot token and channel id, and the Discord webhook URL
   `DISCORD_WEBHOOK_URL` for the NW-07 fallback) are supplied by the owner in Railway settings (task
   A5); no value is written to the repo, a config file or a log. `SCAN_INTERVAL_MINUTES` (15) and
   `NEWS_INTERVAL_MINUTES` (5, APPROVED — Q-26) stay named parameters.
   [SY-02, AT-30, OI-19, Q-35, Q-26]
4. Keep the TradingView and Coinglass session flow from `docs/07`: the owner logs in on their own
   computer, uploads the Playwright storage state to the protected `browser` volume, and repeats the
   upload when a session expires. On a login wall or verification, raise `SessionProblem`, alarm the
   owner, stop using the site and fail closed; never bypass a captcha; at most six Playwright page
   loads per minute. [SY-03, NW-05, AT-12]
5. Operations: health checks and automatic restarts for every service; one log line for every
   decision (scan id, pair, worker, reason); daily PostgreSQL backup with a restore check; dashboard
   behind a login with private signals; a manual pause that stops new signals at once. The
   decision-log format has no schema (Q-31 part A, RESOLVED): keep it "not specified" and do not
   invent fields. The separate structured trading recommendation is validated against
   `schemas/trading_recommendation.schema.json` (Q-31 part B, CF-11, AT-35).
   [SY-08, AT-32, docs/07, Q-31]
6. Alerts for failures: a timed-out worker lets the scan continue, records the failure and retries
   once (AT-28); no valid LLM model means no signal (AT-29); missing, stale or failed data means no
   signal (SY-03); a session problem raises the pop-up with sound and the Telegram alert (AT-12,
   NW-05). All alerts respect the no-secret rule (AT-30).
7. Shadow run: `signal-engine-lifecycle` logs and follows every signal to its outcome;
   `support-validator` checks evidence; no signal is published as live. Every vote validates against
   `schemas/vote.schema.json`; every signal against `schemas/signal.schema.json`, with at least three
   take profits per entry, a mandatory stop on every futures signal and the disclaimer with no
   promise of profit. [SY-05, AT-26, AT-14, AT-15, AT-31]
8. Run until the approved D21 evidence targets are met and report per method: spot scalp 100
   completed signals **and** 4 weeks; futures 100 and 4 weeks; spot swing 50 and 12 weeks. AT-27
   requires the Validator to report whether each target is reached and never mark a method reliable
   before it. Phase 4's gate uses the spot scalp target; the futures and swing counters also run and
   are reported, with the full futures evaluation left to Phase 5. [SY-06, AT-27, Q-07, D21]
9. Produce per-method and deployment reports in simple English: counts, weeks, outcomes, failure
   cases, session problems, parameter sets, restarts, backups, alerts and cost. No win-rate claim,
   no profit promise and no invented pass level; the owner decides pass levels. [R-01, R-03, SY-06]

## What is out of scope

- No live signal publication and no order placement, wallet or withdrawal. [SY-01, SY-05]
- No relaxation of a vote, threshold or confirmation rule, and no method called reliable before its
  target is reached. [CF-06, AT-27, R-03]
- No invented pass level, win-rate target or new numeric default; NR-23's 5% maximum stop distance
  was REMOVED (Q-17 part 2) — no stop-distance cap. [NR-23, AT-39]
- No new method, exchange, indicator or independent indicator engine; TradingView remains the source
  of truth and no value is silently substituted. [SY-04, C-13]
- No implementation of runtime gates in the planning pass: OI-19 / Q-19 (region test result and the
  Telegram/Discord secret values — owner-supplied at deployment, tasks A4/A5; not a design decision).
  Q-28 is RESOLVED (15-minute UTC candle close starts the scan, no
  invented delay — AT-40). Q-31 is RESOLVED (part A: no decision-log schema; part B: structured
  trading recommendation with CF-11 / AT-35). Q-21 technology choices are APPROVED. AT-22 and AT-13
  stay flagged, not implemented. [C-13]
- No production application code in this planning pass.

## Acceptance criteria

- All six `docs/07` services are deployed on Railway with health checks and automatic restarts; the
  region test result is recorded and an unreachable Singapore region is reported with an alternative
  proposal. [SY-08, D20, OI-19]
- Environment variables use only the names in `docs/07`; no API key, cookie, token or session file
  appears in the repo, config, logs or reports. [AT-30, SY-02]
- The dashboard is behind a login, signals are private, and the manual pause stops new signals at
  once. [AT-32, docs/07]
- A timed-out worker does not stop the scan, is recorded and is retried once; with no valid LLM
  model, or with missing/stale/failed data, no signal is released. [AT-28, AT-29, SY-03]
- A daily PostgreSQL backup exists with a documented restore check; one decision log line is written
  per decision with the format marked "not specified" (Q-31 part A, RESOLVED). [docs/07, Q-31]
- A session problem produces the pop-up with sound and the Telegram alert, the site is not used until
  the owner fixes the session, and no captcha or verification is bypassed. [AT-12, NW-05]
- In shadow mode no signal is published as live and every signal is followed to its outcome; all
  votes and signals validate against their schemas, every entry has at least three take profits,
  every futures signal has a stop, and every signal carries the disclaimer with no profit promise.
  [SY-05, AT-26, AT-14, AT-15, AT-31]
- The Validator reports per method and parameter set whether each of the three evidence targets
  (100/4 weeks, 100/4 weeks, 50/12 weeks) is reached, and marks no method reliable before its
  target. [SY-06, AT-27, Q-07]
- Per-method and deployment reports are delivered; the owner reviews them and decides pass levels;
  no rule was loosened without an owner decision. [R-01, R-03]
- A human has reviewed the deployment and shadow-run artifacts against this spec before the phase is
  called done.

## Requirements trace

This phase directly supports SY-05, SY-06 and SY-08 and the tests AT-26, AT-27, AT-28, AT-29,
AT-30, AT-31 and AT-32. The evidence targets are APPROVED by Q-07 (answers log, 2026-11-19) and
recorded as SY-06. `docs/11` names a `deployment` skill for SY-08, but no `skills/deployment/` folder
exists in the 28-skill catalog; deployment is therefore planned as a cross-cutting phase activity,
not as a new skill. The skills that do exist and are used here are `support-validator` (SY-05,
SY-06, AT-27), `support-notifier` (AT-12, NW-05), `signal-engine-lifecycle` (AT-31) and
`llm-model-selftest` (AT-29). AT-22 and AT-13 remain flagged, not implemented (C-13); this phase
does not depend on them. OI-19 / Q-19 is a runtime gate, not a decision: the region test is recorded
as a discovery result and the Telegram/Discord credentials are supplied by the owner at deployment,
never pre-decided or stored in the repo (tasks A4/A5).

## References

- `specs/constitution.md` — principles and phase gate.
- `specs/phase-4/plan.md` — deployment, shadow run and reports.
- `questions/QUESTIONS.md` — Q-07 (approved targets), Q-19/OI-19, Q-21, Q-26, Q-31; conflict C-13.
- `docs/08_roadmap_and_phases.md` — Phase 4 outline and cross-cutting requirements.
- `docs/07_deployment_railway.md` — services, region, environment variable names, sessions,
  operations.
- `docs/01_project_brief.md` — D01, D14, D20, D21.
- `docs/11_traceability_matrix.md` — SY-01, SY-02, SY-03, SY-04, SY-05, SY-06, SY-08, CF-06, CF-11.
- `docs/09_acceptance_tests.md` — AT-12, AT-14, AT-15, AT-26, AT-27, AT-28, AT-29, AT-30, AT-31,
  AT-32, AT-35.
- `docs/10_open_items_and_risks.md` — OI-19, R-01, R-03, R-04, R-06.
- `schemas/vote.schema.json`, `schemas/signal.schema.json`, `schemas/trading_recommendation.schema.json`
  — validation of votes, signals and trading recommendations.
