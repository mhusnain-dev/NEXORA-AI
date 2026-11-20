"""Cache of slow fields with the read time recorded (docs/06).

The caller supplies the maximum age; this module invents no time-to-live.
"""

from __future__ import annotations

from collections.abc import Callable, Hashable
from dataclasses import dataclass
from typing import Any

from .errors import DataUnavailable, StaleData


@dataclass(frozen=True)
class CachedValue:
    value: Any
    read_time: float
    source: str


class FieldCache:
    """Store values with their read time; refuse stale or missing entries."""

    def __init__(self, clock: Callable[[], float], source: str) -> None:
        self._clock = clock
        self._source = source
        self._entries: dict[Hashable, CachedValue] = {}

    def put(self, key: Hashable, value: Any) -> CachedValue:
        entry = CachedValue(value=value, read_time=self._clock(), source=self._source)
        self._entries[key] = entry
        return entry

    def get(self, key: Hashable, max_age_seconds: float | None = None) -> CachedValue:
        entry = self._entries.get(key)
        if entry is None:
            raise DataUnavailable(f"no cached value for {key!r}")
        if max_age_seconds is not None:
            if self._clock() - entry.read_time > max_age_seconds:
                raise StaleData(f"cached value for {key!r} is older than allowed")
        return entry

    def clear(self) -> None:
        self._entries.clear()
