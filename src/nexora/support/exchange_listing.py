"""Exchanges where a pair really trades, in the owner's fixed order (PR-10).

Only public symbols supplied in the recorded listing are used. No key, cookie
or session is needed or allowed, and no symbol is invented. A failed or timed
out exchange call makes the result incomplete so the orchestrator fails closed.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..config import Config

RULE_IDS = ("PR-10", "Q-23", "SY-03")


def evaluate(
    pair: str,
    listings: Mapping[str, Mapping[str, str]],
    config: Config,
    *,
    failed: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Return the ordered {name, symbol} list plus a completeness flag."""
    listing = listings.get(pair) or {}
    priority = [str(name) for name in config.require("exchange_priority")]
    exchanges = [
        {"name": name, "symbol": str(listing[name])}
        for name in priority
        if listing.get(name)
    ]
    return {
        "exchanges": exchanges,
        "complete": not failed,
        "failed": list(failed),
        "rule_ids": list(RULE_IDS),
    }
