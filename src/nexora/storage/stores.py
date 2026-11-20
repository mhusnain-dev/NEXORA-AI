"""In-memory stores for every Phase 1 record (task A1).

Storage is injected into the pipeline so tests load recorded fixtures and never
touch a live system. Gate outputs and the validator report have no schema; the
five named JSON schemas are used for the records that do have one. The decision
log deliberately has no schema (Q-31 part A).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..schemas import validate

Clock = Callable[[], datetime]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class StoredRecord:
    key: str
    value: Any
    read_time: datetime
    source: str


class MemoryStore:
    """A replayable store keyed by a string."""

    def __init__(
        self,
        name: str,
        schema: str | None = None,
        clock: Clock = utc_now,
        source: str = "recorded-fixture",
    ) -> None:
        self.name = name
        self.schema = schema
        self._clock = clock
        self._source = source
        self._records: dict[str, StoredRecord] = {}

    def put(self, key: str, value: Any) -> StoredRecord:
        if self.schema is not None:
            validate(value, self.schema)
        record = StoredRecord(key, value, self._clock(), self._source)
        self._records[key] = record
        return record

    def get(self, key: str) -> StoredRecord:
        return self._records[key]

    def all(self) -> tuple[StoredRecord, ...]:
        return tuple(self._records.values())

    def load(self, records: Iterable[tuple[str, Any]]) -> None:
        for key, value in records:
            self.put(key, value)

    def load_fixture(self, path: str | Path) -> None:
        """Load ``[{"key": ..., "value": ...}, ...]`` from a recorded file."""
        document = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(document, list):
            raise ValueError(f"{path}: fixture must be a list of records")
        for item in document:
            self.put(item["key"], item["value"])

    def replay(self) -> Iterator[StoredRecord]:
        """Yield records in insertion order for deterministic replay."""
        yield from self._records.values()


class StoreSet:
    """All stores used by one scan run."""

    def __init__(self, clock: Clock = utc_now) -> None:
        self.scanner_runs = MemoryStore("scanner_runs", clock=clock)
        self.coin_hunting_cache = MemoryStore("coin_hunting_cache", clock=clock)
        self.news_alerts = MemoryStore("news_alerts", schema="news_alert", clock=clock)
        self.votes = MemoryStore("votes", schema="vote", clock=clock)
        self.signals = MemoryStore("signals", schema="signal", clock=clock)
        self.dedupe_history = MemoryStore("dedupe_history", clock=clock)
        self.validator_outcomes = MemoryStore("validator_outcomes", clock=clock)

    @property
    def all_stores(self) -> tuple[MemoryStore, ...]:
        return (
            self.scanner_runs,
            self.coin_hunting_cache,
            self.news_alerts,
            self.votes,
            self.signals,
            self.dedupe_history,
            self.validator_outcomes,
        )
