"""Phase 1 orchestrator — AT-02..AT-08, AT-29, AT-30, AT-32, AT-40, CF-11 decision log."""

from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

import pytest

from nexora.config import load_config
from nexora.orchestrator.collection import ModelBudget, collect_votes, shortlist
from nexora.orchestrator.confirmation import (
    FUTURES_WORKERS, SWING_WORKERS, Confirmator,
)
from nexora.orchestrator.decisions import DecisionLog
from nexora.orchestrator.recommendation import RecommendationBuilder
from nexora.orchestrator.scheduler import ScanScheduler
from nexora.selftest.model_selftest import SelfTestRecord
from nexora.signals import SignalEngine

from conftest import AS_OF, SCALP_READINGS, make_task, recorded_vote


def _confirm(config, votes, **kwargs):
    log = DecisionLog()
    current = kwargs.pop("current_by_worker", None)
    if current is None:
        current = _fresh_current(votes)  # recorded readings still true at release
    result = Confirmator(config, log).confirm(
        "SCAN-1", kwargs.pop("pair", "BTCUSDT"),
        kwargs.pop("market", "spot"), "long", votes,
        gates_passed=kwargs.pop("gates_passed", True),
        news_allows=kwargs.pop("news_allows", True),
        recent_keys=kwargs.pop("recent_keys", set()),
        current_by_worker=current,
        now=kwargs.pop("now", AS_OF),
        **kwargs,
    )
    return result, log


def test_at02_three_votes_confirm_two_do_not(phase_config, scalp_votes, listings):
    assert len(scalp_votes) == 3
    result, log = _confirm(phase_config, scalp_votes)
    assert result.confirmed is True
    assert result.style == "scalp"
    assert len(result.votes) == 3

    built = SignalEngine(phase_config, now=lambda: AS_OF).build(result, listings, AS_OF)
    assert built.ok is True

    two, two_log = _confirm(phase_config, scalp_votes[:2])
    assert two.confirmed is False
    assert "3 valid votes" in two.reason
    assert any("3 valid votes" in reason for reason in two_log.reasons("SCAN-1"))
    assert SignalEngine(phase_config, now=lambda: AS_OF).build(two, listings, AS_OF).ok is False


def test_at03_swing_confirmation(phase_config, listings):
    votes = [recorded_vote(worker, pair="SWINGUSDT", style="swing", price=100)
             for worker in sorted(SWING_WORKERS)]
    result, _ = _confirm(phase_config, votes, pair="SWINGUSDT")
    assert result.confirmed is True
    assert result.style == "swing"
    built = SignalEngine(phase_config, now=lambda: AS_OF).build(result, listings, AS_OF)
    assert built.ok is True
    assert built.signal["style"] == "swing"

    one, _ = _confirm(phase_config, votes[:1], pair="SWINGUSDT")
    assert one.confirmed is False


def test_at04_futures_confirmation_three_of_four(phase_config, listings):
    votes = [recorded_vote(worker, pair="FUTUSDT", market="futures", price=100)
             for worker in sorted(FUTURES_WORKERS)[:3]]
    result, _ = _confirm(phase_config, votes, pair="FUTUSDT", market="futures")
    assert result.confirmed is True
    built = SignalEngine(phase_config, now=lambda: AS_OF).build(
        result, listings, AS_OF, stop_loss={"price": 95, "rule": "FU-01"}
    )
    assert built.ok is True
    assert built.signal["market"] == "futures"

    two_votes = [recorded_vote(worker, pair="FUTUSDT", market="futures", price=100)
                 for worker in sorted(FUTURES_WORKERS)[:2]]
    two, _ = _confirm(phase_config, two_votes, pair="FUTUSDT", market="futures")
    assert two.confirmed is False


def _fresh_current(votes, flip=None):
    """Current readings equal to scan time, optionally flipping one condition."""
    current = {}
    for vote in votes:
        values = {item["name"]: deepcopy(item["actual"]) for item in vote["conditions"]}
        if flip:
            name, flipped = flip
            values[name] = flipped
        current[vote["worker"]] = values
    return current


def test_at05_vote_false_at_release_drops_signal(phase_config, scalp_votes):
    flipped = ("momentum_30m_gt_1h", {"rsi_30m": 35, "rsi_1h": 35})
    current = _fresh_current(scalp_votes, flipped)
    result, log = _confirm(phase_config, scalp_votes, current_by_worker=current)
    assert result.confirmed is False
    assert any("no longer fully true at release" in reason for reason in log.reasons("SCAN-1"))


