# Phase 2 specification — all spot methods and support workers

Status: planning artifact. Inherits `specs/constitution.md` and the owner's Q-10 architectural
decision (recorded in `questions/QUESTIONS.md`, conflicts C-13…C-17). This spec says **what** and
**why**; `specs/phase-2/plan.md` says how; `specs/phase-2/tasks.md` lists the ordered work.

## Why

Phase 1 delivered the database, orchestrator, both gates, three Binance-only method workers and a
signal engine in shadow mode. Phase 2 completes the remaining spot methods and the support workers
they depend on. TradingView (via Playwright) is the analytical source of truth; code calculates
risk/sizing maths from the values it reads and never replaces TradingView's indicators. The browser
service must let Sentiment and Liquidity work — or fail closed. Every number comes from the single
config file (defaults from `docs/04`), never inline. [SY-04, SY-03, C-13, C-14, C-15]

## What is in scope

1. A Playwright browser service for TradingView and Coinglass with session handling: use the
   owner's stored session, read the page's own data responses first and screenshots only as a last
   resort; at most six page loads per minute; on any login wall, verification request, captcha or
   block raise `SessionProblem`, alarm the owner, stop using the site and fail closed — never bypass.
   The **indicator-extraction method stays OPEN** pending the owner-reviewed Phase 0 deliverable:
   implement only session handling and the reading path, and mark the extraction method
   "OPEN — not implemented". [SY-03, AT-12, Q-08, Q-10, OI-16]
2. The nine remaining spot method workers (Phase 1 already built `method-support-rsi`,
   `method-engulfing-candle` and `method-hidden-bullish`), each answering with
   `schemas/vote.schema.json`:
   - `method-price-action` [PA-01…PA-07];
   - `method-vi-smoothed-ha` [VI-01…VI-04];
   - `method-sentiment` [SE-01…SE-05];
   - `method-gains` [GA-01, GA-07, GA-08];
   - `method-blind-trade` (tracker, no vote) [BT-01, BT-02, CF-10];
   - `method-swing-fear-greed` [SF-01];
   - `method-swing-order-block` [SO-01];
   - `method-consolidation` [CO-01];
   - `method-order-block-trades` [OT-01].
3. The four PROPOSED scalp methods — `method-engulfing-candle` (EN-01), `method-support-rsi`
   (SR-01), `method-consolidation` (CO-01) and `method-order-block-trades` (OT-01) — implemented
   ONLY as named configurable parameters, **default disabled**, flagged for owner review. The
   approved scalp take profits 1/2/3% (PR-06) are the **MAIN** take profits; each method's own book
   target is shown as information only (Q-05). [PR-06, Q-05]
4. Price-action uses the book's exact RSI values only — 4H 30–33; 1H 30–32 or 34–35; entry at 30 —
   with the generic "approximately 30" / 27–33 band dropped (Q-06, NR-08). Hidden bullish uses RSI
   25–40 at both lows (Q-06, NR-15). [PA-04, NR-08, HB-01, NR-15]
5. Every swing trade requires all three conditions: Coin Hunting (CH-06, CH-01…CH-05 / NR-18),
   an Insider Trend reading on the 1M chart from the latest 18 **closed** monthly candles with a
   reading that must exist (IT-01, AT-24), and Fear & Greed as a separate mandatory condition
   (FG-01, NR-20). Bullish (price ≥ M1) or Middle (M2 ≤ price < M1, transitional — caution, not
   fully bullish) permits a swing spot BUY; Bearish (price < M2) blocks the BUY and points to a
   futures SHORT instead. Insider Trend is a directional filter only — it never generates an entry
   signal. This applies to both swing methods (C-17). [IT-01, FG-01, CH-06, SF-01, SO-01]
6. The four support workers: `support-liquidity` (NR-13 via the Coinglass liquidation heatmap on
   12h/24h/48h, fail closed on a session problem); `support-market-context` (Insider Trend zone and
   S/M2/M1/R/price, plus Fear & Greed value and level); `support-exchange-listing` (exchanges with
   Binance first); `support-risk-sizing` (spot 30/30/40, swing TPs 8/9/10 and at least three TPs per
   entry, with all numbers from config). [NR-13, IT-01, FG-01, PR-10, PR-05, PR-07, PR-08]
