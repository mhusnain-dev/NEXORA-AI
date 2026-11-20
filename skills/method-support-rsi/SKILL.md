---
name: method-support-rsi
description: Run the proposed support-and-RSI scalp method — on a coin that passed coin hunting, confirm price is on a 1D support and use dual confirmation with the book's exact RSI values (enter at 30 on the support chart; if 45–50 use the 4H 30–33; otherwise the 1H 30–32 or 34–35). Use as a scalp vote only when the named configurable proposal is enabled for owner review. Do not use for swing trades, futures signals, or any approximate RSI band; RSI above 50 away from support means wait, and the approved 1/2/3% scalp targets always apply.
---

# Method: support and RSI confirmation (PROPOSED scalp voter)

## Source and status
- Source: study book 5.1 "Support and RSI confirmation (Lecture 2)", copied verbatim in `references/study_book_support_rsi.md`; cautions 7 and 12 in the same file. Numeric definitions: `docs/04` NR-01, NR-06, NR-07, NR-08, NR-16. Rule IDs: `docs/11` SR-01, PR-05, PR-06, CF-06. Behaviour: `docs/03` section C.
- Status:
  - SR-01 (support plus RSI dual confirmation, support more important): COURSE in the study book. The method as a scalp voter is PROPOSED (docs/03 C; Q-05 / OI-09): implement it only behind the named configurable parameter `methods.scalp.support_rsi.enabled`, proposed default `disabled`, flagged for owner review. Never hard-code it as a rule.
  - RSI values: use the book's EXACT values only (NR-08 as changed by owner Q-06 part 1 and Q-01 group 2b). 4H: 30, 31, 32, 33. 1H: 30, 31, 32 or 34, 35. Entry at 30. The generic "approximately 30" / 27–33 band is dropped — do not use it.
  - RSI 54 on a support is not a good support: COURSE (book 5.1 step 5). Dual confirmation (support and RSI) is compulsory; support is more important than RSI.
  - Approved scalp take profits 1/2/3%: APPROVED (PR-06), added by the signal engine, not this worker.
  - Extraction of RSI and chart levels: OPEN — not implemented pending Phase 0 (Q-10). TradingView is the analytical source of truth; RSI length 14 close is the study-book setting, but do not substitute an independently calculated value or invent a state.
- All approved numeric defaults live in the shared configuration file, never inline (`docs/04` rule 2).

## Data required
- Closed UTC candles as of the scan candle close on 1D, 4H and 1H [NR-01].
- A support drawn on the 1D chart from support/resistance zones (engulfing-based) [NR-06].
- Price position relative to that support: at support = inside the zone or within 0.3% [NR-07].
- RSI readings (14 close) on the support chart, then on 4H and 1H where the book requires a shift [NR-08].
- Coin Hunting pass for the pair [NR-18, CH-06].
- Readings come from TradingView through Playwright; the extraction method is OPEN pending Phase 0 (Q-10).

## Steps
1. Check the named proposal flag `methods.scalp.support_rsi.enabled`. If disabled for review, return no vote. Do not treat this method as an approved rule. [SR-01]
2. Confirm Coin Hunting passed (Gate 1) and candles are closed and UTC. If not, return `none`. [SR-01, CH-06, NR-01]
3. Draw the support on the 1D chart and state whether price is on it (inside the zone or within 0.3%) or away from it. [SR-01, NR-06, NR-07]
4. Read RSI on the support chart. If RSI is above 50 and price is away from support, wait — do not move to smaller timeframes. If either price or RSI is near support, look at the smaller timeframes. [SR-01, NR-08]
5. If price is on the support and RSI is 30, buy at 30 — the best entry. If RSI is 54 on the support, do not buy: it is not a good support. [SR-01, NR-08]
6. If price is on the support and RSI is 45–50 (or 55 and similar), shift to the 4H chart (the support stays the same) and buy only if 4H RSI is 30, 31, 32 or 33. [SR-01, NR-08]
7. If the 4H RSI is not one of 30–33, shift to the 1H chart and buy only if 1H RSI is 30, 31, 32 or 34, 35. Any other value gives `none`. Use exact values only; no approximate band. [SR-01, NR-08]
8. Require dual confirmation: both price at support and a qualifying RSI must be true. Support is more important than RSI; never buy on RSI alone. [SR-01, NR-07, NR-08]
9. Set entry to the close of the confirming candle. Size the first entry at 30% of the trading wallet (scalp common rule). [SR-01, NR-16, PR-05]
10. Approved scalp take profits 1%, 2%, 3% stay MAIN and are added by the signal engine; this worker adds no target of its own. [PR-06]
11. Emit a `buy` vote only if every condition is fully true and still true at release, with evidence; otherwise `none`. [CF-06, CF-07]

## Output
- `schemas/vote.schema.json`: market `spot`, style `scalp`, direction `long`, verdict `buy` or `none`, `entry` (close of the confirming candle), `rule_ids` (at least SR-01, NR-07, NR-08, NR-16), and short plain-English `reasoning` naming the support and the RSI values used.
- `evidence`: captured support line, price position, RSI values by timeframe with read times, and the exact-value rule applied.
- No method-specific take-profit field: the signal engine adds scalp 1/2/3%.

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
- OPEN — not implemented (Q-10; conflicts C-13–C-15): how TradingView RSI and chart levels are extracted. Phase 0 feasibility pending. No independent indicator engine, no arbitrary tolerance, no silent substitution.
- PROPOSED, flagged for owner review (Q-05 / OI-09): the method votes only when `methods.scalp.support_rsi.enabled` is switched on.
- No other numeric gap: the exact RSI values are fixed by NR-08 as changed in Q-06 / Q-01. Do not reintroduce the 27–33 band.
