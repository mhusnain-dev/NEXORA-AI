# docs/02 Architecture — orchestrator sections (verbatim)

## Confirmation rule (D06, D07, D08)

A signal is released only if all of these pass:

1. Gate 1: the coin passes coin hunting.
2. Gate 2: no Level 2 alert on the coin and no Level 3 alert on the market.
3. Votes, for the same pair, same market and same direction:
   - scalp (spot): at least 3 valid votes among the scalp-style voters;
   - swing (spot): both swing votes (`method-swing-fear-greed`, `method-swing-order-block`);
   - futures: at least 3 of the 4 futures skills (PROPOSED).
4. A valid vote: every condition passed, no relaxed threshold, still true at release time.
5. Each vote carries proof (the numbers behind each condition).
6. The orchestrator re-calculates the key numbers. A failed check removes the vote.
7. Scalp votes and swing votes are never mixed (PROPOSED).

Style of each voter: scalp = price-action, hidden-bullish, vi-smoothed-ha, sentiment, gains, engulfing-candle, support-rsi, consolidation, order-block-trades (the last four are PROPOSED as scalp, see open items). Swing = swing-fear-greed, swing-order-block. Blind trade does not vote.

Some methods cannot be true together (for example RSI near 30 versus RSI crossing 55). Signals may be rare. The Validator counts how often the rule is met. The rule is never loosened without the owner's approval.

## Orchestrator duties

1. Run the scan on schedule.
2. Send each coin only to workers that can apply.
3. Collect votes. Reject incomplete, late or code-check-failed votes.
4. Apply gates and the confirmation rule.
5. Handle a failed or slow worker: retry once, then continue without it and record the failure.
6. Control caution mode and tell every worker.
7. Remove duplicate signals, rank confirmed ones.
8. Log every decision with its reason.
9. Manage the LLM call budget (queue, cache, batch headlines).
10. Never create a vote itself and never relax a rule.

## Signal life

States: candidate, voting, confirmed, published, active, watching_dca, closed, withdrawn, expired, blocked_by_news. A signal closes by a take profit, the stop, expiry, withdrawal (a vote stopped being true before entry) or a news block. Every outcome is recorded for the Validator.

Entries 2 and 3 are `watch` entries. When price arrives, the Loss Guard re-runs the DCA checks and sends "buy now" or "skip".
