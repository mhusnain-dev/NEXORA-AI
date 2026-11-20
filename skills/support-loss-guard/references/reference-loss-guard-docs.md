# docs/02 Architecture, Loss Guard (verbatim)

## Loss Guard (D16)

Follows open signals and, through the read-only Binance key, the owner's real fills.

| Situation | Action |
|---|---|
| Spot, down 1% | Course has no action. Re-check the setup and the news. Send a "watch" message. |
| Spot, down 3% | Run the DCA checks. Send "buy now" or "skip". |
| After a DCA buy | Show the new average price and new take profits. |
| After DCA-2 is used | Remind to hold until recovery (COURSE). Keep watching the news. |
| Futures, stop hit | Close at the planned loss. Wait before another signal on that coin. |
| Futures, after TP1 | Move the stop to break-even. |

No step promises to turn a loss into a profit. The Loss Guard also shows how much money is already in the coin.

## docs/05 Indicator specifications, weighted average and take profit from the average (verbatim)

## Weighted average and take profit from the average
average = sum(price_i x size_pct_i) / sum(size_pct_i) over filled entries. Take profits from the average: average x (1 + pct) with pct from the style (scalp 1, 2, 3%; swing 8, 9, 10%).
