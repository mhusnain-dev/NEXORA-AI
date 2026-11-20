"""Phase 0 task B1: Binance public reader parses recorded fixtures, no network."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from nexora.config import load_config
from nexora.data import InvalidPayload
from nexora.data.binance import BinanceReader

from conftest import FixtureTransport, load_fixture


def _reader():
    config = load_config()
    exchange = load_fixture("binance", "exchange_info.json")
    rows = load_fixture("binance", "klines_btcusdt_15m.json")["rows"]
    ticker = load_fixture("binance", "ticker_24hr.json")
    transport = FixtureTransport({
        config.require("binance_spot_exchange_info_path"): exchange,
        config.require("binance_spot_klines_path"): rows,
        config.require("binance_spot_ticker_24hr_path"): ticker,
    })
    return BinanceReader(transport, config), rows


def test_usdt_pairs_from_recorded_exchange_info():
    reader, _ = _reader()
    assert reader.usdt_pairs() == ("BTCUSDT", "ETHUSDT")


def test_klines_are_closed_only_and_never_future():
    reader, rows = _reader()
    as_of = datetime(2026, 11, 17, 0, 30, tzinfo=timezone.utc)
    candles = reader.klines("BTCUSDT", "15m", as_of, rows=rows)
    assert [c.close_time.isoformat() for c in candles] == [
        "2026-11-17T00:15:00+00:00", "2026-11-17T00:30:00+00:00"
    ]
    assert all(c.is_closed_at(as_of) for c in candles)
    assert all(c.open_time < c.close_time for c in candles)


def test_bad_kline_row_fails_closed():
    reader, rows = _reader()
    as_of = datetime(2026, 11, 17, 1, 0, tzinfo=timezone.utc)
    with pytest.raises(InvalidPayload):
        reader.klines("BTCUSDT", "15m", as_of, rows=[rows[0][:-1]])


def test_read_only_credentials_never_repr_secret(monkeypatch):
    from nexora.data.binance import ReadOnlyCredentials

    monkeypatch.setenv("BINANCE_API_KEY", "read-only-key")
    monkeypatch.setenv("BINANCE_API_SECRET", "read-only-secret")
    creds = ReadOnlyCredentials.from_env("BINANCE_API_KEY", "BINANCE_API_SECRET")
    assert "read-only-key" not in repr(creds)
    assert "read-only-secret" not in repr(creds)
