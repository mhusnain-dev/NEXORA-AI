# Tests — gate-coin-hunting

Static test cases only. No runnable harness exists in this planning pass. Use recorded fixtures (captured CoinMarketCap pages/API responses and Binance exchange info), never live data.

## AT-01 — all five criteria pass (BNB example from the book)
- **Given** a recorded BNB fixture: rank 4; 2,000,000 followers; total supply 131.51M; circulating supply 92.06M (70% of total); max supply 131.51M listed and finite; pair listed on Binance USDT.
- **When** the coin-hunting gate runs on the fixture.
- **Then** it returns `pass` with the five values, a circulating/total ratio of 0.70, and `on_binance: true`. No Vote is emitted. [AT-01, CH-01, CH-02, CH-03, CH-04, CH-05, NR-18]

## AT-01 — low circulating supply fails
- **Given** a recorded fixture that passes rank, followers, total supply and max supply, but circulating supply is 60% of total supply.
- **When** the gate runs.
- **Then** it returns `fail` listing CH-04 as failed; the coin is not passed to any method. [AT-01, CH-04, NR-18]

## AT-01 — a missing field fails closed
- **Given** a recorded fixture where the follower/star count could not be read and the cached value is older than one day.
- **When** the gate runs.
- **Then** it returns `fail` with reason `data_unavailable` and no five-value pass record; no value is guessed. [AT-01, CH-02, NR-18, SY-03]

## AT-01 — numeric boundary failures
- **Given** recorded fixtures with (a) rank 501, (b) followers exactly 200,000, and (c) total supply 50,000,000,001.
- **When** the gate runs on each fixture.
- **Then** each returns `fail` for CH-01, CH-02 and CH-03 respectively. Boundaries are strict as written: rank <= 500, followers > 200,000, total supply <= 50,000,000,000. [AT-01, CH-01, CH-02, CH-03, NR-18]

## AT-02 — the gate blocks method work when the pair is not on Binance
- **Given** a recorded fixture that passes all five numeric criteria but has no Binance USDT market.
- **When** the gate runs and the orchestrator applies Gate 1.
- **Then** the gate returns `fail` with reason `not_on_binance`, and no signal is created for that pair. [AT-02, CH-06, CF-01]
