# NEXORA — roadmap (one-page summary)

Status: planning artifact. Source: `docs/08_roadmap_and_phases.md`. Owner decisions and conflicts are
in `questions/QUESTIONS.md`. Each phase has `specs/phase-N/{spec,plan,tasks}.md` and ends with an
owner-approval gate. This is a planning pass — no production application code.

## Phases and dependencies

| Phase | What it delivers | Depends on | Exit gate |
|---|---|---|---|
| 0 — Foundations & discovery | Repo layout, single config file (defaults NR-01…NR-27), logging, fixtures-only tests, Binance + CMC data layer, no-look-ahead shadow harness, `llm-model-selftest`, and the TradingView feasibility proof of concept (≥3 coins / ≥2 timeframes) | — | Feasibility PoC delivered and owner-reviewed; extraction accuracy proven; no arbitrary tolerance or silent substitution. Then finalize indicator integration. |
| 1 — Core pipeline | Database schema; orchestrator basics (scan, dispatch, confirmation rule, decision log, structured trading recommendation CF-11); coin-hunting gate; first News Watch-Dog; workers `method-support-rsi`, `method-engulfing-candle`, `method-hidden-bullish`; signal engine + Validator in shadow mode | 0 | Gate, vote, shadow-logging and recommendation-schema (AT-35) acceptance tests pass. |
| 2 — All spot methods & support workers | Remaining spot method workers (including Gains source rule GA-08 via official Binance pages and blind-trade steps rule BT-02); `support-liquidity`, `support-market-context`, `support-exchange-listing`, `support-risk-sizing`; Playwright browser service for TradingView and Coinglass with session handling | 0, 1 | Every spot method passes its tests; Gains source passes AT-36, blind-trade steps pass AT-37; Sentiment and Liquidity work or fail closed. |
| 3 — Web app, Telegram, Loss Guard | Dashboard pages, real-time updates, login; Telegram delivery (retry once then Discord webhook fallback, Q-35); pop-up with sound for session problems; full News Watch-Dog (3 levels + caution mode); Loss Guard with loss steps and watch re-checks | 1, 2 | End-to-end replayed scan → signal on dashboard and in Telegram. |
| 4 — Railway deployment & shadow run | Deploy all services, monitoring, backups, failure alerts; shadow run until the spot-scalp evidence target (100 signals + 4 weeks) is reached; per-method report | 0–3 | Owner reviews results and decides pass levels. |
| 5 — Futures | Four futures workers; futures risk sizing, stop and take-profit rules; shadow run until the futures evidence target (100 signals + 4 weeks) | 0–4 | Owner approval. |

## Evidence targets (APPROVED, Q-07)

Spot scalp: 100 completed signals **and** 4 weeks. Futures: 100 **and** 4 weeks. Spot swing:
50 **and** 12 weeks. No method is marked reliable before its target is reached.

## Cross-cutting requirements (every phase)

- Every rule has an ID, source, status and at least one test; keep `docs/11` current.
- Votes validate against `schemas/vote.schema.json`; signals against `schemas/signal.schema.json`;
  trading recommendations against `schemas/trading_recommendation.schema.json` (CF-11, AT-35).
- Signals only — no orders, wallets or withdrawals. The structured trading recommendation has
  `no_auto_execution: true`; fail closed on missing/stale/failed input with `not_ready` +
  `missing_fields`.
- TradingView is the analytical source of truth (Q-10); no independent indicator engine, arbitrary
  tolerance or silent substitution. Extraction method is OPEN until Phase 0.
- PROPOSED rules only as named configurable parameters with stated defaults; OPEN items not
  implemented. No invented rule, threshold or field.
- No secrets in code, logs or the repo; Binance keys read-only and IP-restricted.
- Tests use recorded fixtures, never live data. Playwright ≤6 page loads/min; never bypass a
  captcha or verification; alarm the owner on any hurdle.
- Simple English in all user-facing text; every signal carries the disclaimer; no profit promise.
- The owner can pause the system at any time and approves the end of every phase.

## Main risks (from `docs/10`)

- No backtest or win-rate data exists — mitigated by shadow mode and evidence targets (R-01).
- Spot has no stop and swing has no stop — uncapped loss, shown to the owner (R-02).
- Methods are correlated — three votes are weaker evidence; no loosening without approval (R-03).
- Playwright reading of TradingView/Coinglass is fragile and term-sensitive — session handling,
  owner alarm, fail closed (R-04; Q-08).
- Low NVIDIA rate limit — code-first design, queue, cache, AI for finalists only (R-05).
- Binance may block the server region — region test first (R-06).
- Leverage and liquidation risk in futures — mandatory stop, caps, buffer, isolated margin (R-09). Exact liquidation from official Binance data (FU-10), read by Playwright/official docs (default) or the read-only Binance API key as an alternative method inside the same rule, with a flagged 2x fallback; CoinGlass heatmap is separate market-wide context (NR-13), CoinMarketCap has no liquidation field; no stop-distance cap (NR-23 5% removed).

## Stop rule

Stop at the end of every phase and wait for the owner's approval. Ask open items one topic at a time
in `docs/10` order.
