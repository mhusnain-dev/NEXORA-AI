"""Coin-hunting gate (CH-01…CH-06, NR-18) — Phase 1 task C.

This gate emits no vote. It reads five cached slow values, confirms the Binance
USDT listing, and applies the five study-book criteria. A missing or stale
value fails closed instead of being guessed.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from ..config import Config
from ..data.cache import FieldCache

FIELDS = ("rank", "followers", "total_supply", "circulating_supply", "max_supply")


@dataclass(frozen=True)
class CoinHuntingResult:
    symbol: str
    passed: bool
    reason: str
    values: dict[str, Any]
    failed_criteria: tuple[str, ...]
    binance_listed: bool
    read_time: datetime | None

    def as_record(self) -> dict[str, Any]:
        return {
            "symbol": self.symbol,
            "result": "pass" if self.passed else "fail",
            "reason": self.reason,
            "values": dict(self.values),
            "failed_criteria": list(self.failed_criteria),
            "binance_listed": self.binance_listed,
            "read_time": self.read_time.isoformat() if self.read_time else None,
        }


class CoinHuntingGate:
    """Apply the five criteria from NR-18 to cached, dated readings."""

    def __init__(self, config: Config, cache: FieldCache) -> None:
        self._config = config
        self._cache = cache

    def refresh_cache(self, symbol: str, values: dict[str, Any]) -> None:
        missing = [name for name in FIELDS if name not in values]
        if missing:
            raise ValueError(f"coin-hunting readings are missing: {', '.join(missing)}")
        self._cache.put((symbol, "coin_hunting"), {name: values[name] for name in FIELDS})

    def evaluate(self, symbol: str, binance_symbols: frozenset[str] | set[str]) -> CoinHuntingResult:
        hours = float(self._config.require("cmc_slow_field_refresh_hours"))
        max_age = hours * 3600
        try:
            entry = self._cache.get((symbol, "coin_hunting"), max_age)
        except Exception as exc:  # stale or missing -> fail closed
            return CoinHuntingResult(symbol, False, "data_unavailable", {}, (), False, None)
        values = dict(entry.value)
        if any(values.get(name) is None for name in FIELDS):
            return CoinHuntingResult(
                symbol, False, "data_unavailable", values, (), False, entry.read_time
            )

        listed = symbol in binance_symbols
        failed = self._failed_criteria(values)
        if not listed:
            failed = (*failed, "CH-06")
        if failed:
            reason = "not_on_binance" if failed == ("CH-06",) else "criteria_failed"
            return CoinHuntingResult(symbol, False, reason, values, failed, listed, entry.read_time)
        return CoinHuntingResult(symbol, True, "pass", values, (), True, entry.read_time)

    def _failed_criteria(self, values: dict[str, Any]) -> tuple[str, ...]:
        cfg = self._config
        failed: list[str] = []
        try:
            rank = float(values["rank"])
            followers = float(values["followers"])
            total = float(values["total_supply"])
            circulating = float(values["circulating_supply"])
            max_supply = float(values["max_supply"])
        except (TypeError, ValueError):
            return ("data_unavailable",)
        if not all(map(math.isfinite, (rank, followers, total, circulating, max_supply))):
            return ("data_unavailable",)

        if rank > float(cfg.require("rank_max")):
            failed.append("CH-01")
        if not followers > float(cfg.require("followers_min")):
            failed.append("CH-02")
        if not (float(cfg.require("total_supply_min")) <= total <= float(cfg.require("total_supply_max"))):
            failed.append("CH-03")
        if total <= 0 or circulating / total < float(cfg.require("circulating_total_min")):
            failed.append("CH-04")
        # A listed, finite max supply is the only proof used for CH-05.
        if values["max_supply"] is None or not math.isfinite(max_supply):
            failed.append("CH-05")
        return tuple(failed)
