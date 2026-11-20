---
name: support-exchange-listing
description: Use when a confirmed signal needs the exchanges where the pair trades, in the owner's order, with the exact symbol on each exchange, read from public market-data endpoints. Do not use to check coin-hunting criteria, to place an order, or with private or key-protected endpoints.
---

# Support: exchange listing

## Source and status
- Owner decision D10 (`docs/01_project_brief.md`): Binance has top priority; Bybit, Bitget and OKX follow in that order (approved 2026-11-19, Q-23). Traceability PR-10, test AT-16.
- `docs/06_data_sources_and_tools.md` Binance section: public market data needs no key; read each provider's official documentation before coding.
- Study book 2.2 names Binance, Bybit, Bitget and OKX for the 1M chart. Verbatim extracts: `references/reference-exchange-listing.md`.
- Status: APPROVED (full order Binance, Bybit, Bitget, OKX — Q-23, OI-17 resolved) + COURSE (the book's exchange list).

## Data required
- Pair (base and quote, normally USDT) and market (spot or futures).
- Public exchange-info or ticker endpoints of each exchange. Endpoint paths and field names must come from the official docs of that exchange, not from memory.
- No API key, cookie or session is needed or allowed.

## Steps
1. Query the public market-data endpoint of each exchange in turn: Binance, Bybit, Bitget, OKX. Use only public endpoints and cache static exchange info. [PR-10]
2. For each exchange, record the exact symbol the pair trades under, as published by that exchange. Include only exchanges where the pair really trades. [PR-10]
3. Order the result with Binance first. After Binance use the named configurable parameter `exchange_order_after_binance` with default `["Bybit", "Bitget", "OKX"]`. This order is APPROVED (Q-23). [PR-10, OI-17, Q-23]
4. If the pair is not found on an exchange, leave it out. Do not insert a placeholder or an invented symbol. [PR-10, SY-01]
5. If a call fails or times out, mark the result `incomplete: true`, keep only the exchanges actually read, and report the failure. The orchestrator then fails closed; no signal is released on an incomplete listing. [SY-03]
6. Respect each exchange's request weights. Never use a wallet, trading, withdrawal or account endpoint here. [SY-01, SY-02]

## Output
`exchanges`: an ordered array of `{name, symbol}`, matching the `exchanges` field of `schemas/signal.schema.json`; plus `complete` (true or false) and `rule_ids`. No vote is created here.

## Safety
- Signals only. No order placement, wallet or withdrawal.
- Public endpoints only. No keys, cookies or session files in code, logs or the repository.
- Never invent an exchange or symbol; fail closed on failed data.
- Use simple English and do not promise or imply profit.

## Schemas
- Task input: `schemas/worker_task.schema.json`.
- Output shape: `exchanges` array in `schemas/signal.schema.json`.
- No dedicated support-worker result schema is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- RESOLVED (Q-23/OI-17): the full order Binance, Bybit, Bitget, OKX is approved and implemented as the named configurable parameter `exchange_order_after_binance` (default Bybit, Bitget, OKX). No review flag remains.
- Endpoint paths and fields for Bybit, Bitget and OKX must be confirmed from official docs (docs/06 discovery task); do not hard-code guessed fields.
