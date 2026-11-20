# Tests — method-gains

Static test cases for the planning pass. Use recorded Binance gainer lists, symbol searches, official Binance page captures and candle fixtures only; no live data and no runnable harness exists yet. Test the source layer with recorded fixtures, never by browsing live pages.

## AT-02 / GA-01, NR-19 — settled gainer checks pass when the GA-08 source is clean
- **Given** a recorded Binance fixture: top 7 spot USDT gainer; listed against USDT, FDUSD and USDC; 24h pump 25%; first trading date 10 months ago. Recorded official page captures show no active Monitoring Tag on the base asset and no relevant announced delisting.
- **When** the worker evaluates the vote.
- **Then** the four checkable GA-01 conditions are `passed: true`; the GA-08 tag and delisting conditions are `passed: true` on the recorded captures; GA-07 is checked on the 1H PROPOSED parameter and can pass; verdict can be `buy` with the entry set to the confirming-candle close. [AT-02, GA-01, GA-07, GA-08, NR-19, AT-36]

## AT-36 / GA-08 — active Monitoring Tag on the base asset disqualifies
- **Given** a recorded Markets Overview / Monitoring capture where the base asset carries an active Monitoring Tag, while its trading pairs show no tag.
- **When** the worker evaluates GA-08 condition 6.
- **Then** the condition is `passed: false`, verdict is `none`, and the reason names the active Monitoring Tag. Checking only the pair is not enough to pass. [AT-36, GA-08, NR-19]

## AT-36 / GA-08 — announced delisting: token vs single pair
- **Given** recorded Delisting announcements: one case names the base asset in a token delisting, another removes only one trading pair of the asset.
- **When** the worker evaluates GA-08 condition 7.
- **Then** the token delisting disqualifies the asset (`passed: false`, verdict `none`); the single-pair removal disqualifies only that pair and does not, by itself, disqualify the asset. The two cases are distinguished in the evidence. [AT-36, GA-08, NR-19]

## AT-36 / GA-08 — clean asset passes with evidence captured
- **Given** recorded official captures with no active tag and no relevant delisting.
- **When** the worker completes the GA-08 checks.
- **Then** both conditions pass and the evidence records the source, timestamp, asset/pair and announcement details for replay. `rule_ids` includes GA-08. [AT-36, GA-08]

## AT-36 / GA-08 — stale, missing, unreadable or ambiguous source fails closed
- **Given** recorded cases where the Monitoring or Delisting capture is missing, stale, unreadable, or the asset match is ambiguous.
- **When** the worker evaluates the affected GA-08 condition.
- **Then** that condition is UNVERIFIED (`passed: false`), verdict is `none` with a plain-English reason, no entry price is emitted, and missing information is never treated as proof that the coin is safe. [AT-36, GA-08, SY-03, CF-06]

## AT-36 / GA-08, SY-11 — page-load limit, per-scan cache and source failure
- **Given** a scan with several finalist coins and recorded page captures, plus a case where a page raises a session hurdle or fails to load.
- **When** the Gains method reads the official pages.
- **Then** total Playwright page loads stay within ≤6 per minute (AT-34); results are cached within one scan keyed by `as_of` and never reused in another scan; a session hurdle raises `SessionProblem`, alarms the owner and fails closed; a source failure records the reason and produces no buy vote. The source layer is modular so a verified official API can be added later without changing the vote rules. [AT-36, GA-08, SY-11, AT-34, AT-12]

## AT-06 / GA-01, NR-19 — pump outside 10 to 40 percent fails
- **Given** a recorded fixture that passes rank and the three pairs but shows a 24h pump of 45 percent.
- **When** the worker evaluates the vote.
- **Then** verdict is `none` and GA-01 is `passed: false`. The band is 10 to 40 percent inclusive; it is not widened. [AT-06, GA-01, NR-19]

## AT-06 / GA-01, NR-19 — newly listed coin fails the age check
- **Given** a recorded fixture where the coin's first trading date is 6 months ago.
- **When** the worker evaluates the vote.
- **Then** verdict is `none`; the coin is not at least 8 months old and no newly listed coin is accepted. [AT-06, GA-01, NR-19]

## AT-06 / GA-01, NR-19 — only two listed pairs fails
- **Given** a recorded fixture where the base asset search returns USDT and FDUSD pairs but no USDC pair.
- **When** the worker evaluates the vote.
- **Then** verdict is `none` and GA-01 is `passed: false`; the three-pair rule (USDT, FDUSD and USDC) is not relaxed. [AT-06, GA-01, NR-19]

## AT-06 / GA-07, NR-09, Q-14 — basic price action checked on 1H
- **Given** a recorded fixture that passes all checkable gainer conditions, with basic price action present on 1H but absent on 4H.
- **When** the worker reaches the GA-07 check.
- **Then** GA-07 passes on the 1H PROPOSED parameter `gains_price_action_timeframe` = `1h` and is labelled as PROPOSED; the 4H reading is not used for GA-07. [AT-06, GA-07, NR-09, Q-14]
