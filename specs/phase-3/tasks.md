# Phase 3 tasks — web app, Telegram and Loss Guard

Ordered, small and testable. Derived from `specs/phase-3/spec.md` and `plan.md`. No production
application code in the planning pass; these tasks describe the work to be built in the
implementation pass. Tests use recorded fixtures only, never live data. Stop and wait for the
owner's approval at the phase gate.

## A. Web app and delivery

- [ ] A1. Build the six dashboard pages behind login: Live signals, Signal detail (proof per vote),
  News alerts and caution level, Open signals, Performance, Settings and health (key status,
  session status, manual pause). Signals are private. Note: no `docs/11` rule ID covers the UI —
  described in words, not invented. Test: each page opens in a run-through. [SY-01]
- [ ] A2. Add real-time updates to the app via server-sent events (SSE; technology APPROVED — Q-21).
  The UI never decides confirmation; it shows only signals passed by the engine. Test:
  a fixture signal appears without a manual refresh. [SY-05, SY-07; AT-31]
- [ ] A3. Wire `support-notifier` to send the six message types (new signal, DCA result, news alert,
  withdrawn signal, session expired, system error) plus the blind-trade step alert (BT-05) to Telegram
  and the app. Bot is channel admin. Step alerts are one per step actually touched at the 15-minute
  UTC candle close, to the shared `TELEGRAM_CHANNEL_ID`; no continuous "every moment" alert. Retry
  and fallback are built in A7. Test: recorded run emits each type; AT-43. [NW-04, NW-05, BT-05,
  Q-21, Q-35]
- [ ] A4. Keep the Telegram bot token and channel id, and the Discord webhook URL, in environment
  variables only (names in `docs/07`); never print or log them, and use a read-only Binance key where
  fills are read. Test: AT-30. [SY-02; AT-30]
- [ ] A5. Add the manual pause control in the app so no new signal is released while it is on.
  Test: AT-32. [AT-32]
- [ ] A6. Keep all user-facing text in simple English with the disclaimer on every signal and no
  promise of profit. Test: AT-31. [SY-07; AT-31]
- [ ] A7. Build the notifier delivery fallback (Q-35 / OI-23, owner decision): on a failed Telegram
  send, retry exactly `telegram_send_retries` = 1 time (NR-27, owner value, no invented backoff), then
  send through a Discord webhook as a secondary fallback (NW-07). The Discord message states in plain
  English that Telegram delivery failed and that is why it appears there. Read the webhook endpoint
  from official Discord documentation at implementation time — invent no URL, endpoint or data field;
  the only repo item is the env-var **name** `DISCORD_WEBHOOK_URL` in `docs/07` (value at deployment,
  never in the repo). A failed fallback is reported as a system error, not hidden. The six event types
  and the SY-07 disclaimer are unchanged. Test: AT-44. [NW-07, NR-27, AT-44, Q-35]

## B. Session problems, pop-up and caution mode

- [ ] B1. On any session expiry, login wall, captcha or other hurdle: raise `SessionProblem`, alarm
  the owner, stop using the site, show a pop-up with sound and send the Telegram alert; dependent
  workers stop voting. Never bypass verification. Test: AT-12. [NW-05, SY-03, SY-04; AT-12; Q-08]
- [ ] B2. Add the Level 3 pop-up with sound behind the named configurable flag `level3_popup_sound`
  (default on), APPROVED (OI-20/Q-24). Test: flag off → no pop-up; flag on → pop-up. [NW-03, NW-06,
  OI-20, Q-24]
- [ ] B3. Broadcast caution mode from the orchestrator to every worker when Level 3 is active; keep
  Gate 2 news as a release condition. Test: recorded Level 3 alert blocks release. [NW-01…NW-03,
  CF-02; AT-10]
- [ ] B4. Verify fail closed: missing/stale/failed data, a timed-out worker, or no valid LLM model
  yields no signal. Test: AT-29; AT-12; one worker retry then continue (AT-28 is the worker-timeout
  rule, not a notifier retry). [SY-03; AT-29, AT-12, AT-28]

## C. Full News Watch-Dog

- [ ] C1. Run the news check continuously on the documented interval (default 5 minutes from
  `NEWS_INTERVAL_MINUTES`; interval APPROVED — Q-26) and classify each new headline against
  `schemas/news_alert.schema.json`. [NW-01; Q-26]
- [ ] C2. Suppress duplicate headlines so no second alert is created. Test: AT-11. [NW-01; AT-11]
- [ ] C3. Level 2 (Warning): block the coin's new signals and mark its open signals without
  affecting other coins; clear on owner action or after 6 hours with no new related headline
  (NR-26, APPROVED). Test: AT-09. [NW-02, NW-04; NR-26; AT-09]
- [ ] C4. Level 3 (Danger): pause all new signals market-wide and alert in the app and Telegram
  until the owner clears it (clear rule NW-03 PROPOSED). Test: AT-10. [NW-03, NW-04; AT-10]
- [ ] C5. Level 1 (Watch): show in the app as a note to workers. Never present a news level as a
  fact about the market. [NW-01]
