"""Phase 0 task B3: no look-ahead, closed UTC candles, raw data kept per vote."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from nexora.config import load_config
from nexora.data import InvalidPayload
from nexora.data.binance import BinanceReader
from nexora.harness import CandleReplay

from conftest import FixtureTransport, load_fixture


def _candles():
    config = load_config()
    rows = load_fixture("binance", "klines_btcusdt_15m.json")["rows"]
    reader = BinanceReader(FixtureTransport({}), config)
    end = datetime(2026, 11, 17, 1, 0, tzinfo=timezone.utc)
    return config, rows, reader.klines("BTCUSDT", "15m", end, rows=rows)


def test_future_candle_is_never_visible(as_of_0030):
    config, rows, candles = _candles()
    replay = CandleReplay(config)
    visible = replay.visible(candles, as_of_0030)
    assert [c.close_time.isoformat() for c in visible] == [
        "2026-11-17T00:15:00+00:00", "2026-11-17T00:30:00+00:00"
    ]
    assert all(c.close_time <= as_of_0030 for c in visible)


def test_raw_data_is_stored_for_replay(as_of_0030):
    config, rows, candles = _candles()
    replay = CandleReplay(config)
    record = replay.record(candles, as_of_0030, "BTCUSDT", "15m", raw_payloads=rows)
    assert record.as_of == as_of_0030
    assert record.symbol == "BTCUSDT"
    assert record.raw_payloads == tuple(rows)
    assert all(c.close_time <= as_of_0030 for c in record.candles)


def test_bad_as_of_fails_closed():
    config, _, candles = _candles()
    replay = CandleReplay(config)
    with pytest.raises(InvalidPayload):
        replay.visible(candles, datetime(2026, 11, 17, 0, 20, tzinfo=timezone.utc))
    with pytest.raises(InvalidPayload):
        replay.visible(candles, datetime(2026, 11, 17, 0, 30))  # naive time
