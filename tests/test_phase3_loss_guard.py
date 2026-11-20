"""Phase 3 Loss Guard — AT-17…AT-21, PA-06/PA-07 DCA checks.

All prices, candles, readings and fills are recorded fixture values written
inline. No live data, no network, no real key and no trading order is used.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import timedelta

from conftest import AS_OF, load_fixture, recorded_vote
from nexora.loss_guard import (
    LossGuard,
    check_dca1,
    check_dca2,
    read_fills,
)
from nexora.orchestrator.confirmation import Confirmation, FUTURES_WORKERS
from nexora.schemas import validate
from nexora.signals import SignalEngine

SPOT_WORKERS = ("method-hidden-bullish", "method-support-rsi", "method-engulfing-candle")
RULE_PREFIXES = ("LG-", "PR-", "PA-", "FU-", "NR-")
SECRET_LOOKALIKE = "BINANCE_API_SECRET=fake-value-never-log"

DCA1_PASS = {
    "data_time": AS_OF.isoformat(),
    "trend_1d": "up",
    "support_resistance_1d": True,
    "chart_4h": True,
    "engulfing_4h": True,
    "rsi_4h": 31,
    "rsi_2h": 35,
    "liquidity": {"12h": True, "24h": True, "48h": True},
}

DCA2_PASS_BUT_OPEN = {
    "data_time": AS_OF.isoformat(),
    "trend_1d": "up",
    "support_resistance_1d": True,
    "engulfing_1d": True,
    "rsi_1d": 31,
    "rsi_4h": 35,
    "liquidity": {"12h": True, "24h": True, "48h": True},
}


def _signal(config, *, pair="BTCUSDT", market="spot", direction="long",
            style="scalp", price=100.0, stop_loss=None):
    """Build and validate a schema-valid shadow signal from recorded votes."""
    workers = SPOT_WORKERS if market == "spot" else tuple(sorted(FUTURES_WORKERS)[:3])
    votes = [recorded_vote(worker, pair=pair, market=market, direction=direction,
                           style=style, price=price) for worker in workers]
    engine = SignalEngine(config, now=lambda: AS_OF)
    built = engine.build(
        Confirmation(True, style, tuple(votes), "confirmed"),
        load_fixture("phase1", "listings.json"), AS_OF, stop_loss=stop_loss,
    )
    assert built.ok is True, built.reason
    validate(built.signal, "signal")
    return built.signal


def _with_readings(signal, *, dca1=None, dca2=None):
    result = deepcopy(signal)
    readings = {}
    if dca1 is not None:
        readings["E2"] = deepcopy(dca1)
    if dca2 is not None:
        readings["E3"] = deepcopy(dca2)
    result["dca_readings"] = readings
    return result


def _assert_known_rules(action):
    assert action.rule_ids
    assert all(rule.startswith(RULE_PREFIXES) for rule in action.rule_ids)


# --- PA-06 / PA-07: the DCA check lists -------------------------------------

def test_dca1_all_seven_checks_true(config):
    result = check_dca1(DCA1_PASS, config)
    assert result.passed is True
    assert len(result.checks) == 7
    assert all(item["passed"] is True for item in result.checks)
    assert set(result.rule_ids) == {"PA-06", "NR-08", "NR-13"}
    names = [item["name"] for item in result.checks]
    assert "4H RSI within the exact band" in names
    assert "2H RSI above 4H RSI" in names


def test_dca1_one_false_check_fails_the_whole_list(config):
    readings = deepcopy(DCA1_PASS)
    readings["engulfing_4h"] = False
    result = check_dca1(readings, config)
    assert result.passed is False
    failed = [item["name"] for item in result.checks if not item["passed"]]
    assert failed == ["Engulfing candle on the 4H chart"]
    assert "not fully true" in result.reason


def test_dca1_rsi_band_and_strict_momentum_from_config(config):
    readings = deepcopy(DCA1_PASS)
    readings["rsi_4h"] = 29  # outside the exact 30-33 band
    readings["rsi_2h"] = 30
    result = check_dca1(readings, config)
    assert result.passed is False
    rsi_check = next(item for item in result.checks if item["name"] == "4H RSI within the exact band")
    assert rsi_check["passed"] is False
    assert "30" in rsi_check["required"] and "33" in rsi_check["required"]

    equal = deepcopy(DCA1_PASS)
    equal["rsi_2h"] = equal["rsi_4h"]  # equal is not strictly greater
    equal_result = check_dca1(equal, config)
    momentum = next(item for item in equal_result.checks if item["name"] == "2H RSI above 4H RSI")
    assert momentum["passed"] is False


def test_dca2_is_never_validated_because_1d_rsi_band_is_open(config):
    result = check_dca2(DCA2_PASS_BUT_OPEN, config)
    assert result.passed is False
    assert "OPEN — not implemented" in result.reason
    assert len(result.checks) == 6
    rsi_check = next(item for item in result.checks if item["name"] == "1D RSI near 30")
    assert rsi_check["passed"] is False
    assert "OPEN — not implemented" in rsi_check["required"]
    # Every other recorded check can be true; DCA-2 still fails closed.
    others = [item for item in result.checks if item is not rsi_check]
    assert all(item["passed"] is True for item in others)
    assert set(result.rule_ids) == {"PA-07", "NR-08", "NR-13"}


# --- AT-19: -1% watch, -3% DCA, never sell ----------------------------------

def test_at19_minus_one_percent_watch_then_minus_three_percent_dca_buy(config):
    signal = _with_readings(_signal(config), dca1=DCA1_PASS)
    guard = LossGuard(config, now=lambda: AS_OF)

    watch = guard.evaluate_spot(signal, 99.0)
    assert watch.type == "watch"
    assert "watch" in watch.reason.lower()
    assert "re-check" in watch.reason.lower()
    assert "LG-01" in watch.rule_ids
    _assert_known_rules(watch)

    buy = guard.evaluate_spot(signal, 97.0)
    assert buy.type == "buy_now"
    assert "LG-02" in buy.rule_ids
    assert any(rule.startswith("PA-") for rule in buy.rule_ids)
    assert buy.data_time == AS_OF.isoformat()
    _assert_known_rules(buy)

    for action in (watch, buy):
        assert not any(phrase in action.reason.lower() for phrase in ("sell now", "place a sell", "exit the trade"))
        assert "order" not in dict(action.__dict__), "no order field may exist"


def test_at19_minus_three_percent_skip_when_a_dca_check_fails(config):
    readings = deepcopy(DCA1_PASS)
    readings["liquidity"]["48h"] = False
    signal = _with_readings(_signal(config), dca1=readings)
    skip = LossGuard(config, now=lambda: AS_OF).evaluate_spot(signal, 97.0)
    assert skip.type == "skip"
    assert "no buy instruction" in skip.reason.lower()
    assert skip.average_take_profits is None
    _assert_known_rules(skip)


def test_at19_news_or_setup_block_prevents_a_buy_instruction(config):
    signal = _with_readings(_signal(config), dca1=DCA1_PASS)
    guard = LossGuard(config, now=lambda: AS_OF)
    news_blocked = guard.evaluate_spot(signal, 97.0, news_allows=False)
    setup_blocked = guard.evaluate_spot(signal, 97.0, setup_ok=False)
    for action in (news_blocked, setup_blocked):
        assert action.type == "skip"
        assert "no buy instruction" in action.reason.lower()
        assert "sell" not in action.reason.lower()


# --- AT-17: 0.2% watch arrival ----------------------------------------------

def test_at17_arrival_within_point_two_percent_runs_dca1(config):
    signal = _with_readings(_signal(config), dca1=DCA1_PASS)
    signal["entries"][1]["price"] = 90.0  # recorded watch level E2
    guard = LossGuard(config, now=lambda: AS_OF)

    arrived = guard.watch_arrival(signal, 89.82)  # exactly 0.2% away
    assert arrived is not None
    assert arrived.type == "buy_now"
    assert "PR-04" in arrived.rule_ids and "NR-22" in arrived.rule_ids
    _assert_known_rules(arrived)

    outside = guard.watch_arrival(signal, 89.811)  # 0.21% away
    assert outside is None


def test_at17_arrival_outside_band_and_e3_open_band(config):
    signal = _with_readings(_signal(config), dca1=DCA1_PASS, dca2=DCA2_PASS_BUT_OPEN)
    signal["entries"][1]["price"] = 90.0
    signal["entries"][2]["price"] = 80.0
    guard = LossGuard(config, now=lambda: AS_OF)
    assert guard.watch_arrival(signal, 90.5) is None  # about 0.56% away

    e3 = guard.watch_arrival(signal, 79.84)  # 0.2% below the E3 level
    assert e3 is not None
    assert e3.type == "skip"
    assert "OPEN — not implemented" in e3.reason
    assert "PA-07" in e3.rule_ids
    _assert_known_rules(e3)


# --- AT-18: weighted average and derived take profits -----------------------

FILLS = [
    {"label": "E1", "price": 100.0, "size_pct": 30},
    {"label": "E2", "price": 90.0, "size_pct": 30},
    {"label": "E3", "price": 80.0, "size_pct": 40},
]


def test_at18_weighted_average_and_take_profits_when_display_enabled(config):
    enabled = config.overlay({"loss_guard_weighted_average_display": "enabled"})
    signal = _signal(enabled)
    action = LossGuard(enabled, now=lambda: AS_OF).apply_fill(signal, deepcopy(FILLS))
    assert action.type == "hold"  # DCA-2 was the last fill
    assert action.average == 89.0
    assert [round(tp["price"], 2) for tp in action.average_take_profits] == [89.89, 90.78, 91.67]
    assert [tp["pct"] for tp in action.average_take_profits] == [1, 2, 3]
    assert action.money_in_coin == 100.0
    assert "Recovery is not guaranteed" in action.reason
    assert "LG-04" in action.rule_ids
    assert "extra information" in action.reason
    _assert_known_rules(action)


def test_at18_display_disabled_still_computes_but_hides_derived_tps(config):
    assert config.require("loss_guard_weighted_average_display") == "disabled"
    signal = _signal(config)
    action = LossGuard(config, now=lambda: AS_OF).apply_fill(signal, deepcopy(FILLS))
    assert action.average == 89.0
    assert action.average_take_profits is None
    assert "not displayed" in action.reason
    stored = action.evidence[0]["derived_take_profits"]
    assert [round(tp["price"], 2) for tp in stored] == [89.89, 90.78, 91.67]


def test_at18_first_dca_fill_is_a_dca_result_not_a_hold(config):
    signal = _signal(config)
    action = LossGuard(config, now=lambda: AS_OF).apply_fill(signal, deepcopy(FILLS[:2]))
    assert action.type == "dca_result"
    assert action.average == 95.0  # (100*30 + 90*30)/60
    assert "LG-04" not in action.rule_ids


# --- AT-20: futures stop, cooldown, never add to the loser -------------------

def test_at20_twenty_four_hour_cooldown_per_coin_and_direction(config):
    signal = _signal(config, pair="FUTUSDT", market="futures", stop_loss={"price": 95, "rule": "FU-01"})
    guard = LossGuard(config, now=lambda: AS_OF)
    action = guard.futures_stop_hit(signal, at=AS_OF)
    assert action.type == "cooldown"
    assert set(("LG-05", "NR-24", "FU-08")).issubset(set(action.rule_ids))
    assert action.cooldown_until == (AS_OF + timedelta(hours=24)).isoformat()
    assert "no order is placed" in action.reason
    assert "buy more" not in action.reason.lower()
    _assert_known_rules(action)

    assert guard.is_in_cooldown("FUTUSDT", "long", at=AS_OF + timedelta(hours=12)) is True
    assert guard.is_in_cooldown("FUTUSDT", "long", at=AS_OF + timedelta(hours=24)) is False
    assert guard.is_in_cooldown("FUTUSDT", "short", at=AS_OF + timedelta(hours=12)) is False
    assert guard.is_in_cooldown("ETHUSDT", "long", at=AS_OF + timedelta(hours=12)) is False


# --- AT-21: stop to break-even ----------------------------------------------

def test_at21_after_tp1_stop_moves_to_entry(config):
    signal = _signal(config, pair="FUTUSDT", market="futures", stop_loss={"price": 97, "rule": "FU-01"})
    guard = LossGuard(config, now=lambda: AS_OF)
    action = guard.futures_after_tp1(signal)
    assert action.type == "stop_to_break_even"
    assert action.new_stop == 100.0
    assert "break-even" in action.reason.lower()
    assert "LG-06" in action.rule_ids
    assert not any(phrase in action.reason.lower() for phrase in ("guaranteed profit", "will make money", "certain profit"))
    _assert_known_rules(action)


# --- Safety: no secret in any output ----------------------------------------

def test_no_secret_appears_in_any_loss_guard_output(config):
    signal = _with_readings(_signal(config), dca1=DCA1_PASS, dca2=DCA2_PASS_BUT_OPEN)
    signal["recorded_note"] = SECRET_LOOKALIKE
    signal["dca_readings"]["E2"]["api_secret"] = SECRET_LOOKALIKE
    signal["dca_readings"]["E3"]["api_secret"] = SECRET_LOOKALIKE
    guard = LossGuard(config, now=lambda: AS_OF)

    class Recorder:
        api_key = SECRET_LOOKALIKE

        def fills(self, pair):
            return deepcopy(FILLS)

    actions = [
        guard.evaluate_spot(signal, 99.0),
        guard.evaluate_spot(signal, 97.0),
        guard.watch_arrival(signal, 89.82),
        guard.apply_fill(signal, read_fills(Recorder(), "BTCUSDT")),
        guard.futures_stop_hit(signal, at=AS_OF),
        guard.futures_after_tp1(signal),
    ]
    for action in actions:
        assert action is None or SECRET_LOOKALIKE not in str(action.__dict__)
        if action is not None:
            _assert_known_rules(action)
