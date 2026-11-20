"""AT-08 / CF-08: Phase 2 votes pass the code re-check, and tampering is rejected.

Every case below is a recorded-fixture buy vote produced by a real Phase 2
worker. The confirmator rejects a vote whose conditions have no checker or whose
numbers disagree, so this test proves the new condition names are re-checked in
code rather than silently accepted.
"""

from __future__ import annotations

from copy import deepcopy

import pytest

from nexora.config import load_config
from nexora.orchestrator.recheck import evaluate_condition, recheck_vote
from nexora.workers.price_action import evaluate as price_action
from nexora.workers.sentiment import evaluate as sentiment
from nexora.workers.swing_fear_greed import evaluate as swing_fear_greed
from nexora.workers.swing_order_block import evaluate as swing_order_block
from nexora.workers.vi_smoothed_ha import evaluate as vi_smoothed_ha
from nexora.workers.gains import evaluate as gains
from nexora.workers.consolidation import evaluate as consolidation
from nexora.workers.order_block_trades import evaluate as order_block_trades

from test_phase2_scalp_pages import (
    PRICE_ACTION_READINGS, VI_READINGS, SENTIMENT_READINGS, task_for as scalp_task,
)
from test_phase2_binance_and_proposed import (
    GAINS_READINGS, CONSOLIDATION_READINGS, ORDER_BLOCK_READINGS,
    make_task as binance_task, proposed_config,
)
from test_phase2_swing import (
    FEAR_GREED_READINGS, ORDER_BLOCK_READINGS as SWING_ORDER_BLOCK_READINGS,
    make_task as swing_task,
)


def _cases():
    config = load_config()
    return [
        ("method-price-action", price_action, scalp_task("method-price-action"),
         PRICE_ACTION_READINGS, config),
        ("method-vi-smoothed-ha", vi_smoothed_ha, scalp_task("method-vi-smoothed-ha"),
         VI_READINGS, config),
        ("method-sentiment", sentiment, scalp_task("method-sentiment"),
         SENTIMENT_READINGS, config),
        ("method-gains", gains, binance_task("method-gains"), GAINS_READINGS, config),
        ("method-consolidation", consolidation, binance_task("method-consolidation"),
         CONSOLIDATION_READINGS, proposed_config),
        ("method-order-block-trades", order_block_trades, binance_task("method-order-block-trades"),
         ORDER_BLOCK_READINGS, proposed_config),
        ("method-swing-fear-greed", swing_fear_greed, swing_task("method-swing-fear-greed"),
         FEAR_GREED_READINGS, config),
        ("method-swing-order-block", swing_order_block, swing_task("method-swing-order-block"),
         SWING_ORDER_BLOCK_READINGS, config),
    ]


@pytest.mark.parametrize("name,worker,task,readings,config", _cases(),
                         ids=[case[0] for case in _cases()])
def test_every_phase2_condition_has_a_code_recheck(name, worker, task, readings, config):
    vote = worker(task, deepcopy(readings), config)
    assert vote["worker"] == name
    assert vote["verdict"] == "buy"
    assert all(item["passed"] is True for item in vote["conditions"])
    assert recheck_vote(vote, config) == ()


def test_unknown_condition_name_fails_closed_at_recheck():
    vote = {
        "conditions": [{
            "name": "not_a_registered_check", "rule_id": "XX-01",
            "required": None, "actual": {}, "passed": True,
            "data_time": "2026-11-20T00:30:00+00:00",
        }]
    }
    problems = recheck_vote(vote, load_config())
    assert problems and "no code re-check is defined" in problems[0]


def test_tampered_numeric_claim_is_rejected(config):
    """AT-08: a vote claiming 'passed' against numbers that disagree is rejected."""
    cases = _cases()
    # Price action: a 1H RSI outside the exact bands cannot be claimed as passing.
    name, worker, task, readings, cfg = cases[0]
    vote = worker(task, deepcopy(readings), cfg)
    claim = next(item for item in vote["conditions"] if item["name"] == "rsi_1h_exact_band")
    claim["actual"] = {"rsi_1h": 33}  # rejected by the exact-band rule (Q-06)
    problems = recheck_vote(vote, cfg)
    assert problems and any("rsi_1h_exact_band" in text for text in problems)
    assert evaluate_condition("rsi_1h_exact_band", claim["required"], claim["actual"], cfg) is False
