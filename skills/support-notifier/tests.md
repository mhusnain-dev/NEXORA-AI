# Tests — support-notifier

Static test cases only. No runnable harness exists in this planning pass; use recorded events and delivery responses, never live sends.

## Test 1 — Level 3 alert reaches both channels
- Rule IDs: NW-04. Acceptance test: AT-10.
- Given: a recorded Level 3 news alert with headline and link.
- When: the notifier delivers it.
- Then: the web app and Telegram both receive the alert with headline and link, the owner is alerted until cleared, and the news level is not presented as a fact about the market.

## Test 2 — Session problem pop-up with sound and Telegram
- Rule IDs: NW-05, SY-03. Acceptance test: AT-12.
- Given: a recorded login wall from TradingView.
- When: the notifier receives the `SessionProblem` event.
- Then: the app shows a pop-up with sound, Telegram gets the same alert, dependent workers stop voting, and no verification or captcha is bypassed.

## Test 3 — All event types accepted
- Rule IDs: NW-04. Acceptance tests: AT-10, AT-12.
- Given: one recorded event of each type: new signal, DCA result, news alert, withdrawn signal, session problem, system error.
- When: the notifier runs.
- Then: all six are delivered to both channels with `delivery_results` per channel, and the withdrawn signal is shown with its reason. An unknown type produces a logged system error.

## Test 4 — Retry once then Discord webhook fallback (RESOLVED, Q-35)
- Rule IDs: NW-04, NW-07, NR-27, SY-03. Acceptance test: AT-44.
- Given: a recorded Telegram send failure, with `telegram_send_retries` = 1 (NR-27) and a recorded Discord webhook response.
- When: the notifier's Telegram send fails.
- Then: it retries exactly once (no invented backoff); if Telegram still fails, the alert is sent through the Discord webhook with `status` success for the fallback and a plain-English `fallback_reason` stating that Telegram delivery failed and that is why it appears there. No URL/endpoint/field is invented (endpoint from official docs at implementation), the secret is only the env-var name `DISCORD_WEBHOOK_URL`, and the six event types and disclaimer are unchanged. If both channels fail, a system error is raised rather than hiding the failure.

## Test 6 — Blind-trade step alert delivered once per step touch (AT-43 / BT-05)
- Rule IDs: BT-05, BT-04, NR-01. Acceptance test: AT-43.
- Given: a recorded ladder with owner-supplied steps (BT-02) and closed-candle price touches at 15-minute UTC boundaries, plus one sub-candle (unclosed) touch.
- When: `method-blind-trade` emits step-touch alerts and the notifier delivers them.
- Then: exactly one alert is delivered per step actually touched at a 15-minute UTC candle close, each tied to its candle-close time and sent to the existing shared `TELEGRAM_CHANNEL_ID`; the unclosed sub-candle touch produces no alert. No continuous "every moment" alert is sent when no step is touched, and no new channel field is invented. [AT-43, BT-05, BT-04, NR-01, Q-35]

## Test 5 — No secrets and disclaimer present
- Rule IDs: SY-01, SY-07, NW-05. Acceptance tests: AT-30, AT-31.
- Given: a new-signal event and the log output of a delivery run.
- When: the notifier sends and logs.
- Then: every signal message carries the disclaimer and no profit promise, and the log contains no bot token, channel id, API key, cookie or session file path.
