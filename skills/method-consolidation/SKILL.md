---
name: method-consolidation
description: Run the proposed consolidation scalp method — when price is consolidating, mark a top engulfing resistance, a bottom engulfing support and a middle real-resistance line, then buy when price comes to the support and sell below the resistance. Use as a scalp vote only when the named configurable proposal is enabled for owner review after both gates pass. Do not use for swing trades, futures signals, trending markets, or as a confirmed rule; the method's own sell level 1 point below resistance is information only, never a replacement for the approved 1/2/3% scalp targets.
---

# Method: consolidation (PROPOSED scalp voter)

## Source and status
- Source: study book 5.2 "Consolidation method" and 5.3 "Rules common to the scalping methods", copied verbatim in `references/study_book_consolidation.md`. Numeric definitions: `docs/04` NR-01, NR-02, NR-04, NR-06, NR-07, NR-10, NR-16. Rule IDs: `docs/11` CO-01, PR-05, PR-06, CF-06. Behaviour: `docs/03` section C.
- Status:
  - CO-01 (consolidation; engulfing-based support and resistance; middle real-resistance line; buy at support): COURSE in the study book. The method as a scalp voter is PROPOSED (docs/03 C; Q-05 / OI-09): implement it only behind the named configurable parameter `methods.scalp.consolidation.enabled`, proposed default `disabled`, flagged for owner review. Never hard-code it as a rule.
  - The method's own sell level (1 point / 0.1% below the resistance line): COURSE in the book, shown as INFORMATION only next to the MAIN approved scalp take profits 1%, 2%, 3% (owner Q-05). Never replaces them.
  - Approved scalp take profits 1/2/3%: APPROVED (PR-06), added by the signal engine, not this worker.
  - NR-04 consolidation and NR-10 real resistance are APPROVED as drafted (Q-01 group 2a and 2b); their defaults live in the shared config, never inline.
  - Extraction of TradingView chart levels: OPEN — not implemented pending Phase 0 (Q-10). TradingView is the analytical source of truth.
- All approved numeric defaults live in the shared configuration file, never inline (`docs/04` rule 2).

## Data required
- Closed UTC candles on the chart timeframe as of the scan candle close [NR-01].
- Trend state: consolidation is neither uptrend nor downtrend; the high/low of the last 20 candles are within 5% (1D) or 2% (1H) [NR-04].
- Resistance at the top and support at the bottom, each drawn where an engulfing candle appears; zones from bullish/bearish engulfing candles [NR-06].
- A middle resistance line from a real resistance pattern: at least two pivot highs within 0.3% of each other, each followed by a close below the level [NR-02, NR-10].
- Price position relative to the support: inside the zone or within 0.3% [NR-07].
- Coin Hunting pass for the pair [NR-18, CH-06].
- Levels come from TradingView through Playwright; the extraction method is OPEN pending Phase 0 (Q-10).

## Steps
1. Check the named proposal flag `methods.scalp.consolidation.enabled`. If disabled for review, return no vote. Do not treat this method as an approved rule. [CO-01]
2. Confirm Coin Hunting passed (Gate 1) and candles are closed and UTC. If not, return `none`. [CO-01, CH-06, NR-01]
3. Require consolidation: no uptrend or downtrend by the pivot rule, and the recent high/low range within the approved percentage for the timeframe. If the market is trending, return `none`. [CO-01, NR-04]
4. Mark a horizontal resistance near the top where a bearish engulfing candle appears, and a horizontal support near the bottom where a bullish engulfing candle appears. [CO-01, NR-06]
5. Mark one more line between them at a real resistance pattern: two pivot highs within 0.3% of each other, each followed by a close below the level. This becomes the new (middle) resistance. [CO-01, NR-02, NR-10]
6. Require price to come to the support (inside the support zone or within 0.3%). If not, return `none`. [CO-01, NR-07]
7. Set entry to the support price. Size the first entry at 30% of the trading wallet (scalp common rule). [CO-01, NR-16, PR-05]
8. Record the method's own sell level — 1 point (0.1%) below the resistance line — in `evidence` and `reasoning` as INFORMATION only. The MAIN take profits remain the approved scalp 1%, 2%, 3% added by the signal engine. [CO-01, PR-06]
9. Emit a `buy` vote only if every condition is fully true and still true at release, with evidence; otherwise `none`. [CF-06, CF-07]

## Output
- `schemas/vote.schema.json`: market `spot`, style `scalp`, direction `long`, verdict `buy` or `none`, `entry` (support price), `rule_ids` (at least CO-01, NR-04, NR-06, NR-10, NR-16), and short plain-English `reasoning` naming the support, the two resistance lines and the consolidation.
- `evidence`: captured engulfing candles, pivot-high cluster, support and resistance levels with candle times; the method's own sell level as information.
- Do not put the method's own sell level in the signal's take-profit list; the signal engine adds scalp 1/2/3%.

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
- PROPOSED, flagged for owner review (Q-05 / OI-09): the method votes only when `methods.scalp.consolidation.enabled` is switched on; the method's own sell level stays information only.
