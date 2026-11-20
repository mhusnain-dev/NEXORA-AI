"""Gains on Binance spot scalp voter (GA-01, GA-07, GA-08, NR-19) — Phase 2.

Every value is a recorded reading supplied by the caller (Binance gainers list,
base-asset symbol search, official Binance monitoring-tag and delisting pages,
and TradingView price action). The worker never fetches a page, invents a URL,
endpoint, price or state, and never derives an indicator — chart/page extraction
stays OPEN — not implemented.

The OPEN config keys ``gains_monitoring_tag_source`` and
``gains_delisting_source`` are deliberately null and are never called. Only
recorded official-page evidence in ``readings`` is used, with source, timestamp
and the base asset captured for replay (GA-08 / AT-36).
"""

from __future__ import annotations

from typing import Any

from ..config import Config
from .base import build_vote, condition, require_readable

WORKER = "method-gains"
RULE_IDS = ("GA-01", "GA-07", "GA-08", "NR-19", "NR-09", "NR-16", "CF-01", "PR-05")

# Explicit non-verified page states: a missing, stale, unreadable or ambiguous
# official reading is never treated as safe.
_UNVERIFIED = {"unverified", "ambiguous", "stale", "missing", "unreadable", "unknown", ""}


def _page(record: Any, base_asset: str, kind: str) -> dict[str, Any]:
    """Normalise a recorded official-page reading; never invent missing fields."""
    if not isinstance(record, dict):
        return {
            "type": kind, "status": "unverified", "complete": False,
            "source": None, "timestamp": None, "asset": None, "pair": None,
            "details": None, "reason": "recorded page reading is missing",
        }
    status = str(record.get("status", "")).strip().lower()
    source = record.get("source")
    timestamp = record.get("timestamp")
    asset = record.get("asset")
    complete = bool(source) and bool(timestamp) and asset == base_asset
    detail: dict[str, Any] = {
        "type": kind, "status": status, "source": source, "timestamp": timestamp,
        "asset": asset, "pair": record.get("pair"), "details": record.get("details"),
        "complete": complete,
    }
    if not complete:
        detail["reason"] = "UNVERIFIED: source, timestamp or matching base asset is missing"
    return detail


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any]:
    """Return a schema-valid vote; ``none`` unless every condition is fully true."""
    require_readable(readings)  # GA-08 / SY-11: never bypass a Binance page hurdle

    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = bool(params.get("coin_hunting_passed")) and params.get("caution_mode") in (
        None, "normal", "level_1_watch"
    )

    # All numeric terms come from the single config file (NR-19, GA-07).
    top_n = int(config.require("gains_top_n"))
    change_min = float(config.require("change_min_pct"))
    change_max = float(config.require("change_max_pct"))
    min_months = int(config.require("listed_min_months"))
    quote_assets = [str(q).upper() for q in config.require("quote_assets")]
    price_tf = str(config.require("gains_price_action_timeframe"))

    base_asset = str(readings["base_asset"])
    rank = int(readings["gainer_rank"])
    found_quotes = [str(q).upper() for q in readings["quote_assets_found"]]
    change = float(readings["change_24h_pct"])
    age = float(readings["age_months"])

    price_action = readings.get("basic_price_action") or {}
    pa_tf = str(price_action.get("timeframe", ""))
    pa_confirmed = bool(price_action.get("confirmed"))
    pa_ok = pa_tf.lower() == price_tf.lower() and pa_confirmed

    tag = _page(readings.get("monitoring_tag"), base_asset, "ga08_monitoring_tag_page")
    delist = _page(readings.get("delisting"), base_asset, "ga08_delisting_page")

    tag_status = tag["status"]
    if not tag["complete"] or tag_status in _UNVERIFIED:
        tag_passed, tag_reason = False, "UNVERIFIED monitoring-tag source (missing, stale or ambiguous)"
    elif tag_status == "tagged":
        tag_passed, tag_reason = False, "active Monitoring Tag on the base asset"
    elif tag_status == "clear":
        tag_passed, tag_reason = True, "no active Monitoring Tag on the base asset"
    else:
        tag_passed, tag_reason = False, "UNVERIFIED monitoring-tag status"

    d_status = delist["status"]
    if not delist["complete"] or d_status in _UNVERIFIED:
        d_passed, d_reason = False, "UNVERIFIED delisting source (missing, stale or ambiguous)"
    elif d_status == "token_delisting":
        d_passed, d_reason = False, "announced token delisting disqualifies the base asset"
    elif d_status in ("none", "pair_removal"):
        d_passed, d_reason = True, (
            "no relevant delisting" if d_status == "none"
            else "single-pair removal only; the token itself is not delisted"
        )
    else:
        d_passed, d_reason = False, "UNVERIFIED delisting status"

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("top_n_gainer", "GA-01", {"top_n": top_n, "list": "Binance spot USDT gainers"},
                  {"rank": rank}, 1 <= rank <= top_n, time),
        condition("three_quote_pairs", "NR-19",
                  {"quote_assets": quote_assets, "search": "base-asset name only"},
                  {"base_asset": base_asset, "quote_assets_found": found_quotes},
                  all(q in found_quotes for q in quote_assets), time),
        condition("change_within_range", "NR-19", {"min_pct": change_min, "max_pct": change_max},
                  change, change_min <= change <= change_max, time),
        condition("age_at_least_min_months", "NR-19", {"listed_min_months": min_months},
                  age, age >= min_months, time),
        condition("no_active_monitoring_tag", "GA-08",
                  {"base_asset": base_asset, "status": "clear"},
                  {"status": tag_status, "asset": tag["asset"], "source": tag["source"],
                   "timestamp": tag["timestamp"], "reason": tag_reason}, tag_passed, time),
        condition("no_relevant_delisting", "GA-08",
                  {"base_asset": base_asset, "token_delisting": False},
                  {"status": d_status, "asset": delist["asset"], "pair": delist["pair"],
                   "source": delist["source"], "timestamp": delist["timestamp"],
                   "reason": d_reason}, d_passed, time),
        condition("basic_price_action", "GA-07", {"timeframe": price_tf, "confirmed": True},
                  {"timeframe": pa_tf, "confirmed": pa_confirmed}, pa_ok, time),
    ]
    passed = all(item["passed"] for item in checks)

    evidence = [
        {"type": "gainers_list_capture",
         "ref": f"Binance spot USDT gainers rank {rank} at {time} (top {top_n})"},
        {"type": "base_asset_pair_search",
         "ref": f"{base_asset} searched by base-asset name; pairs {found_quotes} at {time}"},
        {"type": "first_trading_age",
         "ref": f"{base_asset} listed {age} months at {time} (minimum {min_months})"},
        {"type": "price_action_reading",
         "ref": (f"{pa_tf} confirmed={pa_confirmed}, confirming close "
                 f"{price_action.get('confirm_close')} at {time}")},
        {"type": "ga08_monitoring_tag_page",
         "ref": (f"source={tag['source']}; timestamp={tag['timestamp']}; "
                 f"asset={tag['asset']}; status={tag_status}; {tag_reason}")},
        {"type": "ga08_delisting_page",
         "ref": (f"source={delist['source']}; timestamp={delist['timestamp']}; "
                 f"asset={delist['asset']}; pair={delist['pair']}; status={d_status}; "
                 f"details={delist['details']}; {d_reason}")},
    ]
    reasoning = (
        f"Gains method: {base_asset} rank {rank} on the Binance spot USDT gainers list, "
        f"listed with {', '.join(quote_assets)}, 24h change {change}% (range {change_min}-{change_max}%), "
        f"listed {age} months. Monitoring-tag and delisting status came only from recorded "
        f"official Binance pages for the base asset. Basic price action on {price_tf}: "
        f"{'confirmed' if pa_ok else 'not confirmed'}. Entry is the close of the confirming "
        "candle. No stop is invented for this spot scalp."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=[price_tf],
        entry_price=float(price_action["confirm_close"]) if passed else None,
        entry_rule="NR-16 — close of the confirming candle",
        evidence=evidence,
        verdict="buy" if passed else "none",
    )
