# Phase 0 draft discovery report

**Status: DRAFT.** Sources were not visited in this pass. Where an address or field is not stated in
the repo documents, the config value is `null` with status OPEN and the code fails closed. No URL,
endpoint, field, region result or rate-limit number has been invented.

| Item | Known from repo documents | Verification status / next step |
|---|---|---|
| Binance public paths | `GET /api/v3/exchangeInfo`, `/api/v3/klines`, `/api/v3/ticker/24hr`; futures `/fapi/v1/exchangeInfo`, `/fapi/v1/klines` (`docs/06`) | Paths are in config. Official address (`binance_spot_rest_base_url`) is null — record it from official documentation during discovery. |
| Binance klines field order | Configured from the documented response shape (`binance_klines_field_order`) | Parsed from recorded fixture in `tests/test_binance.py`; no live call. |
| CMC plan fields | Needed: rank, circulating supply, total supply, max supply; follower (star) count may need the public page (`docs/06`) | `cmc_api_base_url` and `cmc_listings_path` are null until the owner's API plan is checked from official docs. `tests/test_cmc.py` parses a recorded fixture and fails closed on a missing field. |
| Binance Monitoring Tag / delisting source | Official Binance Markets Overview → Monitoring section and Support Center → Announcements → Delisting, read by Playwright within ≤6 loads/min (GA-08, `docs/06`) | Config keys `gains_monitoring_tag_source`, `gains_delisting_source` are null. Official addresses to be recorded during discovery; source layer must stay modular. |
| Futures liquidation source | Official Binance maintenance-margin tier data; read method `playwright` (default) or `binance_readonly_api` (FU-10, `docs/06`) | `futures_liquidation_source` is null. No formula, tier table or address invented. CoinGlass heatmap is separate market-wide context (NR-13); CMC has no liquidation field. |
| TradingView read method | Owner's logged-in session stored as Playwright storage state; capture the page's own network responses first, screenshots last (`docs/06`) | Not visited, no session available. See `specs/phase-0/feasibility_report.md`. |
| Coinglass read method | RSI heatmap and liquidation heatmap pages named in `docs/06`; "darker area" and amounts (NR-13) need a reading decision | Not visited. If the heatmap exists only as an image, use a vision model chosen by the self-test and version the reading method. |
| Binance region (Singapore) | Singapore first (D20, PROPOSED); report failure and propose another region (`docs/07`) | Not run from Railway. Runtime gate OI-19 / Q-19, task `specs/phase-4/tasks.md` A4. No result invented. |
| NVIDIA rate limit | OpenAI-style `GET /v1/models`; free limit reported ~30–40 req/min but that is a report, not the owner's value (`docs/06`) | `rate_limit_header_names` / `rate_limit_body_paths` empty until the official header or counter is confirmed. Self-test stores only a measured value with timestamp; no key is stored. Runtime gate OI-18 / Q-20, task B5. |

## Fail-closed rule for this report

An unchecked source is not safe. Until a value is recorded from official documentation or measured
with the owner's account, the relevant code refuses to use it (`Config.require` → `NotConfigured`,
and `no valid model → no signal`). This is deliberate: the planning rules forbid inventing an
address, field, region result or threshold to fill a gap.
