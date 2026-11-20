# Phase 1 specification — core pipeline

Status: planning artifact. Inherits `specs/constitution.md` and the owner decisions recorded in
`questions/QUESTIONS.md` (Q-01, Q-05, Q-06, Q-09, Q-10; conflicts C-13…C-16). This spec says
**what** and **why**; `specs/phase-1/plan.md` says how; `specs/phase-1/tasks.md` lists the ordered
work. No production application code in the planning pass.

## Why

Phase 0 lays the foundations and proves that the real TradingView web app can be read through
Playwright. Phase 1 turns those foundations into the first end-to-end decision pipeline: scan → two
gates → method workers → confirmation → signal → shadow recording. The pipeline must fail closed on
any missing, stale or failed input, keep a replayable record of every decision, and never release a
live signal in this phase. TradingView stays the analytical source of truth; the orchestrator
re-checks key numbers in code and rejects a failed vote; the AI interprets readings and applies the
owner's documented rules. No independent indicator engine, arbitrary tolerance or silent
substitution. [C-13, C-14, SY-01, SY-03, SY-04, SY-05, CF-08, Q-09, Q-10]

## What is in scope

1. Database schema and internal records: scanner runs, the daily coin-hunting cache with each read
   time, news alerts, every vote with its raw readings for replay, signals, the dedupe history and
   validator outcomes. Five JSON schemas exist: `schemas/vote.schema.json`,
   `schemas/signal.schema.json`, `schemas/news_alert.schema.json`, `schemas/worker_task.schema.json`
   and `schemas/trading_recommendation.schema.json`. Gate outputs and the validator report have no
   JSON schema and are described in words only. The **decision-log format is not specified (Q-31
   part A)**: record a plain-English reason for every decision, but do not create a schema or invent
   fields. The structured trading recommendation (Q-31 part B, CF-11, AT-35) is a separate output
   with its own schema; all its prices are copied from validated signals. [NR-01, CF-07, CF-11,
   SY-05, Q-31]
2. Orchestrator basics (`orchestrator-scan-and-confirm`): a scheduled scan every 15 minutes on
   closed candles in UTC, evaluated "as of" the candle close; dispatch only applicable workers;
   collect votes; apply the two gates; apply the confirmation rule — scalp needs at least 3 valid
   scalp votes, swing needs both swing votes, futures needs 3 of the 4 futures skills; re-calculate
   key numbers in code and reject failed votes; reject incomplete, late and proof-less votes; never
   mix scalp and swing votes; blind trade never votes; retry a failed worker once and continue;
   dedupe; rank; log a reason for every decision; manage the LLM call budget, with no model meaning
   no signal. The scan starts just after the **15-minute UTC candle close** (Q-28 RESOLVED); no fixed
   delay or other trigger timeframe is invented. [SY-09, NR-01, NR-25, CF-01, CF-02, CF-03, CF-04,
   CF-05, CF-06, CF-07, CF-08, CF-09, CF-10, CH-06, SY-03, SY-10, AT-02, AT-03, AT-04, AT-05,
   AT-06, AT-07, AT-08, AT-40, Q-09]
3. Gate 1, coin hunting (`gate-coin-hunting`): the five study-book criteria with the approved
   `docs/04` numbers, confirmation that the pair trades on Binance, and a daily cache of the slow
   fields with their read times. The gate emits no vote and applies to every method. [CH-01,
   CH-02, CH-03, CH-04, CH-05, CH-06, NR-18, AT-01]
4. Gate 2, a first News Watch-Dog (`gate-news-watchdog`): read TradingView crypto news pages through
   Playwright, classify each new headline into `schemas/news_alert.schema.json` levels 1 Watch, 2
   Warning and 3 Danger, merge duplicates, block only the named coin on Level 2, pause all new
   signals on Level 3 until the owner clears it, clear Level 2 on owner action or after the stated
   6-hour default, and raise `SessionProblem` on a login wall, captcha or other hurdle. Page loads
   are capped at 6 per minute; hurdles are never bypassed. This first version records the app and
   Telegram alert events; their visible delivery (pop-up, sound, Telegram messages) is Phase 3.
   [NW-01, NW-02, NW-03, NW-04, NW-05, CF-02, NR-26, AT-09, AT-10, AT-11, AT-12, Q-08]
