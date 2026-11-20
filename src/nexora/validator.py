"""Support validator — SY-05, SY-06, CF-07, AT-26, AT-27.

Records every vote and signal with its raw readings, follows the real price path
from recorded outcomes and reports per method and parameter set against the
owner-approved evidence targets. Shadow mode only: no method is called reliable
before its target is reached. The report is a plain record with no schema.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from .config import Config
from .storage.stores import MemoryStore

# Values that change what a signal means. They are read from the single config
# file only, so different skill versions or settings never share a report row.
_PARAMETER_KEYS = (
    "hb_rsi_band_low", "hb_rsi_band_high",
    "methods.scalp.support_rsi.enabled", "methods.scalp.engulfing.enabled",
    "methods.scalp.consolidation.enabled", "methods.scalp.order_block_trades.enabled",
    "method.engulfing.uptrend_timeframe", "method.hidden_bullish.e3_1d_rsi_band",
    "vi_transparent_body_ratio", "gains_price_action_timeframe", "sentiment_rsi_heatmap_max",
    "at_level_pct", "rsi_entry", "support_rsi_shift_band_low", "support_rsi_shift_band_high",
    "spot_entry_sizes_pct", "scalp_take_profit_pcts", "swing_take_profit_pcts",
    "signal_expiry_candles", "level3_popup_sound", "dca_check_4h_points",
    "dca_check_1d_points", "loss_guard_watch_pct", "loss_guard_dca_pct",
    "loss_guard_weighted_average_display",
)


_EVIDENCE_KEYS = {
    ("spot", "scalp"): ("evidence_target_spot_scalp_signals", "evidence_target_spot_scalp_weeks"),
    ("futures", "scalp"): ("evidence_target_futures_signals", "evidence_target_futures_weeks"),
    ("spot", "swing"): ("evidence_target_spot_swing_signals", "evidence_target_spot_swing_weeks"),
}


class Validator:
    def __init__(
        self,
        config: Config,
        votes: MemoryStore,
        signals: MemoryStore,
        outcomes: MemoryStore,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self._config = config
        self._votes = votes
        self._signals = signals
        self._outcomes = outcomes
        self._now = now or (lambda: datetime.now(timezone.utc))

    def group(self, signal: Mapping[str, Any]) -> tuple[str, str, str, str]:
        """Method, market, style and parameter set for the evidence report."""
        votes = signal.get("votes") or []
        method = str(votes[0]["worker"]) if votes else "unknown"
        versions = sorted({
            f"{vote.get('worker', 'unknown')}@{vote.get('skill_version', 'unknown')}"
            for vote in votes
        }) or ["no_votes"]
        values = ";".join(
            f"{key}={self._config.get(key, 'not_set')}" for key in _PARAMETER_KEYS
        )
        parameter_set = f"config={self._config.version};skills={','.join(versions)};{values}"
        return method, str(signal.get("market")), str(signal.get("style")), parameter_set

    def record_outcome(self, signal_id: str, outcome: Mapping[str, Any]) -> None:
        """Follow a shadow signal to its real outcome using recorded prices."""
        record = dict(outcome)
        record["signal_id"] = signal_id
        self._outcomes.put(signal_id, record)

    def report(self) -> dict[str, Any]:
        """Report per method/parameter set. ``targets_reached`` starts False."""
        completed = Counter()
        for record in self._outcomes.all():
            signal = self._signals.get(record.key).value
            completed[self.group(signal)] += 1

        groups: list[dict[str, Any]] = []
        any_reached = False
        for signal_record in self._signals.replay():
            method, market, style, parameter_set = self.group(signal_record.value)
            key = (method, market, style, parameter_set)
            if any(item.get("method") == method and item.get("parameter_set") == parameter_set
                   and item.get("market") == market and item.get("style") == style for item in groups):
                continue
            targets = _EVIDENCE_KEYS.get((market, style))
            if targets is None:
                continue
            needed = int(self._config.require(targets[0]))
            weeks = int(self._config.require(targets[1]))
            count = completed[key]
            reached = count >= needed
            any_reached = any_reached or reached
            groups.append({
                "method": method,
                "market": market,
                "style": style,
                "parameter_set": parameter_set,
                "completed_signals": count,
                "target_signals": needed,
                "target_weeks": weeks,
                "target_reached": reached,
                "reliable": False,  # never call a method reliable in this report
            })

        now = self._now()
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
        return {
            "generated_at": now.isoformat(),
            "shadow_mode": True,
            "groups": groups,
            "targets_reached": any_reached,
            "note": "No method is called reliable until its approved evidence target is reached.",
        }

    @staticmethod
    def no_live_signals(signals: MemoryStore) -> bool:
        """AT-26 guard: no signal was ever left in the published state."""
        return all(record.value.get("status") != "published" for record in signals.all())
