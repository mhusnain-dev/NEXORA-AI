# Phase 2 tasks — all spot methods and support workers

Ordered, small and testable. Derived from `specs/phase-2/spec.md` and `plan.md`. Stop and wait for
the owner's approval at the phase gate. No production application code in the planning pass; these
tasks describe the work to be built in the implementation pass.

## A. Browser service and session handling

- [ ] A1. Build the Playwright browser service for TradingView and Coinglass using the owner's
  stored session: read the page's own data responses first, screenshots only as a last resort;
  never handle passwords or automate login. Test: recorded page fixture parsed. [Q-08, OI-16,
  docs/06]
- [ ] A2. Session handling: on a login wall, verification request, captcha or block raise
  `SessionProblem`, alarm the owner, stop using the site and fail closed; never bypass; at most six
  page loads per minute (rule SY-11, test AT-34). Test: AT-12 with a recorded login-wall page.
  [SY-03, AT-12, SY-11, AT-34]
- [ ] A3. Mark the indicator-extraction method "OPEN — not implemented" until the owner-reviewed
  Phase 0 deliverable; no independent indicator engine, no arbitrary indicator tolerance and no
  silent substitution of a calculated value or invented state. [Q-10, C-13, C-14, C-15]

## B. Remaining scalp method workers

- [ ] B1. `method-price-action`: PA-01 1D trend up/consolidation with 1D S/R (NR-04, NR-06);
  PA-02 engulfing at the 1H support (NR-07); PA-03 liquidity valid at 12h/24h/48h via
  `support-liquidity` (NR-13); PA-04 exact RSI values only — 4H 30–33, 1H 30–32 or 34–35, entry
  30, no 27–33 band (Q-06); PA-05 30m RSI > 1H RSI. E1 at NR-16, size 30% (PR-05); E2 = DCA-1
  7-point check (PA-06), E3 = DCA-2 6-point check (PA-07). Test: all conditions true gives a buy
  vote; 48h liquidity failing gives none. [PA-01…PA-07, NR-04, NR-06, NR-07, NR-08, NR-13, NR-16,
  Q-06, AT-02]
- [ ] B2. `method-vi-smoothed-ha`: VI-01 trend up on 1D and 1H read from TradingView (values read,
  not independently calculated — AT-22 flagged); VI-02 transparent candle `body_ratio` < 0.10 as a
  configurable parameter (NR-14, AT-23); VI-03 RSI crosses up through 55 with VI GREEN or
  TRANSPARENT-after-RED (NR-21); VI-04 1D/1H trend up and 30m momentum positive. E1 close of the
  signal candle (NR-16). Test: red → transparent → green gives a buy; cross while red gives none.
  [VI-01…VI-04, NR-14, NR-16, NR-21, AT-02, AT-23, AT-22]
- [ ] B3. `method-sentiment`: SE-01 Coinglass RSI heatmap 1H ≤ 25 (NR-13 via browser); SE-02
  TradingView summary Strong Sell on 1H and 4H — no Binance fallback (AT-13 flagged); SE-03 support
  line plus liquidation-heatmap line; SE-04 1H summary still Strong Sell, buy 1 point above the
  FIRST support line (NR-16, Q-13 resolved) — the liquidation-heatmap line is evidence only; SE-05
  basic price action mandatory (NR-09, definition APPROVED). Skip the "massive selling panic"
  variant (Q-13 resolved — no numeric definition). Size 30% (PR-05). Test: recorded pages give a
  vote; session problem gives no vote. [SE-01…SE-05, NR-09, NR-13, NR-16, Q-13, AT-12, AT-13]
- [ ] B4. `method-gains`: GA-01 the six Binance conditions (NR-19: top 7 gainer, three pairs, 10–40%
  pump, at least 8 months old, no monitoring tag, not about to be delisted); GA-08 reads the Monitoring
  Tag on the base asset and delisting status from official Binance pages via Playwright, distinguishing
  token delisting from single-pair removal, with per-scan caching, evidence capture and fail-closed
  UNVERIFIED handling (Q-14 part 2 / OI-06 part 2); GA-07 basic price action on 1H (NR-09, PROPOSED
  parameter — Q-14 part 1). E1 close of the confirming candle (NR-16). Test: recorded Binance and
  official-page fixtures pass or fail per condition, including AT-36 tag/delisting/clean/stale cases.
  [GA-01, GA-07, GA-08, NR-09, NR-16, NR-19, Q-14, AT-02, AT-36, SY-11]
- [ ] B5. `method-blind-trade`: BT-01 ladder tracker, $1000 total as five $200 lots, lot 1 sells at
  1–3%; BT-02 uses exactly the five owner-supplied config steps per pair (`blind_trade_steps.<pair>`),
  validated as five positive, strictly decreasing prices, with fail-closed no-ladder handling for
  missing or invalid steps (Q-15 / OI-07); never generate or suggest a step; does not vote (CF-10).
  Test: AT-37 valid ladder and fail-closed cases; touching step 3 alerts a buy of lot 3; price rising
  from step 5 to 4 alerts the sale of lot 5. [BT-01, BT-02, CF-10, Q-15, AT-02, AT-37]

