"""Confirmation rule CF-01…CF-10 and dedupe/rank (Phase 1 tasks B5-B10)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from ..config import Config
from .decisions import DecisionLog
from .recheck import recheck_vote, still_true

SWING_WORKERS = frozenset({"method-swing-fear-greed", "method-swing-order-block"})
FUTURES_WORKERS = frozenset({
    "method-fut-insider-trend-bearish",
    "method-fut-hidden-bearish",
    "method-fut-rsi-extremes",
    "method-fut-vi-ema-cross",
})
BLIND_TRADE = "method-blind-trade"


@dataclass(frozen=True)
class Confirmation:
    confirmed: bool
    style: str | None
    votes: tuple[dict[str, Any], ...]
    reason: str

    @property
    def signal_request(self) -> dict[str, Any] | None:
        if not self.confirmed or not self.votes:
            return None
        first = self.votes[0]
        return {
            "pair": first["pair"],
            "market": first["market"],
            "direction": first["direction"],
            "style": self.style,
            "votes": [dict(vote) for vote in self.votes],
        }


class Confirmator:
    """Apply the confirmation rule without relaxing a threshold."""

    def __init__(self, config: Config, decisions: DecisionLog) -> None:
        self._config = config
        self._decisions = decisions

    def confirm(
        self,
        scan_id: str,
        pair: str,
        market: str,
        direction: str,
        votes: list[dict[str, Any]],
        gates_passed: bool,
        news_allows: bool,
        recent_keys: set[tuple[str, str, str]],
        current_by_worker: Mapping[str, Mapping[str, Any]],
        now: datetime | None = None,
    ) -> Confirmation:
        now = now or datetime.now(timezone.utc)
        if bool(self._config.require("manual_pause")):
            return self._reject(scan_id, pair, None, "Manual pause is on: no new signal is released")
        if not gates_passed:
            return self._reject(scan_id, pair, None, "Gate 1 coin hunting did not pass")
        if not news_allows:
            return self._reject(scan_id, pair, None, "Gate 2 news caution blocks this pair")

        usable: list[dict[str, Any]] = []
        for vote in votes:
            if vote.get("worker") == BLIND_TRADE:
                self._decisions.record(scan_id, "Blind trade never votes", pair, BLIND_TRADE)
                continue
            if (vote.get("pair"), vote.get("market"), vote.get("direction")) != (pair, market, direction):
                self._decisions.record(scan_id, "Vote is for a different pair, market or direction",
                                       pair, vote.get("worker"))
                continue
            # A futures short votes ``sell``; a long (and every spot method)
            # votes ``buy``. The expected verdict follows the requested
            # direction, so a wrong-direction vote still cannot count. CF-06:
            # every condition must be fully true in either case.
            expected_verdict = "buy" if direction == "long" else "sell"
            if vote.get("verdict") != expected_verdict or not all(
                item.get("passed") is True for item in vote.get("conditions", [])
            ):
                self._decisions.record(
                    scan_id, f"Vote has a failed condition or no {expected_verdict} verdict",
                    pair, vote.get("worker"),
                )
                continue
            if not vote.get("evidence") or not vote.get("rule_ids"):
                self._decisions.record(scan_id, "Vote has no proof (evidence and rule IDs)",
                                       pair, vote.get("worker"))
                continue
            problems = recheck_vote(vote, self._config)
            if problems:
                self._decisions.record(scan_id, "Vote failed the code re-check: " + "; ".join(problems),
                                       pair, vote.get("worker"))
                continue
            current = current_by_worker.get(vote["worker"])
            if not current:
                self._decisions.record(
                    scan_id, "No fresh reading at release; the vote cannot be counted",
                    pair, vote.get("worker"),
                )
                continue
            changed = still_true(vote, current, self._config)
            if changed:
                self._decisions.record(
                    scan_id, "Vote is no longer fully true at release: " + "; ".join(changed),
                    pair, vote.get("worker"),
                )
                continue
            if now >= datetime.fromisoformat(str(vote["valid_until"]).replace("Z", "+00:00")):
                self._decisions.record(scan_id, "Vote arrived after valid_until", pair, vote.get("worker"))
                continue
            usable.append(vote)

        styles = {vote.get("style") for vote in usable}
        if len(styles) > 1:
            return self._reject(scan_id, pair, None, "Scalp and swing votes were never counted together")

        style = next(iter(styles), None)
        if style is None:
            return self._reject(scan_id, pair, None, "No valid votes remained")
        if style == "scalp" and market == "spot":
            workers = {vote["worker"] for vote in usable}
            needed = 3
            if len(usable) < needed:
                return self._reject(scan_id, pair, style, f"Scalp needs at least {needed} valid votes")
            if not workers <= set(self._spot_scalp_workers()):
                return self._reject(scan_id, pair, style, "Scalp vote from an unknown worker")
        elif style == "swing":
            workers = {vote["worker"] for vote in usable}
            if not SWING_WORKERS <= workers:
                return self._reject(scan_id, pair, style, "Swing needs both swing votes")
        elif style == "scalp" and market == "futures":
            # CF-05: three of the four futures skills. CF-09: a futures signal
            # is never confirmed by spot scalp or swing workers.
            workers = {vote["worker"] for vote in usable}
            needed = 3
            if not workers <= FUTURES_WORKERS:
                return self._reject(scan_id, pair, style, "Futures vote from an unknown worker")
            if len(workers & FUTURES_WORKERS) < needed:
                return self._reject(scan_id, pair, style, f"Futures needs {needed} of 4 futures skills")
        else:
            return self._reject(scan_id, pair, style, "No confirmation rule for this style/market")

        key = (pair, direction, style)
        if key in recent_keys:
            return self._reject(scan_id, pair, style, "Duplicate signal within the dedupe window")

        self._decisions.record(scan_id, f"Confirmed {style} signal with {len(usable)} valid votes", pair)
        return Confirmation(True, style, tuple(self._rank(usable)), "confirmed")

    def dedupe_key(self, pair: str, direction: str, style: str) -> tuple[str, str, str]:
        return (pair, direction, style)

    def dedupe_window_start(self, now: datetime) -> datetime:
        hours = float(self._config.require("dedupe_hours"))
        return now - timedelta(hours=hours)

    def recent_keys(self, records: list[Mapping[str, Any]], now: datetime) -> set[tuple[str, str, str]]:
        start = self.dedupe_window_start(now)
        keys: set[tuple[str, str, str]] = set()
        for record in records:
            at = datetime.fromisoformat(str(record["at"]).replace("Z", "+00:00"))
            if at >= start:
                keys.add((record["pair"], record["direction"], record["style"]))
        return keys

    def _spot_scalp_workers(self) -> tuple[str, ...]:
        # All twelve spot methods; blind trade never votes (CF-10) and the two
        # swing methods are counted only by CF-04 (CF-09).
        return (
            "method-hidden-bullish", "method-support-rsi", "method-engulfing-candle",
            "method-price-action", "method-vi-smoothed-ha", "method-sentiment",
            "method-gains", "method-consolidation", "method-order-block-trades",
        )

    @staticmethod
    def _rank(votes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return sorted(votes, key=lambda item: (item["worker"], item["vote_id"]))

    def _reject(self, scan_id: str, pair: str, style: str | None, reason: str) -> Confirmation:
        self._decisions.record(scan_id, reason, pair, None)
        return Confirmation(False, style, (), reason)
