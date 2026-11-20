"""Futures liquidation price: exact from official data, or a flagged estimate.

FU-10 (APPROVED) reads the exact liquidation price from official Binance
maintenance-margin tier data. Two alternative read methods live inside this
one rule: Playwright/official docs (default) and the read-only Binance API key.
The source is modular and injected here; no URL, field, tier table, formula or
secret value is invented or stored. Evidence records the read method and the
recorded tier data and is cached for one scan only, keyed by ``as_of``.

When a reading is missing, stale, unreadable or ambiguous, the exact price is
UNVERIFIED and is never shown. The signal falls back to the PROPOSED FU-04
two-times-stop-distance estimate, labelled "estimate, not exact" with a flag;
no threshold is relaxed and the signal can still be released. CoinGlass stays
market context under NR-13 and CoinMarketCap stays out of liquidation.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Protocol, runtime_checkable

from ..browser import ReadingUnavailable, SessionProblem
from ..config import Config, ConfigError

RULE_IDS = ("FU-10", "FU-04", "NR-23", "SY-03", "AT-38")
ESTIMATE_FLAG = "FU-04 estimate, not exact: official liquidation data UNVERIFIED (FU-10)"


@dataclass(frozen=True)
class LiquidationResult:
    exact_price: float | None          # never shown when UNVERIFIED
    shown_price: float | None          # exact price or the flagged estimate
    is_exact: bool
    verified: bool
    flag: str | None
    reason: str
    evidence: dict[str, Any]
    rule_ids: tuple[str, ...]

    def as_mapping(self) -> dict[str, Any]:
        """Flattened form accepted by the signal engine's stop_loss argument."""
        return {
            "exact_price": self.exact_price,
            "liquidation_price": self.shown_price,
            "is_exact": self.is_exact,
            "verified": self.verified,
            "flag": self.flag,
            "reason": self.reason,
            "evidence": dict(self.evidence),
            "rule_ids": list(self.rule_ids),
        }


@runtime_checkable
class TierSource(Protocol):
    """A modular source of recorded official tier data for one symbol."""

    def read(self, symbol: str, as_of: datetime) -> dict[str, Any]: ...


class RecordedTierSource:
    """Playwright/official-docs method backed by a recorded page reader."""

    def __init__(self, page_reader: Any, config: Config | None = None) -> None:
        self._reader = page_reader
        self._reader_config = config

    def read(self, symbol: str, as_of: datetime) -> dict[str, Any]:
        # The official address is OPEN until recorded during discovery. An OPEN
        # key fails closed here rather than being replaced by a guessed URL.
        page = str(self._reader_config.require("futures_liquidation_source"))
        response = self._reader.read("binance", page, key=page)
        payload = response.payload
        if not isinstance(payload, dict):
            raise ReadingUnavailable("recorded official tier data is not a structured reading")
        return {
            **payload,
            "source": page,
            "read_method": "playwright",
            "captured_at": response.captured_at,
            "source_ref": response.source_ref,
        }

    def bind_config(self, config: Config) -> "RecordedTierSource":
        """Attach the single config file; returns self for simple wiring."""
        self._reader_config = config
        return self


class BinanceReadOnlyTierSource:
    """Alternative method inside FU-10; secrets stay in the injected client.

    This module never reads, logs or stores a key. The injected client is the
    deployment layer's read-only Binance adapter; here it only receives a symbol
    and an ``as_of`` time.
    """

    def __init__(self, client: Any) -> None:
        self._client = client

    def read(self, symbol: str, as_of: datetime) -> dict[str, Any]:
        payload = self._client(symbol, as_of)
        if not isinstance(payload, dict):
            raise ReadingUnavailable("read-only API returned no structured tier data")
        return {**payload, "read_method": "binance_readonly_api"}


def resolve_source(
    config: Config,
    *,
    page_reader: Any = None,
    api_client: Any = None,
    source: TierSource | None = None,
) -> TierSource | None:
    """Choose the one read method named in the single config file."""
    if source is not None:
        return source
    method = str(config.require("futures_liquidation_read_method"))
    if method == "playwright":
        return RecordedTierSource(page_reader).bind_config(config) if page_reader is not None else None
    if method == "binance_readonly_api":
        return BinanceReadOnlyTierSource(api_client) if api_client is not None else None
    return None


