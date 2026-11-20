# docs/02 Architecture, News Watch-Dog levels (verbatim)

| Level | Example | Action |
|---|---|---|
| 1 Watch | Normal news worth knowing | Show in the app. Note to workers. |
| 2 Warning | Bad news about one coin (hack, delisting notice, lawsuit) | Alert the owner. Block the coin's new signals. Mark its open signals. |
| 3 Danger | Serious market-wide news | Alert at once. Orchestrator tells every worker to be careful. Pause all new signals. |

- Level 3 stays until the owner clears it. Level 2 ends when the owner clears it or after 6 hours with no new related headline (PROPOSED).
- Every alert shows the headline and link. The system never presents a news level as a fact about the market.

## docs/02 Architecture, Session and access problems (verbatim)

## Session and access problems (D14)

If TradingView or Coinglass cannot be read (session expired, verification asked, page blocked):

- Web app: pop-up with a sound. Telegram: the same alert.
- The technical summary is calculated from Binance data instead (a different calculation, signals using it are marked `fallback_used`).
- Workers that need the Coinglass heatmaps (Sentiment, Liquidity) stop voting until it works.
- Fail closed.

## docs/02 Architecture, Web app (verbatim)

## Web app

Pages: Live signals, Signal detail (proof per vote), News alerts and caution level, Open signals (Loss Guard), Performance (Validator), Settings and health (key status, sessions, manual pause). Login required. Real-time updates by server-sent events (SSE; chosen under Q-21). Pop-up with sound for session problems and for Level 3 alerts (the Level 3 pop-up is APPROVED under Q-24, behind a named configurable flag).

## docs/02 Architecture, Telegram (verbatim)

## Telegram

Messages: new signal, DCA result, news alert, withdrawn signal, session expired, system error. The bot must be an admin of the channel. The bot token and channel id are secrets.

## docs/07 Deployment, environment variables names only (verbatim)

`NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, `BINANCE_API_KEY`, `BINANCE_API_SECRET` (read-only), `CMC_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `DATABASE_URL`, `REDIS_URL`, `DASHBOARD_ADMIN_USER`, `DASHBOARD_ADMIN_PASSWORD_HASH`, `SESSION_STATE_DIR`, `SCAN_INTERVAL_MINUTES` (15), `NEWS_INTERVAL_MINUTES` (5), `APP_ENV`.

## docs/07 Deployment, sessions for TradingView and Coinglass (verbatim)

## Sessions for TradingView and Coinglass

1. A small helper script runs on the owner's computer, opens a browser, and lets the owner log in by hand. The script saves the Playwright storage state to a file.
2. The owner uploads the file to the `browser` service volume through a protected admin route or the Railway CLI.
3. When a session expires, the system raises `SessionProblem` (pop-up with sound and Telegram). The owner repeats steps 1 and 2.
4. The sites may ask for extra verification when they see a server address, and their terms must be checked. Do not bypass captchas.

## docs/09 Acceptance tests AT-10 (verbatim)

| AT-10 | Given a Level 3 alert, then all new signals are paused and the owner is alerted in the app and in Telegram until the owner clears it. |

## docs/09 Acceptance tests AT-12 (verbatim)

| AT-12 | Given TradingView returns a login wall, then a `SessionProblem` event shows a pop-up with a sound and sends a Telegram alert, and the dependent workers stop voting. |

## Owner decision Q-35 / OI-23 (2026-11-20, not study-book text)

- Blind-trade step alerts: one alert per step actually touched, checked at the 15-minute UTC candle
  close (BT-05, reconciles Q-34/BT-04), sent to the existing shared `TELEGRAM_CHANNEL_ID`. No
  continuous "every moment" alert.
- Delivery failure: retry once (`telegram_send_retries` = 1, NR-27; no invented backoff), then send
  through a Discord webhook as a secondary fallback (NW-07). The Discord message states in plain
  English that Telegram delivery failed and that is why it appears there. Endpoint from official
  Discord docs at implementation; only the env-var name `DISCORD_WEBHOOK_URL` (docs/07) is added.