5. The first three method workers, chosen because they avoid the browser-only data sources
   (Coinglass heatmaps and the TradingView technical summary). Each reads its indicator values,
   states and chart levels from TradingView, emits `schemas/vote.schema.json`, and never computes an
   indicator as a substitute:
   - `method-hidden-bullish` — COURSE rules HB-01 (course hidden bullish, RSI 25–40 at both lows on
     1H) and HB-02 (positive 30-minute momentum), with the course/standard names recorded in the
     vote notes. [HB-01, HB-02, NR-01, NR-02, NR-15, NR-16, C-02, AT-02]
   - `method-support-rsi` — SR-01 is COURSE in the study book; the method as a scalp voter is
     PROPOSED, implemented only behind the named parameter `methods.scalp.support_rsi.enabled`
     with the stated default `disabled`, flagged for owner review. Use the book's exact RSI values
     only; no approximate band. [SR-01, NR-01, NR-06, NR-07, NR-08, NR-16, Q-05, Q-06]
   - `method-engulfing-candle` — EN-01 is COURSE in the study book; the method as a scalp voter is
     PROPOSED, implemented only behind the named parameter `methods.scalp.engulfing.enabled` with
     the stated default `disabled`, flagged for owner review. Its own target and stop are
     information only. [EN-01, NR-01, NR-04, NR-06, NR-07, NR-16, Q-05]
   All three use the shared size rule (30% first entry) and the approved scalp take profits added
   by the signal engine; no worker emits its own take-profit list. [PR-05, PR-06, CF-06, CF-07,
   AT-02, AT-06, Q-05]
6. Signal engine (`signal-engine-lifecycle`) in shadow mode: build a `schemas/signal.schema.json`
   object from confirmed votes — E1 from the method trigger price, E2/E3 as watch entries with
   their DCA checks, sizes 30/30/40, scalp take profits 1/2/3% and swing 8/9/10%, at least three
   take profits on every entry, the exchange list with Binance first, expiry as a named 2-candle
   parameter, and the disclaimer on every signal. Validate the object against the schema plus the
   explicit checks (three take profits, disclaimer present, sizes are percentages). Do not publish
   any signal as live. [PR-01, PR-02, PR-03, PR-04, PR-05, PR-06, PR-07, PR-08, PR-10, PR-11,
   NR-16, NR-17, NR-22, SY-05, SY-07, AT-14, AT-31]
7. Validator (`support-validator`) in shadow mode: record every vote and signal with its numbers,
   rule IDs and raw source data; follow the real price path on closed UTC candles to an outcome;
   report per method and per parameter set; keep the owner-approved evidence targets (spot scalp
   100 signals and 4 weeks, futures 100 and 4 weeks, spot swing 50 and 12 weeks) and never call a
   method reliable before both numbers are met. [SY-05, SY-06, CF-07, NR-01, AT-26]
8. Keep all PROPOSED values as named, configurable parameters in the one config file with their
   stated defaults, flagged for owner review; mark OPEN items "OPEN — not implemented" and ask the
   owner; write all user-facing text in simple English. [constitution, Q-01, Q-05, Q-06]

## What is out of scope

- Other spot methods (`method-price-action`, `method-vi-smoothed-ha`, `method-sentiment`,
  `method-gains`, `method-consolidation`, `method-order-block-trades`, `method-blind-trade`), all
  swing workers (`method-swing-fear-greed`, `method-swing-order-block`) and all futures workers —
  later phases. The orchestrator's confirmation rule for swing and futures is still implemented and
  tested in this phase with recorded vote fixtures, because those workers do not exist yet.
- Support workers not needed for the first pipeline: `support-liquidity`, `support-market-context`,
  `support-exchange-listing`, `support-risk-sizing`, `support-loss-guard`, and full delivery through
  `support-notifier`; the web app, login, Telegram delivery, Railway deployment and any live signal.
  [SY-05, SY-08]
- An independent indicator engine, arbitrary RSI/MACD/price tolerance, or silent substitution of an
  independently calculated value or invented state. `AT-22` and `AT-13` are flagged, not
  implemented, and are not passed off as Phase 1 tests. [C-13, C-15]
- Order placement, wallets, withdrawals, and any promise or implication of profit. [SY-01, AT-31]
- OPEN items, marked "OPEN — not implemented": the TradingView/Coinglass indicator-extraction method
  pending Phase 0 (Q-10 / OI-16); the engulfing uptrend timeframe; the hidden-bullish E3 1D RSI band.
  Q-28 is RESOLVED (15-minute UTC candle close starts the scan, no invented delay). The browser
  throttle is a rule: SY-11
  (APPROVED, Q-27/Q-32), tested by AT-34. Q-17 / OI-14 is RESOLVED (5% max stop distance removed;
  exact liquidation from official Binance data, FU-10). Q-31 is RESOLVED: part A keeps the decision
  log without a schema; part B adds the structured trading recommendation (CF-11, AT-35).

## Acceptance criteria

- AT-01: a coin passing all five coin-hunting criteria passes with the five values listed; a coin
  with 60% circulating supply fails. [AT-01, CH-01…CH-05, NR-18]
- AT-02: three valid scalp votes for the same pair and direction create a signal; two do not.
  Because the two PROPOSED scalp voters default to disabled and the engulfing uptrend timeframe is
  OPEN, this is exercised with recorded vote fixtures plus a test config that enables the named
  proposal flags — not with a live three-worker vote. [AT-02, CF-03, Q-05]