7. Votes validate against `schemas/vote.schema.json` and signals against
   `schemas/signal.schema.json`. Key numbers are still re-checked in code (CF-08) and scalp and
   swing votes are never mixed (CF-09). [CF-08, CF-09]

## What is out of scope

- No production application code: this is a planning pass. These files describe work for the
  implementation pass only.
- No independent indicator-calculation engine as a replacement for TradingView, no arbitrary
  indicator tolerance and no silent substitution of a calculated value or an invented indicator
  state. If a TradingView or Coinglass value cannot be read, the dependent worker fails closed and
  the limitation is documented. [C-13, C-14, C-15]
- No Binance-based fallback rating for the technical summary. [C-13]
- No implementation of any OPEN item: the TradingView/Coinglass indicator-extraction method (Q-10,
  OI-16); and the current, unclosed Insider Trend candle (C-16). Resolved items are implemented: the
  blind-trade step-alert decision (Q-35, OI-23, BT-05/NW-07 — one alert per step at the 15-minute
  candle close, retry once then Discord fallback; Telegram delivery itself is built in Phase 3);
  the always-on blind-trade ladder monitor, which checks steps only at the 15-minute UTC candle close
  via SY-09/NR-01 (Q-34, OI-22, BT-04, AT-42 — no new cadence, no unclosed-price polling);
  the blind-trade candidate-pair scan, which
  reuses the coin-hunting gate CH-01…CH-06 and emits a shortlist only (Q-33, OI-21, BT-03, AT-41
  — no new criterion, price or vote); the SE-04 first
  support line and the skipped "massive selling panic" variant (Q-13, OI-05); the GA-07 1H PROPOSED parameter (Q-14 part 1); the
  Binance Monitoring Tag / delisting source via official pages (Q-14 part 2 / OI-06 part 2, GA-08,
  AT-36); the owner-supplied blind-trade steps (Q-15 / OI-07, BT-02, AT-37); and the swing E2/E3
  condition-based watch entries (Q-16, OI-08). The SE-05 "basic price action" definition is APPROVED
  (NR-09, Q-01 group 2b), not OPEN.
- `AT-22` (Smoothed Heiken Ashi tolerance) and `AT-13` (Binance fallback rating) are **flagged, not
  implemented**. VI-01 is read from TradingView rather than matched to an independent calculation,
  and SE-02 never uses a fallback rating; neither test is relied on as passing. [AT-22, AT-13, C-13]
- No futures workers, futures sizing or futures stops (Phase 5); no Loss Guard, notifier or Validator
  build-out (Phase 3); no web app or Telegram delivery (Phase 3); no Railway deployment (Phase 4).

## Acceptance criteria

- Each of the nine new spot method workers produces a schema-valid `schemas/vote.schema.json` vote
  against recorded fixtures: every condition fully true, no relaxed threshold, no partial credit,
  and all still true at release. [AT-02]
- All twelve spot methods (three from Phase 1 plus nine here) pass their recorded-fixture tests;
  scalp and swing votes are not counted together. [AT-02, AT-03, CF-09, AT-07]
- `method-price-action` uses the book's exact RSI values only (4H 30–33; 1H 30–32 or 34–35; entry
  at 30); there is no 27–33 band and no "approximately 30". [PA-04, NR-08]
- Hidden bullish uses RSI 25–40 at both lows; a low at RSI 45 gives no vote. [HB-01, NR-15]
- The four PROPOSED scalp methods are named configurable parameters that default to disabled; when
  enabled in a recorded fixture, the approved 1/2/3% take profits are the MAIN take profits and the
  method's own book target is information only. [PR-06, Q-05, AT-14]
- A swing vote requires Coin Hunting to pass, a valid Insider Trend reading from 18 closed 1M
  candles, and Fear & Greed; Bullish/Middle permit the BUY, Bearish blocks it; fewer than 18 candles
  gives no reading and no swing vote. [IT-01, AT-24, FG-01, AT-25, CH-06]
- VI state TRANSPARENT uses `body_ratio` < 0.10 as a configurable parameter; `AT-23` passes on a
  recorded series; `AT-22` is flagged and not used. [VI-02, NR-14, AT-23, AT-22]
