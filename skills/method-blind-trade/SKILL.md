---
name: method-blind-trade
description: "Blind-trade pair shortlist and always-on ladder tracker from study book 5.4 Method 6: shortlist candidate pairs with the existing coin-hunting criteria (CH-01…CH-06), then, once the owner supplies five price steps, monitor the ladder at each 15-minute UTC candle close, delivering one alert per step actually touched (to Telegram, with a Discord webhook fallback on failure) and selling each lot as price climbs one step at a time, with lot 1 sold at a 1-3 percent profit. Use when shortlisting long-term blind-trade pairs or tracking an owner-supplied ladder. Do not use as a signal source or a vote, do not generate or suggest price steps or investment criteria, send continuous alerts, or place orders - this tracker never contributes to signal confirmation."
---

# Method: Blind trade (ladder tracker, no vote)

## Source and status
- Study book 5.4 Method 6, verbatim in `references/book-5-4-method-6.md`; Cautions 15 and Corrections 12 in chapter 9.
- Status: BT-01 COURSE. BT-02 APPROVED (owner, Q-15 / OI-07, 2026-11-19) with test AT-37. BT-03 APPROVED (owner, Q-33 / OI-21, 2026-11-19) with test AT-41: the candidate-pair scan reuses coin hunting (CH-01…CH-06) and emits a shortlist only. BT-04 APPROVED (owner, Q-34 / OI-22, 2026-11-19) with test AT-42: the ladder monitor is an always-on worker that checks steps only at the 15-minute UTC candle close. BT-05 APPROVED (owner, Q-35 / OI-23, 2026-11-20) with test AT-43: one alert per step actually touched, delivered by `support-notifier` (NW-07/NR-27 handles retry and Discord fallback). CF-10 APPROVED: blind trade does not vote, so its output never counts toward the 3-vote scalp confirmation.
- APPROVED amount: $1000 total = five purchases of $200 (conflict C-09, Corrections 12). The title's $2000 is wrong.
- No stop on this tracker (COURSE, Caution 15). It needs price to recover and can lose a large part of the capital.
- RESOLVED (Q-15 / OI-07 / BT-02): the owner supplies the five price steps as five explicit prices per pair in the single config file. The tracker never derives, generates or suggests a step. The book's 600/400/300/200/100 is an example only, never a default.

## Data required
- The five price steps supplied by the owner in the single config file, in order from step 1 (highest price) to step 5 (lowest price). No default values. Config keys: `blind_trade_steps.<pair>` = an ordered list of exactly five positive prices, step 1 highest to step 5 lowest; never hard-code a price. [BT-02]
- Validation of those steps: exactly five prices, all positive, strictly decreasing. A missing pair, wrong count, non-positive price or non-decreasing order produces no ladder and no alerts (fail closed). [BT-02, AT-37]
- Closed candles, UTC, with each alert tied to its candle-close time and the step that triggered it (NR-01).
- A price feed for the tracked pair; the ladder is tracked, not traded.

## Candidate-pair scan (BT-03)
- Build the blind-trade candidate list from the existing coin-hunting gate only (CH-01…CH-06): rank within top 500, >200k followers, total supply in the millions up to 50 billion, at least 70% circulating, max supply locked, and coin hunting applies in every method. Add no other investment criterion. [BT-03, AT-41]
- The scan emits a **shortlist of candidate pairs only** — no price steps, no vote and no signal. Never derive or suggest a step (BT-02 unchanged) and never vote (CF-10 unchanged). No ladder or alert is built for a pair until the owner supplies its five valid steps in config. [BT-03, AT-41, BT-02, CF-10]
- Exclude any pair that fails a CH criterion. Missing or stale coin-hunting data fails closed: no candidate is produced. [BT-03, AT-41, SY-03]

## Monitoring cadence (BT-04)
- The ladder monitor runs as an **always-on worker** — continuously on Railway with no scheduled sleep or shutdown (Q-34). This is a deployment property, not a trading rule. [BT-04, AT-42]
- Check price steps **only at each 15-minute UTC candle close** (00, 15, 30, 45 past the hour), reusing the approved SY-09/NR-01 cadence and closed candles. Each alert stays tied to its candle-close time. No new cadence number, no faster or unclosed-price polling, and no change to SY-11 (≤6 page loads/min) or NR-01. [BT-04, AT-42, SY-09, NR-01, SY-11]
- Step-checking is deterministic price comparison, not an LLM call. Missing or stale price data at a check fails closed: no alert is raised. [BT-04, AT-42, SY-03]

