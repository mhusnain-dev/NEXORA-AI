---
name: method-sentiment
description: "Spot scalp buy vote from the sentiment method (study book 5.4 Method 4). Use when a scalp signal needs a vote for a coin that passed coin hunting: Coinglass 1H RSI heatmap at or below 25, TradingView technical Summary reading Strong Sell on 1H and 4H, two support lines including the liquidation-heatmap price, a still-Strong-Sell 1H recheck, and mandatory basic price action. Do not use for swing trades or futures, do not use to place an order, and do not use when TradingView or Coinglass cannot be read - fail closed with a SessionProblem and no vote."
---

# Method: Sentiment (spot scalp voter)

## Source and status
- Study book 5.4 Method 4, verbatim in `references/book-5-4-method-4.md`; heatmap, Technicals and liquidity definitions in study book 3.5, verbatim in `references/book-3-5.md`.
- Status: COURSE for SE-01 to SE-05. "Strong Sell" is the TradingView technical rating, not a supply zone (conflict C-05).
- APPROVED numeric rules NR-01, NR-09, NR-13, NR-16 (Q-01 groups 2a, 2b, 4).
- RESOLVED (Q-13 part 1, 2026-11-19): the entry reference is the **first support line** — the horizontal line drawn below current price. Entry = that line's high + 1 point (0.1%), per NR-16. The liquidation-heatmap line stays evidence only.
- RESOLVED (Q-13 part 2, 2026-11-19): skip the book's "massive selling panic" variant — it has no numeric definition and is not implemented.
- OPEN — not implemented (Q-10, conflicts C-13/C-14): the Binance-based fallback technical rating in docs/03 would replace a TradingView reading. TradingView is the source of truth; do not substitute a calculated rating. Raise SessionProblem and fail closed instead until the owner decides.

## Data required
- Closed candles only, UTC, one shared `as_of` candle-close time (NR-01).
- Coinglass RSI heatmap on 1H: value at or below 25 (NR-13).
- TradingView Technicals Summary ratings on 1H and 4H; 1D Buy is preferred, not required (SE-02).
- TradingView support line below price; Coinglass liquidation heatmap yellowish line on or closest to the current price (NR-13).
- Basic price action at the level (NR-09).
- Recorded raw readings and page captures with each vote for replay.
- OPEN — not implemented (Q-10 / OI-16, Phase 0 feasibility pending): how TradingView and Coinglass values are extracted. Take the page's displayed values; do not invent a rating, level or extraction method.

## Steps
1. Confirm coin hunting and news gates passed; otherwise stop with verdict `none`. Use closed candles at one shared `as_of` time. [CF-01, CF-02, NR-01]
2. Read the Coinglass RSI heatmap on 1H. Require RSI at or below 25. If it cannot be read, stop and raise SessionProblem. [SE-01, NR-13]
3. Read the TradingView Technicals Summary on 1H and 4H. Both must read Strong Sell; a 1D Buy is preferred but not required. Treat this as the technical rating, not a supply zone. [SE-02, C-05]
4. Draw a horizontal support line below the current price and a second horizontal support line at the yellowish liquidation-heatmap price closest to the current price. Record both prices. [SE-03, NR-13]
5. Re-check the 1H Summary: it must still read Strong Sell. [SE-04]
6. Confirm basic price action at the level. If it is absent, give no vote. [SE-05, NR-09]
7. Entry rule: buy 1 point (0.1 percent) above the **first** support line (the horizontal line drawn below current price, not the liquidation-heatmap line). Set `entry.price` and allow `verdict: buy` when every other condition passes. [SE-04, NR-16, Q-13]
8. Add E2 as 4H price action and E3 as 1D price action, using the basic-price-action definition. [NR-09]
9. Re-check every key number immediately before release. If the 1H rating or heatmap value changed, drop the vote. [CF-06, CF-08]
10. Do not add a "massive selling panic" buy rule. RESOLVED (Q-13 part 2): the owner chose to skip it; no numeric definition exists. [SE-05, Q-13]

## Output
- A `vote.schema.json` object: `market: spot`, `style: scalp`, `direction: long`. With all conditions passing, emit `verdict: buy` and `entry.price` = first support line high + 0.1%. [NR-16, SE-04, Q-13]
- `watch_levels`: the first support line is the entry reference; the liquidation-heatmap line is kept as evidence only and is never promoted to the entry.
- `conditions`: one per check with `name`, `rule_id`, `required`, `actual`, `passed` and `data_time`. No partial credit.
- `evidence`: heatmap values, Summary ratings and both line prices for replay. `rule_ids`: SE-01 to SE-05 and every NR ID used. `reasoning`: short, plain English.
- `invalidation`: not specified by the book for spot scalp. Do not invent a stop.
- `fallback_used`: do not populate with a calculated TradingView rating; that fallback is OPEN — not implemented (Q-10).

## Safety
- Signals only. Never place an order, use a wallet or withdraw. [SY-01, AT-31]
- Binance keys are read-only; no secret, key, cookie or token in files or logs. [SY-02, AT-30]
- Fail closed on missing, stale or unreadable data, a timed-out worker or no valid LLM model. [SY-03, AT-12, AT-29]
- On a TradingView login wall or hurdle raise SessionProblem, stop using the site, alarm the owner, never bypass. No calculated replacement rating. [Q-08 part 2, Q-10]
- At most 6 Playwright page loads per minute (rule SY-11, test AT-34). [Q-08 part 1, SY-11]
- Never relax the RSI cutoff or the Strong Sell rating; one failed condition means no vote. [CF-06, AT-06]
- Every signal carries the disclaimer and no promise of profit. [SY-07, AT-31]

## Schemas
- `schemas/vote.schema.json` (worker output).
- `schemas/worker_task.schema.json` (task and `as_of` input).
- `schemas/signal.schema.json` (downstream; three take profits per entry). [PR-08]

## OPEN items
- RESOLVED (Q-13, 2026-11-19): entry reference = first support line (below current price); "massive selling panic" variant skipped. Both are implemented as decided.
- Q-10 / OI-16 - TradingView and Coinglass extraction method: OPEN — not implemented, Phase 0 feasibility pending.
- Q-10 (C-13/C-14) - Binance-based fallback rating: OPEN — not implemented; fail closed instead of substituting a value.
- No OI id yet - spot invalidation/stop: not specified by the book; no stop is emitted.
