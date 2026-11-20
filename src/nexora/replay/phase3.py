"""Phase 3 recorded scan replay: confirmation to dashboard and Telegram.

This is the single hand-off point for the shadow run. It never confirms a vote
itself: Confirmator applies CF-01…CF-10, SignalEngine validates the signal, and
only then is the record handed to the dashboard state and the notifier. Every
fail-closed path (no model, stale reading, timed-out worker, manual pause, news
caution) stops the run before a signal is published. [SY-03, SY-05, SY-07;
AT-14, AT-26, AT-29, AT-31, AT-32]
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from ..config import Config
from ..delivery.events import NEW_SIGNAL
from ..delivery.state import DashboardState
from ..orchestrator.collection import ModelBudget
from ..orchestrator.confirmation import Confirmator
from ..orchestrator.decisions import DecisionLog
from ..orchestrator.recommendation import RecommendationBuilder
from ..signals.engine import SignalEngine
from ..signals.lifecycle import ShadowLifecycle
from ..validator import Validator


@dataclass
class ReplayResult:
    ok: bool
    reason: str
    confirmation: Any = None
    signal: dict[str, Any] | None = None
    recommendation: dict[str, Any] | None = None
    delivery: Any = None
    decisions: tuple[Any, ...] = ()
    events: tuple[Any, ...] = ()

    @property
    def signal_id(self) -> str | None:
        return str(self.signal["signal_id"]) if self.signal else None


def _fresh_current(votes: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Recorded readings are still true at release; no new reading is invented."""
    current: dict[str, dict[str, Any]] = {}
    for vote in votes:
        current[str(vote["worker"])] = {
            str(item["name"]): deepcopy(item.get("actual"))
            for item in vote.get("conditions", [])
        }
    return current


def _as_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        result = value
    else:
        result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if result.tzinfo is None:
        result = result.replace(tzinfo=timezone.utc)
    return result.astimezone(timezone.utc)


class Phase3Replay:
    """Wire a recorded scan through the existing engine to the delivery layer."""

    def __init__(
        self,
        config: Config,
        state: DashboardState | None = None,
        budget: ModelBudget | None = None,
        notifier: Any = None,
        news: Any = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self.config = config
        self.state = state or DashboardState(config=config)
        self.budget = budget
        self.notifier = notifier
        self.news = news
        self._now = now or (lambda: datetime.now(timezone.utc))
        self.decisions = DecisionLog(now=self._now)
        self.confirmator = Confirmator(config, self.decisions)
        self.engine = SignalEngine(config, now=self._now)
        self.recommendation = RecommendationBuilder(config, now=self._now)
        self.validator = Validator(
            config, self.state.stores.votes, self.state.stores.signals,
            self.state.stores.validator_outcomes, now=self._now,
        )

    def run_scan(
        self,
        scan_id: str,
        votes: list[dict[str, Any]],
        listings: Mapping[str, Mapping[str, str]],
        *,
        pair: str | None = None,
        market: str = "spot",
        direction: str = "long",
        gates_passed: bool = True,
        news_allows: bool | None = None,
        current_by_worker: Mapping[str, Mapping[str, Any]] | None = None,
        recent_keys: set[tuple[str, str, str]] | None = None,
        stop_loss: Mapping[str, Any] | None = None,
        as_of: datetime | None = None,
    ) -> ReplayResult:
        """Run one recorded scan; return no signal on any fail-closed path."""
        target_pair = pair or (votes[0]["pair"] if votes else "BTCUSDT")
        moment = _as_datetime(as_of or self._now())
        allows = self.news.allows_signal(target_pair) if self.news is not None else news_allows
        if allows is None:
            allows = True

        # Fail closed before any vote is counted.
        if self.state.paused:
            return self._reject(scan_id, target_pair, "Manual pause is on: no new signal is released")
        if self.state.session_problem is not None:
            return self._reject(scan_id, target_pair, "Page use is stopped after a session problem")
        if self.budget is not None and not self.budget.allow(scan_id):
            return self._reject(scan_id, target_pair, "No valid LLM model: no signal can be released")
        if not gates_passed:
            return self._reject(scan_id, target_pair, "Gate 1 coin hunting did not pass")
        if not allows:
            return self._reject(scan_id, target_pair, "Gate 2 news caution blocks this pair")

        confirmation = self.confirmator.confirm(
            scan_id, target_pair, market, direction, votes,
            gates_passed=True, news_allows=True,
            recent_keys=recent_keys or set(),
            current_by_worker=dict(current_by_worker or _fresh_current(votes)),
            now=moment,
        )
        if not confirmation.confirmed:
            return self._reject(scan_id, target_pair, confirmation.reason, confirmation)

        built = self.engine.build(confirmation, listings, moment, stop_loss=stop_loss)
        if not built.ok or built.signal is None:
            return self._reject(scan_id, target_pair, built.reason, confirmation)
        signal = built.signal
        if signal.get("status") == "published":
            return self._reject(scan_id, target_pair, "Shadow mode never publishes a signal", confirmation)

        # Store the validated signal once. The notifier owns the app (SSE) event
        # when present; without one the state publishes it so the dashboard still
        # updates. This avoids two identical new-signal events for one signal.
        self.state.stores.signals.put(str(signal["signal_id"]), signal)
        for vote in confirmation.votes:
            self.state.stores.votes.put(str(vote["vote_id"]), vote)

        rec = self.recommendation.build(signal, "Built from confirmed votes in the recorded replay.")
        delivery = None
        if self.notifier is not None:
            delivery = self.notifier.send(NEW_SIGNAL, {
                "signal_id": signal["signal_id"],
                "pair": signal["pair"],
                "style": signal["style"],
                "disclaimer": signal["disclaimer"],
                "status": signal["status"],
                "entry": signal["entries"][0]["price"],
                "take_profits": signal["entries"][0]["take_profits"],
            })
        else:
            self.state.publish_signal(signal)
        self.decisions.record(scan_id, "Shadow signal stored for the dashboard and notifier", target_pair)
        return ReplayResult(
            True, "shadow signal built from recorded votes", confirmation, signal,
            rec.recommendation if rec.ok else None, delivery,
            self.decisions.for_scan(scan_id), self.state.bus.all(),
        )

    def follow_to_outcome(self, signal: Mapping[str, Any], outcome: Mapping[str, Any]) -> dict[str, Any]:
        """Follow a shadow signal to its recorded outcome (AT-26)."""
        lifecycle = ShadowLifecycle(self.config)
        watching = lifecycle.transition(signal, "watching_dca")
        closed = lifecycle.transition(watching, "closed")
        self.state.stores.signals.put(str(closed["signal_id"]), closed)
        self.validator.record_outcome(str(closed["signal_id"]), outcome)
        report = self.validator.report()
        self.state.performance_report = report
        return report

    def _reject(
        self,
        scan_id: str,
        pair: str,
        reason: str,
        confirmation: Any = None,
    ) -> ReplayResult:
        self.decisions.record(scan_id, reason, pair)
        return ReplayResult(
            False, reason, confirmation, decisions=self.decisions.for_scan(scan_id),
            events=self.state.bus.all(),
        )
