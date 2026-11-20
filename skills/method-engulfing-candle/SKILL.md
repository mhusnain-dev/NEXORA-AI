---
name: method-engulfing-candle
description: Run the proposed engulfing-candle scalp method — in an uptrend, price returns to a demand zone and a bullish engulfing candle appears, so enter at that candle's close with the method stop below the zone as invalidation. Use as a scalp vote only when the named configurable proposal is enabled for owner review after both gates pass. Do not use for swing trades, futures signals, sell setups, or as a confirmed rule; the method's own take-profit target is information only, never a replacement for the approved 1/2/3% scalp targets.
---

# Method: engulfing candle (PROPOSED scalp voter)

## Source and status
- Source: study book 1.4 "Engulfing candles and the engulfing candle method" and 1.1 "Zones", copied verbatim in `references/study_book_engulfing_candle.md`; bearish engulfing correction 1 in the same file. Numeric definitions: `docs/04` NR-01, NR-04, NR-06, NR-07, NR-16. Rule IDs: `docs/11` EN-01, PR-05, PR-06, CF-06. Behaviour: `docs/03` section C.
- Status:
  - EN-01 (uptrend, price back at a demand zone, bullish engulfing candle): COURSE in the study book. The method as a scalp voter is PROPOSED (docs/03 C; Q-05 / OI-09): implement it only behind the named configurable parameter `methods.scalp.engulfing.enabled`, proposed default `disabled`, flagged for owner review. Never hard-code it as a rule.
  - Stop below the zone: COURSE (book 1.4). It is this method's invalidation in the vote — not the stop-loss on a futures signal (FU-01 does not apply to spot).
  - The method's own target (at, or 1 point / 0.1% below, resistance): COURSE in the book, shown as INFORMATION only next to the MAIN approved scalp take profits 1%, 2%, 3% (owner Q-05 / C-09 topic). Never replaces them.
  - Approved scalp take profits 1/2/3%: APPROVED (PR-06) and added by the signal engine, not this worker.
  - Uptrend timeframe: OPEN — not implemented (docs/03 EN-01). The book does not name a timeframe; do not pick one.
  - Extraction of TradingView chart values: OPEN — not implemented pending Phase 0 (Q-10). TradingView is the analytical source of truth.
- All approved numeric defaults live in the shared configuration file, never inline (`docs/04` rule 2).

## Data required
- Closed UTC candles as of the scan candle close [NR-01].
- Chart levels read from TradingView through Playwright: the uptrend, the demand (buyer) zone, the engulfing candle's open/close, and the resistance line [NR-04, NR-06].
- Engulfing definition: bullish candle, previous candle bearish, open <= previous close, close > previous open (study book 1.4 as corrected by Correction 1) [NR-06].
- "At the zone": price inside the demand zone or within 0.3% of it [NR-07].
- Coin Hunting pass for the pair [NR-18, CH-06].
- The extraction method is OPEN pending Phase 0 (Q-10); do not substitute an independently calculated value or invent a candle state.

## Steps
1. Check the named proposal flag `methods.scalp.engulfing.enabled`. If disabled for review, return no vote. Do not treat this method as an approved rule. [EN-01]
2. Confirm Coin Hunting passed (Gate 1) and the candles are closed and UTC. If not, return `none`. [EN-01, CH-06, NR-01]
3. Require an uptrend (higher highs and higher lows). The timeframe is OPEN — not implemented (docs/03 EN-01): read the trend on the timeframe supplied in the worker task, record it, but do not emit a `buy` vote until the owner fixes the timeframe. [EN-01, NR-04]
4. Mark the demand zone from the bullish engulfing candle that formed it: low of that candle to the lower of its open and close. Require price to be back at that zone (inside it or within 0.3%). [EN-01, NR-06, NR-07]
5. Require a new bullish engulfing candle at the zone: bullish, previous candle bearish, open <= previous close, close > previous open. If any part is false, return `none` — no partial credit. [EN-01, NR-06]
6. Set entry to the close of the confirming bullish engulfing candle. Size the first entry at 30% of the trading wallet (scalp common rule). [EN-01, NR-16, PR-05]
7. Set `invalidation` to below the demand zone. It is the method's own stop, reported for information and not used as a futures stop. [EN-01, NR-06]
8. Record the method's own target — at resistance or 1 point (0.1%) below it — in `evidence` and `reasoning` as INFORMATION only. The MAIN take profits remain the approved scalp 1%, 2%, 3% added by the signal engine. [EN-01, PR-06]
9. Emit a `buy` vote only if every condition is fully true and still true at release, with evidence; otherwise `none`. [CF-06, CF-07]

## Output
- `schemas/vote.schema.json`: market `spot`, style `scalp`, direction `long`, verdict `buy` or `none`, `entry` (close of the engulfing candle), `invalidation` (below the demand zone), `rule_ids` (at least EN-01, NR-06, NR-16), and short plain-English `reasoning`.
- `evidence`: the engulfing candle values, demand zone, resistance line and the method's own target as information; note that the proposal is disabled or enabled for review.
- Do not put the method's own target in the signal's take-profit list; the signal engine adds scalp 1/2/3%.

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
- OPEN — not implemented (docs/03 EN-01): the timeframe for the uptrend check is not given in the book. Ask the owner; do not choose one.
- OPEN — not implemented (Q-10; conflicts C-13–C-15): how TradingView values are extracted. Phase 0 feasibility pending. No independent indicator engine, no arbitrary tolerance, no silent substitution.
- PROPOSED, flagged for owner review (Q-05 / OI-09): the method votes only when `methods.scalp.engulfing.enabled` is switched on; the method's own target stays information only.
