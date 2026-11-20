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


# --- Phase 1 recorded fixtures -------------------------------------------------

AS_OF = datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc)

SCALP_READINGS = {
    "method-hidden-bullish": {
        "data_time": AS_OF.isoformat(),
        "pivot_lows": [
            {"price": 100, "rsi": 30, "close": 101},
            {"price": 95, "rsi": 35, "close": 96},
        ],
        "rsi_30m_latest": 40, "rsi_1h_latest": 35, "bars_between_pivots": 5,
        "e2_support": 92, "e3_support": 88,
    },
    "method-support-rsi": {
        "data_time": AS_OF.isoformat(), "price": 100,
        "support_zone": {"low": 99, "high": 101}, "rsi_support_chart": 30,
        "rsi_4h": 31, "rsi_1h": 31, "confirm_close": 100,
    },
    "method-engulfing-candle": {
        "data_time": AS_OF.isoformat(), "price": 99.0,
        "demand_zone": {"low": 98, "high": 99},
        "candle": {"open": 99, "close": 101},
        "previous_candle": {"open": 100.5, "close": 99.5},
        "resistance": 110, "confirm_close": 101, "uptrend": True,
    },
}


def make_task(worker: str, pair: str = "BTCUSDT", market: str = "spot",
              task_id: str = "T0", scan_id: str = "SCAN-1") -> dict:
    return {
        "task_id": task_id, "scan_id": scan_id, "worker": worker, "pair": pair,
        "market": market, "as_of": AS_OF.isoformat(),
        "deadline": "2026-11-20T00:45:00+00:00",  # recorded task deadline, not a vote TTL rule
        "caution_mode": "normal",
        "params": {"coin_hunting_passed": True, "caution_mode": "normal"},
    }


def recorded_vote(worker: str, pair: str = "BTCUSDT", market: str = "spot",
                  style: str = "scalp", direction: str = "long",
                  price: float = 100.0, scan_id: str = "SCAN-1",
                  passed: bool = True, verdict: str | None = None,
                  conditions: list[dict] | None = None,
                  timeframes: list[str] | None = None) -> dict:
    """A schema-valid vote built from recorded data (no live readings)."""
    from nexora.config import load_config

    cfg = load_config()
    return {
        "vote_id": f"V-{worker}-{pair}",
        "scan_id": scan_id,
        "worker": worker,
        "skill_version": cfg.version,
        "pair": pair,
        "market": market,
        "direction": direction,
        "style": style,
        "timeframes": timeframes or ["1H"],
        # A futures short votes ``sell``; the default stays ``buy`` so every
        # existing spot fixture is unchanged (CF-05, CF-06).
        "verdict": verdict or ("sell" if direction == "short" else "buy"),
        "conditions": conditions if conditions is not None else [{
            "name": "gates_passed", "rule_id": "CF-01",
            "required": "coin hunting pass and no Level 2/3 block",
            "actual": {"coin_hunting_passed": True, "caution_mode": "normal"},
            "passed": True, "data_time": AS_OF.isoformat(),
        }],
        "rule_ids": ["CF-06", "CF-07"],
        "reasoning": "Recorded fixture: the documented condition is fully true.",
        "entry": {"price": price, "rule": "NR-16 recorded fixture entry"},
        "evidence": [{"type": "recorded_reading", "ref": f"{pair} @ {AS_OF.isoformat()}"}],
        "created_at": AS_OF.isoformat(),
        "valid_until": "2026-11-20T01:00:00+00:00",
        "watch_levels": (
            [
                {"label": "E2", "price": price * 0.92, "timeframe": "4H",
                 "checks": ["DCA-1 7-point support check (PR-02)"]},
                {"label": "E3", "price": price * 0.88, "timeframe": "1D",
                 "checks": ["DCA-2 6-point support check (PR-03)"]},
            ] if passed else []
        ),
    }


@pytest.fixture
def phase_config():
    """Flags enabled for AT-02; the engulfing timeframe is supplied for fixtures."""
    return load_config().overlay({
        "methods.scalp.support_rsi.enabled": "enabled",
        "methods.scalp.engulfing.enabled": "enabled",
        "method.engulfing.uptrend_timeframe": "1H",
    })


@pytest.fixture
def scalp_votes(phase_config):
    from nexora.workers import WORKERS

    votes = []
    for index, (name, fn) in enumerate(WORKERS.items()):
        vote = fn(make_task(name, task_id=f"T{index}"), SCALP_READINGS[name], phase_config)
        if vote is not None and vote["verdict"] == "buy":
            votes.append(vote)
    return votes


@pytest.fixture
def listings():
    return load_fixture("phase1", "listings.json")

