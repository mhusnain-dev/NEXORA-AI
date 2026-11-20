# Phase 1 plan — core pipeline

Planning artifact, pending owner review at the phase gate. Inherits `specs/constitution.md` and the
owner decisions recorded in `questions/QUESTIONS.md` (Q-01, Q-05, Q-06, Q-09, Q-10; conflicts
C-13…C-16). Describes **how**; see `specs/phase-1/spec.md` for what and why and
`specs/phase-1/tasks.md` for the ordered work.

## Goal (why)

Turn the Phase 0 foundations into the first replayable, fail-closed pipeline: scan → coin-hunting and
news gates → the first three method workers → confirmation → a validated signal object → shadow
recording. TradingView (through Playwright) supplies indicator values, states and chart levels; the
AI interprets them and applies the documented rules; code re-checks the key numbers and does the
sizing arithmetic. No independent indicator engine and no live signal in this phase.
[C-13, SY-03, SY-04, SY-05, CF-08, Q-10]

## Components and structure

Build on the Phase 0 layout (services, config, schemas, tests, docs) and the single configuration
file. Add these services and stores; keep every PROPOSED default in the config, never inline:

- **Database / stores** — scanner runs; coin-hunting cache (five values plus read times, daily
  refresh); news alerts; votes with raw readings for replay; signals; dedupe history (NR-25);
  validator outcome records. Five JSON schemas are used (the four originals plus
  `schemas/trading_recommendation.schema.json`). Gate outputs and the validator report are plain
  records with no schema. The decision log is a plain-English reason per decision with **no schema —
  not specified (Q-31 part A)**; do not invent one. The structured trading recommendation is a
  separate output validated against `schemas/trading_recommendation.schema.json` (CF-11, AT-35).
- `orchestrator-scan-and-confirm` — scheduler, dispatch, vote collection, code re-check, gates,
  confirmation, retry once, dedupe, rank, caution broadcast, LLM budget, decision logging.
- `gate-coin-hunting` — the five CH criteria with NR-18 numbers, Binance listing check, daily cache.
- `gate-news-watchdog` — Playwright news read, AI classification to
  `schemas/news_alert.schema.json`, duplicate merge, Level 2/3 gate state, `SessionProblem`.
- `method-hidden-bullish`, `method-support-rsi`, `method-engulfing-candle` — the first three
  workers, each returning `schemas/vote.schema.json`.
- `signal-engine-lifecycle` — build and validate `schemas/signal.schema.json` objects; shadow
  status only.
- `support-validator` — record votes/signals/outcomes and report per method and parameter set.
- `llm-model-selftest` — from Phase 0; supplies model availability for classification and workers.

## Approach

### Scan and dispatch

1. Run every 15 minutes on closed UTC candles as of the candle close (SY-09, NR-01). The trigger is
   the **15-minute UTC candle close** (00, 15, 30, 45 past the hour), approved under Q-28; "just
   after" is that boundary itself with no invented delay. Test: AT-40.
2. List Binance USDT pairs, apply the cached coin-hunting result, shortlist with code, and send only
   finalists to Playwright; never open a browser page for every pair (SY-09, CH-06).
3. Broadcast the current news caution level to every worker task (NW-01…NW-03).
4. Collect votes; reject late (past `valid_until`), incomplete or proof-less votes; retry a failed
   worker once, then continue and record the failure (CF-06, CF-07, SY-03).
5. Re-calculate the key numbers of each vote in code; a mismatch drops the vote with a logged
   reason. Never replace a TradingView reading with an independently calculated value or invent a
   state (CF-08, SY-04, C-13).

### Confirmation rule

Apply the rule exactly, with no relaxed threshold and no partial credit: Gate 1 passes (CF-01),
Gate 2 passes (CF-02), scalp has at least 3 valid scalp votes (CF-03), swing has both swing votes
(CF-04), futures has 3 of the 4 futures skills (CF-05), every counted vote is still fully true at
release (CF-06), each vote carries proof (CF-07), numbers survive the code re-check (CF-08), scalp
and swing votes are never mixed (CF-09), and blind trade never votes (CF-10). Dedupe with NR-25 and
rank the survivors. Swing and futures workers do not exist yet: their confirmation branches are
implemented and tested with recorded vote fixtures, not live votes. Because the two PROPOSED scalp
voters default to disabled (`methods.scalp.support_rsi.enabled`,
`methods.scalp.engulfing.enabled`) and the engulfing uptrend timeframe is OPEN, a real three-vote
scalp signal is not produced in this phase; the AT-02 test enables the flags in a test config and
uses fixtures. [Q-05, Q-09]

### Decision log (gap)

Log one plain-English reason for every accept, rejection, state change and outcome (scan id, pair,
worker and reason as named in `docs/02` duty 8 and `questions/QUESTIONS.md` Q-31 part A). The exact
format is **not specified**: write the reasons, keep the fields in the config or code constants
described in words. No `decision_log.schema.json` is created. RESOLVED (Q-31 part A): the decision
log deliberately has no schema and is kept separate from the structured trading recommendation,
which has its own schema `schemas/trading_recommendation.schema.json` (Q-31 part B, CF-11, AT-35).

### Gates

- **Coin hunting** — five criteria (CH-01…CH-05) with the approved NR-18 numbers; cache the slow
  fields with their read times, refresh daily, confirm the Binance USDT listing, fail closed when a
  field is missing or stale. No vote, no indicator reading. [CH-06, NR-18]
