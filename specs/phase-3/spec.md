# Phase 3 specification — web app, Telegram and Loss Guard

Status: planning artifact. Inherits `specs/constitution.md` and the owner's Q-10 architectural
decision (recorded in `questions/QUESTIONS.md`). This spec says **what** and **why**;
`specs/phase-3/plan.md` says how; `specs/phase-3/tasks.md` lists the ordered work. This is a
planning pass only — no production application code.

## Why

Phases 1 and 2 produce votes and signals inside the engine. Phase 3 is the first time a human sees
them: a login-protected dashboard, real-time updates and Telegram delivery. It also completes the
two continuous safety services the earlier phases only started — the News Watch-Dog (all three
levels plus caution mode) and the Loss Guard (loss steps and watch-level re-checks). Every signal
still obeys the mission: signals only, fail closed, no secrets in logs, simple English, and an
owner who can pause everything at any time. TradingView stays the analytical source of truth;
nothing in this phase replaces it with an in-code calculation. [SY-01, SY-03, SY-04, SY-07;
NW-01…NW-05, LG-01…LG-06]

## What is in scope

1. **Dashboard (web app).** Pages: Live signals; Signal detail (proof per vote); News alerts and
   caution level; Open signals (Loss Guard); Performance (Validator); Settings and health (key
   status, session status, manual pause). Login is required; signals are private. Real-time updates
   by server-sent events (SSE). The technology choice (Next.js/FastAPI, SSE) is APPROVED (Q-21).
   There is **no `docs/11` rule ID for the dashboard UI or login** — described in words here, not
   given a fabricated ID. [SY-01; AT-32; Q-21]
2. **Session-problem pop-up with sound.** A TradingView/Coinglass session problem, login wall or
   verification question raises `SessionProblem`: a pop-up with a sound in the app, the same alert
   in Telegram, and dependent workers stop voting. On any captcha or hurdle the owner is alarmed,
   the site is not used further, and the system fails closed — never bypass. [NW-05, SY-03, SY-04;
   AT-12; Q-08]
3. **Telegram delivery.** The `support-notifier` sends: new signal, DCA result, news alert,
   withdrawn signal, session expired, system error, plus blind-trade step alerts (BT-05, one per
   step touched at the 15-minute UTC candle close — no "every moment" spam). The bot must be an
   admin of the channel. The bot token and channel id are secrets held only in environment variables
   (`docs/07`); they are never printed or logged. On a failed send, retry once
   (`telegram_send_retries` = 1, NR-27, owner-specified, no invented backoff), then fall back to a
   Discord webhook whose message states in plain English that Telegram delivery failed and that is
   why it appears there (NW-07); the endpoint is from official docs at implementation, and only the
   env-var name `DISCORD_WEBHOOK_URL` is added in `docs/07`. [NW-04, NW-05, NW-07, BT-05, NR-27,
   SY-02; AT-10, AT-12, AT-43, AT-44, AT-30]
4. **Full News Watch-Dog with the three levels and caution mode.** Runs continuously; classifies
   new headlines against `schemas/news_alert.schema.json`; suppresses duplicate headlines.
   Level 1 shows in the app. Level 2 blocks the coin's new signals and marks its open signals;
   it ends when the owner clears it or after 6 hours with no new related headline (NR-26,
   APPROVED). Level 3 pauses all new signals market-wide and stays until the owner clears it
   (NW-03; the clear rule itself is PROPOSED). Level 2 and Level 3 alerts appear in the app and in
   Telegram. Caution mode is broadcast by the orchestrator to every worker, and Gate 2 news must
   pass before any signal is released. [NW-01…NW-05, CF-02; NR-26; AT-09, AT-10, AT-11]
5. **Level 3 pop-up with sound — APPROVED (OI-20 / Q-24).** Implement as a named, configurable flag
   `level3_popup_sound` (default on), not as a hard-coded rule. The Level 1/2 behaviour and the Level 3
   signal pause are APPROVED and are implemented regardless. [NW-03, NW-06, OI-20, Q-24]
