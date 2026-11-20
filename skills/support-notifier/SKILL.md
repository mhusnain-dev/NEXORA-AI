---
name: support-notifier
description: Use when a new signal, DCA result, news alert, withdrawn signal, session problem, system error or blind-trade step alert must be delivered to the web app and Telegram, retrying a failed send once and falling back to a Discord webhook with a plain-English reason when Telegram delivery fails. Do not use to create a signal, to place an order, or to log or store a bot token, channel id, webhook URL or session file.
---

# Support: notifier

## Source and status
- `docs/02_architecture.md` (Telegram, News Watch-Dog levels, Session and access problems, Web app), `docs/06_data_sources_and_tools.md` (Telegram, Discord fallback), `docs/07_deployment_railway.md` (environment variable names, sessions), `docs/09_acceptance_tests.md` (AT-10, AT-12, AT-43, AT-44), `docs/11_traceability_matrix.md` (NW-04, NW-05, NW-07, BT-05, SY-03, SY-07), `docs/04_numeric_rules_draft.md` (NR-27). Verbatim extracts: `references/reference-notifications.md`.
- Status: APPROVED (NW-04 news alerts to app and Telegram, NW-05 session pop-up with sound and Telegram, D14; NW-06 Level 3 pop-up with sound, Q-24/OI-20, behind a named configurable flag; NW-07 retry once then Discord webhook fallback, Q-35/OI-23, with NR-27 `telegram_send_retries` = 1). The notifier retry count and fallback are fully resolved by Q-35.

## Data required
- Event: `type` (new signal, DCA result, news alert, withdrawn signal, session problem, system error, or blind-trade step alert), event id, optional signal id, headline and link for news, level, coin, reason, and `as_of` time. A blind-trade step alert comes from `method-blind-trade` (BT-05) and carries its step number, lot number, price, data time and reason; one alert per step touched at the 15-minute UTC candle close.
- Delivery channels: web app in real time (server-sent events / SSE, chosen under Q-21, behind login) and Telegram channel through the bot API. Secondary fallback channel: a Discord channel webhook, used only when Telegram delivery still fails after the configured retry (NW-07).
- Secrets from environment variables only: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`, `DISCORD_WEBHOOK_URL` (name in `docs/07`; values at deployment, never in the repo). The Telegram bot must be an admin of the channel. The Discord webhook endpoint comes from official Discord documentation at implementation time — no URL, endpoint or field is invented or stored.
- A named configurable parameter for the Level 3 pop-up with sound; the retry count is the named parameter `telegram_send_retries` = 1 (NR-27, owner Q-35), no invented backoff delay.

## Steps
1. Accept the six event types: new signal, DCA result, news alert, withdrawn signal, session problem, system error, plus the blind-trade step alert (BT-05). Reject any other type with a logged system error. [NW-04, BT-05]
2. Deliver each accepted event to the web app in real time and to the Telegram channel. Treat an event as delivered only when both channels confirm success. [NW-04]
3. News alert: show the headline and the link. Never present a news level as a fact about the market. Level 3 also pauses new signals and alerts the owner until cleared. [NW-04]
4. Level 3 pop-up with sound in the app: APPROVED (Q-24/OI-20), implemented as the named configurable parameter `level3_popup_sound` (default on). [NW-04, NW-06]
5. Session problem: show a pop-up with sound in the app and send the same alert to Telegram; the dependent workers that need Coinglass stop voting until it works. Never bypass a captcha or verification. [NW-05, SY-03]
6. Withdrawn signal: send the reason and show the signal as withdrawn. System error: alert the owner through both channels. [NW-04]
7. Retry a failed Telegram send exactly `telegram_send_retries` = 1 time (NR-27, owner-specified under Q-35); no backoff delay is invented. [NW-04, NW-07, NR-27, SY-03]
8. If Telegram delivery still fails after the configured retry, send the alert through the Discord webhook as a secondary fallback (NW-07). The Discord message states in plain English that Telegram delivery failed and that is why the alert appears there. The Discord endpoint is taken from official docs at implementation — no URL, endpoint or field is invented or stored, and the webhook secret is only the env-var name `DISCORD_WEBHOOK_URL`. If the fallback also fails, raise a system error in the remaining channel so the failure is not hidden. [NW-07, SY-01, AT-30]
9. Blind-trade step alerts (BT-05) are delivered one per step actually touched at the 15-minute UTC candle close, to the existing shared `TELEGRAM_CHANNEL_ID`; no continuous "every moment" alert is sent when no step is touched. The 15-minute cadence is set by `method-blind-trade` (BT-04/NR-01); this skill only delivers the alert. [BT-05, BT-04, NR-01, Q-35]
10. Every signal message carries the disclaimer and contains no promise or implication of profit. [SY-07]
11. Never print, log, commit or store the bot token, channel id, Discord webhook URL, cookies or session files. Use only environment variables (tested by AT-30). [SY-01]
12. A manual pause in the app stops new signals at the orchestrator; notifications of existing events still go out. No rule ID for manual pause is assigned in docs/11 (not specified). [NW-04]

## Output
`delivery_results`: an array of `{event_id, channel, status, attempts}` for the web app, Telegram and (as fallback) the Discord channel, plus `rule_ids` and, for a fallback send, a plain-English `fallback_reason` stating that Telegram delivery failed. No vote and no signal are created here.

## Safety
- Signals only. No order placement, wallet or withdrawal.
- Fail closed: a failed delivery is reported as a system error, not hidden.
- Never bypass captchas or verification; never log a secret, cookie or session file.
- Never promise or imply profit. Use simple English.

## Schemas
- News alerts: `schemas/news_alert.schema.json`.
- Related signal messages: `schemas/signal.schema.json` (including the `disclaimer` field).
- No dedicated notification-event schema is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- RESOLVED (Q-35/OI-23): retry count and fallback are decided — retry once (`telegram_send_retries` = 1, NR-27, no invented backoff), then a Discord webhook fallback with a plain-English "Telegram delivery failed" note (NW-07, AT-44). The Discord endpoint comes from official docs at implementation; only the env-var name `DISCORD_WEBHOOK_URL` is added in docs/07.
- RESOLVED (Q-24/OI-20): Level 3 pop-up with sound is approved and implemented as the named configurable parameter `level3_popup_sound`, default on.
- RESOLVED (Q-35): blind-trade step alerts (BT-05) are delivered one per step touched at the 15-minute UTC candle close; the cadence itself is owned by `method-blind-trade` (BT-04).
- No dedicated notification-event schema is specified (not specified).