## C. Swing method workers

- [ ] C1. `method-swing-fear-greed`: SF-01 coin hunting passed (CH-06, NR-18); Insider Trend reading
  on 1M from the latest 18 closed candles with a reading that must exist (IT-01, AT-24, C-16);
  Fear & Greed ≤ 19 first buy, ≤ 9 DCA (FG-01, NR-20, AT-25). Entry current price (NR-16); DCA is a
  condition-based watch entry when index ≤ 9 (Q-16 resolved — no fixed price invented); size 30%
  (PR-05); take profits 8/9/10% (PR-07). Bullish/Middle permit, Bearish blocks. Test: index 19 gives
  first buy, then 9 gives the DCA condition; Bearish gives no swing vote.
  [SF-01, CH-06, NR-18, IT-01, FG-01, NR-20, NR-16, C-16, AT-24, AT-25]
- [ ] C2. `method-swing-order-block`: SO-01 an order block (NR-12) on 1D, 1W or 1M with price
  touching its zone; mandatory Coin Hunting + Insider Trend + Fear & Greed for every swing trade
  including Method 2 (C-17, Q-02 follow-up), with Bullish/Middle permitting and Bearish blocking.
  Entry the zone high (NR-16); sizes 30/30/40 of the remainder (PR-05); take profits 8/9/10%
  (PR-07). Test: Bearish zone gives no swing vote; 17 monthly candles gives no reading and no vote.
  [SO-01, NR-12, NR-16, IT-01, FG-01, PR-05, PR-07, C-17, AT-03, AT-24]

## D. The four PROPOSED scalp methods — configurable, default disabled

- [ ] D1. Add one named configurable parameter per PROPOSED method (engulfing, support-rsi,
  consolidation, order-block-trades), each default disabled and flagged for owner review; no
  PROPOSED behaviour is hard-coded as a rule and no number is inline. Test: config lists all four
  with the disabled default. [Q-05, AGENTS.md]
- [ ] D2. `method-engulfing-candle` (EN-01): uptrend (timeframe OPEN), price back at a demand zone
  (NR-06, NR-07), bullish engulfing; own stop below the zone is reported as `invalidation`, not a
  futures stop; own target at or 1 point below resistance is shown as information only next to the
  MAIN 1/2/3% take profits (PR-06, Q-05). Test: a recorded vote shows main TPs plus info target.
  [EN-01, NR-06, NR-07, PR-06, Q-05, AT-02, AT-14]
- [ ] D3. `method-support-rsi` (SR-01): price at a 1D support (NR-07); RSI at 30 on the support
  chart, or if RSI is 45–55 then 4H RSI at 30–33, otherwise 1H RSI at 30–32 or 34–35 (NR-08); dual
  confirmation of support and RSI; if RSI is above 50 and away from support, wait. MAIN take profits
  1/2/3% (PR-06, Q-05). Test: recorded RSI/support fixture votes correctly. [SR-01, NR-07, NR-08,
  PR-06, Q-05, AT-02]
- [ ] D4. `method-consolidation` (CO-01): consolidation (NR-04), support and resistance at engulfing
  candles (NR-06) with a middle resistance (NR-10), price at the support; own sell level 1 point
  below the resistance is information only; MAIN take profits 1/2/3% (PR-06, Q-05). [CO-01, NR-04,
  NR-06, NR-10, PR-06, Q-05, AT-02]
- [ ] D5. `method-order-block-trades` (OT-01): an order block was drawn (NR-12); Trade 1 retests the
  FVG line (NR-11, course meaning, not the standard gap), Trade 2 drops to and touches the order
  block; book targets 1–3% on 1D and 1% on 1H are information only; MAIN take profits 1/2/3%
  (PR-06, Q-05). [OT-01, NR-11, NR-12, PR-06, Q-05, AT-02]

## E. Support workers

- [ ] E1. `support-liquidity`: apply NR-13 to a support level (± `at_level_pct`, default 0.3%) on the
  Coinglass liquidation heatmap for 12h, 24h and 48h via the browser service; return valid/not with
  the data used and the reading method; on `SessionProblem` return no result (fail closed). Test:
  recorded heatmap fixture; session problem gives no result. [NR-13, AT-12]
- [ ] E2. `support-market-context`: return the Insider Trend zone and levels (S, M2, M1, R, price)
  from 18 closed 1M candles with a reading that must exist, plus the Fear & Greed value and level
  from the CMC page. Test: AT-24 with 18 candles; 17 candles gives no reading. [IT-01, FG-01, AT-24,
  AT-25, C-16]