6. **Loss Guard — loss steps.** Follows open signals and the owner's real fills through the
   read-only Binance key. Spot down 1%: re-check the setup and news, send a "watch" message
   (LG-01). Spot down 3%: run the DCA checks and send "buy now" or "skip" (LG-02). After a DCA
   buy: show the new weighted average and the take profits recalculated from that average (LG-03,
   PR-09). After DCA-2 is used: remind to hold until recovery and keep watching the news (LG-04).
   Futures stop hit: close at the planned loss and apply the 24-hour cooldown to that coin and
   direction (LG-05, NR-24). Futures after TP1: move the stop to break-even (LG-06). There is
   never a suggestion to add to a losing futures trade (FU-08). [LG-01…LG-06, FU-08, PR-09, SY-02;
   NR-24; AT-18, AT-19, AT-20, AT-21]
7. **Loss Guard — watch-level re-checks.** Entries 2 and 3 are `watch` entries (PR-04). When price
   arrives within 0.2% of a watch level (NR-22), the Loss Guard re-runs the DCA checks (the
   7-point check on 4H and the 6-point check on 1D) and sends "buy now" or "skip". [PR-04, PA-06,
   PA-07; NR-22; AT-17]
8. **End-to-end replayed run.** From a recorded scan fixture, through confirmation, to a signal
   shown on the dashboard and in Telegram. Uses recorded fixtures only, never live data. The
   signal validates against `schemas/signal.schema.json`, carries the disclaimer (SY-07), and every
   entry has at least three take profits (PR-08). The run follows shadow mode (SY-05): no signal
   is published as live, and the manual pause stops new signals (AT-32). [SY-05, SY-07, PR-08;
   AT-14, AT-26, AT-31, AT-32]

## What is out of scope

- No production application code in this planning pass — the files describe work to be built in the
  implementation pass.
- No order placement, wallet or withdrawal. No suggestion to add to a losing futures trade.
  [SY-01, FU-08]
- No Railway deployment, monitoring, backups or shadow-run evidence targets — those are Phase 4
  (SY-08, SY-06).
- No futures method workers, futures signal sizing/stop calculation or futures take-profit rules —
  those are Phase 5. Phase 3 only handles the *after-the-fact* Loss Guard states (LG-05, LG-06,
  FU-08) using recorded signal fixtures. [AT-20, AT-21]
- No independent indicator engine, no arbitrary indicator tolerance and no silent substitution of a
  TradingView value or state. TradingView remains the source of truth. [SY-04; C-13, C-14]
- No invented retry count for notifier delivery — the count is owner-specified (1, NR-27) and the
  Discord fallback comes from official docs at implementation (no invented URL/field). No invented
  Level 3 pop-up default, and no implementation of futures stop/liquidation values here (NR-23 5% max
  stop removed; FU-10 exact liquidation belongs to Phase 5).
- No secrets in code, logs or the repository; no copied third-party content. [SY-02; AT-30]

## Acceptance criteria

- Each dashboard page exists behind a login; a human can open it in a recorded run-through. There
  is no rule ID for the UI — checked against this spec, not a fabricated ID. [SY-01]
- Session problem: given a TradingView login wall, a pop-up with sound appears, a Telegram alert is
  sent, dependent workers stop voting, and the owner is alarmed. Captcha/hurdle is never bypassed.
  [NW-05, SY-03, SY-04; AT-12; Q-08]
- Fail closed: missing, stale or failed data, a timed-out worker, or no valid LLM model produces no
  signal. [SY-03; AT-29, AT-12]
- No log output contains an API key, cookie, token, the Telegram bot token or the channel id.
  [SY-02, AT-30]
- News: Level 2 blocks one coin's new signals and marks its open signals without affecting other
  coins; Level 3 pauses all new signals and alerts in app and Telegram until the owner clears it;
  a duplicate headline creates no second alert. [NW-01…NW-04, CF-02; NR-26; AT-09, AT-10, AT-11]
- Level 3 pop-up with sound is present behind the named configurable flag `level3_popup_sound`
  (default on); it is APPROVED (OI-20/Q-24), not a review flag. [NW-03, NW-06]
- Watch arrival at 0.2% re-runs the DCA checks and yields "buy now" or "skip". [PR-04, PA-06,
  PA-07; NR-22; AT-17]
