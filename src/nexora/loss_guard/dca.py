"""The two DCA re-checks used by the Loss Guard (PA-06, PA-07, NR-08, NR-13).

TradingView is the analytical source of truth. This module only interprets
*recorded* readings supplied by the caller; it never calculates an indicator,
reads a page, relaxes a threshold or invents a value. A check passes only when
its recorded reading is fully true. A missing, stale or unreadable reading
makes the check false, so one failed check fails the whole DCA result.

The DCA-2 (1D) RSI band is OPEN — not implemented (Q-06 / OI-10 follow-up):
the old 27-33 band was dropped and the owner has not supplied an exact band.
That sub-check is therefore never marked passed and DCA-2 always fails closed.

Expected recorded reading keys (all values come from page readings, not code):
    data_time              shared UTC candle-close time, when available
    trend_1d               "up" or "consolidation"
    support_resistance_1d  True when the 1D lines are drawn
    chart_4h               True when converted to the 4H chart (DCA-1)
    engulfing_4h           True when a 4H engulfing candle exists (DCA-1)
    engulfing_1d           True when a 1D engulfing candle exists (DCA-2)
    rsi_4h                 recorded 4H RSI value (number)
    rsi_2h                 recorded 2H RSI value (number, DCA-1)
    rsi_1d                 recorded 1D RSI value (number, DCA-2)
    liquidity              map of each configured range (12h/24h/48h) to True
                           or to {"valid": True, ...}; every range is required
    stale                  True when the readings are stale (fail closed)
    session_problem        truthy when the page could not be read (fail closed)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from ..config import Config

DCA1_RULE_IDS: tuple[str, ...] = ("PA-06", "NR-08", "NR-13")
DCA2_RULE_IDS: tuple[str, ...] = ("PA-07", "NR-08", "NR-13")

# The exact phrase used for the undecided 1D RSI band. Do not shorten or soften.
OPEN_TEXT = "OPEN — not implemented"

_UP_OR_CONSOLIDATION = frozenset({"up", "consolidation"})


@dataclass(frozen=True)
class DcaResult:
    """Outcome of one DCA check list; every check must be fully true."""

    passed: bool
    checks: tuple[dict[str, Any], ...]
    reason: str
    rule_ids: tuple[str, ...]


def _check(
    name: str,
    rule_id: str,
    required: str,
    actual: Any,
    passed: bool,
    data_time: str,
) -> dict[str, Any]:
    return {
        "name": name,
        "rule_id": rule_id,
        "required": required,
        "actual": actual,
        "passed": bool(passed),
        "data_time": data_time,
    }


def _number(value: Any) -> float | None:
    """Return a finite number, or None. Booleans are not numbers here."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def _data_time(readings: Mapping[str, Any]) -> str:
    return str(readings.get("data_time", ""))


def _readable(readings: Mapping[str, Any]) -> bool:
    """Stale data or a session problem can never produce a buy."""
    return not bool(readings.get("stale")) and not bool(readings.get("session_problem"))


def _trend_ok(value: Any) -> bool:
    return str(value or "").strip().lower() in _UP_OR_CONSOLIDATION


def _liquidity(
    readings: Mapping[str, Any], config: Config, data_time: str
) -> dict[str, Any]:
    """All configured heatmap ranges must be recorded and valid (NR-13)."""
    ranges = [str(item) for item in config.require("liquidity_heatmap_ranges")]
    recorded = readings.get("liquidity")
    present = recorded if isinstance(recorded, Mapping) else {}
    details: dict[str, Any] = {}
    valid = bool(present)
    for name in ranges:
        item = present.get(name)
        if isinstance(item, Mapping):
            ok = item.get("valid") is True
        else:
            ok = item is True
        details[name] = ok
        valid = valid and ok
    # The name is a label; the required ranges themselves come from config.
    required = "liquidity valid at " + ", ".join(ranges) + " (NR-13)"
    return _check(
        "Liquidity at the configured ranges", "NR-13", required, details, valid, data_time
    )


def _failed_names(checks: tuple[dict[str, Any], ...]) -> list[str]:
    return [str(item["name"]) for item in checks if not item["passed"]]


