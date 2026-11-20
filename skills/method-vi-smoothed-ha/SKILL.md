---
name: method-vi-smoothed-ha
description: "Spot scalp buy vote from the VI / Smoothed Heiken Ashi method (study book 5.4 Method 3). Use when a scalp signal needs a vote for a coin that passed coin hunting: 1D and 1H trend up, RSI crossing up through 55, VI green or transparent-after-red with a transparent candle between red and green in the last six candles, and positive 30-minute momentum. Do not use for futures, do not use to place an order, and do not use when the RSI cross, VI colour or momentum cannot be read from TradingView - fail closed with verdict none."
---

# Method: VI / Smoothed Heiken Ashi (spot scalp voter)

## Source and status
- Study book 5.4 Method 3, verbatim in `references/book-5-4-method-3.md`; VI indicator definition in study book 3.2, verbatim in `references/book-3-2.md`.
- Status: VI-01 APPROVED (owner supplied the Smoothed Heiken Ashi code, defaults 10 and 10); VI-03 and VI-04 COURSE; VI-02 PROPOSED - implement only as the named configurable parameter `vi_transparent_body_ratio` with default 0.10, and flag it for owner review. Do not hard-code 0.10 in worker logic.
- APPROVED numeric rules NR-01, NR-04, NR-14, NR-16, NR-21 (Q-01 groups 1, 2a, 3, 4).
- Caution C-12: Heikin Ashi open/close are not real traded prices. Take entries and targets from the normal price chart, never from VI candles.

## Data required
- Closed candles only, UTC, one shared `as_of` candle-close time (NR-01).
- TradingView 1D and 1H trend (NR-04), the RSI reading at 45-50 and its cross through 55, the VI candle states (RED, GREEN, TRANSPARENT) and the 30m RSI.
- TRANSPARENT means body_ratio below the configured threshold; body_ratio = absolute(c2 - o2) / (h2 - l2), or 0 when h2 equals l2 (NR-14, docs/05).
- 1H and 4H price-action readings for E2 and E3 (NR-09, NR-06).
- Recorded raw readings with each vote for replay.
- OPEN — not implemented (Q-10 / OI-16, Phase 0 feasibility pending): how the TradingView RSI and VI states are extracted. TradingView is the analytical source of truth. Do not build an independent VI engine, do not substitute an independently calculated value and do not invent a colour or state.

## Steps
1. Confirm coin hunting and news gates passed; otherwise stop with verdict `none`. Use closed candles at one shared `as_of` time. [CF-01, CF-02, NR-01]
2. Confirm the trend is up on both 1D and 1H (higher highs and higher lows). If either is not up, give no vote. [VI-04, NR-04]
3. Read the RSI. It was at 45 or 50, a line is marked at 55, and the RSI has crossed up through 55. Use the reading shown by TradingView; do not calculate a replacement. [VI-03, NR-21]
4. At that cross candle confirm the VI state is GREEN, or TRANSPARENT with the previous candle RED. [VI-03, NR-14, NR-21]
5. Confirm a TRANSPARENT candle exists between a RED and a GREEN candle within the last 6 candles. TRANSPARENT uses body_ratio below the configured `vi_transparent_body_ratio` parameter (default 0.10, PROPOSED). [VI-02, VI-03, NR-14, NR-21]
6. Confirm positive momentum: the latest closed 30m RSI is strictly greater than the RSI on the chart used in steps 3 to 5. Equal is false. [VI-04, docs/05 "Momentum"]
7. If all checks pass, set the entry to the close of the signal candle on the normal price chart and the size to 30 percent. Never take the entry from a VI candle. [NR-16, PR-05, C-12]
8. Add E2 as 1H price action at a support below, and E3 as 4H price action, using the basic-price-action definition. [NR-09, NR-06]
9. Re-check every key number immediately before release. If the RSI cross or VI colour changed, drop the vote. [CF-06, CF-08]

## Output
- A `vote.schema.json` object: `market: spot`, `style: scalp`, `direction: long`, `verdict: buy` only when every required condition is true, otherwise `none`.
- `entry.price` = close of the signal candle on the normal price chart; `entry.rule` cites NR-16.
- `watch_levels`: E2 = 1H support price and E3 = 4H support price, each with its price-action checks. [NR-09]
- `conditions`: one per check with `name`, `rule_id`, `required`, `actual`, `passed` and `data_time`. No partial credit: a `buy` verdict requires every condition `passed: true`.
- `evidence`: RSI values and VI candle states around the cross, plus the 6-candle window, for replay. `rule_ids`: VI-01 to VI-04, NR-04, NR-14, NR-16, NR-21. `reasoning`: short, plain English.
- `invalidation`: not specified by the book for spot scalp. Do not invent a stop.

## Safety
- Signals only. Never place an order, use a wallet or withdraw. [SY-01, AT-31]
- Binance keys are read-only; no secret, key, cookie or token in files or logs. [SY-02, AT-30]
- Fail closed on missing, stale or unreadable data, a timed-out worker or no valid LLM model. [SY-03, AT-12, AT-29]
- Never relax the VI sequence or the RSI cross; one failed condition means no vote. [CF-06, AT-06]
- TradingView is the source of truth; never silently substitute an independent indicator value or invent a VI state. [Q-10, C-13, C-14]
- At most 6 Playwright page loads per minute (rule SY-11, test AT-34). On captcha or any hurdle raise SessionProblem, stop, alarm the owner, never bypass. [Q-08 part 2, SY-11]
- Every signal carries the disclaimer and no promise of profit. [SY-07, AT-31]

## Schemas
- `schemas/vote.schema.json` (worker output).
- `schemas/worker_task.schema.json` (task and `as_of` input).
- `schemas/signal.schema.json` (downstream; three take profits per entry). [PR-08]

## OPEN items
- Q-10 / OI-16 - TradingView extraction method and the 10/10 VI state reading: OPEN — not implemented, Phase 0 feasibility pending.
- VI-02 - transparent-candle body_ratio threshold is PROPOSED (default 0.10): implement as a named configurable parameter and flag for owner review.
- No OI id yet - the book does not name the timeframe for the RSI cross and VI reading. Do not assume one; record the timeframe actually read and ask the owner.
- No OI id yet - spot invalidation/stop: not specified by the book; no stop is emitted.
