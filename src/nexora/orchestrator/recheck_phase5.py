"""Code re-check checkers for Phase 5 futures conditions (CF-08, AT-08).

These mirror the arithmetic the futures workers perform on their *recorded*
``actual`` values. They never read a page, calculate an indicator or replace a
TradingView reading: they only decide whether a vote's ``passed`` claim follows
from the numbers the vote already carries, using thresholds read from the single
config file. A missing or malformed reading fails closed. Phase 1/2 checkers are
left untouched; ``recheck.py`` registers these under the same ``CHECKERS`` map.
"""

from __future__ import annotations

from typing import Any

from ..config import Config


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _insider_candles(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    count = _num(_dict(required).get("count"))
    return (
        count is not None
        and _num(seen.get("count")) == count
        and seen.get("reading_present") is True
    )


def _insider_zone(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    zone = str(_dict(required).get("zone"))
    actual_zone = str(seen.get("zone"))
    if actual_zone != zone or zone not in ("bearish", "bullish"):
        return False
    price, m1, m2 = _num(seen.get("price")), _num(seen.get("M1")), _num(seen.get("M2"))
    if price is None or m1 is None or m2 is None or m2 >= m1:
        return False
    return price < m2 if zone == "bearish" else price >= m1


def _flag_enabled(required: Any, actual: Any, config: Config) -> bool:
    return _dict(required).get("enabled") is True and _dict(actual).get("enabled") is True


def _higher_price(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    first, second = _num(seen.get("first")), _num(seen.get("second"))
    return first is not None and second is not None and second > first


def _lower_price(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    first, second = _num(seen.get("first")), _num(seen.get("second"))
    return first is not None and second is not None and second < first


def _lower_rsi(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    first, second = _num(seen.get("first")), _num(seen.get("second"))
    return first is not None and second is not None and second < first


def _higher_rsi(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    first, second = _num(seen.get("first")), _num(seen.get("second"))
    return first is not None and second is not None and second > first


def _band(required: Any, actual: Any, config: Config) -> bool:
    low, high = _num(_dict(required).get("low")), _num(_dict(required).get("high"))
    if low is None or high is None or low > high or not isinstance(actual, list) or not actual:
        return False
    values = [_num(item) for item in actual]
    return all(value is not None and low <= value <= high for value in values)


def _rsi_band(required: Any, actual: Any, config: Config) -> bool:
    """A pair of recorded pivot RSI values (hidden bearish/bullish)."""
    return _band(required, actual, config)


def _scalar_band(required: Any, actual: Any, config: Config) -> bool:
    """One recorded RSI value (extremes). A missing value fails closed."""
    low, high = _num(_dict(required).get("low")), _num(_dict(required).get("high"))
    value = _num(actual)
    return low is not None and high is not None and low <= high and value is not None and low <= value <= high


def _timeframe(required: Any, actual: Any, config: Config) -> bool:
    expected = str(_dict(required).get("timeframe"))
    seen = _dict(actual)
    return bool(expected) and str(seen.get("timeframe")) == expected


def _rsi_timeframe(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return _timeframe(required, actual, config) and str(seen.get("configured")) == str(
        _dict(required).get("timeframe")
    )


def _ema_source(required: Any, actual: Any, config: Config) -> bool:
    expected = str(_dict(required).get("source"))
    return bool(expected) and str(_dict(actual).get("source")) == expected


def _ema_periods(required: Any, actual: Any, config: Config) -> bool:
    claim, seen = _dict(required), _dict(actual)
    fast, slow = _num(claim.get("fast")), _num(claim.get("slow"))
    return (
        fast is not None and slow is not None
        and _num(seen.get("fast")) == fast and _num(seen.get("slow")) == slow
    )


def _fresh_cross(required: Any, actual: Any, config: Config, *, bearish: bool) -> bool:
    seen = _dict(actual)
    prev_fast, prev_slow = _num(seen.get("ema_fast_previous")), _num(seen.get("ema_slow_previous"))
    latest_fast, latest_slow = _num(seen.get("ema_fast_latest")), _num(seen.get("ema_slow_latest"))
    if None in (prev_fast, prev_slow, latest_fast, latest_slow):
        return False
    lookback = _num(_dict(required).get("lookback"))
    if lookback != 1:
        return False
    if bearish:
        return prev_fast >= prev_slow and latest_fast < latest_slow
    return prev_fast <= prev_slow and latest_fast > latest_slow


def _bearish_cross(required: Any, actual: Any, config: Config) -> bool:
    return _fresh_cross(required, actual, config, bearish=True)


def _bullish_cross(required: Any, actual: Any, config: Config) -> bool:
    return _fresh_cross(required, actual, config, bearish=False)


def _colour(required: Any, actual: Any, config: Config) -> bool:
    expected = str(_dict(required).get("colour"))
    return bool(expected) and str(actual).upper() == expected


PHASE5_CHECKERS = {
    # Insider Trend (FU-11 / IT-01)
    "insider_18_closed_candles": _insider_candles,
    "insider_full_bearish_zone": _insider_zone,
    "insider_bullish_zone": _insider_zone,
    "fut_it_bullish_long_enabled": _flag_enabled,
    # Hidden bearish / bullish mirror (FU-12 / NR-15)
    "hidden_bearish_higher_high": _higher_price,
    "hidden_bearish_lower_rsi": _lower_rsi,
    "fut_hidden_bearish_rsi_zone": _rsi_band,
    "hidden_bullish_lower_low": _lower_price,
    "hidden_bullish_higher_rsi": _higher_rsi,
    # RSI extremes (FU-13)
    "fut_rsi_extremes_timeframe_approved": _rsi_timeframe,
    "fut_rsi_short_band": _scalar_band,
    "fut_rsi_long_band": _scalar_band,
    # VI EMA cross (FU-14)
    "fut_vi_ema_source_close": _ema_source,
    "fut_vi_ema_periods": _ema_periods,
    "fut_vi_timeframe_approved": _timeframe,
    "fut_vi_fresh_bearish_cross": _bearish_cross,
    "fut_vi_fresh_bullish_cross": _bullish_cross,
    "fut_vi_red_confirmation": _colour,
    "fut_vi_green_confirmation": _colour,
    "fut_vi_long_mirror_enabled": _flag_enabled,
}


def phase5_config_required(name: str, config: Config) -> dict[str, Any]:
    """Config-owned parts of a futures condition's ``required`` claim.

    TradingView-read values stay in the vote; only values owned by the single
    config file are checked here, so a vote cannot carry its own looser band.
    """
    if name == "insider_18_closed_candles":
        return {"count": config.require("it_candle_count")}
    if name == "fut_it_bullish_long_enabled":
        return {"enabled": config.require("fut_it_bullish_long_enabled")}
    if name == "fut_hidden_bearish_rsi_zone":
        return {"low": config.require("fut_hidden_bearish_rsi_low"),
                "high": config.require("fut_hidden_bearish_rsi_high")}
    if name == "fut_rsi_extremes_timeframe_approved":
        return {"timeframe": config.require("fut_rsi_extremes_timeframe")}
    if name == "fut_rsi_short_band":
        return {"low": config.require("fut_rsi_extremes_short_low"),
                "high": config.require("fut_rsi_extremes_short_high")}
    if name == "fut_rsi_long_band":
        return {"low": config.require("fut_rsi_extremes_long_low"),
                "high": config.require("fut_rsi_extremes_long_high")}
    if name == "fut_vi_ema_source_close":
        return {"source": config.require("fut_vi_ema_source")}
    if name == "fut_vi_ema_periods":
        return {"fast": config.require("fut_vi_ema_fast_period"),
                "slow": config.require("fut_vi_ema_slow_period")}
    if name == "fut_vi_timeframe_approved":
        return {"timeframe": config.require("fut_vi_ema_timeframe")}
    if name in ("fut_vi_fresh_bearish_cross", "fut_vi_fresh_bullish_cross"):
        return {"lookback": config.require("fut_vi_cross_lookback_candles")}
    if name == "fut_vi_long_mirror_enabled":
        return {"enabled": config.require("fut_vi_long_mirror_enabled")}
    return {}
