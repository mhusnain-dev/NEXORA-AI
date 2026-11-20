# Phase 5 plan — futures

Owner-approved 2026-11-19. Inherits `specs/constitution.md`, the Q-10 architectural decision
(TradingView is the analytical source of truth; C-13…C-15) and the owner decisions D17/D18/D19/D21
(Q-03, Q-04, Q-09). This plan says **how**; see `specs/phase-5/spec.md` for what and why.

## Goal (why)

Add the four futures method workers, the 3-of-4 confirmation, and the stricter futures safety maths
(stop, risk, leverage, liquidation, entries and take profits), then run futures in shadow mode until
the approved evidence target is reached. TradingView, through Playwright, supplies indicator values,
states and chart levels; code calculates risk/sizing maths from the values it reads. No independent
indicator engine, arbitrary tolerance or silent substitution (SY-04; C-13, C-14).

## Workers — how each futures skill votes

Each worker reads its inputs from TradingView, applies only its documented rule, and emits a vote
against `schemas/vote.schema.json` with proof (CF-07). No vote is counted unless fully true at
scan time and still true at release (CF-06).

1. `method-fut-insider-trend-bearish` (FU-11): on the 1M chart take the latest 18 **closed** monthly
   candles (NR-01; C-16), compute S, R, M1, M2 and the zone (IT-01), and require that a reading
   exists. Only the full Bearish zone (price < M2) votes short. "ST Bearish" is ignored (Q-04).
   The Bullish zone may vote long only through a named, configurable parameter, default enabled as
   approved (Q-03). [FU-11, IT-01, NR-01, Q-03, Q-04, C-16]
2. `method-fut-hidden-bearish` (FU-12): course hidden-bearish structure — two pivot highs where the
   second is higher while RSI is lower, using NR-02 pivots; RSI zone mirrored 60–75 is PROPOSED
   (NR-15) — votes short. The mirror long uses the course hidden-bullish reading (RSI 25–40 at both
   lows), approved as a proposal and tested in shadow mode (D18). [FU-12, NR-02, NR-15, D18]
3. `method-fut-rsi-extremes` (FU-13): RSI 80–90 votes short, RSI 10–20 votes long, on 15 minutes or
   less. Default the timeframe to 15 minutes; exposing 5m and 1m stays OPEN (OI-04, Q-12). [FU-13,
   OI-04, Q-12]
4. `method-fut-vi-ema-cross` (FU-14): "VI 55/34" means two EMAs of the close, EMA(34) and EMA(55),
   with the Smoothed Heiken Ashi colour as confirmation (Option B, D19; C-01). Bearish cross plus
   RED confirms short; mirror cross plus GREEN is approved as a proposal (D18). Price source close
   and counting the cross on the latest closed candle are APPROVED (Q-11). The trading timeframe is
   the named PROPOSED parameter `fut_vi_ema_timeframe` = `15m` (Q-11, flagged for review), not an
   OPEN item. Entry and target prices come from the normal price chart, not Heikin Ashi prices
   (C-12). [FU-14, D18, D19, C-01, C-12, OI-03, Q-11]

## Confirmation and orchestration

- Reuse `orchestrator-scan-and-confirm`: a futures signal is released only when 3 of the 4 futures
  skills agree (CF-05, approved Q-09); CF-06 requires every condition fully true and still true at
  release; CF-08 re-checks key numbers in code and rejects a failed vote; CF-07 requires proof on
  every vote. Scalp and swing votes are never mixed with futures votes (CF-09). [CF-05, CF-06,
  CF-07, CF-08, CF-09, AT-04, AT-05, AT-06, AT-08, Q-09]
- Votes validate against `schemas/vote.schema.json`; signals against `schemas/signal.schema.json`.

## Risk, stop, entries and take profits

Handled in `support-risk-sizing` and `signal-engine-lifecycle`, using values read from TradingView:

- Mandatory stop on every futures signal; a signal without a stop is rejected (FU-01, AT-15).
- risk_pct default 1%, absolute maximum 5% (FU-02). Sizing is shown as percentages only
  (Q-18 / OI-15 resolved) — no dollar account value is used or invented.
- stop_distance = abs(entry - stop) (FU-01, NR-23).
- Leverage is derived from size and stop, cap 5x default, absolute maximum 20x (FU-03). Margin mode
  is isolated (FU-04).