- A filled DCA entry shows the weighted average and take profits calculated from it. [LG-03,
  PR-09; AT-18]
- Spot at -1% sends a "watch" message; spot at -3% runs the DCA checks. [LG-01, LG-02; AT-19]
- A futures stop hit applies the 24-hour cooldown to that coin and direction and never suggests
  adding to the loser; after TP1 the stop moves to break-even. [LG-05, LG-06, FU-08; NR-24;
  AT-20, AT-21]
- Manual pause on: no new signal is released. [AT-32]
- End-to-end replayed scan → signal on the dashboard and in Telegram passes with recorded fixtures;
  the signal validates against `schemas/signal.schema.json`, has the disclaimer, and every entry has
  at least three take profits. Shadow mode: nothing is published live. [SY-05, SY-07, PR-08;
  AT-14, AT-26, AT-31]
- A human has reviewed the run-through against this spec before the phase is called done.

## Requirements trace

This phase directly implements rules NW-01…NW-06, LG-01…LG-06, FU-08, PR-04, PR-09, SY-01, SY-03,
SY-07 and the delivery layers of `docs/02`. It consumes CF-02 (Gate 2 news) and SY-02 (read-only
key) and the numeric parameters NR-22 (watch arrival 0.2%), NR-24 (cooldown 24h) and NR-26
(Level 2 timeout 6h). Tests are AT-09…AT-12, AT-17…AT-21 and AT-32, plus the cross-cutting
AT-14, AT-26, AT-30 and AT-31. Flagged / open / not specified, carried forward unchanged:
- **Level 3 pop-up with sound** is APPROVED (OI-20 / Q-24) — named configurable flag
  `level3_popup_sound`, default on.
- **NW-03 clear rule** is PROPOSED; NR-26's 6-hour Level 2 timeout is APPROVED (Q-01 group 4; status
  corrected under Q-25).
- **PR-09 display** is PROPOSED; the weighted-average calculation is COURSE.
- **Futures stop and liquidation** belong to Phase 5: NR-23's 5% max stop distance was removed
  (Q-17 part 2) and exact liquidation is FU-10 (Q-17 part 3); neither is implemented here.
- **Notifier delivery retry count** — RESOLVED (Q-35 / OI-23, 2026-11-20): retry once
  (`telegram_send_retries` = 1, NR-27, owner-specified) then a Discord webhook fallback (NW-07,
  AT-44). No number or endpoint invented.
- **Q-31 part A**: the decision-log format has no schema; the format stays "not specified" and is
  not invented here. RESOLVED: the decision log stays separate; the structured trading
  recommendation (part B, CF-11, AT-35) has its own schema `schemas/trading_recommendation.schema.json`.
- **AT-13 and AT-22** remain flagged, not implemented (Q-10 / C-13) and are not relied on by this
  phase.

## References

- `specs/constitution.md` — principles and phase gate.
- `specs/phase-0/spec.md`, `specs/phase-1/spec.md`, `specs/phase-2/spec.md` — earlier phases.
- `specs/phase-3/plan.md` — delivery components and approach.
- `specs/phase-3/tasks.md` — ordered work and owner-approval gate.
- `docs/02_architecture.md` — Web app, Telegram, News Watch-Dog, Loss Guard, session problems.
- `docs/07_deployment_railway.md` — env var names (secrets), sessions, operations, manual pause.
- `docs/11_traceability_matrix.md` — NW-01…NW-05, LG-01…LG-06, FU-08, PR-04, PR-09, CF-02,
  SY-01, SY-02, SY-03, SY-04, SY-05, SY-07, PA-06, PA-07.
- `docs/04_numeric_rules_draft.md` — NR-22, NR-24, NR-26; NR-23 (5% max stop removed under Q-17).
- `docs/09_acceptance_tests.md` — AT-09…AT-12, AT-17…AT-21, AT-32; cross-cutting AT-14, AT-26,
  AT-30, AT-31.
- `schemas/news_alert.schema.json`, `schemas/signal.schema.json` — alert and signal validation.
- `questions/QUESTIONS.md` — Q-08, Q-10, Q-21, Q-24 (OI-20), Q-25, OI-14 (Q-17), Q-31; conflicts
  C-13, C-14.
