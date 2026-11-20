# Phase 3 plan — web app, Telegram and Loss Guard

Owner-approved 2026-11-19. Inherits `specs/constitution.md` and the Q-10 architectural decision
(recorded in `questions/QUESTIONS.md`, conflicts C-13…C-15). This is a planning pass only — no
production application code. The technology choices below (Next.js/FastAPI, server-sent events / SSE)
are APPROVED (Q-21).

## Goal (why)

Make the engine's signals and safety decisions visible to the owner and deliver them in real time,
then finish the two continuous services that protect every signal: the News Watch-Dog and the Loss
Guard. Exit is one end-to-end replayed scan whose signal appears on the dashboard and in Telegram.
TradingView stays the analytical source of truth; Playwright is the browser layer; NVIDIA is the AI
brain. Code calculates risk/sizing maths from the values it reads and never replaces TradingView's
indicators. [SY-01, SY-03, SY-04, SY-05, SY-07; Q-10]

## Components / structure (built in the implementation pass)

- **Dashboard pages (web app, `docs/02`, `docs/07`).** Live signals; Signal detail (proof per vote);
  News alerts and caution level; Open signals (Loss Guard); Performance (Validator); Settings and
  health (key status, session status, manual pause). Login required, signals private. Real-time
  updates via server-sent events (SSE, APPROVED — Q-21). No `docs/11` rule ID exists for the UI itself — kept
  as a described component, not a fabricated ID. Manual pause stops new signals at once. [SY-01;
  AT-32]
- **Notifier (`support-notifier`).** Sends new signal, DCA result, news alert, withdrawn signal,
  session expired, system error and blind-trade step alerts (BT-05) to Telegram and the app. Bot is
  channel admin; token and channel id are env-var secrets, never logged. On failure, retry once
  (`telegram_send_retries` = 1, NR-27, owner-specified) then fall back to a Discord webhook (NW-07)
  with a plain-English "Telegram delivery failed" note; endpoint from official docs at
  implementation. [NW-04, NW-05, NW-07, BT-05, NR-27, SY-02; AT-10, AT-12, AT-43, AT-44, AT-30]
- **News Watch-Dog (`gate-news-watchdog`).** Continuous headline check, classify to
  `schemas/news_alert.schema.json`, dedupe, three levels, caution mode broadcast through the
  orchestrator. [NW-01…NW-05, CF-02; NR-26; AT-09, AT-10, AT-11]
- **Loss Guard (`support-loss-guard`).** Reads open signals and read-only Binance fills; runs the
  loss steps and the watch-level re-checks; uses `method-price-action` DCA checks (PA-06, PA-07)
  as inputs. [LG-01…LG-06, FU-08, PR-04, PR-09, PA-06, PA-07, SY-02; NR-22, NR-24; AT-17…AT-21]
- **Signal engine / Validator hand-off.** Signal detail proof and the Performance page consume the
  existing signal records; the signal schema stays the contract. [SY-05, SY-07, PR-08; AT-14,
  AT-26, AT-31]

## Approach — by subsystem

### Web app and Telegram
1. Build the six pages behind login; keep all user-facing text simple English and never promise
   profit. [SY-01, SY-07; AT-31]
2. Push updates with server-sent events (SSE; technology APPROVED — Q-21). Show a signal only if it passes
   the engine's gates; the UI never decides confirmation.
3. Route every notifier message through `support-notifier`; validate the recipient setup from
   environment variables only (token and channel id never logged). [NW-04, NW-05, SY-02; AT-30]
4. Manual pause button sets the orchestrator flag that stops new signals. [AT-32]

### Session problems and caution
5. On any session expiry, login wall, captcha or other hurdle: raise `SessionProblem`, alarm the
   owner, stop using the site, show a pop-up with sound, send the Telegram alert, and stop
   dependent workers from voting. Never bypass verification. [NW-05, SY-03, SY-04; AT-12; Q-08]
6. Keep the Level 3 pop-up with sound behind the named configurable flag `level3_popup_sound`
   (default on), APPROVED (OI-20/Q-24). Level 3 signal pause (NW-03) is APPROVED and implemented.
   [NW-03, NW-06]
7. Broadcast caution mode from the orchestrator to every worker; Gate 2 news must pass before a
   signal is released. [CF-02, NW-01…NW-03]

### News Watch-Dog
8. Check headlines on the documented interval (default 5 minutes from `NEWS_INTERVAL_MINUTES`;
   interval APPROVED — Q-26). Suppress duplicates before creating an alert. [NW-01; AT-11]
9. Apply the levels: Level 1 show in app; Level 2 block one coin's new signals and mark its open
   signals, clear on owner action or after 6 hours with no new related headline (NR-26 APPROVED);
   Level 3 pause all new signals until the owner clears them. Send app and Telegram alerts for
   Levels 2 and 3. [NW-01…NW-04; NR-26; AT-09, AT-10]
