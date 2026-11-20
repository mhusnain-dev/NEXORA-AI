---
name: support-risk-sizing
description: Use when a spot or futures signal needs entry sizes, stop, position size, leverage, liquidation and combined-risk checks, including the 1% default risk cap and 5x default leverage cap. Do not use to place an order, to set a trading rule not in the docs, or when a required number is still OPEN.
---

# Support: risk and sizing

## Source and status
- Study book 5.3 and Chapter 7 (spot sizes 30/30/40, weighted average), Chapter 8 (futures risk), Corrections 3, Cautions 16. Verbatim extracts: `references/reference-risk-sizing.md`.
- `docs/05_indicator_specs.md` (futures sizing formulas), `docs/02_architecture.md` (Prices), `docs/11_traceability_matrix.md` (PR-05, FU-01 to FU-04, FU-05, FU-06, PR-08), `docs/09_acceptance_tests.md` (AT-14, AT-15).
- Status: COURSE (spot sizes) + APPROVED (FU-01 stop on every signal, FU-02 risk 1% default and never above 5%, FU-03 leverage cap 5x and never above 20x, NR-23 stop buffer 0.5 x ATR, FU-10 exact liquidation from official Binance data via Playwright or the read-only API key; percentages-only sizing Q-18/OI-15 resolved) + PROPOSED (FU-04 2x liquidation fallback, FU-05 50/30/20 entries, FU-06 1R/2R/3R with 40/30/30 closes — reviewed and accepted as parameters, Q-29) + REMOVED (the NR-23 5% maximum stop distance — Q-17 part 2 / OI-14 part 2; no stop-distance cap). OI-14 is fully resolved under Q-17.
- All numeric defaults live in the configuration file, never inline. PROPOSED values are named, configurable parameters with the stated defaults and are flagged for owner review.

## Data required
- Spot: entry prices E1, E2, E3 and style (scalp or swing).
- Futures: entry and stop levels read from TradingView (nearest resistance or support zone plus the buffer), ATR(14), all planned entry prices, risk percentage, leverage cap and margin mode. Sizing is expressed as percentages only (Q-18); no account value is supplied or used.
- `stop_buffer_atr` = 0.5 (NR-23); `risk_pct` default 1% with absolute cap 5%; `leverage_cap` default 5 with absolute maximum 20; isolated margin. No `stop_max_pct` — the 5% stop-distance cap was removed (Q-17 part 2).
- Exact liquidation source: official Binance maintenance-margin tier data under FU-10, read by one of two alternative methods: Playwright/official docs (default) or the read-only Binance API key (`BINANCE_API_KEY` / `BINANCE_API_SECRET`, env vars only — no trading or withdrawal permission, IP-restricted, never logged). Config keys (single config file, no invented address or endpoint): `futures_liquidation_source` (named official source, address from official docs), `futures_liquidation_read_method` (default `playwright`; alternative `binance_readonly_api`) and `futures_liquidation_cache_scope` = `scan` (cache within one scan keyed by `as_of`, never across scans). Capture evidence (source, read method, timestamp, symbol, tier data). Official endpoint and fields come from official docs during discovery. The CoinGlass heatmap is market-wide context under NR-13, not this exact price; CoinMarketCap has no liquidation field and is not used here. [FU-10, FU-04, NR-13, AT-38]
- The stop and zone levels come from TradingView. Code only does the risk and sizing maths on values it reads.

