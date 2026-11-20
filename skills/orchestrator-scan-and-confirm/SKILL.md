---
name: orchestrator-scan-and-confirm
description: "Run the NEXORA scan, dispatch the method and support workers, collect and code-check their votes, apply the two gates and the confirmation rule, control caution mode, dedupe and rank confirmed signals, and hand confirmed signal requests to the signal engine. Use when a new 15-minute scan starts, or when votes, news alerts or worker failures need a signal release decision. Do not use to create, fill in or edit a worker's vote, to relax a confirmation threshold, to calculate an indicator value that a worker must read from TradingView, to place any order or perform any trading action, or to bypass a captcha or site verification."
---

# Orchestrator — scan and confirm

## Source and status

- Source: `docs/02_architecture.md` (The scan, Confirmation rule, Orchestrator duties, Signal life), `docs/03_skill_catalog.md` section A, `docs/11_traceability_matrix.md` (CF-01..CF-11, SY-03, SY-09, SY-10, PR-08, FU-01), `docs/04_numeric_rules_draft.md` (NR-01, NR-25), `docs/09_acceptance_tests.md`, `schemas/`, and the owner answers to Q-09, Q-10 and Q-31 (2026-11-19). A verbatim copy of the relevant `docs/02` sections is in `references/architecture-orchestrator.md`.
- Status: Q-28 (scan trigger) is RESOLVED — the scan starts just after the 15-minute UTC candle close with no invented delay (SY-09, NR-01, AT-40). CF-01, CF-02, CF-03, CF-04, CF-06, CF-07 and CF-10 are APPROVED. CF-05 (futures needs 3 of 4 skills), CF-08 (re-check key numbers in code and reject failed votes) and CF-09 (scalp and swing votes are never mixed) are APPROVED by the owner under Q-09. CF-11 (emit a separate structured trading recommendation, Q-31 part B) is APPROVED with test AT-35. SY-09 and NR-01/NR-25 are APPROVED. SY-03 (fail closed) is a non-negotiable safety rule in `AGENTS.md` and `specs/constitution.md` (docs/11 still labels it PROPOSED). SY-11 (browser throttle <=6 page loads/min, Q-27/Q-32) is APPROVED with test AT-34.
- The operational duties (retry a failed worker once, dedupe, decision log, LLM budget, never create a vote) come from `docs/02` Orchestrator duties. They are cited below to the nearest real `docs/11` rule or to the numeric rule NR-25. No new rule ID is invented.

## Data required

- The pair list: all Binance USDT pairs (from the data layer).
- Cached coin-hunting results (Gate 1) and the News Watch-Dog state: coin levels, market level and whether Level 3 is cleared (Gate 2).
- Worker tasks sent out (`schemas/worker_task.schema.json`), including `as_of` (the candle-close time) and `caution_mode`.
- The votes returned by method workers (`schemas/vote.schema.json`), each with its proof (the numbers behind every condition) and its `valid_until` time.
- The dedupe history: pair, direction and style of recently confirmed signals (NR-25).
- The LLM model and rate-limit status from the model self-test, so calls can be queued and capped.
- All numeric defaults come from the single config file. No number is hard-coded in this skill.

## Steps

