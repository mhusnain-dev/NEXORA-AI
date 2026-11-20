"""Binance public data reader (SY-02, Phase 0 task B1).

Public reads need no key. Account reads use a read-only, IP-restricted key whose
values come only from environment variables. The HTTP transport is injected so
tests use recorded fixtures and never touch the network. Source addresses and
paths come from the single config file; an unreviewed address fails closed.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Protocol

from ..config import Config
from .errors import InvalidPayload, NotConfigured, require_source

_MS_PER_SECOND = 1000


class MarketTransport(Protocol):
    """A transport that returns a decoded JSON document for a path and params."""

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any: ...


@dataclass(frozen=True)
class Candle:
    """One closed candle. Field names follow the documented klines order."""

    symbol: str
    interval: str
    open_time: datetime
    close_time: datetime
    open: str
    high: str
    low: str
    close: str
    volume: str
    raw: tuple[Any, ...]

    def is_closed_at(self, as_of: datetime) -> bool:
        return self.close_time <= as_of


@dataclass(frozen=True)
class ReadOnlyCredentials:
    """Read-only Binance credentials. Values never appear in repr or logs."""

    api_key: str
    api_secret: str

    @classmethod
    def from_env(cls, key_name: str, secret_name: str) -> ReadOnlyCredentials:
        import os

        key = os.environ.get(key_name)
        secret = os.environ.get(secret_name)
        if not key or not secret:
            raise NotConfigured("read-only Binance credentials are not set in the environment")
        return cls(api_key=key, api_secret=secret)

    def __repr__(self) -> str:  # pragma: no cover - safety guard
        return "ReadOnlyCredentials(api_key=***REDACTED***, api_secret=***REDACTED***)"


class BinanceReader:
    """Parse Binance public data using paths held in the single config file."""

    def __init__(self, transport: MarketTransport, config: Config) -> None:
        self._transport = transport
        self._config = config
        self._field_order: tuple[str, ...] = tuple(require_source(config, "binance_klines_field_order"))

    def exchange_info(self) -> dict[str, Any]:
        document = self._transport.get(require_source(self._config, "binance_spot_exchange_info_path"))
        if not isinstance(document, dict) or not isinstance(document.get("symbols"), list):
            raise InvalidPayload("exchangeInfo response has no 'symbols' list")
        return document

    def usdt_pairs(self) -> tuple[str, ...]:
        """Spot USDT pairs from exchangeInfo; no status value is invented."""
        symbols = self.exchange_info()["symbols"]
        pairs = []
        for item in symbols:
            if isinstance(item, dict) and item.get("quoteAsset") == "USDT":
                base = item.get("baseAsset")
                if isinstance(base, str):
                    pairs.append(base + "USDT")
        return tuple(pairs)

    def ticker_24hr(self, symbol: str | None = None) -> Any:
        params = {"symbol": symbol} if symbol is not None else None
        return self._transport.get(require_source(self._config, "binance_spot_ticker_24hr_path"), params)

    def klines(
        self,
        symbol: str,
        interval: str,
        as_of: datetime,
        rows: list[list[Any]] | None = None,
    ) -> tuple[Candle, ...]:
        """Return only closed candles at or before ``as_of`` (NR-01).

        When ``rows`` is supplied it is the recorded fixture payload; otherwise
        the transport is called. No future candle is ever returned.
        """
        if rows is None:
            rows = self._transport.get(
                require_source(self._config, "binance_spot_klines_path"),
                {"symbol": symbol, "interval": interval},
            )
        if not isinstance(rows, list):
            raise InvalidPayload("klines response is not a list")

        boundaries = tuple(self._config.require("candle_close_minutes_utc"))
        candles: list[Candle] = []
        for row in rows:
            if not isinstance(row, list) or len(row) != len(self._field_order):
                raise InvalidPayload("klines row does not match the documented field order")
            fields = dict(zip(self._field_order, row))
            close_time = _to_utc(fields["close_time"])
            if close_time.minute not in boundaries or close_time.second != 0 or close_time.microsecond != 0:
                raise InvalidPayload("kline close time is not a 15-minute UTC candle close")
            if close_time > as_of:
                continue
            candles.append(
                Candle(
                    symbol=symbol,
                    interval=interval,
                    open_time=_to_utc(fields["open_time"]),
                    close_time=close_time,
                    open=str(fields["open"]),
                    high=str(fields["high"]),
                    low=str(fields["low"]),
                    close=str(fields["close"]),
                    volume=str(fields["volume"]),
                    raw=tuple(row),
                )
            )
        return tuple(candles)


def _to_utc(value: Any) -> datetime:
    try:
        milliseconds = int(value)
    except (TypeError, ValueError) as exc:
        raise InvalidPayload(f"time value is not epoch milliseconds: {value!r}") from exc
    return datetime.fromtimestamp(milliseconds / _MS_PER_SECOND, tz=timezone.utc)
