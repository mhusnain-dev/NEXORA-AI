"""Order-block-trades scalp voter (OT-01) — Phase 2.

PROPOSED and disabled by default. This worker emits no vote at all unless its
named config flag ``methods.scalp.order_block_trades.enabled`` is 'enabled'.
Every order block, FVG line, touch and level is a recorded TradingView reading
supplied by the caller; nothing is calculated here (Q-10 extraction stays OPEN
— not implemented).

The FVG line is the COURSE meaning only: a pivot-high cluster role reversal
(old resistance becomes support), never the standard fair-value gap (C-06).
The book's own targets (1-3% on 1D, 1% on 1H) are INFORMATION only (Q-05),
recorded through info_evidence() and repeated in reasoning, never added as take
profits or a stop. The MAIN approved scalp 1/2/3% take profits are added by the
signal engine; the 3% level is a DCA trigger, not a stop (C-07). No stop rule
exists for this method — do not invent one.
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-order-block-trades"
RULE_IDS = ("OT-01", "NR-12", "NR-03", "NR-11", "NR-10", "NR-02", "NR-07", "NR-16", "CF-01", "PR-05", "PR-06")


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    if str(config.require("methods.scalp.order_block_trades.enabled")) != "enabled":
        return None  # PROPOSED and disabled: no vote is emitted
    require_readable(readings)

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )

    # Every numeric term comes from the single config file, never inline.
    ob_impulse_atr = float(config.require("ob_impulse_atr"))
    ob_impulse_bars = int(config.require("ob_impulse_bars"))
    ob_valid_bars = int(config.require("ob_valid_bars"))
    cluster_pct = float(config.require("resistance_cluster_pct"))
    min_pivots = int(config.require("min_pivot_highs"))
    fvg_lookback = int(config.require("fvg_lookback"))
    at_level_pct = float(config.require("at_level_pct"))

    ob = readings["order_block"]
    drawn = bool(ob.get("drawn"))
    zone_high = float(ob["zone_high"])
    zone_low = float(ob["zone_low"])
    invalidated = bool(ob.get("invalidated")) or bool(ob.get("close_below_zone_low"))
    impulse_atr = float(ob["impulse_atr_multiple"])
    impulse_bars = int(ob["impulse_bars"])
    bars_since = int(ob["bars_since_ob"])
    ob_ok = (
        drawn and not invalidated
        and impulse_atr >= ob_impulse_atr
        and impulse_bars >= ob_impulse_bars
        and bars_since <= ob_valid_bars
    )

    fvg = readings["fvg_line"]
    fvg_level = float(fvg["level"])
    fvg_pivots = [float(p) for p in fvg["pivot_highs"]]
    closed_above = bool(fvg.get("closed_above"))
    fvg_bars = int(fvg["lookback_bars"])
    if len(fvg_pivots) >= max(min_pivots, 2) and fvg_pivots:
        spread = (max(fvg_pivots) - min(fvg_pivots)) / min(fvg_pivots) * 100
        fvg_ok = spread <= cluster_pct and closed_above and fvg_bars <= fvg_lookback
    else:
        fvg_ok = False

    trade1 = readings.get("trade1") or {}
    trade2 = readings.get("trade2") or {}
    t1_retest = bool(trade1.get("retested")) and bool(trade1.get("from_above"))
    if t1_retest:
        t1_retest = abs(float(trade1["price"]) - fvg_level) / fvg_level * 100 <= at_level_pct
    t2_touch = bool(trade2.get("touched")) and float(trade2["candle_low"]) <= zone_high

    checks = [
        condition("proposal_flag_enabled", "OT-01", "enabled", "enabled", True, time),
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("order_block_valid", "NR-12",
                  {"impulse_atr_min": ob_impulse_atr, "impulse_bars_min": ob_impulse_bars,
                   "valid_bars": ob_valid_bars, "zone": {"high": zone_high, "low": zone_low},
                   "not_invalidated_by_close_below_low": True},
                  {"drawn": drawn, "zone_high": zone_high, "zone_low": zone_low,
                   "impulse_atr_multiple": impulse_atr, "impulse_bars": impulse_bars,
                   "bars_since_ob": bars_since, "invalidated": invalidated}, ob_ok, time),
        condition("fvg_line_course_meaning", "NR-11",
                  {"role": "course pivot-high cluster, old resistance becomes support",
                   "not_standard_fair_value_gap": True, "cluster_pct": cluster_pct,
                   "pivot_highs_min": min_pivots, "lookback": fvg_lookback},
                  {"level": fvg_level, "pivot_highs": fvg_pivots,
                   "closed_above": closed_above, "lookback_bars": fvg_bars}, fvg_ok, time),
    ]

    entry_price: float | None = None
    if t1_retest:
        checks.append(condition(
            "trade1_fvg_retest", "OT-01",
            {"within_pct": at_level_pct, "from_above": True, "level": fvg_level},
            trade1, True, time,
        ))
        entry_price = fvg_level
        trade_name = "Trade 1 (course FVG line retest from above)"
        touch_evidence = {"type": "trade1_touch", "ref": str(trade1)}
    elif t2_touch:
        checks.append(condition(
            "trade2_order_block_touch", "OT-01", {"zone_high": zone_high}, trade2, True, time,
        ))
        entry_price = zone_high
        trade_name = "Trade 2 (order-block zone-high touch)"
        touch_evidence = {"type": "trade2_touch", "ref": str(trade2)}
    else:
        checks.append(condition(
            "a_trade_touched", "OT-01", "Trade 1 FVG retest or Trade 2 order-block touch",
            {"trade1_retest": t1_retest, "trade2_touch": t2_touch}, False, time,
        ))
        trade_name = "no trade touched"
        touch_evidence = {"type": "no_touch", "ref": "neither the FVG line nor the order block was touched"}

    passed = all(item["passed"] for item in checks)
    info_1d = info_evidence("order_block_book_targets_1d", "1 to 3 percent on the 1D chart — INFORMATION only")
    info_1h = info_evidence("order_block_book_targets_1h", "1 percent on the 1H chart — INFORMATION only")
    reasoning = (
        f"Order-block method: {trade_name}. A drawn bullish order block (zone {zone_low}-{zone_high}) "
        "was not closed below its low; the FVG line is the course pivot-high cluster role "
        "reversal, not the standard fair-value gap. Entry is at the touched level. "
        "The book's 1 to 3 percent (1D) and 1 percent (1H) targets are INFORMATION only; "
        "MAIN approved scalp take profits 1/2/3% are added by the signal engine. "
        "The 3% level is a DCA trigger, not a stop; this method has no stop rule."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=["1D", "1H"],
        entry_price=entry_price if passed else None,
        entry_rule="NR-16 — touched FVG line or order-block zone high",
        evidence=[
            {"type": "order_block", "ref": str(ob)},
            {"type": "fvg_line_course", "ref": str(fvg)},
            touch_evidence,
            info_1d,
            info_1h,
        ],
        verdict="buy" if passed else "none",
    )
