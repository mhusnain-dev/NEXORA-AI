# 12. Runbook — how to bring the system up (plain English)

Status: **operating guide, not a source of new rules.** This document explains how to run what has
already been built. It adds no rule, threshold, price, endpoint, field or secret. The source of truth
stays `docs/01`…`docs/11`, `schemas/` and `source/Crypto_Trading_Study_Book_V2.md`. If anything here
disagrees with those, they win — log the difference in `docs/10` and `questions/QUESTIONS.md`.

Written 2026-11-20 after the Phase 5 gate was approved. All six phases are built and the recorded
tests pass (287). Nothing is live. Every step below that needs real data, access or infrastructure is
owned by the human and is `NOT RUN` until you do it. No result is invented here.

---

## 1. The rules that never change while running

| Rule | What it means in practice |
|---|---|
| Signals only | No order, no wallet, no withdrawal. The structured recommendation always has `no_auto_execution: true`. |
| Fail closed | Missing, stale or failed data, a session problem, a worker timeout, or no valid LLM model → no signal. Never guess a value. |
| TradingView is the source of truth | Values, states and chart levels are read from TradingView. Code only does risk and sizing maths on what it reads. No independent indicator engine. |
| Closed candles, UTC | Every reading is from a closed candle, evaluated "as of" that candle-close time. |
| Browser throttle | At most 6 page loads per minute (SY-11). Never bypass a captcha or site verification. |
| Read-only keys | The Binance key is read-only and IP-restricted. Secrets are environment variables only; the repo holds names, never values. |
| Disclaimer | Every signal carries the disclaimer and promises no profit. |
| Stop and ask | Do not publish a live signal or relax a vote without a separate owner decision. |

---

## 2. Environment variables (names only — you supply the values)

Set these as environment variables in the Railway dashboard (or in your local shell for development).
**Never put a value in a repo file, a log, a commit or a screenshot.** The canonical name list is in
`docs/07` and in `src/nexora/config/defaults.yaml` under `secret_env_names`.

| Name | Used for | Type |
|---|---|---|
| `NVIDIA_API_KEY` | LLM tasks | secret |
| `NVIDIA_BASE_URL` | LLM endpoint | secret/setting |
| `BINANCE_API_KEY` | read-only Binance access | secret (read-only, IP-restricted) |
| `BINANCE_API_SECRET` | read-only Binance access | secret (read-only, IP-restricted) |
| `CMC_API_KEY` | CoinMarketCap reference fields | secret |
| `TELEGRAM_BOT_TOKEN` | alerts | secret |
| `TELEGRAM_CHANNEL_ID` | shared alert channel | secret |
| `DISCORD_WEBHOOK_URL` | secondary alert fallback (NW-07) | secret |
| `DATABASE_URL` | PostgreSQL | secret |
| `REDIS_URL` | Redis | secret |
| `DASHBOARD_ADMIN_USER` | dashboard login | setting |
| `DASHBOARD_ADMIN_PASSWORD_HASH` | dashboard login | secret |
| `SESSION_STATE_DIR` | saved Playwright session files | setting |
| `SCAN_INTERVAL_MINUTES` | 15 (D09) | setting |
| `NEWS_INTERVAL_MINUTES` | 5 | setting |
| `APP_ENV` | shadow / deployment mode | setting |

Notes:

- CoinMarketCap is **not** the real-time price or indicator source. It supplies slow reference fields
  only (rank, supply, follower count, Fear & Greed). TradingView supplies live analytical data.
- The Binance key is for read-only data, not trading, and is one of the two read methods for the
  exact liquidation price under FU-10. The official tier source is still `OPEN` until recorded.
- The code reports each name only as "set" or "not set"; it never prints a value (AT-30).

If you want a local blank template, an untracked `.env.example` with names and empty values is safe —
but `.env*` is gitignored, so keep all real values out of the repository.

---

## 3. Bring-up steps, in order (each one is a gate)

Do them in this order. Do not skip ahead: later steps depend on earlier ones. Stop after each and
check the pass criteria before continuing.

### Step 1 — secrets and local run
Set the variables in section 2 in Railway, or locally for development. Keep the Binance key
read-only and IP-restricted. Confirm the env-name check passes (no missing, no invented names).
**Pass:** every documented name resolves as "set"; no value appears in any log.

### Step 2 — prove data extraction (do this first — it blocks everything else)
This is the real blocker (Q-10, OI-16; `EXTRACTION_STATUS = "OPEN — not implemented"`). Read
TradingView and Coinglass through Playwright and prove the readings are accurate on **at least 3
coins across at least 2 timeframes**. Record the raw readings. Use closed candles and the UTC
candle-close "as of" time. There is no independent indicator calculator and no tolerance — the proof
is about reading values correctly, not recalculating them. Draft records are in
`specs/phase-0/feasibility_report.md` and `discovery_report.md`.
**Pass:** an owner-reviewed extraction proof exists; the extraction method is no longer `OPEN`;
no arbitrary tolerance or silent substitution. Until then, no read-based signal can be trusted.