1. Run the scan on schedule — every 15 minutes, just after the **15-minute UTC candle close** (00, 15, 30, 45 past the hour) — using closed candles in UTC evaluated as of that close. "Just after" is that boundary itself: no fixed delay or other trigger timeframe is invented (Q-28, RESOLVED). [SY-09, NR-01, AT-40, Q-28]
2. Shortlist pairs to the workers that could apply, and send only finalists to Playwright, never every pair. The exact shortlist mechanism is OPEN pending the Phase 0 feasibility work (Q-10); do not substitute an independently calculated indicator value for a TradingView reading. The blind-trade candidate list is the exception already decided under Q-33 / BT-03: it is the coin-hunting pass (CH-01…CH-06) emitted as a shortlist of pairs only — no prices, votes or signals. [SY-09, CH-06, Q-10, BT-03, AT-41]
3. Read the current caution level from the News Watch-Dog and put it in every worker task so that every worker is told before it runs. [NW-01, NW-02, NW-03]
4. Collect the votes. Reject any vote that is incomplete, late past `valid_until`, or missing its proof. [CF-06, CF-07]
5. Re-calculate the key numbers of every vote with code. Reject and log any vote whose numbers do not match the re-calculation. Never replace a value read from TradingView with an independently calculated one, and never invent an indicator state. [CF-08, SY-04]
6. If a worker is slow or fails, retry it once, then continue the scan without it and record the failure. A timed-out worker gives no vote. [SY-03]
7. Apply Gate 1 and Gate 2: coin hunting must pass, and there must be no Level 2 alert on the coin and no Level 3 alert on the market. [CF-01, CF-02, NW-02, NW-03]
8. Confirm a scalp signal only when at least 3 valid scalp votes agree on the same pair, the same market and the same direction. [CF-03]
9. Confirm a swing signal only when both swing votes agree — `method-swing-fear-greed` and `method-swing-order-block`. [CF-04]
10. Confirm a futures signal only when at least 3 of the 4 futures skills agree. [CF-05]
11. Never count scalp votes together with swing votes, and never let blind trade add a vote. [CF-09, CF-10]
12. At release time, re-check that every counted vote is still fully true. Drop the vote and do not release the signal (or withdraw it) if a vote stopped being true. Never relax a threshold or give partial credit to make a vote pass. [CF-06]
13. Remove duplicate confirmed signals — same pair, direction and style within the dedupe window — and rank the remaining ones. [NR-25]
14. Log every decision with its reason, including every rejected vote and every rejected signal. [CF-08]
15. Manage the LLM call budget: queue calls, cache results, batch headlines and use the AI for finalist coins only. Release no signal if no valid model works. [SY-10, SY-03]
16. Never create a vote yourself and never loosen a rule. Hand the confirmed signal requests to the signal engine, which must give every entry at least 3 take profits and put a stop on every futures signal. [CF-06, PR-08, FU-01]
17. For every published signal, emit one structured trading recommendation that answers WHAT to trade (pair and type), WHERE to trade (exchanges in the fixed order Binance, Bybit, Bitget, OKX, only where the pair really trades), AT WHAT PRICE to enter (entry), and WHERE to take at least THREE profits (TP1, TP2, TP3). Copy every price from the validated signal and votes; never invent, recalculate or derive one here. Add the signal status, brief reasoning from the validated outputs, confidence `not_available`, the disclaimer and `no_auto_execution: true`. If any mandatory price or listing is missing, emit `not_ready` with `missing_fields` naming each gap and no price values. This is a separate output from the decision log. Validate against `schemas/trading_recommendation.schema.json`. [CF-11, PR-08, PR-10, Q-23, FU-01, AT-35]

## Output

- Confirmed signal requests, one per confirmed pair, handed to `signal-engine-lifecycle` and matching `schemas/signal.schema.json`.
- A decision log with a plain-English reason for every rejection (late, incomplete, failed code re-check, failed gate, failed confirmation rule, duplicate, no valid model). This stays separate from the trading recommendation and has no schema (Q-31 part A).
- One structured trading recommendation per published signal, matching `schemas/trading_recommendation.schema.json`: WHAT / WHERE / AT WHAT PRICE / at least THREE take profits, with signal status, confidence `not_available`, reasoning, the disclaimer and `no_auto_execution: true`. When data is missing, `not_ready` with `missing_fields`. [CF-11, AT-35]
- The caution mode broadcast to workers, and the dedupe/ranking result.
- Every outcome is recorded for the Validator (candidate, voting, confirmed, published, active, watching_dca, closed, withdrawn, expired, blocked_by_news).

## Safety

- Signals only. Never place an order, use a wallet or withdraw funds. Binance keys are read-only. Never print, log, commit or store a secret, key, cookie or session file. [SY-01, SY-02]
- Fail closed on missing, stale or failed data, a timed-out worker, a session/captcha hurdle, or no valid LLM model. On any captcha or verification hurdle: alarm the owner, stop using the site, fail closed — never bypass it. Respect the throttle of at most 6 Playwright page loads per minute. [SY-03, SY-11]
- A vote counts only if every condition is fully true, has proof, and is still true at release. No relaxed threshold and no partial credit. AI can never override a failed code check. [CF-06, CF-08]
- Never create a vote and never relax a rule. Every entry must have at least 3 take profits; a futures signal without a stop is invalid. [CF-06, PR-08, FU-01]
- Every signal carries the disclaimer and makes no promise or implied promise of profit. All user-facing text is simple English. No invented rule, threshold, entry, take profit, indicator setting or data field. [SY-07]

## Schemas

- Reads: `schemas/worker_task.schema.json` (tasks sent), `schemas/vote.schema.json` (votes collected), `schemas/news_alert.schema.json` (News Watch-Dog state), `schemas/signal.schema.json` (confirmed requests handed on).
- Writes: confirmed signal requests validated against `schemas/signal.schema.json`, and one structured trading recommendation per published signal validated against `schemas/trading_recommendation.schema.json` (CF-11, AT-35).
- The decision log has no schema in `schemas/` — format not specified. Record a plain-English reason for every decision; do not invent a schema (Q-31 part A). This is separate from the structured trading recommendation.

## OPEN items

- Indicator extraction from TradingView and Coinglass is OPEN pending the Phase 0 feasibility investigation (Q-08, Q-10). Not implemented here. The orchestrator may re-check arithmetic and proof consistency with code, but it must not substitute an independently calculated indicator value or invent a state. Mark this part "OPEN — not implemented".
- The decision-log format is not specified — record the required reasons in plain English; do not invent a format or schema (Q-31 part A). The structured trading recommendation is a separate, APPROVED output with its own schema (Q-31 part B, CF-11, AT-35).
