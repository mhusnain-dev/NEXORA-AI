# NEXORA AI — planning repo, Phases 0–5 implementation

This repository began as a **planning repo**: specifications, 28 skills, a roadmap, questions,
schemas and traceability docs. On 2026-11-20 the owner authorised an implementation pass. Phase 0
foundations, the Phase 1 core pipeline, the Phase 2 remaining spot methods, the Phase 3 web app,
notifier, News Watch-Dog, Loss Guard and end-to-end replay, the Phase 4 code-side deployment
preparation, and the Phase 5 futures build now live in `src/nexora/` with recorded-fixture tests in
`tests/`; the planning docs remain the source of truth.
There is still **no trade execution and no secret** in the repository.

## What this project is

NEXORA AI is a signals-only crypto intelligence system. It reads TradingView (through Playwright)
as the analytical source of truth, applies the trading methods from the study book, and produces
signals and a structured trading recommendation. It never places an order, connects a wallet or
withdraws funds.

## Ground rules (see `AGENTS.md`)

- **Signals only.** `no_auto_execution: true` is required. No order placement, wallet or withdrawal.
- Exchange priority is exactly **Binance → Bybit → Bitget → OKX**.
- Never invent a trading rule, threshold, price, endpoint, cadence or data field. Missing information
  becomes `not_ready` / `UNVERIFIED` and fails closed.
- No secret, API key, token, cookie or session file is ever stored in this repository. Secrets are
  environment-variable **names only** in `docs/07`.
- Playwright reads stay within **≤6 page loads/minute**; never bypass captchas or verification.
- Status labels: COURSE (study book), APPROVED (owner), PROPOSED (named configurable parameter),
  OPEN (not implemented).
- Work is done one open topic at a time, spec-first, and stops for owner approval at each gate.

## Where to start

Read `SPINE.md` first, then `AGENTS.md`. `SPINE.md` records what is done, what is open and the exact
next step. All owner decision questions are resolved. Phases 0–5 are built (287 recorded-fixture
tests pass). Phase 3 adds a login-gated dashboard with server-sent events, Telegram/Discord alert
delivery, the full three-level News Watch-Dog, Loss Guard and an end-to-end recorded replay. Phase 4
adds code-side deployment preparation only: a six-service Railway manifest, environment-**names**-only
handling, a runtime-gate tracker where every live gate is `NOT RUN`, and plain-English shadow and
deployment reports. Phase 5 adds four futures voters, 3-of-4 short confirmation with code re-check,
futures stop/risk/sizing, exact liquidation from official Binance tier data with a flagged fallback,
and futures Loss Guard — all from recorded fixtures. No signal is published live. Indicator/chart
extraction stays `OPEN — not implemented` pending the owner-reviewed Phase 0 deliverable, as do the
5m/1m RSI timeframes and the unclosed Insider Trend candle; the exact liquidation source is `null`
until official data is recorded. The genuinely live work still needs owner access (TradingView/Coinglass
feasibility, the Railway deployment, Singapore region test, NVIDIA measurement, real
secrets/sessions and the spot/futures 4-week shadow runs) and was not fabricated. Run
`python3 -m pytest -q` for the recorded-fixture implementation tests. Phase 5 is the final roadmap
phase; its gate was approved and merged. All design/build work is complete. Only owner-owned runtime
gates remain (live shadow runs, Railway deploy, region test, real secrets/sessions, NVIDIA
measurement and exact indicator extraction) — all `NOT RUN` / `OPEN`. No live signal is published
without separate owner authorisation.

## Layout

| Path | Contents |
|---|---|
| `docs/01`–`docs/11` | Brief, architecture, skill catalog, numeric rules, indicators, tools, deployment, phases, tests, open items, traceability |
| `docs/12_runbook.md` | Plain-English operating guide: env-var names, gated bring-up steps (extraction proof first), daily run flow and fail-closed actions — no new rules, no live run |
| `source/Crypto_Trading_Study_Book_V2.md` | The trading knowledge (one skill per method) |
| `schemas/` | JSON schemas for votes, signals, news alerts, worker tasks and the trading recommendation |
| `skills/` | 28 skills (markdown), each with `SKILL.md`, tests and references where needed |
| `specs/` | `constitution.md` plus `phase-0` … `phase-5` (`spec.md`, `plan.md`, `tasks.md`) |
| `roadmap/ROADMAP.md` | Phase roadmap |
| `questions/QUESTIONS.md` | Conflicts, gaps, answers and the owner decision log |
| `SPINE.md` | Resume point for every session |
| `pyproject.toml` | Python package and test configuration |
| `src/nexora/` | Implementation: config, secret-safe logging, browser throttle, data readers, replay harness, model self-test, gates, workers, orchestrator, signal engine and validator |
| `src/nexora/web/`, `delivery/`, `notifier/`, `news/`, `loss_guard/`, `replay/` | Phase 3: login-gated dashboard (SSE), shared state/events, Telegram + Discord notifier with retry and fallback, News Watch-Dog service, Loss Guard and end-to-end recorded replay |
| `src/nexora/deployment/` | Phase 4 (code-side): six-service manifest, env-name-only handling, runtime gates (all live items `NOT RUN`) and plain-English shadow/deployment reports — no live deploy, region test, secret or shadow run |
| `src/nexora/workers/fut_*.py`, `src/nexora/orchestrator/recheck_phase5.py`, `src/nexora/support/futures_risk.py`, `src/nexora/support/liquidation.py` | Phase 5: four futures voters, futures CF-08 checkers, stop/risk/sizing maths, FU-10 exact liquidation (two read methods, evidence, per-scan cache, flagged fallback) — TradingView source of truth, no live signal |
| `tests/` | Recorded fixtures (including `tests/fixtures/phase5/`) and executable acceptance tests (no network) |
| `specs/phase-0/feasibility_report.md`, `specs/phase-0/discovery_report.md` | Draft deliverables; live verification marked NOT VERIFIED |
