"""Phase 2 scalp workers — recorded-fixture votes only, no live pages or data.

Each fixture below is a captured TradingView/Coinglass reading. The extraction
method stays OPEN — not implemented; these tests only apply the documented rules
to recorded values. AT-22 and AT-13 stay flagged and are not used as passing
tests.
"""

from __future__ import annotations

from copy import deepcopy

import pytest

from nexora.browser import SessionProblem
from nexora.config import load_config
from nexora.schemas import validate
from nexora.workers.price_action import E3_RSI_CONFIG_KEY, evaluate as price_action
from nexora.workers.sentiment import evaluate as sentiment
from nexora.workers.vi_smoothed_ha import evaluate as vi_smoothed_ha

PA_WORKER = "method-price-action"
VI_WORKER = "method-vi-smoothed-ha"
SE_WORKER = "method-sentiment"

AS_OF = "2026-11-20T00:30:00+00:00"
DEADLINE = "2026-11-20T00:45:00+00:00"

TASK = {
    "task_id": "T-P2-1",
    "scan_id": "SCAN-P2-1",
    "pair": "BTCUSDT",
    "market": "spot",
    "as_of": AS_OF,
    "deadline": DEADLINE,  # recorded worker deadline, not an invented vote lifetime
    "params": {"coin_hunting_passed": True, "caution_mode": "normal"},
}

# Recorded 1D/1H TradingView readings plus a recorded Coinglass heatmap.
PRICE_ACTION_READINGS = {
    "data_time": AS_OF,
    "source_ref": "recorded TradingView pages and recorded Coinglass heatmap",
    "trend_1d": "up",
    "support_1d": {"low": 99.0, "high": 100.0},
    "resistance_1d": {"low": 110.0, "high": 111.0},
    "support_1d_level": 100.0,
    "previous_candle": {"time": "2026-11-19T23:00:00+00:00",
                        "open": 99.8, "high": 100.0, "low": 99.3, "close": 99.4},
    "candle": {"time": AS_OF, "open": 99.3, "high": 100.4, "low": 99.2, "close": 100.0},
    "rsi_1h": 31,
    "rsi_30m_latest": 38,
    "rsi_4h": 31,
    "rsi_2h": 35,
    "liquidity": {
        "data_time": AS_OF,
        "ranges": {
            "12h": {"amount_usd": 2_000_000, "colour_zone": "top_third",
                    "level_at": 100.0, "source_ref": "recorded Coinglass 12h",
                    "data_time": AS_OF},
            "24h": {"amount_usd": 3_000_000, "colour_zone": "top_third",
                    "level_at": 100.0, "source_ref": "recorded Coinglass 24h",
                    "data_time": AS_OF},
            "48h": {"amount_usd": 4_000_000, "colour_zone": "top_third",
                    "level_at": 100.0, "source_ref": "recorded Coinglass 48h",
                    "data_time": AS_OF},
        },
    },
    "e2_support": 97.5,
    "e3_support": 94.0,
}

# Recorded TradingView trend, RSI and VI candle states; AT-23 uses the recorded
# body_ratio of the middle candle of RED -> TRANSPARENT -> GREEN.
VI_READINGS = {
    "data_time": AS_OF,
    "trend_1d": "up",
    "trend_1h": "up",
    "chart_timeframe": "1H",
    "rsi_previous": 54.8,
    "rsi_chart": 55.6,
    "rsi_30m_latest": 61.0,
    "signal_close": 100.5,
    "signal_close_source": "normal_price_chart",
    "cross_index": 3,
    "vi_candles": [
        {"time": "2026-11-19T20:00:00+00:00", "state": "RED", "body_ratio": 0.4},
        {"time": "2026-11-19T21:00:00+00:00", "state": "TRANSPARENT", "body_ratio": 0.008},
        {"time": "2026-11-19T22:00:00+00:00", "state": "GREEN", "body_ratio": 0.5},
        {"time": "2026-11-19T23:00:00+00:00", "state": "GREEN", "body_ratio": 0.6},
    ],
}

# Recorded Coinglass heatmap and TradingView Technicals Summary page values.
SENTIMENT_READINGS = {
    "data_time": AS_OF,
    "rsi_heatmap_1h": 24,
    "technicals_1h": "Strong Sell",
    "technicals_4h": "Strong Sell",
    "technicals_1d": "Buy",
    "technicals_1h_recheck": "Strong Sell",
    "price": 100.0,
    "first_support": {"low": 98.2, "high": 98.5},
    "liquidation_line": 97.0,
    "basic_price_action": True,
    "basic_price_action_type": "bullish_engulfing_close_above_the_zone",
}


