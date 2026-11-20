"""Phase 3 end-to-end recorded replay — AT-14, AT-26, AT-29, AT-31, AT-32.

No live page, price, model or secret is used. A recorded scan is confirmed by
the existing engine, then handed to the dashboard state and a recording
notifier. Every fail-closed path stops before publication.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone

import pytest

from nexora.config import load_config
from nexora.delivery.events import NEW_SIGNAL
from nexora.delivery.state import DashboardState
from nexora.orchestrator.collection import ModelBudget, collect_votes
from nexora.orchestrator.decisions import DecisionLog
from nexora.replay import Phase3Replay
from nexora.schemas import validate
from nexora.selftest.model_selftest import CapabilityResult, SelfTestRecord
from nexora.validator import Validator

from conftest import AS_OF, make_task, recorded_vote


SCALP_WORKERS = ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")


class RecordingNotifier:
    """Fixture-only delivery sink; publishes the app event, no network or secret."""

    def __init__(self, bus=None) -> None:
        self.sent: list[tuple[str, dict]] = []
        self.bus = bus

    def send(self, kind: str, payload: dict) -> dict:
        self.sent.append((kind, payload))
        if self.bus is not None:
            self.bus.publish(kind, **payload)
        return {"status": "delivered", "channels": ["app", "telegram"]}


def _record(valid: bool) -> SelfTestRecord:
    capabilities = () if not valid else (CapabilityResult("recorded-model", True, False, False),)
    return SelfTestRecord(
        run_at=AS_OF, base_url_host=None,
        available_models=() if not valid else ("recorded-model",),
        capabilities=capabilities, measured_rate_limit=None,
        rate_limit_status="not_available", recommendations={},
        config_version=load_config().version, valid=valid,
    )


def _budget(config, valid: bool = True) -> ModelBudget:
    return ModelBudget(_record(valid), DecisionLog())


def _votes() -> list[dict]:
    return [recorded_vote(worker, price=100) for worker in SCALP_WORKERS]


def _replay(phase_config, notifier=None, valid_model=True, state=None):
    state = state or DashboardState(config=phase_config)
    if isinstance(notifier, RecordingNotifier) and notifier.bus is None:
        notifier.bus = state.bus
    return Phase3Replay(
        phase_config, state=state, budget=_budget(phase_config, valid_model),
        notifier=notifier, now=lambda: AS_OF,
    ), state


# --- E1: recorded scan -> dashboard and Telegram --------------------------------

def test_at14_e1_replay_produces_valid_signal_with_three_tps_and_disclaimer(
        phase_config, listings):
    notifier = RecordingNotifier()
    replay, state = _replay(phase_config, notifier)

    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)

    assert result.ok is True, result.reason
    validate(result.signal, "signal")
    assert result.signal["status"] == "confirmed"  # shadow mode: never published
    assert result.signal["disclaimer"]
    for entry in result.signal["entries"]:
        assert len(entry["take_profits"]) >= 3
    assert state.live_signals() == (result.signal,)
    assert [kind for kind, _ in notifier.sent] == [NEW_SIGNAL]
    assert notifier.sent[0][1]["signal_id"] == result.signal["signal_id"]
    assert result.recommendation["no_auto_execution"] is True
    assert result.recommendation["recommendation_status"] == "ready"
    assert len([event for event in state.bus.all() if event.kind == NEW_SIGNAL]) == 1


def test_e1_signal_detail_has_proof_per_vote(phase_config, listings):
    replay, state = _replay(phase_config)
    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)
    detail = state.signal_detail(result.signal_id)
    assert detail is not None
    assert len(detail["votes"]) >= 2
    for vote in detail["votes"]:
        assert vote["worker"] and vote["vote_id"]
        assert vote["conditions"] and vote["evidence"]


# --- E2: shadow mode and outcome ------------------------------------------------

def test_at26_shadow_replay_follows_outcome_and_never_publishes(phase_config, listings):
    replay, state = _replay(phase_config)
    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)

    report = replay.follow_to_outcome(result.signal, {"result": "closed", "as_of": AS_OF.isoformat()})

    assert Validator.no_live_signals(state.stores.signals) is True
    assert report["shadow_mode"] is True
    assert report["targets_reached"] is False
    assert state.performance_report == report
    assert all(entry["status"] != "published" for entry in state.open_signals())


# --- E3: fail-closed paths ------------------------------------------------------

def test_at32_manual_pause_blocks_replay_before_a_signal_exists(phase_config, listings):
    state = DashboardState(config=phase_config)
    state.set_paused(True)
    replay, _ = _replay(phase_config, state=state)
    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)
    assert result.ok is False
    assert "Manual pause" in result.reason
    assert state.live_signals() == ()
    assert any("Manual pause" in decision.reason for decision in result.decisions)


def test_at29_no_valid_model_blocks_replay(phase_config, listings):
    replay, state = _replay(phase_config, valid_model=False)
    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)
    assert result.ok is False
    assert "No valid LLM model" in result.reason
    assert state.live_signals() == ()


def test_stale_reading_at_release_blocks_replay(phase_config, listings):
    votes = _votes()
    current = {
        vote["worker"]: {
            item["name"]: deepcopy(item["actual"]) for item in vote["conditions"]
        }
        for vote in votes
    }
    current[SCALP_WORKERS[0]]["gates_passed"] = {"coin_hunting_passed": False, "caution_mode": "normal"}
    replay, state = _replay(phase_config)
    result = replay.run_scan("SCAN-P3", votes, listings, current_by_worker=current, as_of=AS_OF)
    assert result.ok is False
    assert any("no longer fully true" in decision.reason for decision in result.decisions)
    assert state.live_signals() == ()


def test_news_caution_and_failed_gate_block_replay(phase_config, listings):
    replay, _ = _replay(phase_config)
    no_gate = replay.run_scan("SCAN-P3", _votes(), listings, gates_passed=False, as_of=AS_OF)
    assert no_gate.ok is False and "coin hunting" in no_gate.reason

    replay2, _ = _replay(phase_config)
    no_news = replay2.run_scan("SCAN-P3", _votes(), listings, news_allows=False, as_of=AS_OF)
    assert no_news.ok is False and "news caution" in no_news.reason


def test_session_problem_blocks_replay(phase_config, listings):
    state = DashboardState(config=phase_config)
    state.report_session_problem({"site": "TradingView", "reason": "login wall"})
    replay, _ = _replay(phase_config, state=state)
    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)
    assert result.ok is False
    assert "session problem" in result.reason


def test_at28_timed_out_worker_yields_no_vote_and_no_signal(phase_config, listings):
    log = DecisionLog()
    calls: list[str] = []

    def broken(task):
        calls.append(task["task_id"])
        raise RuntimeError("recorded timeout")

    votes = collect_votes(
        [make_task(SCALP_WORKERS[0], task_id="T1")],
        {SCALP_WORKERS[0]: broken}, _budget(phase_config), log,
    )
    assert votes == []
    assert calls == ["T1", "T1"]  # AT-28: exactly one retry
    replay, state = _replay(phase_config)
    result = replay.run_scan("SCAN-P3", votes, listings, as_of=AS_OF)
    assert result.ok is False and state.live_signals() == ()


def test_replay_never_emits_a_secret(phase_config, listings, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "fake-telegram-secret-value")
    replay, state = _replay(phase_config)
    result = replay.run_scan("SCAN-P3", _votes(), listings, as_of=AS_OF)
    blob = repr((result, state.health(), [event.payload for event in state.bus.all()]))
    assert "fake-telegram-secret-value" not in blob
