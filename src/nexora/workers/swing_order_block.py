"""Swing Method 2 — Order block spot voter (SO-01) — Phase 2.

The order block zone, its age, whether it was drawn per NR-12 and whether price
has touched it are all recorded readings supplied in ``readings``. This module
never draws a block, computes ATR or invents a state. The Insider Trend zone and
Fear & Greed level come from the shared support helper; both gates are mandatory
for every swing method (C-17). Extraction stays OPEN — not implemented (Q-10).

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

WORKER = "method-swing-order-block"
RULE_IDS = (
    "SO-01", "IT-01", "FG-01", "CH-06", "NR-01", "NR-03", "NR-12", "NR-16",
    "NR-20", "PR-05", "PR-07", "PR-08", "Q-16", "C-16", "C-17",
)
ALLOWED_TIMEFRAMES = ("1D", "1W", "1M")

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
    e2_size, e3_size = config.require("spot_entry_sizes_pct")[1:3]  # PR-05
    tp_text = "/".join(f"{p:g}" for p in config.require("swing_take_profit_pcts"))  # PR-07
    fg_level = context["fear_greed"]
    fg_number = fg_level["value"]
    fg_present = fg_number is not None
    fg_buy_ok = fg_present and fg_number <= buy_max

    block = readings.get("order_block") or {}
    ob_zone = block.get("zone") or {}
    zone_high, zone_low = ob_zone.get("high"), ob_zone.get("low")
    timeframe = str(block.get("timeframe", ""))
    drawn = bool(block.get("drawn"))
    invalidated = bool(block.get("invalidated"))
    touched = bool(block.get("touched"))
    age = block.get("age_bars")
    valid_bars = int(config.require("ob_valid_bars"))       # NR-12, APPROVED
    age_ok = age is not None and 0 <= int(age) <= valid_bars
    zone_ok = zone_high is not None and zone_low is not None
    timeframe_ok = timeframe in ALLOWED_TIMEFRAMES

    impulse_atr = config.require("ob_impulse_atr")           # NR-12, APPROVED
    impulse_bars = config.require("ob_impulse_bars")         # NR-12, APPROVED
    atr_period = config.require("atr_period")                # NR-03, APPROVED
    atr_smoothing = config.require("atr_smoothing")          # NR-03, APPROVED
    nr12_requirement = (
        f"bullish order block drawn per NR-12: last bearish candle before an impulsive "
        f"rise >= {impulse_atr:g} x ATR({atr_period}, {atr_smoothing}) within "
        f"{impulse_bars} candles"
    )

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
                  f"index <= {buy_max:g} (mandatory for swing trades, C-17)",
                  {"value": fg_number, "level": fg_level["level"]}, fg_buy_ok, time),
        condition("order_block_drawn_per_nr12", "NR-12", nr12_requirement,
                  {"drawn": drawn, "timeframe": block.get("timeframe"),
                   "recorded_impulse_atr_multiple": block.get("impulse_atr_multiple"),
                   "recorded_impulse_bars": block.get("impulse_bars")}, drawn, time),
        condition("order_block_timeframe_allowed", "SO-01", "1D, 1W or 1M",
                  block.get("timeframe"), timeframe_ok, time),
        condition("order_block_zone_recorded", "NR-16", "recorded zone high and low",
                  ob_zone, zone_ok, time),
        condition("order_block_not_invalidated", "NR-12", "no close below the zone low",
                  {"invalidated": invalidated, "zone_low": zone_low}, not invalidated, time),
        condition("order_block_within_valid_bars", "NR-12",
                  f"age <= {valid_bars} candles", {"age_bars": age, "max": valid_bars},
                  age_ok, time),
        condition("order_block_touched", "SO-01",
                  "a later candle's low reaches the zone high",
                  {"touched": touched, "zone_high": zone_high}, touched, time),
    ]
    passed = all(item["passed"] for item in checks)

    parts = ["Method 2 swing order block (SO-01)."]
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
        parts.append(
            f"Fear & Greed index {fg_number:g} ({fg_level['level']}) read at {fg_time}; "
            f"the approved first-buy level is {buy_max:g} or lower "
            "(mandatory for swing trades, C-17)."
        )
    else:
        parts.append("No Fear & Greed value was recorded, so no buy is made.")
    if passed:
        parts.append(
            f"A bullish order block was recorded on {timeframe} per NR-12; zone high "
            f"{zone_high:g} and low {zone_low:g}, age {age} of {valid_bars} candles, not "
            "invalidated, and a later candle's low reached the zone high. Entry is the zone high."
        )
    else:
        parts.append("No valid, touched bullish order block was recorded, so there is no entry.")
    parts.append(
        f"E2 is the condition 'price falls, invest {e2_size:g}% of the rest' and E3 is "
        f"'a second order block, invest {e3_size:g}% of the rest' (Q-16). " + _SCHEMA_GAP
    )
    parts.append(
        f"Approved take-profit levels {tp_text}% and no stop are added by the signal engine."
    )
    parts.append("Indicator extraction is OPEN — not implemented; all readings are recorded values.")

    evidence = [
        {"type": "insider_trend_1m", "ref": str(context.get("levels", {"reading_present": False}))},
        {"type": "fear_greed", "ref": f"{fg_value} ({fg_level['level']}) at {fg_time}"},
        {"type": "extraction_status", "ref": str(context["extraction_status"])},
        {"type": "order_block_recorded", "ref": str(block)},
        info_evidence("nr12_requirement", nr12_requirement),
        info_evidence("E2_DCA_condition",
                      f"price falls: invest {e2_size:g}% of the rest; Q-16, no fixed price"),
        info_evidence("E3_DCA_condition",
                      f"a second order block: invest {e3_size:g}% of the rest; Q-16, no fixed price"),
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
        timeframes=[timeframe if timeframe else "1D"],
        entry_price=float(zone_high) if passed else None,
        entry_rule="NR-12, NR-16 — high of the recorded touched order-block zone",
        evidence=evidence,
        verdict="buy" if passed else "none",
        style="swing",
        direction="long",
    )