## Step-alert delivery (BT-05)
- Deliver **one alert per ladder step actually touched**, checked at the 15-minute UTC candle close (BT-04/NR-01). Each alert carries its step number, lot number, price, data time and a plain-English reason and is tied to its candle-close time. [BT-05, AT-43, NR-01]
- Send to the **existing shared `TELEGRAM_CHANNEL_ID`** — no new channel field or secret. When a step is not touched, send no alert: there is no continuous "every moment" message. A touch on an unclosed (sub-candle) price produces no alert. [BT-05, AT-43, Q-35]
- Delivery, retry and the Discord webhook fallback are handled by `support-notifier` (NW-04, NW-07, NR-27): retry once, then fall back to Discord with a plain-English note that Telegram delivery failed. This skill only raises the alert; it does not deliver it. [BT-05, NW-07, AT-44]

## Steps
1. Read the five steps for the pair from the config file and validate them: exactly five positive prices in strictly decreasing order (step 1 highest to step 5 lowest), plus $200 per step. If the pair is missing, the count is wrong, any price is non-positive or the order is not strictly decreasing, produce no ladder and no alerts and report a plain-English fail-closed reason. Never derive, generate or suggest a step. [BT-02, AT-37, BT-01, CF-10]
2. Never emit a vote or a signal request from this skill; the orchestrator must ignore it for confirmation. [CF-10, AT-02]
3. As price degrades from step 1 to step 5, raise a buy alert at each touched step: buy one $200 lot at that step. [BT-01]
4. When price turns up from step 5 to step 4, raise a sell alert for the lot bought at step 5. Continue one lot per step as price rises, up to step 1. [BT-01]
5. At step 1, sell lot 1 at a 1 to 3 percent profit. [BT-01]
6. Repeat the cycle when the trend reverses: buy the five steps again from the start. [BT-01]
7. Add no stop and no take-profit rule beyond the lot-1 rule; both are not specified for this tracker. [BT-01, Cautions 15]
8. Record every alert with step number, lot number, price, direction (buy/sell), data time and a plain-English reason. Never place an order. [BT-01, SY-01, NR-01]

## Output
- An alert stream for `support-notifier`, not a `vote.schema.json` object. Each alert states the step, lot, action (buy or sell), price and data time.
- The ladder is built only from the owner's valid config steps (BT-02). With missing or invalid steps, output no alerts and a plain-English fail-closed reason; never substitute the book example or an invented price. [BT-02, AT-37]
- No `entry`, no `watch_levels`, no take-profit list and no vote: the orchestrator counts zero votes from this skill. [CF-10]
- Keep a plain-English log showing each touched step and the matching lot so the owner can replay the cycle.

## Safety
- Signals only for the rest of the system; this tracker never places an order, uses a wallet or withdraws. [SY-01, AT-31]
- No secret, key, cookie or token in files or logs. [SY-02, AT-30]
- Fail closed if the price feed is missing or stale: raise no alert. [SY-03]
- Never invent price steps or a stop. Use only the owner's five config steps (BT-02). The five-step method has no stop and can lose up to most of the capital (Caution 15); show that caution with the alerts. [BT-01, BT-02]
- Every owner-facing message carries the disclaimer and no promise of profit. [SY-07, AT-31]

## Schemas
- No vote schema is produced. Alerts follow the `support-notifier` event shape (see `docs/03` support-notifier).
- `schemas/worker_task.schema.json` only if a task envelope is needed for `as_of`; no vote or signal schema is used here. [CF-10]

## OPEN items
- RESOLVED (Q-15 / OI-07): the five steps come from the owner's config file under BT-02 (AT-37); never generated or suggested.
- Q-10 / OI-16 - price feed reading method: OPEN — not implemented, Phase 0 feasibility pending.
- RESOLVED (Q-33 / OI-21 / BT-03): the candidate-pair scan reuses coin hunting (CH-01…CH-06) and emits a shortlist only (AT-41); no criteria are invented.
- RESOLVED (Q-34 / OI-22 / BT-04): always-on worker checking steps only at the 15-minute UTC candle close, reusing SY-09/NR-01 (AT-42); no new cadence invented.
- RESOLVED (Q-35 / OI-23 / BT-05): one alert per step touched at the 15-minute UTC candle close to the shared Telegram channel (AT-43); retry once then Discord webhook fallback (NW-07/AT-44).
- No OI id yet - no stop and no maximum loss for this tracker: not specified by the book; Caution 15 is shown as a warning, not a rule.
