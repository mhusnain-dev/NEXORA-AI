"""Shared fixtures. All data comes from recorded files under tests/fixtures."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from nexora.config import load_config

FIXTURES = Path(__file__).with_name("fixtures")


def load_fixture(*parts: str):
    path = FIXTURES.joinpath(*parts)
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def config():
    return load_config()


@pytest.fixture
def fake_clock():
    class Clock:
        def __init__(self, start: float = 0.0) -> None:
            self.now = start

        def __call__(self) -> float:
            return self.now

        def advance(self, seconds: float) -> None:
            self.now += seconds

    return Clock()


@pytest.fixture
def as_of_0030() -> datetime:
    return datetime(2026, 11, 17, 0, 30, tzinfo=timezone.utc)


class FixtureTransport:
    """Return a recorded document by path; no network access."""

    def __init__(self, documents: dict[str, object]) -> None:
        self.documents = documents
        self.calls: list[tuple[str, dict | None]] = []

    def get(self, path: str, params: dict | None = None):
        self.calls.append((path, params))
        if path not in self.documents:
            raise AssertionError(f"unexpected fixture path: {path}")
        return self.documents[path]
