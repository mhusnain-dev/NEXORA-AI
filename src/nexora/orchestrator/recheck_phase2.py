"""Code re-check checkers for the Phase 2 spot conditions (CF-08, AT-08).

These mirror the arithmetic the Phase 2 workers perform on their *recorded*
``actual`` values. They never read a page, calculate an indicator or replace a
TradingView reading: they only decide whether a vote's ``passed`` claim follows
from the numbers the vote already carries, using thresholds read from the single
config file. A missing or malformed reading fails closed.

Keeping this separate from ``recheck.py`` leaves the Phase 1 checkers untouched;
``recheck.py`` registers these under the same ``CHECKERS`` lookup at import.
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


def _zone_hit(low: float, high: float, pct: float, price: float) -> bool:
    return low * (1 - pct / 100) <= price <= high * (1 + pct / 100)


# --- price action -------------------------------------------------------------

def _trend_1d_sr(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return (
        seen.get("trend_1d") in ("up", "consolidation")
        and bool(seen.get("support_1d"))
        and bool(seen.get("resistance_1d"))
    )


def _engulfing_at_support(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    candle, previous = _dict(seen.get("candle")), _dict(seen.get("previous_candle"))
    close = _num(seen.get("close"))
    try:
        shape = (
            float(candle["close"]) > float(candle["open"])
            and float(previous["close"]) < float(previous["open"])
            and float(candle["open"]) <= float(previous["close"])
            and float(candle["close"]) > float(previous["open"])
        )
    except (KeyError, TypeError, ValueError):
        return False
    zone = _dict(_dict(required).get("support_1d"))
    try:
        at_support = (
            close is not None
            and _zone_hit(float(zone["low"]), float(zone["high"]),
                          float(config.require("at_level_pct")), close)
        )
    except (KeyError, TypeError, ValueError):
        return False
    return bool(shape and at_support)


def _liquidity_ranges(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    if seen.get("valid") is not True:
        return False
    data = seen.get("ranges") or []
    if not isinstance(data, list) or not data:
        return False
    if not all(_dict(item).get("valid") is True for item in data):
        return False
    seen_names = {_dict(item).get("range") for item in data}
    wanted = {str(name) for name in config.require("liquidity_heatmap_ranges")}
    return wanted <= seen_names


def _rsi_exact_1h(required: Any, actual: Any, config: Config) -> bool:
    value = _num(_dict(actual).get("rsi_1h"))
    if value is None:
        return False
    low, high = float(config.require("rsi_exact_1h_low")), float(config.require("rsi_exact_1h_high"))
    alt_low = float(config.require("rsi_exact_1h_alt_low"))
    alt_high = float(config.require("rsi_exact_1h_alt_high"))
    return (low <= value <= high) or (alt_low <= value <= alt_high)


def _momentum_chart(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    fast, slow = _num(seen.get("rsi_30m")), _num(seen.get("rsi_chart"))
    return fast is not None and slow is not None and fast > slow


# --- VI / smoothed Heiken Ashi -------------------------------------------------

def _trend_dual_up(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return seen.get("trend_1d") == "up" and seen.get("trend_1h") == "up"


def _rsi_cross_up(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    level = float(config.require("vi_rsi_cross"))
    previous, latest = _num(seen.get("rsi_previous")), _num(seen.get("rsi_chart"))
    return previous is not None and latest is not None and previous <= level < latest


def _vi_state_at_cross(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    state, previous = seen.get("state"), seen.get("previous_state")
    states = seen.get("recorded_states") or []
    index = seen.get("cross_index")
    if not isinstance(states, list):
        return False
    if isinstance(index, int) and 0 <= index < len(states):
        if state != states[index]:
            return False
        expected_previous = states[index - 1] if index > 0 else "missing"
        if previous != expected_previous:
            return False
    return state == "GREEN" or (state == "TRANSPARENT" and previous == "RED")


def _vi_transparent_sequence(required: Any, actual: Any, config: Config) -> bool:
    states = _dict(actual).get("states") or []
    if not isinstance(states, list):
        return False
    for red in range(len(states)):
        if states[red] != "RED":
            continue
        for transparent in range(red + 1, len(states)):
            if states[transparent] == "TRANSPARENT" and "GREEN" in states[transparent + 1:]:
                return True
    return False


def _entry_normal_price(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return seen.get("source") == "normal_price_chart" and _num(seen.get("signal_close")) is not None


# --- sentiment ----------------------------------------------------------------

def _heatmap_max(required: Any, actual: Any, config: Config) -> bool:
    value = _num(_dict(actual).get("rsi_heatmap_1h"))
    return value is not None and value <= float(config.require("sentiment_rsi_heatmap_max"))


def _strong_sell_pair(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return seen.get("technicals_1h") == "Strong Sell" and seen.get("technicals_4h") == "Strong Sell"


def _support_liquidation_lines(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    price, line = _num(seen.get("price")), _num(_dict(seen.get("first_support")).get("high"))
    return price is not None and line is not None and line < price and _num(seen.get("liquidation_line")) is not None


def _strong_sell_recheck(required: Any, actual: Any, config: Config) -> bool:
    return _dict(actual).get("technicals_1h_recheck") == "Strong Sell"


def _basic_action(required: Any, actual: Any, config: Config) -> bool:
    return _dict(actual).get("basic_price_action") is True


# --- gains --------------------------------------------------------------------

def _top_n(required: Any, actual: Any, config: Config) -> bool:
    rank = _num(_dict(actual).get("rank"))
    return rank is not None and 1 <= rank <= int(config.require("gains_top_n"))


def _three_quotes(required: Any, actual: Any, config: Config) -> bool:
    found = {str(item).upper() for item in (_dict(actual).get("quote_assets_found") or [])}
    return all(str(item).upper() in found for item in config.require("quote_assets"))


def _change_range(required: Any, actual: Any, config: Config) -> bool:
    value = _num(actual)
    return (
        value is not None
        and float(config.require("change_min_pct")) <= value <= float(config.require("change_max_pct"))
    )


def _min_age(required: Any, actual: Any, config: Config) -> bool:
    value = _num(actual)
    return value is not None and value >= float(config.require("listed_min_months"))


def _official_page_clear(statuses: tuple[str, ...]):
    def checker(required: Any, actual: Any, config: Config) -> bool:
        seen = _dict(actual)
        status = str(seen.get("status", "")).strip().lower()
        base = str(_dict(required).get("base_asset", ""))
        return (
            bool(base) and seen.get("asset") == base
            and bool(seen.get("source")) and bool(seen.get("timestamp"))
            and status in statuses
        )
    return checker


def _gains_price_action(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    configured = str(config.require("gains_price_action_timeframe")).lower()
    return str(seen.get("timeframe", "")).lower() == configured and seen.get("confirmed") is True


# --- consolidation / order-block trades --------------------------------------

def _at_support_either_shape(required: Any, actual: Any, config: Config) -> bool:
    """Support check for both the Phase 1 zone shape and the Phase 2 point shape."""
    seen = _dict(actual)
    price = _num(seen.get("price"))
    claim = _dict(required)
    pct = float(config.require("at_level_pct"))
    if "zone_low" in claim and "zone_high" in claim:
        try:
            return price is not None and _zone_hit(float(claim["zone_low"]), float(claim["zone_high"]), pct, price)
        except (TypeError, ValueError):
            return False
    point = _num(claim.get("support"))
    return point is not None and price is not None and abs(price - point) / point * 100 <= pct


def _consolidation_state(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    trend = str(seen.get("trend", "")).lower()
    range_pct, bars = _num(seen.get("range_pct")), _num(seen.get("lookback_bars"))
    claim_max = _num(_dict(required).get("range_pct_max"))
    allowed = {
        float(config.require("consol_range_pct_1h")),
        float(config.require("consol_range_pct_1d")),
    }
    if trend in ("uptrend", "downtrend") or range_pct is None or bars is None or claim_max not in allowed:
        return False
    return range_pct <= claim_max and bars >= int(config.require("consol_lookback"))


def _engulfing_support_resistance(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return bool(_dict(seen.get("support")).get("engulfing")) and bool(
        _dict(seen.get("resistance")).get("engulfing")
    )


def _pivot_cluster(required: Any, actual: Any, config: Config) -> bool:
    """Shared check for the middle real-resistance and course FVG-line clusters."""
    seen = _dict(actual)
    pivots = [value for value in (_num(item) for item in (seen.get("pivot_highs") or [])) if value is not None]
    minimum = int(config.require("min_pivot_highs"))
    cluster = float(config.require("resistance_cluster_pct"))
    if len(pivots) < max(minimum, 2):
        return False
    spread = (max(pivots) - min(pivots)) / min(pivots) * 100
    return spread <= cluster


def _middle_real_resistance(required: Any, actual: Any, config: Config) -> bool:
    if not _pivot_cluster(required, actual, config):
        return False
    seen = _dict(actual)
    pivots = [_num(item) for item in (seen.get("pivot_highs") or [])]
    pivots = [value for value in pivots if value is not None]
    closes = [bool(item) for item in (seen.get("closes_below") or [])]
    return len(closes) >= len(pivots) and all(closes[: len(pivots)])


def _order_block_valid(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    if not seen.get("drawn") or seen.get("invalidated") or seen.get("close_below_zone_low"):
        return False
    impulse_atr, impulse_bars, bars_since = (
        _num(seen.get("impulse_atr_multiple")), _num(seen.get("impulse_bars")), _num(seen.get("bars_since_ob"))
    )
    if impulse_atr is None or impulse_bars is None or bars_since is None:
        return False
    return (
        impulse_atr >= float(config.require("ob_impulse_atr"))
        and impulse_bars >= int(config.require("ob_impulse_bars"))
        and bars_since <= int(config.require("ob_valid_bars"))
    )


def _fvg_course(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    bars = _num(seen.get("lookback_bars"))
    if bars is None or not bool(seen.get("closed_above")) or bars > int(config.require("fvg_lookback")):
        return False
    return _pivot_cluster(required, actual, config)


def _trade1_retest(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    if not bool(seen.get("retested")) or not bool(seen.get("from_above")):
        return False
    level, price = _num(_dict(required).get("level")), _num(seen.get("price"))
    if level is None or price is None or level <= 0:
        return False
    return abs(price - level) / level * 100 <= float(config.require("at_level_pct"))


def _trade2_touch(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    zone_high, low = _num(_dict(required).get("zone_high")), _num(seen.get("candle_low"))
    return bool(seen.get("touched")) and zone_high is not None and low is not None and low <= zone_high


def _a_trade_touched(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return bool(seen.get("trade1_retest")) or bool(seen.get("trade2_touch"))


# --- swing --------------------------------------------------------------------

def _insider_present(required: Any, actual: Any, config: Config) -> bool:
    return bool(_dict(actual).get("reading_present"))


def _swing_permitted(required: Any, actual: Any, config: Config) -> bool:
    return _dict(actual).get("zone") in ("bullish", "middle")


def _fg_present(required: Any, actual: Any, config: Config) -> bool:
    return _dict(actual).get("value") is not None


def _fg_buy_index(required: Any, actual: Any, config: Config) -> bool:
    value = _num(_dict(actual).get("value"))
    return value is not None and value <= float(config.require("fear_greed_buy_max"))


def _ob_drawn(required: Any, actual: Any, config: Config) -> bool:
    return bool(_dict(actual).get("drawn"))


def _ob_timeframe(required: Any, actual: Any, config: Config) -> bool:
    return actual in ("1D", "1W", "1M")


def _ob_zone_recorded(required: Any, actual: Any, config: Config) -> bool:
    seen = _dict(actual)
    return _num(seen.get("high")) is not None and _num(seen.get("low")) is not None


def _ob_not_invalidated(required: Any, actual: Any, config: Config) -> bool:
    return not bool(_dict(actual).get("invalidated"))


def _ob_within_valid_bars(required: Any, actual: Any, config: Config) -> bool:
    age = _num(_dict(actual).get("age_bars"))
    return age is not None and 0 <= age <= int(config.require("ob_valid_bars"))


def _ob_touched(required: Any, actual: Any, config: Config) -> bool:
    return bool(_dict(actual).get("touched"))


PHASE2_CHECKERS = {
    # price action
    "trend_1d_up_or_consolidation_with_sr": _trend_1d_sr,
    "bullish_engulfing_at_1d_support": _engulfing_at_support,
    "liquidity_12h_24h_48h": _liquidity_ranges,
    "rsi_1h_exact_band": _rsi_exact_1h,
    "momentum_30m_gt_chart_rsi": _momentum_chart,
    # VI
    "trend_1d_and_1h_up": _trend_dual_up,
    "rsi_cross_up_through_level": _rsi_cross_up,
    "vi_state_at_cross": _vi_state_at_cross,
    "transparent_between_red_and_green": _vi_transparent_sequence,
    "entry_from_normal_price_candle": _entry_normal_price,
    # sentiment
    "rsi_heatmap_1h_at_or_below_25": _heatmap_max,
    "summary_strong_sell_1h_and_4h": _strong_sell_pair,
    "support_line_and_liquidation_line_recorded": _support_liquidation_lines,
    "summary_1h_recheck_strong_sell": _strong_sell_recheck,
    "basic_price_action_at_level": _basic_action,
    # gains
    "top_n_gainer": _top_n,
    "three_quote_pairs": _three_quotes,
    "change_within_range": _change_range,
    "age_at_least_min_months": _min_age,
    "no_active_monitoring_tag": _official_page_clear(("clear",)),
    "no_relevant_delisting": _official_page_clear(("none", "pair_removal")),
    "basic_price_action": _gains_price_action,
    # consolidation / order-block trades (also upgrades the shared support check)
    "price_at_support": _at_support_either_shape,
    "consolidation_state": _consolidation_state,
    "engulfing_support_resistance": _engulfing_support_resistance,
    "middle_real_resistance": _middle_real_resistance,
    "order_block_valid": _order_block_valid,
    "fvg_line_course_meaning": _fvg_course,
    "trade1_fvg_retest": _trade1_retest,
    "trade2_order_block_touch": _trade2_touch,
    "a_trade_touched": _a_trade_touched,
    # swing (both methods)
    "insider_trend_reading_present": _insider_present,
    "swing_spot_buy_permitted": _swing_permitted,
    "fear_greed_reading_present": _fg_present,
    "fear_greed_first_buy_index": _fg_buy_index,
    "order_block_drawn_per_nr12": _ob_drawn,
    "order_block_timeframe_allowed": _ob_timeframe,
    "order_block_zone_recorded": _ob_zone_recorded,
    "order_block_not_invalidated": _ob_not_invalidated,
    "order_block_within_valid_bars": _ob_within_valid_bars,
    "order_block_touched": _ob_touched,
}
