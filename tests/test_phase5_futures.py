"""Phase 5 futures — AT-04/05/06/08/15/20/21/24/31/38/39.

Every reading comes from tests/fixtures/phase5. No live page is read, no
indicator is calculated independently, no secret is used and no signal is
published. The extraction method stays OPEN — not implemented.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone

import pytest

from nexora.browser import RecordedPageReader, SessionProblem
from nexora.config import Config, load_config
from nexora.loss_guard import LossGuard
from nexora.orchestrator.confirmation import Confirmator
from nexora.orchestrator.decisions import DecisionLog
from nexora.orchestrator.recheck import recheck_vote, still_true
from nexora.schemas import validate
from nexora.signals import SignalEngine
from nexora.support.futures_risk import (
    combined_risk_pct, leverage_within_cap, risk_within_cap, stop_distance, stop_from_zone,
)
from nexora.support.liquidation import (
    ESTIMATE_FLAG, evaluate as liquidation, resolve_source,
)
from nexora.support.market_context import insider_levels
from nexora.workers import FUTURES_WORKERS as FUTURES_WORKER_FUNCTIONS

from conftest import AS_OF, load_fixture, make_task, recorded_vote

FUTURES_READINGS = load_fixture("phase5", "futures_readings.json")
LIQUIDATION_FIXTURE = load_fixture("phase5", "liquidation.json")
PAIR = "FUTUSDT"
ENTRY = 85.0
STOP = 95.0  # a short stop sits above the entry; no distance cap is applied

# The hidden-bearish timeframe is OPEN (no OI id), so it must be supplied by the
# task. It is never assumed from the spot method or picked as a repo default.
TASK_TIMEFRAMES = {
    "method-fut-insider-trend-bearish": None,
    "method-fut-hidden-bearish": "1H",
    "method-fut-rsi-extremes": "15m",
    "method-fut-vi-ema-cross": "15m",
}


def future_task(worker: str) -> dict:
    task = make_task(worker, pair=PAIR, market="futures")
    timeframe = TASK_TIMEFRAMES[worker]
    if timeframe:
        task["timeframe"] = timeframe
    return task


def worker_vote(worker: str, config, readings: dict | None = None) -> dict:
    fn = FUTURES_WORKER_FUNCTIONS[worker]
    return fn(future_task(worker), deepcopy(readings or FUTURES_READINGS["workers"][worker]), config)


@pytest.fixture
def future_votes(config) -> dict[str, dict]:
    return {worker: worker_vote(worker, config) for worker in FUTURES_WORKER_FUNCTIONS}


def _fresh_current(votes) -> dict[str, dict]:
    """Recored values still true at release, per worker and condition name."""
    return {
        vote["worker"]: {item["name"]: deepcopy(item["actual"]) for item in vote["conditions"]}
        for vote in votes
    }


def _confirm(config, votes, *, direction="short", current=None):
    log = DecisionLog()
    current = _fresh_current(votes) if current is None else current
    result = Confirmator(config, log).confirm(
        "SCAN-1", PAIR, "futures", direction, votes,
        gates_passed=True, news_allows=True, recent_keys=set(),
        current_by_worker=current, now=AS_OF,
    )
    return result, log


def _build_short_signal(config, listings, votes, **kwargs):
    confirmation = Confirmator(config, DecisionLog()).confirm(
        "SCAN-1", PAIR, "futures", "short", votes,
        gates_passed=True, news_allows=True, recent_keys=set(),
        current_by_worker=_fresh_current(votes), now=AS_OF,
    )
    assert confirmation.confirmed is True
    return SignalEngine(config, now=lambda: AS_OF).build(
        confirmation, listings, AS_OF,
        stop_loss={"price": STOP, "rule": "FU-01", **kwargs},
    )


def _config_with_recorded_source(page_key: str, method: str = "playwright") -> Config:
    """A config whose official source was recorded during discovery (not OPEN)."""
    document = deepcopy(load_config()._document)
    parameters = document["parameters"]
    parameters["futures_liquidation_source"]["value"] = page_key
    parameters["futures_liquidation_source"]["status"] = "APPROVED"
    parameters["futures_liquidation_read_method"]["value"] = method
    return Config(document)


# --- A1–A5 / AT-24 / AT-04: the four futures workers --------------------------

def test_at24_insider_formula_and_closed_candle_rule(config):
    readings = FUTURES_READINGS["workers"]["method-fut-insider-trend-bearish"]
    trend = insider_levels(readings["monthly_candles"], ENTRY, config, count_key="it_candle_count")
    assert trend["reading_present"] is True
    assert trend["levels"]["S"] == 80
    assert trend["levels"]["M2"] == 90
    assert trend["levels"]["M1"] == 100
    assert trend["levels"]["R"] == 120
    assert trend["zone"] == "bearish"  # full Bearish, not "ST Bearish"
    fewer = insider_levels(readings["monthly_candles"][:17], ENTRY, config, count_key="it_candle_count")
    assert fewer["reading_present"] is False
    assert "18" in fewer["reason"]


def test_at04_all_four_workers_emit_schema_valid_short_votes(config, future_votes):
    assert set(future_votes) == set(FUTURES_WORKER_FUNCTIONS)
    for worker, vote in future_votes.items():
        validate(vote, "vote")
        assert vote["worker"] == worker
        assert vote["market"] == "futures"
        assert vote["style"] == "scalp"
        assert vote["direction"] == "short"
        assert vote["verdict"] == "sell"
        assert vote["entry"]["price"] == ENTRY
        assert vote["conditions"] and all(item["passed"] is True for item in vote["conditions"])
        assert vote["rule_ids"] and vote["evidence"]
        assert any("recorded" in item["ref"] or "capture" in item["type"] for item in vote["evidence"])
        assert "tradingview" in vote["reasoning"].lower()  # entry comes only from the recorded reading


def test_at04_insider_st_bearish_is_ignored_and_17_candles_give_no_vote(config):
    readings = deepcopy(FUTURES_READINGS["workers"]["method-fut-insider-trend-bearish"])
    readings["latest_price"] = 95.0  # Middle zone, never "ST Bearish"
    middle = worker_vote("method-fut-insider-trend-bearish", config, readings)
    assert middle["verdict"] == "none"
    assert "ST Bearish" in middle["reasoning"]
    assert any("st_bearish_ignored" in item["type"] for item in middle["evidence"])

    short = deepcopy(FUTURES_READINGS["workers"]["method-fut-insider-trend-bearish"])
    short["monthly_candles"] = short["monthly_candles"][:17]
    assert worker_vote("method-fut-insider-trend-bearish", config, short)["verdict"] == "none"


def test_at06_failed_condition_downgrades_every_worker_to_none(config):
    cases = {}
    insider = deepcopy(FUTURES_READINGS["workers"]["method-fut-insider-trend-bearish"])
    insider["latest_price"] = 95.0
    cases["method-fut-insider-trend-bearish"] = insider

    hidden = deepcopy(FUTURES_READINGS["workers"]["method-fut-hidden-bearish"])
    hidden["pivot_highs"][1]["rsi"] = 50  # outside the flagged 60-75 zone
    hidden["bars_between_pivots"] = 60  # also breaks the mirror, so no vote at all
    cases["method-fut-hidden-bearish"] = hidden

    rsi = deepcopy(FUTURES_READINGS["workers"]["method-fut-rsi-extremes"])
    rsi["rsi"] = 75  # exactly on a display line, inside no voting band
    cases["method-fut-rsi-extremes"] = rsi

    vi = deepcopy(FUTURES_READINGS["workers"]["method-fut-vi-ema-cross"])
    vi["ema_fast_latest"] = 101  # no fresh cross on the latest closed candle
    cases["method-fut-vi-ema-cross"] = vi

    for worker, readings in cases.items():
        vote = worker_vote(worker, config, readings)
        validate(vote, "vote")
        assert vote["verdict"] == "none"
        assert vote.get("entry") is None
        assert any(item["passed"] is False for item in vote["conditions"])


def test_at04_bullish_mirror_votes_long_only_when_enabled(config):
    readings = deepcopy(FUTURES_READINGS["workers"]["method-fut-insider-trend-bearish"])
    readings["latest_price"] = 100.0  # Bullish zone
    enabled = worker_vote("method-fut-insider-trend-bearish", config, readings)
    assert enabled["verdict"] == "buy" and enabled["direction"] == "long"
    evidence_text = " ".join(item["type"] + " " + item["ref"] for item in enabled["evidence"])
    assert "fut_it_bullish_long_enabled" in evidence_text

    disabled = worker_vote(
        "method-fut-insider-trend-bearish",
        config.overlay({"fut_it_bullish_long_enabled": False}),
        readings,
    )
    assert disabled["verdict"] == "none"


def test_at04_rsi_extremes_reject_unapproved_timeframe(config):
    readings = deepcopy(FUTURES_READINGS["workers"]["method-fut-rsi-extremes"])
    task = future_task("method-fut-rsi-extremes")
    task["timeframe"] = "5m"  # OPEN — not implemented
    vote = FUTURES_WORKER_FUNCTIONS[task["worker"]](task, readings, config)
    assert vote["verdict"] == "none"
    assert any("open_5m_1m" in item["type"] for item in vote["evidence"])


# --- AT-08: code re-check of every new condition ------------------------------

def test_at08_futures_conditions_are_rechecked_against_the_single_config(config, future_votes):
    votes = list(future_votes.values())
    for vote in votes:
        assert recheck_vote(vote, config) == ()
        current = _fresh_current(votes)[vote["worker"]]
        assert still_true(vote, current, config) == ()


def test_at08_tampered_futures_threshold_and_unknown_condition_fail_closed(config, future_votes):
    for vote in future_votes.values():
        bad = deepcopy(vote)
        target = next(item for item in bad["conditions"] if isinstance(item["required"], dict))
        key = next(iter(target["required"]))
        value = target["required"][key]
        target["required"][key] = value + 1 if isinstance(value, (int, float)) else "wrong"
        problems = recheck_vote(bad, config)
        assert problems and "single config file" in problems[0]

    unknown = deepcopy(next(iter(future_votes.values())))
    unknown["conditions"].append({
        "name": "not_a_defined_checker", "required": {}, "actual": {},
        "passed": True, "data_time": AS_OF.isoformat(),
    })
    assert any("no code re-check" in problem for problem in recheck_vote(unknown, config))


def test_at05_failed_release_reading_drops_futures_vote(config, future_votes):
    votes = list(future_votes.values())[:3]  # the minimum needed to confirm
    target = votes[0]
    flipped = _fresh_current(votes)
    flipped[target["worker"]][target["conditions"][0]["name"]] = {
        "coin_hunting_passed": False, "caution_mode": "normal"
    }
    result, log = _confirm(config, votes, current=flipped)
    assert result.confirmed is False
    assert any("no longer fully true at release" in reason for reason in log.reasons("SCAN-1"))


# --- B1–B4 / AT-04 / AT-07: confirmation --------------------------------------

def test_at04_three_futures_shorts_confirm_two_do_not(config, future_votes):
    votes = list(future_votes.values())
    confirmed, _ = _confirm(config, votes)
    assert confirmed.confirmed is True
    assert confirmed.style == "scalp"
    assert len(confirmed.votes) == 4  # all four agree; CF-05 needs at least three
    assert confirmed.signal_request["direction"] == "short"

    two, log = _confirm(config, votes[:2])
    assert two.confirmed is False
    assert any("3 of 4" in reason for reason in log.reasons("SCAN-1"))


def test_at07_futures_never_mixed_with_spot_or_wrong_direction(config, future_votes):
    votes = list(future_votes.values())[:3]
    spot = recorded_vote("method-hidden-bullish", pair=PAIR, market="futures", direction="short")
    mixed, log = _confirm(config, [*votes, spot])
    assert mixed.confirmed is False
    assert any("unknown worker" in reason for reason in log.reasons("SCAN-1"))

    long_vote = recorded_vote(votes[0]["worker"], pair=PAIR, market="futures", direction="long")
    wrong, log = _confirm(config, [*votes, long_vote])
    assert wrong.confirmed is False
    assert any("different pair, market or direction" in reason for reason in log.reasons("SCAN-1"))

    buy_verdict = recorded_vote(
        votes[0]["worker"], pair=PAIR, market="futures", direction="short", verdict="buy"
    )
    wrong_verdict, log = _confirm(config, [*votes, buy_verdict])
    assert wrong_verdict.confirmed is False
    assert any("sell verdict" in reason for reason in log.reasons("SCAN-1"))


def test_at08_failed_condition_vote_is_never_counted_for_futures(config, future_votes):
    votes = list(future_votes.values())[:3]
    bad = deepcopy(votes[0])
    bad["verdict"] = "none"
    bad["conditions"][0]["passed"] = False
    result, log = _confirm(config, [bad, *votes[1:]])
    assert result.confirmed is False
    assert any("failed condition" in reason for reason in log.reasons("SCAN-1"))


# --- C1–C5 / AT-15 / AT-39: futures risk maths and signal ---------------------

def test_at15_short_signal_has_stop_three_tps_and_percentage_sizing(config, listings, future_votes):
    votes = list(future_votes.values())[:3]
    built = _build_short_signal(config, listings, votes)
    assert built.ok is True
    signal = built.signal
    validate(signal, "signal")
    assert signal["market"] == "futures"
    assert signal["direction"] == "short"
    assert signal["stop_loss"]["price"] == STOP
    assert signal["futures"]["risk_pct"] == 1
    assert signal["futures"]["leverage"] == 5
    assert signal["futures"]["margin_mode"] == "isolated"
    assert [entry["size_pct"] for entry in signal["entries"]] == [50]
    for entry in signal["entries"]:
        assert len(entry["take_profits"]) == 3
        assert [tp["r_multiple"] for tp in entry["take_profits"]] == [1, 2, 3]
        assert [tp["close_pct"] for tp in entry["take_profits"]] == [40, 30, 30]
        # Short take profits sit BELOW the entry, not above it.
        assert [tp["price"] for tp in entry["take_profits"]] == [75.0, 65.0, 55.0]


def test_at15_futures_without_stop_invalid_and_risk_cap_enforced(config, listings, future_votes):
    votes = list(future_votes.values())[:3]
    confirmation = Confirmator(config, DecisionLog()).confirm(
        "SCAN-1", PAIR, "futures", "short", votes,
        gates_passed=True, news_allows=True, recent_keys=set(),
        current_by_worker=_fresh_current(votes), now=AS_OF,
    )
    engine = SignalEngine(config, now=lambda: AS_OF)
    assert engine.build(confirmation, listings, AS_OF).ok is False
    assert engine.build(confirmation, listings, AS_OF,
                        stop_loss={"price": STOP}).ok is True

    over_risk = config.overlay({"futures_risk_pct": 6})
    assert "limits" in SignalEngine(over_risk, now=lambda: AS_OF).build(
        confirmation, listings, AS_OF, stop_loss={"price": STOP}
    ).reason


def test_at39_no_stop_distance_cap_but_risk_cap_stays(config):
    assert config.get("stop_max_pct") is None
    assert risk_within_cap(config) is True
    assert risk_within_cap(config.overlay({"futures_risk_pct": 6})) is False
    assert leverage_within_cap(config) is True
    assert stop_distance(ENTRY, STOP) == 10
    far = stop_from_zone(90, 20, "short", config)
    assert far["ok"] is True and far["price"] == 100  # 90 + 0.5 x 20
    assert far["stop_max_pct"] is None
    # A stop 29% away is not rejected merely for its distance (AT-39).
    assert stop_distance(ENTRY, 110.0) > 5  # percent of entry, no cap applied
    entries = [{"price": ENTRY, "size_pct": pct} for pct in (50, 30, 20)]
    assert combined_risk_pct(entries, STOP, config) == pytest.approx(11.764705882352942)


# --- AT-38 / AT-15: exact liquidation and flagged fallback --------------------

def test_at38_exact_liquidation_playwright_method_and_scan_cache(config):
    page_key = "binance_liquidation_tiers_recorded"
    recorded = _config_with_recorded_source(page_key)
    reader = RecordedPageReader(LIQUIDATION_FIXTURE["documents"])
    assert resolve_source(recorded, page_reader=reader) is not None
    cache: dict = {}
    first = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", recorded,
                        page_reader=reader, cache=cache)
    assert first.verified is True and first.is_exact is True
    assert first.exact_price == 76.5 and first.shown_price == 76.5
    assert first.flag is None
    assert first.evidence["read_method"] == "playwright"
    assert first.evidence["source"] == page_key
    assert first.evidence["tier_data"]
    assert reader.reads == [("binance", page_key)]

    cached = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", recorded,
                         page_reader=reader, cache=cache)
    assert cached is first
    assert reader.reads == [("binance", page_key)]  # one read per scan and as_of

    later = AS_OF + timedelta(minutes=15)
    liquidation(PAIR, later, ENTRY, STOP, "short", recorded, page_reader=reader, cache=cache)
    assert len(reader.reads) == 2  # a different as_of is a different cache key


def test_at38_exact_liquidation_readonly_api_method_matches_evidence(config):
    method = "binance_readonly_api"
    recorded = _config_with_recorded_source("binance_liquidation_tiers_recorded", method)
    document = LIQUIDATION_FIXTURE["documents"]["binance_liquidation_tiers_recorded"]

    def client(symbol, as_of):
        assert symbol == PAIR and as_of == AS_OF
        return {**deepcopy(document["payload"]), "read_method": method,
                "source": "binance_liquidation_tiers_recorded",
                "captured_at": document["captured_at"],
                "source_ref": document["source_ref"]}

    result = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", recorded, api_client=client)
    assert result.verified is True and result.exact_price == 76.5
    assert result.evidence["read_method"] == method
    assert result.evidence["source"] and result.evidence["source_ref"]
    assert result.evidence["tier_data"]
    assert result.evidence["captured_at"] == document["captured_at"]


@pytest.mark.parametrize("document_key", [
    "binance_liquidation_tiers_stale",
    "binance_liquidation_tiers_ambiguous",
    "binance_liquidation_tiers_hurdle",
])
def test_at38_unverified_readings_never_show_exact_price(config, document_key):
    recorded = _config_with_recorded_source(document_key)
    reader = RecordedPageReader(LIQUIDATION_FIXTURE["documents"])
    result = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", recorded, page_reader=reader)
    assert result.verified is False and result.is_exact is False
    assert result.exact_price is None
    assert result.shown_price == 105.0  # PROPOSED FU-04: 2 x stop distance
    assert result.flag == ESTIMATE_FLAG and "estimate, not exact" in result.flag
    assert "UNVERIFIED" in result.reason


def test_at38_open_or_missing_source_and_wrong_cache_scope_fall_back(config):
    # The shipped config leaves the official address OPEN — never guessed.
    missing = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", config)
    assert missing.verified is False and missing.exact_price is None
    assert missing.flag == ESTIMATE_FLAG

    wrong_scope = config.overlay({"futures_liquidation_cache_scope": "run"})
    assert "one scan" in liquidation(PAIR, AS_OF, ENTRY, STOP, "short", wrong_scope).reason


def test_at38_session_hurdle_is_a_flagged_fallback_not_a_bypass(config):
    recorded = _config_with_recorded_source("binance_liquidation_tiers_recorded")
    hurdle_documents = {
        "binance_liquidation_tiers_recorded":
            LIQUIDATION_FIXTURE["documents"]["binance_liquidation_tiers_hurdle"]
    }
    reader = RecordedPageReader(hurdle_documents)
    with pytest.raises(SessionProblem):
        reader.read("binance", "hurdle", key="binance_liquidation_tiers_recorded")
    result = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", recorded, page_reader=reader)
    assert result.verified is False and result.exact_price is None
    assert result.flag == ESTIMATE_FLAG
    assert "SessionProblem" in result.reason


def test_at15_engine_shows_exact_or_flagged_estimate_only(config, listings, future_votes):
    votes = list(future_votes.values())[:3]
    fallback = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", config)
    built = _build_short_signal(config, listings, votes,
                                liquidation=fallback.as_mapping())
    assert built.ok is True
    assert built.signal["futures"]["liquidation_price"] == 105.0
    assert any("estimate, not exact" in item for item in built.signal["fallback_used"])

    recorded = _config_with_recorded_source("binance_liquidation_tiers_recorded")
    exact = liquidation(PAIR, AS_OF, ENTRY, STOP, "short", recorded,
                        page_reader=RecordedPageReader(LIQUIDATION_FIXTURE["documents"]))
    built_exact = _build_short_signal(config, listings, votes,
                                      liquidation=exact.as_mapping())
    assert built_exact.ok is True
    assert built_exact.signal["futures"]["liquidation_price"] == 76.5
    assert "fallback_used" not in built_exact.signal


# --- D1/D2 / AT-20 / AT-21 / AT-31: lifecycle and safety ---------------------

def test_at20_at21_futures_lifecycle_on_a_phase5_short(config, listings, future_votes):
    built = _build_short_signal(config, listings, list(future_votes.values())[:3])
    assert built.ok is True
    signal = built.signal
    guard = LossGuard(config, now=lambda: AS_OF)

    stopped = guard.futures_stop_hit(signal, at=AS_OF)
    assert stopped.type == "cooldown"
    assert guard.is_in_cooldown(PAIR, "short", at=AS_OF + timedelta(hours=12)) is True
    assert guard.is_in_cooldown(PAIR, "long", at=AS_OF + timedelta(hours=12)) is False
    assert "buy more" not in stopped.reason.lower()

    after_tp1 = guard.futures_after_tp1(signal)
    assert after_tp1.type == "stop_to_break_even"
    assert after_tp1.new_stop == ENTRY


def test_at31_futures_signal_carries_disclaimer_and_never_publishes(config, listings, future_votes):
    built = _build_short_signal(config, listings, list(future_votes.values())[:3])
    assert built.ok is True
    signal = built.signal
    assert "information only" in signal["disclaimer"].lower()
    assert signal["status"] == "confirmed"
    for phrase in ("guaranteed profit", "risk-free", "will make money", "certain profit"):
        assert phrase not in signal["disclaimer"].lower()
    for forbidden in ("order", "wallet", "withdrawal"):
        assert forbidden not in signal or forbidden in ("order_block",)
