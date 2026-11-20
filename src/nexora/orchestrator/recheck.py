"""Code re-check of a vote's own numbers (CF-08, AT-08) and release-time truth (CF-06).

This never recalculates an indicator or replaces a TradingView reading. It only
checks that each ``passed`` claim follows from the ``actual`` numbers the vote
already carries, using thresholds from the single config file. A condition with
no checker fails closed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from ..config import Config
from .recheck_phase2 import PHASE2_CHECKERS
from .recheck_phase5 import PHASE5_CHECKERS, phase5_config_required

Checker = Callable[[Any, Any, Config], bool]


def _exact(value: Any, low: int, high: int, alternate: tuple[int, int] | None = None) -> bool:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    if not number.is_integer():
        return False
    whole = int(number)
    allowed = set(range(low, high + 1))
    if alternate:
        allowed |= set(range(alternate[0], alternate[1] + 1))
    return whole in allowed


def _gates(required: Any, actual: Any, config: Config) -> bool:
    return bool(actual.get("coin_hunting_passed")) and actual.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )


def _distance(required: Any, actual: Any, config: Config) -> bool:
    return float(required["min"]) <= float(actual) <= float(required["max"])


def _lower_low(required: Any, actual: Any, config: Config) -> bool:
    return float(actual["second"]) < float(actual["first"])


def _higher_rsi_low(required: Any, actual: Any, config: Config) -> bool:
    return float(actual["second"]) > float(actual["first"])


def _rsi_band(required: Any, actual: Any, config: Config) -> bool:
    low, high = float(required["low"]), float(required["high"])
    return all(low <= float(value) <= high for value in actual)


def _momentum(required: Any, actual: Any, config: Config) -> bool:
    return float(actual["rsi_30m"]) > float(actual["rsi_1h"])


def _flag(required: Any, actual: Any, config: Config) -> bool:
    return actual == "enabled"


def _at_support(required: Any, actual: Any, config: Config) -> bool:
    low, high = float(required["zone_low"]), float(required["zone_high"])
    pct = float(required["at_level_pct"])
    price = float(actual["price"])
    return low * (1 - pct / 100) <= price <= high * (1 + pct / 100)


def _at_demand_zone(required: Any, actual: Any, config: Config) -> bool:
    low, high = float(required["low"]), float(required["high"])
    pct = float(required["at_level_pct"])
    price = float(actual["price"])
    return low * (1 - pct / 100) <= price <= high * (1 + pct / 100)


def _rsi_dual(required: Any, actual: Any, config: Config) -> bool:
    if not isinstance(actual, Mapping):
        return False
    branch = actual.get("branch")
    if branch == "entry_at_30":
        entry = int(required["entry_rsi"])
        return _exact(actual.get("rsi_support"), entry, entry)
    if branch == "4h":
        return _exact(actual.get("rsi_4h"),
                      int(config.require("rsi_exact_4h_low")),
                      int(config.require("rsi_exact_4h_high")))
    if branch == "1h":
        return _exact(actual.get("rsi_1h"),
                      int(config.require("rsi_exact_1h_low")),
                      int(config.require("rsi_exact_1h_high")),
                      (int(config.require("rsi_exact_1h_alt_low")),
                       int(config.require("rsi_exact_1h_alt_high"))))
    return False


def _timeframe(required: Any, actual: Any, config: Config) -> bool:
    return actual.get("configured") is not None and bool(actual.get("uptrend"))


def _engulfing(required: Any, actual: Any, config: Config) -> bool:
    candle, previous = actual["candle"], actual["previous_candle"]
    return (
        float(candle["close"]) > float(candle["open"])
        and float(previous["close"]) < float(previous["open"])
        and float(candle["open"]) <= float(previous["close"])
        and float(candle["close"]) > float(previous["open"])
    )


CHECKERS: dict[str, Checker] = {
    "gates_passed": _gates,
    "pivot_distance_3_to_50": _distance,
    "second_price_low_lower": _lower_low,
    "rsi_higher_low": _higher_rsi_low,
    "rsi_25_to_40_both_lows": _rsi_band,
    "momentum_30m_gt_1h": _momentum,
    "proposal_flag_enabled": _flag,
    "price_at_support": _at_support,
    "price_at_demand_zone": _at_demand_zone,
    "rsi_dual_confirmation": _rsi_dual,
    "uptrend_timeframe_specified": _timeframe,
    "bullish_engulfing": _engulfing,
}
# Phase 2 spot conditions, plus an upgraded shared support check that accepts
# both the Phase 1 zone shape and the Phase 2 point shape. CF-08, AT-08.
CHECKERS.update(PHASE2_CHECKERS)
# Phase 5 futures conditions, kept in their own module so the Phase 1/2
# checkers stay untouched (CF-08, AT-08).
CHECKERS.update(PHASE5_CHECKERS)


def _config_required_subset(name: str, config: Config) -> dict[str, Any]:
    """Config-owned parts of a condition's `required` claim.

    Values read from TradingView (support zones, candles, pivots) stay in the
    vote. Only numbers that come from the single config file are checked here,
    so a vote cannot carry its own looser thresholds (CF-08).
    """
    if name == "pivot_distance_3_to_50":
        return {"min": config.require("hb_min_bars"), "max": config.require("hb_max_bars")}
    if name == "rsi_25_to_40_both_lows":
        return {"low": config.require("hb_rsi_band_low"), "high": config.require("hb_rsi_band_high")}
    if name in ("price_at_support", "price_at_demand_zone"):
        return {"at_level_pct": config.require("at_level_pct")}
    if name == "rsi_dual_confirmation":
        return {
            "entry_rsi": config.require("rsi_entry"),
            "shift_band": [config.require("support_rsi_shift_band_low"),
                           config.require("support_rsi_shift_band_high")],
        }
    futures_required = phase5_config_required(name, config)
    if futures_required:
        return futures_required
    return {}


def evaluate_condition(name: str, required: Any, actual: Any, config: Config) -> bool | None:
    checker = CHECKERS.get(name)
    if checker is None:
        return None
    try:
        return bool(checker(required, actual, config))
    except (KeyError, TypeError, ValueError):
        return False


def recheck_vote(vote: Mapping[str, Any], config: Config) -> tuple[str, ...]:
    """Return plain-English reasons for any condition whose numbers disagree."""
    problems: list[str] = []
    for item in vote.get("conditions", []):
        name = item["name"]
        expected = _config_required_subset(name, config)
        required = item.get("required")
        if expected:
            if not isinstance(required, Mapping):
                problems.append(f"{name}: required values are missing, so the vote is rejected")
            else:
                for key, value in expected.items():
                    if required.get(key) != value:
                        problems.append(
                            f"{name}: required {key} does not match the single config file"
                        )
        result = evaluate_condition(name, required, item.get("actual"), config)
        if result is None:
            problems.append(f"{item['name']}: no code re-check is defined, so the vote is rejected")
        elif result != bool(item.get("passed")):
            problems.append(
                f"{item['name']}: vote says {item.get('passed')}, re-check says {result}"
            )
    return tuple(problems)


def still_true(vote: Mapping[str, Any], current: Mapping[str, Any], config: Config) -> tuple[str, ...]:
    """Re-evaluate each condition against fresh recorded readings at release."""
    problems: list[str] = []
    for item in vote.get("conditions", []):
        name = item["name"]
        if name not in current:
            problems.append(f"{name}: no fresh reading at release")
            continue
        result = evaluate_condition(name, item.get("required"), current[name], config)
        if result is not True:
            problems.append(f"{name}: no longer fully true at release")
    return tuple(problems)
