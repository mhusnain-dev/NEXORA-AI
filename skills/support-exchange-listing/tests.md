# Tests — support-exchange-listing

Static test cases only. No runnable harness exists in this planning pass; use recorded public endpoint responses, never live calls.

## Test 1 — Binance first
- Rule IDs: PR-10. Acceptance test: AT-16.
- Given: recorded public responses showing the pair on Binance (BTCUSDT), Bybit (BTCUSDT) and Bitget (BTCUSDT).
- When: the exchange-list skill builds the list.
- Then: the list starts with Binance, followed by Bybit and Bitget, each with its published symbol, and the result matches the `exchanges` shape in `schemas/signal.schema.json`.

## Test 2 — Order after Binance is a flagged parameter
- Rule IDs: PR-10, OI-17, Q-23. Acceptance test: AT-16 (full order Binance, Bybit, Bitget, OKX).
- Given: the pair on all four exchanges, and the config value `exchange_order_after_binance` set to `["Bybit", "Bitget", "OKX"]`.
- When: the list is built.
- Then: the order is Binance, Bybit, Bitget, OKX and the response carries a PROPOSED flag for owner review. Changing the config value changes the order without a code edit.

## Test 3 — Pair absent on an exchange
- Rule IDs: PR-10, SY-01. Acceptance test: AT-16.
- Given: recorded responses where the pair trades on Binance but not on OKX.
- When: the list is built.
- Then: OKX is omitted, no symbol is invented, and `complete` is still true because every exchange was successfully checked.

## Test 4 — Failed call fails closed
- Rule IDs: SY-03, PR-10. Acceptance test: AT-28 (timeout handling pattern).
- Given: a recorded failure or timeout for the Bitget endpoint.
- When: the list is built.
- Then: `complete` is false, only the successfully read exchanges are listed, and the orchestrator releases no signal on this incomplete listing. No retry bypasses request weights.
