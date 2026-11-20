# Tests — method-fut-hidden-bearish

Static test cases only. No runnable harness exists in this planning pass. Use recorded chart/RSI captures as fixtures, never live data. Every test uses recorded data and the shared config defaults.

## AT-04 — hidden bearish votes short
- **Given** a recorded fixture with two pivot highs 8 candles apart, the second higher than the first, RSI lower at the second (64 and 58), both RSI values inside 60-75; both gates pass.
- **When** the skill evaluates the pattern.
- **Then** it emits one futures scalp Vote with `direction: short`, `verdict: sell`, `rule_ids` containing FU-12 and NR-15, and both pivots/RSI values as evidence. With two other agreeing futures Votes and both gates passing (3 of 4), the orchestrator creates a futures signal; with only two, it creates none. [AT-04, FU-12, NR-15, CF-05]

## AT-04 — RSI outside the bearish zone gives no vote
- **Given** a recorded fixture with the same descending RSI pivot pattern but RSI 55 (below the 60-75 zone) at both pivots.
- **When** the skill evaluates the pattern.
- **Then** it emits `verdict: none`. The PROPOSED zone is not widened and no partial credit is given. [AT-04, FU-12, NR-15, AT-06]

## AT-04 — mirror hidden bullish votes long in shadow mode
- **Given** a recorded fixture with two pivot lows 6 candles apart, the second lower than the first, RSI higher at the second (28 and 35), both inside 25-40; both gates pass.
- **When** the skill evaluates the pattern.
- **Then** it emits `direction: long`, `verdict: buy`, with the standard name `regular_bullish_divergence` in the reasoning (D18, Q-06 part 2). The vote is recorded in shadow mode. [AT-04, FU-12, NR-15, D18]

## AT-04 — pivot rule failure gives no vote
- **Given** a recorded fixture where the two pivot highs are 2 candles apart (`hb_min_bars` = 3) or 60 candles apart (`hb_max_bars` = 50), even though RSI is inside 60-75.
- **When** the skill evaluates the pattern.
- **Then** it emits `verdict: none`. Every condition must be fully true; a qualified pivot set is required. [AT-04, FU-12, NR-15, NR-02, AT-06]

## AT-04 — unreadable RSI or a failed gate fails closed
- **Given** a recorded fixture where the RSI value at a pivot cannot be read, or Gate 2 (news) has failed.
- **When** the skill evaluates the pattern.
- **Then** it emits `verdict: none` with the reason recorded. No pivot or RSI value is invented and no vote is counted. [AT-04, FU-12, CF-02, SY-03]
