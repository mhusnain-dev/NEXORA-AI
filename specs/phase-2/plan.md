# Phase 2 plan — all spot methods and support workers

Owner-approved 2026-11-19. Inherits `specs/constitution.md` and the Q-10 architectural decision
(recorded in `questions/QUESTIONS.md`, conflicts C-13…C-17).

## Goal (why)

Complete every remaining spot method and the support workers behind them on the owner's
source-of-truth architecture. Phase 1 built the pipeline, the gates, three Binance-only method
workers and the signal engine in shadow mode. Phase 2 adds the methods that need TradingView or
Coinglass readings, plus the browser service that supplies them, then verifies that all twelve spot
methods pass their recorded-fixture tests. Sentiment and Liquidity must work or fail closed. NVIDIA
is the AI brain; our agents read and interpret TradingView information and apply the owner's
documented rules; code calculates risk/sizing maths from the values it reads.

## Components and structure

- **Browser service (component; no skill folder in `docs/03`)** — Playwright reading of TradingView
  and Coinglass with the owner's stored session. Page's own data responses first, screenshots last
  resort; ≤6 page loads per minute total (rule SY-11, test AT-34); `SessionProblem` on any login wall,
  verification request, captcha or block, with owner alarm and fail closed; never automate login or
  bypass a hurdle. Indicator-extraction method is **OPEN — not implemented** until the Phase 0
  deliverable is owner-reviewed. [SY-03, AT-12, SY-11, AT-34, Q-08, Q-10, OI-16]
- **Nine new spot method workers** — `method-price-action` (PA-01…PA-07), `method-vi-smoothed-ha`
  (VI-01…VI-04), `method-sentiment` (SE-01…SE-05), `method-gains` (GA-01, GA-07, GA-08), `method-blind-trade`
  (BT-01, BT-02, no vote), `method-swing-fear-greed` (SF-01), `method-swing-order-block` (SO-01),
  `method-consolidation` (CO-01), `method-order-block-trades` (OT-01). Each writes one
  `schemas/vote.schema.json` object: `entry`, `watch_levels` (E2/E3), `invalidation`, `evidence`,
  `rule_ids`, plain-English `reasoning`.
- **Three Phase 1 workers finalized and re-verified** — `method-support-rsi` (SR-01),
  `method-engulfing-candle` (EN-01), `method-hidden-bullish` (HB-01, HB-02 with RSI 25–40 at both
  lows). Two of these are PROPOSED scalp methods and get the Q-05 treatment below.
- **Four support workers** — `support-liquidity` (NR-13, 12h/24h/48h Coinglass heatmap, fail closed),
  `support-market-context` (IT-01 zone and S/M2/M1/R/price, FG-01 Fear & Greed value and level),
  `support-exchange-listing` (Binance, Bybit, Bitget, OKX with Binance first — PR-10),
  `support-risk-sizing` (PR-05 sizes, PR-07 swing TPs, PR-08 ≥3 TPs per entry).
- **Signal engine** — adds the take profits: scalp 1/2/3% (PR-06) as MAIN for all scalp methods;
  swing 8/9/10% (PR-07); at least three per entry (PR-08). For the four PROPOSED scalp methods the
  method's own book target is attached as information only, never as a competing main TP (Q-05).

## Approach

1. Build the browser service and its session handling first; everything that reads TradingView or
   Coinglass depends on it. Record each page response or screenshot as a fixture. Keep extraction
   accuracy separate from any calculation tolerance; there is no independent indicator engine and
   no arbitrary RSI/MACD/price tolerance. [C-13, C-15, Q-10]
2. Build `support-liquidity` and `support-market-context` on that service, then the scalp workers
   that call them: price-action (PA-03 via NR-13), sentiment (SE-01/SE-02 via the pages) and
   vi-smoothed-ha (VI-01 read from TradingView, not independently calculated — AT-22 flagged).
   [NR-13, IT-01, FG-01, AT-22]
3. Build the Binance-data scalp workers: gains (GA-01/NR-19, GA-07, and GA-08 reading the official
   Monitoring and Delisting pages via Playwright with per-scan caching and fail-closed UNVERIFIED
   handling) and the blind-trade tracker (BT-01; BT-02 reads the five owner-supplied config steps per
   pair and fails closed on missing or invalid steps — never generates a ladder). The blind-trade
   candidate-pair shortlist (BT-03) reuses the coin-hunting gate CH-01…CH-06 and emits pairs only —
   no derived price, vote or signal; missing/stale coin-hunting data fails closed. The ladder monitor
   (BT-04) is an always-on worker that checks steps only at the 15-minute UTC candle close via
   SY-09/NR-01 — no new cadence and no unclosed-price polling.
   [NR-19, GA-08, AT-02, AT-36, BT-02, AT-37, BT-03, AT-41, BT-04, AT-42]
4. Build both swing workers. Gate each swing vote with Coin Hunting (CH-06/NR-18), a valid Insider
   Trend reading from 18 closed 1M candles (IT-01/AT-24) and Fear & Greed (FG-01/NR-20). Apply the
   owner's zone rule: Bullish (price ≥ M1) or Middle (M2 ≤ price < M1, transitional caution) permits
   the swing spot BUY; Bearish (price < M2) blocks it and points to a futures SHORT. Insider Trend is
   a filter only. Apply this to both methods including swing Method 2 (C-17). [SF-01, SO-01, C-17]
5. Add the four PROPOSED scalp methods as named configurable parameters, default disabled. When
   enabled, EN-01/SR-01/CO-01/OT-01 produce votes whose MAIN take profits are PR-06's 1/2/3% and
   whose own book targets are informational (Q-05). No PROPOSED behaviour is hard-coded as a rule.
   [Q-05, PR-06]
