# 01. Project brief

## Goal

A web app that watches Binance USDT pairs and produces real-time trading signals for spot and futures. Each signal gives the coin/USDT pair, the exchanges where it is listed (Binance first), one to three entry prices, and at least three take profits for every entry. A signal is released only when the mandatory gates pass and enough method workers agree, each with proof.

The system is an orchestrator over AI workers. Each trading method from the study book is one skill given to one worker.

## Scope

In scope for version 1: scanning, workers, voting, signals, news watching, loss guard, validation in shadow mode, web dashboard, Telegram alerts, deployment on Railway.

Out of scope: order execution, wallets, accounts, copy trading, any claim of guaranteed results.

## Decisions (status APPROVED unless stated)

| ID | Decision |
|---|---|
| D01 | First version is a web app. Everything is deployed on Railway. |
| D02 | Backend and workers in Python. Dashboard in JavaScript. |
| D03 | The LLM is NVIDIA NIM through the owner's API key (OpenAI-style API). A model self-test decides which models are used (see `docs/02_architecture.md`). |
| D04 | Data: Binance API (public data and a read-only key), CoinMarketCap API key. |
| D05 | TradingView and Coinglass are read with Playwright using the owner's logged-in sessions. |
| D06 | Two mandatory gates: coin hunting and market news. |
| D07 | Scalp and futures signals need at least 3 valid votes. Swing signals need only the two swing votes plus both gates. Methods may use different timeframes. Every vote must be fully true and still true at release. |
| D08 | The Blind trade method does not vote (it has no buy trigger). |
| D09 | Scan every Binance USDT pair that passes coin hunting, every 15 minutes. |
| D10 | Binance has top priority in the exchange list. Bybit, Bitget and OKX follow in that order (approved 2026-11-19, Q-23). |
| D11 | Entries are the first entry plus DCA-1 and DCA-2. Entries 2 and 3 are shown as watch prices and re-checked live when price arrives ("buy now" or "skip"). |
| D12 | Every entry, in spot and futures, gets at least three take profits. |
| D13 | Spot take profits: scalp 1%, 2%, 3%. Swing 8%, 9%, 10%. Each is measured from its own entry. After a DCA fill also show take profits from the weighted average price. |
| D14 | Alerts go in real time to the web app and to a Telegram channel. When TradingView or Coinglass cannot be read, the app shows a pop-up with a sound and Telegram gets the same alert. The Level 3 news alert also shows a pop-up with sound (approved 2026-11-19, Q-24), behind a named configurable flag. **Owner extension (2026-11-20, Q-35 / OI-23):** if a Telegram alert still fails after one retry, send it through a Discord webhook as a secondary fallback, with a plain-English note that Telegram delivery failed. Telegram remains the primary channel; the six event types and the disclaimer are unchanged. |
| D15 | News Watch-Dog runs all the time with three levels (Watch, Warning, Danger). |
| D16 | Loss steps (section "Loss Guard" in `docs/02_architecture.md`). |
| D17 | Futures safety rules: stop-loss on every signal, 1% risk per trade (never above 5%), leverage cap 5x (never above 20x), no extra buying on a losing futures trade. |
| D18 | Futures long side: RSI 10-20 is COURSE. The mirrored confirmations (hidden bullish, VI cross up) are APPROVED as a proposal and are tested in shadow mode. |
| D19 | Futures VI signal "VI 55/34" means two EMAs (55 and 34) crossing, with the Smoothed Heiken Ashi colour as confirmation (owner's answer "Option B"). |
| D20 | Railway region: Singapore (PROPOSED). Binance access is tested from it first. |
| D21 | Shadow mode first. Minimum evidence before trust (APPROVED 2026-11-19, Q-07): spot scalp 100 completed signals and 4 weeks, futures 100 and 4 weeks, spot swing 50 and 12 weeks. |
| D22 | The numeric definitions in `docs/04_numeric_rules_draft.md` were drafted by the assistant and were reviewed group-by-group and approved on 2026-11-19 (Q-01). NR-23's 5% maximum stop distance was REMOVED under Q-17 part 2; exact liquidation from official Binance data was approved under Q-17 part 3 (FU-10), read by Playwright/official docs (default) or the read-only Binance API key as an alternative method inside the same rule. The CoinGlass heatmap is a separate market-wide input under NR-13; CoinMarketCap has no liquidation field. NR-15's bearish RSI 60-75 stays a configurable PROPOSED default. |

## Glossary

- **DCA**: dollar cost averaging, buying more as price falls.
- **Entry 1, 2, 3 (E1, E2, E3)**: the first entry and the two DCA entries.
- **TP1, TP2, TP3**: the three take profits of one entry.
- **R**: the distance from an entry to its stop (futures).
- **1 point**: 0.1%.
- **VI**: the TradingView indicator "Smoothed Heiken Ashi Candles" with default settings (see `docs/05_indicator_specs.md`).
- **Vote**: the structured result of a method worker (`schemas/vote.schema.json`).
- **Caution mode**: the state the orchestrator sets after a news alert.
- **Shadow mode**: signals are logged and followed but not released as live.

## Success criteria for the planning work

1. Every method in the study book has a skill specification.
2. Every rule has an ID, a source and a status.
3. Every PROPOSED or OPEN item is visible to the owner.
4. A phased roadmap exists with acceptance tests.
