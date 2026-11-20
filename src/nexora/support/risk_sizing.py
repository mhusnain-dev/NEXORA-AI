"""Spot sizing and take-profit checks (PR-05, PR-07, PR-08).

No dollar account value is used or invented (Q-18 / OI-15). All percentages
come from the single config file. This Phase 2 helper covers spot only; futures
sizing stays in Phase 5.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..config import Config

RULE_IDS = ("PR-05", "PR-07", "PR-08")


def sizing(config: Config, style: str) -> dict[str, Any]:
    """Return config-owned entry sizes and take-profit percentages."""
    tp_key = "scalp_take_profit_pcts" if style == "scalp" else "swing_take_profit_pcts"
    return {
        "sizes_pct": [float(x) for x in config.require("spot_entry_sizes_pct")],
        "take_profit_pcts": [float(x) for x in config.require(tp_key)],
        "rule_ids": list(RULE_IDS),
    }


def entry_has_enough_take_profits(entry: Mapping[str, Any], config: Config, style: str) -> bool:
    """An entry needs the config-owned take-profit set (PR-08, AT-14)."""
    expected = sizing(config, style)["take_profit_pcts"]
    take_profits = entry.get("take_profits") or []
    if len(take_profits) < len(expected):
        return False
    recorded = sorted(float(item.get("pct")) for item in take_profits if "pct" in item)
    # When the signal engine produced the take profits, their percentages must
    # match the approved list (scalp 1/2/3 or swing 8/9/10), not just the count.
    return bool(not recorded) or recorded == sorted(expected)


def validate_entries(entries: list[Mapping[str, Any]], config: Config, style: str) -> bool:
    """PR-08: every entry, not just the first, needs the full take-profit set."""
    return bool(entries) and all(entry_has_enough_take_profits(item, config, style) for item in entries)
