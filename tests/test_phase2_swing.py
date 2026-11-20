"""Phase 2 swing workers — AT-24, AT-25 (recorded readings only).

No live page is loaded and no indicator is calculated. Insider Trend candles,
the current price, the CoinMarketCap Fear & Greed value and the order-block
reading are module-level recorded fixtures. AT-22 and AT-13 stay flagged and are
not used as passing tests here.
"""

from __future__ import annotations

from copy import deepcopy

import pytest

from nexora.browser import SessionProblem
from nexora.config import load_config
from nexora.schemas import validate
from nexora.workers.swing_fear_greed import evaluate as swing_fear_greed
from nexora.workers.swing_order_block import evaluate as swing_order_block

AS_OF = "2026-11-20T00:30:00+00:00"
DEADLINE = "2026-11-20T00:45:00+00:00"

# Recorded latest 18 CLOSED monthly candles (UTC). S = 80, R = 120, so
# M1 = 100 and M2 = 90: price 100 is Bullish, 95 is Middle, 85 is Bearish.
CLOSED_MONTHLY_CANDLES = [
    {"time": "2025-06-01", "open": 82, "high": 90, "low": 80, "close": 88},
    {"time": "2025-07-01", "open": 88, "high": 96, "low": 85, "close": 94},
    {"time": "2025-08-01", "open": 94, "high": 101, "low": 91, "close": 99},
    {"time": "2025-09-01", "open": 99, "high": 105, "low": 96, "close": 103},
    {"time": "2025-10-01", "open": 103, "high": 110, "low": 100, "close": 108},
    {"time": "2025-11-01", "open": 108, "high": 114, "low": 105, "close": 112},
    {"time": "2025-12-01", "open": 112, "high": 120, "low": 110, "close": 118},
    {"time": "2026-01-01", "open": 118, "high": 119, "low": 112, "close": 115},
    {"time": "2026-02-01", "open": 115, "high": 117, "low": 109, "close": 111},
    {"time": "2026-03-01", "open": 111, "high": 116, "low": 107, "close": 114},
    {"time": "2026-04-01", "open": 114, "high": 118, "low": 111, "close": 116},
    {"time": "2026-05-01", "open": 116, "high": 119, "low": 113, "close": 117},
    {"time": "2026-06-01", "open": 117, "high": 120, "low": 115, "close": 119},
    {"time": "2026-07-01", "open": 119, "high": 119, "low": 116, "close": 118},
    {"time": "2026-08-01", "open": 118, "high": 120, "low": 117, "close": 119},
    {"time": "2026-09-01", "open": 119, "high": 118, "low": 115, "close": 117},
    {"time": "2026-10-01", "open": 117, "high": 119, "low": 114, "close": 118},
    {"time": "2026-11-01", "open": 118, "high": 120, "low": 116, "close": 119},
]

FEAR_GREED_READINGS = {
    "data_time": AS_OF,
    "insider_trend_candles": deepcopy(CLOSED_MONTHLY_CANDLES),
    "price": 100.0,
    "fear_greed_value": 19,
    "fear_greed_time": AS_OF,
}

# Recorded order-block reading: drawn per NR-12 on 1D, still valid, touched.
ORDER_BLOCK_READINGS = {
    **deepcopy(FEAR_GREED_READINGS),
    "order_block": {
        "drawn": True,
        "timeframe": "1D",
        "zone": {"high": 98.0, "low": 95.0},
        "age_bars": 4,
        "invalidated": False,
        "touched": True,
        "impulse_atr_multiple": 3.2,
        "impulse_bars": 3,
        "candle_time": "2026-11-19T00:00:00+00:00",
    },
}


def make_task(worker: str, pair: str = "BTCUSDT", task_id: str = "T-SW-1",
              scan_id: str = "SCAN-SW-1", coin_hunting_passed: bool = True,
              caution_mode: str = "normal") -> dict:
    """Minimal recorded worker task; no live value and no secret."""
    return {
        "task_id": task_id,
        "scan_id": scan_id,
        "worker": worker,
        "pair": pair,
        "market": "spot",
        "as_of": AS_OF,
        "deadline": DEADLINE,
        "params": {
            "coin_hunting_passed": coin_hunting_passed,
            "caution_mode": caution_mode,
        },
    }


@pytest.fixture
def swing_config():
    return load_config()


def assert_clean_buy(vote: dict, worker: str, entry: float) -> None:
    """Every buy vote is schema valid, swing/long, and invents no watch price."""
    validate(vote, "vote")
    assert vote["worker"] == worker
    assert vote["verdict"] == "buy"
    assert vote["style"] == "swing"
    assert vote["direction"] == "long"
    assert vote["market"] == "spot"
    assert vote["entry"]["price"] == pytest.approx(entry)
    assert all(item["passed"] is True for item in vote["conditions"])
    assert "watch_levels" not in vote  # Q-16 conditions are not numeric prices
    assert "take_profits" not in vote  # PR-07/PR-08 added by the signal engine
    assert "stop" not in vote
    assert "First entry 30%" in vote["reasoning"]


# --- AT-25 / AT-24: swing Method 1 ------------------------------------------

def test_at25_fear_greed_index_19_gives_swing_buy(swing_config):
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), deepcopy(FEAR_GREED_READINGS), swing_config
    )
    assert_clean_buy(vote, "method-swing-fear-greed", 100.0)
    assert "bullish" in vote["reasoning"]
    assert "19" in vote["reasoning"]


