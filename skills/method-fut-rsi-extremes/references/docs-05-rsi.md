# docs/05 — RSI specification (verbatim)

## RSI (COURSE: length 14, source close)
Wilder smoothing (RMA). Up = max(change, 0), Down = max(-change, 0). RS = RMA(Up, 14) / RMA(Down, 14). RSI = 100 - 100 / (1 + RS). The owner's chart shows "RSI 14 close", so the length is 14. The chart bands 70, 30 and 20 are display lines only.
