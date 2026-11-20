"""Loss Guard actions for open signals (LG-01…LG-06, PR-04, PR-09, FU-08).

Every action is a plain-English message for the notifier. Nothing here places
an order, opens a wallet or withdraws. Fills arrive through a read-only reader;
no key, secret, cookie or session value is read, logged or stored. The delivery
rule ID for these messages is not specified in docs/11, so none is invented.

The DCA readings used by ``evaluate_spot`` and ``watch_arrival`` are attached
by the caller to the signal under ``dca_readings``: either one map per watch
entry label (``{"E2": {...}, "E3": {...}}``) or one flat map used for both.
Missing, stale or unreadable readings fail closed to "skip".
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Callable, Mapping, Protocol, runtime_checkable

from ..config import Config
from . import dca as dca_module
from .dca import DcaResult

_WATCH_LABELS = ("E2", "E3")


@runtime_checkable
class FillsReader(Protocol):
    """Read-only source of the owner's real fills; never a trading connection."""

    def fills(self, pair: str) -> list[dict[str, Any]]:
        ...


def read_fills(reader: FillsReader, pair: str) -> list[dict[str, Any]]:
    """Return the caller's recorded fills. No secret is logged or stored."""
    return list(reader.fills(pair))


@dataclass(frozen=True)
class LossGuardAction:
    """One message for the notifier. ``type`` is never an order type."""

    type: str
    pair: str
    reason: str
    rule_ids: tuple[str, ...] = ()
    evidence: tuple[Any, ...] = ()
    average: float | None = None
    average_take_profits: tuple[dict[str, Any], ...] | None = None
    money_in_coin: float | None = None
    cooldown_until: str | None = None
    new_stop: float | None = None
    data_time: str | None = None


class _ModuleDca:
    """Default checker adapter around the recorded-readings DCA functions."""

    @staticmethod
    def check_dca1(readings: Mapping[str, Any], config: Config) -> DcaResult:
        return dca_module.check_dca1(readings, config)

    @staticmethod
    def check_dca2(readings: Mapping[str, Any], config: Config) -> DcaResult:
        return dca_module.check_dca2(readings, config)


