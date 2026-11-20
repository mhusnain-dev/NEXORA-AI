"""Sentiment spot scalp voter (SE-01 to SE-05) — Phase 2 task B3.

All heatmap values, TradingView Technicals Summary ratings, support lines and
price-action observations are recorded page readings in the supplied ``readings``.
No Binance-based fallback rating is used: that route is flagged, not implemented
(AT-13, Q-10). The "massive selling panic" variant is skipped (Q-13 resolved).
The extraction method stays OPEN — not implemented (Q-10, OI-16).
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-sentiment"
RULE_IDS = (
    "SE-01", "SE-02", "SE-03", "SE-04", "SE-05",
    "CF-01", "NR-01", "NR-09", "NR-13", "NR-16", "PR-05", "C-05", "Q-13",
)
STRONG_SELL = "Strong Sell"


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


def _strong_sell(value: Any) -> bool:
    return str(value).strip() == STRONG_SELL


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    """Return a schema-valid vote from recorded readings; ``none`` unless all pass."""
    require_readable(readings)  # AT-12: a recorded session problem stops the vote
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = _gates_ok(task)

    # SE-01 / NR-13 book cutoff is a single config value (COURSE, book 5.4 M4).
    heatmap_max = float(config.require("sentiment_rsi_heatmap_max"))
    heatmap_rsi = _number(readings.get("rsi_heatmap_1h"))
    heatmap_ok = heatmap_rsi is not None and heatmap_rsi <= heatmap_max

    rating_1h = readings.get("technicals_1h")
    rating_4h = readings.get("technicals_4h")
    ratings_ok = _strong_sell(rating_1h) and _strong_sell(rating_4h)

    price = _number(readings.get("price"))
    first_support = readings.get("first_support") or {}
    support_high = _number(first_support.get("high"))
    liquidation_line = _number(readings.get("liquidation_line"))
    lines_ok = (
        price is not None and support_high is not None and support_high < price
        and liquidation_line is not None
    )

    recheck = readings.get("technicals_1h_recheck")
    recheck_ok = _strong_sell(recheck)
    basic_action = readings.get("basic_price_action")
    basic_ok = basic_action is True

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("rsi_heatmap_1h_at_or_below_25", "SE-01",
                  {"rsi_at_or_below": heatmap_max, "timeframe": "1H"},
                  {"rsi_heatmap_1h": readings.get("rsi_heatmap_1h")}, heatmap_ok, time),
        condition("summary_strong_sell_1h_and_4h", "SE-02",
                  {"timeframes": ["1H", "4H"], "rating": STRONG_SELL,
                   "1D_buy": "preferred only, not required"},
                  {"technicals_1h": rating_1h, "technicals_4h": rating_4h,
                   "technicals_1d": readings.get("technicals_1d")}, ratings_ok, time),
        condition("support_line_and_liquidation_line_recorded", "SE-03",
                  "first support line below price plus a recorded liquidation-heatmap line",
                  {"price": readings.get("price"), "first_support": first_support,
                   "liquidation_line": readings.get("liquidation_line")}, lines_ok, time),
        condition("summary_1h_recheck_strong_sell", "SE-04",
                  {"rating": STRONG_SELL, "timeframe": "1H"},
                  {"technicals_1h_recheck": recheck}, recheck_ok, time),
        condition("basic_price_action_at_level", "SE-05",
                  "basic price action at the level is mandatory (NR-09)",
                  {"basic_price_action": basic_action,
                   "recorded_type": readings.get("basic_price_action_type")}, basic_ok, time),
    ]
    passed = all(item["passed"] for item in checks)

    offset_pct = float(config.require("entry_offset_pct"))
    entry = support_high * (1 + offset_pct / 100) if support_high is not None else None
    e2_note = "E2: 4H price action (NR-09) — information only; the skill gives no fixed price."
    e3_note = "E3: 1D price action (NR-09) — information only; the skill gives no fixed price."
    reasoning = (
        "SE-01: the recorded Coinglass 1H RSI heatmap value is "
        f"{readings.get('rsi_heatmap_1h')} and the cutoff is {heatmap_max:g}. "
        "SE-02: the recorded TradingView Technicals Summary is Strong Sell on 1H and 4H; "
        f"the recorded 1D rating ({readings.get('technicals_1d', 'not recorded')}) is a "
        "preference only (C-05: rating, not a supply zone). "
        "SE-03: the first support line is recorded below price and the liquidation-heatmap "
        "line is kept as evidence only. "
        "SE-04: the recorded 1H re-check is still Strong Sell; the entry is the first "
        f"support line high plus {offset_pct:g}% (NR-16, Q-13), not the heatmap line. "
        "SE-05: basic price action at the level is mandatory and is recorded here. "
        "No Binance fallback rating is used (AT-13 flagged, not implemented); the massive "
        "selling panic variant is skipped (Q-13). "
        f"{e2_note} {e3_note} "
        "Reading extraction is OPEN — not implemented; every value is recorded page data."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=["1H", "4H", "1D"],
        entry_price=entry if passed else None,
        entry_rule=f"NR-16, SE-04, Q-13 — {offset_pct:g}% above the first support line high",
        evidence=[
            {"type": "rsi_heatmap_1h", "ref": str(readings.get("rsi_heatmap_1h"))},
            {"type": "summary_ratings",
             "ref": str({"1h": rating_1h, "4h": rating_4h,
                         "1d": readings.get("technicals_1d"), "1h_recheck": recheck})},
            {"type": "support_and_liquidation_lines",
             "ref": str({"price": readings.get("price"), "first_support": first_support,
                         "liquidation_line": readings.get("liquidation_line")})},
            {"type": "basic_price_action",
             "ref": str({"present": basic_action,
                         "type": readings.get("basic_price_action_type")})},
            info_evidence("E2_4H_price_action", e2_note),
            info_evidence("E3_1D_price_action", e3_note),
            info_evidence("panic_variant", "skipped: no numeric definition (Q-13 resolved)"),
            info_evidence("extraction_status", EXTRACTION_STATUS),
        ],
        verdict="buy" if passed else "none",
    )
