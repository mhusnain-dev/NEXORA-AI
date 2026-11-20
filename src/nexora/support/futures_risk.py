"""Futures stop, risk and sizing maths from TradingView-read values (Phase 5).

Every number comes from the single config file; every price is a recorded
TradingView reading supplied by the caller. No indicator is calculated and no
account value is used or invented (Q-18 / OI-15). There is deliberately no
maximum stop distance: NR-23's 5% cap was removed, and the 5% is a risk ceiling
only (FU-02, AT-39).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..config import Config

RULE_IDS = ("FU-01", "FU-02", "FU-03", "FU-05", "NR-03", "NR-23", "AT-39")


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def stop_from_zone(
    nearest_zone: Any,
    atr: Any,
    direction: str,
    config: Config,
) -> dict[str, Any]:
    """Place the stop beyond the nearest zone by the approved 0.5 x ATR buffer.

    The zone and ATR(14) are recorded TradingView readings. Long stops sit below
    support, short stops above resistance; no stop-distance cap is applied.
    """
    zone, atr_value = _num(nearest_zone), _num(atr)
    if zone is None or atr_value is None or atr_value < 0 or direction not in ("long", "short"):
        return {"ok": False, "reason": "zone, ATR or direction is missing or invalid",
                "rule_ids": list(RULE_IDS)}
    buffer = float(config.require("stop_buffer_atr")) * atr_value
    price = zone - buffer if direction == "long" else zone + buffer
    if price <= 0:
        return {"ok": False, "reason": "stop would not be a positive price", "rule_ids": list(RULE_IDS)}
    return {
        "ok": True,
        "price": price,
        "buffer_atr": float(config.require("stop_buffer_atr")),
        "atr": atr_value,
        "nearest_zone": zone,
        "rule": "FU-01 / NR-23 — nearest zone plus the 0.5 x ATR(14) buffer",
        "stop_max_pct": None,  # NR-23 removed: no stop-distance cap
        "rule_ids": list(RULE_IDS),
    }


def stop_distance(entry: Any, stop: Any) -> float | None:
    """NR-23 / docs/05: stop_distance = abs(entry - stop)."""
    entry_value, stop_value = _num(entry), _num(stop)
    if entry_value is None or stop_value is None:
        return None
    return abs(entry_value - stop_value)


def combined_risk_pct(entries: list[Mapping[str, Any]], stop: Any, config: Config) -> float | None:
    """Combined loss if every entry fills and the stop is hit (docs/05).

    Direct arithmetic on recorded percentages: for each entry, the planned
    fraction of capital multiplied by that entry's stop-distance fraction of
    its price. No dollar account value is used, and no new threshold is added;
    the 1% default and 5% ceiling stay in the single config file.
    """
    stop_value = _num(stop)
    if stop_value is None or not entries:
        return None
    total = 0.0
    for entry in entries:
        price, size = _num(entry.get("price")), _num(entry.get("size_pct"))
        if price is None or size is None or price <= 0:
            return None
        total += size / 100 * (abs(price - stop_value) / price)
    return total * 100


def risk_within_cap(config: Config) -> bool:
    """FU-02: 1% default, never above 5%; the 5% is risk, not stop distance."""
    risk = _num(config.require("futures_risk_pct"))
    cap = _num(config.require("futures_risk_cap_pct"))
    return risk is not None and cap is not None and 0 < risk <= cap


def leverage_within_cap(config: Config) -> bool:
    """FU-03: 5x default, never above 20x. Derivation is NOT IMPLEMENTED (R-12)."""
    leverage = _num(config.require("futures_leverage"))
    cap = _num(config.require("futures_leverage_cap"))
    return leverage is not None and cap is not None and 0 < leverage <= cap
