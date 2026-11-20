"""News Watch service — delivery and orchestration around the Phase 1 watchdog.

The state machine (alerts, de-duplication, Level 2 / Level 3, the NR-26 timeout
and session blocking) lives in ``nexora.gates.news.NewsWatchdog``. This module
only drives that watchdog on the approved 5-minute cadence, forwards new alerts
to the dashboard state and the notifier, and broadcasts the resulting caution
mode into worker tasks (CF-02). It never creates a signal, places an order or
clears a Level 3 alert by itself.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from datetime import datetime, timedelta, timezone
from typing import Any, Protocol

from ..browser.session import SessionProblem
from ..config import Config
from ..delivery.events import NEWS_ALERT, SESSION_EXPIRED
from ..delivery.state import DashboardState
from ..gates.news import Classifier, NewsWatchdog, NewsModel


class Notifier(Protocol):
    """An injected delivery adapter (the concrete notifier lives in delivery).

    A single ``send(kind, **payload)`` method is enough. ``notify`` or a plain
    callable is also accepted so the service can be used with a small recorder
    in fixture tests. No secret or session file is ever passed to it.
    """

    def send(self, kind: str, **payload: Any) -> Any: ...


def _utc(moment: datetime) -> datetime:
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


class NewsWatchService:
    """Run the watchdog on a cadence and publish its results to delivery."""

    def __init__(
        self,
        config: Config,
        watchdog: NewsWatchdog,
        state: DashboardState,
        notifier: Notifier | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self._config = config
        self._watchdog = watchdog
        self.state = state
        self._notifier = notifier
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._last_run: datetime | None = None

    @property
    def watchdog(self) -> NewsWatchdog:
        return self._watchdog

    @property
    def last_run(self) -> datetime | None:
        return self._last_run

    @property
    def notifier(self) -> Notifier | None:
        return self._notifier

    # --- cadence -------------------------------------------------------------
    def should_run(self, last_run: datetime | None) -> bool:
        """True on the first run, then after the configured interval has elapsed.

        The interval comes only from ``news_interval_minutes`` (APPROVED, 5 by
        default); no cadence number is written here.
        """
        if last_run is None:
            return True
        interval = timedelta(minutes=float(self._config.require("news_interval_minutes")))
        return (_utc(self._now()) - _utc(last_run)) >= interval

    # --- one recorded check --------------------------------------------------
    def tick(
        self,
        headlines: Iterable[dict[str, Any]],
        classifier: Classifier | NewsModel | None,
    ) -> list[dict[str, Any]]:
        """Read one batch if due, publish its alerts and refresh the caution state."""
        if not self.should_run(self._last_run):
            return []

        created = list(self._watchdog.ingest(headlines, classifier))
        for alert in created:
            # DashboardState.publish_news_alert is the single NEWS_ALERT bus path.
            self.state.publish_news_alert(alert)
            payload: dict[str, Any] = {
                "alert_id": alert["alert_id"],
                "level": alert["level"],
                "reason": alert["reason"],
                "headline": alert["headline"],
                "url": alert["url"],
            }
            if alert["level"] == 3:
                # NW-06: the approved named flag controls the Level 3 pop-up sound.
                payload["popup_sound"] = bool(self._config.require("level3_popup_sound"))
            self._notify(NEWS_ALERT, **payload)

        self._watchdog.expire_level2()
        self._refresh_caution(created)
        self._last_run = self._now()
        return created

    def run_batches(
        self,
        batches: Sequence[Iterable[dict[str, Any]]],
        classifier: Classifier | NewsModel | None,
    ) -> list[list[dict[str, Any]]]:
        """Fixture helper: replay recorded batches with the injected clock.

        Batches that arrive before the interval has elapsed are skipped without
        reading. There is no sleep and no live polling.
        """
        return [self.tick(batch, classifier) for batch in batches]

    # --- orchestrator broadcast (CF-02) -------------------------------------
    def apply_caution(self, tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Return copies of worker tasks carrying the caution mode for their pair.

        Level 2 blocks only the named coin; Level 3 yields ``level_3_paused``
        for every pair. Level 1 stays ``level_1_watch`` (information only).
        """
        prepared: list[dict[str, Any]] = []
        for task in tasks:
            copied = dict(task)
            params = dict(copied.get("params") or {})
            pair = str(copied.get("pair", ""))
            mode = self._watchdog.caution_mode(pair)
            params["caution_mode"] = mode
            copied["params"] = params
            copied["caution_mode"] = mode
            prepared.append(copied)
        return prepared

    def allows_signal(self, pair: str) -> bool:
        """Delegate to the watchdog: a blocked coin or Level 3 never releases."""
        return self._watchdog.allows_signal(pair)

    # --- safety paths --------------------------------------------------------
    def handle_session_problem(self, problem: SessionProblem) -> None:
        """Stop page use, alarm the owner and fail closed (NW-05 / AT-12)."""
        try:
            self._watchdog.read_failed(problem)  # sets session_blocked and raises
        except SessionProblem:
            status = problem.as_status()
            # The state records the pop-up and publishes SESSION_EXPIRED on the bus.
            self.state.report_session_problem(status)
            self._notify(SESSION_EXPIRED, **status)
            self._refresh_caution()
            raise
        raise problem  # fail closed even if the watchdog contract ever changes

    # --- owner-only controls -------------------------------------------------
    def owner_clear_level2(self, coin: str) -> None:
        """Owner action only; the service never calls this on its own."""
        self._watchdog.clear_level2(coin, by="user")
        self._refresh_caution()

    def owner_clear_level3(self) -> None:
        """Owner action only; Level 3 is never cleared by a timeout or a tick."""
        self._watchdog.clear_level3()
        self._refresh_caution()

    # --- helpers -------------------------------------------------------------
    def _refresh_caution(self, created: Iterable[dict[str, Any]] = ()) -> None:
        pair = self._representative_pair(created)
        self.state.set_caution(self._watchdog.caution_mode(pair), self._watchdog.level3_active)

    def _representative_pair(self, created: Iterable[dict[str, Any]]) -> str:
        """Pick a pair that exposes a Level 2 block when one is active."""
        blocked = sorted(self._watchdog.blocked_coins())
        if blocked:
            return self._as_pair(blocked[0])
        for alert in reversed(tuple(created) or self._watchdog.alerts):
            for coin in alert.get("coins") or []:
                return self._as_pair(str(coin))
        return ""  # no coin: Level 1 / Level 3 / normal come from the watchdog

    @staticmethod
    def _as_pair(coin: str) -> str:
        return coin if coin.endswith("USDT") else f"{coin}USDT"

    def _notify(self, kind: str, **payload: Any) -> None:
        if self._notifier is None:
            return
        send = getattr(self._notifier, "send", None)
        if send is None:
            send = getattr(self._notifier, "notify", None)
        if send is None and callable(self._notifier):
            send = self._notifier
        if send is not None:
            # The real support-notifier takes send(kind, payload_dict). Pass one
            # dict so the service composes with the production notifier.
            send(kind, dict(payload))
