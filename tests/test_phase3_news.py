"""Phase 3 News Watch service — AT-09, AT-10, AT-11, AT-12 (recorded fixtures)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import pytest

from conftest import AS_OF, load_fixture, make_task, recorded_vote
from nexora.browser.session import SessionProblem
from nexora.config import Config
from nexora.delivery.events import NEWS_ALERT, SESSION_EXPIRED, EventBus
from nexora.delivery.state import DashboardState
from nexora.gates import NewsWatchdog
from nexora.news import NewsWatchService
from nexora.orchestrator.confirmation import Confirmation
from nexora.signals import ShadowLifecycle, SignalEngine
from nexora.storage import StoreSet

START = datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc)


class TimeMachine:
    def __init__(self, start: datetime = START) -> None:
        self.current = start

    def __call__(self) -> datetime:
        return self.current

    def advance(self, **kwargs: float) -> None:
        self.current += timedelta(**kwargs)


class RecordingNotifier:
    """Stands in for the delivery notifier; records, never sends."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def send(self, kind: str, payload: dict[str, Any] | None = None,
             **kwargs: Any) -> None:
        self.calls.append((kind, payload if payload is not None else kwargs))

    def of_kind(self, kind: str) -> list[dict[str, Any]]:
        return [payload for name, payload in self.calls if name == kind]


@dataclass
class Rig:
    service: NewsWatchService
    watchdog: NewsWatchdog
    state: DashboardState
    bus: EventBus
    notifier: RecordingNotifier
    clock: TimeMachine


def _rig(config: Config, clock: TimeMachine | None = None) -> Rig:
    clock = clock or TimeMachine()
    bus = EventBus(now=clock)
    state = DashboardState(config, bus=bus)
    watchdog = NewsWatchdog(config, now=clock)
    notifier = RecordingNotifier()
    service = NewsWatchService(config, watchdog, state, notifier=notifier, now=clock)
    return Rig(service, watchdog, state, bus, notifier, clock)


def _classifier(level: int, scope: str, category: str = "hack_or_exploit"):
    def classify(headline: dict[str, Any]) -> dict[str, Any]:
        return {
            "level": level,
            "scope": scope,
            "category": category,
            "reason": "Recorded classification, not a statement of market fact.",
            "confidence": 0.9,
        }
    return classify


def _open_signals(config: Config, stores: StoreSet) -> None:
    listings = load_fixture("phase1", "listings.json")
    workers = ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")
    for pair in ("BTCUSDT", "ETHUSDT"):
        votes = [recorded_vote(worker, pair=pair, price=100) for worker in workers]
        built = SignalEngine(config, now=lambda: AS_OF).build(
            Confirmation(True, "scalp", tuple(votes), "confirmed"), listings, AS_OF
        )
        assert built.ok is True
        stores.signals.put(built.signal["signal_id"], built.signal)


