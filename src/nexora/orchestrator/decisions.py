"""Plain-English decision log (Q-31 part A).

There is deliberately no schema and no `schemas/decision_log.schema.json`.
This is separate from the structured trading recommendation (CF-11).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable


@dataclass(frozen=True)
class Decision:
    scan_id: str
    reason: str
    pair: str | None
    worker: str | None
    at: datetime


class DecisionLog:
    def __init__(self, now: Callable[[], datetime] | None = None,
                 on_record: Callable[[dict[str, Any]], None] | None = None) -> None:
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._on_record = on_record
        self._entries: list[Decision] = []

    def record(self, scan_id: str, reason: str, pair: str | None = None,
               worker: str | None = None) -> Decision:
        text = str(reason).strip()
        if not text:
            raise ValueError("a decision needs a plain-English reason")
        entry = Decision(scan_id, text, pair, worker, self._now())
        self._entries.append(entry)
        if self._on_record:
            self._on_record({
                "scan_id": scan_id,
                "reason": text,
                "pair": pair,
                "worker": worker,
                "at": entry.at.isoformat(),
            })
        return entry

    @property
    def entries(self) -> tuple[Decision, ...]:
        return tuple(self._entries)

    def for_scan(self, scan_id: str) -> tuple[Decision, ...]:
        return tuple(item for item in self._entries if item.scan_id == scan_id)

    def reasons(self, scan_id: str) -> tuple[str, ...]:
        return tuple(item.reason for item in self.for_scan(scan_id))
