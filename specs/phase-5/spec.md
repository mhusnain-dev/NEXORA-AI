# Phase 5 specification — futures

Status: planning artifact. Inherits `specs/constitution.md`, the owner's Q-10 architectural decision
(TradingView is the analytical source of truth; conflicts C-13…C-15) and the owner decisions recorded
in `questions/QUESTIONS.md` (D17/D18/D19/D21; Q-03, Q-04, Q-09). This spec says **what** and
**why**; `specs/phase-5/plan.md` says how; `specs/phase-5/tasks.md` lists the ordered work.

## Why

Futures need their own four method workers, their own confirmation rule, and stricter safety maths
than spot: a futures signal is invalid without a stop. Four futures skills supply votes and a signal
is confirmed only when 3 of the 4 agree (CF-05, approved through Q-09). The owner decided that only
the full Bearish Insider Trend zone (price < M2) votes short, that "ST Bearish" is ignored, and that
the Bullish zone may vote long as a named configurable parameter (FU-11; Q-03, Q-04). TradingView
remains the analytical source of truth for indicator values, states and chart levels; code
calculates risk/sizing maths from the values it reads and never substitutes an independently
calculated value or an invented state (SY-04; C-13, C-14). Shadow mode runs until the approved
futures evidence target is reached (SY-05, SY-06; D21). [CF-05, FU-11, SY-04, SY-05, SY-06,
Q-03, Q-04, Q-09, Q-10, D18, D19, D21]

## What is in scope

1. Four futures method workers, each producing a vote validated against `schemas/vote.schema.json`
   with proof, reading values, states and chart levels from TradingView via Playwright:
   - `method-fut-insider-trend-bearish` — full Bearish (price < M2) votes short; "ST Bearish" is
     ignored; Bullish may vote long as a named configurable parameter (approved). Bearish uses the
     latest 18 closed monthly candles and a reading that must exist. [FU-11, IT-01, NR-01, CF-07,
     Q-03, Q-04, C-16]
   - `method-fut-hidden-bearish` — hidden bearish votes short (mirror RSI zone PROPOSED 60–75);
     the mirror long is the course hidden-bullish reading (RSI 25–40), approved as a proposal and
     tested in shadow mode. [FU-12, NR-15, D18]
   - `method-fut-rsi-extremes` — RSI 80–90 short and RSI 10–20 long on 15 minutes or less; 15
     minutes is the default; the 5m and 1m extension is OPEN. [FU-13, OI-04, Q-12]
   - `method-fut-vi-ema-cross` — EMA(34)/EMA(55) cross with the Smoothed Heiken Ashi colour as
     confirmation ("Option B"): bearish cross plus RED confirms short; the mirror cross plus GREEN
     is approved as a proposal. Price source close and the cross on the latest closed candle are
     APPROVED (Q-11); the trading timeframe is a named PROPOSED parameter
     `fut_vi_ema_timeframe` = `15m` (Q-11, flagged for review), not OPEN. [FU-14, D19, C-01,
     OI-03, Q-11]
2. Orchestration support: a futures signal is created only when 3 of the 4 futures skills agree;
   a vote counts only if every condition is fully true, with no relaxed threshold or partial
   credit, and is still true at release; the orchestrator re-checks key numbers in code and rejects
   a failed vote (AI can never override the check). [CF-05, CF-06, CF-07, CF-08, AT-04, AT-05,
   AT-06, AT-08, Q-09]
3. Futures risk, sizing, stop and take-profit rules: a mandatory stop on every signal; risk 1%
   default and never above 5%; leverage cap 5x default and never above 20x; exact liquidation price
   from official Binance maintenance-margin tier data (FU-10, APPROVED) read by Playwright/official
   docs (default) or the read-only Binance API key as an alternative method inside the same rule,
   with a flagged PROPOSED 2x-stop estimate as fallback when that source is UNVERIFIED; isolated
   margin; up to 3 entries sized 50/30/20 (PROPOSED); take profits at 1R, 2R, 3R closing 40/30/30
   (PROPOSED); at least 3 take profits on every entry; stop beyond the nearest zone by 0.5x ATR
   (NR-23 approved). No maximum stop-distance cap (NR-23 5% removed). All numeric defaults live in
   the single configuration file, never inline in code. [FU-01, FU-02, FU-03, FU-04, FU-05, FU-06,
   FU-10, PR-08, NR-03, NR-23, AT-15, AT-38, AT-39, D17]
4. Futures Loss Guard and signal lifecycle: cooldown after a stop hit, no adding to a losing
   futures trade, stop moved to break-even after TP1, futures expiry (PROPOSED), duplicate
   suppression, and "signals only" with the disclaimer on every signal. [LG-05, LG-06, FU-08,
   FU-09, NR-24, NR-25, SY-01, SY-07, AT-20, AT-21, AT-26, AT-31]
5. Shadow run for futures until the approved evidence target (100 completed futures signals and
   4 weeks) is reached; the Validator reports against the target and does not call a method
   reliable before it. No signal is published as live during shadow mode. [SY-05, SY-06, AT-26,
   AT-27, D21]
6. Fail-closed behaviour on unreadable, stale or failed TradingView data, session problems, worker
   timeouts and no valid LLM model; no secrets in logs; browser page loads throttled to at most six
   per minute (rule SY-11, test AT-34); never bypass a captcha or verification. The extraction
   method stays OPEN pending Phase 0. [SY-03, SY-04, AT-12, AT-29, AT-30, SY-11, AT-34, Q-10]
