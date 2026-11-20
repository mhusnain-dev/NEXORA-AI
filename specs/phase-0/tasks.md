# Phase 0 tasks — foundations, discovery and TradingView feasibility

Ordered, small and testable. Derived from `specs/phase-0/spec.md` and `plan.md`. Stop and wait for
the owner's approval at the phase gate. No production application code in the planning pass; these
tasks describe the work to be built in the implementation pass.

## A. Foundations

- [ ] A1. Create the repository layout (services, config, schemas, tests, docs). Cite the layout in
  the spec. Test: directories and placeholder files exist. [constitution]
- [ ] A2. Create one configuration file holding every parameter, with defaults from `docs/04`
  (NR-01…NR-26). PROPOSED values are named parameters with their stated default; OPEN items are
  absent or explicitly disabled. No number is inline in code. Test: config matches `docs/04`.
  [NR-01…NR-26]
- [ ] A3. Set up logging that never emits an API key, cookie or token, with keys read only from
  environment variables. Test: AT-30. [SY-02, AT-30]
- [ ] A4. Set up the test harness to use recorded fixtures only, never live data, with a test for
  every rule that has a `docs/11` entry. Test: fixture directory present; no live network in tests.
  [constitution, docs/09]

## B. Data layer and harness

- [ ] B1. Binance public data reader (rank listing, exchange info, announcements source) with no
  secret needed for public calls; read-only, IP-restricted key support for later balance reads.
  Test: recorded exchange-info fixture parsed. [SY-02]
- [ ] B2. CoinMarketCap reader for rank, supplies and follower (star) count, with the plan fields
  discovery report. Slow fields cached with their read time. Test: recorded CMC fixture parsed.
  [CH-01…CH-05, NR-18]
- [ ] B3. Back-test/shadow harness replaying history candle by candle, closed candles only, UTC,
  evaluated "as of" a candle-close time, with no look-ahead and raw data stored per vote. Test: a
  replay never reads a future candle. [NR-01]
- [ ] B4. `llm-model-selftest`: list models from the NVIDIA key, test chat/tool-call/image input,
  save result and measured rate limit, recommend a model per role, never print the key. Test: AT-29,
  AT-30; no model → no signal. [SY-10, AT-29, AT-30, OI-18]
- [ ] B5. Runtime gate OI-18 / Q-20 (measurement, not a decision — do not re-ask, no value is
  pre-decided): with the owner's NVIDIA key supplied as an env var at deployment, run `llm-model-selftest`
  **at first start and daily**, record the real measured rate limit with its timestamp and the actual
  usable models, and size the job queues from that measured value. Do not substitute the documented
  30–40 requests/minute report. The self-test mechanism is APPROVED (D03, Q-20); its parameters
  (`selftest_interval_hours` = 24) stay named configurable values. No valid model → no signal. Test:
  AT-29, AT-30; a recorded run stores a measurement, never a key. [OI-18, Q-20, SY-10, AT-29, AT-30]

## C. TradingView feasibility investigation

- [ ] C1. Investigate symbols and exchanges: how Playwright identifies the correct pair and
  exchange. Finding recorded for area 1. [Q-10, C-13]
- [ ] C2. Investigate current and historical candle access. Finding for area 2. [Q-10, NR-01]
- [ ] C3. Investigate timeframe selection (at least two timeframes). Finding for area 3. [Q-10]
- [ ] C4. Investigate indicator values and states actually shown. Finding for area 4. [Q-10, C-13]
- [ ] C5. Investigate indicator settings/configurations. Finding for area 5. [Q-10]
- [ ] C6. Investigate drawing tools and their resulting chart levels. Finding for area 6. [Q-10]
- [ ] C7. Investigate information rendered through Canvas/WebGL. Finding for area 7. [Q-10]
- [ ] C8. Investigate screenshots and visual chart interpretation. Finding for area 8. [Q-10]
- [ ] C9. Test extraction approaches in order: DOM/accessible → visible panels → screenshot vision
  → other account-permitted interfaces. On any captcha/hurdle, alarm the owner, stop and fail
  closed; never bypass. Page loads ≤6/min. Test: throttling and SessionProblem recorded.
  [SY-03, NW-05]
- [ ] C10. Build the PoC on ≥3 coins and ≥2 timeframes with multiple indicators. Save actual
  TradingView screenshots and the extracted data side by side, including the Bitstamp BTCUSD 1H
  17 Nov 2026 reference. Test: artifact counts met. [Q-10]

## D. Deliverables and gate

- [ ] D1. Write the feasibility deliverable: what is reliably accessible, what needs screenshot
  interpretation, what cannot be accessed, extraction accuracy, failure cases, account/platform
  limits, recommended approach. Keep extraction accuracy separate from calculation tolerance.
  [C-13, C-15]
- [ ] D2. Write the discovery reports: CMC plan fields, Binance announcements source, TradingView
  and Coinglass read method, Binance access from the Railway region. [OI-16, OI-19]
- [ ] D3. Confirm the numeric rules were reviewed by the owner (done — recorded in
  `questions/QUESTIONS.md`); NR-23's 5% max stop distance was later REMOVED (Q-17 part 2). [OI-13]
- [ ] D4. Log remaining conflicts and questions (C-13…C-16; AT-22/AT-13 flagged). The browser
  throttle is rule SY-11 (Q-32), test AT-34 — not an open question. Test: `questions/QUESTIONS.md`
  and `docs/10` updated.
- [ ] D5. Owner reviews the feasibility deliverable against the spec. Only then finalize indicator
  integration and build indicator agents. **Phase gate — stop and wait for approval.**

## Not implemented in this phase

- Any indicator agent, independent indicator engine, arbitrary tolerance, or silent substitution
  of a calculated value [C-13, C-14].
- Runtime gates, not decisions (tracked, executed with owner-supplied values at the stated phase):
  OI-18 / Q-20 (measurement via task B5) and OI-19 / Q-19 (region test + secrets, Phase 0/4). Do not
  pre-decide or invent their values.
- OPEN item: OI-16 (partly resolved: Playwright is the tool; extraction method still OPEN). OI-11 is
  resolved (Q-22). `AT-22` and `AT-13` are flagged, not implemented.
