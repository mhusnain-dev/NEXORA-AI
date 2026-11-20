# docs/02 Architecture — LLM use (D03) (verbatim)

## LLM use (D03)

- OpenAI-style client, base URL and key from environment variables.
- Model self-test at first start and then daily: list the models the key can use, test each candidate for plain chat, tool calling and image input, and store the result. Choose models per role from the result. Use a vision model only if the heatmaps cannot be read from page data.
- The free rate limit is reported as about 30 to 40 requests per minute and differs by source. Read the real limit from the owner's account. Queue calls, cache, batch headlines, use the AI for finalist coins only.
- If a model fails, try the next. If none works, release no signals.

# docs/06 Data sources and tools — NVIDIA NIM (D03) (verbatim)

## NVIDIA NIM (D03)

- OpenAI-style API. Base URL and key from environment variables. Listing endpoint: `GET /v1/models`.
- Run the model self-test (`llm-model-selftest`). Record which models answer, which support tool calling and image input, and the real rate limit.
- Reported free limits differ (about 30 to 40 requests per minute). Read the owner's account value.

# docs/07 Deployment — Environment variables (verbatim)

## Environment variables (names only; values are secrets)

`NVIDIA_API_KEY`, `NVIDIA_BASE_URL`, `BINANCE_API_KEY`, `BINANCE_API_SECRET` (read-only), `CMC_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `DATABASE_URL`, `REDIS_URL`, `DASHBOARD_ADMIN_USER`, `DASHBOARD_ADMIN_PASSWORD_HASH`, `SESSION_STATE_DIR`, `SCAN_INTERVAL_MINUTES` (15), `NEWS_INTERVAL_MINUTES` (5), `APP_ENV`.

# docs/11 Traceability matrix — SY-10 (verbatim)

| SY-10 | LLM model self-test | Assistant | PROPOSED | llm-model-selftest | AT-29 |

# docs/09 Acceptance tests — AT-29 (verbatim)

| AT-29 | Given no valid LLM model, then no signal is released. |
