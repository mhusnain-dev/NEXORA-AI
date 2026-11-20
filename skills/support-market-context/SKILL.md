---
name: support-market-context
description: Use when a swing or futures worker needs the mandatory market context, the Insider Trend zone and its five levels (S, M2, M1, R, price) on the 1M chart, and the CoinMarketCap Fear and Greed value and level. Do not use to create an entry signal by itself, to decide a scalp trade, or when fewer than 18 monthly candles are available.
---

# Support: market context

## Source and status
- Study book 2.2 (Insider Trend), 3.5 (Fear and Greed), Chapter 6 (the three compulsory swing points). Verbatim extract: `references/reference-market-context.md`.
- `docs/05_indicator_specs.md` (IT-01 level formula and Fear and Greed levels), `docs/11_traceability_matrix.md` (IT-01, FG-01), `docs/04_numeric_rules_draft.md` (NR-01, NR-20), `docs/09_acceptance_tests.md` (AT-24, AT-25).
- Status: COURSE (book zones and index levels) + APPROVED (owner answers Q-02/OI-01, Q-03/OI-02, Q-04, 2026-11-19). The latest 18 **closed** candles are used (NR-01 APPROVED); including the current candle stays OPEN — not implemented (C-16). OPEN: the indicator-extraction method (Q-10, OI-16).
- Owner decisions applied: Bullish zone (price >= M1) OR Middle zone (M2 <= price < M1) permits a swing spot BUY. Middle is transitional: use caution, do not call it fully bullish. Bearish zone (price < M2) blocks a swing spot BUY and points to a futures SHORT. Insider Trend is a directional filter only, never an entry signal. Fear and Greed is a separate mandatory condition. In futures, only the full Bearish zone votes short; "ST Bearish" is ignored. A Bullish zone MAY vote long through a named configurable parameter.

## Data required
- Coin/USDT pair, `as_of` time (UTC, candle close) and scan id.
- TradingView 1M chart read through Playwright: latest 18 monthly candles, S (lowest low), R (highest high), current price. TradingView is the source of truth for the displayed levels; do not build an independent replacement calculation.
- CoinMarketCap Fear and Greed value (market-wide, not per coin).
- Page-data or screenshot reference for each reading, stored as evidence.

## Steps
1. Read the latest 18 monthly candles of the coin/USDT chart from TradingView through Playwright. Use closed candles in UTC and evaluate as of the candle close. Capture the page's own data responses first; use screenshots only as a last resort. Do not substitute an independently calculated indicator value or invent a state. [IT-01, NR-01, SY-04]
2. If fewer than 18 monthly candles exist, return `reading: absent` with no zone, no permission and no vote. [IT-01]
3. Compute S = lowest low of the 18 candles, R = highest high, M1 = (S + R) / 2, M2 = (S + M1) / 2. Return the five levels in the order S, M2, M1, R, price. [IT-01]
4. Classify the zone: price >= M1 is Bullish; M2 <= price < M1 is Middle (the book calls this Bullishing-Bearishing); price < M2 is Bearish. [IT-01]
5. For a swing spot BUY, report permitted only for Bullish or Middle. Bearish blocks the buy and points to a futures SHORT. The zone is a filter, never the entry. [IT-01]
6. Read the Fear and Greed value and map it to a level: Extreme Fear 0-24, Fear 25-49, Neutral 50, Greed 51-74, Extreme Greed 75-100. Record the value separately from the Insider Trend zone. [FG-01, NR-20]
7. For futures, vote short only in the full Bearish zone; ignore "ST Bearish". Allow a Bullish zone to vote long only through the named configurable parameter `futures_bullish_long` (default enabled, flagged for owner review). [IT-01, FU-11]
8. On a login wall, verification request or blocked page: raise `SessionProblem`, stop reading, and return no reading (fail closed). Never bypass a check. [SY-03, NW-05]

## Output
A plain structured object: `pair`, `as_of`, `insider_trend` with `reading_present`, `zone`, `levels` (S, M2, M1, R, price), `months_used`, `source_ref`; `fear_greed` with `value`, `level`, `source_ref`; `swing_spot_buy_permitted`, `futures_short_permitted`, `rule_ids`, `evidence`. When the reading is absent, set `reading_present: false` and leave zone and permissions empty. No vote is created here.

## Safety
- Signals only. No order, wallet or withdrawal.
- Fail closed on missing, stale or unreadable data; a vote is valid only when every condition is fully true.
- Never promise or imply profit. Use simple English.
- Respect the shared Playwright limit of at most 6 page loads per minute (docs/06; rule SY-11, test AT-34).
- Never print, log or store a cookie, session file or secret.

## Schemas
- Task input: `schemas/worker_task.schema.json`.
- Contributes conditions and evidence to `schemas/vote.schema.json` and `schemas/signal.schema.json`.
- No dedicated output schema for support workers is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- Indicator-extraction method and site access terms: OPEN — not implemented (Q-10, OI-16). Pending the Phase 0 feasibility proof, record the limitation; do not invent a value or an indicator state.
- Including the current (unclosed) candle in the 18: OPEN — not implemented (C-16). Use the latest 18 closed candles per NR-01; do not enable `include_current_month`.
- Parameter `futures_bullish_long`: APPROVED as a proposal, implemented only as a named configurable parameter, flagged for review.