def check_dca1(readings: Mapping[str, Any], config: Config) -> DcaResult:
    """PA-06: the seven-point 4H DCA-1 check. All seven must be fully true."""
    data_time = _data_time(readings)
    checks: list[dict[str, Any]] = [
        _check(
            "1D trend up or consolidation", "PA-06",
            "1D trend is up or in consolidation",
            readings.get("trend_1d"), _trend_ok(readings.get("trend_1d")), data_time,
        ),
        _check(
            "1D support and resistance lines drawn", "PA-06",
            "support and resistance lines are drawn on the 1D chart",
            readings.get("support_resistance_1d"),
            readings.get("support_resistance_1d") is True, data_time,
        ),
        _check(
            "Converted to the 4H chart", "PA-06",
            "the chart is converted to the 4H timeframe",
            readings.get("chart_4h"), readings.get("chart_4h") is True, data_time,
        ),
        _check(
            "Engulfing candle on the 4H chart", "PA-06",
            "a bullish engulfing candle is present on the 4H chart",
            readings.get("engulfing_4h"), readings.get("engulfing_4h") is True, data_time,
        ),
    ]

    low = float(config.require("rsi_exact_4h_low"))
    high = float(config.require("rsi_exact_4h_high"))
    rsi_4h = _number(readings.get("rsi_4h"))
    checks.append(_check(
        "4H RSI within the exact band", "NR-08",
        f"4H RSI exactly between {low:g} and {high:g} (inclusive)",
        rsi_4h, rsi_4h is not None and low <= rsi_4h <= high, data_time,
    ))

    rsi_2h = _number(readings.get("rsi_2h"))
    checks.append(_check(
        "2H RSI above 4H RSI", "PA-06",
        "2H RSI is strictly greater than 4H RSI; equal is false",
        {"rsi_2h": rsi_2h, "rsi_4h": rsi_4h},
        rsi_2h is not None and rsi_4h is not None and rsi_2h > rsi_4h, data_time,
    ))

    checks.append(_liquidity(readings, config, data_time))

    result_checks = tuple(checks)
    expected = int(config.require("dca_check_4h_points"))
    if expected != len(result_checks):
        return DcaResult(
            False, result_checks,
            f"The configured DCA-1 check count ({expected}) does not match the "
            "documented seven-point check list; no DCA buy is allowed.",
            DCA1_RULE_IDS,
        )
    if not _readable(readings):
        return DcaResult(
            False, result_checks,
            "The recorded DCA-1 readings are stale or unreadable; no buy instruction.",
            DCA1_RULE_IDS,
        )
    failed = _failed_names(result_checks)
    if failed:
        return DcaResult(
            False, result_checks,
            "DCA-1 is not fully true: " + ", ".join(failed) + ". Skip the DCA buy.",
            DCA1_RULE_IDS,
        )
    return DcaResult(
        True, result_checks,
        "All seven DCA-1 checks are fully true on the recorded readings. "
        "DCA-1 may be considered; no order is placed.",
        DCA1_RULE_IDS,
    )


def check_dca2(readings: Mapping[str, Any], config: Config) -> DcaResult:
    """PA-07: the six-point 1D DCA-2 check.

    The numeric 1D RSI band is OPEN — not implemented, so this function always
    fails closed. E3 may be drafted as information, never as a validated buy.
    """
    data_time = _data_time(readings)
    checks: list[dict[str, Any]] = [
        _check(
            "1D trend up or consolidation", "PA-07",
            "1D trend is up or in consolidation",
            readings.get("trend_1d"), _trend_ok(readings.get("trend_1d")), data_time,
        ),
        _check(
            "1D support and resistance lines drawn", "PA-07",
            "support and resistance lines are drawn on the 1D chart",
            readings.get("support_resistance_1d"),
            readings.get("support_resistance_1d") is True, data_time,
        ),
        _check(
            "Engulfing candle on the 1D chart", "PA-07",
            "a bullish engulfing candle is present on the 1D chart",
            readings.get("engulfing_1d"), readings.get("engulfing_1d") is True, data_time,
        ),
    ]

    checks.append(_liquidity(readings, config, data_time))

    # The former 27-33 band was dropped. These config values are recorded here
    # only as context for the OPEN sub-check; they are NOT used as a band.
    dropped_low = config.require("rsi_near_30_low")
    dropped_high = config.require("rsi_near_30_high")
    checks.append(_check(
        "1D RSI near 30", "NR-08",
        f"{OPEN_TEXT}: no exact 1D RSI band was supplied; the former "
        f"{dropped_low}-{dropped_high} values are not used as a band",
        {"rsi_1d": readings.get("rsi_1d"), "band_status": OPEN_TEXT},
        False, data_time,
    ))

    rsi_4h = _number(readings.get("rsi_4h"))
    rsi_1d = _number(readings.get("rsi_1d"))
    checks.append(_check(
        "4H RSI above 1D RSI", "PA-07",
        "4H RSI is strictly greater than 1D RSI; equal is false",
        {"rsi_4h": rsi_4h, "rsi_1d": rsi_1d},
        rsi_4h is not None and rsi_1d is not None and rsi_4h > rsi_1d, data_time,
    ))

    result_checks = tuple(checks)
    expected = int(config.require("dca_check_1d_points"))
    if expected != len(result_checks):
        return DcaResult(
            False, result_checks,
            f"The configured DCA-2 check count ({expected}) does not match the "
            "documented six-point check list; no DCA buy is allowed.",
            DCA2_RULE_IDS,
        )
    return DcaResult(
        False, result_checks,
        "DCA-2 is unavailable: the 1D RSI band is " + OPEN_TEXT + ". "
        "Skip the DCA-2 buy until the owner supplies an exact band. "
        "E3 is information only and is never a validated buy.",
        DCA2_RULE_IDS,
    )
