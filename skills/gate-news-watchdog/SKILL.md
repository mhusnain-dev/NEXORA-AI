---
name: gate-news-watchdog
description: Continuously watch TradingView crypto news pages with Playwright, classify each new headline against schemas/news_alert.schema.json into Level 1 Watch, Level 2 Warning or Level 3 Danger, merge duplicates, and publish alerts to the app and Telegram. Use for continuous news monitoring and to set the news gate for the orchestrator. Do not use to trade on a headline, to decide a coin's indicator state, or to clear a Level 3 alert yourself; only the owner clears Level 3, and the system never states a level as a fact about the market.
---

# Gate: News Watch-Dog

## Source and status
- Source: `docs/02_architecture.md`, "News Watch-Dog (D15)", copied verbatim in `references/docs-02-news-watchdog.md`. Also `docs/03` section B, `docs/06` (TradingView through Playwright), and `schemas/news_alert.schema.json`.
- Status: NW-01, NW-02, NW-04, NW-05 and NW-06 (Level 3 pop-up, Q-24) are APPROVED. NW-03 is APPROVED (Level 3 stays until cleared); the clear rule is PROPOSED. NR-26 (Level 2 timeout of 6 hours) is APPROVED as drafted (Q-01 group 4; status corrected under Q-25). Fail-closed SY-03 is a non-negotiable safety rule in AGENTS.md and the constitution (docs/11 still labels it PROPOSED).
- Named parameters with APPROVED defaults (not inline numbers): `NEWS_INTERVAL_MINUTES` = 5 (`docs/02`, `docs/07`, Q-26) and `level2_news_timeout_hours` = 6 (`docs/02`, NR-26, Q-25). [NW-01, NR-26]
- No OPEN items. Both defaults live in the shared configuration file, never inline in code (`docs/04` rule 2). Page-reading follows the `docs/06` discovery task: read the page's own network data first, screenshots only as a last choice (owner answer to Q-08 part 1). No indicator value is read by this gate.

## Data required
- The owner's logged-in TradingView session stored as Playwright storage state in a private volume. Never handle a password and never automate the login (`docs/06`).
- TradingView crypto news pages: Markets, News, Crypto and top providers (`docs/02`, `docs/06`).
- Playwright page loads limited to at most 6 per minute in total (rule SY-11, APPROVED — Q-27, `docs/06`, test AT-34). No parallel flooding.
- An NVIDIA model chosen by `llm-model-selftest` to classify headlines. If no valid model is available, publish no new alert (fail closed).
- `schemas/news_alert.schema.json` for the classification output.
- UTC time for `detected_at`, `published_at` and `cleared_at`.

## Steps
1. Run continuously. Open the TradingView crypto news pages with Playwright every `NEWS_INTERVAL_MINUTES` (default 5, APPROVED — Q-26); stay within the 6 page-loads-per-minute throttle (APPROVED — Q-27, rule SY-11, test AT-34). [NW-01, SY-11]
2. On any login wall, verification request, captcha or block: raise a `SessionProblem` event (pop-up with sound in the app and a Telegram alert), stop using the site, and fail closed. Never bypass the hurdle. [NW-05, SY-03]
3. Read only the headlines that are new since the last successful check. For each, capture the headline text, the provider, the link (URL) and, when shown, the publication time and the coins named. [NW-01]
4. Merge duplicates before classifying: a headline already stored with the same headline or link is not classified again and creates no second alert. [NW-01]
5. Classify each new headline with the AI into a `news_alert.schema.json` object: set `scope` (`coin` or `market`), `category`, `level` (1 Watch, 2 Warning, 3 Danger), `reason`, `confidence` and `status: open`. Keep the headline and the link in the alert. [NW-01]
6. Level 1 (Watch): show in the app and note to the workers. This is information only. [NW-01]
7. Level 2 (Warning): alert the owner in the app and in Telegram; block new signals for the named coin only and mark that coin's open signals. Other coins are unaffected. [NW-02, NW-04]
8. Level 3 (Danger): alert at once in the app and in Telegram; tell every worker through the orchestrator to be careful and pause all new signals. Level 3 stays until the owner clears it; the system never clears Level 3 by itself. [NW-03, NW-04]
9. Clear a Level 2 alert only when the owner clears it, or after `level2_news_timeout_hours` (default 6, APPROVED — NR-26/Q-25) with no new related headline; set `status: cleared`, `cleared_by` (`user` or `timeout`) and `cleared_at`. [NW-02, NR-26]
10. Never present a level as a fact about the market. Every alert shows the headline and the link and states that the level is the system's classification, not market confirmation. [NW-01]
11. Fail closed: if the pages cannot be read, a headline cannot be captured, or no valid model is available, raise the appropriate event and publish no new classification. Do not guess a level. [NW-05, SY-03]

## Output
- One `news_alert.schema.json` object per new, non-duplicate headline, with all required fields populated and including `headline` and `url`.
- The news gate state for the orchestrator: the active Level 2 coin list and whether Level 3 is active (Gate 2, CF-02).
- A `SessionProblem` event instead of news data when the site cannot be read.

## Safety
- Signals only. Do not trade on a headline and do not create a Vote or a signal. [SY-01]
- Never bypass a captcha or verification; alarm the owner and fail closed. [NW-05, SY-03]
- Never clear Level 3 yourself; only the owner can. [NW-03]
- Never print, log or store the Telegram token, channel id or the TradingView storage-state cookie file; keep them in environment variables or private storage only.
- A level is a classification, not a statement of market fact. Show the source headline and link with every alert. [NW-01]

## Schemas
- Input classification and output alert: `schemas/news_alert.schema.json`. On creation use `status: open`; fill `alert_id`, `detected_at`, `headline`, `provider`, `url`, `scope`, `category`, `level`, `reason`, `confidence` and `status`.
- This gate does not write `schemas/vote.schema.json` or `schemas/signal.schema.json`.