def task_for(worker: str) -> dict:
    return dict(TASK, task_id=f"T-{worker}", worker=worker)


def condition(vote: dict, name: str) -> dict:
    return next(item for item in vote["conditions"] if item["name"] == name)


def with_session_problem(readings: dict) -> dict:
    problem = deepcopy(readings)
    problem.update({
        "session_problem": True,
        "session_site": "TradingView",
        "session_reason": "recorded login wall",
    })
    return problem


# --- Price action --------------------------------------------------------------

def test_price_action_all_conditions_true_gives_schema_valid_buy():
    config = load_config()
    vote = price_action(task_for(PA_WORKER), deepcopy(PRICE_ACTION_READINGS), config)
    validate(vote, "vote")
    assert vote["worker"] == PA_WORKER
    assert vote["verdict"] == "buy"
    assert vote["market"] == "spot" and vote["style"] == "scalp"
    assert all(item["passed"] is True for item in vote["conditions"])
    assert vote["entry"]["price"] == PRICE_ACTION_READINGS["candle"]["close"]
    assert vote["entry"]["rule"].startswith("NR-16")
    assert {item["label"] for item in vote["watch_levels"]} == {"E2", "E3"}
    assert all(rule_id in vote["rule_ids"] for rule_id in
               ("PA-01", "PA-02", "PA-03", "PA-04", "PA-05", "PA-06", "PA-07"))
    assert all(isinstance(item["type"], str) and isinstance(item["ref"], str)
               for item in vote["evidence"])
    assert "First entry 30%" in vote["reasoning"]


