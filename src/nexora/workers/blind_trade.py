"""Blind trade ladder tracker (BT-01, BT-02, BT-04, BT-05, CF-10) — Phase 2.

This worker is NOT a vote source. It never emits a vote, entry, stop, take-profit
list or order; its result always carries ``votes: 0`` (CF-10).

The five price steps come only from the owner-supplied config map
``blind_trade_steps.<pair>``. No step is derived, generated or suggested and the
book's example prices are never used. Steps must be exactly five positive,
strictly decreasing prices (step 1 highest to step 5 lowest) or the ladder is
not built and no alert is raised (BT-02 / AT-37).

Alerts are deterministic price comparisons at a recorded 15-minute UTC candle
close (NR-01 / BT-04). Delivery (Telegram with Discord fallback) belongs to
support-notifier; this worker only raises the alert events (BT-05).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from ..config import Config

RESULT_KEYS = ("alerts", "votes", "ladder_built", "reason")


def _valid_steps(steps: Any) -> bool:
    """Exactly five positive, strictly decreasing prices, step 1 -> step 5."""
    if not isinstance(steps, (list, tuple)) or len(steps) != 5:
        return False
    try:
        values = [float(s) for s in steps]
    except (TypeError, ValueError):
        return False
    if any(v <= 0 for v in values):
        return False
    return all(values[i] > values[i + 1] for i in range(4))


def _result(alerts: list[dict[str, Any]], ladder_built: bool, reason: str) -> dict[str, Any]:
    """Always the same four-key shape; never a vote, entry, stop or order."""
    return {"alerts": alerts, "votes": 0, "ladder_built": ladder_built, "reason": reason}


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    pair = str(task["pair"])
    steps_map = config.require("blind_trade_steps") or {}
    lot_count = int(config.require("blind_trade_lot_count"))
    lot_usd = config.require("blind_trade_lot_usd")
    steps = steps_map.get(pair)

    if not _valid_steps(steps):
        return _result(
            [], False,
            f"No ladder for {pair}: five positive, strictly decreasing owner-supplied "
            "prices are required. No step is derived or suggested and no alert is raised.",
        )

    prices = [float(s) for s in steps]
    data_time = str(readings.get("data_time", ""))
    close_minutes = list(config.require("candle_close_minutes_utc"))
    try:
        candle_time = datetime.fromisoformat(data_time.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        candle_time = None
    if candle_time is None or candle_time.minute not in close_minutes:
        return _result(
            [], True,
            "No alert: the recorded time is not a 15-minute UTC candle close.",
        )

    # Missing or stale price data fails closed (BT-04 / SY-03).
    if readings.get("price") is None or readings.get("previous_price") is None:
        return _result(
            [], True,
            "No alert: recorded price data is missing or stale at this candle close.",
        )
    price = float(readings["price"])
    previous = float(readings["previous_price"])

    touched = [i for i, step in enumerate(prices) if step == price]
    if not touched:
        return _result(
            [], True,
            f"No alert at {data_time}: the close {price} touched no ladder step.",
        )

    step_no = touched[0] + 1
    caution = "This tracker has no stop and can lose most of the capital committed."
    alerts: list[dict[str, Any]] = []
    if price <= previous:  # degradation from step 1 toward step 5 buy
        lot = step_no
        alerts.append({
            "step": step_no, "lot": lot, "action": "buy", "price": price,
            "data_time": data_time,
            "reason": (
                f"Price degraded to step {step_no} at the {data_time} close; buy one "
                f"${lot_usd} lot (lot {lot} of {lot_count}). " + caution
            ),
        })
    else:  # recovery: sell the lot bought at the next lower step
        if step_no == 1:
            alerts.append({
                "step": step_no, "lot": 1, "action": "sell", "price": price,
                "data_time": data_time,
                "reason": (
                    f"Price recovered to step 1 at the {data_time} close; sell lot 1 at "
                    "the book's 1 to 3 percent profit (book rule text; no fixed number "
                    "is invented). " + caution
                ),
            })
        elif step_no + 1 <= lot_count:
            lot = step_no + 1
            alerts.append({
                "step": step_no, "lot": lot, "action": "sell", "price": price,
                "data_time": data_time,
                "reason": (
                    f"Price recovered to step {step_no} from step {step_no + 1} at the "
                    f"{data_time} close; sell the lot bought at step {step_no + 1} "
                    f"(lot {lot} of {lot_count}). " + caution
                ),
            })
        else:
            return _result([], True, "No alert: there is no lower lot to sell at this step.")

    return _result(
        alerts, True,
        f"Ladder built from the owner's {len(prices)} steps for {pair}; "
        f"{len(alerts)} alert(s) at the {data_time} candle close. This worker casts no vote.",
    )
