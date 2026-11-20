"""Phase 0 task B2: CoinMarketCap fields cached with read time, fail closed."""

from __future__ import annotations

import pytest

from nexora.config import load_config
from nexora.data import InvalidPayload, NotConfigured, StaleData
from nexora.data.cache import FieldCache
from nexora.data.cmc import CoinMarketCapReader

from conftest import FixtureTransport, load_fixture


def _reader(fake_clock):
    config = load_config()
    cache = FieldCache(clock=fake_clock, source="CoinMarketCap")
    return CoinMarketCapReader(FixtureTransport({}), config, cache), config


def test_recorded_listing_is_cached_with_read_time(fake_clock):
    reader, _ = _reader(fake_clock)
    payload = load_fixture("cmc", "listings.json")
    data = reader.ingest(payload)
    assert data["BTC"]["rank"] == 1
    assert reader.slow_fields("BTC")["followers"] == 250000
    entry = reader._cache.get(("BTC", "slow_fields"))
    assert entry.read_time == fake_clock.now
    assert entry.source == "CoinMarketCap"


def test_stale_field_fails_closed_even_without_explicit_age(fake_clock):
    reader, config = _reader(fake_clock)
    reader.ingest(load_fixture("cmc", "listings.json"))
    max_age = config.get("cmc_slow_field_refresh_hours") * 3600
    fake_clock.advance(max_age + 1)
    with pytest.raises(StaleData):
        reader.slow_fields("BTC", max_age_seconds=max_age)
    with pytest.raises(StaleData):
        reader.slow_fields("BTC")  # default must use the configured refresh age


def test_follower_count_may_need_a_page_read(fake_clock):
    reader, _ = _reader(fake_clock)
    data = reader.ingest(load_fixture("cmc", "listings.json"))
    assert data["BTC"]["followers"] == 250000
    assert data["BTC"]["followers_source"] == "api"
    assert data["ETH"]["followers"] is None
    assert data["ETH"]["followers_source"] == "page_read_required"


def test_missing_api_field_is_unverified(fake_clock):
    reader, _ = _reader(fake_clock)
    bad = {"data": [{"symbol": "BTC", "rank": 1}]}
    with pytest.raises(InvalidPayload):
        reader.ingest(bad)


def test_fetch_is_not_configured_until_discovery(fake_clock):
    reader, _ = _reader(fake_clock)
    with pytest.raises(NotConfigured):
        reader.fetch()
