"""Signal engine in shadow mode (PR-01…PR-11, AT-14, AT-26, AT-31).

Builds a `signal.schema.json` object from a confirmed request. Every price comes
from a confirmed vote; only sizing, take-profit arithmetic and expiry are
calculated here. No signal is ever marked `published` in Phase 1.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Mapping

from ..config import Config
from ..schemas import validate
from ..orchestrator.confirmation import Confirmation

_FORBIDDEN_PROFIT_PHRASES = ("guaranteed profit", "risk-free", "will make money", "certain profit")


@dataclass(frozen=True)
class SignalBuild:
    signal: dict[str, Any] | None
    reason: str

    @property
    def ok(self) -> bool:
        return self.signal is not None


class SignalEngine:
    def __init__(self, config: Config, now: Any = None) -> None:
        self._config = config
        self._now = now or (lambda: datetime.now(timezone.utc))

    def build(
        self,
        confirmation: Confirmation,
        listings: Mapping[str, Mapping[str, str]],
        as_of: datetime,
        news_state: Mapping[str, int] | None = None,
        stop_loss: Mapping[str, Any] | None = None,
    ) -> SignalBuild:
        request = confirmation.signal_request
        if request is None:
            return SignalBuild(None, "No confirmed signal request")
        pair, market, direction, style = (
            request["pair"], request["market"], request["direction"], request["style"]
        )
        votes = request["votes"]
        first = votes[0]
        entry_price = (first.get("entry") or {}).get("price")
        if not entry_price or float(entry_price) <= 0:
            return SignalBuild(None, "No validated entry price in the confirmed vote")

        exchanges = self._exchanges(pair, listings)
        if not exchanges:
            return SignalBuild(None, f"No verified exchange listing for {pair}")

        if as_of.tzinfo is None:
            as_of = as_of.replace(tzinfo=timezone.utc)
        interval = float(self._config.require("scan_interval_minutes"))
        candles = float(self._config.require("signal_expiry_candles"))
        expires = as_of + timedelta(minutes=interval * candles)
        disclaimer = str(self._config.require("signal_disclaimer"))

        entries = self._entries(style, market, direction, entry_price, votes, stop_loss)
        signal: dict[str, Any] = {
            "signal_id": f"S-{first['scan_id']}-{pair}-{style}",
            "created_at": as_of.isoformat(),
            "expires_at": expires.isoformat(),
            "pair": pair,
            "market": market,
            "direction": direction,
            "style": style,
            "exchanges": exchanges,
            "entries": entries,
            # CF-07 and SY-05: keep the vote's proof with the signal so the
            # validator can replay numbers, rule IDs and raw readings. These
            # fields already exist in vote.schema.json; no new field is invented.
            "votes": [
                {"worker": vote["worker"], "vote_id": vote["vote_id"],
                 "summary": str(vote.get("reasoning", "")),
                 "skill_version": str(vote.get("skill_version", "")),
                 "rule_ids": list(vote.get("rule_ids", [])),
                 "conditions": deepcopy(vote.get("conditions", [])),
                 "evidence": deepcopy(vote.get("evidence", []))}
                for vote in votes
            ],
            "gates": {
                "coin_hunting": "pass",
                "news": {
                    "coin_level": int((news_state or {}).get("coin_level", 0)),
                    "market_level": int((news_state or {}).get("market_level", 0)),
                },
            },
            "status": "confirmed",  # shadow mode: never published here
            "disclaimer": disclaimer,
        }

        if market == "futures":
            if not stop_loss or not float(stop_loss.get("price") or 0):
                return SignalBuild(None, "A futures signal without a stop is invalid")
            signal["stop_loss"] = {
                "price": float(stop_loss["price"]),
                "rule": str(stop_loss.get("rule", "FU-01")),
            }
            risk = float(self._config.require("futures_risk_pct"))
            cap = float(self._config.require("futures_risk_cap_pct"))
            # FU-03 step 8 describes deriving leverage from account-based
            # sizing, but Q-18 / OI-15 forbids using or inventing an account
            # value. Phase 1 therefore uses the named PROPOSED default and
            # enforces the approved cap. Derivation is NOT IMPLEMENTED until a
            # percentages-only formula is documented (logged in docs/10 R-12).
            leverage = float(self._config.require("futures_leverage"))
            lev_cap = float(self._config.require("futures_leverage_cap"))
            if risk <= 0 or risk > cap or leverage <= 0 or leverage > lev_cap:
                return SignalBuild(None, "Futures risk or leverage is outside the configured limits")
            signal["futures"] = {
                "risk_pct": risk,
                "leverage": leverage,
                "margin_mode": "isolated",
                "stop_after_tp1": "break_even",
            }
            # FU-10 / FU-04: show the exact price when the official reading is
            # verified; otherwise show only the flagged 2x estimate and record
            # the flag in the schema's fallback_used field. The exact price is
            # never shown when UNVERIFIED and no threshold is relaxed here.
            liquidation = stop_loss.get("liquidation")
            if liquidation is not None:
                shown = float((liquidation.get("liquidation_price")
                               or liquidation.get("shown_price") or 0))
                if shown > 0:
                    signal["futures"]["liquidation_price"] = shown
                if liquidation.get("flag"):
                    signal.setdefault("fallback_used", []).append(str(liquidation["flag"]))
            elif stop_loss.get("liquidation_price"):
                signal["futures"]["liquidation_price"] = float(stop_loss["liquidation_price"])

        problem = self._explicit_checks(signal)
        if problem:
            return SignalBuild(None, problem)
        try:
            validate(signal, "signal")
        except Exception as exc:
            return SignalBuild(None, f"Signal failed schema validation: {exc}")
        return SignalBuild(signal, "built in shadow mode")

    def _exchanges(self, pair: str, listings: Mapping[str, Mapping[str, str]]) -> list[dict[str, str]]:
        listing = listings.get(pair)
        if not listing:
            return []
        result: list[dict[str, str]] = []
        for name in self._config.require("exchange_priority"):
            symbol = listing.get(str(name))
            if symbol:
                result.append({"name": str(name), "symbol": str(symbol)})
        return result

    def _entries(
        self,
        style: str,
        market: str,
        direction: str,
        price: float,
        votes: list[dict[str, Any]],
        stop_loss: Mapping[str, Any] | None,
    ) -> list[dict[str, Any]]:
        first = votes[0]
        watch = {item["label"]: item for item in first.get("watch_levels", [])}
        if market == "futures":
            sizes = [float(x) for x in self._config.require("futures_entry_sizes_pct")]
            multiples = [float(x) for x in self._config.require("futures_take_profit_r_multiples")]
            closes = [float(x) for x in self._config.require("futures_tp_close_pct")]
            stop = float((stop_loss or {}).get("price") or 0)
            r_distance = abs(price - stop)
            levels = [price]
            levels.extend(float(watch[key]["price"]) for key in ("E2", "E3") if key in watch)
            entries = []
            for index, level in enumerate(levels):
                entries.append({
                    "label": f"E{index + 1}",
                    "price": float(level),
                    "size_pct": sizes[index] if index < len(sizes) else sizes[-1],
                    "kind": "trigger" if index == 0 else "watch",
                    "watch_conditions": list(watch.get(f"E{index + 1}", {}).get("checks", [])),
                    "take_profits": [
                        {"label": f"TP{index_tp + 1}",
                         "price": self._round(level + r_distance * multiple * self._sign(direction)),
                         "r_multiple": multiple, "close_pct": closes[index_tp]}
                        for index_tp, multiple in enumerate(multiples)
                    ],
                })
            return entries

        sizes = [float(x) for x in self._config.require("spot_entry_sizes_pct")]
        pcts = [float(x) for x in self._config.require(
            "scalp_take_profit_pcts" if style == "scalp" else "swing_take_profit_pcts"
        )]
        levels = [("E1", price, "trigger", [])]
        for label in ("E2", "E3"):
            if label in watch:
                levels.append((label, float(watch[label]["price"]), "watch",
                               list(watch[label].get("checks", []))))
        entries = []
        for index, (label, level, kind, checks) in enumerate(levels):
            entries.append({
                "label": label,
                "price": float(level),
                "size_pct": sizes[index] if index < len(sizes) else sizes[-1],
                "kind": kind,
                "watch_conditions": checks,
                "take_profits": [
                    {"label": f"TP{i + 1}",
                     "price": self._round(level * (1 + pct / 100 * self._sign(direction))),
                     "pct": pct}
                    for i, pct in enumerate(pcts)
                ],
            })
        return entries

    @staticmethod
    def _sign(direction: str) -> int:
        return 1 if direction == "long" else -1

    @staticmethod
    def _round(value: float) -> float:
        return float(Decimal(str(value)).quantize(Decimal("0.00000001")))

    def _explicit_checks(self, signal: Mapping[str, Any]) -> str | None:
        if signal.get("status") == "published":
            return "Phase 1 signals may not be published"
        disclaimer = str(signal.get("disclaimer", ""))
        if not disclaimer.strip():
            return "Signal has no disclaimer"
        lowered = disclaimer.lower()
        if any(phrase in lowered for phrase in _FORBIDDEN_PROFIT_PHRASES):
            return "Signal disclaimer promises profit"
        for entry in signal.get("entries", []):
            if len(entry.get("take_profits", [])) < 3:
                return f"{entry['label']} has fewer than three take profits"
            size = entry.get("size_pct")
            if not isinstance(size, (int, float)) or not 0 < size <= 100:
                return f"{entry['label']} size is not a percentage"
        if signal.get("market") == "futures" and not (
            signal.get("stop_loss") and signal.get("futures")
        ):
            return "Futures signal needs a stop and futures risk block"
        return None
