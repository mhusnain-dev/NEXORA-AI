# 07. Deployment on Railway (D01, D20)

## Services

| Service | Technology | Job |
|---|---|---|
| `web` | JavaScript (Next.js) | Dashboard with login. |
| `api` | Python (FastAPI) | API for the dashboard and real-time updates (server-sent events / SSE, chosen under Q-21). |
| `engine` | Python | Scheduler, orchestrator, workers, signal engine, Loss Guard, Validator, Notifier. |
| `browser` | Python with Playwright (official Playwright container image) and a persistent volume | TradingView and Coinglass access, News Watch-Dog, saved sessions. |
| `postgres` | PostgreSQL | Signals, votes, outcomes, decisions, logs. |
| `redis` | Redis | Job queue and cache. |

The technology choices and the split are APPROVED by the owner (2026-11-19, Q-21): they follow D02 (Python backend, JavaScript dashboard) and D05 (Playwright). Real-time transport is server-sent events (SSE), not websocket. Change them only with the owner's approval.

## Region

Singapore (PROPOSED). At the start of Phase 0 make a simple Binance call from that region. If it fails, report it and propose another region.

## Environment variables (names only; values are secrets)

`NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, `BINANCE_API_KEY`, `BINANCE_API_SECRET` (read-only), `CMC_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `DISCORD_WEBHOOK_URL` (secondary alert fallback, Q-35/OI-23), `DATABASE_URL`, `REDIS_URL`, `DASHBOARD_ADMIN_USER`, `DASHBOARD_ADMIN_PASSWORD_HASH`, `SESSION_STATE_DIR`, `SCAN_INTERVAL_MINUTES` (15), `NEWS_INTERVAL_MINUTES` (5), `APP_ENV`.

`DISCORD_WEBHOOK_URL` is a name only. The webhook endpoint value and any channel setup come from official Discord documentation at implementation time; no URL, endpoint or field is invented or stored in the repository, and the value is supplied at deployment like the other secrets. Blind-trade step alerts use the existing shared `TELEGRAM_CHANNEL_ID` — no separate channel variable.

The notifier's retry count is the named config parameter `telegram_send_retries` = 1 (NR-27, owner Q-35 / OI-23); its default lives in the single config file in `docs/04`, never inline. On a failed Telegram send the notifier retries once, then uses the Discord webhook fallback (NW-07) with a plain-English failure note; no backoff delay is invented.

## Sessions for TradingView and Coinglass

1. A small helper script runs on the owner's computer, opens a browser, and lets the owner log in by hand. The script saves the Playwright storage state to a file.
2. The owner uploads the file to the `browser` service volume through a protected admin route or the Railway CLI.
3. When a session expires, the system raises `SessionProblem` (pop-up with sound and Telegram). The owner repeats steps 1 and 2.
4. The sites may ask for extra verification when they see a server address, and their terms must be checked. Do not bypass captchas.

## Operations

- Health checks and automatic restarts for every service.
- One log line for every decision (scan id, pair, worker, reason).
- Daily PostgreSQL backup.
- Secrets only in environment variables, least privilege, dashboard behind a login. Signals are private.
- A manual pause button in the app stops new signals at once.
- Cost is usage-based. Estimate it at the end of Phase 0.
