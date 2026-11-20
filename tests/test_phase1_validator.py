"""Support validator — AT-27 and F5 (evidence targets, no early reliability claim)."""

from copy import deepcopy

from nexora.storage import StoreSet
from nexora.validator import Validator

from conftest import AS_OF, recorded_vote


def test_at27_validator_reports_targets_not_reached(phase_config, listings):
    from nexora.orchestrator.confirmation import Confirmation
    from nexora.signals import SignalEngine

    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    confirmation = Confirmation(True, "scalp", tuple(votes), "confirmed")
    signal = SignalEngine(phase_config, now=lambda: AS_OF).build(
        confirmation, listings, AS_OF
    ).signal

    stores = StoreSet()
    stores.signals.put(signal["signal_id"], signal)
    validator = Validator(phase_config, stores.votes, stores.signals, stores.validator_outcomes)

    # Five recorded outcomes are far below the approved 100-signal spot scalp target.
    for index in range(5):
        outcome_id = f"{signal['signal_id']}-{index}"
        stores.signals.put(outcome_id, signal)
        validator.record_outcome(outcome_id, {"result": "closed", "as_of": AS_OF.isoformat()})

    report = validator.report()
    assert report["targets_reached"] is False
    assert report["groups"]
    for group in report["groups"]:
        assert group["reliable"] is False
        assert group["target_reached"] is False
        assert group["target_signals"] in (100, 50)
        assert group["completed_signals"] == 5
    assert "no method" in report["note"].lower()
    label = validator.group(signal)[3]
    assert label.startswith(f"config={phase_config.version};skills=")
    assert "default" not in label


def test_at27_different_skill_versions_are_separate_parameter_sets(phase_config, listings):
    from nexora.orchestrator.confirmation import Confirmation
    from nexora.signals import SignalEngine

    votes = [recorded_vote(worker, price=100) for worker in
             ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")]
    first = SignalEngine(phase_config, now=lambda: AS_OF).build(
        Confirmation(True, "scalp", tuple(votes), "confirmed"), listings, AS_OF
    ).signal
    second = deepcopy(first)
    second["signal_id"] = "S-2"
    second["votes"][0]["skill_version"] = "phase-1-revised"

    stores = StoreSet()
    stores.signals.put(first["signal_id"], first)
    stores.signals.put(second["signal_id"], second)
    validator = Validator(phase_config, stores.votes, stores.signals, stores.validator_outcomes)
    validator.record_outcome(first["signal_id"], {"result": "closed"})
    validator.record_outcome(second["signal_id"], {"result": "closed"})

    report = validator.report()
    labels = {group["parameter_set"] for group in report["groups"]}
    assert len(labels) == 2
    assert all(group["completed_signals"] == 1 for group in report["groups"])
