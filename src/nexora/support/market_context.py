"""Insider Trend zone and Fear & Greed level (IT-01, FG-01).

The Insider Trend formula is applied to the latest ``insider_trend_candles``
**closed** monthly candles supplied by the caller. Fewer candles gives no
reading. The current, unclosed candle stays OPEN — not implemented (C-16); this
module never adds it and never calculates an indicator from a page it did not
read.
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config

RULE_IDS = ("IT-01", "FG-01", "NR-01", "NR-20", "FU-11")


def insider_levels(
    candles: list[dict[str, Any]],
    price: float,
    config: Config,
    *,
    count_key: str = "insider_trend_candles",
) -> dict[str, Any]:
    """Return S, M2, M1, R and the zone from recorded closed monthly candles.

    ``count_key`` lets the futures worker use the skill's approved name
    ``it_candle_count``; spot callers keep the unchanged default.
    """
    needed = int(config.require(count_key))
    if len(candles) < needed:
        return {"reading_present": False, "reason": f"fewer than {needed} closed monthly candles"}
    last = candles[-needed:]
    low = min(float(item["low"]) for item in last)
    high = max(float(item["high"]) for item in last)
    m1 = (low + high) / 2
    m2 = (low + m1) / 2
    price = float(price)
    if price >= m1:
        zone = "bullish"
    elif price >= m2:
        zone = "middle"
    else:
        zone = "bearish"
    return {
        "reading_present": True,
        "zone": zone,
        "levels": {"S": low, "M2": m2, "M1": m1, "R": high, "price": price},
        "months_used": needed,
    }


def fear_greed_level(value: Any, config: Config) -> dict[str, Any]:
    """Map a recorded index value to its named level from the single config."""
    if value is None:
        return {"value": None, "level": None, "reason": "no recorded Fear & Greed value"}
    number = float(value)
    bands = config.require("fear_greed_levels")
    if number <= float(bands["extreme_fear_max"]):
        level = "Extreme Fear"
    elif number <= float(bands["fear_max"]):
        level = "Fear"
    elif number == float(bands["neutral"]):
        level = "Neutral"
    elif number <= float(bands["greed_max"]):
        level = "Greed"
    else:
        level = "Extreme Greed"
    return {"value": number, "level": level}


def evaluate(
    candles: list[dict[str, Any]],
    price: float,
    fear_greed_value: Any,
    config: Config,
) -> dict[str, Any]:
    """Build the full market-context reading; no vote is created here."""
    trend = insider_levels(candles, price, config)
    result: dict[str, Any] = {
        **trend,
        "fear_greed": fear_greed_level(fear_greed_value, config),
        "swing_spot_buy_permitted": bool(
            trend.get("reading_present") and trend.get("zone") in ("bullish", "middle")
        ),
        "extraction_status": EXTRACTION_STATUS,
        "current_candle": "OPEN — not implemented: the unclosed Insider Trend candle (C-16)",
        "rule_ids": list(RULE_IDS),
    }
    if result["swing_spot_buy_permitted"] and trend.get("zone") == "middle":
        result["caution"] = "Middle zone is transitional; do not treat it as fully bullish."
    result["futures_short_permitted"] = bool(
        trend.get("reading_present") and trend.get("zone") == "bearish"
    )
    result["futures_long_permitted"] = bool(
        trend.get("reading_present")
        and trend.get("zone") == "bullish"
        and bool(config.require("futures_bullish_long"))
    )
    return result
