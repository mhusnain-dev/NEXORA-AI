# Tests — orchestrator-scan-and-confirm

Static acceptance checks for the planning pass. No runnable harness exists yet. Use recorded fixtures only, never live data (`docs/09`). Each case is written in simple English.

## Test 1 — Vote counts for scalp and futures (CF-03, CF-05; AT-02, AT-04)

- **Given** a coin with 3 valid scalp votes for the same pair, market and direction, and a futures coin where 3 of the 4 futures skills agree. Both pass the gates.
- **When** the orchestrator applies the confirmation rule.
- **Then** a scalp signal and a futures signal are confirmed. With only 2 scalp votes, or only 2 futures skills agreeing, no signal is created.

## Test 2 — Swing votes and no mixing (CF-04, CF-09, CF-10; AT-03, AT-07)

- **Given** both swing votes pass with the gates, and a separate case with one scalp vote and one swing vote for the same pair.
- **When** the orchestrator counts votes.
- **Then** the swing signal is confirmed when both swing votes are present; with one swing vote, none. The scalp vote and the swing vote are never counted together, and blind trade adds no vote.

## Test 3 — A vote must still be true at release (CF-06; AT-05, AT-06)

- **Given** a vote that was true at scan time but false at release time, and another vote with one failed condition.
- **When** the orchestrator re-checks before release.
- **Then** the changed vote is dropped and the signal is not released, or is withdrawn. The vote with a failed condition has verdict `none`. No partial credit is given.

## Test 4 — Code re-check rejects a bad vote (CF-08, SY-04; AT-08)

- **Given** a vote whose numbers do not match the orchestrator's re-calculation.
- **When** the orchestrator re-checks the key numbers with code.
- **Then** the vote is rejected, the reason is recorded in the decision log, and no TradingView value is silently replaced by a calculated one.

## Test 5 — Gates, news and a worker that times out (CF-01, CF-02, SY-03; AT-09, AT-10, AT-28)

- **Given** a Level 2 alert on one coin, a Level 3 market alert, and one worker that times out during the scan.
- **When** the orchestrator runs the scan and applies the gates.
- **Then** Level 2 blocks only that coin's new signals and marks its open ones; Level 3 pauses all new signals until the owner clears it; the timed-out worker is retried once, then the scan continues without it and the failure is recorded.

## Test 6 — Structured trading recommendation (CF-11; AT-35)

- **Given** a published signal with a validated entry, take profits, stop (futures only) and exchange listings.
- **When** the orchestrator emits the structured trading recommendation.
- **Then** the object validates against `schemas/trading_recommendation.schema.json`: it names the pair and type (spot_buy / futures_long / futures_short), copies the entry price from the validated signal, includes at least TP1/TP2/TP3 with their prices, lists only real exchange listings in the exact order Binance → Bybit → Bitget → OKX, carries the signal status, confidence `not_available`, brief reasoning from validated outputs, the disclaimer and `no_auto_execution: true`. A futures recommendation has `stop_loss` and `stop_status: mandatory_futures`; a spot one has `stop_status: not_supported_by_strategy` and no `stop_loss`. TP prices are above entry for spot_buy / futures_long and below entry for futures_short. When a mandatory price or listing is missing, status is `not_ready` with `missing_fields` naming each gap and no invented price. A confidence score, `no_auto_execution: false`, fewer than three TPs, a wrong exchange order, or a missing futures stop is rejected. The decision log stays a separate plain-English record and is not changed by this output.

## Coverage note

CF-07 (each vote carries proof) is checked as part of Test 1's "valid votes" and Test 4's proof check (AT-06, AT-08). CF-02 (Gate 2) is covered in Test 5. The retry-once and no-valid-model safety behaviour is checked in Test 5 and Test 4 (AT-28, AT-29). CF-11 is covered in Test 6 (AT-35).
