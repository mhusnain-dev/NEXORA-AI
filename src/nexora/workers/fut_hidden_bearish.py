"""Futures hidden bearish / bullish mirror voter (FU-12, NR-02, NR-15) — A2.

Pivots, their RSI values and the candles between them are recorded TradingView
readings; this module only applies the course rules. The short band is the
flagged PROPOSED NR-15 zone; the long band is the COURSE 25-40 zone and is run
in shadow mode (D18). The course name is kept and the standard divergence name
is recorded in the reasoning (C-02).
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-fut-hidden-bearish"
RULE_IDS = ("FU-12", "NR-02", "NR-15", "CF-01", "CF-02", "CF-05", "CF-06", "CF-07", "CF-08", "C-02")


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _pair(readings: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = readings.get(key)
    return value if isinstance(value, list) and len(value) >= 2 else []


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    """Return one futures vote, or ``None`` when no task timeframe is supplied."""
    require_readable(readings)
    # The timeframe for this futures pattern is OPEN (no OI id). Do not assume
    # the spot method's 1H and do not pick a default: no timeframe, no vote.
    timeframe = task.get("timeframe") or (task.get("params") or {}).get("timeframe")
    if not timeframe:
        return None

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    min_bars = int(config.require("hb_min_bars"))
    max_bars = int(config.require("hb_max_bars"))
    short_low = float(config.require("fut_hidden_bearish_rsi_low"))
    short_high = float(config.require("fut_hidden_bearish_rsi_high"))
    long_low = float(config.require("hb_rsi_band_low"))
    long_high = float(config.require("hb_rsi_band_high"))
    bars = _num(readings.get("bars_between_pivots"))
    highs, lows = _pair(readings, "pivot_highs"), _pair(readings, "pivot_lows")
    price = _num(readings.get("latest_price"))
    capture = str(readings.get("capture_ref", "recorded pivot and RSI reading"))

    common = [condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                        {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                         "caution_mode": params.get("caution_mode")}, gates_ok, time)]
    distance = condition("pivot_distance_3_to_50", "NR-15", {"min": min_bars, "max": max_bars},
                         bars, bars is not None and min_bars <= bars <= max_bars, time)

    short_checks = list(common) + [distance]
    if len(highs) == 2:
        first, second = highs
        short_checks.append(condition("hidden_bearish_higher_high", "FU-12",
                                      "second pivot high > first pivot high",
                                      {"first": first.get("price"), "second": second.get("price")},
                                      _num(second.get("price")) is not None
                                      and _num(first.get("price")) is not None
                                      and _num(second["price"]) > _num(first["price"]), time))
        short_checks.append(condition("hidden_bearish_lower_rsi", "FU-12",
                                      "RSI at second pivot high < RSI at first",
                                      {"first": first.get("rsi"), "second": second.get("rsi")},
                                      _num(second.get("rsi")) is not None
                                      and _num(first.get("rsi")) is not None
                                      and _num(second["rsi"]) < _num(first["rsi"]), time))
        short_checks.append(condition("fut_hidden_bearish_rsi_zone", "NR-15",
                                      {"low": short_low, "high": short_high},
                                      [first.get("rsi"), second.get("rsi")],
                                      all(_num(item.get("rsi")) is not None
                                          and short_low <= _num(item["rsi"]) <= short_high
                                          for item in highs), time))
    else:
        short_checks.append(condition("hidden_bearish_higher_high", "FU-12",
                                      "two pivot highs must be read", {"pivots": len(highs)}, False, time))

    short_ok = all(item["passed"] for item in short_checks)
    if short_ok and price is not None:
        return _finish(config, task, short_checks, "sell", "short", timeframe, price,
                       "Course name hidden_bearish; standard name regular_bearish_divergence (C-02). "
                       "Two pivot highs with a higher second high and lower RSI at both pivots inside "
                       "the flagged PROPOSED 60-75 zone. No entry is invented: the entry is the latest "
                       "closed price read from TradingView; the signal engine sets E1 and the stop.",
                       highs, time, readings, capture, short_low, short_high)

    long_checks = list(common) + [distance]
    if len(lows) == 2:
        first, second = lows
        long_checks.append(condition("hidden_bullish_lower_low", "FU-12",
                                     "second pivot low < first pivot low",
                                     {"first": first.get("price"), "second": second.get("price")},
                                     _num(second.get("price")) is not None
                                     and _num(first.get("price")) is not None
                                     and _num(second["price"]) < _num(first["price"]), time))
        long_checks.append(condition("hidden_bullish_higher_rsi", "FU-12",
                                     "RSI at second pivot low > RSI at first",
                                     {"first": first.get("rsi"), "second": second.get("rsi")},
                                     _num(second.get("rsi")) is not None
                                     and _num(first.get("rsi")) is not None
                                     and _num(second["rsi"]) > _num(first["rsi"]), time))
        long_checks.append(condition("rsi_25_to_40_both_lows", "HB-01",
                                     {"low": long_low, "high": long_high},
                                     [first.get("rsi"), second.get("rsi")],
                                     all(_num(item.get("rsi")) is not None
                                         and long_low <= _num(item["rsi"]) <= long_high
                                         for item in lows), time))
    else:
        long_checks.append(condition("hidden_bullish_lower_low", "FU-12",
                                     "two pivot lows must be read", {"pivots": len(lows)}, False, time))

    if all(item["passed"] for item in long_checks) and price is not None:
        return _finish(config, task, long_checks, "buy", "long", timeframe, price,
                       "Course name hidden_bullish; standard name regular_bullish_divergence (C-02). "
                       "Two pivot lows with a lower second low and higher RSI at both pivots inside "
                       "the COURSE 25-40 zone; mirror approved as a proposal (D18) and tested in "
                       "shadow mode. No entry is invented: the entry is the latest closed price "
                       "read from TradingView; the signal engine sets E1 and the stop.",
                       lows, time, readings, capture, long_low, long_high)

    # No fully true pattern: emit a ``none`` vote carrying the short attempt so
    # the decision log and the validator can see which condition failed.
    return _finish(config, task, short_checks, "none", "short", timeframe, None,
                   "No fully true hidden bearish or hidden bullish pattern was read; no vote counts.",
                   highs, time, readings, capture, short_low, short_high)


def _finish(
    config: Config,
    task: dict[str, Any],
    checks: list[dict[str, Any]],
    verdict: str,
    direction: str,
    timeframe: str,
    price: float | None,
    reasoning: str,
    pivots: list[dict[str, Any]],
    time: str,
    readings: dict[str, Any],
    capture: str,
    band_low: float,
    band_high: float,
) -> dict[str, Any]:
    evidence = [
        {"type": "tradingview_pivot_capture", "ref": capture},
        {"type": "pivots", "ref": str(pivots)},
        {"type": "bars_between_pivots", "ref": str(readings.get("bars_between_pivots"))},
        {"type": "rsi_zone_checked", "ref": f"{band_low}-{band_high}"},
        {"type": "timeframe_supplied_by_task", "ref": str(timeframe)},
        {"type": "extraction_status", "ref": EXTRACTION_STATUS},
        info_evidence("invalidation_source", "stop supplied by the risk worker; no stop invented here"),
    ]
    if verdict == "buy":
        evidence.append(info_evidence("proposed_parameter_flag",
                                      "hidden bullish mirror approved as a proposal (D18), shadow mode"))
    if band_low == float(config.require("fut_hidden_bearish_rsi_low")):
        evidence.append(info_evidence("proposed_parameter_flag",
                                      "fut_hidden_bearish_rsi_low/high 60-75 (NR-15), flagged for owner review"))
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=[str(timeframe)],
        entry_price=price,
        entry_rule="PR-01/FU-05 — latest closed price read from TradingView; E1 is set by the signal engine",
        invalidation=readings.get("invalidation"),
        evidence=evidence,
        verdict=verdict,
        style="scalp",
        direction=direction,
        size_key="futures_entry_sizes_pct",
        size_rule="FU-05",
    )
