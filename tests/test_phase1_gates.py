"""Phase 1 gates — AT-01, AT-09, AT-10, AT-11, AT-12 (recorded fixtures)."""

from datetime import datetime, timedelta, timezone

import pytest

from nexora.browser.session import SessionProblem
from nexora.data.cache import FieldCache
from nexora.gates import CoinHuntingGate, NewsWatchdog
from nexora.orchestrator.confirmation import Confirmation
from nexora.signals import ShadowLifecycle, SignalEngine
from nexora.storage import StoreSet

from conftest import AS_OF, load_fixture, recorded_vote


class Clock:
    def __init__(self, start: float = 1_000_000.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now


def _coin_gate(config, records):
    clock = Clock()
    cache = FieldCache(clock, "recorded-fixture")
    gate = CoinHuntingGate(config, cache)
    for item in records:
        gate.refresh_cache(item["key"] + "USDT", item["value"])
    return gate, clock


def test_at01_coin_hunting_pass_and_60pct_circulating_fails(config):
    gate, _ = _coin_gate(config, load_fixture("phase1", "coin_hunting.json"))
    binance = frozenset({"PASSCOINUSDT", "LOWCIRCUSDT"})

    passed = gate.evaluate("PASSCOINUSDT", binance)
    assert passed.passed is True
    assert passed.reason == "pass"
    assert passed.failed_criteria == ()
    assert set(passed.values) == {
        "rank", "followers", "total_supply", "circulating_supply", "max_supply"
    }

    low_circ = gate.evaluate("LOWCIRCUSDT", binance)
    assert low_circ.passed is False
    assert "CH-04" in low_circ.failed_criteria

    bad_rank = gate.evaluate("BADRANKUSDT", frozenset({"BADRANKUSDT"}))
    assert "CH-01" in bad_rank.failed_criteria


def test_at01_or_c2_missing_field_fails_closed(config):
    gate, _ = _coin_gate(config, load_fixture("phase1", "coin_hunting.json"))
    result = gate.evaluate("NOFOLLOWERSUSDT", frozenset({"NOFOLLOWERSUSDT"}))
    assert result.passed is False
    assert result.reason == "data_unavailable"


def test_c3_stale_cache_fails_closed(config):
    gate, clock = _coin_gate(config, load_fixture("phase1", "coin_hunting.json"))
    clock.now += 25 * 3600  # older than the configured 24-hour refresh
    result = gate.evaluate("PASSCOINUSDT", frozenset({"PASSCOINUSDT"}))
    assert result.passed is False
    assert result.reason == "data_unavailable"


class TimeMachine:
    def __init__(self, start: datetime) -> None:
        self.current = start

    def __call__(self) -> datetime:
        return self.current

    def advance(self, **kwargs) -> None:
        self.current += timedelta(**kwargs)


def _classifier(level, scope, category="hack_or_exploit"):
    def classify(headline):
        return {
            "level": level, "scope": scope, "category": category,
            "reason": "Recorded classification, not a statement of market fact.",
            "confidence": 0.9,
        }
    return classify


def test_d3_and_at11_duplicate_headline_creates_no_second_alert(config):
    clock = TimeMachine(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    news = NewsWatchdog(config, now=clock)
    created = news.ingest(load_fixture("phase1", "headlines.json"), _classifier(2, "coin"))
    assert len(created) == 2  # the identical second headline was merged
    assert len(news.alerts) == 2
    assert any(event["type"] == "duplicate_headline" for event in news.events)


def test_at09_level2_blocks_only_named_coin(config):
    clock = TimeMachine(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    news = NewsWatchdog(config, now=clock)
    news.ingest([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin"))
    assert news.blocked_coins() == frozenset({"BTC"})
    assert news.allows_signal("BTCUSDT") is False
    assert news.allows_signal("ETHUSDT") is True
    assert news.caution_mode("BTCUSDT") == "level_2_coin_blocked"


def test_at09_level2_marks_open_signals_only_for_named_coin(phase_config):
    clock = TimeMachine(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    news = NewsWatchdog(phase_config, now=clock)
    news.ingest([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin"))

    listings = load_fixture("phase1", "listings.json")
    workers = ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")
    stores = StoreSet()
    for pair in ("BTCUSDT", "ETHUSDT"):
        votes = [recorded_vote(worker, pair=pair, price=100) for worker in workers]
        built = SignalEngine(phase_config, now=lambda: AS_OF).build(
            Confirmation(True, "scalp", tuple(votes), "confirmed"), listings, AS_OF
        )
        assert built.ok is True
        stores.signals.put(built.signal["signal_id"], built.signal)

    changed = ShadowLifecycle(phase_config).mark_blocked_by_news(
        stores.signals, news.blocked_coins(), at=AS_OF
    )
    assert len(changed) == 1
    assert stores.signals.get(changed[0]).value["pair"] == "BTCUSDT"
    assert stores.signals.get(changed[0]).value["status"] == "blocked_by_news"
    eth = [record for record in stores.signals.all() if record.value["pair"] == "ETHUSDT"][0]
    assert eth.value["status"] == "confirmed"


def test_at10_level3_pauses_all_until_owner_clears(config):
    clock = TimeMachine(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    news = NewsWatchdog(config, now=clock)
    news.ingest([load_fixture("phase1", "headlines.json")[2]], _classifier(3, "market"))
    assert news.level3_active is True
    assert news.allows_signal("BTCUSDT") is False
    assert news.allows_signal("ETHUSDT") is False
    news.clear_level3()  # only the owner calls this
    assert news.level3_active is False
    assert news.allows_signal("BTCUSDT") is True


def test_d6_level2_clears_after_configured_timeout(config):
    clock = TimeMachine(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    news = NewsWatchdog(config, now=clock)
    news.ingest([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin"))
    clock.advance(hours=5)
    news.expire_level2()
    assert news.blocked_coins() == frozenset({"BTC"})
    clock.advance(hours=2)  # beyond the 6-hour NR-26 default
    news.expire_level2()
    assert news.blocked_coins() == frozenset()
    assert any(
        alert.get("cleared_by") == "timeout"
        for alert in news.alerts if alert["level"] == 2
    )


def test_d6_any_later_related_headline_restarts_level2_wait(config):
    clock = TimeMachine(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    news = NewsWatchdog(config, now=clock)
    news.ingest([load_fixture("phase1", "headlines.json")[0]], _classifier(2, "coin"))
    clock.advance(hours=1)
    news.ingest(load_fixture("phase1", "headlines_related.json"), _classifier(1, "coin"))
    clock.advance(hours=5)
    news.expire_level2()
    assert news.blocked_coins() == frozenset({"BTC"})  # related Level 1 restarted the wait
    clock.advance(hours=1)  # six hours after the related headline, not the original alert
    news.expire_level2()
    assert news.blocked_coins() == frozenset()


def test_d3_no_valid_model_publishes_no_alert(config):
    news = NewsWatchdog(config)
    created = news.ingest(load_fixture("phase1", "headlines.json")[:1], None)
    assert created == []
    assert news.alerts == ()
    assert any(event["type"] == "no_valid_model" for event in news.events)


def test_at12_session_problem_fails_closed(config):
    news = NewsWatchdog(config)
    problem = SessionProblem("TradingView", "login wall")
    with pytest.raises(SessionProblem):
        news.read_failed(problem)
    assert news.session_blocked is True
    event = news.events[-1]
    assert event["type"] == "session_problem"
    assert event["detail"]["site"] == "TradingView"
    assert news.ingest([load_fixture("phase1", "headlines.json")[0]], _classifier(1, "coin")) == []
