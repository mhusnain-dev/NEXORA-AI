# docs/05 — Smoothed Heiken Ashi Candles ("VI") calculation (verbatim)

## Smoothed Heiken Ashi Candles ("VI") - exact calculation (source code supplied by the owner)

Original Pine code (defaults len = 10, len2 = 10; the owner's chart shows "Smoothed Ha Candles 10 10"):

```
len=input(10)
o=ema(open,len)
c=ema(close,len)
h=ema(high,len)
l=ema(low,len)

haclose = (o+h+l+c)/4
haopen = na(haopen[1]) ? (o + c)/2 : (haopen[1] + haclose[1]) / 2
hahigh = max (h, max(haopen,haclose))
halow = min (l, min(haopen,haclose))

len2=input(10)
o2=ema(haopen, len2)
c2=ema(haclose, len2)
h2=ema(hahigh, len2)
l2=ema(halow, len2)

col=o2>c2 ? red : lime
plotcandle(o2, h2, l2, c2, title="heikin smoothed", color=col)
```

Algorithm:
1. o, h, l, c = EMA(len) of open, high, low, close.
2. haclose = (o + h + l + c) / 4. haopen = (o + c) / 2 for the first candle, then (previous haopen + previous haclose) / 2. hahigh = max(h, haopen, haclose). halow = min(l, haopen, haclose).
3. o2, h2, l2, c2 = EMA(len2) of haopen, hahigh, halow, haclose.
4. Colour: red if o2 > c2, otherwise green.

State per candle (rule IDs VI-01, VI-02):

- body_ratio = abs(c2 - o2) / (h2 - l2). If h2 == l2, body_ratio = 0.
- TRANSPARENT if body_ratio < `vi_transparent_body_ratio` (PROPOSED default 0.10). The owner's chart shows the latest candle with open 64,886, high 65,196, low 64,561, close 64,881: body 5 on a range of 635 (0.8%), drawn as a thin line. The code has only two colours, so "transparent" is this near-flat candle. The threshold must be reviewed by the owner.
- Otherwise RED (o2 > c2) or GREEN (c2 >= o2).