def test_price_action_48h_liquidity_failure_gives_none_without_entry():
    config = load_config()
    readings = deepcopy(PRICE_ACTION_READINGS)
    readings["liquidity"]["ranges"]["48h"]["colour_zone"] = "bottom_third"
    vote = price_action(task_for(PA_WORKER), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert condition(vote, "liquidity_12h_24h_48h")["passed"] is False


def test_price_action_engulfing_outside_1d_support_gives_none():
    config = load_config()
    readings = deepcopy(PRICE_ACTION_READINGS)
    readings["candle"].update({"close": 101.0, "high": 101.2})
    vote = price_action(task_for(PA_WORKER), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert condition(vote, "bullish_engulfing_at_1d_support")["passed"] is False


def test_price_action_1h_rsi_33_is_outside_the_exact_bands():
    config = load_config()
    readings = deepcopy(PRICE_ACTION_READINGS)
    readings["rsi_1h"] = 33
    vote = price_action(task_for(PA_WORKER), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert condition(vote, "rsi_1h_exact_band")["passed"] is False


def test_price_action_approximate_rsi_text_is_not_an_indicator_reading():
    config = load_config()
    readings = deepcopy(PRICE_ACTION_READINGS)
    readings["rsi_1h"] = "approximately 30"
    vote = price_action(task_for(PA_WORKER), readings, config)
    assert vote["verdict"] == "none"
    assert condition(vote, "rsi_1h_exact_band")["passed"] is False


def test_price_action_e3_rsi_band_stays_open_and_is_not_a_check():
    config = load_config()
    assert config.status(E3_RSI_CONFIG_KEY) == "OPEN"
    assert config.get(E3_RSI_CONFIG_KEY) is None
    vote = price_action(task_for(PA_WORKER), deepcopy(PRICE_ACTION_READINGS), config)
    e3 = next(item for item in vote["watch_levels"] if item["label"] == "E3")
    assert any("OPEN — not implemented" in check for check in e3["checks"])
    assert all("rsi_band" not in item["name"] for item in vote["conditions"])
    assert "27-33 band was dropped" in vote["reasoning"]


def test_price_action_recorded_session_problem_raises():
    config = load_config()
    with pytest.raises(SessionProblem, match="recorded login wall"):
        price_action(task_for(PA_WORKER),
                     with_session_problem(PRICE_ACTION_READINGS), config)


# --- VI / Smoothed Heiken Ashi -------------------------------------------------

def test_vi_all_conditions_true_gives_schema_valid_buy():
    config = load_config()
    vote = vi_smoothed_ha(task_for(VI_WORKER), deepcopy(VI_READINGS), config)
    validate(vote, "vote")
    assert vote["worker"] == VI_WORKER
    assert vote["verdict"] == "buy"
    assert all(item["passed"] is True for item in vote["conditions"])
    assert vote["entry"]["price"] == VI_READINGS["signal_close"]
    assert "watch_levels" not in vote
    assert all(rule_id in vote["rule_ids"] for rule_id in
               ("VI-01", "VI-02", "VI-03", "VI-04"))
    assert "information only" in vote["reasoning"]
    assert "never a VI" in vote["reasoning"]
    assert "First entry 30%" in vote["reasoning"]


def test_vi_cross_while_red_gives_none_without_entry():
    config = load_config()
    readings = deepcopy(VI_READINGS)
    readings["vi_candles"][3].update({"state": "RED", "body_ratio": 0.5})
    vote = vi_smoothed_ha(task_for(VI_WORKER), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert condition(vote, "vi_state_at_cross")["passed"] is False


def test_at23_transparent_body_ratio_0_008_passes_and_0_5_fails():
    config = load_config()
    passing = vi_smoothed_ha(task_for(VI_WORKER), deepcopy(VI_READINGS), config)
    assert condition(passing, "transparent_between_red_and_green")["passed"] is True

    contradiction = deepcopy(VI_READINGS)
    contradiction["vi_candles"][1]["body_ratio"] = 0.5
    failing = vi_smoothed_ha(task_for(VI_WORKER), contradiction, config)
    assert condition(failing, "transparent_between_red_and_green")["passed"] is False
    assert failing["verdict"] == "none"
    assert "entry" not in failing

    recorded_red = deepcopy(VI_READINGS)
    recorded_red["vi_candles"][1].update({"state": "RED", "body_ratio": 0.5})
    red_vote = vi_smoothed_ha(task_for(VI_WORKER), recorded_red, config)
    assert condition(red_vote, "transparent_between_red_and_green")["passed"] is False
    assert red_vote["verdict"] == "none"


def test_vi_recorded_session_problem_raises():
    config = load_config()
    with pytest.raises(SessionProblem, match="recorded login wall"):
        vi_smoothed_ha(task_for(VI_WORKER), with_session_problem(VI_READINGS), config)


# --- Sentiment -----------------------------------------------------------------

def test_sentiment_all_conditions_true_gives_schema_valid_buy():
    config = load_config()
    vote = sentiment(task_for(SE_WORKER), deepcopy(SENTIMENT_READINGS), config)
    validate(vote, "vote")
    assert vote["worker"] == SE_WORKER
    assert vote["verdict"] == "buy"
    assert all(item["passed"] is True for item in vote["conditions"])
    expected = SENTIMENT_READINGS["first_support"]["high"] * (
        1 + float(config.require("entry_offset_pct")) / 100
    )
    assert vote["entry"]["price"] == pytest.approx(expected)
    assert vote["entry"]["price"] != SENTIMENT_READINGS["liquidation_line"]
    assert "watch_levels" not in vote
    assert all(rule_id in vote["rule_ids"] for rule_id in
               ("SE-01", "SE-02", "SE-03", "SE-04", "SE-05"))
    assert "preference only" in vote["reasoning"]
    assert "AT-13 flagged" in vote["reasoning"]
    assert "Q-13" in vote["reasoning"]
    assert "First entry 30%" in vote["reasoning"]


def test_sentiment_rating_not_strong_sell_gives_none_without_entry():
    config = load_config()
    readings = deepcopy(SENTIMENT_READINGS)
    readings["technicals_4h"] = "Neutral"
    vote = sentiment(task_for(SE_WORKER), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert condition(vote, "summary_strong_sell_1h_and_4h")["passed"] is False


def test_sentiment_basic_price_action_is_mandatory():
    config = load_config()
    readings = deepcopy(SENTIMENT_READINGS)
    readings["basic_price_action"] = False
    vote = sentiment(task_for(SE_WORKER), readings, config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert condition(vote, "basic_price_action_at_level")["passed"] is False


def test_sentiment_recorded_session_problem_raises():
    config = load_config()
    with pytest.raises(SessionProblem, match="recorded login wall"):
        sentiment(task_for(SE_WORKER), with_session_problem(SENTIMENT_READINGS), config)
