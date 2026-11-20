"""Price-action spot scalp voter (PA-01 to PA-07) — Phase 2 task B1.

Every trend state, zone, candle, RSI value and heatmap reading is recorded by
TradingView/Coinglass in the supplied ``readings`` mapping. This module only
applies the documented rules to those readings; it does not locate pivots,
calculate an RSI or extract a page value. The extraction method stays
OPEN — not implemented (Q-10, OI-16), and the exact 1D RSI band for E3 stays
OPEN — not implemented (Q-06 follow-up).
"""

from __future__ import annotations

from typing import Any

from ..browser import EXTRACTION_STATUS
from ..config import Config
from ..support.liquidity import evaluate as liquidity_evaluate
from .base import build_vote, condition, info_evidence, require_readable

WORKER = "method-price-action"
RULE_IDS = (
    "PA-01", "PA-02", "PA-03", "PA-04", "PA-05", "PA-06", "PA-07",
    "CF-01", "NR-01", "NR-04", "NR-06", "NR-07", "NR-08", "NR-13", "NR-16",
    "PR-05", "Q-06",
)
E3_RSI_CONFIG_KEY = "method.hidden_bullish.e3_1d_rsi_band"


def _number(value: Any) -> float | None:
    """Return a recorded numeric value; text such as 'approximately 30' fails."""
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


def _engulfing(candle: dict[str, Any], previous: dict[str, Any]) -> bool:
    """Documented candle shape from recorded OHLC, not an indicator engine."""
    return (
        float(candle["close"]) > float(candle["open"])
        and float(previous["close"]) < float(previous["open"])
        and float(candle["open"]) <= float(previous["close"])
        and float(candle["close"]) > float(previous["open"])
    )


def _in_zone(price: float, zone: dict[str, Any], pct: float) -> bool:
    low, high = float(zone["low"]), float(zone["high"])
    return low * (1 - pct / 100) <= price <= high * (1 + pct / 100)


