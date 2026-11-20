---
name: method-order-block-trades
description: Run the proposed order-block-trades scalp method — after an order block is drawn, buy when price retests the course's FVG line (Trade 1) or drops to touch the order block (Trade 2), entering at the touched level. Use as a scalp vote only when the named configurable proposal is enabled for owner review after both gates pass. Do not use for swing trades, futures signals, the standard fair-value-gap definition, or as a confirmed rule; the book's 1–3% targets are information only, never a replacement for the approved 1/2/3% scalp targets.
---

# Method: order block trades (PROPOSED scalp voter)

## Source and status
- Source: study book 1.2 "Order blocks" (drawing and the two trades), copied verbatim in `references/study_book_order_block_trades.md`; Correction 6 (FVG means the course's resistance line) in the same file. Numeric definitions: `docs/04` NR-01, NR-02, NR-07, NR-10, NR-11, NR-12, NR-16. Rule IDs: `docs/11` OT-01, PR-05, PR-06, CF-06. Behaviour: `docs/03` section C.
- Status:
  - OT-01 (Trade 1: price retests the FVG line; Trade 2: price touches the order block): COURSE in the study book. The method as a scalp voter is PROPOSED (docs/03 C; Q-05 / OI-09): implement it only behind the named configurable parameter `methods.scalp.order_block_trades.enabled`, proposed default `disabled`, flagged for owner review. Never hard-code it as a rule.
  - FVG line means the COURSE meaning — the resistance line drawn from previous candles (NR-11) — not the standard fair-value gap (Corrections 6 / C-06). Do not implement the standard gap definition.
  - Order block: bullish = last bearish candle before an impulsive move up; zone = that candle's high to low; NR-12 APPROVED (Q-01 group 3).
  - The book's own targets (1–3% on the 1D chart, 1% on the 1H chart) are COURSE, shown as INFORMATION only next to the MAIN approved scalp take profits 1%, 2%, 3% (owner Q-05). Never replace them.
  - Approved scalp take profits 1/2/3%: APPROVED (PR-06), added by the signal engine, not this worker.
  - Extraction of TradingView chart levels: OPEN — not implemented pending Phase 0 (Q-10). TradingView is the analytical source of truth.
- All approved numeric defaults live in the shared configuration file, never inline (`docs/04` rule 2).

## Data required
- Closed UTC candles as of the scan candle close on the 1D and 1H charts [NR-01].
- A drawn order block: the last bearish candle before an impulsive rise, zone high and zone low, still valid (not closed below its low) [NR-12, NR-03].
- The FVG line in the COURSE sense: the level of the most recent pivot-high cluster over the last 50 candles that price has since closed above (old resistance becomes support) [NR-11, NR-10, NR-02].
- A touch = price returns to within 0.3% of the level from above [NR-07, NR-11].
- Coin Hunting pass for the pair [NR-18, CH-06].
- Levels come from TradingView through Playwright; the extraction method is OPEN pending Phase 0 (Q-10). Do not substitute an independently calculated level or invent a state.

## Steps
1. Check the named proposal flag `methods.scalp.order_block_trades.enabled`. If disabled for review, return no vote. Do not treat this method as an approved rule. [OT-01]
2. Confirm Coin Hunting passed (Gate 1) and candles are closed and UTC. If not, return `none`. [OT-01, CH-06, NR-01]
3. Confirm an order block was drawn on the chart and record its zone high and zone low. Discard it if a candle closed below the zone low. [OT-01, NR-12]
4. Draw the FVG line as the course's resistance line: the latest pivot-high cluster of the last 50 candles that price has since closed above. Never use the standard fair-value-gap definition. [OT-01, NR-11, NR-10]
5. Trade 1: if price returns to the FVG line from above and comes within 0.3% of it, buy at once at the touched level. [OT-01, NR-11, NR-07, NR-16]
6. Trade 2: if price drops to the order block and touches it (a candle's low reaches the zone high), buy there at the touched level. [OT-01, NR-12, NR-16]
7. If neither the FVG line nor the order block has been touched, return `none` — no entry before the retest. [OT-01, NR-11, NR-12]
8. Size the first entry at 30% of the trading wallet (scalp common rule). [OT-01, PR-05]
9. Record the book's own targets (1–3% on 1D, 1% on 1H) in `evidence` and `reasoning` as INFORMATION only. The MAIN take profits remain the approved scalp 1%, 2%, 3% added by the signal engine. [OT-01, PR-06]
10. Emit a `buy` vote only if every condition is fully true and still true at release, with evidence; otherwise `none`. [CF-06, CF-07]

## Output
- `schemas/vote.schema.json`: market `spot`, style `scalp`, direction `long`, verdict `buy` or `none`, `entry` (the touched FVG line or order-block zone high), `rule_ids` (at least OT-01, NR-11, NR-12, NR-16), and short plain-English `reasoning` naming which of Trade 1 or Trade 2 fired.
- `evidence`: captured order block, FVG line, touch candle and levels with candle times; the book's own targets as information.
- Do not put the book's 1–3% targets in the signal's take-profit list; the signal engine adds scalp 1/2/3%.

## Safety
- Signals only: no order placement, wallet access, transfer or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, a timed-out worker, a session problem, or no valid LLM model. [SY-03, CF-06]
- No relaxed threshold, no partial credit; a vote is valid only while every condition remains true at release. The orchestrator re-checks key numbers. [CF-06, CF-08]
- Never bypass a captcha or site verification; on a hurdle alarm the owner, stop using the site and fail closed. Respect <= 6 Playwright page loads per minute (rule SY-11, test AT-34).
- Never promise or imply profit; every signal carries the disclaimer. No secrets in the vote or logs. [SY-07]
- The 3% level in scalping is a DCA trigger, not a stop (book correction 7 / C-07); do not report it as a stop.

## Schemas
- Input: `schemas/worker_task.schema.json`. Output: `schemas/vote.schema.json`.
- Take profits are added later by `signal-engine-lifecycle` and validate against `schemas/signal.schema.json`.

## OPEN items
- OPEN — not implemented (Q-10; conflicts C-13–C-15): how TradingView chart levels are extracted. Phase 0 feasibility pending. No independent indicator engine, no arbitrary tolerance, no silent substitution.
- PROPOSED, flagged for owner review (Q-05 / OI-09): the method votes only when `methods.scalp.order_block_trades.enabled` is switched on; the book's 1–3% targets stay information only.
- The book gives no rule for a stop on this method; do not add one. Validity rules for order blocks beyond marking the candle zone are not specified by the course (study book caution 18).
