"""Swing Method 1 — Fear & Greed spot voter (SF-01) — Phase 2.

Every Insider Trend candle, the current price and the CoinMarketCap Fear & Greed
value are recorded readings supplied in ``readings``. This module only applies
the documented rules: it never extracts or calculates an indicator and never
invents a state. The shared support helper maps the 18 CLOSED monthly candles to
an Insider Trend zone and the index value to its named level. Indicator
extraction stays OPEN — not implemented (Q-10); TradingView/CoinMarketCap remain
the analytical source of truth.

The Insider Trend is a filter, never an entry. A Bearish zone blocks the spot
buy and only points to a futures short that this worker does not create.
Authorised take-profit levels and the absence of a stop are added by the signal
engine, not here.
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from ..support.market_context import evaluate as evaluate_market_context
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-swing-fear-greed"
RULE_IDS = (
    "SF-01", "IT-01", "FG-01", "CH-06", "NR-01", "NR-16", "NR-20",
    "PR-05", "PR-07", "PR-08", "Q-16", "C-16", "C-17",
)

# Q-16 watch entries are conditions, not recorded prices. The vote schema
# requires a numeric price in watch_levels, so they are reported as information.
_SCHEMA_GAP = (
    "The vote schema requires a numeric price in watch_levels; the book gives no "
    "price for condition-based entries, so they are recorded as information only "
    "(no invented price, no watch_levels)."
)


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    """Return a schema-valid swing vote from recorded readings (``none`` unless all pass)."""
    require_readable(readings)

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )

    price = float(readings["price"])
    fg_value = readings.get("fear_greed_value")
    fg_time = str(readings.get("fear_greed_time", time))
    context = evaluate_market_context(
        readings.get("insider_trend_candles") or [], price, fg_value, config
    )

    buy_max = float(config.require("fear_greed_buy_max"))   # NR-20, APPROVED
    dca_max = float(config.require("fear_greed_dca_max"))   # NR-20, APPROVED
    dca_size = config.require("spot_entry_sizes_pct")[1]    # PR-05
    tp_text = "/".join(f"{p:g}" for p in config.require("swing_take_profit_pcts"))  # PR-07
    fg_level = context["fear_greed"]
    fg_number = fg_level["value"]
    fg_present = fg_number is not None
    fg_buy_ok = fg_present and fg_number <= buy_max

    zone = context.get("zone")
    checks = [
        condition("gates_passed", "CH-06",
                  "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("insider_trend_reading_present", "IT-01",
                  f"latest {config.require('insider_trend_candles')} closed monthly candles",
                  {"reading_present": context.get("reading_present", False),
                   "reason": context.get("reason")},
                  bool(context.get("reading_present")), time),
        condition("swing_spot_buy_permitted", "IT-01",
                  "bullish (price >= M1) or middle (M2 <= price < M1); bearish blocks",
                  {"zone": zone, "levels": context.get("levels"),
                   "caution": context.get("caution")},
                  bool(context.get("swing_spot_buy_permitted")), time),
        condition("fear_greed_reading_present", "FG-01",
                  "a recorded CoinMarketCap Fear & Greed value",
                  {"value": fg_number, "level": fg_level["level"], "read_time": fg_time},
                  fg_present, time),
        condition("fear_greed_first_buy_index", "NR-20",
                  f"index <= {buy_max:g} for the first buy",
                  {"value": fg_number, "level": fg_level["level"]}, fg_buy_ok, time),
    ]
    passed = all(item["passed"] for item in checks)

    parts = ["Method 1 swing Fear & Greed (SF-01)."]
    if zone:
        parts.append(f"Insider Trend zone is {zone}; it is a filter only and never an entry.")
    else:
        parts.append("No Insider Trend reading was recorded, so there is no vote.")
    if zone == "bearish":
        parts.append(
            "A Bearish zone blocks the spot buy and points to a futures short; "
            "this worker creates no futures vote (informational only)."
        )
    if context.get("caution"):
        parts.append(str(context["caution"]))
    if fg_present:
        parts.append(f"Fear & Greed index {fg_number:g} ({fg_level['level']}) read at {fg_time}.")
        parts.append(f"The approved first-buy level is {buy_max:g} or lower.")
        if fg_number <= dca_max:
            parts.append(
                f"E2 condition 'index <= {dca_max:g}' is now true: a further "
                f"{dca_size:g}% of planned capital."
            )
        else:
            parts.append(
                f"E2 is the condition 'index <= {dca_max:g}': a further "
                f"{dca_size:g}% when it becomes true."
            )
    else:
        parts.append("No Fear & Greed value was recorded, so no buy is made.")
    parts.append(_SCHEMA_GAP)
    parts.append("E3 is not part of Method 1.")
    parts.append(
        f"Approved take-profit levels {tp_text}% and no stop are added by the signal engine."
    )
    parts.append("Indicator extraction is OPEN — not implemented; all readings are recorded values.")

    evidence = [
        {"type": "insider_trend_1m", "ref": str(context.get("levels", {"reading_present": False}))},
        {"type": "fear_greed", "ref": f"{fg_value} ({fg_level['level']}) at {fg_time}"},
        {"type": "extraction_status", "ref": str(context["extraction_status"])},
        info_evidence("E2_DCA_condition",
                      f"index <= {dca_max:g}: invest a further {dca_size:g}% of planned capital; "
                      "Q-16, no fixed price"),
        info_evidence("watch_levels_schema_gap", _SCHEMA_GAP),
    ]
    if context.get("caution"):
        evidence.append(info_evidence("middle_zone_caution", context["caution"]))

    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=" ".join(parts),
        timeframes=["1M"],
        entry_price=price if passed else None,
        entry_rule=f"NR-16, NR-20 — recorded current price when the index first reaches <= {buy_max:g}",
        evidence=evidence,
        verdict="buy" if passed else "none",
        style="swing",
        direction="long",
    )