def evaluate(task: dict[str, Any], readings: dict[str, Any], config: Config) -> dict[str, Any] | None:
    """Return a schema-valid vote from recorded readings; ``none`` unless all pass."""
    require_readable(readings)  # AT-12: a recorded session problem stops the vote
    time = str(readings["data_time"])
    params = task.get("params") or {}
    gates_ok = _gates_ok(task)

    pct = float(config.require("at_level_pct"))
    trend_1d = str(readings["trend_1d"])
    support_1d = readings["support_1d"]
    resistance_1d = readings["resistance_1d"]
    trend_ok = (
        trend_1d in ("up", "consolidation")
        and bool(support_1d)
        and bool(resistance_1d)
    )

    candle = readings["candle"]
    previous = readings["previous_candle"]
    close = _number(candle.get("close"))
    engulfing_ok = _engulfing(candle, previous)
    at_support = close is not None and _in_zone(close, support_1d, pct)

    ranges = list(config.require("liquidity_heatmap_ranges"))
    liquidity = liquidity_evaluate(
        float(readings["support_1d_level"]),
        readings["liquidity"],
        config,
        ranges=ranges,
    )

    band_low = float(config.require("rsi_exact_1h_low"))
    band_high = float(config.require("rsi_exact_1h_high"))
    alt_low = float(config.require("rsi_exact_1h_alt_low"))
    alt_high = float(config.require("rsi_exact_1h_alt_high"))
    rsi_1h = _number(readings.get("rsi_1h"))
    rsi_30m = _number(readings.get("rsi_30m_latest"))
    rsi_ok = rsi_1h is not None and (
        band_low <= rsi_1h <= band_high or alt_low <= rsi_1h <= alt_high
    )
    momentum_ok = (
        rsi_1h is not None and rsi_30m is not None and rsi_30m > rsi_1h
    )

    checks = [
        condition("gates_passed", "CF-01", "coin hunting pass and no Level 2/3 block",
                  {"coin_hunting_passed": bool(params.get("coin_hunting_passed")),
                   "caution_mode": params.get("caution_mode")}, gates_ok, time),
        condition("trend_1d_up_or_consolidation_with_sr", "PA-01",
                  "1D up or consolidation with recorded 1D support and resistance",
                  {"trend_1d": trend_1d, "support_1d": support_1d,
                   "resistance_1d": resistance_1d}, trend_ok, time),
        condition("bullish_engulfing_at_1d_support", "PA-02",
                  {"engulfing": "bullish 1H candle engulfing a bearish candle",
                   "support_1d": support_1d, "at_level_pct": pct},
                  {"candle": candle, "previous_candle": previous, "close": close},
                  engulfing_ok and at_support, time),
        condition("liquidity_12h_24h_48h", "PA-03",
                  {"ranges": ranges, "valid": True, "level": readings["support_1d_level"]},
                  {"valid": liquidity["valid"], "ranges": liquidity["data"]},
                  liquidity["valid"], time),
        condition("rsi_1h_exact_band", "PA-04",
                  {"band": [band_low, band_high], "alternate_band": [alt_low, alt_high],
                   "approximate_or_near_30": "not accepted"},
                  {"rsi_1h": readings.get("rsi_1h")}, rsi_ok, time),
        condition("momentum_30m_gt_1h", "PA-05", "30m RSI strictly greater than 1H RSI",
                  {"rsi_30m": readings.get("rsi_30m_latest"),
                   "rsi_1h": readings.get("rsi_1h")}, momentum_ok, time),
    ]
    passed = all(item["passed"] for item in checks)

    band_status = config.status(E3_RSI_CONFIG_KEY)
    open_note = (
        f"OPEN — not implemented: exact 1D RSI band (config {E3_RSI_CONFIG_KEY}, "
        f"status {band_status}); the {config.require('rsi_near_30_low')}-"
        f"{config.require('rsi_near_30_high')} band was dropped (Q-06)."
    )
    e2_checks = [
        "1D up or consolidation (PA-01)",
        "1D support and resistance (NR-06)",
        "4H chart (PA-06)",
        "bullish engulfing on 4H (PA-06)",
        f"4H RSI {config.require('rsi_exact_4h_low')}-{config.require('rsi_exact_4h_high')} "
        "exactly (PA-06, NR-08)",
        "2H RSI strictly greater than 4H RSI (PA-06)",
        "liquidity valid at 12h, 24h and 48h (PA-03, NR-13)",
    ]
    e3_checks = [
        "1D up or consolidation (PA-01)",
        "1D support and resistance (NR-06)",
        "bullish engulfing on 1D (PA-07)",
        "liquidity valid at 12h, 24h and 48h (PA-03, NR-13)",
        "4H RSI strictly greater than 1D RSI (PA-07)",
        open_note,
    ]
    watch_levels: list[dict[str, Any]] = []
    if readings.get("e2_support") is not None:
        watch_levels.append({
            "label": "E2", "price": float(readings["e2_support"]), "timeframe": "4H",
            "checks": e2_checks,
        })
    if readings.get("e3_support") is not None:
        watch_levels.append({
            "label": "E3", "price": float(readings["e3_support"]), "timeframe": "1D",
            "checks": e3_checks,
        })

    reasoning = (
        f"PA-01: the recorded 1D trend is {trend_1d} with 1D support and resistance. "
        "PA-02: a bullish 1H engulfing candle closes in the recorded 1D support zone "
        "(NR-06, NR-07). "
        f"PA-03: liquidity is {'valid' if liquidity['valid'] else 'not valid'} on the "
        f"recorded {', '.join(ranges)} ranges. "
        f"PA-04: the recorded 1H RSI is {readings.get('rsi_1h')}; only the exact "
        f"{band_low}-{band_high} or {alt_low}-{alt_high} bands count. "
        f"PA-05: the recorded 30m RSI is {readings.get('rsi_30m_latest')} and the 1H RSI "
        f"is {readings.get('rsi_1h')}. {open_note} "
        "Reading extraction is OPEN — not implemented; every value is recorded page data."
    )
    return build_vote(
        config, task,
        worker=WORKER,
        rule_ids=RULE_IDS,
        conditions=checks,
        reasoning=reasoning,
        timeframes=["1D", "1H", "30m", "2H", "4H"],
        entry_price=close if passed else None,
        entry_rule="NR-16 — close of the confirming 1H candle",
        watch_levels=watch_levels,
        evidence=[
            {"type": "trend_and_zones_1d",
             "ref": str({"trend": trend_1d, "support": support_1d,
                         "resistance": resistance_1d})},
            {"type": "engulfing_1h_at_1d_support",
             "ref": str({"previous": previous, "candle": candle,
                         "support_1d": support_1d, "at_support": at_support})},
            {"type": "rsi_recorded",
             "ref": str({"rsi_1h": readings.get("rsi_1h"),
                         "rsi_30m": readings.get("rsi_30m_latest"),
                         "rsi_4h": readings.get("rsi_4h"),
                         "rsi_2h": readings.get("rsi_2h")})},
            {"type": "liquidity_heatmap_recorded", "ref": str(liquidity["data"])},
            {"type": "page_source", "ref": str(readings.get("source_ref", "recorded pages"))},
            info_evidence("extraction_status", EXTRACTION_STATUS),
        ],
        verdict="buy" if passed else "none",
    )
