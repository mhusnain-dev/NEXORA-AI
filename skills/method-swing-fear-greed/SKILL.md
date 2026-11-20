---
name: method-swing-fear-greed
description: Run swing Method 1 on a coin that passed coin hunting — require a valid 1M Insider Trend (Bullish or Middle permits, Bearish blocks) and buy 30% when the CoinMarketCap Fear & Greed Index first reaches 19, with a further 30% at 9. Use for spot swing buys after both gates pass. Do not use for scalp votes, futures shorts, order-block swing entries, or when the 18-candle Insider Trend reading is missing; the Insider Trend is a filter only and never creates an entry by itself.
---

# Method: swing Fear & Greed

## Source and status
- Source: study book chapter 6 "Method 1: Fear & Greed" and the swing rules above it, copied verbatim in `references/study_book_swing_fear_greed.md`; Insider Trend levels from study book 2.2; Fear & Greed levels from study book 3.5. Numeric definitions: `docs/04` NR-20, NR-18, NR-01, NR-16. Rule IDs: `docs/11` SF-01, IT-01, FG-01, CH-06, PR-05, PR-07, PR-08. Behaviour: `docs/03` section C.
- Status:
  - SF-01 (first buy when index <= 19, DCA when <= 9): APPROVED (owner; NR-20 approved in Q-01 group 5). Book 6 / APPROVED.
  - Coin Hunting as a mandatory swing condition: APPROVED (CH-06; owner Q-02). Values NR-18 APPROVED.
  - Insider Trend on 1M as a mandatory directional filter: APPROVED (owner answer to Q-02 follow-up; IT-01). Bullish (price >= M1) or Middle (M2 <= price < M1, transitional — caution) permits a swing spot buy. Bearish (price < M2) blocks it and points to a futures short. A reading must exist. The filter never generates an entry by itself.
  - Fear & Greed as a separate mandatory condition: APPROVED (owner Q-02 follow-up).
  - Take profits 8%, 9%, 10%: APPROVED (PR-07). No stop: COURSE (book 6 and 5.3). DCA is the only response to a falling price.
  - Entry 2 / Entry 3: RESOLVED (Q-16, 2026-11-19) — condition-based watch entries with no fixed price. For Method 1, E2 = "index <= 9". Report the condition; emit no price until it becomes true. E3 is not part of Method 1. This refines D11's "watch prices" so no price is invented.
  - Extraction of TradingView / CoinMarketCap readings: OPEN — not implemented pending Phase 0 (Q-10). TradingView is the analytical source of truth.
- All approved numeric defaults live in the shared configuration file, never inline (`docs/04` rule 2).

## Data required
- Closed UTC candles for the coin/USDT pair as of the scan candle close [NR-01].
- Coin Hunting result: rank, followers, total supply, circulating supply, max supply, Binance listing [NR-18, CH-01–CH-05].
- Insider Trend on the 1M chart: the latest 18 candles, S (lowest low), R (highest high), M1 = (S + R) / 2, M2 = (S + M1) / 2, and the current price. With fewer than 18 candles there is no reading [IT-01].
- CoinMarketCap Fear & Greed Index value with its read time [NR-20, FG-01].
- Chart levels and the Insider Trend reading come from TradingView through Playwright; the extraction method is OPEN pending Phase 0 (Q-10). Do not substitute an independently calculated value or invent a state.

## Steps
1. Confirm Coin Hunting passed (Gate 1). If it failed or its data is stale, return `none` with no vote. [SF-01, CH-06, NR-18]
2. Read the Insider Trend on the 1M chart from the latest 18 candles: S = lowest low, R = highest high, M1 = (S + R) / 2, M2 = (S + M1) / 2. If fewer than 18 candles exist or the reading cannot be read, fail closed — no vote. [IT-01, NR-01]
3. Classify the zone: Bullish if price >= M1; Middle if M2 <= price < M1; Bearish if price < M2. Permit a swing spot buy only in Bullish or Middle. Middle is transitional — record caution, do not treat it as fully bullish. Bearish blocks the buy and points to a futures short, which this skill does not create. The Insider Trend is a filter, not an entry. [IT-01, SF-01]
4. Read the Fear & Greed Index. It is a separate mandatory condition. For the first buy, proceed only while the index is <= 19; otherwise return `none`. [SF-01, NR-20, FG-01]
5. Set the entry to the current price at the moment the index first reaches <= 19, and size it at 30% of total capital. [SF-01, NR-16, PR-05]
6. Record the E2 DCA condition: a further 30% of total capital when the index first reaches <= 9 (RESOLVED — Q-16). Report this as a `watch_conditions` condition; the book gives no price, so emit no watch-level price until the condition becomes true. [SF-01, NR-20, PR-05, Q-16]
7. Publish take profits at 8%, 9% and 10% from the entry price. There is no stop; DCA is the response to a falling price. [SF-01, PR-07, PR-08]
8. Emit a `buy` vote only if every condition is fully true and still true at release, with evidence attached; otherwise `none`. AI interpretation never overrides a failed code check. [CF-06, CF-07, NR-01]

## Output
- `schemas/vote.schema.json`: market `spot`, style `swing`, direction `long`, verdict `buy` or `none`, `entry` (current price at first <= 19), `rule_ids` (at least SF-01, IT-01, FG-01, NR-20), and short plain-English `reasoning` naming the Insider Trend zone and the Fear & Greed value.
- `evidence`: captured 1M Insider Trend levels and the Fear & Greed reading with read times; the extraction method used, or the OPEN Phase 0 limitation (Q-10).
- `watch_levels`: report E2 only as the condition `index <= 9` (RESOLVED — Q-16); no fixed price is emitted until the condition is true. E3 is not part of Method 1.
- Take profits (8/9/10%) and the absence of a stop are added by `signal-engine-lifecycle` from the swing style, not by this worker.

## Safety
- Signals only: no order placement, wallet access, transfer or withdrawal. [SY-01]
- Fail closed on missing, stale or failed data, fewer than 18 monthly candles, a timed-out worker, a session problem, or no valid LLM model. [SY-03, CF-06]
- No relaxed threshold, no partial credit; a vote is valid only while every condition remains true at release. The orchestrator re-checks key numbers in code. [CF-06, CF-08]
- Never bypass a captcha or site verification; on a hurdle alarm the owner, stop using the site and fail closed. Respect <= 6 Playwright page loads per minute (rule SY-11, test AT-34).
- Never promise or imply profit; every signal carries the disclaimer. No secrets in the vote or logs. [SY-07]
- A Bearish Insider Trend blocks the spot buy. Pointing to a futures short is informational only — this worker never votes on futures.

## Schemas
- Input: `schemas/worker_task.schema.json`. Output: `schemas/vote.schema.json`.
- The signal built later validates against `schemas/signal.schema.json` (every entry has >= 3 take profits; swing needs no stop).

## OPEN items
- RESOLVED (Q-16): E2 is the condition `index <= 9`, reported as a watch condition with no fixed price until it is true. No price is invented (D11 "watch prices" refined).
- OPEN — not implemented (Q-10; conflicts C-13–C-15): how TradingView and CoinMarketCap readings are extracted. Phase 0 feasibility is pending owner review. TradingView stays the analytical source of truth; no independent indicator engine, no arbitrary tolerance, no silent substitution.