- Stop placed beyond the nearest zone by 0.5 x ATR(14) (NR-23 approved, NR-03). No maximum stop
  distance: NR-23 `stop_max_pct` (5%) was REMOVED (Q-17 part 2). The stop buffer is a named
  configurable parameter; there is no stop-distance cap parameter. [AT-39]
- Exact liquidation price from official Binance maintenance-margin tier data (FU-10, APPROVED), read
  by Playwright/official docs (default) or the read-only Binance API key as an alternative method
  inside the same rule, with evidence (including the read method), per-scan cache and a modular source
  layer; config keys `futures_liquidation_source`, `futures_liquidation_read_method` (default
  `playwright`, alternative `binance_readonly_api`) and `futures_liquidation_cache_scope` = `scan`.
  No invented endpoint or field; the key is read-only, IP-restricted and env-vars only. When the
  reading is missing, stale, unreadable or ambiguous, the exact price is UNVERIFIED and not shown; use
  the PROPOSED 2x-stop estimate (FU-04) with a flag, no threshold relaxed. CoinGlass heatmap is market
  context under NR-13; CoinMarketCap stays out of liquidation. [FU-10, FU-04, NR-13, AT-38]
- Up to 3 entries sized 50/30/20 (FU-05, PROPOSED); combined risk assumes every entry fills and
  the stop is hit (docs/05 "Futures sizing").
- Take profits at 1R, 2R, 3R for each entry, closing 40/30/30 (FU-06, PROPOSED); R is the distance
  from entry to stop. Every entry has at least 3 take profits (PR-08, AT-15).
- All defaults come from the single configuration file (docs/04), never inline in code.

## Loss Guard and signal lifecycle for futures

- `support-loss-guard`: on a stop hit, close and apply the cooldown (LG-05; NR-24 24h, PROPOSED
  cooldown) with no new signal on that coin and direction inside it; never suggest adding to a
  losing futures trade (FU-08, AT-20). After TP1, move the stop to break-even (LG-06, AT-21).
- `signal-engine-lifecycle`: futures expiry (FU-09, PROPOSED), duplicate suppression (NR-25), and
  the disclaimer on every signal with no promise of profit (SY-07, SY-01, AT-31).
- Fail closed on unreadable or stale TradingView data, session problems, worker timeouts or no valid
  model (SY-03, AT-12, AT-29); no secrets in logs (AT-30); ≤6 browser page loads per minute (rule
  SY-11, test AT-34) and never bypass a captcha (Q-10).

## Shadow run and evidence

- Run futures in shadow mode first (SY-05): no signal published as live and every signal followed
  to its outcome (AT-26).
- The Validator reports against the approved target — 100 completed futures signals and 4 weeks —
  and does not mark a method reliable before it (SY-06, AT-27, D21).

## Dependencies on other phases

- Phase 0: TradingView feasibility PoC and the extraction approach. Extraction is OPEN pending
  Phase 0; do not build an independent calculator. AT-22 and AT-13 stay flagged, not implemented
  (SY-04, C-13, C-15).
- Phase 1: orchestrator, gates and `schemas/vote.schema.json` / `schemas/signal.schema.json`.
- Phase 2: browser service for TradingView and Coinglass with session handling.
- Phase 3: Notifier for session problems; Phase 4: deployed shadow-run infrastructure.
- Reuses `support-market-context` for the Insider Trend reading (IT-01, AT-24).

## Exit criteria

- Four futures workers pass their tests; 3-of-4 confirmation, re-check and fail-closed tests pass.
- Futures stop/risk/leverage/liquidation/TP tests pass; a signal without a stop is rejected.
- Loss Guard, shadow-mode and evidence-target tests pass.
- OPEN items (OI-04, OI-16/Q-10 extraction) remain visible and unimplemented; OI-03, OI-15 and
  OI-14 (Q-17: NR-23 max removed; FU-10 exact liquidation with flagged fallback) are resolved.
- Owner reviews the futures shadow-run results and design before the phase is called done.

## Verification (against the spec)

- AT-04 (3 of 4), AT-05/AT-06/AT-08 (vote validity and re-check), AT-15 (stop/risk/TP/liquidation),
  AT-38 (exact liquidation from official data with flagged fallback), AT-39 (no stop-distance cap),
  AT-20/AT-21 (cooldown, break-even), AT-24 (Insider Trend reading), AT-26/AT-27 (shadow mode and
  evidence), AT-29/AT-30/AT-31 (model, secrets, disclaimer) all pass on recorded fixtures.
- No log output contains a secret; no live signal in shadow mode; a human reviewed the diff against
  the spec before the gate.