def test_release_truth_missing_fresh_reading_rejects(phase_config, scalp_votes):
    result, log = _confirm(phase_config, scalp_votes, current_by_worker={})
    assert result.confirmed is False
    assert any("No fresh reading at release" in reason for reason in log.reasons("SCAN-1"))


def test_at06_one_failed_condition_is_never_counted(phase_config, scalp_votes):
    bad = deepcopy(scalp_votes[0])
    bad["verdict"] = "none"
    bad["conditions"][0]["passed"] = False
    result, log = _confirm(phase_config, [bad, *scalp_votes[1:]])
    assert result.confirmed is False
    assert any("failed condition" in reason for reason in log.reasons("SCAN-1"))


def test_at07_scalp_and_swing_not_counted_together(phase_config, scalp_votes):
    swing = recorded_vote("method-swing-fear-greed", pair="BTCUSDT", style="swing")
    result, log = _confirm(phase_config, [*scalp_votes, swing])
    assert result.confirmed is False
    assert any("never counted together" in reason for reason in log.reasons("SCAN-1"))


def test_at08_recalculation_mismatch_rejected_with_reason(phase_config, scalp_votes):
    bad = deepcopy(scalp_votes[0])
    for item in bad["conditions"]:
        if item["name"] == "momentum_30m_gt_1h":
            item["actual"] = {"rsi_30m": 35, "rsi_1h": 35}  # says passed but numbers disagree
    result, log = _confirm(phase_config, [bad, *scalp_votes[1:]])
    assert result.confirmed is False
    assert any("code re-check" in reason for reason in log.reasons("SCAN-1"))


def test_at08_vote_cannot_carry_its_own_threshold(phase_config, scalp_votes):
    bad = deepcopy(scalp_votes[0])
    for item in bad["conditions"]:
        if item["name"] == "pivot_distance_3_to_50":
            item["required"] = {"min": 0, "max": 100}  # looser than the config file
    result, log = _confirm(phase_config, [bad, *scalp_votes[1:]])
    assert result.confirmed is False
    assert any("single config file" in reason for reason in log.reasons("SCAN-1"))


def test_b10_dedupe_and_decision_log(phase_config, scalp_votes):
    log = DecisionLog()
    conf = Confirmator(phase_config, log)
    stale = {"pair": "BTCUSDT", "direction": "long", "style": "scalp",
             "at": "2026-11-20T00:20:00+00:00"}
    recent = conf.recent_keys([stale], AS_OF)
    assert ("BTCUSDT", "long", "scalp") in recent
    result, _ = _confirm(phase_config, scalp_votes, recent_keys=recent)
    assert result.confirmed is False
    assert "Duplicate signal" in result.reason
    assert not Path("schemas/decision_log.schema.json").exists()


def test_at29_no_valid_model_blocks_all_votes(phase_config):
    record = SelfTestRecord(
        run_at=AS_OF, base_url_host=None, available_models=(), capabilities=(),
        measured_rate_limit=None, rate_limit_status="not_available",
        recommendations={}, config_version=phase_config.version, valid=False,
    )
    log = DecisionLog()
    budget = ModelBudget(record, log)
    assert budget.has_model is False
    assert budget.allow("SCAN-1") is False
    tasks = [make_task("method-hidden-bullish", task_id=str(i)) for i in range(3)]
    assert collect_votes(tasks, {}, budget, log) == []
    result, _ = _confirm(phase_config, [])
    assert result.confirmed is False


def test_at30_no_secret_in_decision_log(phase_config, scalp_votes, monkeypatch):
    monkeypatch.setenv("BINANCE_API_KEY", "super-secret-key-value")
    _, log = _confirm(phase_config, scalp_votes[:1])
    text = str([entry.__dict__ for entry in log.entries])
    assert "super-secret-key-value" not in text


def test_at32_manual_pause_blocks_signal(phase_config, scalp_votes):
    paused = phase_config.overlay({"manual_pause": True})
    result, log = _confirm(paused, scalp_votes)
    assert result.confirmed is False
    assert any("Manual pause" in reason for reason in log.reasons("SCAN-1"))


