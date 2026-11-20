---
name: method-gains
description: "Spot scalp buy vote from the Binance gains method (study book 5.4 Method 5). Use when a scalp signal needs a vote for a coin that passed coin hunting: top 7 Binance spot USDT gainer, listed against USDT/FDUSD/USDC, 24h pump between 10 and 40 percent, at least 8 months old, no monitoring tag and not about to be delisted, plus basic price action. Do not use for swing trades or futures, do not use to place an order, and do not use when a Binance reading is missing, stale or unreadable - fail closed with verdict none."
---

# Method: Gains on Binance (spot scalp voter)

## Source and status
- Study book 5.4 Method 5, verbatim in `references/book-5-4-method-5.md`.
- Status: GA-01 APPROVED (owner / book 5.4 Method 5); GA-07 COURSE + PROPOSED (1H timeframe, Q-14 part 1, 2026-11-19); GA-08 APPROVED (owner, Q-14 part 2 / OI-06 part 2, 2026-11-19) with test AT-36. NR-19 APPROVED as drafted (Q-01 group 5), including the three-pair rule (Q-14 part 3, status corrected). Caution 14: a coin that rose 10-40 percent can reverse; these checks do not cap that risk.
- RESOLVED (Q-14 part 1, 2026-11-19): GA-07 "basic price action" uses the **1H** timeframe, held as a named configurable PROPOSED parameter `gains_price_action_timeframe` = `1h`, flagged for owner review.
- RESOLVED (Q-14 part 2 / OI-06 part 2, 2026-11-19): GA-08 is the owner-approved source for the Binance monitoring tag and delisting announcements — official Binance pages read with Playwright. Do not invent a source, URL or endpoint, and never treat a missing, stale or ambiguous reading as safe.

## Data required
- Closed candles only, UTC, one shared `as_of` candle-close time (NR-01).
- Binance spot USDT 24h gainers list: rank in the top 7 and the 24h change (NR-19).
- Binance symbol search using the base asset name only, to confirm the three pairs (NR-19).
- First trading date to establish age in months (NR-19).
- Monitoring-tag status from Binance's official Markets Overview / Monitoring section, and delisting announcements from Binance's official Support Center → Announcements → Delisting section, both read with Playwright under GA-08. Check the base asset, not only the trading pair. Config keys (single config file, no hard-coded address): `gains_monitoring_tag_source`, `gains_delisting_source`, `gains_source_cache_scope` = `scan`. [NR-19, GA-08, AT-36]
- Basic price action at the level on the 1H timeframe (NR-09, GA-07; PROPOSED parameter `gains_price_action_timeframe` = `1h`).
- Recorded raw readings with each vote for replay.
- OPEN — not implemented (Q-10 / OI-16, Phase 0 feasibility pending): how Binance page values are extracted. Read displayed values; do not substitute an invented field.

## Steps
1. Confirm coin hunting and news gates passed; otherwise stop with verdict `none`. Use closed candles at one shared `as_of` time. [CF-01, CF-02, NR-01]
2. Confirm the coin is in the top 7 gainers of the Binance spot USDT list. [GA-01, NR-19]
3. Search the base asset name only (for example SOL, not SOLUSDT) and confirm the three pairs: USDT, FDUSD and USDC. [GA-01, NR-19]
4. Confirm the 24h change is between 10 and 40 percent inclusive. [GA-01, NR-19]
5. Confirm the coin is at least 8 months old from its first trading date; never treat a newly listed coin as valid. [GA-01, NR-19]
6. Read Binance's official Markets Overview / Monitoring section with Playwright and check that the **base asset** has no active Monitoring Tag. An active tag on the asset disqualifies the coin even if no single pair is tagged. If the page is missing, stale, unreadable or the match is ambiguous, mark this condition UNVERIFIED (`passed: false`) and do not emit a `buy` verdict. Capture the source, timestamp and asset checked as evidence. [GA-08, GA-01, NR-19, SY-11, AT-36]
7. Read Binance's official Support Center → Announcements → Delisting section with Playwright and check that the asset or one of its pairs has no announced upcoming delisting. Distinguish a token delisting (disqualifies the asset) from removal of a single trading pair (disqualifies only that pair). A confirmed relevant delisting disqualifies the coin. If the page is missing, stale, unreadable or the match is ambiguous, mark UNVERIFIED and do not emit a `buy` verdict. Capture the source, timestamp, asset/pair and announcement details as evidence. [GA-08, GA-01, NR-19, SY-11, AT-36]
8. Use a modular source-access layer so a verified official API can replace or supplement the page reads later. Cache results within one scan only, keyed by the shared `as_of`; never reuse a cache across scans and never treat a cached value as current outside its scan. Total Playwright page loads stay within ≤6 per minute; on any login wall, captcha or hurdle raise `SessionProblem`, alarm the owner and fail closed — never bypass. [GA-08, SY-11, AT-34]
9. Check basic price action at the level on `gains_price_action_timeframe` (1H, PROPOSED — Q-14 part 1). [GA-07, NR-09]
10. If every check passes, set the entry to the close of the confirming candle and the size to 30 percent. [NR-16, PR-05]
11. Add E2 as 1H price action and E3 as 4H price action, using the basic-price-action definition. [NR-09]
12. Re-check every key number immediately before release. If a reading changed or went stale, drop the vote. [CF-06, CF-08]

