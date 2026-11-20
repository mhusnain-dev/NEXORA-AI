# NEXORA AI — planning repository

This repository is a **planning repo only**. It holds specifications, 28 skills, a roadmap,
questions, schemas and traceability docs. It does **not** contain production application code.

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
next step. All owner decision questions are currently resolved; the remaining items (OI-18/Q-20 and
OI-19/Q-19) are runtime gates for Phase 0 measurement and deployment.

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
