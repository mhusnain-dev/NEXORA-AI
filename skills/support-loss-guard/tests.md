# Tests — support-loss-guard

Static test cases only. No runnable harness exists in this planning pass; use recorded fills, prices, candles and headlines, never live data.

## Test 1 — Spot down 1% then down 3%
- Rule IDs: LG-01, LG-02, SY-02. Acceptance test: AT-19.
- Given: an open spot signal with recorded fills and price 1% below entry, then 3% below entry.
- When: the loss guard checks each level.
- Then: at -1% it sends a "watch" message and takes no course action; at -3% it runs the DCA checks and sends "buy now" or "skip". It never sells at -3%.

## Test 2 — Watch entry arrival at 0.2%
- Rule IDs: PR-04, NR-22, LG-02. Acceptance test: AT-17.
- Given: watch entry E2 at 90 and a recorded price of 89.82 (0.2% away).
- When: price arrives at the watch level.
- Then: the 4H DCA-1 checks are re-run and a "buy now" or "skip" message is sent. At 90.5 (about 0.6% away) no re-check is triggered at that step.

## Test 3 — Weighted average and take profits after a DCA fill
- Rule IDs: LG-03, PR-09. Acceptance test: AT-18.
- Given: filled entries at 100 (30%), 90 (30%) and 80 (40%), style scalp.
- When: DCA-2 fills.
- Then: the average is 89 and the extra take profits are 89.89, 90.78 and 91.67 (average x 1.01, 1.02, 1.03), shown from the average in addition to the entry-based take profits.

## Test 4 — Futures stop and cooldown, no adding to a loser
- Rule IDs: LG-05, NR-24, FU-08. Acceptance test: AT-20.
- Given: a futures position whose stop is hit at a recorded time, and a new setup on the same coin and direction 12 hours later.
- When: the loss guard evaluates the new setup.
- Then: the loss is shown as planned, a 24h cooldown is applied, the new signal is blocked, and no "buy more" suggestion is ever produced for the losing futures trade.

## Test 5 — Futures TP1 moves stop to break-even
- Rule IDs: LG-06. Acceptance test: AT-21.
- Given: a futures position with entry 100 and stop 97 whose TP1 at 103 is recorded as hit.
- When: the loss guard processes TP1.
- Then: the stop is moved to break-even (100) and the action is sent through the notifier. No profit is promised.