## Output
- A `vote.schema.json` object: `market: spot`, `style: scalp`, `direction: long`. With conditions 6 or 7 UNVERIFIED (missing, stale, unreadable or ambiguous source), do not emit `verdict: buy`; report verdict `none` with a plain-English reason naming the unverified condition (GA-08 / AT-36). An active Monitoring Tag or a confirmed relevant delisting likewise gives `none`. Condition 9 (GA-07 on 1H) is implemented as a PROPOSED parameter. [CF-06, GA-01, GA-07, GA-08, NR-19, Q-14, AT-36]
- `entry.price` = close of the confirming candle when every condition passes; `entry.rule` cites NR-16.
- `watch_levels`: E2 from 1H price action and E3 from 4H price action. [NR-09]
- `conditions`: one per check with `name`, `rule_id`, `required`, `actual`, `passed` and `data_time`. An UNVERIFIED monitoring-tag or delisting check stays `passed: false` with the reason recorded; no partial credit. [GA-08, AT-36]
- `evidence`: the gainers list capture, pair list, first trading date, price-action readings, and the GA-08 page captures with source, timestamp, asset/pair and announcement details for replay. `rule_ids`: GA-01, GA-07, GA-08, NR-19, NR-09, NR-16. `reasoning`: short, plain English.
- `invalidation`: not specified by the book for spot scalp. Do not invent a stop.

## Safety
- Signals only. Never place an order, use a wallet or withdraw. [SY-01, AT-31]
- Binance keys are read-only; no secret, key, cookie or token in files or logs. [SY-02, AT-30]
- Fail closed on missing, stale or unreadable data, a timed-out worker or no valid LLM model. For GA-08, an unreadable, stale or ambiguous Monitoring Tag or delisting source is UNVERIFIED with no buy vote — never read missing information as safe. [SY-03, AT-12, AT-29, GA-08, AT-36]
- Never relax a numeric filter or mark an unverified condition as passed. [CF-06, AT-06]
- TradingView/Binance displayed values are the source of truth; never invent a tag or announcement, URL or endpoint. [Q-10, GA-08]
- At most 6 Playwright page loads per minute (rule SY-11, test AT-34). On captcha or any hurdle raise SessionProblem, stop, alarm the owner, never bypass. [Q-08 part 2, SY-11]
- Every signal carries the disclaimer and no promise of profit. [SY-07, AT-31]

## Schemas
- `schemas/vote.schema.json` (worker output).
- `schemas/worker_task.schema.json` (task and `as_of` input).
- `schemas/signal.schema.json` (downstream; three take profits per entry). [PR-08]

## OPEN items
- RESOLVED (Q-14 part 1): GA-07 timeframe = 1H, implemented as PROPOSED parameter `gains_price_action_timeframe` = `1h`, flagged for review.
- RESOLVED (Q-14 part 3): three-pair rule confirmed from NR-19 approval; status corrected.
- RESOLVED (Q-14 part 2 / OI-06 part 2): GA-08 — official Binance pages via Playwright, with AT-36, config keys and fail-closed UNVERIFIED handling. A verified official API may replace the page reads later; no source URL is invented here.
- Q-10 / OI-16 - Binance value extraction method: OPEN — not implemented, Phase 0 feasibility pending.
- No OI id yet - spot invalidation/stop: not specified by the book; no stop is emitted.
