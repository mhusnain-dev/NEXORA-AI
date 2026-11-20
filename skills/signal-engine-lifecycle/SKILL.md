---
name: signal-engine-lifecycle
description: Build and track a NEXORA signal from confirmed votes into a schemas/signal.schema.json object — order exchanges, build E1 to E3 entries with sizes and take profits, add the futures stop and risk fields, set expiry and run the state machine. Do not use to create or judge a vote, to re-check a method's key numbers (that is the orchestrator), to read TradingView or Coinglass, or to place an order.
---

# Signal engine and lifecycle

## Source and status

- Truth: `docs/02_architecture.md` (Signal life, Prices), `docs/11_traceability_matrix.md` (PR-*, FU-*, SY-07), `schemas/signal.schema.json`, `docs/04_numeric_rules_draft.md` (NR-16, NR-17), `docs/05_indicator_specs.md` (weighted average, futures sizing), `docs/03_skill_catalog.md` section F.
- Study book excerpts: `references/study-book-5-3-scalping-common-rules.md`, `references/study-book-swing-sizes-and-average.md`.
- Status of the rules applied here:
  - COURSE: PR-02, PR-03 (E2/E3 levels), PR-05 (30/30/40), PR-09 (average TPs).
  - APPROVED: PR-04, PR-06, PR-07, PR-08, PR-10 (full exchange order, Q-23), PR-11 + NR-17 (spot expiry 2 candles, Q-22), FU-01, FU-02, FU-03, FU-08, SY-01, SY-07 is PROPOSED (see below).
  - PROPOSED (named configurable parameters, flagged for owner review): PR-01/NR-16 entry reading, FU-04 (2x liquidation, isolated), FU-05 (50/30/20 futures entries), FU-06 (1R/2R/3R, close 40/30/30), FU-09 (futures expiry), SY-07 (disclaimer). The futures parameters were reviewed and accepted as named parameters under Q-29.
  - SY-07 is PROPOSED in `docs/11` but is a non-negotiable mission rule: always include the disclaimer.
- Owner decision Q-10: TradingView (via Playwright) is the analytical source of truth for indicator values, states and chart levels. This skill only reads values from confirmed votes and does code maths for sizing/risk. It never builds an independent indicator engine, never substitutes an independently calculated indicator value, and never invents a state.

## Data required

- A confirmed signal request from the orchestrator: `pair`, `market`, `direction`, `style`, gates result (coin hunting pass; Level 2/3 news state), and the confirmed votes with `worker`, `vote_id`, trigger price, E2/E3 watch levels, `invalidation`, `rule_ids`, proof and a short plain-English summary.
- Exchange list from `support-exchange-listing` (ordered Binance, Bybit, Bitget, OKX).
- From `support-risk-sizing`: futures stop price, size, leverage, liquidation estimate and combined risk.
- Trigger timeframe and the candle-close time the signal is evaluated "as of" (UTC, closed candles only).
- One config file holding all defaults; no number is hard-coded in this skill.
- Input vote shape: `schemas/vote.schema.json`.

## Steps

1. Accept a request only when the gates passed, the votes meet the confirmation rule and every vote is still fully true at release time. Set status `confirmed`. [CF-01, CF-02, CF-03, CF-04, CF-05, CF-06]

2. Copy the exchange list from `support-exchange-listing`. Put Binance first when listed, then Bybit, Bitget, OKX. Drop exchanges where the pair is not listed; keep at least one. [PR-10]

3. Build E1 from the selected method trigger price: label `E1`, kind `trigger`, price from the vote entry, `size_pct` 30 for spot scalp/swing. [PR-01, NR-16, PR-05]

4. Build E2 (DCA-1) from the 4H support that passes the 7-point check and E3 (DCA-2) from the 1D support that passes the 6-point check. Both are kind `watch` with `watch_conditions` listing the DCA checks; the Loss Guard re-checks them on arrival and sends "buy now" or "skip". Spot sizes are 30% and 40%. Use percentages only, never dollars. [PR-02, PR-03, PR-04, PR-05, NR-22]

5. Add at least three take profits to every entry, spot and futures. Scalp: entry x 1.01, x 1.02, x 1.03. Swing: entry x 1.08, x 1.09, x 1.10. Label TP1/TP2/TP3 and set `pct`. A PROPOSED scalp method's own book target stays information only, not a fourth take profit. [PR-06, PR-07, PR-08]

6. For spot, keep a method's own `invalidation` in the vote proof only. The course has no spot stop (swing has none; the -3% level is a DCA trigger, not a stop), so do not add `stop_loss` to a spot signal. [PR-09, NR-16]

7. For futures, first reject the request if a stop is missing: a futures signal without a stop is invalid. Write `stop_loss.price` and `stop_loss.rule` from the stop supplied by risk sizing. [FU-01]

8. For futures, fill the `futures` block: `risk_pct` default 1% and never above 5%, `leverage` default 5x and never above 20, `margin_mode` `isolated`. Calculate risk_amount = account x risk_pct, stop_distance = |entry - stop|, quantity = risk_amount / stop_distance, notional = quantity x entry, leverage = notional / margin. These are code calculations from values read from the vote; do not invent indicator values. [FU-02, FU-03, NR-23]

9. For futures, run the liquidation check using the value from `support-risk-sizing`: use the exact liquidation price from official Binance data when available (FU-10, read by Playwright/official docs or the read-only Binance API key); when that source is UNVERIFIED (missing, stale, unreadable or ambiguous), the exact price is not shown and the flagged 2x-stop estimate is used instead (FU-04), with no threshold relaxed. The liquidation distance must be at least twice the stop distance. Reduce leverage or reject if it fails. Do not substitute the CoinGlass market-wide heatmap or a CoinMarketCap field. Do not present the estimate as an exact price. [FU-10, FU-04, NR-13, AT-38]

