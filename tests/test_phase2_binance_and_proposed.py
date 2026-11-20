"""Phase 2 — Binance gains, blind-trade ladder and PROPOSED scalp voters.

Recorded fixtures only: no live data, no page loads, no secrets, no orders.
AT-36 (GA-08 official-page evidence), AT-37 (BT-02 owner-supplied five steps),
and the disabled-by-default / information-only behaviour of CO-01 and OT-01.
"""

from __future__ import annotations

from copy import deepcopy

import pytest

from nexora.browser import SessionProblem
from nexora.config import load_config
from nexora.schemas import validate
from nexora.workers.blind_trade import evaluate as blind_trade
from nexora.workers.consolidation import evaluate as consolidation
from nexora.workers.gains import evaluate as gains
from nexora.workers.order_block_trades import evaluate as order_block_trades

# --- module-level recorded readings (one shared as_of candle close) ------------

AS_OF = "2026-11-20T00:30:00+00:00"
DEADLINE = "2026-11-20T00:45:00+00:00"

config = load_config()
proposed_config = config.overlay({
    "methods.scalp.consolidation.enabled": "enabled",
    "methods.scalp.order_block_trades.enabled": "enabled",
})
BLIND_STEPS = [120.0, 100.0, 85.0, 70.0, 55.0]  # owner-supplied fixture; not the book example
blind_config = config.overlay({"blind_trade_steps": {"SOLUSDT": BLIND_STEPS}})

GAINS_READINGS = {
    "data_time": AS_OF,
    "base_asset": "SOL",
    "gainer_rank": 3,
    "quote_assets_found": ["USDT", "FDUSD", "USDC"],
    "change_24h_pct": 18.5,
    "age_months": 24,
    "monitoring_tag": {
        "status": "clear",
        "source": "Binance Markets Overview / Monitoring (recorded page)",
        "timestamp": AS_OF,
        "asset": "SOL",
    },
    "delisting": {
        "status": "none",
        "source": "Binance Support Center / Announcements / Delisting (recorded page)",
        "timestamp": AS_OF,
        "asset": "SOL",
        "pair": None,
        "details": "no upcoming delisting announcement",
    },
    "basic_price_action": {"timeframe": "1h", "confirmed": True, "confirm_close": 105.0},
}

BLIND_READINGS = {"data_time": AS_OF, "price": 85.0, "previous_price": 100.0}

CONSOLIDATION_READINGS = {
    "data_time": AS_OF,
    "timeframe": "1D",
    "consolidation": {"trend": "consolidation", "range_pct": 3.0, "lookback_bars": 20},
    "support": {"price": 100.0, "engulfing": True, "time": AS_OF},
    "resistance": {"price": 110.0, "engulfing": True, "time": AS_OF},
    "middle_resistance": {"level": 105.0, "pivot_highs": [105.0, 105.2], "closes_below": [True, True]},
    "price": 100.1,
}

ORDER_BLOCK_READINGS = {
    "data_time": AS_OF,
    "order_block": {
        "drawn": True, "zone_high": 98.0, "zone_low": 95.0, "invalidated": False,
        "impulse_atr_multiple": 3.5, "impulse_bars": 6, "bars_since_ob": 10,
    },
    "fvg_line": {
        "level": 105.0, "pivot_highs": [105.0, 105.2],
        "closed_above": True, "lookback_bars": 40,
    },
    "trade1": {"retested": True, "from_above": True, "price": 104.9},
    "trade2": {"touched": False, "candle_low": 100.0},
}


def make_task(worker: str, pair: str = "SOLUSDT", market: str = "spot") -> dict:
    """Minimal worker task with as_of, deadline and params."""
    return {
        "task_id": "TP2", "scan_id": "SCAN-P2", "worker": worker, "pair": pair,
        "market": market, "as_of": AS_OF, "deadline": DEADLINE,
        "params": {"coin_hunting_passed": True, "caution_mode": "normal"},
    }


