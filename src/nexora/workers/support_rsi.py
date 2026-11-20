"""Support and RSI scalp voter (SR-01) — Phase 1 task E3.

PROPOSED: this worker emits no vote at all unless its named config flag is
enabled. RSI values are the book's exact values from the single config file;
no approximate band is accepted.
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from .base import build_vote, condition

WORKER = "method-support-rsi"
RULE_IDS = ("SR-01", "NR-01", "NR-06", "NR-07", "NR-08", "NR-16", "PR-05", "PR-06")


def _exact(value: Any, low: int, high: int, alternate: tuple[int, int] | None = None) -> bool:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return False
    if not number.is_integer():
        return False
    whole = int(number)
    allowed = set(range(low, high + 1))
    if alternate:
        allowed |= set(range(alternate[0], alternate[1] + 1))
    return whole in allowed


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    if str(config.require("methods.scalp.support_rsi.enabled")) != "enabled":
        return None  # PROPOSED and disabled: no vote is emitted

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )
    price = float(readings["price"])
    zone = readings["support_zone"]
    pct = float(config.require("at_level_pct"))
    zone_low, zone_high = float(zone["low"]), float(zone["high"])
    on_support = zone_low * (1 - pct / 100) <= price <= zone_high * (1 + pct / 100)

    rsi_support = readings["rsi_support_chart"]
    rsi_4h = readings["rsi_4h"]
    rsi_1h = readings["rsi_1h"]
    entry = int(config.require("rsi_entry"))
    shift_low = int(config.require("support_rsi_shift_band_low"))
    shift_high = int(config.require("support_rsi_shift_band_high"))

    branch = "entry_at_30"
    rsi_ok = _exact(rsi_support, entry, entry)
    detail: dict[str, Any] = {"rsi_support": rsi_support, "branch": branch}
    if on_support and not rsi_ok and shift_low <= float(rsi_support) <= shift_high:
        allowed_4h = (int(config.require("rsi_exact_4h_low")), int(config.require("rsi_exact_4h_high")))
        if _exact(rsi_4h, *allowed_4h):
            branch, rsi_ok = "4h", True
        else:
            allowed_1h = (int(config.require("rsi_exact_1h_low")), int(config.require("rsi_exact_1h_high")))
            alt_1h = (int(config.require("rsi_exact_1h_alt_low")), int(config.require("rsi_exact_1h_alt_high")))
            if _exact(rsi_1h, *allowed_1h, alternate=alt_1h):
                branch, rsi_ok = "1h", True
            else:
                branch = "no_exact_value"
        detail = {"rsi_support": rsi_support, "rsi_4h": rsi_4h, "rsi_1h": rsi_1h, "branch": branch}

    checks = [
        condition("proposal_flag_enabled", "SR-01", "enabled", "enabled", True, time),
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("price_at_support", "NR-07", {"zone_low": zone_low, "zone_high": zone_high,
                                                "at_level_pct": pct},
                  {"price": price}, on_support, time),
        condition("rsi_dual_confirmation", "NR-08", {"entry_rsi": entry,
                                                     "shift_band": [shift_low, shift_high]},
                  detail, bool(on_support and rsi_ok), time),
    ]
    passed = all(item["passed"] for item in checks)
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=(
            f"Price {'is' if on_support else 'is not'} on the 1D support; RSI branch {branch}. "
            "Support is required with RSI; the book's exact values only. "
            "Approved scalp take profits are added by the signal engine."
        ),
        timeframes=["1D", "4H", "1H"],
        entry_price=float(readings["confirm_close"]) if passed else None,
        evidence=[
            {"type": "support_zone", "ref": str(zone)},
            {"type": "rsi_by_timeframe", "ref": str(detail)},
        ],
        verdict="buy" if passed else "none",
    )