## Steps
1. Spot: set E1 to 30%, E2 to 30% and E3 to 40% of planned capital. Show percentages only, never dollars. [PR-05, PR-04]
2. Futures: require a stop on every signal, beyond the nearest zone plus 0.5 x ATR. Reject a futures signal with no stop. [FU-01, NR-23]
3. Use `risk_pct` default 1% and never above 5%. Per Q-18 (OI-15 resolved), show `risk_pct` and position size as percentages only — no dollar account value is used or invented. The read-only Binance balance stays reserved for Loss Guard. Do not release a signal with an invented account value. [FU-02, Q-18]
4. Compute the sizing relationships from the values read: `stop_distance = abs(entry - stop)`; leverage is derived from size and stop and must be at or below `leverage_cap` (default 5, never above 20). Report percentages only. [FU-03, NR-23, Q-18]
5. Liquidation: use isolated margin. First try the exact liquidation price from official Binance maintenance-margin tier data (FU-10) using the configured read method — Playwright/official docs (default) or the read-only Binance API key. Read the source, capture evidence (including which method was used), cache within the scan, and compute the exact price from the official tiers. If the reading is missing, stale, unreadable or ambiguous, mark the exact price UNVERIFIED and do not show it; fall back to the PROPOSED 2x-stop distance estimate (FU-04), labelled "estimate, not exact" with a flag. No threshold is relaxed and the signal can still be released. A session hurdle raises SessionProblem and uses the same flagged fallback. Do not substitute the CoinGlass market-wide heatmap or a CoinMarketCap field for this exact price. Never present the estimate as an exact price. [FU-10, FU-04, NR-13, AT-38, SY-11]
6. With up to 3 entries, use the named configurable parameter `futures_entry_sizes` default `[50, 30, 20]` (PROPOSED). Place all entries before the stop and calculate combined risk as if every entry fills and the stop is hit. [FU-05]
7. Require at least 3 take profits for every entry, spot and futures. Futures take profits are 1R, 2R, 3R of that entry's stop distance with closes 40%, 30%, 30% (PROPOSED, named parameter `futures_tp_close_pct`). [PR-08, FU-06]
8. Validate the final checks: stop present, `risk_pct` <= 5% (default 1%), `leverage` <= 20 (default 5), margin mode isolated, liquidation distance >= 2 x stop distance, combined risk computed with all entries filled, and 3 or more take profits per entry. Reject the signal if any check fails. [FU-01, FU-02, FU-03, FU-04, PR-08]
9. Do NOT apply any maximum stop-distance cap: NR-23 `stop_max_pct` (5%) was REMOVED (Q-17 part 2). A stop beyond 5% is not rejected for that reason alone. The 5% limit is risk per trade only (FU-02), which is still enforced. [NR-23, FU-02, AT-39]

## Output
`spot`: `{sizes_pct: [30, 30, 40]}`. `futures`: `{stop, risk_pct, size, leverage, liquidation_price, liquidation_source, liquidation_evidence, margin_mode: isolated, combined_risk, checks_passed}`. When the exact source is UNVERIFIED, `liquidation_price` carries the 2x estimate, `liquidation_source` = `estimate`, and `flags` includes the fallback notice; the exact price is not shown. Add `flags` listing PROPOSED parameters, the liquidation fallback (when used) and any UNVERIFIED reading, plus `rule_ids`. No `stop_max_pct` field. No vote is created here. [FU-10, FU-04, AT-38, AT-39]

## Safety
- Signals only. No order placement, wallet or withdrawal.
- Fail closed: reject a signal when a required number or stop is missing or unresolved.
- Never invent an account size, a liquidation price, an indicator value or an indicator state.
- PROPOSED values are configurable and flagged; OPEN values are not implemented.
- Never promise or imply profit. Use simple English. Never log a secret.

## Schemas
- Task input: `schemas/worker_task.schema.json`.
- Output shapes: `entries` and `futures` fields of `schemas/signal.schema.json` (including `risk_pct` maximum 5, `leverage` maximum 20, `margin_mode: isolated`, `stop_after_tp1: break_even`).
- No dedicated support-worker result schema is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- RESOLVED (Q-18/OI-15): signals show risk and size as percentages only; the read-only Binance balance is reserved for Loss Guard. No dollar account value is used.
- RESOLVED (Q-17 / OI-14 parts 2-3): exact liquidation via official Binance data under FU-10 (AT-38) with a flagged 2x fallback; NR-23 5% maximum stop distance removed (AT-39). No stop-distance cap.
- All futures sizing values marked PROPOSED (FU-04, FU-05, FU-06, expiry rules): named configurable parameters with the stated defaults, reviewed and accepted as parameters under Q-29, still flagged for review.
