"""Phase 2 support workers and browser reading path (recorded fixtures only)."""

from __future__ import annotations

import pytest

from nexora.browser import (
    EXTRACTION_STATUS,
    SessionProblem,
    RecordedPageReader,
    ReadingUnavailable,
    build_page_load_throttle,
)
from nexora.config import load_config
from nexora.support.exchange_listing import evaluate as exchange_listing
from nexora.support.liquidity import evaluate as liquidity
from nexora.support.market_context import evaluate as market_context, insider_levels
from nexora.support.risk_sizing import sizing, validate_entries


PAGES = {
    "heatmap": {
        "payload": {"rows": [{"price": 100, "colour": "dark"}]},
        "captured_at": "2026-11-20T00:30:00+00:00",
        "source_ref": "recorded Coinglass page response",
    },
    "login": {
        "payload": "login wall: please sign in",
        "captured_at": "2026-11-20T00:30:00+00:00",
        "source_ref": "recorded TradingView page",
    },
    "image": {
        "payload": {},
        "image_only": True,
        "source_ref": "recorded screenshot",
    },
}


def test_browser_reads_page_data_first_and_marks_extraction_open():
    reader = RecordedPageReader(PAGES)
    response = reader.read("coinglass", "heatmap", key="heatmap")
    assert response.reading_method == "page_data"
    assert response.payload["rows"][0]["price"] == 100
    assert response.as_evidence()["type"] == "page:coinglass:heatmap"
    assert "OPEN — not implemented" in EXTRACTION_STATUS


def test_at12_login_wall_raises_session_problem_and_stops_reading():
    reader = RecordedPageReader(PAGES)
    with pytest.raises(SessionProblem) as raised:
        reader.read("tradingview", "summary", key="login")
    assert raised.value.site == "tradingview"
    assert raised.value.as_status()["action"].startswith("Page use stopped")
    assert reader.reads == []


def test_image_only_reading_is_refused_not_guessed():
    with pytest.raises(ReadingUnavailable, match="OPEN — not implemented"):
        RecordedPageReader(PAGES).read("coinglass", "heatmap", key="image")


def test_at34_seventh_page_load_is_blocked_and_logged(fake_clock):
    events = []
    throttle = build_page_load_throttle(load_config(), clock=fake_clock, on_block=events.append)
    reader = RecordedPageReader(PAGES, throttle=throttle)
    for _ in range(6):
        reader.read("coinglass", "heatmap", key="heatmap")
    with pytest.raises(ReadingUnavailable, match="page-load limit"):
        reader.read("coinglass", "heatmap", key="heatmap")
    assert len(events) == 1
    assert events[0].limit_per_minute == 6
    assert reader.reads and len(reader.reads) == 6


def test_nr13_liquidity_valid_only_when_every_range_passes(config):
    readings = {"ranges": {
        range_name: {
            "colour_zone": "top_third", "amount_usd": 1_000_000,
            "level_at": 100, "source_ref": "recorded", "data_time": "2026-11-20T00:30:00+00:00",
        }
        for range_name in ("12h", "24h", "48h")
    }}
    result = liquidity(100, readings, config)
    assert result["valid"] is True
    assert len(result["data"]) == 3
    readings["ranges"]["48h"]["amount_usd"] = 999_999
    assert liquidity(100, readings, config)["valid"] is False
    readings["ranges"]["48h"]["amount_usd"] = 1_000_000
    readings["ranges"].pop("24h")
    assert liquidity(100, readings, config)["valid"] is False


def test_liquidity_session_problem_returns_no_reading(config):
    with pytest.raises(SessionProblem):
        liquidity(100, {"session_problem": True, "session_site": "coinglass"}, config)


def _candles(count: int) -> list[dict[str, float]]:
    return [{"low": 90.0, "high": 110.0} for _ in range(count)]


def test_at24_insider_trend_formula_and_missing_reading(config):
    result = market_context(_candles(18), 105.0, 19, config)
    assert result["reading_present"] is True
    levels = result["levels"]
    assert levels["S"] == 90 and levels["R"] == 110
    assert levels["M1"] == 100 and levels["M2"] == 95
    assert result["zone"] == "bullish"
    assert result["swing_spot_buy_permitted"] is True
    assert "C-16" in result["current_candle"]
    missing = insider_levels(_candles(17), 105.0, config)
    assert missing["reading_present"] is False
    assert market_context(_candles(17), 105.0, 19, config)["swing_spot_buy_permitted"] is False


def test_market_context_middle_and_bearish_zone_rules(config):
    middle = market_context(_candles(18), 96.0, 19, config)
    assert middle["zone"] == "middle"
    assert middle["swing_spot_buy_permitted"] is True
    assert "transitional" in middle["caution"]
    bearish = market_context(_candles(18), 94.0, 19, config)
    assert bearish["zone"] == "bearish"
    assert bearish["swing_spot_buy_permitted"] is False
    assert bearish["futures_short_permitted"] is True
    assert bearish["futures_long_permitted"] is False


def test_fear_greed_level_mapping_from_config(config):
    assert market_context(_candles(18), 105, 12, config)["fear_greed"]["level"] == "Extreme Fear"
    assert market_context(_candles(18), 105, 30, config)["fear_greed"]["level"] == "Fear"
    assert market_context(_candles(18), 105, 50, config)["fear_greed"]["level"] == "Neutral"
    assert market_context(_candles(18), 105, 80, config)["fear_greed"]["level"] == "Extreme Greed"


def test_at16_exchange_list_is_ordered_and_incomplete_is_flagged(config):
    listings = {"BTCUSDT": {"OKX": "BTC-USDT", "Bybit": "BTCUSDT", "Binance": "BTCUSDT",
                            "Bitget": "BTCUSDT"}}
    result = exchange_listing("BTCUSDT", listings, config)
    assert [item["name"] for item in result["exchanges"]] == [
        "Binance", "Bybit", "Bitget", "OKX"
    ]
    assert result["complete"] is True
    failed = exchange_listing("BTCUSDT", listings, config, failed=("Bitget",))
    assert failed["complete"] is False


def test_at14_spot_sizes_and_swing_take_profits_come_from_config(config):
    spot = sizing(config, "scalp")
    swing = sizing(config, "swing")
    assert spot["sizes_pct"] == [30, 30, 40]
    assert spot["take_profit_pcts"] == [1, 2, 3]
    assert swing["take_profit_pcts"] == [8, 9, 10]
    entries = [{"label": "E1", "take_profits": [{"label": f"TP{i}", "pct": pct}
                                               for i, pct in enumerate((1, 2, 3))]}]
    assert validate_entries(entries, config, "swing") is False
    entries[0]["take_profits"] = [{"label": f"TP{i}", "pct": pct}
                                  for i, pct in enumerate((8, 9, 10))]
    assert validate_entries(entries, config, "swing") is True
