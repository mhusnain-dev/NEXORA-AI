# Phase 0 draft feasibility report — live verification pending

**Status: DRAFT.** This is not the final feasibility deliverable. Phase gate task D5 is **not** passed.
No TradingView or Coinglass page was opened in this pass, no session was used, and no screenshot was
captured. Anything that needs a live page is marked **NOT VERIFIED** rather than guessed. Nothing in
this report substitutes an independently calculated indicator value for a TradingView reading.

## 1. What was actually built and checked in this pass

| Item | Evidence |
|---|---|
| Repository layout, single config file, logging, fixtures-only test setup | `pyproject.toml`, `src/nexora/`, `tests/`; `python3 -m pytest -q` → 27 passed |
| Every numeric default in one file, with rule ID and status | `src/nexora/config/defaults.yaml` (NR-01…NR-27); `tests/test_config.py` compares IDs to `docs/04` |
| Secret-safe logging | `src/nexora/logging_config/redaction.py`; `tests/test_logging_redaction.py` (AT-30) |
| Binance public reader from recorded fixtures | `src/nexora/data/binance.py`; `tests/test_binance.py` |
| CoinMarketCap reader + slow-field cache with read time | `src/nexora/data/cmc.py`; `tests/test_cmc.py` |
| No-look-ahead replay on closed UTC candles, raw data kept | `src/nexora/harness/replay.py`; `tests/test_replay.py` |
| Model self-test mechanism (first start + daily, measured rate, no valid model → no signal) | `src/nexora/selftest/model_selftest.py`; `tests/test_selftest.py` (AT-29, AT-30) |
| Page-load throttle and session-failure primitive | `src/nexora/browser/`; `tests/test_throttle.py` (AT-34) |

These are static/fixture checks only. They prove the foundations exist; they do **not** prove that
TradingView can be read.

## 2. The eight investigation areas (tasks C1–C8)

| # | Area | Planned legitimate method | Status |
|---|---|---|---|
| 1 | Symbols and exchanges | Read the chart page's own data with the owner's logged-in session; identify pair and exchange from the page | NOT VERIFIED |
| 2 | Current and historical candles | Capture the page's network responses; use displayed candles only; closed UTC candles (NR-01) | NOT VERIFIED |
| 3 | Timeframes | Select at least two timeframes on the chart and record how the page exposes them | NOT VERIFIED |
| 4 | Indicator values and states | Read the values/states the page actually shows; never calculate a substitute | NOT VERIFIED |
| 5 | Indicator settings | Read the settings panel from the page | NOT VERIFIED |
| 6 | Drawing tools and chart levels | Read the levels drawn on the chart from the page | NOT VERIFIED |
| 7 | Canvas/WebGL information | Determine which of areas 2–6 exist only as rendered pixels | NOT VERIFIED |
| 8 | Screenshots and visual interpretation | Screenshot as last choice after DOM/network reads; use a vision model chosen by the self-test | NOT VERIFIED |

No finding is recorded for any area because no page was read. Task C1–C8 remain open.

## 3. Extraction approach (task C9)

The approved order is: DOM / accessible elements → visible interface and data panels → screenshots
with vision interpretation → other account-permitted interfaces. The supporting primitives exist:
`PageLoadThrottle` enforces ≤6 page loads/minute (SY-11, AT-34) and `SessionProblem` stops page use
on a login wall or verification request (SY-03, NW-05). **The live extraction test has not run.**
No captcha or verification bypass exists in the code.

## 4. Proof of concept (task C10)

**Not started.** A valid PoC needs at least three coins, two timeframes, multiple required indicators,
actual TradingView screenshots paired with the extracted data, and the Bitstamp BTCUSD 1H
17 Nov 2026 reference. None of these artifacts exist in this repo. They will not be invented.

## 5. Failure cases and limitations recorded so far

- Login wall, verification request or block → `SessionProblem`, stop page use, alert the owner, fail closed.
- Missing, stale or failed data → no signal (SY-03). Unreviewed official addresses stay `null` in config and fail closed rather than being guessed.
- No valid model from the NVIDIA self-test → no signal (AT-29).
- Rate-limit header/counter name is not specified in the docs; config lists are empty until discovery; no value is substituted.
- Canvas/WebGL accessibility, account limits and region reachability are unknown until the live test.
- Task A4 asks for a test per `docs/11` rule (99 IDs). The fixtures-only harness is in place and the Phase 0 rules have tests, but the full per-rule test matrix is not complete; it is added as each rule is implemented in its phase. No 99-rule coverage is claimed here.

## 6. Provisional recommended approach (from the approved Q-10 decision)

Use the real TradingView web app through Playwright with the owner's saved session. Prefer the page's
own DOM and network responses; use screenshots only where information is rendered as pixels. Keep
data-extraction accuracy separate from independent-calculation tolerance: there is no arbitrary
RSI/MACD/price tolerance and no silent substitution (C-13, C-14, C-15). Finalise indicator
integration only after the owner reviews this report against the spec.

## 7. What must happen before this can be final

1. Owner logs in by hand on their own computer and uploads the Playwright storage state to the protected browser volume.
2. Run tasks C1–C10 and save the real screenshots and extracted data.
3. Fill in the discovery report (`specs/phase-0/discovery_report.md`) from official documentation and the real region test.
4. Owner reviews this report against `specs/phase-0/spec.md` (task D5). Only then are indicator agents built.
