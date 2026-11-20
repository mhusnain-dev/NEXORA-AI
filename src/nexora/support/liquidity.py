"""NR-13 support-liquidity check on the Coinglass liquidation heatmap.

The helper applies the settled numeric rule to recorded page readings. It does
not read the colour scale itself: the reading method is OPEN — not implemented
(Q-10, OI-16). On a session problem it returns no result.
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config

RULE_IDS = ("NR-13", "NR-07", "PA-03", "SE-01", "SY-03")


def _require_readable(readings: dict[str, Any]) -> None:
    """Import the shared guard lazily: workers import this support module too.

    Importing ``workers.base`` at module level makes ``support`` → ``workers`` →
    ``support`` circular when a caller imports the support package first. The
    guard itself is unchanged (SY-03, NW-05, AT-12).
    """
    from ..workers.base import require_readable

    require_readable(readings)


def evaluate(
    level: float,
    readings: dict[str, Any],
    config: Config,
    *,
    ranges: list[str] | None = None,
) -> dict[str, Any]:
    """Return valid/not for every requested heatmap range; fail closed on gaps."""
    _require_readable(readings)
    wanted = list(ranges or config.require("liquidity_heatmap_ranges"))
    pct = float(config.require("at_level_pct"))
    minimum_usd = float(config.require("liquidity_min_usd"))
    recorded = readings.get("ranges") or {}
    data: list[dict[str, Any]] = []
    valid = True

    for range_name in wanted:
        item = recorded.get(range_name)
        if not item:
            valid = False
            data.append({"range": range_name, "valid": False, "reason": "missing recorded reading"})
            continue
        amount = float(item["amount_usd"])
        colour_zone = str(item["colour_zone"])
        amount_ok = amount >= minimum_usd
        colour_ok = colour_zone == "top_third"
        level_ok = True
        if item.get("level_at") is not None:
            level_ok = abs(float(item["level_at"]) - float(level)) / float(level) * 100 <= pct
        passed = bool(amount_ok and colour_ok and level_ok)
        valid = valid and passed
        data.append({
            "range": range_name,
            "level": float(level),
            "colour_zone": colour_zone,
            "amount_usd": amount,
            "source_ref": str(item.get("source_ref", "")),
            "data_time": str(item.get("data_time", "")),
            "valid": passed,
            "rule_ids": list(RULE_IDS),
        })

    return {
        "valid": bool(valid and wanted),
        "data": data,
        "reading_method": "page_data",
        "extraction_status": EXTRACTION_STATUS,
        "rule_ids": list(RULE_IDS),
    }
