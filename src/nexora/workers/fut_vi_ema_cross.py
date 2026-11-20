"""Futures VI EMA-cross voter (FU-14, D19, Q-11) — Phase 5 task A4.

EMA(34)/EMA(55) of the close and the Smoothed Heiken Ashi colour are recorded
TradingView readings. No EMA, cross or colour is calculated or invented here.
The bearish cross + RED short is APPROVED; the GREEN long mirror is a flagged
PROPOSED parameter. The timeframe is a named PROPOSED parameter (15m, Q-11) and
no other timeframe is read.
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-fut-vi-ema-cross"
RULE_IDS = ("FU-14", "NR-01", "CF-01", "CF-02", "CF-05", "CF-06", "CF-07", "CF-08", "C-01", "C-12")


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    """Return one schema-valid futures vote from a recorded EMA/colour reading."""
    require_readable(readings)
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    source = str(config.require("fut_vi_ema_source"))
    fast_period, slow_period = int(config.require("fut_vi_ema_fast_period")), int(
        config.require("fut_vi_ema_slow_period")
    )
    lookback = int(config.require("fut_vi_cross_lookback_candles"))
    timeframe = str(config.require("fut_vi_ema_timeframe"))
    mirror = bool(config.require("fut_vi_long_mirror_enabled"))

    requested = str(task.get("timeframe") or (params.get("timeframe") or timeframe))
    read_source = str(readings.get("ema_source", source))
    read_fast, read_slow = int(_num(readings.get("ema_fast_period")) or 0), int(
        _num(readings.get("ema_slow_period")) or 0
    )
    prev_fast, prev_slow = _num(readings.get("ema_fast_previous")), _num(readings.get("ema_slow_previous"))
    latest_fast, latest_slow = _num(readings.get("ema_fast_latest")), _num(readings.get("ema_slow_latest"))
    colour = str(readings.get("vi_colour", "unknown")).upper()
    price = _num(readings.get("latest_price"))
    capture = str(readings.get("capture_ref", "recorded VI EMA cross reading"))

    gates = condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                      {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                       "caution_mode": params.get("caution_mode")}, gates_ok, time)
    source_ok = condition("fut_vi_ema_source_close", "FU-14", {"source": source},
                          {"source": read_source}, read_source == source, time)
    periods_ok = condition("fut_vi_ema_periods", "FU-14",
                           {"fast": fast_period, "slow": slow_period},
                           {"fast": read_fast, "slow": read_slow},
                           read_fast == fast_period and read_slow == slow_period, time)
    timeframe_ok = condition("fut_vi_timeframe_approved", "FU-14", {"timeframe": timeframe},
                             {"timeframe": requested}, requested == timeframe, time)
    fresh_values = (prev_fast is not None and prev_slow is not None
                    and latest_fast is not None and latest_slow is not None)
    cross_actual = {"ema_fast_previous": prev_fast, "ema_slow_previous": prev_slow,
                    "ema_fast_latest": latest_fast, "ema_slow_latest": latest_slow}
    bearish_cross = condition("fut_vi_fresh_bearish_cross", "FU-14", {"lookback": lookback},
                              cross_actual,
                              fresh_values and prev_fast >= prev_slow and latest_fast < latest_slow, time)
    bullish_cross = condition("fut_vi_fresh_bullish_cross", "FU-14", {"lookback": lookback},
                              cross_actual,
                              fresh_values and prev_fast <= prev_slow and latest_fast > latest_slow, time)
    red = condition("fut_vi_red_confirmation", "FU-14", {"colour": "RED"}, colour, colour == "RED", time)
    green = condition("fut_vi_green_confirmation", "FU-14", {"colour": "GREEN"}, colour,
                      colour == "GREEN", time)
    mirror_ok = condition("fut_vi_long_mirror_enabled", "FU-14", {"enabled": True},
                          {"enabled": mirror}, mirror, time)

    base = [gates, source_ok, periods_ok, timeframe_ok]
    short_checks = base + [bearish_cross, red]
    long_checks = base + [bullish_cross, green, mirror_ok]

    if all(item["passed"] for item in short_checks) and price is not None:
        verdict, direction, checks = "sell", "short", short_checks
        reasoning = (
            "EMA(34) crossed below EMA(55) on the latest closed candle and the Smoothed Heiken "
            "Ashi colour is RED. Entry and target prices come from the normal price chart, not "
            "Heikin Ashi prices (C-12)."
        )
    elif all(item["passed"] for item in long_checks) and price is not None:
        verdict, direction, checks = "buy", "long", long_checks
        reasoning = (
            "EMA(34) crossed above EMA(55) on the latest closed candle and the Smoothed Heiken "
            "Ashi colour is GREEN; the long mirror is a flagged PROPOSED parameter. Entry and "
            "target prices come from the normal price chart, not Heikin Ashi prices (C-12)."
        )
    else:
        verdict, direction, checks = "none", "short", short_checks
        reasoning = (
            "No fresh cross with colour confirmation on the approved timeframe, or a gate/reading "
            "failed. A cross older than the lookback does not vote; no colour is invented."
        )

    evidence = [
        {"type": "tradingview_vi_capture", "ref": capture},
        {"type": "ema_previous_and_cross_candle", "ref": str(cross_actual)},
        {"type": "vi_colour", "ref": colour},
        {"type": "timeframe_and_source", "ref": f"{requested}; {read_source}"},
        {"type": "normal_price_chart_entries", "ref": "C-12: Heikin Ashi prices are not traded"},
        {"type": "extraction_status", "ref": EXTRACTION_STATUS},
        info_evidence("proposed_parameter_flag",
                      "fut_vi_ema_timeframe=15m and fut_vi_long_mirror_enabled=true are PROPOSED (Q-11, D18)"),
        info_evidence("invalidation_source", "stop supplied by the risk worker; no stop invented here"),
    ]
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning + " No entry is invented: the entry is the latest closed price read from "
                             "TradingView; the signal engine sets E1 and the stop.",
        timeframes=[requested],
        entry_price=price if verdict in ("buy", "sell") else None,
        entry_rule="PR-01/FU-05 — latest closed price read from TradingView; E1 is set by the signal engine",
        invalidation=readings.get("invalidation"),
        evidence=evidence,
        verdict=verdict,
        style="scalp",
        direction=direction,
        size_key="futures_entry_sizes_pct",
        size_rule="FU-05",
    )
