# Tests — gate-news-watchdog

Static test cases only. No runnable harness exists in this planning pass. Use recorded fixtures (captured TradingView news page responses and headline lists), never live data.

## AT-09 — Level 2 blocks one coin only
- **Given** a recorded hack headline about one named coin, classified with `scope: coin`, `level: 2`.
- **When** the watch-dog publishes the alert.
- **Then** that coin's new signals are blocked and its open signals are marked; alerts reach the app and Telegram; other coins are unaffected. No level is stated as a market fact. [AT-09, NW-02, NW-04, NW-01]

## AT-10 — Level 3 pauses everything until the owner clears it
- **Given** a recorded market-wide crash headline, classified with `scope: market`, `level: 3`.
- **When** the watch-dog publishes the alert.
- **Then** all new signals are paused, every worker is told through the orchestrator to be careful, and the owner is alerted in the app and in Telegram. The state stays active until the owner clears it. [AT-10, NW-03, NW-04]

## AT-11 — duplicate headline is ignored
- **Given** a recorded headline that is already stored from an earlier check (same headline or link).
- **When** the next check reads it again.
- **Then** it is not classified again and no second alert is created. [AT-11, NW-01]

## AT-12 — session hurdle raises SessionProblem and fails closed
- **Given** a recorded TradingView page capture showing a login wall.
- **When** the watch-dog tries to read the news pages.
- **Then** a `SessionProblem` event shows a pop-up with sound and sends a Telegram alert, dependent workers stop voting, and no headline is published or guessed. The hurdle is never bypassed. [AT-12, NW-05, SY-03]

## AT-09 — Level 2 timeout clears only that coin's block
- **Given** a recorded Level 2 alert with no new related headline for longer than the configurable `level2_news_timeout_hours` (default 6, APPROVED — NR-26/Q-25).
- **When** the timeout is reached.
- **Then** the alert is set to `status: cleared` with `cleared_by: timeout` and `cleared_at`, and that coin's new signals are no longer blocked. A Level 3 alert is never cleared by timeout. [AT-09, NW-02, NR-26, NW-03]