def test_at25_fear_greed_index_9_records_dca_condition_without_invented_price(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["fear_greed_value"] = 9
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), readings, swing_config
    )
    assert_clean_buy(vote, "method-swing-fear-greed", 100.0)
    assert "index <= 9" in vote["reasoning"]
    assert "30%" in vote["reasoning"]
    assert any("E2_DCA_condition" in item["type"] for item in vote["evidence"])
    assert any("index <= 9" in item["ref"] for item in vote["evidence"])
    assert any("watch_levels_schema_gap" in item["type"] for item in vote["evidence"])


def test_fear_greed_index_20_gives_none(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["fear_greed_value"] = 20
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    assert "watch_levels" not in vote
    first_buy = next(item for item in vote["conditions"] if item["name"] == "fear_greed_first_buy_index")
    assert first_buy["passed"] is False
    assert first_buy["required"] == "index <= 19 for the first buy"


def test_at24_17_closed_candles_gives_no_reading_and_no_vote(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["insider_trend_candles"] = readings["insider_trend_candles"][:17]
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    present = next(item for item in vote["conditions"] if item["name"] == "insider_trend_reading_present")
    assert present["passed"] is False
    assert "fewer than 18 closed monthly candles" in str(present["actual"])


def test_bearish_zone_blocks_buy_even_at_index_19(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["price"] = 85.0  # below M2 = 90
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    zone_check = next(item for item in vote["conditions"] if item["name"] == "swing_spot_buy_permitted")
    assert zone_check["actual"]["zone"] == "bearish"
    assert zone_check["passed"] is False
    assert "futures short" in vote["reasoning"]
    assert "informational only" in vote["reasoning"]


def test_middle_zone_permits_with_caution(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["price"] = 95.0  # M2 = 90 <= 95 < M1 = 100
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), readings, swing_config
    )
    assert_clean_buy(vote, "method-swing-fear-greed", 95.0)
    zone_check = next(item for item in vote["conditions"] if item["name"] == "swing_spot_buy_permitted")
    assert zone_check["actual"]["zone"] == "middle"
    assert "transitional" in vote["reasoning"]
    assert "do not treat it as fully bullish" in vote["reasoning"]


def test_fear_greed_missing_value_gives_none(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["fear_greed_value"] = None
    vote = swing_fear_greed(
        make_task("method-swing-fear-greed"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


def test_fear_greed_session_problem_stops_voting(swing_config):
    readings = deepcopy(FEAR_GREED_READINGS)
    readings["session_problem"] = True
    readings["session_site"] = "CoinMarketCap"
    readings["session_reason"] = "login wall"
    with pytest.raises(SessionProblem):
        swing_fear_greed(make_task("method-swing-fear-greed"), readings, swing_config)


def test_fear_greed_coin_hunting_gate_failure_gives_none(swing_config):
    task = make_task("method-swing-fear-greed", coin_hunting_passed=False)
    vote = swing_fear_greed(task, deepcopy(FEAR_GREED_READINGS), swing_config)
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


# --- SO-01 / NR-12: swing Method 2 ------------------------------------------

def test_order_block_valid_touch_gives_buy_at_zone_high(swing_config):
    vote = swing_order_block(
        make_task("method-swing-order-block"), deepcopy(ORDER_BLOCK_READINGS), swing_config
    )
    assert_clean_buy(vote, "method-swing-order-block", 98.0)
    assert "1D" in vote["reasoning"]
    assert "zone high 98" in vote["reasoning"]
    assert any("E3_DCA_condition" in item["type"] for item in vote["evidence"])
    assert any("40%" in item["ref"] for item in vote["evidence"])
    assert "watch_levels" not in vote


def test_order_block_invalidated_gives_none(swing_config):
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["order_block"]["invalidated"] = True
    vote = swing_order_block(
        make_task("method-swing-order-block"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    check = next(item for item in vote["conditions"] if item["name"] == "order_block_not_invalidated")
    assert check["passed"] is False


def test_order_block_older_than_valid_bars_gives_none(swing_config):
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["order_block"]["age_bars"] = 31  # NR-12 ob_valid_bars = 30
    vote = swing_order_block(
        make_task("method-swing-order-block"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    check = next(item for item in vote["conditions"] if item["name"] == "order_block_within_valid_bars")
    assert check["passed"] is False
    assert check["required"] == "age <= 30 candles"


def test_order_block_untouched_gives_none(swing_config):
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["order_block"]["touched"] = False
    vote = swing_order_block(
        make_task("method-swing-order-block"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


def test_order_block_method2_requires_fear_greed_index_20_gives_none(swing_config):
    # C-17: the book's Method 2 omits Fear & Greed; the owner made it mandatory.
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["fear_greed_value"] = 20
    vote = swing_order_block(
        make_task("method-swing-order-block"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote
    check = next(item for item in vote["conditions"] if item["name"] == "fear_greed_first_buy_index")
    assert check["passed"] is False


def test_order_block_bearish_zone_blocks_buy(swing_config):
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["price"] = 85.0
    vote = swing_order_block(
        make_task("method-swing-order-block"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


def test_order_block_17_candles_gives_no_reading_and_no_vote(swing_config):
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["insider_trend_candles"] = readings["insider_trend_candles"][:17]
    vote = swing_order_block(
        make_task("method-swing-order-block"), readings, swing_config
    )
    validate(vote, "vote")
    assert vote["verdict"] == "none"
    assert "entry" not in vote


def test_order_block_session_problem_stops_voting(swing_config):
    readings = deepcopy(ORDER_BLOCK_READINGS)
    readings["session_problem"] = True
    readings["session_site"] = "TradingView"
    readings["session_reason"] = "captcha"
    with pytest.raises(SessionProblem):
        swing_order_block(make_task("method-swing-order-block"), readings, swing_config)
