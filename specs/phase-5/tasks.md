# Phase 5 tasks — futures

Ordered, small and testable. Derived from `specs/phase-5/spec.md` and `plan.md`. Stop and wait for
the owner's approval at the phase gate. No production application code in the planning pass; these
tasks describe the work to be built in the implementation pass.

## A. Four futures method workers

- [ ] A1. Build `method-fut-insider-trend-bearish`: read the latest 18 **closed** monthly candles
  (NR-01), compute S, R, M1, M2 and the zone (IT-01), require a reading to exist. Full Bearish
  (price < M2) votes short; "ST Bearish" is ignored; Bullish may vote long through a named,
  configurable parameter (approved). Test: AT-24 reading and AT-04 vote. [FU-11, IT-01, NR-01,
  AT-24, AT-04, Q-03, Q-04, C-16]
- [ ] A2. Build `method-fut-hidden-bearish`: hidden bearish short using NR-02 pivots and the
  mirrored RSI zone 60–75 (PROPOSED, NR-15); mirror long uses the course hidden-bullish reading
  (RSI 25–40) approved as a proposal and tested in shadow mode. Test: AT-04 short/long votes.
  [FU-12, NR-02, NR-15, AT-04, D18]
- [ ] A3. Build `method-fut-rsi-extremes`: RSI 80–90 short, RSI 10–20 long, on 15 minutes or less;
  default the timeframe to 15 minutes. Leave 5m/1m OPEN — not implemented. Test: AT-04 vote at RSI
  85 and RSI 15. [FU-13, AT-04, OI-04, Q-12]
- [ ] A4. Build `method-fut-vi-ema-cross`: EMA(34)/EMA(55) cross with Smoothed Heiken Ashi colour as
  confirmation (Option B) — bearish cross + RED short; mirror cross + GREEN long (approved
  proposal). Price source close and cross on the latest closed candle are APPROVED (Q-11); the
  trading timeframe is the named PROPOSED parameter `fut_vi_ema_timeframe` = `15m` (Q-11, flagged
  for review), not OPEN. Entry/target prices from the normal chart, not Heikin
  Ashi prices. Test: AT-04 vote. [FU-14, AT-04, D18, D19, C-01, C-12, OI-03, Q-11]
- [ ] A5. Confirm every worker emits a vote validated against `schemas/vote.schema.json` with proof,
  reading values/states/levels from TradingView only; no independent calculation or invented state.
  Test: AT-06 (failed condition → none), AT-08 (numbers re-checked). [CF-07, CF-06, CF-08, SY-04,
  AT-06, AT-08, C-13]

## B. Confirmation and orchestration

- [ ] B1. Futures signal is created only when 3 of the 4 futures skills agree. Test: AT-04 (3 →
  signal, 2 → none). [CF-05, AT-04, Q-09]
- [ ] B2. Enforce that a vote is fully true and still true at release; no relaxed threshold or
  partial credit. Test: AT-05 (false at release → dropped), AT-06 (one failed condition → none).
  [CF-06, AT-05, AT-06]
- [ ] B3. Orchestrator re-checks key numbers in code and rejects a failed vote; AI cannot override.
  Never mix futures with scalp or swing votes. Test: AT-08, AT-07. [CF-08, CF-09, AT-08, AT-07,
  Q-09]
- [ ] B4. Signals validate against `schemas/signal.schema.json`; fail closed on stale/failed data,
  session problem, worker timeout or no valid model. Test: AT-12, AT-29. [SY-03, AT-12, AT-29]

## C. Futures risk, sizing, stop and take profits

- [ ] C1. Mandatory stop on every futures signal; reject a signal without a stop. Test: AT-15.
  [FU-01, AT-15]
- [ ] C2. Risk 1% default, never above 5%; stop_distance = abs(entry - stop). Sizing is shown as
  percentages only (Q-18 / OI-15 resolved) — no dollar account value is used or invented. Test:
  AT-15. [FU-02, NR-23, AT-15, OI-15, Q-18]
