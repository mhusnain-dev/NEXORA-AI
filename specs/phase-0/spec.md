# Phase 0 specification — foundations, discovery and TradingView feasibility

Status: planning artifact. Inherits `specs/constitution.md` and the owner's Q-10 architectural
decision (recorded in `questions/QUESTIONS.md`, conflicts C-13…C-16). This spec says **what** and
**why**; `specs/phase-0/plan.md` says how; `specs/phase-0/tasks.md` lists the ordered work.

## Why

Nothing may be built on an assumed indicator engine. The owner decided that the real TradingView
web app, driven through Playwright, is the analytical source of truth. Phase 0 must prove this is
workable before any indicator agent is built, and must lay the foundations the later phases reuse.
NVIDIA is the AI brain; our agents read and interpret TradingView information and apply the
owner's documented rules. Code calculates risk/sizing maths from the values it reads; it never
replaces TradingView's indicators. [C-13, C-14, C-15; SY-01, SY-03]

## What is in scope

1. Repository layout, one configuration file holding all parameters (defaults from `docs/04`),
   logging, and a test setup using recorded fixtures only. Every PROPOSED value is a named,
   configurable parameter with its stated default; OPEN items are not implemented.
2. Data layer for Binance and CoinMarketCap. Slow fields are cached with their read time. Binance
   keys are read-only, IP-restricted, and live only in environment variables. [SY-02]
3. Back-test and shadow harness that replays history candle by candle with no look-ahead, using
   closed candles in UTC evaluated "as of" a candle-close time; raw data is stored per vote. [NR-01]
4. `llm-model-selftest` working: at first start and daily, list the models available to the NVIDIA
   key, test each candidate for plain chat, tool calling and image input, save the result and the
   measured rate limit, and recommend a model per role. The key is never printed or logged.
   With no valid model, no signal is released. [SY-10, AT-29, AT-30, OI-18]
5. TradingView feasibility investigation across eight areas: chart symbols and exchanges; current
   and historical candles; selected timeframes; actual indicator values and states; indicator
   settings; drawing tools and their chart levels; information rendered through Canvas/WebGL;
   screenshots and visual chart interpretation.
6. Extraction approaches tested in a legitimate order: DOM / accessible elements → visible
   interface and data panels → screenshots with vision interpretation → other account-permitted
   interfaces. Never assume ordinary DOM selectors expose everything. Never bypass access controls
   or account restrictions. On any captcha or hurdle, alarm the owner, stop using the site, and
   fail closed (raise `SessionProblem`). [SY-03, NW-05]
7. Proof of concept on at least three coins and two timeframes with multiple required indicators,
   including actual TradingView screenshots and the corresponding extracted information. An
   existing reference is Bitstamp BTCUSD, 1H, 17 Nov 2026. Show the correct symbol, exchange,
   timeframe, candles and indicator outputs are identified.
8. Discovery reports: CoinMarketCap plan fields; the Binance announcements source; how TradingView
   and Coinglass pages can be read; whether Binance is reachable from the Railway region.
   Browser page loads are throttled to at most six per minute — rule SY-11 (APPROVED, Q-27/Q-32),
   test AT-34.
9. Log the Q-10 conflicts (C-13…C-16) and keep unresolved technical decisions OPEN.
10. Repository layout (task A1): `pyproject.toml`, `src/nexora/` with `config/`, `logging_config/`,
   `browser/`, `data/`, `harness/` and `selftest/`, plus `tests/` with recorded fixtures in
   `tests/fixtures/`. Structure details are in `plan.md`.

## What is out of scope

- No independent indicator-calculation engine as a replacement for TradingView, and no silent
  substitution of an independently calculated value or invented indicator state. [C-13, C-14]
- No arbitrary RSI/MACD/price tolerance. Data-extraction accuracy and independent-calculation
  tolerance are kept separate; the second is relevant only if a TradingView output cannot be read
  at all, in which case the limitation is documented and alternatives investigated. [C-13, C-15]
- No trading-method code, no signal engine, no order placement, wallet or withdrawal. [SY-01]
- No implementation of any OPEN item.

## Acceptance criteria

- Each of the eight investigation areas has a documented finding.
- PoC artifacts (screenshots plus extracted data) exist for at least three coins and two timeframes,
  with extraction accuracy and failure cases recorded.
- Data-extraction accuracy is proven; no arbitrary tolerance and no silent substitution was
  introduced.
- The feasibility deliverable lists what is reliably accessible, what needs screenshot
  interpretation, what cannot be accessed, the failure cases, account/platform limitations, and a
  recommended implementation approach.
- Repository layout, single config file, logging, test setup, Binance + CMC data layer, the
  no-look-ahead harness and `llm-model-selftest` all exist and pass their static checks.
- No log output contains an API key, cookie or token. [AT-30]
- With no valid LLM model, no signal is released. [AT-29]
- A human has reviewed the feasibility deliverable against this spec before the phase is called
  done. Only then are indicator integration finalized and indicator agents built.

## Requirements trace

This phase directly supports rules SY-01, SY-02, SY-03, SY-10, NR-01, NW-05 and the Q-10
architectural decision. `AT-22` (indicator values matching a TradingView reference within a
tolerance) is **flagged, not implemented** here: it assumes an independent calculation that the
owner rejected. It is replaced by the extraction-accuracy proof above and left for the owner to
decide (see `questions/QUESTIONS.md`, conflict C-13). `AT-13` (Binance fallback rating) is likewise
flagged, not implemented, because its calculated rating would conflict with TradingView being the
source of truth.

## References

- `specs/constitution.md` — principles and phase gate.
- `specs/phase-0/plan.md` — investigation, PoC and deliverables.
- `questions/QUESTIONS.md` — Q-10 decision; conflicts C-13…C-16; OI-16, OI-18, OI-19 (OI-11 is
  resolved under Q-22; Q-32 is resolved as rule SY-11 with test AT-34).
- `docs/08_roadmap_and_phases.md` — Phase 0 outline (the tolerance exit is superseded by C-15).
- `docs/04_numeric_rules_draft.md` — the single config file's defaults (NR-01…NR-26).
- `docs/09_acceptance_tests.md` — AT-29, AT-30; AT-22/AT-13 flagged above.
