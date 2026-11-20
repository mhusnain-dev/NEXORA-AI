# 08. Roadmap and phases

## How the coding agent works (spec-driven development)

For the whole project write once a **constitution** (principles from `AGENTS.md`). For each phase write a **specification** (what and why, with the rule IDs), a **plan** (how, with technology and structure), and **tasks** (small, ordered, testable). Create skills with the skill-creator skill and run its test cases. Keep `docs/11_traceability_matrix.md` up to date. At the end of every phase stop and wait for the owner's approval.

## First task: the planning pass (before any application code)

Deliver, in this order:

1. `specs/constitution.md`.
2. A review of this pack: every conflict, gap and assumption listed in `questions/QUESTIONS.md`, grouped and ranked by how much it blocks work. Ask the owner; do not decide.
3. The 28 skills (`skills/<name>/SKILL.md` plus tests) listed in `docs/03_skill_catalog.md`. Skills touching an OPEN item are drafted with the open part marked and not implemented.
4. For every phase below: `specs/<phase>/spec.md`, `plan.md`, `tasks.md`.
5. `roadmap/ROADMAP.md` (a one-page summary of the phases, dependencies and risks).
6. The updated traceability matrix.

No production application code in this task. Small throw-away scripts are allowed only to test a skill rule.

## Phases

### Phase 0: foundations and discovery
- Repository layout, configuration file for all parameters (defaults from `docs/04`), logging, test setup.
- Data layer for Binance and CoinMarketCap. Indicator library (`docs/05`) checked against TradingView on at least three coins and two timeframes.
- Back-test and shadow harness that replays history candle by candle with no look-ahead.
- `llm-model-selftest` working.
- Discovery reports: CoinMarketCap plan fields, Binance announcements source, how TradingView and Coinglass pages can be read, Binance access from the Railway region.
- Owner reviews `docs/04_numeric_rules_draft.md`.
- Exit: indicators match TradingView within the agreed tolerance; discovery reports delivered; numeric rules reviewed.

### Phase 1: core pipeline
- Database schema, orchestrator basics (scan, dispatch, confirmation rule, decision log).
- Both gates (coin hunting; a first version of the News Watch-Dog).
- First three method workers, chosen because they need only Binance data: `method-support-rsi`, `method-engulfing-candle`, `method-hidden-bullish`.
- Signal engine and Validator in shadow mode.
- Exit: the acceptance tests for gates, votes and shadow logging pass.

### Phase 2: all spot methods and support workers
- The other spot method workers, `support-liquidity`, `support-market-context`, `support-exchange-listing`, `support-risk-sizing`.
- Browser service for TradingView and Coinglass with session handling.
- Exit: every spot method passes its tests; Sentiment and Liquidity work or fail closed.

### Phase 3: web app, Telegram, Loss Guard
- Dashboard pages, real-time updates, login.
- Telegram delivery. Pop-up with sound for session problems.
- Full News Watch-Dog with the three levels and caution mode.
- Loss Guard with the loss steps and watch-level re-checks.
- Exit: end-to-end test from a replayed scan to a signal on the dashboard and in Telegram.

### Phase 4: Railway deployment and shadow run
- Deploy all services on Railway. Monitoring, backups, alerts for failures.
- Run in shadow mode until the evidence targets in D21 are reached for spot scalp. Report per method.
- Exit: owner reviews the results and decides the pass levels.

### Phase 5: futures
- The four futures workers, futures risk sizing, stop and take profit rules.
- Shadow run until the D21 target for futures is reached.
- Exit: owner approval.

## Cross-cutting requirements for every phase
- Every rule has a test. Every vote validates against `schemas/vote.schema.json`. Every signal validates against `schemas/signal.schema.json`.
- No secrets in code, logs or the repository.
- Fail closed.
- The owner can pause the system at any time.
