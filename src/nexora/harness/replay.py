"""No-look-ahead replay harness (Phase 0 task B3, NR-01).

Replays closed candles one at a time, evaluated "as of" a 15-minute UTC candle
close. A candle that closes after ``as_of`` is never visible. Raw data used for
a vote is stored with the record so a signal can be re-checked later.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable

from ..config import Config
from ..data.binance import Candle
from ..data.errors import InvalidPayload


@dataclass(frozen=True)
class RawRecord:
    """Raw inputs for one evaluated vote, kept for replay."""

    as_of: datetime
    symbol: str
    timeframe: str
    candles: tuple[Candle, ...]
    raw_payloads: tuple[Any, ...]
    source: str


class CandleReplay:
    """Walk candles without exposing the future."""

    def __init__(self, config: Config) -> None:
        self._config = config
        self._boundaries = frozenset(config.require("candle_close_minutes_utc"))

    def check_as_of(self, as_of: datetime) -> datetime:
        if as_of.tzinfo is None:
            raise InvalidPayload("as_of must be timezone-aware (UTC)")
        utc = as_of.astimezone(timezone.utc)
        if utc.minute not in self._boundaries or utc.second != 0 or utc.microsecond != 0:
            raise InvalidPayload("as_of is not a 15-minute UTC candle close")
        return utc

    def visible(self, candles: Iterable[Candle], as_of: datetime) -> tuple[Candle, ...]:
        """Return only candles closed at or before ``as_of``, in close-time order."""
        close = self.check_as_of(as_of)
        chosen = [candle for candle in candles if candle.close_time <= close]
        return tuple(sorted(chosen, key=lambda item: item.close_time))

    def record(
        self,
        candles: Iterable[Candle],
        as_of: datetime,
        symbol: str,
        timeframe: str,
        raw_payloads: Iterable[Any] = (),
        source: str = "recorded-fixture",
    ) -> RawRecord:
        close = self.check_as_of(as_of)
        visible = self.visible(candles, close)
        return RawRecord(
            as_of=close,
            symbol=symbol,
            timeframe=timeframe,
            candles=visible,
            raw_payloads=tuple(raw_payloads),
            source=source,
        )
