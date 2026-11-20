"""Phase 1 signal engine and lifecycle — AT-14, AT-26, AT-31, AT-33, AT-35."""

from datetime import datetime, timedelta, timezone

import pytest

from nexora.orchestrator.confirmation import Confirmation, FUTURES_WORKERS, SWING_WORKERS
from nexora.orchestrator.recommendation import RecommendationBuilder
from nexora.schemas import validate
from nexora.signals import ShadowLifecycle, SignalEngine
from nexora.storage import StoreSet
from nexora.validator import Validator

from conftest import AS_OF, recorded_vote


def _confirmation(votes, style="scalp"):
    return Confirmation(True, style, tuple(votes), "confirmed")


def _build(config, votes, listings, style="scalp", **kwargs):
    engine = SignalEngine(config, now=lambda: AS_OF)
    return engine.build(_confirmation(votes, style), listings, AS_OF, **kwargs)


def test_at14_scalp_take_profits_are_entry_x_101_102_103(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    built = _build(phase_config, votes, listings)
    assert built.ok is True
    validate(built.signal, "signal")
    levels = [round(tp["price"], 6) for tp in built.signal["entries"][0]["take_profits"]]
    assert levels == [101.0, 102.0, 103.0]
    for entry in built.signal["entries"]:
        expected = [round(entry["price"] * factor, 6) for factor in (1.01, 1.02, 1.03)]
        assert [round(tp["price"], 6) for tp in entry["take_profits"]] == expected
        assert entry["size_pct"] in (30, 30, 40)


def test_cf07_signal_keeps_vote_proof_for_replay(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    signal = _build(phase_config, votes, listings).signal
    for recorded, embedded in zip(votes, signal["votes"]):
        assert embedded["vote_id"] == recorded["vote_id"]
        assert embedded["skill_version"] == recorded["skill_version"]
        assert embedded["rule_ids"] == recorded["rule_ids"]
        assert embedded["conditions"] == recorded["conditions"]
        assert embedded["evidence"] == recorded["evidence"]


def test_at14_swing_take_profits_are_entry_x_108_109_110(phase_config, listings):
    votes = [recorded_vote(worker, pair="SWINGUSDT", style="swing", price=100)
             for worker in sorted(SWING_WORKERS)]
    built = _build(phase_config, votes, listings, style="swing")
    assert built.ok is True
    levels = [round(tp["price"], 6) for tp in built.signal["entries"][0]["take_profits"]]
    assert levels == [108.0, 109.0, 110.0]


def test_futures_entries_and_take_profits_are_1r_2r_3r(phase_config, listings):
    votes = [recorded_vote(worker, pair="FUTUSDT", market="futures", price=100)
             for worker in sorted(FUTURES_WORKERS)[:3]]
    built = _build(phase_config, votes, listings,
                   stop_loss={"price": 95, "rule": "FU-01"})
    assert built.ok is True
    signal = built.signal
    assert signal["stop_loss"]["price"] == 95
    assert signal["futures"]["risk_pct"] == 1
    assert signal["futures"]["leverage"] == 5
    assert signal["futures"]["margin_mode"] == "isolated"
    assert signal["futures"]["stop_after_tp1"] == "break_even"
    for entry in signal["entries"]:
        tps = entry["take_profits"]
        assert [tp["r_multiple"] for tp in tps] == [1, 2, 3]
        assert [tp["close_pct"] for tp in tps] == [40, 30, 30]


def test_futures_signal_without_stop_is_rejected(phase_config, listings):
    votes = [recorded_vote(worker, pair="FUTUSDT", market="futures", price=100)
             for worker in sorted(FUTURES_WORKERS)[:3]]
    built = _build(phase_config, votes, listings)
    assert built.ok is False
    assert "without a stop" in built.reason


def test_at31_disclaimer_present_and_no_profit_promise(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    built = _build(phase_config, votes, listings)
    text = built.signal["disclaimer"].lower()
    assert "information only" in text
    for phrase in ("guaranteed profit", "risk-free", "will make money", "certain profit"):
        assert phrase not in text

    promising = phase_config.overlay({"signal_disclaimer": "Guaranteed profit every time."})
    assert _build(promising, votes, listings).ok is False


def test_at33_expiry_after_two_candles(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    built = _build(phase_config, votes, listings)
    signal = built.signal
    assert signal["expires_at"] == (AS_OF + timedelta(minutes=30)).isoformat()
    lifecycle = ShadowLifecycle(phase_config)
    assert lifecycle.is_expired(signal, AS_OF + timedelta(minutes=29)) is False
    assert lifecycle.is_expired(signal, AS_OF + timedelta(minutes=30)) is True
    expired = lifecycle.transition(signal, "expired", at=AS_OF + timedelta(minutes=30))
    assert expired["status"] == "expired"


def test_at26_shadow_signal_never_published_and_followed_to_outcome(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    built = _build(phase_config, votes, listings)
    stores = StoreSet()
    stores.signals.put(built.signal["signal_id"], built.signal)
    validator = Validator(phase_config, stores.votes, stores.signals, stores.validator_outcomes)

    lifecycle = ShadowLifecycle(phase_config)
    watching = lifecycle.transition(built.signal, "watching_dca")
    closed = lifecycle.transition(watching, "closed")
    stores.signals.put(closed["signal_id"], closed)
    validator.record_outcome(closed["signal_id"], {"result": "closed", "as_of": AS_OF.isoformat()})

    assert validator.no_live_signals(stores.signals) is True
    with pytest.raises(ValueError):
        lifecycle.transition(closed, "published")
    report = validator.report()
    assert report["shadow_mode"] is True


def test_at35_recommendation_ready_and_not_ready(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    signal = _build(phase_config, votes, listings).signal
    builder = RecommendationBuilder(phase_config, now=lambda: AS_OF)

    ready = builder.build(signal, "recorded reasoning")
    assert ready.ok is True
    validate(ready.recommendation, "trading_recommendation")
    assert [x["name"] for x in ready.recommendation["exchanges"]] == [
        "Binance", "Bybit", "Bitget", "OKX"
    ]
    assert len(ready.recommendation["take_profits"]) >= 3
    assert all(tp["price"] > ready.recommendation["entry"]["price"]
               for tp in ready.recommendation["take_profits"])

    missing_data = dict(signal, exchanges=[])
    not_ready = builder.build(missing_data)
    assert not_ready.ok is True
    assert not_ready.recommendation["recommendation_status"] == "not_ready"
    assert "exchanges" in not_ready.recommendation["missing_fields"]
    assert "entry" not in not_ready.recommendation


def test_at35_take_profit_at_entry_is_not_reported(phase_config, listings):
    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    signal = _build(phase_config, votes, listings).signal
    equal_tp = dict(signal)
    first = dict(signal["entries"][0])
    first["take_profits"] = [
        {"label": "TP1", "price": first["price"], "pct": 1},
        *first["take_profits"][1:],
    ]
    equal_tp["entries"] = [first, *signal["entries"][1:]]
    rec = RecommendationBuilder(phase_config, now=lambda: AS_OF).build(equal_tp)
    assert rec.recommendation["recommendation_status"] == "not_ready"
    assert "take_profits" in rec.recommendation["missing_fields"]


def test_at35_futures_recommendation_has_stop_and_short_tps_below_entry(phase_config, listings):
    long_votes = [recorded_vote(worker, pair="FUTUSDT", market="futures", price=100)
                  for worker in sorted(FUTURES_WORKERS)[:3]]
    long_signal = _build(phase_config, long_votes, listings,
                         stop_loss={"price": 95, "rule": "FU-01"}).signal
    rec = RecommendationBuilder(phase_config, now=lambda: AS_OF).build(long_signal)
    assert rec.ok is True
    assert rec.recommendation["type"] == "futures_long"
    assert rec.recommendation["stop_status"] == "mandatory_futures"
    assert rec.recommendation["stop_loss"]["price"] == 95

    short_votes = [recorded_vote(worker, pair="FUTUSDT", market="futures",
                                 direction="short", price=100)
                   for worker in sorted(FUTURES_WORKERS)[:3]]
    short_signal = _build(phase_config, short_votes, listings,
                          stop_loss={"price": 105, "rule": "FU-01"}).signal
    short_rec = RecommendationBuilder(phase_config, now=lambda: AS_OF).build(short_signal)
    assert short_rec.ok is True
    assert short_rec.recommendation["type"] == "futures_short"
    assert all(tp["price"] < short_rec.recommendation["entry"]["price"]
               for tp in short_rec.recommendation["take_profits"])
