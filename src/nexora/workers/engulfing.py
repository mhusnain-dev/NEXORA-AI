"""Engulfing candle scalp voter (EN-01) — Phase 1 task E4.

PROPOSED and disabled by default. The uptrend timeframe is OPEN in the docs:
no ``buy`` vote is emitted until the owner supplies it in the single config
file, even if the proposal flag is enabled for review.
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from .base import build_vote, condition

WORKER = "method-engulfing-candle"
RULE_IDS = ("EN-01", "NR-01", "NR-04", "NR-06", "NR-07", "NR-16", "PR-05", "PR-06")


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    if str(config.require("methods.scalp.engulfing.enabled")) != "enabled":
        return None  # PROPOSED and disabled: no vote is emitted

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    configured_timeframe = config.get("method.engulfing.uptrend_timeframe")
    timeframe_known = configured_timeframe is not None
    trend_timeframe = str(params.get("uptrend_timeframe") or configured_timeframe or "unspecified")

    price = float(readings["price"])
    zone = readings["demand_zone"]
    pct = float(config.require("at_level_pct"))
    zone_low, zone_high = float(zone["low"]), float(zone["high"])
    at_zone = zone_low * (1 - pct / 100) <= price <= zone_high * (1 + pct / 100)

    candle, previous = readings["candle"], readings["previous_candle"]
    engulfing = (
        float(candle["close"]) > float(candle["open"])
        and float(previous["close"]) < float(previous["open"])
        and float(candle["open"]) <= float(previous["close"])
        and float(candle["close"]) > float(previous["open"])
    )
    resistance = float(readings["resistance"])
    own_target = resistance - float(config.require("entry_offset_points"))

    checks = [
        condition("proposal_flag_enabled", "EN-01", "enabled", "enabled", True, time),
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("uptrend_timeframe_specified", "EN-01", "owner-supplied timeframe",
                  {"configured": configured_timeframe, "recorded": trend_timeframe,
                   "uptrend": bool(readings.get("uptrend"))},
                  timeframe_known and bool(readings.get("uptrend")), time),
        condition("price_at_demand_zone", "NR-07", {"low": zone_low, "high": zone_high,
                                                    "at_level_pct": pct},
                  {"price": price}, at_zone, time),
        condition("bullish_engulfing", "EN-01", "bullish candle engulfing a bearish candle",
                  {"candle": candle, "previous_candle": previous}, engulfing, time),
    ]
    passed = all(item["passed"] for item in checks)
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=(
            f"Uptrend read on {trend_timeframe} (timeframe supplied by the owner). "
            "New bullish engulfing candle at the demand zone; entry at its close. "
            f"Method target {own_target} is INFORMATION only; approved scalp take profits "
            "are added by the signal engine."
        ),
        timeframes=[trend_timeframe],
        entry_price=float(readings["confirm_close"]) if passed else None,
        invalidation={"rule": "below the demand zone (EN-01)", "price": zone_low},
        evidence=[
            {"type": "demand_zone", "ref": str(zone)},
            {"type": "engulfing_candles", "ref": f"{previous} then {candle}"},
            {"type": "method_target_information_only", "ref": str(own_target)},
        ],
        verdict="buy" if passed else "none",
    )