- **News Watch-Dog, first version** — read the TradingView crypto news pages through Playwright at
  the named 5-minute default (APPROVED — Q-26), staying within 6 page loads per minute (rule SY-11,
  test AT-34); merge
  duplicates; classify new headlines with `schemas/news_alert.schema.json`; Level 2 blocks only the
  named coin and Level 3 pauses all signals until the owner clears it; Level 2 clears on owner
  action or after the 6-hour default (NR-26, Q-25). On a captcha, login wall or other hurdle raise
  `SessionProblem`, stop using the site and fail closed; never bypass (NW-05, Q-08 part 2). Record
  app/Telegram alert events; their visible delivery is Phase 3. [NW-01…NW-05]

### The three method workers

Read every value from TradingView through Playwright; the extraction method itself is **OPEN —
not implemented** pending the Phase 0 feasibility result (Q-10 / OI-16). Use closed UTC candles at
one shared `as_of` time. Emit a `vote.schema.json` object with one condition per check, `passed`
true only when fully true, evidence for replay, and short plain-English reasoning. Apply CF-06 and
CF-08: no partial credit, still true at release.

- `method-hidden-bullish` — HB-01 (two 1H pivot lows, lower price low with higher RSI low, RSI
  25–40 at both lows) and HB-02 (30m RSI strictly greater than 1H RSI). Keep the course name
  `hidden_bullish` and the standard name `regular_bullish_divergence` (C-02). Entry at the
  confirming close; E2/E3 from the Method 1 DCA settings. The exact 1D RSI band for E3 is
  **OPEN — not implemented** (Q-06 follow-up). [NR-02, NR-15, NR-16, PA-06, PA-07]
- `method-support-rsi` — SR-01 with the book's exact RSI values (NR-08), entry at the confirming
  close. Run only when the named PROPOSED flag is enabled; default disabled, flagged for review
  (Q-05 / OI-09). [NR-06, NR-07, NR-16]
- `method-engulfing-candle` — EN-01 (uptrend, demand zone, bullish engulfing), entry at the
  confirming close, method stop as `invalidation` and own target as information only. Run only when
  the named PROPOSED flag is enabled; default disabled. The uptrend timeframe is **OPEN — not
  implemented**, so no `buy` vote is emitted until the owner fixes it. [NR-04, NR-06, NR-07,
  NR-16, Q-05]

### Signal engine and Validator in shadow mode

Build E1 from the vote trigger price, E2/E3 as `watch` entries with their DCA checks, sizes
30/30/40, scalp TPs 1/2/3% and swing TPs 8/9/10%, at least three TPs per entry, Binance first in the
exchange list, a named 2-candle expiry parameter, and the disclaimer on every signal. Validate
against `schemas/signal.schema.json` plus explicit checks; reject with a reason on failure. Keep
every signal in shadow state — never `published` — and follow it to an outcome using closed UTC
candles. Report per method and per parameter set against the approved evidence targets; do not call
a method reliable early. [PR-01…PR-11, NR-16, NR-17, NR-22, SY-05, SY-06, SY-07, AT-14, AT-26]

### OPEN items handled in this phase

- Decision-log format: not specified (Q-31 part A) — log reasons, no schema; RESOLVED, no longer OPEN.
- Indicator extraction from TradingView/Coinglass: OPEN — not implemented (Q-10 / OI-16); Phase 0
  decides it. `AT-22` and `AT-13` stay flagged, not implemented (C-13, C-15).
- Browser throttle is rule SY-11 (APPROVED — Q-27/Q-32), test AT-34 — not an OPEN item.
- Engulfing uptrend timeframe and hidden-bullish E3 1D RSI band — not implemented. Q-28 is RESOLVED
  (15-minute UTC candle close starts the scan, no invented delay — AT-40). Q-17 / OI-14 is resolved
  (NR-23 5% max stop removed; FU-10 exact liquidation).
- PROPOSED scalp style for `method-support-rsi` and `method-engulfing-candle`: named configurable
  flags, stated default `disabled`, flagged for owner review (Q-05 / OI-09).

## Dependencies

- Phase 0: repository layout, single config file, logging, fixture-only test setup, Binance and CMC
  data layer, no-look-ahead harness, `llm-model-selftest`, and the owner-reviewed TradingView
  feasibility result. Indicator integration is finalised only after that review (Q-10).
- Model availability for AI classification and worker interpretation; no valid model → no signal
  (AT-29).
- Five schemas exist; the decision-log schema is absent by design (Q-31 part A), and the structured
  trading recommendation schema is `schemas/trading_recommendation.schema.json` (Q-31 part B, CF-11).
- PROPOSED defaults named and flagged; OPEN items absent or explicitly disabled.

## Exit criteria

- The acceptance tests for the two gates, the votes and shadow logging pass (AT-01…AT-08, AT-11,
  AT-12, AT-14, AT-26, AT-29…AT-32), with recorded fixtures only.
- Every vote validates against `schemas/vote.schema.json` and every signal against
  `schemas/signal.schema.json`; no signal is published as live.
- The trading recommendation validates against `schemas/trading_recommendation.schema.json` (AT-35).
- The decision log records a reason for every decision; it has no schema by design (Q-31 part A).
- Open items stay OPEN and are asked one topic at a time in `docs/10` order.
- Stop and wait for owner approval.

## Verification (against the spec)

- Each in-scope rule from `docs/11` has an implementation note and at least one fixture test under
  `docs/09`, cited with its rule ID and AT ID.
- Coin-hunting and news-gate outcomes, vote confirmation counts, code re-check rejection and
  scalp/swing separation are replayed from fixtures.
- Every confirmed signal has three take profits per entry, the disclaimer and shadow status.
- No log contains a key, cookie or token; the manual pause and the no-model case block signals.
- A human reviews the diff against `specs/phase-1/spec.md` before the phase is called done.
