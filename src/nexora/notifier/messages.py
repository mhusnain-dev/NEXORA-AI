"""Plain-English message bodies for support-notifier delivery.

This module is a pure builder: it reads recorded payloads and the single config
file, and returns a delivery record. It never sends, never creates a vote or
signal, and never invents a rule ID, threshold, endpoint or secret. Rule IDs are
from docs/11; the 15-minute UTC boundary is read from the single config through
the existing scan scheduler (NR-01), never hard-coded here.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from ..browser.session import SessionProblem
from ..config import Config
from ..delivery.events import (
    BLIND_TRADE_STEP,
    DCA_RESULT,
    NEWS_ALERT,
    NEW_SIGNAL,
    SESSION_EXPIRED,
    SYSTEM_ERROR,
    WITHDRAWN_SIGNAL,
)
from ..orchestrator.scheduler import ScanScheduler

KNOWN_KINDS = frozenset({
    NEW_SIGNAL, DCA_RESULT, NEWS_ALERT, WITHDRAWN_SIGNAL,
    SESSION_EXPIRED, SYSTEM_ERROR, BLIND_TRADE_STEP,
})


class UnknownKindError(ValueError):
    """The caller asked for a message kind the notifier does not support."""


class InvalidCandleCloseError(ValueError):
    """A step alert was not tied to a closed 15-minute UTC candle (BT-05)."""


def _field(payload: Mapping[str, Any], name: str) -> str:
    value = payload.get(name)
    return "" if value is None else str(value)


def _fields(payload: Mapping[str, Any], names: tuple[str, ...]) -> dict[str, Any]:
    """Copy only named, display-safe fields; never copy the whole payload."""
    result: dict[str, Any] = {}
    for name in names:
        if name in payload and payload[name] is not None:
            value = payload[name]
            result[name] = value if isinstance(value, (str, int, float, bool)) else str(value)
    return result


def _session_status(payload: Any, data: Mapping[str, Any]) -> dict[str, str]:
    """Use SessionProblem.as_status(), whether given an object or its status dict."""
    source = payload if hasattr(payload, "as_status") else data.get("problem")
    if hasattr(source, "as_status"):
        return {str(k): str(v) for k, v in source.as_status().items()}
    status = {name: _field(data, name) for name in ("site", "reason", "action")}
    if not status["site"] or not status["reason"]:
        raise ValueError("A session problem needs a site and a reason.")
    if not status["action"]:
        status["action"] = SessionProblem(status["site"], status["reason"]).as_status()["action"]
    return status


def _check_candle_close(data_time: str, config: Config) -> None:
    """Refuse a step alert unless its time is a closed 15-minute UTC boundary."""
    if not data_time:
        raise InvalidCandleCloseError("No step alert: a candle-close time is required.")
    try:
        moment = datetime.fromisoformat(data_time.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise InvalidCandleCloseError(
            "No step alert: the recorded time is not a valid UTC candle close."
        ) from exc
    if not ScanScheduler(config).is_scan_boundary(moment):
        raise InvalidCandleCloseError(
            "No step alert: the recorded time is not a 15-minute UTC candle close."
        )


def build(kind: str, payload: Any, config: Config) -> dict[str, Any]:
    """Build one delivery record for a known event kind.

    Returns ``kind``, ``text``, ``rule_ids``, ``numeric_rule_ids`` and only the
    named safe fields for that kind. Raises ``UnknownKindError`` for an unknown
    kind and ``InvalidCandleCloseError`` for an off-boundary step alert.
    """
    name = str(kind)
    if name not in KNOWN_KINDS:
        raise UnknownKindError("This alert type is not supported by the notifier.")

    data = dict(payload) if isinstance(payload, Mapping) else {}
    text = ""
    rule_ids: list[str] = []
    numeric_rule_ids: list[str] = []
    safe: dict[str, Any] = {}

    if name == NEW_SIGNAL:
        disclaimer = data.get("disclaimer") or config.require("signal_disclaimer")
        label = " ".join(part for part in (_field(data, "style"), _field(data, "pair")) if part)
        text = "New signal" + (f" for {label}" if label else "")
        if _field(data, "signal_id"):
            text += f" (id {_field(data, 'signal_id')})"
        text += "."
        if _field(data, "status"):
            text += f" Status: {_field(data, 'status')}."
        text += f"\n{disclaimer}"
        rule_ids = ["NW-04", "SY-07"]
        safe = _fields(data, ("signal_id", "pair", "style", "status"))
        safe["disclaimer"] = str(disclaimer)

    elif name == DCA_RESULT:
        decision = _field(data, "decision") or _field(data, "action")
        reason = _field(data, "reason")
        text = "DCA result"
        if _field(data, "signal_id"):
            text += f" for signal {_field(data, 'signal_id')}"
        if _field(data, "pair"):
            text += f" on {_field(data, 'pair')}"
        text += "."
        if decision:
            text += f" Decision: {decision}."
        if reason:
            text += f" {reason}"
        rule_ids = ["NW-04"]
        safe = _fields(data, ("signal_id", "pair", "decision", "reason", "as_of"))

    elif name == NEWS_ALERT:
        level = data.get("level")
        headline = _field(data, "headline")
        url = _field(data, "url") or _field(data, "link")
        prefix = f"Caution note (Level {level})" if level is not None else "Caution note"
        text = prefix + ", not a statement of market fact."
        if headline:
            text += f" Headline: {headline}."
        if url:
            text += f" Link: {url}."
        reason = _field(data, "reason")
        if reason:
            text += f" {reason}"
        rule_ids = ["NW-04"]
        safe = _fields(data, ("alert_id", "level", "headline", "reason"))
        if url:
            safe["url"] = url
        if level == 3:
            rule_ids.append("NW-06")
            text += " New signals are paused until the owner clears this alert."
            popup_sound = bool(config.require("level3_popup_sound"))
            safe["popup_with_sound"] = popup_sound
            if popup_sound:
                text += " The app shows a pop-up with sound."

    elif name == WITHDRAWN_SIGNAL:
        text = f"Signal {_field(data, 'signal_id')} was withdrawn." if _field(data, "signal_id") \
            else "A signal was withdrawn."
        reason = _field(data, "reason")
        text += f" Reason: {reason}." if reason else " No reason was supplied."
        rule_ids = ["NW-04"]
        safe = _fields(data, ("signal_id", "reason"))

    elif name == SESSION_EXPIRED:
        status = _session_status(payload, data)
        text = (
            f"Session problem on {status['site']}: {status['reason']} "
            f"{status['action']}"
        )
        rule_ids = ["NW-05", "SY-03"]
        safe = dict(status)

    elif name == SYSTEM_ERROR:
        detail = _field(data, "detail") or _field(data, "reason") \
            or "A system problem was recorded."
        text = f"System problem: {detail}"
        rule_ids = ["NW-04"]
        safe = _fields(data, ("detail", "component"))
        safe.setdefault("detail", detail)

    elif name == BLIND_TRADE_STEP:
        data_time = _field(data, "data_time") or _field(data, "candle_close")
        _check_candle_close(data_time, config)
        step = _field(data, "step")
        lot = _field(data, "lot")
        price = _field(data, "price")
        reason = _field(data, "reason")
        action = _field(data, "action")
        text = f"Blind-trade step {step}"
        if action:
            text += f": {action}"
        if lot:
            text += f" lot {lot}"
        if price:
            text += f" at price {price}"
        text += "."
        if data_time:
            text += f" Candle close: {data_time}."
        if reason:
            text += f" {reason}"
        text += " This is not a vote."
        rule_ids = ["BT-05", "CF-10"]
        numeric_rule_ids = ["NR-01"]
        safe = _fields(data, ("pair", "step", "lot", "action", "price", "data_time", "reason"))

    return {
        "kind": name,
        "text": text,
        "rule_ids": rule_ids,
        "numeric_rule_ids": numeric_rule_ids,
        **safe,
    }
