"""Futures RSI extremes voter (FU-13, Q-12) — Phase 5 task A3.

RSI (14, close) on the latest closed 15-minute candle is a recorded TradingView
reading. Only the exact 80-90 short and 10-20 long bands vote, with no extension
and no partial credit. 5m and 1m stay OPEN — not implemented.
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-fut-rsi-extremes"
RULE_IDS = ("FU-13", "NR-01", "CF-01", "CF-02", "CF-05", "CF-06", "CF-07", "CF-08")


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    """Return one schema-valid futures vote from a recorded RSI reading."""
    require_readable(readings)
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    configured = str(config.require("fut_rsi_extremes_timeframe"))
    requested = str(task.get("timeframe") or (params.get("timeframe") or configured))
    short_low, short_high = float(config.require("fut_rsi_extremes_short_low")), float(
        config.require("fut_rsi_extremes_short_high")
    )
    long_low, long_high = float(config.require("fut_rsi_extremes_long_low")), float(
        config.require("fut_rsi_extremes_long_high")
    )
    rsi = _num(readings.get("rsi"))
    price = _num(readings.get("latest_price"))
    capture = str(readings.get("capture_ref", "recorded RSI reading"))

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("fut_rsi_extremes_timeframe_approved", "FU-13", {"timeframe": configured},
                  {"timeframe": requested, "configured": configured},
                  requested == configured, time),
        condition("fut_rsi_short_band", "FU-13", {"low": short_low, "high": short_high},
                  rsi, rsi is not None and short_low <= rsi <= short_high, time),
        condition("fut_rsi_long_band", "FU-13", {"low": long_low, "high": long_high},
                  rsi, rsi is not None and long_low <= rsi <= long_high, time),
    ]

    short_ok = all(item["passed"] for item in checks[:3])
    long_ok = all(item["passed"] for item in (checks[0], checks[1], checks[3]))
    if short_ok and price is not None:
        verdict, direction, checks = "sell", "short", checks[:3]
        reasoning = "RSI(14, close) is inside the exact 80-90 short band on the closed 15m candle."
    elif long_ok and price is not None:
        verdict, direction, checks = "buy", "long", [checks[0], checks[1], checks[3]]
        reasoning = "RSI(14, close) is inside the exact 10-20 long band on the closed 15m candle."
    else:
        verdict, direction = "none", "short"
        checks = checks[:3]
        reasoning = (
            "RSI is outside the exact 80-90 and 10-20 voting bands, or the timeframe is not the "
            "approved 15m. 5m and 1m are OPEN — not implemented. No band is widened."
        )

    evidence = [
        {"type": "tradingview_rsi_capture", "ref": capture},
        {"type": "rsi_value_length_source", "ref": f"rsi={rsi}; length=14; source=close"},
        {"type": "rsi_timeframe", "ref": requested},
        {"type": "latest_closed_price", "ref": str(price)},
        {"type": "extraction_status", "ref": EXTRACTION_STATUS},
        info_evidence("display_lines", "70/30/20 are display lines only, not rules"),
        info_evidence("open_5m_1m", "OI-04 / Q-12: 5m and 1m variants are OPEN — not implemented"),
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
