# Phase 0 plan — foundations, discovery and TradingView feasibility

Owner-approved 2026-11-19. Inherits `specs/constitution.md` and the Q-10 architectural decision
(recorded in `questions/QUESTIONS.md`, conflicts C-13…C-15).

## Goal (why)
Prove that the real TradingView web app can serve as the analytical source of truth through
Playwright, before any indicator agent is built. NVIDIA is the AI brain; our agents read and
interpret TradingView information and apply the owner's documented rules. Code calculates
risk/sizing maths from the values it reads; it does not replace TradingView's indicators.

## Investigation — how Playwright can reliably access (8 areas)
1. Chart symbols and exchanges.
2. Current and historical candlestick data.
3. Selected timeframes.
4. Actual indicator values and states.
5. Indicator settings and configurations.
6. Drawing tools and their resulting chart levels.
7. Information rendered through Canvas/WebGL.
8. Screenshots and visual chart interpretation.

## Extraction approaches to test (legitimate only)
DOM / accessible elements → visible interface and data panels → screenshots with vision
interpretation → other account-permitted interfaces. Never assume ordinary DOM selectors expose
everything. Never bypass access controls or account restrictions. On any captcha or hurdle:
alarm the owner, stop using the site, fail closed (raise `SessionProblem`).

## Proof of concept
- ≥3 different coins, ≥2 timeframes, multiple required indicators.
- Actual TradingView chart screenshots plus the corresponding extracted information.
- Existing reference: Bitstamp BTCUSD, 1H, 17 Nov 2026.
- Demonstrate the system identifies the correct symbol, exchange, timeframe, candles and
  indicator outputs.

## Feasibility deliverable (documented)
- What is reliably accessible.
- What requires screenshot-based interpretation.
- What cannot currently be accessed.
- Extraction accuracy and failure cases.
- Account or platform limitations.
- Recommended implementation approach.

## Two concepts kept separate
- **Data-extraction accuracy** — did the system correctly read what TradingView displays?
- **Independent-calculation tolerance** — only relevant if a TradingView output cannot be read at
  all. Document the limitation and investigate alternatives. No arbitrary RSI/MACD/price
  tolerances; no silent substitution of an independently calculated value or invented state.

## Other Phase 0 work (unchanged from docs/08)
- Repository layout, one config file for all parameters (defaults from docs/04), logging, test setup.
- Data layer for Binance and CoinMarketCap.
- Back-test and shadow harness that replays history candle by candle with no look-ahead.
- `llm-model-selftest` working.
- Discovery reports: CoinMarketCap plan fields, Binance announcements source, how TradingView and
  Coinglass pages can be read, Binance access from the Railway region.
- Owner review of numeric rules — done (all NR-01…NR-26 approved; NR-23's 5% max stop later removed under Q-17 part 2).

## Exit criteria
- TradingView feasibility PoC delivered and owner-reviewed.
- Extraction accuracy proven on ≥3 coins / ≥2 timeframes; limitations documented.
- No arbitrary indicator tolerances and no silent substitution introduced.
- Then, and only then, finalize indicator integration and build indicator agents.
- Unresolved technical decisions stay OPEN.

## Verification (against the spec)
- Each of the 8 investigation areas has a documented finding.
- The PoC artifacts (screenshots + extracted data) exist for ≥3 coins and ≥2 timeframes.
- A human has reviewed the feasibility deliverable against this plan before the phase is called done.
