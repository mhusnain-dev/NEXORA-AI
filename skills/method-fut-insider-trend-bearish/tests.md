# Tests — method-fut-insider-trend-bearish

Static test cases only. No runnable harness exists in this planning pass. Use recorded TradingView 1M chart captures as fixtures, never live data. Every test uses recorded data and the shared config defaults.

## AT-04 — full Bearish zone votes short
- **Given** a recorded fixture with 18 closed monthly candles, S = 100, R = 200, so M1 = 150 and M2 = 125, and price = 120 (< M2); both gates pass.
- **When** the skill evaluates the reading.
- **Then** it emits one futures scalp Vote with `direction: short`, `verdict: sell`, `rule_ids` containing FU-11 and IT-01, and the S/M2/M1/R values as evidence. With two other agreeing futures Votes and both gates passing (3 of 4), the orchestrator creates a futures signal; with only two, it creates none. This skill never creates a signal itself. [AT-04, FU-11, IT-01, CF-05]

## AT-04 — Bullish zone votes long when the approved parameter is on
- **Given** a recorded fixture with 18 closed monthly candles and price = 160 (>= M1), with `fut_it_bullish_long_enabled = true`; both gates pass.
- **When** the skill evaluates the reading.
- **Then** it emits one futures scalp Vote with `direction: long`, `verdict: buy` (Q-03/OI-02). With the parameter false, it emits `verdict: none` instead. [AT-04, FU-11, Q-03]

## AT-04 — Middle zone gives no vote
- **Given** a recorded fixture with 18 closed monthly candles and price = 140 (M2 <= price < M1); both gates pass.
- **When** the skill evaluates the reading.
- **Then** it emits `verdict: none`. The Middle zone is transitional and contributes no vote. [AT-04, FU-11, Q-02, AT-06]

## AT-04 — fewer than 18 candles fails closed
- **Given** a recorded fixture with only 17 monthly candles, or an unreadable 1M chart.
- **When** the skill evaluates the reading.
- **Then** it emits `verdict: none` with reason `no_reading`. No zone is guessed and no vote is created. [AT-04, FU-11, IT-01, AT-24, SY-03]

## AT-04 — "ST Bearish" is ignored
- **Given** a recorded fixture whose note says "ST bearish" but whose price = 130 (>= M2, Middle zone).
- **When** the skill evaluates the reading.
- **Then** it emits `verdict: none`. The undefined "ST Bearish" label never produces a short vote (Q-04/OI-01). [AT-04, FU-11, Q-04]