- [ ] C6. Confirm the full three-level and caution behaviour with recorded headline fixtures. Test:
  AT-09, AT-10, AT-11. [NW-01…NW-05, CF-02; AT-09, AT-10, AT-11]

## D. Loss Guard — loss steps and watch re-checks

- [ ] D1. Spot down 1%: re-check setup and news, send a "watch" message. Test: AT-19 (-1%).
  [LG-01; AT-19]
- [ ] D2. Spot down 3%: run the DCA checks (PA-06 7-point on 4H, PA-07 6-point on 1D) and send
  "buy now" or "skip". Test: AT-19 (-3%). [LG-02, PA-06, PA-07; AT-19]
- [ ] D3. After a filled DCA entry: compute the weighted average and the take profits from it;
  show both (display PROPOSED per PR-09). Test: AT-18. [LG-03, PR-09; AT-18]
- [ ] D4. After DCA-2 is used: remind to hold until recovery and keep watching the news. [LG-04,
  NW-01]
- [ ] D5. Watch entries E2/E3 are `watch` levels; when price arrives within 0.2% (NR-22), re-run
  the DCA checks and send "buy now" or "skip". Test: AT-17. [PR-04, PA-06, PA-07; NR-22; AT-17]
- [ ] D6. Futures stop hit: close at the planned loss and apply the 24-hour cooldown to that coin
  and direction (NR-24); never suggest adding to a losing futures trade. Test: AT-20. [LG-05,
  FU-08; NR-24; AT-20]
- [ ] D7. Futures after TP1: move the stop to break-even. Test: AT-21. [LG-06; AT-21]
- [ ] D8. Read the owner's real fills through the read-only Binance key; no secret printed or
  logged. Test: AT-30. [SY-02; AT-30]

## E. End-to-end replay and phase gate

- [ ] E1. Replay a recorded scan fixture through confirmation to a signal shown on the dashboard
  and in Telegram. Signal validates against `schemas/signal.schema.json`, has the disclaimer (SY-07)
  and at least three take profits per entry (PR-08). Test: AT-14, AT-31. [SY-07, PR-08; AT-14,
  AT-31]
- [ ] E2. Run the replay in shadow mode: no signal is published as live, and the outcome is followed.
  Test: AT-26. [SY-05; AT-26]
- [ ] E3. Confirm the full fail-closed and manual-pause paths on the replayed fixture: no signal with
  no valid model / stale data / timed-out worker, and no new signal while paused. Test: AT-29,
  AT-28, AT-32. [SY-03; AT-29, AT-28, AT-32]
- [ ] E4. Have a human review the run-through and diff against this spec and the constitution before
  the phase is called done. [constitution]

## Not implemented in this phase

- Production application code (planning pass only).
- Order placement, wallet, withdrawal, or any suggestion to add to a losing futures trade [SY-01,
  FU-08].
- Railway deployment, monitoring, backups and evidence targets — Phase 4 [SY-08, SY-06].
- Futures method workers, futures sizing, stop calculation and take-profit rules — Phase 5. Phase 3
  handles only the after-the-fact Loss Guard states (LG-05, LG-06, FU-08) from recorded signals.
  [AT-20, AT-21]
- OPEN / PROPOSED / not-specified items, left flagged and not invented:
  - Level 3 pop-up with sound — APPROVED (OI-20 / Q-24), named configurable flag `level3_popup_sound`,
    default on. [NW-03, NW-06]
  - NW-03 clear rule — PROPOSED; NR-26's 6-hour Level 2 timeout is APPROVED (Q-25 status corrected).
    [NW-03, NR-26]
  - PR-09 display — PROPOSED; the weighted-average calculation is COURSE. [PR-09]
  - NR-23 maximum 5% stop distance — REMOVED (Q-17 part 2); no stop-distance cap. The 0.5×ATR buffer
    is APPROVED and belongs to Phase 5. Exact liquidation is FU-10 (Q-17 part 3, Phase 5). [NR-23,
    FU-10]
  - Notifier delivery retry count — **RESOLVED** (Q-35 / OI-23): retry once
    (`telegram_send_retries` = 1, NR-27, owner-specified, no invented backoff), then a Discord
    webhook fallback (NW-07) whose message states Telegram delivery failed. AT-28's "retry once" is
    a different rule (timed-out worker in the orchestrator). [NR-27, NW-07, AT-44]
  - Decision-log output schema — RESOLVED (Q-31 part A): format not specified, no schema invented;
    kept separate from the structured trading recommendation (part B, CF-11, AT-35).
  - Web app/login/real-time UI — no `docs/11` rule ID exists; described in words only.
  - News check interval (default 5 minutes, Q-26) is APPROVED; real-time transport is SSE (Q-21). Both
    are APPROVED, not PROPOSED.
- AT-13 and AT-22 remain flagged, not implemented (Q-10 / C-13) and are not relied on here.

## Owner-approval gate

- [ ] E5. **Stop and wait for owner approval.** Present the replayed dashboard and Telegram result,
  the flagged PROPOSED/OPEN items and the not-specified items to the owner. Do not start Phase 4
  until the owner approves.
