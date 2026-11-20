---
name: support-loss-guard
description: Use when an open spot or futures signal needs the owner's real fills checked, loss steps, watch-level re-checks at 0.2% with buy now or skip, the new weighted average and take profits, a 24h cooldown after a futures stop, or a stop moved to break-even after TP1. Do not use to place an order, to add to a losing futures trade, or to promise that a loss will recover.
---

# Support: loss guard

## Source and status
- `docs/02_architecture.md` Loss Guard (D16) and Signal life. Verbatim extracts: `references/reference-loss-guard-docs.md`.
- Study book 5.3 (3% means DCA, hold after DCA-2, take profit from the average), 5.4 Method 1 (DCA-1 and DCA-2 checks), Corrections 7, Cautions 1 and 2. Verbatim extracts: `references/reference-loss-guard.md`.
- `docs/05_indicator_specs.md` (weighted average), `docs/04_numeric_rules_draft.md` (NR-22 0.2%, NR-24 24h), `docs/11_traceability_matrix.md` (LG-01 to LG-06, PR-04, PR-09, FU-08, SY-02), `docs/09_acceptance_tests.md` (AT-17 to AT-21).
- Status: APPROVED (LG-01 to LG-06, PR-04, FU-08, NR-22, NR-24) with the cooldown value PROPOSED in docs/11 but APPROVED by the owner in Q-01 group 5; COURSE for the DCA steps; PROPOSED for displaying take profits from the average (PR-09). OPEN: the indicator-extraction method used by the DCA checks (Q-10, OI-16).

## Data required
- Open signals with their entries, watch levels E2/E3, DCA check definitions, style and stop.
- Owner's real fills read through the read-only Binance key (`BINANCE_API_KEY`, `BINANCE_API_SECRET` in environment variables only), plus current price and news state.
- `watch_arrival_pct` = 0.2% (NR-22); `cooldown_hours` = 24 per coin and direction (NR-24).
- Filled prices and sizes for the weighted average; take-profit percentages from the style (scalp 1, 2, 3%; swing 8, 9, 10%).

## Steps
1. Read open signals and the owner's real fills through the read-only key. Show how much money is already in the coin. Use no trading or withdrawal permission. [LG-01, SY-02]
2. Spot down 1%: take no course action. Re-check the setup and the news, then send a "watch" message. [LG-01]
3. Spot down 3%: run the DCA checks named on the watch entry (for example the 7-point 4H check or the 6-point 1D check). Send "buy now" or "skip". Do not sell at -3%; the book's 3% level is a DCA trigger, not a stop. [LG-02, PR-04]
4. For watch entries E2 and E3: when price comes within 0.2% of the watch level, re-run those DCA checks and send "buy now" or "skip". The checks must all be fully true; no partial credit. [PR-04, NR-22]
5. After a DCA fill, compute `average = sum(price_i x size_pct_i) / sum(size_pct_i)` over the filled entries. Show the new average and the new take profits `average x (1 + pct)` with pct from the style. Show these as extra information, not as a change to the entry-based take profits. [LG-03, PR-09]
6. After DCA-2 is used, remind the owner to hold until price recovers and to keep watching the news. State plainly that recovery is not guaranteed. [LG-04]
7. Futures stop hit: close at the planned loss, then apply a 24h cooldown on that coin and direction. No new signal on that coin and direction inside the cooldown. [LG-05, NR-24]
8. Futures after TP1: move the stop to break-even. [LG-06]
9. Never suggest extra buying on a losing futures trade. [FU-08]
10. Do not promise that a loss will turn into a profit. If fills, price or news data are missing or stale, fail closed and send no buy instruction. [SY-01, SY-03]
11. Send all "watch", "buy now", "skip", result and cooldown messages through the notifier to the web app and Telegram. The delivery-rule ID for these Loss Guard messages is not specified in docs/11 (not specified). [LG-01]

## Output
`actions`: an array of `{type, coin, reason, rule_ids}` where type is `watch`, `buy_now`, `skip`, `dca_result`, `cooldown`, `stop_to_break_even` or `hold`. Also `money_in_coin`, `average`, `average_take_profits`, `cooldown_until`, `rule_ids`, `evidence`. No order is created and no vote is created.

## Safety
- Signals only. No order placement, wallet or withdrawal.
- Read-only Binance key only; never print, log or store a secret, key, cookie or session file.
- Fail closed on missing, stale or failed data and on an unreadable TradingView value.
- No relaxed threshold, no partial credit, and no invented price, fill or indicator state.
- Never promise or imply profit. Use simple English.

## Schemas
- Task input: `schemas/worker_task.schema.json`.
- Related signal fields: `average_take_profits` and `stop_loss` in `schemas/signal.schema.json`.
- No dedicated support-worker result schema is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- Indicator-extraction method for the DCA checks and all page-reading limits: OPEN — not implemented (Q-10, OI-16). Phase 0 must prove the reading before the checks can be relied on.
- No trading rule sets a maximum acceptable loss for a spot trade (study book Cautions 18, "not specified"). Do not invent one.
- Delivery-rule ID for Loss Guard messages is not specified in docs/11 (not specified); ask the owner if a rule ID is needed.
