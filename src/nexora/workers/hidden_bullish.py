"""Hidden bullish spot scalp voter (HB-01, HB-02) — Phase 1 task E1/E2.

Every pivot, RSI and momentum value is a recorded TradingView reading supplied in
the worker task. This module only applies the documented rules; it never locates
a pivot or computes an RSI itself.
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from .base import build_vote, condition

WORKER = "method-hidden-bullish"
RULE_IDS = ("HB-01", "HB-02", "NR-02", "NR-15", "NR-16", "PA-06", "PA-07", "C-02")


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    """Return a vote from recorded readings; ``none`` unless every check passes."""
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    lows = readings["pivot_lows"]
    first, second = lows[0], lows[1]
    low = float(config.require("hb_rsi_band_low"))
    high = float(config.require("hb_rsi_band_high"))
    min_bars = int(config.require("hb_min_bars"))
    max_bars = int(config.require("hb_max_bars"))
    rsi_30m = float(readings["rsi_30m_latest"])
    rsi_1h = float(readings["rsi_1h_latest"])
    bars = int(readings["bars_between_pivots"])

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("pivot_distance_3_to_50", "NR-15", {"min": min_bars, "max": max_bars},
                  bars, min_bars <= bars <= max_bars, time),
        condition("second_price_low_lower", "HB-01", "second price low < first price low",
                  {"first": first["price"], "second": second["price"]},
                  float(second["price"]) < float(first["price"]), time),
        condition("rsi_higher_low", "HB-01", "RSI at second low > RSI at first low",
                  {"first": first["rsi"], "second": second["rsi"]},
                  float(second["rsi"]) > float(first["rsi"]), time),
        condition("rsi_25_to_40_both_lows", "HB-01", {"low": low, "high": high},
                  [first["rsi"], second["rsi"]],
                  all(low <= float(item["rsi"]) <= high for item in lows), time),
        condition("momentum_30m_gt_1h", "HB-02", "30m RSI strictly greater than 1H RSI",
                  {"rsi_30m": rsi_30m, "rsi_1h": rsi_1h}, rsi_30m > rsi_1h, time),
    ]
    passed = all(item["passed"] for item in checks)
    reasoning = (
        "Course name hidden_bullish; standard name regular_bullish_divergence (C-02). "
        "Two 1H pivot lows with lower price, higher RSI, RSI 25-40 at both lows and "
        "positive 30m momentum. E3's exact 1D RSI band is OPEN — not implemented."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=["1H", "30m", "4H", "1D"],
        entry_price=float(second["close"]) if passed else None,
        entry_rule="NR-15, NR-16 — close of the candle confirming the second pivot",
        watch_levels=[
            {"label": "E2", "price": float(readings["e2_support"]), "timeframe": "4H",
             "checks": ["DCA-1 7-point support check (PR-02)"]},
            {"label": "E3", "price": float(readings["e3_support"]), "timeframe": "1D",
             "checks": ["DCA-2 6-point support check (PR-03)",
                        "OPEN — not implemented: exact 1D RSI band"]},
        ],
        evidence=[
            {"type": "pivot_low_1", "ref": str(first)},
            {"type": "pivot_low_2", "ref": str(second)},
            {"type": "rsi_30m", "ref": str(rsi_30m)},
            {"type": "rsi_1h", "ref": str(rsi_1h)},
        ],
        verdict="buy" if passed else "none",
    )
