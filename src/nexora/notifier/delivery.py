"""Notifier delivery to the web app, Telegram and the Discord fallback.

Signals only: this layer sends messages after the engine has produced an event;
it never votes, confirms, places an order or relaxes a check. An event counts as
delivered only when the app (event bus) AND Telegram both confirm success.
Telegram is attempted once and retried exactly ``telegram_send_retries`` times
(NR-27), with no invented backoff. If it still fails, a Discord transport is
given a separate plain-English fallback message (NW-07). No secret name's value
is ever logged, stored in an event payload, or read before send time.
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any, Mapping, Protocol, runtime_checkable

from ..config import Config
from ..delivery.events import (
    BLIND_TRADE_STEP,
    SYSTEM_ERROR,
    EventBus,
)
from .messages import (
    KNOWN_KINDS,
    InvalidCandleCloseError,
    UnknownKindError,
    build,
)

FALLBACK_REASON = (
    "Telegram delivery failed, so this alert is being sent here instead."
)

_APP = "app"
_TELEGRAM = "telegram"
_DISCORD = "discord"


@runtime_checkable
class Transport(Protocol):
    """An injected sender. Return True on success; an exception means failure."""

    def send(self, text: str) -> bool: ...  # pragma: no cover - protocol


class Notifier:
    """Deliver one accepted event to the app and Telegram, with NW-07 fallback."""

    def __init__(
        self,
        config: Config,
        telegram: Transport,
        bus: EventBus,
        discord: Transport | None = None,
        logger: logging.Logger | None = None,
        now: Any = None,
    ) -> None:
        self._config = config
        self._telegram = telegram
        self._discord = discord
        self._bus = bus
        self._logger = logger if logger is not None else logging.getLogger("nexora.notifier")
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._sequence = 0
        self._seen_steps: set[tuple[Any, ...]] = set()

    # --- helpers -------------------------------------------------------------
    def _moment(self) -> datetime:
        moment = self._now()
        if not isinstance(moment, datetime):
            return datetime.now(timezone.utc)
        if moment.tzinfo is None:
            return moment.replace(tzinfo=timezone.utc)
        return moment.astimezone(timezone.utc)

    def _event_id(self, kind: str) -> str:
        self._sequence += 1
        stamp = self._moment().strftime("%Y%m%dT%H%M%S%fZ")
        return f"EV-{kind}-{stamp}-{self._sequence}"

    def _secret_values(self) -> tuple[str, ...]:
        """Read configured secret *values* only at send time; never log them."""
        values: list[str] = []
        for name in self._config.require("secret_env_names"):
            value = os.environ.get(str(name))
            if value:
                values.append(value)
        return tuple(sorted(set(values), key=len, reverse=True))

    @staticmethod
    def _contains_secret(record: Mapping[str, Any], secrets: tuple[str, ...]) -> bool:
        if not secrets:
            return False
        body = json.dumps(record, sort_keys=True, default=str, ensure_ascii=False)
        return any(secret in body for secret in secrets)

    def _publish(self, kind: str, payload: dict[str, Any]) -> bool:
        try:
            return self._bus.publish(kind, **payload) is not None
        except Exception:  # noqa: BLE001 - a failed channel must not raise from send()
            self._logger.error("App delivery failed for %s.", kind)
            return False

    def _system_error(
        self,
        detail: str,
        event_id: str,
        rule_ids: tuple[str, ...] = ("NW-04",),
    ) -> None:
        self._publish(SYSTEM_ERROR, {
            "event_id": event_id,
            "detail": detail,
            "rule_ids": list(rule_ids),
        })
        self._logger.error("Delivery problem: %s", detail)

    # --- public API ----------------------------------------------------------
    def send(self, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Build, deliver and report one event. Never raises for delivery failure."""
        safe_kind = str(kind) if kind in KNOWN_KINDS else "unknown"
        event_id = self._event_id(safe_kind)
        moment = self._moment().isoformat()
        result: dict[str, Any] = {
            "kind": safe_kind,
            "event_id": event_id,
            "at": moment,
            "status": "rejected",
            "delivered": False,
            "delivery_results": [],
        }

        try:
            record = build(kind, payload, self._config)
        except UnknownKindError:
            self._system_error(
                "An unknown alert type was rejected; nothing was delivered.",
                event_id,
            )
            result["reason"] = "Unknown alert type; nothing was delivered."
            return result
        except InvalidCandleCloseError as exc:
            result["reason"] = str(exc)
            self._logger.warning("Step alert rejected before delivery: invalid candle close.")
            return result
        except Exception:  # noqa: BLE001 - an exception message may hold a secret
            self._system_error(
                "A message could not be built; nothing was delivered.",
                event_id,
            )
            result["reason"] = "The message could not be built; nothing was delivered."
            return result

        # BT-05: one alert per step touched at a candle close, never a stream.
        if record["kind"] == BLIND_TRADE_STEP:
            step_key = (
                record.get("pair"), record.get("step"), record.get("lot"),
                record.get("price"), record.get("data_time"),
            )
            if step_key in self._seen_steps:
                result["status"] = "duplicate_skipped"
                result["reason"] = "This step was already alerted at this candle close."
                return result
            self._seen_steps.add(step_key)

        if self._contains_secret(record, self._secret_values()):
            self._system_error(
                "A message was rejected before delivery because it contained a "
                "protected value.",
                event_id,
            )
            result["reason"] = "The message contained a protected value; nothing was delivered."
            return result

        result["text"] = record["text"]
        result["rule_ids"] = list(record["rule_ids"])
        result["numeric_rule_ids"] = list(record["numeric_rule_ids"])
        app_payload = {
            "event_id": event_id,
            "text": record["text"],
            "rule_ids": list(record["rule_ids"]),
            **{k: v for k, v in record.items()
               if k not in ("kind", "text", "rule_ids")},
        }
        app_ok = self._publish(record["kind"], app_payload)
        result["delivery_results"].append({
            "event_id": event_id,
            "channel": _APP,
            "status": "success" if app_ok else "failed",
            "attempts": 1,
        })

        retries = int(self._config.require("telegram_send_retries"))
        attempts = 0
        telegram_ok = False
        while attempts <= retries:
            attempts += 1
            try:
                telegram_ok = bool(self._telegram.send(record["text"]))
            except Exception:  # noqa: BLE001 - the exception text could hold a secret
                telegram_ok = False
            if telegram_ok:
                break
        result["delivery_results"].append({
            "event_id": event_id,
            "channel": _TELEGRAM,
            "status": "success" if telegram_ok else "failed",
            "attempts": attempts,
        })
        self._logger.info(
            "Telegram delivery: %s after %s attempt(s).",
            "ok" if telegram_ok else "failed",
            attempts,
        )

        if telegram_ok:
            result["status"] = "delivered" if app_ok else "partial"
            result["delivered"] = bool(app_ok)
            return result

        # NW-07: Telegram failed after the configured retry. The Discord message
        # is separate and explains, in plain English, why it appears there.
        fallback_reason = FALLBACK_REASON
        result["fallback_reason"] = fallback_reason
        if "NW-07" not in result["rule_ids"]:
            result["rule_ids"].append("NW-07")
        discord_text = f"{fallback_reason}\n\n{record['text']}"
        result["fallback_text"] = discord_text

        if self._discord is None:
            detail = (
                "Telegram delivery failed and no Discord fallback is configured. "
                "This alert was not delivered."
            )
            self._system_error(detail, event_id, ("NW-07", "NW-04"))
            result["status"] = "failed"
            result["reason"] = detail
            return result

        try:
            discord_ok = bool(self._discord.send(discord_text))
        except Exception:  # noqa: BLE001 - the exception text could hold a secret
            discord_ok = False
        result["delivery_results"].append({
            "event_id": event_id,
            "channel": _DISCORD,
            "status": "success" if discord_ok else "failed",
            "attempts": 1,
            "fallback_reason": fallback_reason,
        })
        if discord_ok:
            result["status"] = "fallback" if app_ok else "partial"
            result["reason"] = "Telegram delivery failed; the alert was sent via the fallback."
        else:
            detail = (
                "Telegram delivery failed and the Discord fallback also failed. "
                "This alert was not delivered."
            )
            self._system_error(detail, event_id, ("NW-07", "NW-04"))
            result["status"] = "failed"
            result["reason"] = detail
        return result
