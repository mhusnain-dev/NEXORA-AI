# docs/02 — News Watch-Dog section (verbatim) — source: docs/02_architecture.md

## News Watch-Dog (D15)

- Runs continuously. Checks the TradingView crypto news pages (Markets, News, Crypto, top providers) every 5 minutes (PROPOSED interval).
- The AI classifies each new headline using `schemas/news_alert.schema.json`.

| Level | Example | Action |
|---|---|---|
| 1 Watch | Normal news worth knowing | Show in the app. Note to workers. |
| 2 Warning | Bad news about one coin (hack, delisting notice, lawsuit) | Alert the owner. Block the coin's new signals. Mark its open signals. |
| 3 Danger | Serious market-wide news | Alert at once. Orchestrator tells every worker to be careful. Pause all new signals. |

- Level 3 stays until the owner clears it. Level 2 ends when the owner clears it or after 6 hours with no new related headline (PROPOSED).
- Every alert shows the headline and link. The system never presents a news level as a fact about the market.