# --- GA-01 / GA-07 / GA-08 / NR-19 (AT-36) ------------------------------------

def test_gains_all_pass_emits_schema_valid_buy_vote():
    vote = gains(make_task("method-gains"), deepcopy(GAINS_READINGS), config)
    validate(vote, "vote")
    assert vote["worker"] == "method-gains"
    assert vote["verdict"] == "buy"
    assert vote["market"] == "spot" and vote["style"] == "scalp" and vote["direction"] == "long"
    assert vote["entry"]["price"] == 105.0
    assert all(item["passed"] is True for item in vote["conditions"])
    assert {"GA-01", "GA-07", "GA-08", "NR-19", "NR-16"}.issubset(set(vote["rule_ids"]))


def test_gains_monitoring_tag_on_base_asset_disqualifies():
    readings = deepcopy(GAINS_READINGS)
    readings["monitoring_tag"]["status"] = "tagged"
    vote = gains(make_task("method-gains"), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    cond = next(c for c in vote["conditions"] if c["name"] == "no_active_monitoring_tag")
    assert cond["passed"] is False
    assert "Monitoring Tag" in cond["actual"]["reason"]


def test_gains_token_delisting_disqualifies():
    readings = deepcopy(GAINS_READINGS)
    readings["delisting"]["status"] = "token_delisting"
    vote = gains(make_task("method-gains"), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    cond = next(c for c in vote["conditions"] if c["name"] == "no_relevant_delisting")
    assert cond["passed"] is False


def test_gains_single_pair_removal_is_not_disqualifying():
    readings = deepcopy(GAINS_READINGS)
    readings["delisting"]["status"] = "pair_removal"
    readings["delisting"]["pair"] = "SOLFDUSD"
    vote = gains(make_task("method-gains"), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "buy"
    assert vote["entry"]["price"] == 105.0
    cond = next(c for c in vote["conditions"] if c["name"] == "no_relevant_delisting")
    assert cond["passed"] is True
    assert "single-pair removal" in cond["actual"]["reason"]


@pytest.mark.parametrize("field,status", [
    ("monitoring_tag", "stale"),
    ("monitoring_tag", "ambiguous"),
    ("monitoring_tag", "unverified"),
    ("delisting", "stale"),
    ("delisting", "ambiguous"),
    ("delisting", "unverified"),
])
def test_gains_unverified_page_gives_no_buy_vote(field, status):
    readings = deepcopy(GAINS_READINGS)
    readings[field]["status"] = status
    vote = gains(make_task("method-gains"), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    name = "no_active_monitoring_tag" if field == "monitoring_tag" else "no_relevant_delisting"
    cond = next(c for c in vote["conditions"] if c["name"] == name)
    assert cond["passed"] is False
    assert "UNVERIFIED" in cond["actual"]["reason"]


def test_gains_missing_or_wrong_asset_page_is_unverified():
    readings = deepcopy(GAINS_READINGS)
    readings["monitoring_tag"]["asset"] = "OTHER"  # ambiguous match for the base asset
    vote = gains(make_task("method-gains"), readings, config)
    assert vote["verdict"] == "none"
    cond = next(c for c in vote["conditions"] if c["name"] == "no_active_monitoring_tag")
    assert cond["passed"] is False and "UNVERIFIED" in cond["actual"]["reason"]


def test_gains_at36_evidence_captures_source_timestamp_asset():
    vote = gains(make_task("method-gains"), deepcopy(GAINS_READINGS), config)
    types = {item["type"] for item in vote["evidence"]}
    assert {"ga08_monitoring_tag_page", "ga08_delisting_page"}.issubset(types)
    tag = next(e for e in vote["evidence"] if e["type"] == "ga08_monitoring_tag_page")["ref"]
    delist = next(e for e in vote["evidence"] if e["type"] == "ga08_delisting_page")["ref"]
    for ref in (tag, delist):
        assert "source=" in ref and "timestamp=" in ref and "asset=" in ref and "SOL" in ref
    assert "status=none" in delist


def test_gains_session_problem_fails_closed():
    readings = deepcopy(GAINS_READINGS)
    readings.update({"session_problem": True, "session_site": "Binance",
                     "session_reason": "login wall"})
    with pytest.raises(SessionProblem):
        gains(make_task("method-gains"), readings, config)


@pytest.mark.parametrize("field,value", [
    ("gainer_rank", 9),          # outside top 7
    ("change_24h_pct", 9.0),     # below 10%
    ("change_24h_pct", 45.0),    # above 40%
    ("age_months", 5),           # below 8 months
])
def test_gains_numeric_gate_failure_gives_no_entry(field, value):
    readings = deepcopy(GAINS_READINGS)
    readings[field] = value
    vote = gains(make_task("method-gains"), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


# --- BT-01 / BT-02 / CF-10 (AT-37) --------------------------------------------

def test_blind_trade_valid_ladder_is_not_a_vote():
    result = blind_trade(make_task("method-blind-trade"), deepcopy(BLIND_READINGS), blind_config)
    assert set(result) == {"alerts", "votes", "ladder_built", "reason"}
    assert result["votes"] == 0 and result["ladder_built"] is True
    assert not any(k in result for k in ("entry", "stop", "take_profits", "vote"))


@pytest.mark.parametrize("steps", [
    {},                                  # pair missing
    {"SOLUSDT": [120.0, 100.0, 85.0, 70.0]},            # wrong count
    {"SOLUSDT": [120.0, 100.0, 85.0, 70.0, 0.0]},       # non-positive
    {"SOLUSDT": [120.0, 100.0, 85.0, 90.0, 55.0]},      # not strictly decreasing
])
def test_blind_trade_invalid_steps_fail_closed(steps):
    cfg = config.overlay({"blind_trade_steps": steps})
    result = blind_trade(make_task("method-blind-trade"), deepcopy(BLIND_READINGS), cfg)
    assert result["votes"] == 0
    assert result["ladder_built"] is False
    assert result["alerts"] == []
    assert result["reason"]  # plain-English fail-closed reason
    assert not any(k in result for k in ("entry", "stop", "take_profits", "vote"))


def test_blind_trade_degradation_to_step3_buys_lot3():
    result = blind_trade(make_task("method-blind-trade"), deepcopy(BLIND_READINGS), blind_config)
    assert result["alerts"] and result["votes"] == 0
    alert = result["alerts"][0]
    assert alert["step"] == 3 and alert["lot"] == 3 and alert["action"] == "buy"
    assert alert["price"] == 85.0 and alert["data_time"] == AS_OF
    assert "$200" in alert["reason"] and "no stop" in alert["reason"]


def test_blind_trade_recovery_step5_to_step4_sells_lot5():
    readings = {"data_time": AS_OF, "price": 70.0, "previous_price": 55.0}
    result = blind_trade(make_task("method-blind-trade"), readings, blind_config)
    assert result["alerts"] and result["votes"] == 0
    alert = result["alerts"][0]
    assert alert["step"] == 4 and alert["lot"] == 5 and alert["action"] == "sell"
    assert alert["price"] == 70.0 and alert["data_time"] == AS_OF
    assert "step 5" in alert["reason"]


def test_blind_trade_step1_sell_records_book_profit_rule_text():
    readings = {"data_time": AS_OF, "price": 120.0, "previous_price": 100.0}
    result = blind_trade(make_task("method-blind-trade"), readings, blind_config)
    alert = result["alerts"][0]
    assert alert["step"] == 1 and alert["lot"] == 1 and alert["action"] == "sell"
    assert "1 to 3 percent" in alert["reason"]
    assert not any(k in result for k in ("entry", "stop", "take_profits", "vote"))


def test_blind_trade_non_candle_close_or_missing_price_raises_no_alert():
    off_close = {"data_time": "2026-11-20T00:31:00+00:00", "price": 85.0, "previous_price": 100.0}
    assert blind_trade(make_task("method-blind-trade"), off_close, blind_config)["alerts"] == []
    missing = {"data_time": AS_OF}
    assert blind_trade(make_task("method-blind-trade"), missing, blind_config)["alerts"] == []


# --- CO-01 consolidation (PROPOSED) ------------------------------------------

def test_consolidation_disabled_by_default_returns_none():
    assert consolidation(make_task("method-consolidation"),
                         deepcopy(CONSOLIDATION_READINGS), config) is None


def test_consolidation_enabled_buy_vote_with_information_only_own_sell():
    vote = consolidation(make_task("method-consolidation"),
                         deepcopy(CONSOLIDATION_READINGS), proposed_config)
    validate(vote, "vote")
    assert vote["worker"] == "method-consolidation"
    assert vote["verdict"] == "buy"
    assert vote["entry"]["price"] == 100.0
    assert all(item["passed"] is True for item in vote["conditions"])
    flag = next(c for c in vote["conditions"] if c["name"] == "proposal_flag_enabled")
    assert flag["rule_id"] == "CO-01" and flag["passed"] is True
    assert {"CO-01", "NR-04", "NR-06", "NR-10", "NR-16"}.issubset(set(vote["rule_ids"]))
    assert "INFORMATION only" in vote["reasoning"]
    assert any(e["type"] == "information_only:consolidation_own_sell_level" for e in vote["evidence"])
    assert "take_profits" not in vote


def test_consolidation_trending_market_gives_no_entry():
    readings = deepcopy(CONSOLIDATION_READINGS)
    readings["consolidation"]["trend"] = "uptrend"
    vote = consolidation(make_task("method-consolidation"), readings, proposed_config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


# --- OT-01 order-block trades (PROPOSED) --------------------------------------

def test_order_block_disabled_by_default_returns_none():
    assert order_block_trades(make_task("method-order-block-trades"),
                              deepcopy(ORDER_BLOCK_READINGS), config) is None


def test_order_block_enabled_trade1_buy_vote_with_information_only_targets():
    vote = order_block_trades(make_task("method-order-block-trades"),
                              deepcopy(ORDER_BLOCK_READINGS), proposed_config)
    validate(vote, "vote")
    assert vote["worker"] == "method-order-block-trades"
    assert vote["verdict"] == "buy"
    assert vote["entry"]["price"] == 105.0
    assert all(item["passed"] is True for item in vote["conditions"])
    flag = next(c for c in vote["conditions"] if c["name"] == "proposal_flag_enabled")
    assert flag["rule_id"] == "OT-01" and flag["passed"] is True
    assert {"OT-01", "NR-11", "NR-12", "NR-16"}.issubset(set(vote["rule_ids"]))
    assert "Trade 1" in vote["reasoning"]
    assert "INFORMATION only" in vote["reasoning"]
    assert any(e["type"] == "information_only:order_block_book_targets_1d" for e in vote["evidence"])
    assert any(e["type"] == "information_only:order_block_book_targets_1h" for e in vote["evidence"])
    assert "take_profits" not in vote


def test_order_block_trade2_zone_high_touch_buys_at_zone_high():
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["trade1"] = {"retested": False, "from_above": False, "price": 104.9}
    readings["trade2"] = {"touched": True, "candle_low": 98.0}
    vote = order_block_trades(make_task("method-order-block-trades"), readings, proposed_config)
    validate(vote, "vote")
    assert vote["verdict"] == "buy"
    assert vote["entry"]["price"] == 98.0
    assert "Trade 2" in vote["reasoning"]


def test_order_block_neither_touched_gives_no_entry():
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["trade1"] = {"retested": False, "from_above": False, "price": 104.9}
    readings["trade2"] = {"touched": False, "candle_low": 100.0}
    vote = order_block_trades(make_task("method-order-block-trades"), readings, proposed_config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


def test_order_block_invalidated_or_standard_gap_reading_fails_closed():
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["order_block"]["invalidated"] = True
    vote = order_block_trades(make_task("method-order-block-trades"), readings, proposed_config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
