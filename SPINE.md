# SPINE — NEXORA planning repo resume point

**Last updated:** 2026-11-20 (OpenCode session — Phase 5 gate cleared; PR #8 merged into `main`; all six phases built; owner-authorized frontend pass built and browser-verified in `web/`). **Read this file first at the start of every session.**

This repo began as a **PLANNING repo**: specs, 28 skills, a roadmap, questions and schemas. On
2026-11-20 the owner explicitly authorised an implementation pass. Phase 0 foundations, the Phase 1
core pipeline, Phase 2 remaining spot methods, Phase 3 delivery/safety, the Phase 4 code-side
deployment preparation and the Phase 5 futures build now live in `src/nexora/` with recorded-fixture
tests in `tests/`; the planning docs remain the source of truth. There is still **no trade execution and no secret** in the repository.
Throw-away planning harnesses live in `/tmp/opencode/`; they only test planning rules.

---

## 1. How to use this file

1. Read this file and `AGENTS.md` before any edit.
2. Work on **one** open topic at a time, in `docs/10` order. Never choose silently.
3. After each topic: run the validators in §6, update this file and the docs, then **STOP** and wait
   for the owner's approval before the next topic.
4. Every rule needs an ID in `docs/11_traceability_matrix.md`, a source and status, and at least one
   test in `docs/09_acceptance_tests.md`. Every numeric term needs an NR ID from `docs/04`.
5. All defaults live in **one config file**, never inline.

---

## 2. Hard invariants (never break)

- **Signals only.** No order placement, wallet or withdrawal. `no_auto_execution: true` is required
  in the structured recommendation (`schemas/trading_recommendation.schema.json`).
- Exchange priority is **exactly** Binance → Bybit → Bitget → OKX.
- Never invent a trading rule, threshold, price, tier, URL, endpoint, data field, cadence or secret.
  Missing information → `not_ready` / `UNVERIFIED` and fail closed.
- Missing, stale or failed data, a timed-out worker, or no valid LLM model → **no signal**.
- A vote counts only if **every** condition is fully true at release time; the orchestrator re-checks
  key numbers in code and rejects a failed vote. AI can never override a failed check.
- Every entry (spot **and** futures) has **≥3 take profits**. A futures signal without a stop is invalid.
- Secrets live **only** in environment variables (names in `docs/07`); never print, log or commit them.
  Binance keys are read-only and IP-restricted.
- Playwright: **≤6 page loads/minute** (SY-11). Never bypass captchas or verification.
- Status labels: COURSE (study book), APPROVED (owner), PROPOSED (named configurable parameter with
  stated default + owner flag, never hard-coded), OPEN (do not implement — draft and ask).
- TradingView (Playwright) is the analytical source of truth for indicator values and levels; code
  only does risk/sizing maths on values it reads. No independent indicator engine.
- Data hygiene: closed candles, UTC, evaluated as of a candle-close time; recorded fixtures only.
- Write all user-facing text in **simple English**. Never promise or imply profit.
- Decision logging (plain English, no schema) stays **separate** from the structured trading
  recommendation. There is no `schemas/decision_log.schema.json`.

---

## 3. Done ledger (do not redo)

| Topic | Owner gate | Rule IDs / artefacts | Tests |
|---|---|---|---|
| Q-31 decision log vs recommendation | Owner resolved | Plain-English decision log unchanged (no schema). New `schemas/trading_recommendation.schema.json`, rule `CF-11` (APPROVED), confidence always `not_available`, `not_ready` + `missing_fields`, `no_auto_execution: true` | `AT-35` |
| OI-06 part 2 (Q-14) | Owner resolved | `GA-08` (APPROVED): official Binance Monitoring Tag / delisting pages via Playwright, base-asset check, evidence, per-scan cache, fail-closed UNVERIFIED | `AT-36` |
| OI-07 (Q-15) | Owner resolved | `BT-02` (APPROVED): owner supplies exactly five explicit prices per pair in config; no derived/suggested step; $200 × 5 = $1000; no vote (`CF-10`), no stop | `AT-37` |
| OI-07 extra workflow asks | Logged, not implemented | `OI-21` / `Q-33`, `OI-22` / `Q-34`, `OI-23` / `Q-35` added as OPEN; no criteria, cadence or delivery rule invented | — |
| OI-14 part 2 (Q-17) | Owner resolved | NR-23 `stop_max_pct` **removed** — no stop-distance cap; book's 5% is risk per trade (`FU-02`) | `AT-39` |
| OI-14 part 3 (Q-17) | Owner resolved | `FU-10` (APPROVED): exact position liquidation price from official Binance maintenance-margin tier data; two alternative read methods inside the rule — Playwright/official docs (default) or read-only Binance API key (`futures_liquidation_read_method` = `playwright` / `binance_readonly_api`); evidence, per-scan cache, modular layer, fail-closed UNVERIFIED → flagged PROPOSED 2× estimate (`FU-04`), no threshold relaxed. CoinGlass heatmap is separate market-wide input under `NR-13`; CoinMarketCap has no liquidation field | `AT-38` |
| OI-18 / OI-19 (Q-20 / Q-19) | **No design decision needed** | Reclassified as runtime gates (see §4). Owner decisions already logged; values come only from Phase 0/4 measurement and deployment. Nothing invented or stored in repo | `AT-29`, `AT-30` |
| Q-28 (scan-start candle) | Owner resolved | Scan starts just after the **15-minute UTC candle close** (00, 15, 30, 45 past the hour); no invented delay or other timeframe. `SY-09` and `NR-01` updated | `AT-40` |
| OI-21 (Q-33) investment-pair scan | Owner resolved | "Requirements of investments" = existing coin-hunting gate `CH-01`…`CH-06`; no criterion invented. Blind-trade scan emits a shortlist only — no derived price (`BT-02` unchanged), no vote (`CF-10` unchanged), no ladder/alert until five owner steps exist. New rule `BT-03` (APPROVED). Uses `skill-creator-pro` (verified) to embed the decision into the skill | `AT-41` |
| OI-22 (Q-34) "never sleeps" monitor | Owner resolved | Always-on ladder-monitor worker (deployment property, not a trading rule); checks price steps only at each 15-minute UTC candle close via existing `SY-09`/`NR-01` cadence and closed candles. No new cadence, no unclosed-price polling, no change to `SY-11`/`NR-01`. New rule `BT-04` (APPROVED) | `AT-42` |
| OI-23 (Q-35) Telegram step alerts | Owner resolved | One alert per step actually touched at the 15-minute UTC candle close (reconciles Q-34), sent to the existing shared `TELEGRAM_CHANNEL_ID` — no new field. New rule `BT-05` (APPROVED). Retry once (`telegram_send_retries` = 1, `NR-27`, owner-specified, no invented backoff), then Discord webhook fallback with a plain-English "Telegram delivery failed" note — new rule `NW-07` (APPROVED); only new field is env-var name `DISCORD_WEBHOOK_URL` in docs/07. Endpoint from official docs at implementation | `AT-43`, `AT-44` |
| Phase 2 implementation (owner-authorized) | **G4 cleared, built; STOP at G1** | Browser session/reading path (page-data-first, session problems fail closed, extraction OPEN), nine remaining spot workers (price action, VI, sentiment, gains, blind trade, two swing, consolidation, order-block trades), four support workers (liquidity, market context, exchange listing, risk sizing), CF-08 checkers for all new conditions, named Phase 2 config params (PROPOSED flags default disabled) | `AT-02`, `AT-03`, `AT-07`, `AT-12`, `AT-14`, `AT-16`, `AT-23`, `AT-24`, `AT-25`, `AT-34`, `AT-36`, `AT-37` (AT-22/AT-13 flagged, not used) |
| Phase 3 implementation (owner-authorized) | **E5 cleared; built** | Login-gated six-page dashboard with SSE, shared event bus, notifier with retry/Discord fallback, full News Watch-Dog, Loss Guard and end-to-end recorded replay; config version `phase-3-delivery-and-loss-guard-1` | `AT-09`…`AT-12`, `AT-14`, `AT-17`…`AT-21`, `AT-26`, `AT-28`…`AT-32`, `AT-43`, `AT-44` (AT-22/AT-13 flagged; DCA-2 band OPEN) |
| Phase 4 implementation (owner-authorized, code-side) | **E5 cleared; built; STOP at F1** | Six-service Railway manifest (docs/07/Q-21, SSE), env-name-only handling, runtime-gate tracker with all live gates NOT RUN, `can_publish_live()` always False, per-method shadow report needing count **and** period, deployment report with no-secret-in-logs check. Config version `phase-4-railway-shadow-1` | `AT-26`…`AT-32`, `AT-35` via the existing engine/validator; new `tests/test_phase4_deployment.py` (12 tests). Live deploy/region/secrets/4-week run NOT RUN |
| Phase 5 implementation (owner-authorized) | **F1 cleared; built; gate approved; PR #8 merged** | Four futures voters (`method-fut-insider-trend-bearish`, `method-fut-hidden-bearish`, `method-fut-rsi-extremes`, `method-fut-vi-ema-cross`) with schema-valid proof; short-direction 3-of-4 confirmation and CF-08 checkers; futures stop/risk/sizing arithmetic (no stop-distance cap); FU-10 exact liquidation via both read methods with evidence/per-scan cache and flagged FU-04 fallback; released futures short signal + Loss Guard. Config version `phase-5-futures-1`. TradingView stays source of truth; extraction method, 5m/1m RSI and the unclosed Insider Trend candle stay OPEN | new `tests/test_phase5_futures.py` (25 tests) plus the existing suite; `python3 -m pytest -q` → **287 passed**. Live 4-week shadow run / Railway gates still NOT RUN |

| Frontend implementation (owner-authorized, `web/` only) | **Built; browser-verified** | New Vite + React + TypeScript + Tailwind v4 app in `web/`: seven destinations with Orchestrator as HOME, Forest Noir tokens/config, centralized 28-role roster, lazy-loaded procedural Three.js stage with 2D/WebGL-failure fallback, and honest `NOT CONNECTED` / `UNAVAILABLE` / `NOT RUN` / `NOT PUBLISHED` states. Uses only the real `/events?after=N` SSE contract; no JSON API, live value, vote or result invented. No trading rule, schema, backend file, test or validation script changed. `npm run build` passes; all seven routes and mobile/tablet/desktop layouts checked in Chromium; axe audit 0 violations. Owner-supplied `Frontend_Design/NEXORA.png` could not be viewed by the current model, so the master prompt text is the visual source of truth | `python3 -m pytest -q` → **287 passed**; `python3 /tmp/opencode/validate_q31.py` → **ALL VALIDATION CHECKS PASSED** |

Review notes are appended in `docs/11_traceability_matrix.md` (sixth through twelfth reviews).

---

## 4. Open items — exact state and order

### A. Still need an owner decision (one topic at a time)

**None.** All owner decision topics are resolved (Q-28, OI-21, OI-22, OI-23 and the earlier groups).
The `docs/10` OPEN table is empty. OI-18/OI-19 stay runtime gates (§4B), not decisions.

**Order:** no owner topic remains. Do not invent new questions or reopen resolved ones. OI-18/OI-19
become active only at their runtime phase (Phase 0 measurement / Phase 4 Telegram wiring) with values
measured or supplied by the owner.

### B. Runtime gates — no owner decision pending (do not re-ask)

- **OI-18 / Q-20:** the account's real NVIDIA rate limit and usable models are a **measurement** from
  `skills/llm-model-selftest` (mechanism APPROVED under D03/Q-20). No value is pre-decided. Explicit
  build task `specs/phase-0/tasks.md` B5 (first start + daily, record measured limit, size queues).
  Happens in Phase 0. No valid model → no signal.
- **OI-19 / Q-19:** Singapore region test result and the actual secret values (NVIDIA, Binance
  read-only, CMC, Telegram bot token/channel id, Discord webhook URL `DISCORD_WEBHOOK_URL`, Playwright
  session files). Singapore stays the first attempt (D20, PROPOSED); if it fails, report and propose
  another region — never switch silently. Explicit build tasks: `specs/phase-0/tasks.md` D2 (region
  discovery) and `specs/phase-4/tasks.md` A4 (region result) / A5 (secret wiring). Secrets supplied at
  deployment as env vars / uploaded session state; never in the repo.
- **Discord fallback (NW-07, from Q-35):** explicit build task `specs/phase-3/tasks.md` A7 (retry once
  then Discord webhook, plain-English failure note, endpoint from official docs at implementation).

### C. Conflicts / flags kept visible

- `C-01`, `C-12`…`C-16` recorded in the docs; `AT-22` and `AT-13` stay flagged and are **not** used as
  passing tests (no independent indicator engine, no arbitrary tolerance).
- PROPOSED parameters kept flagged, not promoted: FU-04, FU-05, FU-06, FU-09, NR-15, GA-07, SE-04.
- Phase 3 flags kept visible: PR-09 average-TP **display** is PROPOSED (`loss_guard_weighted_average_display`
  default `disabled`); DCA-2 1D RSI band is `OPEN — not implemented` (E3 is never a validated buy);
  NW-03 Level 3 clear rule is PROPOSED (owner-only clear, never automatic). Level 3 pop-up with sound
  (`level3_popup_sound`) is APPROVED and default on — a named flag, not a review flag. No docs/11 rule ID
  exists for the dashboard UI, so it is described in words, never invented.
- `R-12`: the skill's leverage-derivation step needs an account value that Q-18 forbids; Phase 1
  uses the named `futures_leverage` default and the approved cap. Derivation stays **not implemented**.

---

## 5. Where to start right now

1. **No owner decision topic remains** (§4A is empty). The design pass is complete for all owner
   questions. Do not invent new questions or reopen resolved ones.
2. Phase 0 is built and merged (PR #3, base `3c6fc13`); Phase 1 core pipeline is built and merged
   (PR #4, base `36dd1da`, G4 cleared); Phase 2 is built and merged (PR #5, base `17bd4ef`, G1 cleared).
   Phase 3 is built on branch `feature/phase-3-implementation`: login-gated dashboard with SSE, shared
   state/event bus, notifier with retry/Discord fallback, full News Watch-Dog, Loss Guard and
   end-to-end recorded replay, built and merged (PR #6, E5 cleared). Phase 4 code-side deployment prep
   is built on branch `feature/phase-4-deployment`. Draft deliverables are
   `specs/phase-0/feasibility_report.md` and `specs/phase-0/discovery_report.md`.
3. **Phase gate D5 — STOP (still open).** Live TradingView/Coinglass work (C1–C10), the Singapore
   region test, the NVIDIA measurement, and secret/session wiring need owner access; they are marked
   NOT VERIFIED or not run. Do not fabricate screenshots, findings or values. Runtime gates stay as
   build tasks: OI-18/Q-20 (B5), OI-19/Q-19 (D2, phase-4 A4/A5), NW-07 (phase-3 A7).
4. **Phase gate G4 — CLEARED.** Owner merged PR #4 and approved proceeding to Phase 2.
5. **Phase gate G1 (Phase 2) — CLEARED.** Owner approved the Phase 2 result ("go ahead"); Phase 3
   implementation is authorized and built.
6. **Phase gate E5 (Phase 3) — STOP (new).** Phase 3 is code-complete and recorded-fixture-tested
   (250 tests pass), but indicator/chart extraction stays `OPEN — not implemented` (no
   TradingView/Coinglass reading is fabricated), the current unclosed Insider Trend candle stays OPEN
   (C-16), and the DCA-2 1D RSI band stays `OPEN — not implemented` (E3 is never a validated buy).
   AT-22/AT-13 stay flagged, not implemented. Present the replayed dashboard/Telegram result, the
   flagged PROPOSED/OPEN items and the not-specified items to the owner; owner cleared E5 ("go ahead").
   All PROPOSED params stay default-disabled and flagged; no live data, key, cookie or session in the repo.
7. **Phase gate F1 (Phase 4) — CLEARED.** Owner cleared F1 ("please go ahead") and merged PR #7;
   Phase 5 implementation is authorized and built. Phase 4 live gates (Railway deploy, Singapore region
   test, real secrets/sessions, NVIDIA measurement, 4-week shadow run) stay `NOT RUN` / owner-owned.
8. **Phase gate F1.5 (Phase 5) — CLEARED.** Owner approved the futures design ("go ahead") and PR #8
   was merged into `main`. All six roadmap phases are built and recorded-fixture-tested (287 tests
   pass). Phase 5 is the **final** phase; there is no Phase 6 in `roadmap/ROADMAP.md`. Remaining work is
   owner-owned runtime gates only — the live spot and futures 4-week shadow runs, Railway deploy,
   Singapore region test, real secrets/sessions, NVIDIA measurement and the exact TradingView/Coinglass
   extraction method — all `NOT RUN` / `OPEN`, none fabricated. Indicator extraction, 5m/1m RSI and the
   unclosed Insider Trend candle (C-16) stay OPEN; AT-22/AT-13 stay flagged, not implemented. All
   PROPOSED params stay flagged. **No live signal may be published** until the owner supplies the
   runtime infrastructure, proves extraction accuracy and separately authorises live release.

---

## 6. Validation commands

Run from `/home/dev-logs/Desktop/tr_bot` after every topic:

```
python3 /tmp/opencode/validate_q31.py          # IDs, traceability, cross-references, stale wording
python3 /tmp/opencode/test_recommendation_schema.py   # AT-35 / CF-11
python3 /tmp/opencode/test_ga08_source.py            # GA-08 / AT-36
python3 /tmp/opencode/test_bt02_steps.py             # BT-02 / AT-37
python3 /tmp/opencode/test_fu10_liquidation.py       # FU-10 / AT-38 / AT-39, both read methods
python3 /tmp/opencode/test_bt03_scan.py              # BT-03 / AT-41, coin-hunting shortlist only
python3 /tmp/opencode/test_bt04_monitor.py           # BT-04 / AT-42, always-on 15-min-close monitor
python3 /tmp/opencode/test_q35_alerts.py             # BT-05 / NW-07 / NR-27 / AT-43 / AT-44
python3 /tmp/opencode/test_build_plan_gates.py       # OI-18 measurement, OI-19 wiring, NW-07 build task
python3 -m pytest -q                                 # Phase 0–5 recorded-fixture tests
```

Last run (2026-11-20, after Phase 5 build): validator + all planning harnesses passed;
`python3 -m pytest -q` → **287 passed**. No failures. Original Phase 1 compliance review found 11
findings; all were resolved against the source-of-truth docs/schemas/skills:

1. votes now carry the full proof (rule IDs, conditions, evidence, skill version) for replay (CF-07).
2. `valid_until` is copied from the worker-task `deadline`, not invented from the scan interval.
3. `confirm()` requires fresh release-time readings; missing readings fail closed (AT-05).
4. CF-08 re-check verifies config-owned thresholds, so a vote cannot carry its own looser values.
5. Level 2 news timeout restarts on any later related headline, at any level (NR-26).
6. Level 2 marking transitions open signals to `blocked_by_news` (AT-09).
7. Validator parameter set uses config version + skill versions + config values, not `default` (F5).
8. Removed the inline price tolerance; an equal-to-entry take profit is not reported (AT-35).
9. Futures leverage uses the named PROPOSED default and approved cap; account-based derivation is
   `not implemented` and logged as R-12 (no formula invented).
10. C-02 course/standard names stay in `reasoning` (the vote schema has no `notes` field).
11. A documented no-vote (disabled worker / OPEN reading) is fail-closed and not retried; only a
    failed or timed-out worker is retried once (CF-06).

AT-22 and AT-13 stay flagged, not implemented. Indicator extraction stays OPEN; no live signal in the repo.

Phase 5 added recorded fixtures `tests/fixtures/phase5/futures_readings.json` and
`tests/fixtures/phase5/liquidation.json`, and `tests/test_phase5_futures.py` (25 tests). The exact
liquidation source stays `null`/OPEN in the shipped config, so `Config.require` fails closed until
official Binance tier data is discovered and recorded; the tests exercise both read methods with an
injected recorded source. `Config.overlay()` changes values but not statuses, so an OPEN value cannot
be silently promoted. A lazy import in `support/liquidity.py` removed a `support` → `workers` →
`support` circular import exposed when the support package is imported first.

Repo-wide stale-wording rules live in `/tmp/opencode/validate_q31.py`. When a new item is resolved,
add its IDs to the known-ID set and add stale patterns for the wording that must disappear.

---

## 7. File map

- Ground rules: `AGENTS.md`, this file.
- Truth order: `docs/01_project_brief.md` (owner decisions) → `source/Crypto_Trading_Study_Book_V2.md`
  (trading knowledge) → other `docs/` and `schemas/`.
- Operating guide: `docs/12_runbook.md` — plain English, no new rules; lists the env-var names, the
  gated bring-up steps (extraction proof first, then sources, region/model, shadow, live decision),
  the daily run flow and the fail-closed actions. All live steps stay owner-owned / NOT RUN.
- Decisions and open questions: `questions/QUESTIONS.md`; open items and risks: `docs/10`.
- Rule IDs: `docs/11`; numeric rules: `docs/04`; tests: `docs/09`; skills: `docs/03` + `skills/<name>/`.
- Phases: `specs/phase-0` … `specs/phase-5` (`spec.md`, `plan.md`, `tasks.md` each), `roadmap/ROADMAP.md`.
- Deployment and secrets: `docs/07` (names only).
- Phase 0 implementation: `src/nexora/` (config, logging, data, harness, selftest, browser), `tests/`
  (recorded fixtures only), `pyproject.toml`, `specs/phase-0/{feasibility_report,discovery_report}.md`.
- Phase 1 implementation: `src/nexora/gates/` (coin hunting, News Watch-Dog), `src/nexora/workers/`
  (hidden bullish, support/RSI, engulfing), `src/nexora/orchestrator/` (confirmation, recheck, decision
  log, collection, scheduler, CF-11 recommendation), `src/nexora/signals/` (shadow engine, lifecycle),
  `src/nexora/storage/`, `src/nexora/schemas.py`, `src/nexora/validator.py`, `tests/test_phase1_*.py`.
- Phase 2 implementation: `src/nexora/browser/reading.py` (page-data-first reading path,
  `EXTRACTION_STATUS` OPEN), `src/nexora/support/` (liquidity, market context, exchange listing, risk
  sizing), nine new files in `src/nexora/workers/`, `src/nexora/orchestrator/recheck_phase2.py`
  (CF-08 checkers for the new condition names), `tests/test_phase2_*.py`.
- Phase 3 implementation: `src/nexora/web/` (login + six SSE dashboard pages), `src/nexora/delivery/`
  (event bus, SSE frames, shared DashboardState), `src/nexora/notifier/` (messages + app/Telegram/Discord
  delivery with retry-once and fallback), `src/nexora/news/` (News Watch-Dog service),
  `src/nexora/loss_guard/` (DCA checks, loss steps, cooldown), `src/nexora/replay/` (end-to-end
  recorded replay), `tests/test_phase3_*.py`.
- Phase 4 implementation (code-side): `src/nexora/deployment/` (`services.py` six-service manifest,
  `environment.py` names-only env handling, `readiness.py` runtime gates with every live item NOT RUN,
  `reports.py` plain-English shadow/deployment reports), `tests/test_phase4_deployment.py`. No live
  deploy, region test, secret or shadow run is performed in the repo.
- Phase 5 implementation: four voters in `src/nexora/workers/fut_*.py` registered in
  `FUTURES_WORKERS`; `src/nexora/orchestrator/recheck_phase5.py` (CF-08 checkers for futures
  conditions); `src/nexora/support/futures_risk.py` (stop/risk/leverage maths) and
  `src/nexora/support/liquidation.py` (FU-10 exact source, two read methods, evidence, per-scan
  cache, flagged FU-04 fallback); futures wiring in `confirmation.py` and `signals/engine.py`;
  config keys and `phase-5-futures-1` version in `src/nexora/config/defaults.yaml`; recorded
  fixtures in `tests/fixtures/phase5/` and tests in `tests/test_phase5_futures.py`. Extraction,
  5m/1m RSI and the unclosed Insider Trend candle stay OPEN; no live futures signal is published.
- GitHub remote: `https://github.com/mhusnain-dev/NEXORA-AI` (private, default branch `main`). This
  planning repo is published through pull requests; never commit secrets, cookies or session files.

---

## 8. Change log

- 2026-11-19 — created after Q-31, OI-06 part 2, OI-07, OI-14 parts 2-3 and the OI-14 source
  clarification were completed and validated. OI-18/OI-19 recorded as runtime gates, not decisions.
- 2026-11-19 — OI-18/OI-19 classified as runtime gates; Q-28 resolved by owner (15-minute UTC candle
  close starts the scan, no invented delay) with SY-09/NR-01 updated and AT-40 added.
- 2026-11-19 — `skill-creator-pro` verified (valid, exit 0) and chosen over base `skill-creator`.
  OI-21/Q-33 resolved by owner: blind-trade scan reuses coin hunting (CH-01…CH-06), shortlist only;
  new rule BT-03 (APPROVED) and test AT-41 added across docs, skills, specs and validator.
- 2026-11-19 — OI-22/Q-34 resolved by owner: "never sleeps" = always-on ladder-monitor worker
  checking steps only at the 15-minute UTC candle close via SY-09/NR-01; no new cadence or unclosed
  polling. New rule BT-04 (APPROVED) and test AT-42 added across docs, skills, specs and validator.
- 2026-11-20 — OI-23/Q-35 resolved by owner: one alert per step touch at the 15-minute candle close
  (BT-05/AT-43) to the shared Telegram channel; retry once (NR-27 `telegram_send_retries` = 1, no
  invented backoff) then Discord webhook fallback with a plain-English reason (NW-07/AT-44); only new
  field is env-var name `DISCORD_WEBHOOK_URL` in docs/07. Phase 3 retry gap closed. The D14
  owner-extension (Discord fallback) was logged per the conflict rule in `docs/01` D14, `docs/10`
  R-11 and `questions/QUESTIONS.md`. All owner topics resolved; STOP for owner approval called at
  the gate.
- 2026-11-20 — Folded the remaining runtime gates and the Discord fallback into the build plan as
  explicit tasks in `specs/`: phase-0 B5 (OI-18 measurement) and D2, phase-3 A3/A4/A7 (BT-05, NW-07,
  Discord webhook), phase-4 A4/A5 (OI-19 region + secrets), plus spec/plan wording. No values invented;
  gates still need owner-supplied measurement/access at their phase.
- 2026-11-20 — Published the planning repo to `mhusnain-dev/NEXORA-AI` via pull request `feature/planning-repo-baseline`
  → `main`; added `README.md` and the GitHub remote note in §7. No secrets committed.
- 2026-11-20 — Owner authorised implementation. On `feature/phase-0-implementation` built Phase 0
  foundations: single config (NR-01…NR-27), secret-safe logging, SY-11 throttle, SessionProblem,
  Binance/CMC fixture readers, no-look-ahead replay, fail-closed model self-test; 27 pytest tests pass.
  Draft discovery and feasibility reports mark all live page/region work NOT VERIFIED. Stop at gate D5.
- 2026-11-20 — Independent review fixes before PR #3: CMC now enforces the configured refresh age by
  default and records a missing follower count as page-read-required; the self-test no longer gates
  signals on vision (SKILL.md step 6/8); NR-15's PROPOSED bearish RSI values moved out of approved
  numeric rules into named PROPOSED parameters; throttle built from config; fixed klines provenance;
  documented the A4 full rule-test gap. 32 tests pass.
- 2026-11-20 — Owner merged PR #3; built Phase 1 core pipeline on `feature/phase-1-implementation`:
  gates, three method workers, confirmation (manual pause AT-32, release-time truth AT-05, code
  re-check), 15-minute UTC scheduler, shadow signal engine, CF-11 recommendation, validator and plain
  decision log. Config version bumped to `phase-1-core-pipeline-1`; futures parameters named to the
  skills (`futures_tp_close_pct`). An independent compliance review found 11 findings; all resolved
  against the source-of-truth docs/schemas/skills (vote proof, deadline-based vote lifetime,
  fail-closed release check, config-owned CF-08 re-check, NR-26 timeout, AT-09 news marking, F5
  parameter sets, AT-35 tolerance removal, R-12 leverage note, C-02 names in reasoning, CF-06 retry
  scope). 88 recorded-fixture tests pass; all planning harnesses pass. Indicator extraction stays
  OPEN; stop at gate G4 for owner review.
- 2026-11-20 — Owner cleared G4 ("merged, go ahead"); built Phase 2 on `feature/phase-2-implementation`:
  browser session/reading path (page-data-first, hurdles fail closed, extraction OPEN), nine remaining
  spot workers, four support workers, CF-08 checkers for every new condition and an upgraded shared
  support check, and named Phase 2 config params (PROPOSED flags default disabled, `sentiment_rsi_heatmap_max`
  gives the book's RSI-25 one config home). `WORKERS` stays the Phase 1 three-worker catalogue;
  `PHASE2_WORKERS` and `ALL_METHOD_WORKERS` are the new catalogues; blind trade never votes (CF-10).
  180 recorded-fixture tests pass; validator and all planning harnesses pass. Indicator extraction and
  the unclosed Insider Trend candle (C-16) stay OPEN; AT-22/AT-13 stay flagged. Stop at phase gate G1.
- 2026-11-20 — Owner cleared G1 ("go ahead"); built Phase 3 on `feature/phase-3-implementation`:
  login-gated six-page dashboard with SSE (Q-21), shared event bus and DashboardState, notifier for all
  six message types plus BT-05 step alerts with single retry (NR-27) and Discord fallback (NW-07),
  full News Watch-Dog (L1/L2/L3, NR-26 timeout, owner-only L3 clear), Loss Guard (LG-01…LG-06, PA-06
  7-point / PA-07 6-point DCA checks, NR-22 watch arrival, NR-24 cooldown, no futures sizing), and an
  end-to-end recorded replay that fails closed on pause/no-model/stale/timed-out worker/news. Config
  version bumped to `phase-3-delivery-and-loss-guard-1`; the four PROPOSED/OPEN display items stay
  flagged (PR-09 display default-disabled; DCA-2 1D RSI band OPEN — not implemented; NW-03 clear rule
  PROPOSED; no UI rule ID invented). 250 recorded-fixture tests pass; validator and all planning
  harnesses pass. Indicator extraction, C-16 and the DCA-2 band stay OPEN; AT-22/AT-13 stay flagged.
  Stop at phase gate E5 for owner review.
- 2026-11-20 — Owner approved the Phase 5 gate ("go ahead"); PR #8 merged into `main`. Phase 5 is
  the final roadmap phase, so all design/build work is complete. No Phase 6 exists. Only owner-owned
  runtime gates remain (live spot/futures 4-week shadow runs, Railway deploy, Singapore region test,
  real secrets/sessions, NVIDIA measurement, exact indicator extraction) — all `NOT RUN`/`OPEN`, none
  fabricated. No live signal published. STOP; owner supplies runtime infrastructure and a separate
  live-release authorisation before any signal goes live.
- 2026-11-20 — Owner cleared F1 ("please go ahead") and merged PR #7; built Phase 5 futures on
  `feature/phase-5-futures`: four futures voters with schema-valid proof, short-direction 3-of-4
  confirmation with CF-08 code re-check, futures stop/risk/leverage arithmetic (no stop-distance cap,
  NR-23 5% removed), FU-10 exact liquidation by both read methods with evidence and a per-scan cache
  plus the flagged PROPOSED 2x fallback, and released futures short signals with Loss Guard. Config
  version bumped to `phase-5-futures-1`; the VI timeframe is the named PROPOSED `fut_vi_ema_timeframe`
  = `15m` (Q-11), the RSI-extremes timeframe is 15m only (Q-12), the Bullish long mirror is a flagged
  parameter (Q-03), "ST Bearish" is ignored (Q-04), and the exact liquidation source stays OPEN until
  official data is recorded. R-13 logged and stale "VI timeframe OPEN" wording corrected. A circular
  import in the support package was fixed with a lazy guard import. 287 recorded-fixture tests pass;
  validator and all planning harnesses pass. Indicator extraction, 5m/1m RSI and the unclosed Insider
  Trend candle stay OPEN; AT-22/AT-13 stay flagged. No live futures signal, secret or shadow run — Stop
  at the Phase 5 gate.
- 2026-11-20 — Owner cleared E5 ("go ahead"); built the Phase 4 **code-side** deliverables on
  `feature/phase-4-deployment`: six-service Railway manifest from `docs/07` (Q-21, SSE, no
  trading-action service), environment-variable **names only** handling, a runtime-gate tracker with
  every live gate `NOT RUN`, `can_publish_live()` always False, a per-method shadow report requiring
  both the signal count and the minimum period (AT-27) with no win-rate or profit promise, and a
  deployment report with an AT-30 no-secret-in-logs check. Config version bumped to
  `phase-4-railway-shadow-1` with the topology recorded as APPROVED/PROPOSED named params. 262
  recorded-fixture tests pass; validator and all planning harnesses pass. Railway deployment, the
  Singapore region test, real secrets/sessions, NVIDIA measurement and the 4-week shadow run are
  owner-supplied runtime gates and were NOT RUN — no result was fabricated. Indicator extraction,
  C-16, the DCA-2 band and the NW-03 clear rule stay flagged; AT-22/AT-13 stay flagged. Stop at F1.