7. Keep every OPEN item visible and not implemented, and record conflicts for the owner. [OI-04,
   OI-16, C-01. OI-03, OI-14 and OI-15 are resolved under Q-11, Q-17 and Q-18.]

## What is out of scope

- No order placement, wallet or withdrawal — signals only. [SY-01, D17]
- No independent indicator-calculation engine, no arbitrary tolerance and no silent substitution of
  a calculated value or invented state. AT-22 and AT-13 are flagged, not implemented. [SY-04,
  C-13, C-14, C-15]
- No implementation of any OPEN item: the 5m/1m RSI timeframes (OI-04, Q-12); the exact
  indicator-extraction method (Q-10, OI-16). Draft these with the open part clearly marked "OPEN — not
  implemented". Resolved: OI-03 (VI cross: close, latest closed candle, 15m parameter, Q-11),
  OI-15 (percentages only, Q-18), and OI-14 parts 2-3 (Q-17: NR-23 5% stop distance removed; exact
  liquidation from official Binance data under FU-10).
- No spot method work, no new exchange, indicator or method, and no production application code in
  this planning pass.

## Acceptance criteria

- Four futures workers exist and each emits a vote validated against `schemas/vote.schema.json`
  with proof. [FU-11, FU-12, FU-13, FU-14, CF-07]
- With 3 of the 4 futures skills agreeing a futures signal is created; with 2 it is not.
  [CF-05, AT-04]
- A vote that was true at scan time but false at release is dropped; a vote with one failed
  condition gets verdict `none`; a vote whose numbers fail the orchestrator's code re-check is
  rejected and the reason is logged. [CF-06, CF-08, AT-05, AT-06, AT-08]
- A futures signal has a stop; risk is ≤1% by default and never above 5%; leverage is ≤5 by default
  and never above 20; take profits are at 1R, 2R, 3R on each entry; the liquidation check passes.
  A futures signal without a stop is rejected. No stop-distance cap is applied (NR-23 5% removed).
  The exact liquidation price comes from official Binance data when available; when UNVERIFIED a
  flagged 2x estimate is used with no threshold relaxed. [FU-01, FU-02, FU-03, FU-04, FU-06, FU-10,
  PR-08, AT-15, AT-38, AT-39]
- After a futures stop hit the cooldown applies with no new signal on that coin and direction
  inside it, and there is never a suggestion to add to a losing futures trade; after TP1 the stop
  moves to break-even. [LG-05, FU-08, NR-24, AT-20, AT-21]
- In shadow mode no signal is published as live and every signal is followed to its outcome; the
  Validator reports whether 100 completed futures signals and 4 weeks are reached before calling
  a method reliable. [SY-05, SY-06, AT-26, AT-27]
- No log output contains an API key, cookie or token; with no valid LLM model no signal is
  released; every signal carries the disclaimer and no promise of profit. [AT-30, AT-29, SY-07,
  AT-31]
- Extraction accuracy relies on Phase 0's proof, not an independent calculation; AT-22 and AT-13
  remain flagged and are not used as passing tests. [C-13, C-15, SY-04]
- A human has reviewed the futures design against this spec before the phase is called done.

## Requirements trace

This phase directly supports FU-01…FU-06, FU-08…FU-11, FU-12…FU-14; CF-05…CF-08; LG-05, LG-06;
IT-01; PR-08; SY-01, SY-03, SY-04, SY-05, SY-06, SY-07, SY-11; and NR-01, NR-03, NR-15, NR-23,
NR-24, NR-25. Tests: AT-04, AT-05, AT-06, AT-08, AT-12, AT-15, AT-20, AT-21, AT-24, AT-26, AT-27,
AT-29, AT-30, AT-31, AT-34, AT-38, AT-39. `AT-22` and `AT-13` stay flagged, not implemented (C-13).
Open items: OI-04, OI-16; Q-10, Q-12. Resolved: OI-03, OI-14 (parts 2-3: NR-23 5% stop distance
removed; FU-10 exact liquidation with flagged fallback), OI-15, Q-11, Q-17, Q-18, Q-29 (as named
PROPOSED parameters). Conflicts C-01, C-12, C-13…C-16.

## References

- `specs/constitution.md` — principles and phase gate.
- `specs/phase-5/plan.md` — worker design, sizing maths, shadow run and deliverables.
- `specs/phase-5/tasks.md` — ordered, cited work items.
- `docs/08_roadmap_and_phases.md` — Phase 5 outline (four futures workers, sizing/stop/TP, shadow run).
- `docs/11_traceability_matrix.md` — FU-01…FU-14, CF-05…CF-08, LG-05/LG-06, IT-01, PR-08, SY rules.
- `docs/09_acceptance_tests.md` — AT-04, AT-15, AT-20, AT-21, AT-26, AT-27; AT-22/AT-13 flagged.
- `docs/05_indicator_specs.md` — futures VI cross, hidden bearish RSI zone, Insider Trend and futures sizing.
- `docs/04_numeric_rules_draft.md` — NR-01, NR-03, NR-15, NR-23, NR-24, NR-25 defaults (NR-23 max removed).
- `docs/01_project_brief.md` — D17/D18/D19/D21 owner decisions.
- `questions/QUESTIONS.md` — Q-03, Q-04, Q-09, Q-10 and conflicts C-01, C-12…C-16.
- `schemas/vote.schema.json`, `schemas/signal.schema.json` — vote and signal validation.
