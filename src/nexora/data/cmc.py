"""CoinMarketCap reader with slow-field cache (Phase 0 task B2).

Fields come from docs/06: rank, circulating supply, total supply, max supply,
plus the follower (star) count which may need the public page. An unreviewed
source address/path fails closed; no URL or field is invented in this module.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any, Protocol

from ..config import Config
from .cache import FieldCache
from .errors import InvalidPayload, NotConfigured, require_source

# docs/06 names these four as API fields. The follower (star) count may not be
# in the owner's API plan and then needs a Playwright page read; it is never
# required from the API payload itself.
_API_REQUIRED_FIELDS = ("rank", "circulating_supply", "total_supply", "max_supply")
_PAGE_FIELD = "followers"


class CmcTransport(Protocol):
    def get(self, path: str, params: dict[str, Any] | None = None) -> Any: ...


class CoinMarketCapReader:
    """Parse a recorded CMC payload and cache its slow fields with read time."""

    def __init__(self, transport: CmcTransport, config: Config, cache: FieldCache) -> None:
        self._transport = transport
        self._config = config
        self._cache = cache

    def fetch(self) -> Any:
        """Fetch from the configured official address; fail closed if not recorded."""
        base_url = require_source(self._config, "cmc_api_base_url")
        path = require_source(self._config, "cmc_listings_path")
        return self._transport.get(f"{base_url.rstrip('/')}{path}")

    def ingest(self, payload: Any) -> dict[str, dict[str, Any]]:
        """Validate and cache a recorded listing payload.

        A missing API field is UNVERIFIED, never treated as safe. A missing
        follower count is recorded as ``None`` with source ``page_read_required``
        so a gate cannot read it as a passing value.
        """
        if not isinstance(payload, dict):
            raise InvalidPayload("CMC payload is not a mapping")
        rows = payload.get("data")
        if not isinstance(rows, list):
            raise InvalidPayload("CMC payload has no 'data' list")

        by_symbol: dict[str, dict[str, Any]] = {}
        for row in rows:
            if not isinstance(row, dict):
                raise InvalidPayload("CMC row is not a mapping")
            missing = [name for name in _API_REQUIRED_FIELDS if name not in row]
            if missing:
                raise InvalidPayload(f"CMC row is missing required fields: {', '.join(missing)}")
            symbol = row.get("symbol")
            if not isinstance(symbol, str) or not symbol:
                raise InvalidPayload("CMC row has no symbol")
            entry = {name: row[name] for name in _API_REQUIRED_FIELDS}
            if _PAGE_FIELD in row:
                entry[_PAGE_FIELD] = row[_PAGE_FIELD]
                entry["followers_source"] = "api"
            else:
                entry[_PAGE_FIELD] = None
                entry["followers_source"] = "page_read_required"
            by_symbol[symbol] = entry
            self._cache.put((symbol, "slow_fields"), entry)
        return by_symbol

    def slow_fields(self, symbol: str, max_age_seconds: float | None = None) -> dict[str, Any]:
        """Return cached fields, enforcing the configured refresh age by default.

        Omitting ``max_age_seconds`` must not turn stale data into usable data.
        """
        if max_age_seconds is None:
            hours = float(self._config.require("cmc_slow_field_refresh_hours"))
            max_age_seconds = hours * timedelta(hours=1).total_seconds()
        entry = self._cache.get((symbol, "slow_fields"), max_age_seconds)
        return dict(entry.value)


def build_cmc_cache(clock: Callable[[], float]) -> FieldCache:
    return FieldCache(clock=clock, source="CoinMarketCap")