### Step 3 — record the remaining official sources
Two readers still fail closed because their official sources are not recorded:

- FU-10 exact liquidation: official Binance maintenance-margin tier data. Record the official
  address/fields into config during discovery — do not invent a URL, field, tier or formula. Set
  `futures_liquidation_source` once recorded; until then it is `null`/`OPEN` and the flagged 2×
  estimate (FU-04) is shown.
- CoinMarketCap: record the official source paths before its fields can be read.

**Pass:** each reader returns a recorded reading with evidence; nothing is invented.

### Step 4 — region and model checks
- Singapore region test: make one simple Binance call from that region (D20, PROPOSED). If it fails,
  report it and propose another region; never switch silently.
- NVIDIA self-test: measure the account's real rate limit and which models are usable. There is no
  pre-decided value. If no valid model is available, no signal is released.
**Pass:** the region result and the measured model/limit are recorded; no value is guessed.

### Step 5 — deploy and run in shadow mode
Deploy the six services in `docs/07` (`web`, `api`, `engine`, `browser`, `postgres`, `redis`). Keep
`APP_ENV` in shadow mode. In shadow mode the engine logs and follows every signal to its outcome and
publishes nothing live. The two evidence targets are approved: spot scalp **100 completed signals
and 4 weeks**, futures **100 and 4 weeks** (spot swing 50 and 12 weeks). No method is called reliable
before its target is reached. Keep browser reads within SY-11 and handle session expiry with a
`SessionProblem` alert.
**Pass:** the per-method shadow report shows counts and weeks; no method is marked reliable early.

### Step 6 — owner decision for live release (separate approval)
Present the shadow results and the flagged items. You decide pass levels. Only after a **separate
live-release authorisation** may a signal be published — still signals only, with the disclaimer and
no profit promise. Nothing in the build or this runbook grants that by itself.

---

## 4. The daily run, once brought up

| When | What happens |
|---|---|
| Just after each 15-minute UTC candle close (00/15/30/45) | A scan starts. All values are read from closed candles as of that close (SY-09, NR-01). |
| During the scan | Coin-hunting gate (CH-01…CH-06) → News Watch-Dog gate → the method workers for that market. |
| Confirmation | A signal needs 3 of the 4 futures votes (CF-05), or the spot scalp/swing rules. Every vote must be fully true and still true at release; the orchestrator re-checks key numbers in code (CF-06, CF-08). |
| Signal build | Risk/sizing maths from the values read; stop mandatory on futures; liquidation exact under FU-10 or the flagged estimate; every entry has at least 3 take profits. |
| After the signal | Loss Guard tracks stop hits, cooldown, no adding to a loser, and TP1 break-even. The structured recommendation has `no_auto_execution: true`. |
| Delivery | Private dashboard (SSE) and Telegram; Discord only if Telegram fails once (NW-07). Plain-English decision log kept separate from the recommendation. |

---

## 5. When something goes wrong (fail-closed actions)

| Problem | Action |
|---|---|
| Missing, stale or failed data | No signal. Record why. |
| Session expired / login wall / captcha | Raise `SessionProblem`, alert the owner, re-upload the session. Never bypass. |
| Worker times out or fails | Retry once, then record the failure; no signal from that worker. |
| No valid LLM model | No signal. |
| Official liquidation reading missing/stale/ambiguous | Show only the flagged FU-04 estimate; exact price stays hidden until verified. |
| More than 6 page loads/minute | Throttle; never exceed SY-11. |

---

## 6. What this runbook does not do

- It does not deploy, run a scan, read a live page, publish a signal or measure anything. All of that
  is `NOT RUN` until you perform and approve it.
- It invents no endpoint, URL, field, tier, parameter value or secret.
- It does not change any status label: PROPOSED items stay flagged; OPEN items stay not implemented;
  AT-22 and AT-13 stay flagged and unused (no independent indicator engine or tolerance).

---

## 7. References

- `docs/07_deployment_railway.md` — services, environment-variable names, sessions, operations.
- `docs/06_data_sources_and_tools.md` — data sources and the TradingView-as-source-of-truth rule.
- `docs/10_open_items_and_risks.md`, `questions/QUESTIONS.md` — OPEN items and owner decisions.
- `docs/11_traceability_matrix.md`, `docs/09_acceptance_tests.md` — rules and tests.
- `specs/phase-0/{feasibility_report,discovery_report}.md` — draft proof records (live work NOT VERIFIED).
- `SPINE.md` — what is done, what is open, and the exact current step.