class LossGuard:
    """After-the-fact spot and futures protections, using recorded data only."""

    def __init__(self, config: Config, dca: Any = None, now: Callable[[], datetime] | None = None) -> None:
        self._config = config
        self._dca = dca if dca is not None else _ModuleDca()
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._cooldowns: dict[tuple[str, str], datetime] = {}

    # --- public API ---------------------------------------------------------

    def evaluate_spot(
        self,
        signal: Mapping[str, Any],
        price: float,
        entry_price: float | None = None,
        news_allows: bool = True,
        setup_ok: bool = True,
    ) -> LossGuardAction:
        """LG-01 watch at -1%; LG-02 DCA buy-or-skip at -3%. Never sells."""
        pair = str(signal.get("pair", ""))
        reference = entry_price if entry_price is not None else (signal.get("entries") or [{}])[0].get("price")
        entry = self._number(reference)
        current = self._number(price)
        if entry is None or entry <= 0 or current is None:
            return self._action(
                "skip", pair,
                "A valid entry price or current price is missing; no buy instruction.",
                ("LG-02",),
            )

        drop_pct = (current - entry) / entry * 100
        watch_pct = float(self._config.require("loss_guard_watch_pct"))
        dca_pct = float(self._config.require("loss_guard_dca_pct"))

        if drop_pct <= -dca_pct:
            if not news_allows or not setup_ok:
                return self._action(
                    "skip", pair,
                    "Price is at the DCA level, but the setup or the news re-check "
                    "did not pass. No buy instruction is sent.",
                    ("LG-02",),
                )
            chosen = self._watch_entry(signal, current)
            if chosen is None:
                return self._action(
                    "skip", pair,
                    "This signal has no watch entry with a DCA check; no buy instruction.",
                    ("LG-02",),
                )
            label, _distance, entry_data = chosen
            result = self._run_check(label, signal, ("LG-02",))
            return self._from_dca_result(result, pair, ("LG-02",), self._readings_data_time(signal, label))

        if drop_pct <= -watch_pct:
            return self._action(
                "watch", pair,
                f"Price is about {watch_pct:g}% below the entry price. Re-check the "
                "setup and the news, then watch. Take no other action; a 1% drop "
                "does not trigger a buy or a sell.",
                ("LG-01",),
                evidence=({"entry_price": entry, "price": current, "drop_pct": self._round(drop_pct)},),
            )

        return self._action(
            "skip", pair,
            f"Price is not yet {watch_pct:g}% below the entry price; no Loss Guard action.",
            ("LG-01",),
        )

    def watch_arrival(
        self, signal: Mapping[str, Any], price: float
    ) -> LossGuardAction | None:
        """PR-04 / NR-22: re-run a watch entry's DCA checks within 0.2%."""
        pair = str(signal.get("pair", ""))
        current = self._number(price)
        threshold = float(self._config.require("watch_arrival_pct"))
        if current is None:
            return None
        chosen = self._watch_entry(signal, current, max_distance_pct=threshold)
        if chosen is None:
            return None
        label, _distance, _entry_data = chosen
        result = self._run_check(label, signal, ("PR-04", "NR-22"))
        return self._from_dca_result(
            result, pair, ("PR-04", "NR-22"), self._readings_data_time(signal, label)
        )

    def apply_fill(
        self, signal: Mapping[str, Any], fills: list[dict[str, Any]]
    ) -> LossGuardAction:
        """LG-03 / PR-09: weighted average and TPs from filled entries only.

        The calculation is always done. Display of the derived take profits is
        PROPOSED: it appears in the action only when the config flag is enabled.
        DCA-2 adds the LG-04 hold reminder. No order is created.
        """
        pair = str(signal.get("pair", ""))
        rows: list[tuple[float, float]] = []
        for fill in fills or []:
            fill_price = self._number((fill or {}).get("price"))
            size = self._number((fill or {}).get("size_pct"))
            if fill_price is None or fill_price <= 0 or size is None or size <= 0:
                return self._action(
                    "dca_result", pair,
                    "A recorded fill has no valid price or size; the weighted "
                    "average is not computed and no buy instruction is sent.",
                    ("LG-03",),
                )
            rows.append((fill_price, size))
        if not rows:
            return self._action(
                "dca_result", pair,
                "No recorded fills were supplied; the weighted average is not computed.",
                ("LG-03",),
            )

        total_size = sum(size for _price, size in rows)
        average = self._round(sum(price * size for price, size in rows) / total_size)
        style = str(signal.get("style", "scalp"))
        pct_key = "scalp_take_profit_pcts" if style == "scalp" else "swing_take_profit_pcts"
        pcts = [float(value) for value in self._config.require(pct_key)]
        sign = 1 if str(signal.get("direction", "long")) == "long" else -1
        derived: tuple[dict[str, Any], ...] = tuple(
            {"label": f"TP{index + 1}",
             "price": self._round(average * (1 + sign * pct / 100)),
             "pct": pct}
            for index, pct in enumerate(pcts)
        )

        display = str(self._config.require("loss_guard_weighted_average_display")).strip().lower() == "enabled"
        visible = derived if display else None
        evidence: list[dict[str, Any]] = [{
            "fills": [{"price": price, "size_pct": size} for price, size in rows],
            "total_size_pct": self._round(total_size),
            "derived_take_profits": [dict(item) for item in derived],
            "display_status": (
                "shown as extra information (PR-09 PROPOSED flag enabled)"
                if display else
                "calculated but not displayed (PR-09 PROPOSED flag disabled)"
            ),
        }]

        expected_entries = len(self._config.require("spot_entry_sizes_pct"))
        labels = {str((fill or {}).get("label", "")).upper() for fill in fills or []}
        is_dca2 = len(rows) >= expected_entries or "E3" in labels
        rules = ("LG-03", "PR-09") + (("LG-04",) if is_dca2 else ())

        if display:
            display_note = (
                " Take profits from the average are shown as extra information "
                "only; the entry-based take profits still apply."
            )
        else:
            display_note = (
                " Take profits from the average are calculated but not displayed "
                "because the PROPOSED display flag is disabled; the entry-based "
                "take profits still apply."
            )

        if is_dca2:
            reason = (
                "DCA-2 is filled. Hold until the price recovers and keep watching "
                "the news. Recovery is not guaranteed. "
            )
        else:
            reason = "A DCA entry is filled. "
        reason += (
            f"The weighted average of the filled entries is {average:g} "
            f"({total_size:g}% of planned capital is in the coin)."
            + display_note
            + " This is information only; no order is placed."
        )

        return self._action(
            "hold" if is_dca2 else "dca_result", pair, reason, rules,
            evidence=tuple(evidence), average=average,
            average_take_profits=visible, money_in_coin=self._round(total_size),
        )

    def futures_stop_hit(
        self, signal: Mapping[str, Any], at: datetime | str | None = None
    ) -> LossGuardAction:
        """LG-05 / NR-24 / FU-08: record the planned loss and start a cooldown."""
        pair = str(signal.get("pair", ""))
        direction = str(signal.get("direction", "")).lower()
        moment = self._as_datetime(at)
        hours = float(self._config.require("cooldown_hours"))
        until = moment + timedelta(hours=hours)
        self._cooldowns[(pair.upper(), direction)] = until
        stop = (signal.get("stop_loss") or {}).get("price")
        return self._action(
            "cooldown", pair,
            f"The recorded futures stop for {pair} {direction} was hit. The "
            "planned loss is recorded only: no order is placed. No new signal "
            f"on this coin and direction before {until.isoformat()} "
            f"({hours:g} hours). Never add to a losing futures trade.",
            ("LG-05", "NR-24", "FU-08"),
            evidence=({"stop_price": stop, "hit_at": moment.isoformat()},),
            cooldown_until=until.isoformat(),
        )

    def is_in_cooldown(
        self, pair: str, direction: str, at: datetime | str | None = None
    ) -> bool:
        """True while the (coin, direction) cooldown is still running."""
        until = self._cooldowns.get((str(pair).upper(), str(direction).lower()))
        if until is None:
            return False
        return self._as_datetime(at) < until

    def futures_after_tp1(self, signal: Mapping[str, Any]) -> LossGuardAction:
        """LG-06: after TP1, the stop moves to break-even (the entry price)."""
        pair = str(signal.get("pair", ""))
        entries = signal.get("entries") or [{}]
        entry = self._number(entries[0].get("price"))
        if entry is None:
            return self._action(
                "skip", pair,
                "No recorded entry price is available; the stop is not changed.",
                ("LG-06",),
            )
        previous = (signal.get("stop_loss") or {}).get("price")
        return self._action(
            "stop_to_break_even", pair,
            f"TP1 was reached. The stop is moved to break-even at the entry "
            f"price ({entry:g}). No profit is promised and no order is placed.",
            ("LG-06",),
            evidence=({"take_profit": "TP1", "stop_before": previous},),
            new_stop=entry,
        )

    # --- internals ----------------------------------------------------------

    def _action(
        self,
        kind: str,
        pair: str,
        reason: str,
        rule_ids: tuple[str, ...],
        evidence: tuple[Any, ...] = (),
        **optional: Any,
    ) -> LossGuardAction:
        allowed = {
            "watch", "buy_now", "skip", "dca_result", "cooldown",
            "stop_to_break_even", "hold",
        }
        if kind not in allowed:
            raise ValueError(f"unknown Loss Guard action type {kind!r}")
        return LossGuardAction(
            type=kind, pair=pair, reason=reason,
            rule_ids=tuple(dict.fromkeys(rule_ids)), evidence=tuple(evidence),
            **optional,
        )

    def _from_dca_result(
        self,
        result: DcaResult,
        pair: str,
        prefix: tuple[str, ...],
        data_time: str | None,
    ) -> LossGuardAction:
        rules = prefix + tuple(result.rule_ids)
        evidence: tuple[Any, ...] = ({
            "dca_checks": [dict(item) for item in result.checks],
            "dca_reason": result.reason,
        },)
        if result.passed:
            return self._action(
                "buy_now", pair,
                "All DCA checks are fully true on the recorded readings. "
                + result.reason + " This is a signal only; no order is placed.",
                rules, evidence, data_time=data_time or None,
            )
        return self._action(
            "skip", pair,
            "The DCA checks are not fully true. " + result.reason
            + " No buy instruction is sent.",
            rules, evidence, data_time=data_time or None,
        )

    def _run_check(
        self, label: str, signal: Mapping[str, Any], prefix: tuple[str, ...]
    ) -> DcaResult:
        readings = self._readings_for(signal, label)
        rules = prefix + (("PA-06",) if label == "E2" else ("PA-07",))
        if readings is None:
            return DcaResult(
                False, (),
                f"No recorded DCA readings are attached for {label}; no buy instruction.",
                rules,
            )
        if readings.get("stale") or readings.get("session_problem"):
            return DcaResult(
                False, (),
                f"The recorded DCA readings for {label} are stale or unreadable; "
                "no buy instruction.",
                rules,
            )
        if label == "E2":
            return self._dca.check_dca1(readings, self._config)
        return self._dca.check_dca2(readings, self._config)

    @staticmethod
    def _readings_for(signal: Mapping[str, Any], label: str) -> Mapping[str, Any] | None:
        source = signal.get("dca_readings")
        if not isinstance(source, Mapping):
            return None
        nested = source.get(label)
        if isinstance(nested, Mapping):
            return nested
        # A flat map is used for both watch entries, but never treat the label
        # keys themselves as readings.
        if any(key in source for key in _WATCH_LABELS):
            return None
        return source

    @staticmethod
    def _readings_data_time(signal: Mapping[str, Any], label: str) -> str | None:
        readings = LossGuard._readings_for(signal, label)
        if readings is None:
            return None
        value = readings.get("data_time")
        return str(value) if value else None

    def _watch_entry(
        self,
        signal: Mapping[str, Any],
        price: float,
        *,
        max_distance_pct: float | None = None,
    ) -> tuple[str, float, Mapping[str, Any]] | None:
        """Nearest watch entry with a named DCA check; E2 wins a tie."""
        candidates: list[tuple[float, int, str, Mapping[str, Any]]] = []
        # Exact decimal arithmetic on the recorded prices: 89.82 against a
        # level of 90 is exactly 0.2%, not a floating-point 0.200000000000008.
        # This is not an invented tolerance; the threshold stays as recorded.
        limit = (
            Decimal(str(max_distance_pct)) if max_distance_pct is not None else None
        )
        current = Decimal(str(price))
        for entry in signal.get("entries") or []:
            label = str((entry or {}).get("label", ""))
            if (entry or {}).get("kind") != "watch" or label not in _WATCH_LABELS:
                continue
            level = self._number((entry or {}).get("price"))
            if level is None or level <= 0:
                continue
            level_decimal = Decimal(str(level))
            distance_decimal = abs(current - level_decimal) / level_decimal * Decimal(100)
            if limit is not None and distance_decimal > limit:
                continue
            candidates.append((float(distance_decimal), 0 if label == "E2" else 1, label, entry))
        if not candidates:
            return None
        distance, _order, label, entry = min(candidates, key=lambda item: (item[0], item[1]))
        return label, distance, entry

    def _as_datetime(self, value: datetime | str | None) -> datetime:
        if value is None:
            moment = self._now()
        elif isinstance(value, datetime):
            moment = value
        else:
            moment = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        return moment.astimezone(timezone.utc)

    @staticmethod
    def _number(value: Any) -> float | None:
        if isinstance(value, bool) or value is None:
            return None
        try:
            result = float(value)
        except (TypeError, ValueError):
            return None
        return result if result == result and abs(result) != float("inf") else None

    @staticmethod
    def _round(value: float) -> float:
        return float(Decimal(str(value)).quantize(Decimal("0.00000001")))