def test_b5_gates_applied_before_confirmation(phase_config, scalp_votes):
    no_gate, log1 = _confirm(phase_config, scalp_votes, gates_passed=False)
    no_news, log2 = _confirm(phase_config, scalp_votes, news_allows=False)
    assert no_gate.confirmed is False and no_news.confirmed is False
    assert any("coin hunting did not pass" in r.lower() for r in log1.reasons("SCAN-1"))
    assert any("news caution" in r.lower() for r in log2.reasons("SCAN-1"))


def test_b2_shortlist_never_sends_non_finalists_to_browser(phase_config):
    log = DecisionLog()
    finalists = shortlist(
        ["PASSUSDT", "FAILUSDT", "BLOCKUSDT"],
        {"PASSUSDT": True, "FAILUSDT": False, "BLOCKUSDT": True},
        lambda pair: pair != "BLOCKUSDT", log, "SCAN-1",
    )
    assert finalists == ["PASSUSDT"]
    assert len(log.entries) == 2


def test_at40_scan_trigger_is_15min_utc_close(config):
    scheduler = ScanScheduler(config)
    assert scheduler.is_scan_boundary(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc))
    assert scheduler.is_scan_boundary(datetime(2026, 11, 20, 0, 45, tzinfo=timezone.utc))
    assert not scheduler.is_scan_boundary(datetime(2026, 11, 20, 0, 31, tzinfo=timezone.utc))
    assert not scheduler.is_scan_boundary(datetime(2026, 11, 20, 0, 30))
    assert scheduler.as_of(datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc)) == AS_OF
    assert scheduler.previous_boundary(
        datetime(2026, 11, 20, 0, 42, tzinfo=timezone.utc)
    ) == datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc)


def test_b3_worker_retry_once_then_record_failure(phase_config):
    log = DecisionLog()
    calls = []

    def broken(task):
        calls.append(task["task_id"])
        raise RuntimeError("recorded worker failure")

    budget = ModelBudget(
        SelfTestRecord(AS_OF, None, ("m",), (), None, "not_available", {}, phase_config.version, True),
        log,
    )
    votes = collect_votes([make_task("method-hidden-bullish", task_id="T1")],
                          {"method-hidden-bullish": broken}, budget, log)
    assert votes == []
    assert calls == ["T1", "T1"]  # exactly one retry
    assert any("retrying once" in reason for reason in log.reasons("SCAN-1"))
    assert any("no vote" in reason.lower() for reason in log.reasons("SCAN-1"))


def test_b3_no_vote_is_a_fail_closed_result_not_a_worker_failure(phase_config):
    log = DecisionLog()
    calls = []

    def disabled(task):
        calls.append(task["task_id"])
        return None  # PROPOSED worker disabled / OPEN reading: no vote by design

    budget = ModelBudget(
        SelfTestRecord(AS_OF, None, ("m",), (), None, "not_available", {}, phase_config.version, True),
        log,
    )
    votes = collect_votes([make_task("method-support-rsi", task_id="T1")],
                          {"method-support-rsi": disabled}, budget, log)
    assert votes == []
    assert calls == ["T1"]  # a documented no-vote is not retried; a failure or timeout is
    assert any("returned no vote" in reason for reason in log.reasons("SCAN-1"))


def test_b3_unregistered_worker_is_not_retried(phase_config):
    log = DecisionLog()
    budget = ModelBudget(
        SelfTestRecord(AS_OF, None, ("m",), (), None, "not_available", {}, phase_config.version, True),
        log,
    )
    assert collect_votes([make_task("method-hidden-bullish")], {}, budget, log) == []
    assert any("No worker is registered" in reason for reason in log.reasons("SCAN-1"))


def test_b12_recommendation_from_confirmed_signal(phase_config, scalp_votes, listings):
    result, _ = _confirm(phase_config, scalp_votes)
    built = SignalEngine(phase_config, now=lambda: AS_OF).build(result, listings, AS_OF)
    rec = RecommendationBuilder(phase_config, now=lambda: AS_OF).build(built.signal)
    assert rec.ok is True
    assert rec.recommendation["recommendation_status"] == "ready"
    assert rec.recommendation["no_auto_execution"] is True
    assert rec.recommendation["confidence"] == {"availability": "not_available"}
    assert rec.recommendation["stop_status"] == "not_supported_by_strategy"