- [ ] E3. `support-exchange-listing`: return the exchanges where the pair trades, ordered Binance,
  Bybit, Bitget, OKX with each symbol, from public endpoints with no keys. Test: a pair on Binance
  and Bybit shows Binance first. [PR-10, AT-16]
- [ ] E4. `support-risk-sizing`: spot sizes 30/30/40 (PR-05), swing take profits 8/9/10% (PR-07)
  and at least three take profits per entry (PR-08), enforced with the signal engine; no futures
  sizing in this phase (Phase 5). All numbers come from config, never inline. Test: AT-14.
  [PR-05, PR-07, PR-08, AT-14]

## F. Verification and deliverables

- [ ] F1. Verify all twelve spot method workers produce schema-valid votes against recorded fixtures
  (three from Phase 1 plus nine here), including the Phase 1 workers `method-support-rsi` (SR-01),
  `method-engulfing-candle` (EN-01) and `method-hidden-bullish` (HB-01, HB-02 with RSI 25–40 at both
  lows per Q-06/NR-15). Scalp and swing votes are not counted together (CF-09); key numbers are
  re-checked in code (CF-08). Test: AT-02, AT-03, AT-07. [SR-01, EN-01, HB-01, HB-02, NR-15, CF-08,
  CF-09, AT-02, AT-03, AT-07]
- [ ] F2. Confirm Sentiment and Liquidity work or fail closed on recorded session-problem pages:
  `SessionProblem` raised, dependent workers stop voting, no signal released, no fallback rating.
  Test: AT-12; AT-13 flagged and not used. [SE-01, SE-02, NR-13, AT-12, AT-13]
- [ ] F3. Confirm `AT-22` and `AT-13` are flagged, not implemented, and are not used as passing
  tests; the extraction method stays OPEN pending Phase 0; log every OPEN item in
  `questions/QUESTIONS.md` (Q-10, OI-16). Q-13, Q-14, Q-15, Q-16, Q-33, Q-34 and Q-35 are resolved.
  [AT-22, AT-13, Q-10]
- [ ] F4. Verify GA-08 against AT-36 with recorded official-page fixtures: base-asset tag, token vs
  pair delisting, clean pass with evidence, stale/missing/ambiguous UNVERIFIED with `none`, per-scan
  cache and ≤6 page loads/min. [GA-08, AT-36, SY-11, AT-34]
- [ ] F5. Verify BT-02 against AT-37: a valid five-step config ladder is used verbatim; a missing
  pair, wrong count, non-positive price or non-decreasing order gives no ladder and no alerts; no
  step is generated and no vote is emitted. [BT-02, AT-37, CF-10]
- [ ] F6. No invention: spot-check the Phase 2 rules against the study book and `docs/04` and report
  the result; no key, cookie or token in any log; browser page loads ≤6/min (rule SY-11, test
  AT-34). [constitution, AT-30, SY-11, AT-34]

## Not implemented in this phase

- OPEN items, drafted with the open part "OPEN — not implemented": the TradingView/Coinglass
  indicator-extraction method pending the owner-reviewed Phase 0 deliverable (Q-10, OI-16);
  the current, unclosed Insider Trend candle (C-16). Resolved and implemented: the blind-trade
  step-alert decision (Q-35, OI-23, BT-05/NW-07 — one alert per step at the 15-minute candle close,
  retry once then Discord fallback; delivery built in Phase 3); the always-on blind-trade ladder
  monitor checks steps only at the 15-minute UTC candle close via SY-09/NR-01 (Q-34, OI-22, BT-04,
  AT-42); the blind-trade candidate-pair scan reuses the coin-hunting gate CH-01…CH-06 and emits a
  shortlist only (Q-33, OI-21, BT-03, AT-41);
  SE-04 first support line and skipped panic variant (Q-13, OI-05), GA-07 1H PROPOSED parameter
  (Q-14 part 1), the Binance Monitoring Tag / delisting source via official pages
  (Q-14 part 2 / OI-06 part 2, GA-08, AT-36), the owner-supplied blind-trade steps (Q-15 / OI-07,
  BT-02, AT-37), swing E2/E3 condition-based watch entries (Q-16, OI-08), and the APPROVED SE-05
  basic-price-action definition (NR-09).
- `AT-22` and `AT-13` are flagged, not implemented (Q-10, C-13).
- No futures workers, futures sizing or futures stops (Phase 5); no Loss Guard, notifier or Validator
  build-out (Phase 3); no web app or Telegram delivery (Phase 3); no Railway deployment (Phase 4).
- No production application code in the planning pass.

## G. Phase gate

- [ ] G1. Owner reviews the Phase 2 spec, plan and tasks against the acceptance criteria and
  approves or changes them. **Phase gate — stop and wait for approval.**
