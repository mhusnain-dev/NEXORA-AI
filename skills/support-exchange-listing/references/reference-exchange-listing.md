# Study book 2.2, opening line, exchanges named (verbatim)

### 2.2 Insider Trend: the 1M method

Insider Trend assesses the overall market direction before individual coins are picked. It is read on the 1M (monthly) chart of a coin/USDT pair on TradingView, on exchanges such as Binance, Bybit, Bitget and OKX.

## docs/01 Project brief, decision D10 (verbatim)

| D10 | Binance has top priority in the exchange list. Bybit, Bitget and OKX follow (PROPOSED order). |

## docs/06 Binance public market data (verbatim)

## Binance (D04)

- Public market data (no key): spot `GET /api/v3/exchangeInfo`, `GET /api/v3/klines`, `GET /api/v3/ticker/24hr`; futures `GET /fapi/v1/exchangeInfo`, `GET /fapi/v1/klines`. Use websocket streams only if the REST budget is too tight.
- Account reads (read-only key): balances, open orders, trades, used only by the Loss Guard to see the owner's real fills. The key must have no trading and no withdrawal permission and be restricted by IP.
- Respect request weights. Cache exchange info and static data.
- Region: test a simple call from the Railway region at the start of Phase 0 (D20). Report failures.
