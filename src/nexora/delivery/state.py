"""State shared by the dashboard, the notifier and the replayed run.

The state holds records only. It never confirms a signal and never calculates an
indicator: a signal is stored here only after the engine has validated it.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping

from ..config import Config
from ..delivery.events import (
    NEW_SIGNAL, NEWS_ALERT, SESSION_EXPIRED, EventBus,
)
from ..storage.stores import StoreSet

_OPEN_STATUSES = frozenset({"candidate", "voting", "confirmed", "active", "watching_dca"})


@dataclass
class DashboardState:
    """Everything the six pages need, backed by the recorded stores."""

    config: Config
    bus: EventBus = field(default_factory=EventBus)
    stores: StoreSet = field(default_factory=StoreSet)
    model_status: str = "No model self-test result is available. Signals are blocked."
    session_status: str = "No session problem recorded."
    session_problem: dict[str, Any] | None = None
    caution_mode: str = "normal"
    level3_active: bool = False
    paused: bool = False
    performance_report: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        self.paused = bool(self.config.require("manual_pause"))

    # --- published engine results -------------------------------------------
    def publish_signal(self, signal: Mapping[str, Any]) -> None:
        """Store a validated shadow signal and emit the dashboard/Telegram event."""
        record = dict(signal)
        self.stores.signals.put(str(record["signal_id"]), record)
        self.bus.publish(
            NEW_SIGNAL,
            signal_id=record["signal_id"],
            pair=record["pair"],
            style=record["style"],
            status=record["status"],
            disclaimer=record["disclaimer"],
        )

    def publish_news_alert(self, alert: Mapping[str, Any]) -> None:
        record = dict(alert)
        self.stores.news_alerts.put(str(record["alert_id"]), record)
        self.bus.publish(
            NEWS_ALERT,
            alert_id=record["alert_id"],
            level=record["level"],
            reason=record["reason"],
        )

    def withdraw_signal(self, signal_id: str) -> None:
        """Emit the withdrawal event after the lifecycle records the new state."""
        self.bus.publish("withdrawn_signal", signal_id=signal_id)

    # --- safety controls ----------------------------------------------------
    def report_session_problem(self, status: Mapping[str, Any]) -> None:
        """Record a session hurdle for the pop-up and the Telegram alert."""
        self.session_problem = dict(status)
        self.session_status = "Page use stopped after a session problem: " + str(
            status.get("reason", "unspecified reason")
        )
        self.bus.publish(SESSION_EXPIRED, **dict(status))

    def clear_session_problem(self) -> None:
        self.session_problem = None
        self.session_status = "No session problem recorded."

    def set_caution(self, mode: str, level3_active: bool = False) -> None:
        self.caution_mode = str(mode)
        self.level3_active = bool(level3_active)

    def set_paused(self, paused: bool) -> None:
        """Owner control: while on, no new signal is released."""
        self.paused = bool(paused)
        self.bus.publish("manual_pause", paused=self.paused)

    # --- page data ----------------------------------------------------------
    def live_signals(self) -> tuple[dict[str, Any], ...]:
        return tuple(
            record.value for record in self.stores.signals.replay()
            if record.value.get("status") == "confirmed"
        )

    def open_signals(self) -> tuple[dict[str, Any], ...]:
        return tuple(
            record.value for record in self.stores.signals.replay()
            if record.value.get("status") in _OPEN_STATUSES
        )

    def news_alerts(self) -> tuple[dict[str, Any], ...]:
        return tuple(record.value for record in self.stores.news_alerts.replay())

    def signal_detail(self, signal_id: str) -> dict[str, Any] | None:
        try:
            return dict(self.stores.signals.get(signal_id).value)
        except KeyError:
            return None

    def health(self) -> dict[str, Any]:
        """Key status only — names and presence, never a value or a secret."""
        names = tuple(self.config.require("secret_env_names"))
        return {
            "config_version": self.config.version,
            "model": self.model_status,
            "session": self.session_status,
            "keys": {str(name): "set" if os.environ.get(str(name)) else "not set" for name in names},
            "manual_pause": self.paused,
            "caution_mode": self.caution_mode,
            "level3_popup_sound": bool(self.config.require("level3_popup_sound")),
            "level3_active": self.level3_active,
        }

    def note_now(self) -> str:
        return datetime.now(timezone.utc).isoformat()
