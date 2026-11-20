# 06. Data sources and tools

Read each provider's official documentation before coding. Current limits, fields and endpoints must come from the official docs, not from memory. Where this file says "discovery task", the coding agent must inspect the real service first and report what it found before building on it.

## Binance (D04)

- Public market data (no key): spot `GET /api/v3/exchangeInfo`, `GET /api/v3/klines`, `GET /api/v3/ticker/24hr`; futures `GET /fapi/v1/exchangeInfo`, `GET /fapi/v1/klines`. Use websocket streams only if the REST budget is too tight.
- Account reads (read-only key): balances, open orders, trades, used only by the Loss Guard to see the owner's real fills. The key must have no trading and no withdrawal permission and be restricted by IP.
- Respect request weights. Cache exchange info and static data.
- Region: test a simple call from the Railway region at the start of Phase 0 (D20). Report failures.
- Monitoring Tag and delisting source for `method-gains` — RESOLVED (Q-14 part 2 / OI-06 part 2, GA-08, AT-36). Read the official Binance **Markets Overview / Monitoring section** to check whether the **base asset** carries an active Monitoring Tag, and the official Binance **Support Center → Announcements → Delisting** section for an announced delisting of the asset or one of its pairs (a token delisting is distinct from removal of a single trading pair). Access both through Playwright within the global ≤6 page loads/minute limit (SY-11). The source-access layer must be modular so a verified official API can replace or supplement it later; no URL or endpoint is invented here — the exact official addresses are recorded in config from official documentation during discovery, never hard-coded. Config keys in the single config file: `gains_monitoring_tag_source`, `gains_delisting_source` (named official sources, addresses from official docs) and `gains_source_cache_scope` = `scan` (cache within one scan keyed by the shared `as_of`; never reuse across scans — no invented time-to-live). Fail closed with UNVERIFIED and no buy vote when a reading is missing, stale or ambiguous; never treat absent information as safe. [GA-08, NR-19, SY-11, AT-36]
- Exact futures liquidation source for `support-risk-sizing` — RESOLVED (Q-17 part 3 / OI-14 part 3, FU-10, AT-38; owner clarified the sources 2026-11-19). Read official Binance **maintenance-margin tier data** (per-symbol notional brackets and rates) to compute an exact liquidation price. Two alternative read methods live **inside FU-10**: (a) **Playwright / official docs** (default) and (b) the **read-only Binance API key** (`BINANCE_API_KEY` / `BINANCE_API_SECRET`, named in `docs/07`; no trading or withdrawal permission, restricted by IP). Both methods capture the same evidence (source, read method, timestamp, symbol, tier data) and obey the same fail-closed rule. The source layer must be modular; no formula, tier table, URL, endpoint or data field is invented here — the exact official address and fields are recorded in config from official documentation during discovery, never hard-coded, and no secret is logged or stored in the repo. Config keys in the single config file: `futures_liquidation_source` (named official source, address from official docs), `futures_liquidation_read_method` (default `playwright`; alternative `binance_readonly_api`) and `futures_liquidation_cache_scope` = `scan` (cache within one scan keyed by `as_of`; never reuse across scans). Playwright reads respect SY-11 (≤6 page loads/min); the API read uses the already-approved read-only key from D04. When the reading is missing, stale, unreadable or ambiguous, the exact price is UNVERIFIED and not shown; the signal falls back to the PROPOSED 2x-stop estimate (FU-04) with a flag and can still be released — no threshold is relaxed. A session hurdle raises `SessionProblem` and triggers the same flagged fallback. The **CoinGlass liquidation heatmap is a separate market-wide input under NR-13**, not a source for the exact position price; **CoinMarketCap has no documented liquidation field and stays out of liquidation** (owner clarification). [FU-10, FU-04, NR-13, SY-11, AT-38]

## CoinMarketCap (D04)

- API key. Needed fields: rank, circulating supply, total supply, max supply.
- Discovery task: which of these fields the owner's plan returns. The follower (star) count and the Fear & Greed Index may not be in the API plan. If not, read the public page with Playwright (Fear & Greed page given in the study book, section 3.5).
- Cache slow fields and refresh daily.

## TradingView through Playwright (D05)

- Uses the owner's logged-in session stored as Playwright storage state (cookie file) in a private volume. The agent never handles passwords and never automates the login.
- Uses: (1) crypto news pages (Markets, News, Crypto, top providers); (2) the technical rating (Summary gauge) for a symbol on 1H, 4H and 1D, read from the chart page.
- Throttle: at most 6 page loads per minute in total (APPROVED, Q-27; traceability rule SY-11, test AT-34). No parallel flooding.
- On a login wall, a verification request or a block: raise `SessionProblem` (pop-up with sound in the app and a Telegram alert), stop using the site and fail closed.
- Do not try to bypass captchas or verification.
- Fallback for the rating: calculate it from Binance data (different calculation, mark `fallback_used`).
- Discovery task: capture the page's own network responses first and read data from them when possible. Use screenshots only as the last choice.

## Coinglass through Playwright (D05)

- Same session rules as TradingView.
- Pages: RSI heatmap (coinglass.com/pro/i/RsiHeatMap) set to 1H; liquidation heatmap (coinglass.com/pro/futures/LiquidationHeatMap).
- Discovery task: decide how to read "darker area" and the amounts (NR-13). First capture the page's network responses. If the heatmap exists only as an image, use a vision-capable model chosen by the model self-test and version the reading method.
- If the pages cannot be read, the workers that need them stop voting (Sentiment, Liquidity).

## NVIDIA NIM (D03)

- OpenAI-style API. Base URL and key from environment variables. Listing endpoint: `GET /v1/models`.
- Run the model self-test (`llm-model-selftest`). Record which models answer, which support tool calling and image input, and the real rate limit.
- Reported free limits differ (about 30 to 40 requests per minute). Read the owner's account value.

## Telegram

- Bot API `sendMessage` to the channel. The bot must be an admin of the channel. Token and channel id are secrets. The channel invite link is not a credential for posting and must not be stored in the repository.
- Blind-trade step alerts use the existing shared `TELEGRAM_CHANNEL_ID` (Q-35 / OI-23, BT-05): one alert per step touched at the 15-minute UTC candle close, no continuous "every moment" message. [BT-05, BT-04, NR-01]
- Delivery failure (Q-35 / OI-23, NW-07, NR-27): retry once (`telegram_send_retries` = 1, no invented backoff), then send through a **Discord webhook** as a secondary fallback. The Discord message states in plain English that Telegram delivery failed and that is why it appears there. The webhook endpoint comes from official Discord documentation at implementation time — no URL, endpoint or data field is invented or stored; the only new field is the env-var name `DISCORD_WEBHOOK_URL` in `docs/07` (value at deployment). The six notifier event types and the disclaimer are unchanged. [NW-07, NR-27, SY-01, AT-44]

## Time and data hygiene

- UTC everywhere. Check the server clock.
- Closed candles only. Store raw data used for each vote so any signal can be re-checked later.
- Never log keys, cookies or session files.
