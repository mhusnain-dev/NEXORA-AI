---
name: support-liquidity
description: Use when a method needs the NR-13 liquidity check on a marked support at 12h, 24h or 48h using the Coinglass liquidation heatmap through Playwright. Do not use when the Coinglass session has a problem, when the reading method is unavailable, or to create a vote on your own.
---

# Support: liquidity

## Source and status
- Study book 3.5 (Coinglass liquidation heatmap and the liquidity rule) and 5.4 Method 1 step 3 (12h, 24h, 48h). Verbatim extract: `references/reference-liquidity.md`.
- `docs/04_numeric_rules_draft.md` NR-13 ("darker area", "in the millions": top third of the colour scale and at least 1,000,000 USD on 12h; price action also needs 24h and 48h), `docs/06_data_sources_and_tools.md` (Coinglass access, discovery task, session rules), `docs/11_traceability_matrix.md` (PA-03, SE-01, SY-03), `docs/09_acceptance_tests.md` (AT-02, AT-12).
- Status: APPROVED (NR-13 as drafted, owner answer Q-01 group 3) + COURSE (book rule). OPEN: how to read the colour scale and amounts from the page (Q-10, OI-16, docs/06 discovery task).
- The helper only applies the settled numeric definition. The mechanism that extracts the reading from Coinglass is not implemented until Phase 0 proves it.

## Data required
- Marked support level from the caller (price), pair, and the list of ranges to check: 12h, 24h, 48h.
- Coinglass liquidation heatmap page read through the owner's Playwright session (coinglass.com/pro/futures/LiquidationHeatMap).
- Page network responses first; screenshot or image reading only as a last resort and with a model chosen by the model self-test.
- `at_level_pct` = 0.3% from NR-07/NR-13; the displayed amount at the level in USD; the level's position in the colour scale.

## Steps
1. For each requested range (12h, 24h, 48h), open the Coinglass liquidation heatmap through Playwright and read the data for the marked level. Respect the shared limit of at most 6 page loads per minute; do no parallel flooding. [NR-13, SY-11]
2. Apply the settled test: the level, including a +/- `at_level_pct` band of 0.3%, must lie in the top third of the colour scale and the displayed amount there must be at least 1,000,000 USD on the 12h range. When the caller asks for 24h and 48h (price action method), require the same on every requested range. [NR-13, PA-03]
3. Return `valid: true` only if every requested range passes. Any failed or unreadable range gives `valid: false` and no vote. [NR-13, SY-03]
4. Record, per range, the range, the level used, the colour-zone reading, the displayed amount in USD and the page-data reference. Store the raw capture so the check can be replayed. [NR-13, CF-07]
5. On a login wall, verification request, block or any hurdle: raise `SessionProblem`, stop using the site, and return no result. Never bypass a captcha or verification. [SY-03, NW-05]
6. If a vision model is needed to read an image, use only a model approved by the model self-test and record which reading-method version was used. The choice of method is OPEN — not implemented; do not silently switch methods. [SY-04]

## Output
`valid` (true or false), `data` (one entry per requested range with `range`, `level`, `colour_zone`, `amount_usd`, `source_ref`), `reading_method` (marked "OPEN — not implemented" until Phase 0 decides it), `session_problem` (true or false), `rule_ids`. On a session problem return no result at all.

## Safety
- Signals only. Never place an order.
- Fail closed: missing, stale or unreadable data gives no result and no vote.
- Never invent a darker-area reading, a USD amount or a colour zone.
- Never bypass captchas or site verification. Never log a cookie, session file or secret.
- Use simple English. Do not promise or imply profit.

## Schemas
- Task input: `schemas/worker_task.schema.json`.
- Contributes a condition and evidence to `schemas/vote.schema.json` and `schemas/signal.schema.json`.
- No dedicated support-worker result schema is specified in `schemas/` (not specified; ask the owner if one is needed).

## OPEN items
- Reading method (page network data, image plus vision model, or another route) and the sites' terms for automated access: OPEN — not implemented (Q-10, OI-16; risk R-04). Phase 0 must prove it on at least 3 coins and 2 timeframes before it is finalised.
- Do not introduce arbitrary tolerances around the colour scale or the USD amount; only the `at_level_pct` band from NR-13 is applied.
