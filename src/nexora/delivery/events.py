"""Event bus and server-sent event frames for the private dashboard.

Every event is published by the engine or a safety service *after* the relevant
rule has passed. The UI only displays the event; it never confirms, relaxes or
recalculates a vote (SY-05, SY-07). No secret is part of an event payload.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

# Message kinds shared by the notifier and the dashboard. These are delivery
# channels, not trading rules: no new rule ID is invented for them.
NEW_SIGNAL = "new_signal"
DCA_RESULT = "dca_result"
NEWS_ALERT = "news_alert"
WITHDRAWN_SIGNAL = "withdrawn_signal"
SESSION_EXPIRED = "session_expired"
SYSTEM_ERROR = "system_error"
BLIND_TRADE_STEP = "blind_trade_step"


@dataclass(frozen=True)
class DeliveryEvent:
    kind: str
    at: str
    payload: dict[str, Any]

    def to_sse(self) -> str:
        """Return one text/event-stream frame (Q-21, APPROVED transport)."""
        body = json.dumps(
            {"kind": self.kind, "at": self.at, **self.payload},
            sort_keys=True,
            ensure_ascii=False,
            default=str,
        )
        return f"event: {self.kind}\ndata: {body}\n\n"


class EventBus:
    """An ordered, replayable record of delivery events."""

    def __init__(self, now: Any = None) -> None:
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._events: list[DeliveryEvent] = []

    def publish(self, kind: str, **payload: Any) -> DeliveryEvent:
        if not kind or not str(kind).strip():
            raise ValueError("an event needs a kind")
        moment = self._now()
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        event = DeliveryEvent(kind, moment.astimezone(timezone.utc).isoformat(), dict(payload))
        self._events.append(event)
        return event

    def all(self) -> tuple[DeliveryEvent, ...]:
        return tuple(self._events)

    def since(self, index: int) -> tuple[DeliveryEvent, ...]:
        """Events after ``index`` — used by an SSE subscriber, no refresh needed."""
        if index < 0:
            index = 0
        return tuple(self._events[index:])

    def drain(self, index: int) -> tuple[int, tuple[DeliveryEvent, ...]]:
        """Return the new cursor and the events after it."""
        return len(self._events), self.since(index)

    def of_kind(self, kind: str) -> tuple[DeliveryEvent, ...]:
        return tuple(event for event in self._events if event.kind == kind)


def sse_frame(event: DeliveryEvent) -> str:
    """Public helper so a web framework can stream frames unchanged."""
    return event.to_sse()


class Subscription:
    """Cursor over an EventBus; used by the SSE endpoint in tests and runtime."""

    def __init__(self, bus: EventBus) -> None:
        self._bus = bus
        self._cursor = len(bus.all())

    def next_frames(self) -> tuple[str, ...]:
        self._cursor, events = self._bus.drain(self._cursor)
        return tuple(sse_frame(event) for event in events)

    def next_events(self) -> tuple[DeliveryEvent, ...]:
        self._cursor, events = self._bus.drain(self._cursor)
        return events

    def __iter__(self) -> Iterator[DeliveryEvent]:
        return iter(self._bus.since(self._cursor))
