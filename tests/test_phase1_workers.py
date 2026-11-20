"""Phase 1 method workers — AT-02, AT-06, E2/E3 watch levels (recorded readings)."""

from copy import deepcopy

import pytest

from nexora.schemas import validate
from nexora.workers import WORKERS
from nexora.workers.engulfing import evaluate as engulfing
from nexora.workers.hidden_bullish import evaluate as hidden_bullish
from nexora.workers.support_rsi import evaluate as support_rsi

from conftest import AS_OF, SCALP_READINGS, make_task


def test_at02_three_workers_emit_schema_valid_buy_votes(phase_config, scalp_votes):
    assert {vote["worker"] for vote in scalp_votes} == set(WORKERS)
    for vote in scalp_votes:
        validate(vote, "vote")
        assert vote["verdict"] == "buy"
        assert vote["market"] == "spot"
        assert vote["style"] == "scalp"
        assert vote["direction"] == "long"
        assert all(item["passed"] is True for item in vote["conditions"])
        assert vote["entry"]["price"] > 0
        assert vote["evidence"] and vote["rule_ids"]


def test_vote_valid_until_is_copied_from_task_deadline(phase_config):
    vote = hidden_bullish(make_task("method-hidden-bullish"),
                          SCALP_READINGS["method-hidden-bullish"], phase_config)
    assert vote["valid_until"] == "2026-11-20T00:45:00+00:00"


def test_vote_without_task_deadline_fails_closed(phase_config):
    task = make_task("method-hidden-bullish")
    task.pop("deadline")
    with pytest.raises(ValueError, match="no deadline"):
        hidden_bullish(task, SCALP_READINGS["method-hidden-bullish"], phase_config)


def test_e2_hidden_bullish_has_dca_watch_levels_with_open_e3_rsi(phase_config):
    vote = hidden_bullish(make_task("method-hidden-bullish"),
                          SCALP_READINGS["method-hidden-bullish"], phase_config)
    watch = {item["label"]: item for item in vote["watch_levels"]}
    assert set(watch) == {"E2", "E3"}
    assert watch["E2"]["timeframe"] == "4H"
    assert watch["E3"]["timeframe"] == "1D"
    assert any("OPEN — not implemented" in check for check in watch["E3"]["checks"])
    assert "hidden_bullish" in vote["reasoning"]
    assert "regular_bullish_divergence" in vote["reasoning"]


def test_at06_rsi_45_outside_band_gives_no_vote(phase_config):
    readings = deepcopy(SCALP_READINGS["method-hidden-bullish"])
    readings["pivot_lows"][1]["rsi"] = 45
    vote = hidden_bullish(make_task("method-hidden-bullish"), readings, phase_config)
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert not all(item["passed"] for item in vote["conditions"])


def test_hidden_bullish_equal_momentum_is_false(phase_config):
    readings = deepcopy(SCALP_READINGS["method-hidden-bullish"])
    readings["rsi_30m_latest"] = readings["rsi_1h_latest"]
    vote = hidden_bullish(make_task("method-hidden-bullish"), readings, phase_config)
    assert vote["verdict"] == "none"


def test_support_rsi_emits_no_vote_when_proposal_disabled(config):
    task = make_task("method-support-rsi")
    assert support_rsi(task, SCALP_READINGS["method-support-rsi"], config) is None


def test_support_rsi_exact_values_only(phase_config):
    readings = deepcopy(SCALP_READINGS["method-support-rsi"])
    vote = support_rsi(make_task("method-support-rsi"), readings, phase_config)
    assert vote["verdict"] == "buy"

    approx = deepcopy(readings)
    approx["rsi_support_chart"] = 31  # not the book's exact entry value of 30
    approx_vote = support_rsi(make_task("method-support-rsi"), approx, phase_config)
    assert approx_vote["verdict"] == "none"

    shifted = deepcopy(readings)
    shifted["rsi_support_chart"] = 48
    shifted["rsi_4h"] = 31
    shifted_vote = support_rsi(make_task("method-support-rsi"), shifted, phase_config)
    assert shifted_vote["verdict"] == "buy"
    assert "branch 4h" in shifted_vote["reasoning"]


def test_engulfing_emits_no_vote_when_proposal_disabled(config):
    assert engulfing(make_task("method-engulfing-candle"),
                     SCALP_READINGS["method-engulfing-candle"], config) is None


def test_engulfing_uptrend_timeframe_open_blocks_buy(config):
    cfg = config.overlay({"methods.scalp.engulfing.enabled": "enabled"})
    vote = engulfing(make_task("method-engulfing-candle"),
                     SCALP_READINGS["method-engulfing-candle"], cfg)
    assert vote["verdict"] == "none"  # no owner-supplied timeframe, so no buy


def test_engulfing_buy_with_supplied_timeframe_and_information_only_target(phase_config):
    vote = engulfing(make_task("method-engulfing-candle"),
                     SCALP_READINGS["method-engulfing-candle"], phase_config)
    assert vote["verdict"] == "buy"
    assert vote["invalidation"]["price"] == 98
    assert "INFORMATION only" in vote["reasoning"]
    assert "take_profits" not in vote


def test_e5_first_entry_size_30_percent_is_recorded_in_reasoning(phase_config):
    for name, fn in WORKERS.items():
        vote = fn(make_task(name), SCALP_READINGS[name], phase_config)
        assert "First entry 30%" in vote["reasoning"]