- AT-03 and AT-04: the two swing votes create a swing signal; one does not. Three of the four
  futures skills create a futures signal; two do not. Tested at the orchestrator decision layer
  with recorded vote fixtures; the swing and futures workers arrive in later phases. [AT-03,
  AT-04, CF-04, CF-05, Q-09]
- AT-05 to AT-08: a vote false at release is dropped; a vote with one failed condition gets verdict
  `none`; a scalp vote and a swing vote are never counted together; a vote whose numbers fail the
  code re-check is rejected with the reason logged. [AT-05, AT-06, AT-07, AT-08, CF-06, CF-08,
  CF-09]
- AT-09, AT-10 and AT-11: a Level 2 alert blocks only the named coin and marks its open signals; a
  Level 3 alert pauses all new signals until the owner clears it; a duplicate headline creates no
  second alert. [AT-09, AT-10, AT-11, NW-02, NW-03]
- AT-12: a login wall or captcha raises `SessionProblem`, stops the dependent votes and records the
  app/Telegram alert event; the event and fail-closed behaviour are tested here, while the visible
  pop-up, sound and Telegram delivery are Phase 3. [AT-12, NW-05, SY-03]
- AT-14: every entry of every confirmed signal has at least three take profits — scalp x 1.01,
  1.02, 1.03; swing x 1.08, 1.09, 1.10. [AT-14, PR-06, PR-07, PR-08]
- AT-26: in shadow mode no signal is published as live and every recorded signal is followed to its
  outcome. [AT-26, SY-05, SY-06]
- AT-29, AT-30, AT-31 and AT-32: with no valid LLM model no signal is released; no log contains a
  key, cookie or token; every signal carries the disclaimer and promises no profit; the manual
  pause blocks new signals. [AT-29, AT-30, AT-31, AT-32, SY-01, SY-02, SY-07]
- Every vote validates against `schemas/vote.schema.json` and every signal against
  `schemas/signal.schema.json`; every emitted trading recommendation validates against
  `schemas/trading_recommendation.schema.json` (AT-35); tests use recorded fixtures only, never
  live data; the decision log has a plain-English reason for each rejection but no schema (Q-31
  part A).
- A human has reviewed the Phase 1 work against this spec before the phase is called done.

## Requirements trace

This phase directly supports rules CH-01…CH-06, NW-01…NW-05, CF-01…CF-11, PR-01…PR-11, SR-01,
EN-01, HB-01, HB-02, SY-01, SY-02, SY-03, SY-04, SY-05, SY-06, SY-07, SY-09, SY-10 and the numeric
rules NR-01, NR-02, NR-04, NR-06, NR-07, NR-08, NR-15, NR-16, NR-17, NR-18, NR-22, NR-25 and
NR-26. Loss Guard rules (`LG-01`…`LG-06`) are not implemented in this phase. `AT-22` and `AT-13`
are flagged, not implemented, under the Q-10 decision (C-13, C-15). Open gaps are recorded in
`questions/QUESTIONS.md` (no open rule gap now); Q-28 is resolved in SY-09/NR-01 with test AT-40,
Q-31 is resolved as rule CF-11 with test AT-35, and Q-32 is resolved as rule SY-11 with test AT-34.

## References

- `specs/constitution.md` — principles and phase gate.
- `specs/phase-0/spec.md`, `specs/phase-0/plan.md` — foundations this phase builds on; Q-10
  feasibility and extraction accuracy.
- `specs/phase-1/plan.md`, `specs/phase-1/tasks.md` — how and the ordered work.
- `docs/08_roadmap_and_phases.md` — Phase 1 outline and its exit.
- `docs/02_architecture.md` — scan, confirmation rule, orchestrator duties, signal life, News
  Watch-Dog.
- `docs/11_traceability_matrix.md` — rule IDs, sources, statuses and tests.
- `docs/09_acceptance_tests.md` — AT-01…AT-08, AT-11, AT-12, AT-14, AT-26, AT-29…AT-35, AT-40.
- `docs/04_numeric_rules_draft.md` — the single config file's defaults (NR-01…NR-27).
- `docs/03_skill_catalog.md` — the 28 skill names and worker contracts.
- `questions/QUESTIONS.md` — owner decisions Q-01, Q-05, Q-06, Q-09, Q-10; conflicts C-13…C-16;
  OI-09, OI-16.
- Resolved decisions: Q-17/OI-14, Q-28, Q-31, Q-32 and OI-17.
- `schemas/vote.schema.json`, `schemas/signal.schema.json`, `schemas/news_alert.schema.json`,
  `schemas/worker_task.schema.json`, `schemas/trading_recommendation.schema.json` — the schemas that
  exist; there is no decision-log schema (Q-31 part A).