6. Use the book's exact RSI values for price-action (PA-04/NR-08) and 25–40 at both lows for hidden
   bullish (HB-01/NR-15). Drop the generic "approximately 30" and 27–33 band. [Q-06]
7. Keep every number in the single config file (defaults from `docs/04`), never inline. If a
   TradingView or Coinglass value cannot be read, fail closed and document the limitation; never
   substitute a calculated value or a made-up state. [SY-03, SY-04, C-14]
8. Validate every vote against `schemas/vote.schema.json` and every signal against
   `schemas/signal.schema.json`. The orchestrator still re-checks key numbers (CF-08) and keeps
   scalp and swing votes apart (CF-09). [CF-08, CF-09]

## Dependencies

- Phase 0 feasibility deliverable delivered and owner-reviewed. Until then the extraction method is
  OPEN and only session handling plus the reading path are implemented. [Q-10, OI-16]
- Phase 1 pipeline: orchestrator, coin-hunting and News Watch-Dog gates, signal engine and Validator
  in shadow mode. Swing confirmation still needs the two swing votes (CF-04). [CF-04]
- Binance public endpoints for gains and exchange listing; official Binance Monitoring and Delisting
  pages read with Playwright under GA-08 (addresses from official docs via config, never invented);
  CoinMarketCap Fear & Greed page read with Playwright (the API plan may not carry it). Read-only
  Binance key is for the Phase 3 Loss Guard, not needed here. [NR-19, GA-08, FG-01, docs/06]
- No production application code is written in this planning pass.

## Exit criteria

- All twelve spot method workers pass their recorded-fixture tests. [AT-02, AT-03]
- The Gains source rule GA-08 passes AT-36: tag, delisting, clean, stale/failed cases with evidence
  and page-load limit. [GA-08, AT-36]
- The blind-trade steps rule BT-02 passes AT-37: a valid config ladder is used verbatim; missing or
  invalid steps give no ladder and no alerts. No step is generated and no vote is emitted. [BT-02,
  AT-37, CF-10]
- The blind-trade candidate-pair scan BT-03 passes AT-41: pairs selected by CH-01…CH-06 are emitted
  as a shortlist only, with no derived price, vote or signal; failing pairs are excluded and
  missing/stale coin-hunting data fails closed. [BT-03, AT-41]
- The blind-trade ladder monitor BT-04 passes AT-42: the worker is always-on and checks steps only at
  each 15-minute UTC candle close via SY-09/NR-01, with no new cadence, no unclosed-price polling and
  no change to SY-11; stale/missing data fails closed. [BT-04, AT-42, SY-09, NR-01, SY-11]
- Sentiment and Liquidity work or fail closed on a session problem; no fallback rating is used.
  [AT-12, AT-13]
- All four PROPOSED scalp methods are configurable and default disabled; approved 1/2/3% TPs are
  MAIN and book targets are information only. [PR-06, Q-05]
- Swing votes use Coin Hunting + Insider Trend + Fear & Greed with the owner's zone rule; extraction
  method and all other OPEN items remain "OPEN — not implemented". [IT-01, FG-01, C-17]
- `AT-22` and `AT-13` stay flagged, not implemented; no invented rule fills a gap.
- Owner reviews and approves the phase at the gate.

## Verification (against the spec)

- For each of the nine new workers: a recorded fixture gives a schema-valid vote only when every
  condition is fully true; a single failed condition gives `none`. [AT-02, AT-06]
- Exact-value RSI checks pass for PA-04 (4H 30–33; 1H 30–32 or 34–35) and HB-01 (25–40 at both
  lows). [PA-04, NR-08, HB-01, NR-15]
- VI `TRANSPARENT` fires at body_ratio 0.008 and not at 0.5; the Heiken Ashi tolerance test is not
  used. [AT-23, AT-22]
- Fear & Greed at 19 gives the first swing buy and at 9 the DCA condition (a condition-based watch
  entry, not a fixed price — Q-16). [AT-25, NR-20]
- Insider Trend on 18 closed 1M candles matches the `docs/05` zone formula; 17 candles gives no
  reading and no vote; Bearish blocks the swing buy. [AT-24, IT-01, C-16]
- Binance appears first in the exchange list; every signal entry has ≥3 take profits with scalp
  1/2/3% and swing 8/9/10%. [AT-16, AT-14, PR-05, PR-07, PR-08]
- A recorded login-wall page raises `SessionProblem`, stops the dependent workers and releases no
  signal; no log line contains a key, cookie or token; page loads stay ≤6/min (rule SY-11, test AT-34). [AT-12, AT-30, SY-11, AT-34]
- GA-08 fixtures show base-asset tag detection, token vs pair delisting, clean pass with evidence,
  and stale/missing/ambiguous UNVERIFIED with `none`; the cache is per-scan. [GA-08, AT-36]
- BT-02 fixtures show a valid five-step config ladder used verbatim and a fail-closed no-ladder result
  for a missing pair, wrong count, non-positive price or non-decreasing order. [BT-02, AT-37]
- BT-03 fixtures show a coin-hunting-based shortlist with no derived price, vote or signal, failing
  pairs excluded, and missing/stale data producing no candidate. [BT-03, AT-41]
- BT-04 fixtures show checks only at 15-minute UTC candle closes with no unclosed-price alert, an
  always-on worker, and stale/missing data failing closed with no alert. [BT-04, AT-42]
- A human has reviewed the phase files against the spec before the phase is called done.