- Sentiment and Liquidity work or fail closed: on a recorded session-problem page a `SessionProblem`
  event is raised, the dependent workers stop voting and no signal is released; no fallback rating is
  used. [SE-01, SE-02, NR-13, AT-12, AT-13]
- `method-gains` reads the Monitoring Tag (base asset) and delisting status from recorded official
  Binance pages: an active tag or a relevant announced delisting disqualifies the coin, a token
  delisting is distinguished from single-pair removal, and a missing, stale or ambiguous reading is
  UNVERIFIED with verdict `none` and no buy vote. Evidence is captured and the ≤6 page loads/minute
  limit is respected. [GA-08, NR-19, SY-11, AT-36]
- `method-blind-trade` uses exactly the five owner-supplied config steps (BT-02): a valid ladder is
  built from five positive, strictly decreasing prices; a missing, invalid or non-decreasing set
  gives no ladder and no alerts with a plain-English fail-closed reason. No step is generated or
  suggested and no vote is emitted. [BT-01, BT-02, CF-10, AT-37]
- `support-exchange-listing` orders Binance first, then Bybit, Bitget, OKX (Q-23). [PR-10, AT-16]
- Every entry in every spot signal has at least three take profits; spot sizes are 30/30/40 and swing
  take profits are 8/9/10%, all from config. [PR-05, PR-07, PR-08, AT-14]
- All votes validate against `schemas/vote.schema.json` and all signals against
  `schemas/signal.schema.json`; no log contains an API key, cookie or token; browser page loads are
  at most six per minute (rule SY-11) and no captcha or verification is bypassed. [AT-30, SY-02,
  SY-03, SY-11, AT-34]
- Every OPEN item stays visible in `questions/QUESTIONS.md` as "OPEN — not implemented"; no rule was
  invented to fill a gap.

## Requirements trace

This phase directly supports rule families PA-01…PA-07, HB-01…HB-02, VI-01…VI-04, SE-01…SE-05,
GA-01, GA-07 and GA-08, BT-01 and BT-02, SF-01, SO-01, EN-01, SR-01, CO-01, OT-01, IT-01, FG-01,
CH-06, CF-08, CF-09, CF-10, PR-05, PR-06, PR-07, PR-08, SY-03, SY-04 and SY-11, and numeric rules
NR-01…NR-16 and NR-18…NR-21. Tests used: AT-02, AT-03, AT-07, AT-12, AT-14, AT-16, AT-23, AT-24,
AT-25, AT-30, AT-34, AT-36 and AT-37.
`AT-22` and `AT-13` are **flagged, not implemented** (Q-10, C-13) and are not relied on as passing
tests. The indicator-extraction method is **OPEN** pending the owner-reviewed Phase 0 deliverable
(Q-10, OI-16); session handling and the reading path are in scope, the extraction method is not.

## References

- `specs/constitution.md` — principles and the phase gate.
- `specs/phase-1/spec.md`, `specs/phase-1/plan.md`, `specs/phase-1/tasks.md` — core pipeline and the
  first three method workers.
- `specs/phase-0/spec.md` — Q-10 architecture, extraction accuracy, AT-22/AT-13 flagged.
- `specs/phase-2/plan.md` — approach, dependencies and verification.
- `questions/QUESTIONS.md` — Q-02, Q-05, Q-06, Q-08, Q-10, Q-13…Q-16 (Q-14 and Q-15 now RESOLVED); Q-33, Q-34 and Q-35 now RESOLVED; conflicts C-13…C-17;
  OI-05…OI-08, OI-16.
- `docs/03_skill_catalog.md` — the 28 skills and their rule IDs.
- `docs/04_numeric_rules_draft.md` — NR-01…NR-21 defaults in the single config file.
- `docs/05_indicator_specs.md` — VI, momentum, engulfing, hidden bullish, Insider Trend,
  Fear & Greed.
- `docs/06_data_sources_and_tools.md` — TradingView/Coinglass session rules and throttle.
- `docs/08_roadmap_and_phases.md` — Phase 2 outline and cross-cutting requirements.
- `docs/09_acceptance_tests.md` — AT-02…AT-25, AT-30.
- `docs/11_traceability_matrix.md` — rule IDs, sources, statuses and tests.
- `schemas/vote.schema.json`, `schemas/signal.schema.json` — vote and signal validation.