10. Never present a news level as a fact about the market — it is a caution signal, not a trade
    rule. [NW-01]

### Loss Guard
11. On spot -1%: re-check setup and news, send "watch". On spot -3%: run the DCA checks
    (PA-06 7-point on 4H, PA-07 6-point on 1D) and send "buy now" or "skip". [LG-01, LG-02,
    PA-06, PA-07; AT-19]
12. On a filled DCA entry: compute the weighted average and derive the new take profits from it;
    display is PROPOSED (PR-09). After DCA-2: remind to hold until recovery and keep watching
    news. [LG-03, LG-04, PR-09; AT-18]
13. Watch entries: E2/E3 are `watch` levels (PR-04). When price is within 0.2% (NR-22), re-run the
    DCA checks and send "buy now" or "skip". [PR-04, PA-06, PA-07; NR-22; AT-17]
14. Futures after-the-fact states only: stop hit → close at planned loss, apply the 24-hour
    cooldown to coin and direction (NR-24), never suggest adding to the loser (FU-08); after TP1 →
    move stop to break-even. The stop *value* is Phase 5; there is no 5% stop-distance cap (NR-23
    removed under Q-17), and exact liquidation is FU-10 (Phase 5). None is implemented here.
    [LG-05, LG-06, FU-08; NR-24; AT-20, AT-21]

### End-to-end replay
15. Replay a recorded scan fixture through confirmation; publish the signal to the dashboard and
    Telegram via the notifier. Validate against `schemas/signal.schema.json`, require the disclaimer
    (SY-07) and at least three take profits per entry (PR-08). Run in shadow mode (SY-05): no live
    signal; follow the signal to its outcome. [SY-05, SY-07, PR-08; AT-14, AT-26, AT-31]
16. Confirm fail-closed paths with the recorded fixture: no valid LLM model, stale/failed data, or a
    timed-out worker yields no signal; manual pause yields no new signal. [SY-03; AT-29, AT-28,
    AT-32]

## Dependencies

- Phases 1 and 2 supply the orchestrator, signal engine, Validator, method workers and the browser
  service; Phase 3 consumes their records and events, not a new indicator engine (Q-10). [SY-05]
- Read-only Binance key (env var) for Loss Guard fills; Telegram token/channel id (env vars); no
  secret is printed or logged. [SY-02; AT-30]
- Env var names from `docs/07`: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `DASHBOARD_ADMIN_USER`,
  `DASHBOARD_ADMIN_PASSWORD_HASH`, `SESSION_STATE_DIR`, `NEWS_INTERVAL_MINUTES`, `SCAN_INTERVAL_MINUTES`,
  `APP_ENV`. Values are secrets owned by the owner.
- `schemas/news_alert.schema.json`, `schemas/vote.schema.json`, `schemas/signal.schema.json` and
  `schemas/trading_recommendation.schema.json` are the contracts. Decision-log format is not
  specified (Q-31 part A) — no schema invented.
- Recorded fixtures only (candles, headlines, page captures, signal records); never live data.

## Exit criteria

- Dashboard pages, login, real-time updates, session pop-up with sound, Level 3 proposed flag and
  manual pause exist in the run-through. [AT-32]
- Telegram delivery works for all six message types with no secret in any log. [NW-04, NW-05;
  AT-12, AT-30]
- News Watch-Dog passes Levels 1–3, dedupe and caution broadcast. [NW-01…NW-05; AT-09, AT-10,
  AT-11]
- Loss Guard passes the loss steps and the 0.2% watch re-checks. [LG-01…LG-06, PR-04, PR-09,
  FU-08; NR-22, NR-24; AT-17…AT-21]
- One replayed scan → signal appears on dashboard and in Telegram, shadow only, disclaimer present,
  ≥3 take profits per entry. [SY-05, SY-07, PR-08; AT-14, AT-26, AT-31]
- PROPOSED and OPEN items stay flagged; nothing invented; human reviewed the run-through.

## Verification (against the spec)

- Every acceptance criterion in `specs/phase-3/spec.md` has a recorded-fixture run-through or a
  manual check that has been performed.
- No rule ID, NR ID, AT ID or skill folder name is fabricated; the UI/login gap and Q-31 are
  recorded in words, not given invented IDs or numbers. The notifier retry gap is resolved under
  Q-35 (NR-27 `telegram_send_retries` = 1, NW-07 Discord fallback — owner-specified count, endpoint
  from official docs at implementation, no invented URL/field). NR-23's 5% stop distance was removed
  and exact liquidation approved under Q-17 (FU-10), both belonging to Phase 5.
- A human has reviewed the diff against the spec before the phase is called done. **Stop and wait
  for owner approval.**
