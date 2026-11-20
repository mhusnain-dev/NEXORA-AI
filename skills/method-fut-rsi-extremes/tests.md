# Tests — method-fut-rsi-extremes

Static test cases only. No runnable harness exists in this planning pass. Use recorded RSI/chart captures as fixtures, never live data. Every test uses recorded data and the shared config defaults.

## AT-04 — RSI in 80-90 votes short
- **Given** a recorded 15m fixture with RSI (14, close) = 85 on the latest closed candle; both gates pass.
- **When** the skill evaluates the reading.
- **Then** it emits one futures scalp Vote with `direction: short`, `verdict: sell`, `rule_ids` containing FU-13 and the RSI value/timeframe as evidence. With two other agreeing futures Votes and both gates passing (3 of 4), the orchestrator creates a futures signal; with only two, it creates none. [AT-04, FU-13, CF-05]

## AT-04 — RSI in 10-20 votes long
- **Given** a recorded 15m fixture with RSI (14, close) = 15 on the latest closed candle; both gates pass.
- **When** the skill evaluates the reading.
- **Then** it emits `direction: long`, `verdict: buy` with FU-13 in `rule_ids`. [AT-04, FU-13]

## AT-04 — RSI between the bands gives no vote
- **Given** a recorded 15m fixture with RSI = 70 (or 40), a display line only and not a voting band.
- **When** the skill evaluates the reading.
- **Then** it emits `verdict: none`. The spot RSI values are not used and no threshold is relaxed. [AT-04, FU-13, AT-06]

## AT-04 — values outside the stated bands do not extend them
- **Given** recorded 15m fixtures with RSI = 92 and RSI = 8.
- **When** the skill evaluates each reading.
- **Then** both return `verdict: none`. The 80-90 and 10-20 bands are not widened; no band boundary is invented. [AT-04, FU-13, AT-06]

## AT-04 — 5m/1m are OPEN and a missing value fails closed
- **Given** a recorded request for a 5m or 1m reading, and a separate fixture where the RSI value cannot be read.
- **When** the skill evaluates each case.
- **Then** neither produces a vote: 5m/1m are OPEN — not implemented (OI-04/Q-12), and an unreadable RSI fails closed. Only the 15m default is implemented. [AT-04, FU-13, OI-04, SY-03]
