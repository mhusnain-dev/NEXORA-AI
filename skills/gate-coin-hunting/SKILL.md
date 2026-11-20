---
name: gate-coin-hunting
description: Run the coin-hunting gate on a Binance USDT pair using the five study-book 4.1 criteria, confirm the pair trades on Binance, and return pass or fail with the five values. Use before any method is applied to a coin and when refreshing the daily cache. Do not use to vote on a signal, to read indicators or chart levels, to check news, or to place any order; this gate emits no Vote.
---

# Gate: coin hunting

## Source and status
- Source: study book 4.1, copied verbatim in `references/study-book-4-1-coin-hunting.md`. Numeric definitions: `docs/04` NR-18. Behaviour: `docs/03` section B, `docs/06`, `docs/02`.
- Status: CH-01, CH-02, CH-03, CH-04 and CH-05 are COURSE (study book 4.1). CH-06 (coin hunting applies in every method) is APPROVED. The NR-18 numbers are APPROVED as drafted (owner answer to Q-01 group 5). The Binance-listing confirmation is part of this gate's duty in `docs/03` section B.
- No OPEN items. The NR-18 numbers live in the shared configuration file, never inline in code (`docs/04` rule 2).

## Data required
- CoinMarketCap API: rank, circulating supply, total supply, max supply (`docs/06`). The API key is read from the environment only; never print, log or store it.
- CoinMarketCap public page read with Playwright for the follower (star) count when the API plan does not return it (`docs/06`).
- Binance public market data (`GET /api/v3/exchangeInfo`) to confirm the pair trades on Binance. No key is needed (`docs/06`).
- UTC time. Cache the slow fields (rank, followers, supply) and refresh them daily; each cached value carries the time it was read (`docs/02`, `docs/06`).

## Steps
1. Read the five values for the pair (rank, follower/star count, total supply, circulating supply, max supply) and the Binance listing. If any field is missing, stale or failed, return `fail` with reason `data_unavailable`; never guess a value (fail closed). [CH-01, CH-02, CH-03, CH-04, CH-05, NR-18]
2. Criterion 1 — pass only if rank <= 500. [CH-01, NR-18]
3. Criterion 2 — pass only if followers (star count) > 200,000. [CH-02, NR-18]
4. Criterion 3 — pass only if total supply is between 1,000,000 and 50,000,000,000 tokens. [CH-03, NR-18]
5. Criterion 4 — pass only if circulating supply divided by total supply >= 0.70 (at least 70% released). [CH-04, NR-18]
6. Criterion 5 — pass only if a finite max supply is listed ("max supply locked"). A listed max supply is the only proof used; do not infer one from a listing. [CH-05, NR-18]
7. Confirm the pair trades on Binance with a USDT market using Binance public exchange info. If it does not, return `fail` with reason `not_on_binance`. [CH-06]
8. Cache the five values with their read time. Refresh the slow fields (rank, followers, supply) daily; do not reuse a value older than one day. [CH-01, CH-02, CH-03, CH-05, NR-18]
9. Return `pass` only when all five criteria and the Binance listing check pass. Otherwise return `fail` with the list of failed criteria. This gate runs before every method; it never creates a Vote. [CH-06]

## Output
- `pass` or `fail`, plus the five values (rank, followers, total supply, circulating supply, max supply), the circulating/total ratio, the Binance listing result, each read time, and the reason for any failure.
- No Vote and no signal. Method workers and the orchestrator use this result as Gate 1 (CF-01).

## Safety
- Fail closed: a missing, stale or failed read gives `fail`, never a pass and never an invented number. [SY-03]
- Signals only. No order placement, wallet or withdrawal. [SY-01]
- Never print, log or store the CMC key; keep it in an environment variable.
- Report the figures exactly as read. Do not add a threshold, field or method that is not in NR-18.

## Schemas
- No gate-output schema is defined in `schemas/`. Return the pass/fail record described in "Output".
- This gate does not write `schemas/vote.schema.json` or `schemas/signal.schema.json`.