def test_at09_level2_blocks_one_coin_and_marks_only_its_open_signals(phase_config):
    rig = _rig(phase_config)
    created = rig.service.tick([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin"))

    assert len(created) == 1
    assert rig.watchdog.blocked_coins() == frozenset({"BTC"})
    assert rig.service.allows_signal("BTCUSDT") is False
    assert rig.service.allows_signal("ETHUSDT") is True
    assert rig.state.caution_mode == "level_2_coin_blocked"
    # The state method is the only NEWS_ALERT bus path: one alert, one event.
    assert len(rig.bus.of_kind(NEWS_ALERT)) == 1
    assert rig.notifier.of_kind(NEWS_ALERT)[0]["url"] == "https://example.invalid/news/1"

    stores = StoreSet()
    _open_signals(phase_config, stores)
    changed = ShadowLifecycle(phase_config).mark_blocked_by_news(
        stores.signals, rig.watchdog.blocked_coins(), at=AS_OF
    )
    assert len(changed) == 1
    assert stores.signals.get(changed[0]).value["pair"] == "BTCUSDT"
    assert stores.signals.get(changed[0]).value["status"] == "blocked_by_news"
    eth = [record for record in stores.signals.all() if record.value["pair"] == "ETHUSDT"][0]
    assert eth.value["status"] == "confirmed"


def test_at10_level3_pauses_all_until_owner_clears_with_app_and_telegram_events(config):
    rig = _rig(config)
    created = rig.service.tick([load_fixture("phase1", "headlines.json")[2]], _classifier(3, "market"))

    assert len(created) == 1
    assert rig.state.level3_active is True
    assert rig.state.caution_mode == "level_3_paused"
    assert rig.service.allows_signal("BTCUSDT") is False
    assert rig.service.allows_signal("ETHUSDT") is False
    assert len(rig.bus.of_kind(NEWS_ALERT)) == 1
    note = rig.notifier.of_kind(NEWS_ALERT)[0]
    assert note["level"] == 3
    assert note["popup_sound"] is True  # APPROVED level3_popup_sound flag, default on
    tasks = [make_task("method-hidden-bullish", pair=p) for p in ("BTCUSDT", "ETHUSDT")]
    assert all(t["params"]["caution_mode"] == "level_3_paused" for t in rig.service.apply_caution(tasks))

    # The system never clears Level 3 by itself, even after the Level 2 timeout.
    rig.clock.advance(hours=24)
    rig.service.tick([], _classifier(1, "coin"))
    assert rig.watchdog.level3_active is True
    assert rig.state.level3_active is True
    assert rig.service.allows_signal("BTCUSDT") is False
    assert not [a for a in rig.watchdog.alerts if a["level"] == 3 and a.get("cleared_by")]

    rig.service.owner_clear_level3()  # owner action only
    assert rig.watchdog.level3_active is False
    assert rig.state.level3_active is False
    assert rig.service.allows_signal("BTCUSDT") is True


def test_at11_duplicate_headline_creates_no_second_alert(config):
    rig = _rig(config)
    headlines = load_fixture("phase1", "headlines.json")

    first = rig.service.tick(headlines, _classifier(2, "coin"))
    assert len(first) == 2
    assert any(event["type"] == "duplicate_headline" for event in rig.watchdog.events)
    assert len(rig.bus.of_kind(NEWS_ALERT)) == 2

    rig.clock.advance(minutes=6)
    assert rig.service.tick(headlines, _classifier(2, "coin")) == []
    assert len(rig.bus.of_kind(NEWS_ALERT)) == 2
    assert len(rig.notifier.of_kind(NEWS_ALERT)) == 2


def test_at12_session_problem_reports_events_and_stops_workers(config):
    rig = _rig(config)
    problem = SessionProblem("TradingView", "login wall")

    with pytest.raises(SessionProblem) as raised:
        rig.service.handle_session_problem(problem)

    assert raised.value is problem
    assert rig.watchdog.session_blocked is True
    assert rig.state.session_problem == problem.as_status()
    assert len(rig.bus.of_kind(SESSION_EXPIRED)) == 1
    assert rig.notifier.of_kind(SESSION_EXPIRED)[0]["site"] == "TradingView"
    assert rig.state.caution_mode == "level_3_paused"
    assert rig.service.allows_signal("BTCUSDT") is False
    tasks = [make_task("method-hidden-bullish", pair=p) for p in ("BTCUSDT", "ETHUSDT")]
    assert all(t["params"]["caution_mode"] == "level_3_paused" for t in rig.service.apply_caution(tasks))

    # No read, no guessed headline, no bypass of the hurdle.
    assert rig.service.tick([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin")) == []
    assert rig.watchdog.alerts == ()
    assert len(rig.bus.of_kind(NEWS_ALERT)) == 0
    assert any(event["type"] == "news_read_blocked" for event in rig.watchdog.events)


def test_caution_is_broadcast_per_pair_without_mutating_tasks(config):
    rig = _rig(config)
    rig.service.tick([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin"))
    tasks = [
        make_task("method-hidden-bullish", pair=pair, task_id=f"T{index}")
        for index, pair in enumerate(("BTCUSDT", "ETHUSDT", "SOLUSDT"))
    ]

    prepared = rig.service.apply_caution(tasks)
    assert [task["params"]["caution_mode"] for task in prepared] == [
        "level_2_coin_blocked", "normal", "normal"
    ]
    assert all(task["caution_mode"] == task["params"]["caution_mode"] for task in prepared)
    assert all(task["params"]["caution_mode"] == "normal" for task in tasks)  # copies only


def test_should_run_is_immediate_then_uses_config_interval(config):
    clock = TimeMachine()
    rig = _rig(config, clock)
    assert rig.service.should_run(None) is True

    rig.service.tick([], _classifier(1, "coin"))
    assert rig.service.last_run == clock()
    assert rig.service.should_run(clock()) is False
    clock.advance(minutes=4)
    assert rig.service.should_run(rig.service.last_run) is False
    clock.advance(minutes=1)
    assert rig.service.should_run(rig.service.last_run) is True

    ten_minutes = config.overlay({"news_interval_minutes": 10})
    other = _rig(ten_minutes, clock)
    other.service.tick([], _classifier(1, "coin"))
    clock.advance(minutes=9)
    assert other.service.should_run(other.service.last_run) is False
    clock.advance(minutes=1)
    assert other.service.should_run(other.service.last_run) is True


def test_run_batches_skips_batches_before_the_interval(config):
    clock = TimeMachine()
    rig = _rig(config, clock)
    headlines = load_fixture("phase1", "headlines.json")

    results = rig.service.run_batches([[headlines[0]], [headlines[0]]], _classifier(1, "coin"))
    assert len(results[0]) == 1
    assert results[1] == []  # skipped without reading the duplicate
    assert not [event for event in rig.watchdog.events if event["type"] == "duplicate_headline"]

    clock.advance(minutes=5)
    later = rig.service.run_batches([[headlines[2]]], _classifier(1, "coin"))
    assert len(later[0]) == 1


def test_level1_is_a_caution_note_not_a_market_fact(config):
    rig = _rig(config)
    created = rig.service.tick([load_fixture("phase1", "headlines.json")[2]], _classifier(1, "coin"))

    assert created[0]["reason"].startswith("System classification, not a statement of market fact.")
    assert rig.state.caution_mode == "level_1_watch"
    assert rig.service.allows_signal("BTCUSDT") is True  # information only, no block
    assert "not a statement of market fact" in rig.bus.of_kind(NEWS_ALERT)[0].payload["reason"]
    assert "not a statement of market fact" in rig.notifier.of_kind(NEWS_ALERT)[0]["reason"]


def test_nr26_level2_timeout_restarts_on_later_related_headline(config):
    rig = _rig(config)
    headlines = load_fixture("phase1", "headlines.json")
    related = load_fixture("phase1", "headlines_related.json")

    rig.service.tick([headlines[0]], _classifier(2, "coin"))
    rig.clock.advance(hours=1)
    rig.service.tick(related, _classifier(1, "coin"))  # any level restarts the wait
    rig.clock.advance(hours=5)
    rig.service.tick([], _classifier(1, "coin"))
    assert rig.watchdog.blocked_coins() == frozenset({"BTC"})

    rig.clock.advance(hours=1)
    rig.service.tick([], _classifier(1, "coin"))
    assert rig.watchdog.blocked_coins() == frozenset()
    cleared = [a for a in rig.watchdog.alerts if a["level"] == 2 and a.get("cleared_by") == "timeout"]
    assert len(cleared) == 1
