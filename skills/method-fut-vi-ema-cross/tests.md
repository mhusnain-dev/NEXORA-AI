# Tests — method-fut-vi-ema-cross

Static test cases only. No runnable harness exists in this planning pass. Use recorded TradingView chart captures as fixtures, never live data. Every test uses recorded data and the shared config defaults.

## AT-04 — bearish cross with RED votes short
- **Given** a recorded fixture where, on the previous closed candle, EMA(34) >= EMA(55) and on the latest closed candle EMA(34) < EMA(55), with the Smoothed Heiken Ashi colour RED at the cross candle; both gates pass.
- **When** the skill evaluates the cross.
- **Then** it emits one futures scalp Vote with `direction: short`, `verdict: sell`, `rule_ids` containing FU-14, and both EMA values plus the VI colour as evidence. With two other agreeing futures Votes and both gates passing (3 of 4), the orchestrator creates a futures signal; with only two, it creates none. [AT-04, FU-14, CF-05]

## AT-04 — bullish cross with GREEN votes long in shadow mode
- **Given** a recorded fixture where EMA(34) crosses above EMA(55) at the latest closed candle, the VI colour is GREEN, and `fut_vi_long_mirror_enabled = true`; both gates pass.
- **When** the skill evaluates the cross.
- **Then** it emits `direction: long`, `verdict: buy` (D18, PROPOSED mirror, shadow mode). With the parameter false, it emits `verdict: none`. [AT-04, FU-14, D18]

## AT-04 — missing colour confirmation gives no vote
- **Given** a recorded fixture with a fresh bearish EMA cross but the VI colour is GREEN, not RED.
- **When** the skill evaluates the cross.
- **Then** it emits `verdict: none`. The colour confirmation is mandatory; no partial credit is given. [AT-04, FU-14, AT-06]

## AT-04 — stale cross gives no vote
- **Given** a recorded fixture where EMA(34) crossed below EMA(55) several candles ago and is still below it on the latest closed candle (no fresh cross).
- **When** the skill evaluates the cross.
- **Then** it emits `verdict: none` under the default `fut_vi_cross_lookback_candles` = 1 (latest closed candle only). No cross is counted from an older candle. [AT-04, FU-14, NR-01, OI-03]

## AT-04 — unapproved timeframe and substituted values are not implemented
- **Given** a recorded request to read the cross from a timeframe other than the 15m parameter, or a fixture where the EMA/cross/VI colour comes from an independent calculator instead of TradingView.
- **When** the skill evaluates the case.
- **Then** no vote is produced from either: only the 15m PROPOSED parameter `fut_vi_ema_timeframe` (Q-11) may be used, and an independently calculated value must not be silently substituted for TradingView (Q-10). The TradingView reading is used only. [AT-04, FU-14, OI-03, Q-11, Q-10, SY-03]