def _as_datetime(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        moment = value
    else:
        try:
            moment = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        except (TypeError, ValueError):
            return None
    return moment if moment.tzinfo is not None else moment.replace(tzinfo=timezone.utc)


def _num(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _estimate(entry: Any, stop: Any, direction: str, config: Config) -> float | None:
    entry_value, stop_value = _num(entry), _num(stop)
    if entry_value is None or stop_value is None or direction not in ("long", "short"):
        return None
    multiple = float(config.require("futures_liquidation_stop_multiple"))
    sign = 1 if direction == "long" else -1
    return entry_value - sign * abs(entry_value - stop_value) * multiple


def _unverified(
    entry: Any,
    stop: Any,
    direction: str,
    config: Config,
    reason: str,
    evidence: dict[str, Any],
) -> LiquidationResult:
    estimate = _estimate(entry, stop, direction, config)
    return LiquidationResult(
        exact_price=None,
        shown_price=estimate,
        is_exact=False,
        verified=False,
        flag=ESTIMATE_FLAG if estimate is not None else None,
        reason=reason,
        evidence=evidence,
        rule_ids=RULE_IDS,
    )


def evaluate(
    symbol: str,
    as_of: datetime,
    entry: Any,
    stop: Any,
    direction: str,
    config: Config,
    *,
    source: TierSource | None = None,
    page_reader: Any = None,
    api_client: Any = None,
    cache: dict[tuple[Any, ...], LiquidationResult] | None = None,
) -> LiquidationResult:
    """Return the exact price when fully verified, else the flagged estimate."""
    if as_of.tzinfo is None:
        as_of = as_of.replace(tzinfo=timezone.utc)
    method = str(config.require("futures_liquidation_read_method"))
    scope = str(config.require("futures_liquidation_cache_scope"))
    evidence_base: dict[str, Any] = {
        "symbol": str(symbol).upper(),
        "as_of": as_of.isoformat(),
        "read_method": method,
        "cache_scope": scope,
        "source": None,
        "captured_at": None,
        "source_ref": None,
        "tier_data": None,
    }
    if scope != "scan":
        return _unverified(entry, stop, direction, config,
                           "cache scope is not one scan; exact price is UNVERIFIED", evidence_base)

    key = (str(symbol).upper(), as_of.isoformat(), method)
    if cache is not None and key in cache:
        return cache[key]

    chosen = resolve_source(config, page_reader=page_reader, api_client=api_client, source=source)
    if chosen is None:
        result = _unverified(entry, stop, direction, config,
                             "no official tier source is available; exact price is UNVERIFIED",
                             evidence_base)
    else:
        try:
            payload = chosen.read(str(symbol), as_of)
        except (SessionProblem, ReadingUnavailable, ConfigError, KeyError, TypeError, ValueError) as exc:
            result = _unverified(entry, stop, direction, config,
                                 f"official tier reading failed: {type(exc).__name__}; exact price is UNVERIFIED",
                                 evidence_base)
        else:
            result = _verified_payload(payload, entry, stop, direction, config, evidence_base, as_of, symbol)

    if cache is not None:
        cache[key] = result
    return result


def _verified_payload(
    payload: Mapping[str, Any],
    entry: Any,
    stop: Any,
    direction: str,
    config: Config,
    evidence_base: dict[str, Any],
    as_of: datetime,
    symbol: str,
) -> LiquidationResult:
    evidence = dict(evidence_base)
    evidence.update({
        "source": payload.get("source"),
        "read_method": payload.get("read_method", evidence_base["read_method"]),
        "captured_at": payload.get("captured_at"),
        "source_ref": payload.get("source_ref"),
        "tier_data": payload.get("tier_data"),
    })
    problems: list[str] = []
    exact = _num(payload.get("liquidation_price"))
    if exact is None or exact <= 0:
        problems.append("no exact liquidation price was read")
    captured = _as_datetime(payload.get("captured_at"))
    if captured is None:
        problems.append("no reading timestamp was recorded")
    elif captured < as_of:
        problems.append("the reading predates the candle close (stale)")
    if not payload.get("source") or not payload.get("source_ref"):
        problems.append("no official source was recorded")
    if not payload.get("tier_data"):
        problems.append("no maintenance-margin tier data was recorded")
    if payload.get("symbol") and str(payload["symbol"]).upper() != str(symbol).upper():
        problems.append("the reading is for a different symbol")
    if payload.get("verified") is False:
        problems.append("the source marked the reading unverified")
    candidates = payload.get("liquidation_candidates") or []
    if isinstance(candidates, list) and len({_num(item) for item in candidates}) > 1:
        problems.append("the reading is ambiguous")
    if problems:
        return _unverified(entry, stop, direction, config,
                           "; ".join(problems) + "; exact price is UNVERIFIED", evidence)
    return LiquidationResult(
        exact_price=exact,
        shown_price=exact,
        is_exact=True,
        verified=True,
        flag=None,
        reason="exact liquidation price read from official Binance tier data (FU-10)",
        evidence=evidence,
        rule_ids=RULE_IDS,
    )
