"""Structured trading recommendation — CF-11, AT-35.

One recommendation is emitted for every confirmed signal. Every price is copied
from the validated signal; none is invented or recalculated here. When mandatory
data is missing the object is ``not_ready`` with named ``missing_fields`` and no
price is filled in. This is separate from the plain-English decision log, which
has no schema (Q-31 part A).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping

from ..config import Config
from ..schemas import validate

@dataclass(frozen=True)
class RecommendationBuild:
    recommendation: dict[str, Any] | None
    reason: str

    @property
    def ok(self) -> bool:
        return self.recommendation is not None


class RecommendationBuilder:
    def __init__(self, config: Config, now: Any = None) -> None:
        self._config = config
        self._now = now or (lambda: datetime.now(timezone.utc))

    def build(
        self,
        signal: Mapping[str, Any],
        signal_reasoning: str = "",
    ) -> RecommendationBuild:
        pair = signal.get("pair")
        market = signal.get("market")
        direction = signal.get("direction")
        kind = self._type(market, direction)
        if not pair or kind is None:
            return RecommendationBuild(None, "No valid pair or trade type in the validated signal")

        signal_id = str(signal.get("signal_id", "unknown"))
        created = self._now()
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        disclaimer = str(signal.get("disclaimer") or self._config.require("signal_disclaimer"))
        confidence = {"availability": "not_available"}
        reasoning = str(signal_reasoning or "Built from validated votes, gates and the code re-check.")

        missing: list[str] = []
        exchanges = self._exchanges(signal.get("exchanges", []))
        if not exchanges:
            missing.append("exchanges")
        entry = self._entry(signal)
        if entry is None:
            missing.append("entry.price")
        take_profits = self._take_profits(signal, entry, kind)
        if len(take_profits) < 3:
            missing.append("take_profits")
        stop = signal.get("stop_loss") if market == "futures" else None
        if kind in ("futures_long", "futures_short") and not (
            stop and float(stop.get("price") or 0) > 0
        ):
            missing.append("stop_loss")

        if missing:
            rec = self._base(
                "not_ready", signal_id, created, kind, pair, signal, disclaimer, confidence,
                reasoning, missing,
            )
            try:
                validate(rec, "trading_recommendation")
            except Exception as exc:  # fail closed, never emit an invalid object
                return RecommendationBuild(None, f"not_ready recommendation failed validation: {exc}")
            return RecommendationBuild(rec, "not_ready: " + ", ".join(missing))

        stop_status = "mandatory_futures" if market == "futures" else "not_supported_by_strategy"
        rec = self._base(
            "ready", signal_id, created, kind, pair, signal, disclaimer, confidence, reasoning,
        )
        rec.update({
            "exchanges": exchanges,
            "entry": entry,
            "take_profits": take_profits,
            "stop_status": stop_status,
        })
        if stop is not None:
            rec["stop_loss"] = {
                "price": float(stop["price"]),
                "rule": str(stop.get("rule", "FU-01")),
            }
        try:
            validate(rec, "trading_recommendation")
        except Exception as exc:
            return RecommendationBuild(None, f"recommendation failed validation: {exc}")
        return RecommendationBuild(rec, "built from the validated signal")

    def _base(
        self,
        status: str,
        signal_id: str,
        created: datetime,
        kind: str,
        pair: str,
        signal: Mapping[str, Any],
        disclaimer: str,
        confidence: dict[str, str],
        reasoning: str,
        missing: list[str] | None = None,
    ) -> dict[str, Any]:
        rec: dict[str, Any] = {
            "recommendation_id": f"R-{signal_id}",
            "signal_id": signal_id,
            "created_at": created.isoformat(),
            "recommendation_status": status,
            "type": kind,
            "pair": pair,
            "signal_status": str(signal.get("status", "confirmed")),
            "confidence": confidence,
            "reasoning": reasoning,
            "no_auto_execution": True,
            "disclaimer": disclaimer,
        }
        if missing:
            rec["missing_fields"] = missing
        return rec

    @staticmethod
    def _type(market: Any, direction: Any) -> str | None:
        if market == "futures":
            if direction == "long":
                return "futures_long"
            if direction == "short":
                return "futures_short"
            return None
        if market == "spot" and direction == "long":
            return "spot_buy"
        return None

    @staticmethod
    def _exchanges(raw: Any) -> list[dict[str, str]]:
        result: list[dict[str, str]] = []
        if not isinstance(raw, list):
            return result
        for item in raw:
            if isinstance(item, Mapping) and item.get("name") and item.get("symbol"):
                result.append({"name": str(item["name"]), "symbol": str(item["symbol"])})
        return result

    @staticmethod
    def _entry(signal: Mapping[str, Any]) -> dict[str, Any] | None:
        entries = signal.get("entries") or []
        if not entries:
            return None
        first = entries[0]
        price = float(first.get("price") or 0)
        if price <= 0:
            return None
        return {"price": price, "source": f"validated signal {first.get('label', 'E1')} (NR-16)"}

    @staticmethod
    def _take_profits(
        signal: Mapping[str, Any],
        entry: dict[str, Any] | None,
        kind: str,
    ) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        if entry is None:
            return result
        price = float(entry["price"])
        entries = signal.get("entries") or []
        if not entries:
            return result
        direction = 1 if kind in ("spot_buy", "futures_long") else -1
        for tp in (entries[0].get("take_profits") or []):
            level = float(tp.get("price") or 0)
            if level <= 0:
                continue
            if direction > 0 and level <= price:
                continue
            if direction < 0 and level >= price:
                continue
            result.append({"label": str(tp["label"]), "price": level})
        return result
