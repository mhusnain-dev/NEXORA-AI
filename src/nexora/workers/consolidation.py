"""Consolidation scalp voter (CO-01) — Phase 2.

PROPOSED and disabled by default. This worker emits no vote at all unless its
named config flag ``methods.scalp.consolidation.enabled`` is 'enabled'. Every
chart level and state is a recorded TradingView reading supplied by the caller;
no pivot, engulfing candle, range or level is calculated here (Q-10 extraction
stays OPEN — not implemented).

The method's own sell level (1 point / 0.1% below resistance) is INFORMATION
only (Q-05): it is recorded through info_evidence() and repeated in reasoning,
never added as a take profit or a stop. The MAIN approved scalp 1/2/3% take
profits are added by the signal engine. The 3% level is a DCA trigger, not a
stop (C-07).
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-consolidation"
RULE_IDS = ("CO-01", "NR-04", "NR-06", "NR-02", "NR-10", "NR-07", "NR-16", "CF-01", "PR-05", "PR-06")


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    if str(config.require("methods.scalp.consolidation.enabled")) != "enabled":
        return None  # PROPOSED and disabled: no vote is emitted
    require_readable(readings)

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )

    timeframe = str(readings["timeframe"])
    lookback = int(config.require("consol_lookback"))
    trend_pivot_count = int(config.require("trend_pivot_count"))
    range_max = float(config.require("consol_range_pct_1h" if timeframe.upper() == "1H"
                                     else "consol_range_pct_1d"))
    consol = readings["consolidation"]
    trend = str(consol.get("trend", "")).lower()
    range_pct = float(consol["range_pct"])
    lookback_bars = int(consol["lookback_bars"])
    consolidation_ok = (
        trend not in ("uptrend", "downtrend")
        and range_pct <= range_max
        and lookback_bars >= lookback
    )

    support = readings["support"]
    resistance = readings["resistance"]
    support_price = float(support["price"])
    resistance_price = float(resistance["price"])
    engulfings_ok = bool(support["engulfing"]) and bool(resistance["engulfing"])

    cluster_pct = float(config.require("resistance_cluster_pct"))
    min_pivots = int(config.require("min_pivot_highs"))
    middle = readings["middle_resistance"]
    pivots = [float(p) for p in middle["pivot_highs"]]
    closes_below = [bool(c) for c in middle["closes_below"]]
    if len(pivots) >= max(min_pivots, 2) and pivots:
        spread = (max(pivots) - min(pivots)) / min(pivots) * 100
        cluster_ok = (
            spread <= cluster_pct
            and len(closes_below) >= len(pivots)
            and all(closes_below[: len(pivots)])
        )
    else:
        cluster_ok = False
    middle_level = float(middle["level"])

    at_level_pct = float(config.require("at_level_pct"))
    price = float(readings["price"])
    at_support = support_price * (1 - at_level_pct / 100) <= price <= support_price * (1 + at_level_pct / 100)

    # Book sell level is information only (1 point / 0.1% below resistance).
    entry_offset_points = float(config.require("entry_offset_points"))
    entry_offset_pct = float(config.require("entry_offset_pct"))
    own_sell = resistance_price - entry_offset_points

    checks = [
        condition("proposal_flag_enabled", "CO-01", "enabled", "enabled", True, time),
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("consolidation_state", "NR-04",
                  {"lookback": lookback, "trend_pivots": trend_pivot_count,
                   "range_pct_max": range_max},
                  {"trend": trend, "range_pct": range_pct, "lookback_bars": lookback_bars},
                  consolidation_ok, time),
        condition("engulfing_support_resistance", "NR-06",
                  "bearish engulfing at resistance, bullish engulfing at support",
                  {"support": support, "resistance": resistance}, engulfings_ok, time),
        condition("middle_real_resistance", "NR-10",
                  {"pivot_highs_min": min_pivots, "cluster_pct": cluster_pct,
                   "each_followed_by_close_below": True},
                  {"level": middle_level, "pivot_highs": pivots,
                   "closes_below": closes_below}, cluster_ok, time),
        condition("price_at_support", "NR-07",
                  {"support": support_price, "at_level_pct": at_level_pct},
                  {"price": price}, at_support, time),
    ]
    passed = all(item["passed"] for item in checks)

    info_target = info_evidence(
        "consolidation_own_sell_level",
        f"{own_sell} = resistance {resistance_price} minus {entry_offset_points} point "
        f"({entry_offset_pct}%); INFORMATION only, not a main take profit or a stop",
    )
    reasoning = (
        f"Consolidation on {timeframe}: bullish-engulfing support {support_price}, "
        f"bearish-engulfing resistance {resistance_price}, and middle real resistance "
        f"{middle_level} from {len(pivots)} pivot highs within {cluster_pct}% each followed "
        "by a close below. Entry is at support. "
        f"Own sell level {own_sell} is INFORMATION only; MAIN approved scalp take profits "
        "1/2/3% are added by the signal engine. The 3% level is a DCA trigger, not a stop."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=[timeframe],
        entry_price=support_price if passed else None,
        entry_rule="NR-16 — support price",
        evidence=[
            {"type": "consolidation_state", "ref": str(consol)},
            {"type": "engulfing_support", "ref": str(support)},
            {"type": "engulfing_resistance", "ref": str(resistance)},
            {"type": "middle_real_resistance", "ref": str(middle)},
            info_target,
        ],
        verdict="buy" if passed else "none",
    )