- [ ] C3. Leverage cap 5x default, never above 20x; isolated margin. Test: AT-15. [FU-03, FU-04,
  AT-15]
- [ ] C4. Stop beyond the nearest zone by 0.5 x ATR(14) (NR-23 approved); no maximum stop distance
  (NR-23 5% removed — AT-39). Exact liquidation price from official Binance maintenance-margin tier
  data (FU-10, APPROVED), read by Playwright/official docs (default) or the read-only Binance API key
  as an alternative method inside the same rule, with evidence (including the read method), per-scan
  cache and a modular source layer; when UNVERIFIED use the PROPOSED 2x-stop estimate (FU-04) with a
  flag, no threshold relaxed. Config keys `futures_liquidation_source`,
  `futures_liquidation_read_method` (`playwright` default / `binance_readonly_api`) and
  `futures_liquidation_cache_scope` = `scan` in the single config file. CoinGlass heatmap stays market
  context under NR-13; CoinMarketCap stays out of liquidation. Test: AT-15 liquidation check, AT-38
  exact/fallback cases for both read methods, AT-39 no cap.
  [NR-23, NR-03, FU-04, FU-10, NR-13, AT-15, AT-38, AT-39, Q-17, OI-14]
- [ ] C5. Up to 3 entries sized 50/30/20 with combined risk (FU-05, PROPOSED); take profits at 1R,
  2R, 3R closing 40/30/30 (FU-06, PROPOSED); at least 3 take profits on every entry. Test: AT-15.
  [FU-05, FU-06, PR-08, AT-15]

## D. Loss Guard and signal lifecycle

- [ ] D1. On a futures stop hit: close and apply the 24h cooldown (LG-05; NR-24), no new signal on
  that coin and direction inside it, and never suggest adding to a losing futures trade (FU-08).
  Test: AT-20. [LG-05, FU-08, NR-24, AT-20]
- [ ] D2. After TP1, move the stop to break-even. Test: AT-21. [LG-06, AT-21]
- [ ] D3. Futures expiry (FU-09, PROPOSED) and duplicate suppression (NR-25). Test: expiry and
  dedupe checked against recorded fixtures. [FU-09, NR-25]
- [ ] D4. Every signal carries the disclaimer, no promise of profit, and "signals only" (no orders,
  wallet or withdrawal). No secret in any log. Test: AT-31, AT-30. [SY-01, SY-07, AT-31, AT-30]

## E. Shadow run, evidence and review

- [ ] E1. Run futures in shadow mode: no signal published as live; follow every signal to its
  outcome. Test: AT-26. [SY-05, AT-26]
- [ ] E2. Validator reports against the approved target (100 completed futures signals + 4 weeks)
  and does not mark a method reliable before it. Test: AT-27. [SY-06, AT-27, D21]
- [ ] E3. Confirm TradingView remains the source of truth and the extraction method stays OPEN
  pending Phase 0; AT-22 and AT-13 remain flagged, not implemented, and are not used as passing
  tests. [SY-04, Q-10, C-13, C-14, C-15]

## Not implemented in this phase

- OPEN items, drafted with the open part marked "OPEN — not implemented": 5m/1m RSI timeframes
  (OI-04, Q-12); exact indicator-extraction method (Q-10, OI-16). Resolved: OI-03 (Q-11), OI-15
  (Q-18), and OI-14 parts 2-3 (Q-17: NR-23 5% stop distance removed; FU-10 exact liquidation with a
  flagged fallback).
- No independent indicator engine, arbitrary tolerance or silent substitution; AT-22 and AT-13 are
  flagged, not implemented [SY-04, C-13, C-15].
- No order placement, wallet, withdrawal or production application code [SY-01].

## Phase gate — stop and wait for owner approval

- [ ] Owner reviews the futures design and shadow-run results against this spec. **Stop and wait
  for owner approval** before any change of status or live release. [SY-05, SY-06, D21]
