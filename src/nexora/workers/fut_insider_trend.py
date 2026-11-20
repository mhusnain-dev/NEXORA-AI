"""Futures Insider Trend voter (FU-11, IT-01, Q-03, Q-04) — Phase 5 task A1.

The 18 closed monthly candles and the latest closed price are recorded
TradingView readings supplied by the caller. Only the documented S/M1/M2
arithmetic is done here; no candle, zone or state is invented. "ST Bearish" has
no definition and is ignored (Q-04); the Bullish long mirror is a flagged
parameter (Q-03). The signal engine, not this worker, sets E1 and the stop.
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from ..support.market_context import insider_levels
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-fut-insider-trend-bearish"
RULE_IDS = ("FU-11", "IT-01", "NR-01", "CF-01", "CF-02", "CF-05", "CF-06", "CF-07", "CF-08")


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    """Return one schema-valid futures vote; ``none`` unless fully true."""
    require_readable(readings)
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    needed = int(config.require("it_candle_count"))
    candles = readings.get("monthly_candles")
    candles = candles if isinstance(candles, list) else []
    price = _num(readings.get("latest_price"))
    capture = str(readings.get("capture_ref", "recorded 1M Insider Trend reading"))

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
    ]

    if price is None:
        checks.append(condition("insider_18_closed_candles", "IT-01", {"count": needed},
                                {"count": len(candles), "reading_present": False}, False, time))
        return _finish(config, task, checks, "none", "short", "no latest closed price could be read",
                       [], needed, capture, time, readings, None)

    trend = insider_levels(candles, price, config, count_key="it_candle_count")
    present = bool(trend.get("reading_present"))
    zone = str(trend.get("zone", "none"))
    levels = dict(trend.get("levels") or {})
    checks.append(condition("insider_18_closed_candles", "IT-01", {"count": needed},
                            {"count": len(candles[-needed:]) if present else len(candles),
                             "reading_present": present}, present, time))

    mirror = bool(config.require("fut_it_bullish_long_enabled"))
    if present and zone == "bearish":
        verdict, direction = "sell", "short"
        checks.append(condition("insider_full_bearish_zone", "FU-11", {"zone": "bearish"},
                                {"zone": zone, "price": price, "M2": levels.get("M2"),
                                 "M1": levels.get("M1"), "S": levels.get("S"), "R": levels.get("R")},
                                price < float(levels["M2"]), time))
        reasoning = (
            "Insider Trend full Bearish: the latest closed price is below M2 on 18 closed "
            "monthly candles. 'ST Bearish' is ignored (Q-04). No entry level is invented: the "
            "entry is the latest closed price read from TradingView and the signal engine sets "
            "E1 and the futures stop under FU-01/FU-05."
        )
    elif present and zone == "bullish" and mirror:
        verdict, direction = "buy", "long"
        checks.append(condition("insider_bullish_zone", "FU-11", {"zone": "bullish"},
                                {"zone": zone, "price": price, "M2": levels.get("M2"),
                                 "M1": levels.get("M1"), "S": levels.get("S"), "R": levels.get("R")},
                                price >= float(levels["M1"]), time))
        checks.append(condition("fut_it_bullish_long_enabled", "FU-11", {"enabled": True},
                                {"enabled": mirror}, mirror, time))
        reasoning = (
            "Insider Trend Bullish and the approved long mirror is enabled (Q-03, flagged "
            "parameter). No entry level is invented: the entry is the latest closed price read "
            "from TradingView and the signal engine sets E1 and the futures stop under FU-01/FU-05."
        )
    else:
        verdict, direction = "none", "short"
        expected = "bullish" if (present and zone == "bullish") else "bearish"
        checks.append(condition("insider_full_bearish_zone" if expected == "bearish" else "insider_bullish_zone",
                                "FU-11", {"zone": expected},
                                {"zone": zone, "price": price, "M2": levels.get("M2"),
                                 "M1": levels.get("M1"), "S": levels.get("S"), "R": levels.get("R")},
                                False, time))
        reasoning = (
            "No directional Insider Trend vote: the Middle zone is transitional and 'ST Bearish' "
            "is ignored (Q-04). Fewer than 18 closed monthly candles gives no reading."
        )

    return _finish(config, task, checks, verdict, direction, reasoning, [levels], needed,
                   capture, time, readings, price if verdict in ("buy", "sell") else None)


def _finish(
    config: Config,
    task: dict[str, Any],
    checks: list[dict[str, Any]],
    verdict: str,
    direction: str,
    reasoning: str,
    levels: list[dict[str, Any]],
    needed: int,
    capture: str,
    time: str,
    readings: dict[str, Any],
    entry: float | None,
) -> dict[str, Any]:
    # CF-06: a vote counts only if every condition is fully true. The schema
    # also requires all-passed conditions for a buy/sell verdict, so a failed
    # gate or reading downgrades to ``none`` instead of a partial vote.
    if verdict in ("buy", "sell") and not all(item["passed"] for item in checks):
        verdict, entry = "none", None
        reasoning += " A required condition failed, so no vote counts."
    evidence = [
        {"type": "tradingview_1m_capture", "ref": capture},
        {"type": "insider_levels", "ref": str(levels)},
        {"type": "closed_monthly_candles", "ref": str(needed)},
        {"type": "extraction_status", "ref": EXTRACTION_STATUS},
        info_evidence("st_bearish_ignored", "Q-04: no definition, never a vote"),
        info_evidence("current_candle_open", "C-16: the unclosed Insider Trend candle is OPEN — not implemented"),
        info_evidence("invalidation_source", "stop supplied by the risk worker; no stop invented here"),
    ]
    if verdict == "buy":
        evidence.append(info_evidence("proposed_parameter_flag",
                                      "fut_it_bullish_long_enabled=true (Q-03 approved, flagged)"))
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=["1M"],
        entry_price=entry,
        entry_rule="PR-01/FU-05 — latest closed price read from TradingView; E1 is set by the signal engine",
        invalidation=readings.get("invalidation"),
        evidence=evidence,
        verdict=verdict,
        style="scalp",
        direction=direction,
        size_key="futures_entry_sizes_pct",
        size_rule="FU-05",
    )
