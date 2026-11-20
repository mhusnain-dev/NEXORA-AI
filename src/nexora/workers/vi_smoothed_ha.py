"""VI / Smoothed Heiken Ashi spot scalp voter (VI-01 to VI-04) — Phase 2 task B2.

Trend states, RSI readings, VI candle states and body ratios all come from the
supplied recorded ``readings``. No Smoothed Heiken Ashi engine, independent
indicator calculation or tolerance is used (AT-22 is flagged, not implemented);
the only derived classification is the documented TRANSPARENT body-ratio test
from a recorded ratio (VI-02, NR-14, AT-23). The extraction method stays
OPEN — not implemented (Q-10, OI-16).
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-vi-smoothed-ha"
RULE_IDS = (
    "VI-01", "VI-02", "VI-03", "VI-04",
    "CF-01", "NR-01", "NR-04", "NR-14", "NR-16", "NR-21", "PR-05", "C-12",
)
VI_STATES = {"RED", "GREEN"}


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _gates_ok(task: dict[str, Any]) -> bool:
    params = task.get("params") or {}
    return bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )


def _state(candle: dict[str, Any], threshold: float) -> str:
    """Classify a recorded VI candle; a conflicting reading fails closed."""
    recorded = str(candle.get("state", "")).strip().upper()
    ratio = _number(candle.get("body_ratio"))
    if ratio is None:
        return recorded if recorded in VI_STATES or recorded == "TRANSPARENT" else "UNKNOWN"
    if ratio < threshold:
        return "TRANSPARENT"
    if recorded == "TRANSPARENT":
        # A recorded near-flat state with a ratio at or above the threshold is
        # contradictory; do not invent a RED or GREEN colour for it.
        return "UNKNOWN"
    return recorded if recorded in VI_STATES else "UNKNOWN"


def _has_transparent_between(states: list[str]) -> bool:
    """Documented RED → TRANSPARENT → GREEN order in the recorded window."""
    for red in range(len(states)):
        if states[red] != "RED":
            continue
        for transparent in range(red + 1, len(states)):
            if states[transparent] == "TRANSPARENT" and "GREEN" in states[transparent + 1:]:
                return True
    return False


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    """Return a schema-valid vote from recorded readings; ``none`` unless all pass."""
    require_readable(readings)  # AT-12: a recorded session problem stops the vote
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = _gates_ok(task)

    trend_1d, trend_1h = str(readings.get("trend_1d")), str(readings.get("trend_1h"))
    trend_ok = trend_1d == "up" and trend_1h == "up"  # read, not calculated

    cross_level = float(config.require("vi_rsi_cross"))
    rsi_previous = _number(readings.get("rsi_previous"))
    rsi_chart = _number(readings.get("rsi_chart"))
    rsi_30m = _number(readings.get("rsi_30m_latest"))
    cross_ok = (
        rsi_previous is not None and rsi_chart is not None
        and rsi_previous <= cross_level < rsi_chart
    )

    threshold = float(config.require("vi_transparent_body_ratio"))  # PROPOSED, never inline
    window = int(config.require("vi_window"))
    candles = readings.get("vi_candles") or []
    states = [_state(candle, threshold) for candle in candles]
    cross_index = readings.get("cross_index")
    if isinstance(cross_index, int) and 0 <= cross_index < len(states):
        at_cross = states[cross_index]
        previous_state = states[cross_index - 1] if cross_index > 0 else "missing"
    else:
        at_cross, previous_state = "missing", "missing"
    at_cross_ok = at_cross == "GREEN" or (
        at_cross == "TRANSPARENT" and previous_state == "RED"
    )
    recent = states[-window:] if window > 0 else []
    sequence_ok = _has_transparent_between(recent)

    momentum_ok = (
        rsi_chart is not None and rsi_30m is not None and rsi_30m > rsi_chart
    )
    entry = _number(readings.get("signal_close"))
    entry_source_ok = (
        entry is not None and readings.get("signal_close_source") == "normal_price_chart"
    )

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("trend_1d_and_1h_up", "VI-04",
                  "recorded 1D and 1H trends both up (no independent calculation)",
                  {"trend_1d": trend_1d, "trend_1h": trend_1h}, trend_ok, time),
        condition("rsi_cross_up_through_level", "VI-03",
                  {"previous_rsi_at_or_below": cross_level, "latest_rsi_above": cross_level},
                  {"rsi_previous": readings.get("rsi_previous"),
                   "rsi_chart": readings.get("rsi_chart"),
                   "chart_timeframe": readings.get("chart_timeframe", "unspecified")},
                  cross_ok, time),
        condition("vi_state_at_cross", "VI-03",
                  "GREEN at the cross, or TRANSPARENT after RED",
                  {"cross_index": cross_index, "state": at_cross,
                   "previous_state": previous_state, "recorded_states": states},
                  at_cross_ok, time),
        condition("transparent_between_red_and_green", "VI-02",
                  {"sequence": "RED then TRANSPARENT then GREEN", "window": window,
                   "body_ratio_below": threshold},
                  {"states": recent, "body_ratios": [
                      candle.get("body_ratio") for candle in candles[-window:]
                  ]}, sequence_ok, time),
        condition("momentum_30m_gt_chart_rsi", "VI-04",
                  "30m RSI strictly greater than the chart RSI",
                  {"rsi_30m": readings.get("rsi_30m_latest"),
                   "rsi_chart": readings.get("rsi_chart")}, momentum_ok, time),
        condition("entry_from_normal_price_candle", "NR-16",
                  "recorded close of the normal-price signal candle, never a VI candle (C-12)",
                  {"signal_close": readings.get("signal_close"),
                   "source": readings.get("signal_close_source")}, entry_source_ok, time),
    ]
    passed = all(item["passed"] for item in checks)

    chart_timeframe = str(readings.get("chart_timeframe") or "unspecified")
    e2_note = "E2: 1H price action (NR-09, NR-06) — information only; the skill gives no fixed price."
    e3_note = "E3: 4H price action (NR-09, NR-06) — information only; the skill gives no fixed price."
    reasoning = (
        f"VI-04: the recorded 1D and 1H trends are both {trend_1d}; no indicator engine "
        "or comparison tolerance is used. "
        f"VI-03: the recorded RSI crossed up through {cross_level:g} on the recorded "
        f"{chart_timeframe} chart. "
        f"VI-02: a recorded TRANSPARENT candle sits between RED and GREEN within "
        f"{window} candles, using the configured body-ratio threshold. "
        "VI-04: the recorded 30m RSI is strictly greater than the chart RSI. "
        "The entry is the recorded close of the normal-price signal candle, never a VI "
        f"candle (C-12, NR-16). {e2_note} {e3_note} "
        "No Binance fallback or calculated rating is used. "
        "Reading extraction is OPEN — not implemented; every value is recorded page data."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=list(dict.fromkeys(["1D", "1H", chart_timeframe, "30m", "4H"])),
        entry_price=entry if passed else None,
        entry_rule="NR-16 — close of the normal-price signal candle, not a VI candle",
        evidence=[
            {"type": "trend_recorded", "ref": str({"1d": trend_1d, "1h": trend_1h})},
            {"type": "rsi_recorded", "ref": str({"previous": readings.get("rsi_previous"),
                                                 "chart": readings.get("rsi_chart"),
                                                 "30m": readings.get("rsi_30m_latest"),
                                                 "timeframe": chart_timeframe})},
            {"type": "vi_candles_recorded", "ref": str(candles)},
            {"type": "vi_states_in_window", "ref": str(recent)},
            {"type": "entry_source", "ref": "normal_price_chart close; VI candle prices not used"},
            info_evidence("E2_1H_price_action", e2_note),
            info_evidence("E3_4H_price_action", e3_note),
            info_evidence("extraction_status", EXTRACTION_STATUS),
        ],
        verdict="buy" if passed else "none",
    )
