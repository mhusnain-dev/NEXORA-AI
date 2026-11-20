# NEXORA AI — planning repo, Phases 0–3 implementation

This repository began as a **planning repo**: specifications, 28 skills, a roadmap, questions,
schemas and traceability docs. On 2026-11-20 the owner authorised an implementation pass. Phase 0
foundations, the Phase 1 core pipeline, the Phase 2 remaining spot methods, and the Phase 3 web app,
notifier, News Watch-Dog, Loss Guard and end-to-end replay now live in `src/nexora/` with
recorded-fixture tests in `tests/`; the planning docs remain the source of truth.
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
next step. All owner decision questions are resolved. Phases 0–3 are built (250 recorded-fixture
tests pass). Phase 3 adds a login-gated dashboard with server-sent events, Telegram/Discord alert
delivery, the full three-level News Watch-Dog, Loss Guard and an end-to-end recorded replay.
Indicator/chart extraction stays `OPEN — not implemented` pending the owner-reviewed Phase 0
deliverable; the remaining live work still needs owner access (TradingView/Coinglass feasibility,
Singapore region test, NVIDIA measurement and secret/session wiring). Run `python3 -m pytest -q`
for the recorded-fixture implementation tests. Phase 3 waits at gate E5 for owner review.

## Layout

| Path | Contents |
|---|---|
| `docs/01`–`docs/11` | Brief, architecture, skill catalog, numeric rules, indicators, tools, deployment, phases, tests, open items, traceability |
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
| `tests/` | Recorded fixtures and executable acceptance tests (no network) |
| `specs/phase-0/feasibility_report.md`, `specs/phase-0/discovery_report.md` | Draft deliverables; live verification marked NOT VERIFIED |