10. For futures, build up to three entries from the trigger and the next zones before the stop, sized 50/30/20 (PROPOSED). Calculate combined risk as if every entry fills and the stop is hit. [FU-05]

11. For futures, give each entry take profits at 1R, 2R and 3R, where R is that entry's distance to the stop, with `close_pct` 40/30/30 (PROPOSED). Set `futures.stop_after_tp1` to `break_even` after TP1, and never suggest extra buying on a losing futures trade. [FU-06, LG-06, FU-08]

12. Set `created_at` and `expires_at` in UTC from the candle close. Expiry is 2 candles of the trigger timeframe (config `signal_expiry_candles = 2`, APPROVED — NR-17/PR-11, Q-22; test AT-33). Also apply the PROPOSED futures rule: price running past E1 by more than half the stop distance before filling expires the signal (FU-09). [PR-11, FU-09, NR-17, NR-01]

13. Set `signal_id`, `pair`, `market`, `direction`, `style`, `votes`, `gates`, `status`, leave `outcome` empty until resolved, and copy any `fallback_used` list from the votes. If the technical summary came from the Binance fallback, list it. [CF-07]

14. Add the disclaimer string to every signal. It must state this is information only and must contain no promise or implication of profit. Fail closed if it is missing. [SY-07]

15. Validate the object against `schemas/signal.schema.json`. Add explicit checks beyond the schema: every entry has at least 3 take profits; a futures signal has both `stop_loss` and `futures`; sizes are percentages; disclaimer is present. Reject and log the reason if any check fails. [PR-08, FU-01, SY-07, SY-03]

16. Run the state machine: `candidate` -> `voting` -> `confirmed` -> `published` -> `active`. Price arriving at E2/E3 sets `watching_dca` and hands the re-check to the Loss Guard. Close on a take profit or the stop (`closed`), expiry (`expired`), a vote that stopped being true before entry (`withdrawn`), or a news block (`blocked_by_news`). Record every outcome for the Validator. [PR-04, PR-11, FU-09, CF-06, NW-02, NW-03, SY-05]

## Output

- One `schemas/signal.schema.json` object for a valid request, or a rejection with a plain-English reason.
- A decision-log entry for every accept, reject, state change and outcome.
- Outcome records for `support-validator` and events for `support-notifier`.

## Safety

- Signals only: no order placement, wallet or withdrawal. Binance keys stay read-only. [SY-01, SY-02]
- Never print, log or store a secret, key, cookie or session file. [AT-30]
- Fail closed on missing, stale or failed data, a timed-out worker, or no valid LLM model: no signal. [SY-03]
- A vote counts only if every condition is fully true, with no relaxed threshold and no partial credit, and is still true at release. The orchestrator re-checks key numbers in code; AI never overrides a failed check. [CF-06, CF-08]
- No exchange, indicator, method or automation beyond the docs. TradingView stays the analytical source of truth; no independent indicator engine and no arbitrary tolerances (Q-10).
- Named configurable parameters in the one config file, never hard-coded: `signal_expiry_candles` = 2 (APPROVED — Q-22) and `stop_buffer_atr` = 0.5 (APPROVED — NR-23). The PROPOSED values `futures_risk_pct` = 0.01 (cap 0.05), `futures_leverage_cap` = 5 (absolute max 20), `futures_liquidation_stop_multiple` = 2, `futures_entry_sizes_pct` = [50, 30, 20] and `futures_tp_close_pct` = [40, 30, 30] are flagged for owner review; they were reviewed and accepted as parameters under Q-29. [FU-04, FU-05, FU-06, FU-09, PR-11]

## Schemas

- Output: `schemas/signal.schema.json`.
- Input votes: `schemas/vote.schema.json`.
- Gate 2 input: `schemas/news_alert.schema.json`.
- The schema requires `stop_loss` and `futures` for `market: futures`; the skill enforces this before build.

## OPEN items

- RESOLVED (Q-17 / OI-14 part 2): NR-23 maximum stop distance of 5% was REMOVED. Record the stop supplied by risk sizing; do not enforce any stop-distance cap. The 5% is risk per trade only (FU-02). [AT-39]
- RESOLVED (Q-17 / OI-14 part 3): exact liquidation price from official Binance maintenance-margin tier data (FU-10, AT-38). When the source is UNVERIFIED, use the flagged PROPOSED 2x estimate; never present it as exact.
- OPEN — not implemented: indicator-extraction method from TradingView/Coinglass (Q-10, Phase 0 feasibility). No independent indicator engine here.
- RESOLVED (Q-18/OI-15): signals show risk and size as percentages only; the skill consumes `risk_pct` from config and emits no dollar account value. The account-based leverage derivation in step 8 is therefore **not implemented** (logged as `docs/10` R-12); Phase 1 emits the named `futures_leverage` default and enforces the approved cap. No formula is invented.
- RESOLVED (Q-23/OI-17): exchange order is Binance, then Bybit, Bitget, OKX, held as a named list.
- Other futures parameters (Q-29: FU-04, FU-05, FU-06, FU-09): reviewed and accepted as named configurable PROPOSED defaults, still flagged for review. Not OPEN.
- Traceability note: PR-11/NR-17 spot expiry 2 candles is APPROVED (Q-22) with test AT-33; `docs/11` has been updated.
