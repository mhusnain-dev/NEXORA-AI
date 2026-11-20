"""First News Watch-Dog (NW-01…NW-05) — Phase 1 task D.

Reads recorded headlines (the live Playwright read stays OPEN pending the Phase 0
feasibility result), merges duplicates, classifies new headlines with an injected
model, and holds the Level 2 / Level 3 gate state. App and Telegram alert events
are *recorded* here; their visible delivery is Phase 3.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import datetime, timedelta, timezone
from typing import Any, Protocol

from ..browser.session import SessionProblem
from ..config import Config
from ..schemas import validate

Classifier = Callable[[dict[str, Any]], dict[str, Any] | None]


class NewsModel(Protocol):
    """A model chosen by the self-test. ``None`` means no valid model."""

    def classify(self, headline: dict[str, Any]) -> dict[str, Any] | None: ...


def _parse_time(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    text = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


class NewsWatchdog:
    """Maintain alerts and the caution state from recorded headlines."""

    def __init__(
        self,
        config: Config,
        now: Callable[[], datetime] | None = None,
        on_event: Callable[[dict[str, Any]], None] | None = None,
    ) -> None:
        self._config = config
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._on_event = on_event
        self._alerts: list[dict[str, Any]] = []
        self._seen: set[tuple[str, str]] = set()
        self._level2: dict[str, dict[str, Any]] = {}
        self._level3: dict[str, Any] | None = None
        self._events: list[dict[str, Any]] = []
        self._session_blocked = False

    @property
    def alerts(self) -> tuple[dict[str, Any], ...]:
        return tuple(self._alerts)

    @property
    def events(self) -> tuple[dict[str, Any], ...]:
        return tuple(self._events)

    @property
    def session_blocked(self) -> bool:
        return self._session_blocked

    def ingest(
        self,
        headlines: Iterable[dict[str, Any]],
        classifier: Classifier | NewsModel | None,
    ) -> list[dict[str, Any]]:
        """Classify new, non-duplicate headlines. Fail closed without a model."""
        if self._session_blocked:
            self._event("news_read_blocked", "Page use is stopped after a session problem.")
            return []
        choose = classifier.classify if hasattr(classifier, "classify") else classifier
        created: list[dict[str, Any]] = []
        for item in headlines:
            headline = dict(item)
            if self._is_duplicate(headline):
                self._event("duplicate_headline", "No second alert was created.")
                continue
            if choose is None:
                self._event("no_valid_model", "No new alert: no valid model is available.")
                continue
            classification = choose(headline)
            if not classification:
                self._event("no_valid_model", "No new alert: the model returned no classification.")
                continue
            alert = self._build_alert(headline, classification)
            validate(alert, "news_alert")
            self._alerts.append(alert)
            self._remember(headline)
            self._apply_state(alert)
            created.append(alert)
            self._event("app_alert", f"New Level {alert['level']} alert recorded for the app.")
            self._event("telegram_alert", "Telegram alert event recorded for Phase 3 delivery.")
        return created

    def read_failed(self, problem: SessionProblem) -> None:
        """Record a session problem event, stop page use and fail closed (NW-05)."""
        self._session_blocked = True
        self._event("session_problem", problem.as_status())
        raise problem

    def blocked_coins(self) -> frozenset[str]:
        return frozenset(self._level2)

    @property
    def level3_active(self) -> bool:
        return self._level3 is not None

    def caution_mode(self, pair: str) -> str:
        if self._session_blocked or self.level3_active:
            return "level_3_paused"
        coin = pair[: -len("USDT")] if pair.endswith("USDT") else pair
        if coin.upper() in self._level2:
            return "level_2_coin_blocked"
        if any(alert["level"] == 1 and alert["status"] == "open" for alert in self._alerts):
            return "level_1_watch"
        return "normal"

    def allows_signal(self, pair: str) -> bool:
        return self.caution_mode(pair) not in ("level_2_coin_blocked", "level_3_paused")

    def clear_level2(self, coin: str, by: str = "user") -> None:
        """Only the owner clears a Level 2 alert early."""
        key = coin.upper()
        self._level2.pop(key, None)
        for alert in self._alerts:
            if (
                alert["level"] == 2
                and alert["scope"] == "coin"
                and key in {str(c).upper() for c in alert.get("coins", [])}
                and alert["status"] == "open"
            ):
                alert["status"] = "cleared"
                alert["cleared_by"] = by
                alert["cleared_at"] = self._now().isoformat()
        self._event("level2_cleared", f"Level 2 for {key} was cleared by {by}.")

    def expire_level2(self) -> None:
        """Clear aged Level 2 alerts only when no related headline arrived later.

        NR-26 says "no new related headline", not "no new Level 2 headline":
        any level naming the coin restarts the six-hour wait.
        """
        timeout = float(self._config.require("news_level2_timeout_hours")) * 3600
        now = self._now()
        for coin, alert in list(self._level2.items()):
            latest = _parse_time(alert["detected_at"])
            for other in self._alerts:
                if other is alert:
                    continue
                if coin not in {str(c).upper() for c in other.get("coins", [])}:
                    continue
                detected = _parse_time(other["detected_at"])
                if detected > latest:
                    latest = detected
            if (now - latest).total_seconds() >= timeout:
                self.clear_level2(coin, by="timeout")

    def clear_level3(self) -> None:
        """Only the owner clears Level 3; the system never calls this itself."""
        if self._level3 is None:
            return
        self._level3["status"] = "cleared"
        self._level3["cleared_by"] = "user"
        self._level3["cleared_at"] = self._now().isoformat()
        self._level3 = None
        self._event("level3_cleared", "The owner cleared the Level 3 pause.")

    def _is_duplicate(self, headline: dict[str, Any]) -> bool:
        for field in self._config.require("news_dedupe_fields"):
            value = headline.get(str(field))
            if value and (str(field), str(value)) in self._seen:
                return True
        return False

    def _remember(self, headline: dict[str, Any]) -> None:
        for field in self._config.require("news_dedupe_fields"):
            value = headline.get(str(field))
            if value:
                self._seen.add((str(field), str(value)))

    def _build_alert(self, headline: dict[str, Any], classification: dict[str, Any]) -> dict[str, Any]:
        level = classification["level"]
        if level not in (1, 2, 3):
            raise ValueError(f"level must be 1, 2 or 3, got {level!r}")
        reason = str(classification["reason"])
        return {
            "alert_id": f"NA-{len(self.alerts) + 1:04d}",
            "detected_at": self._now().isoformat(),
            "published_at": headline.get("published_at"),
            "headline": headline["headline"],
            "provider": headline["provider"],
            "url": headline["url"],
            "coins": list(headline.get("coins", [])),
            "scope": classification["scope"],
            "category": classification["category"],
            "level": level,
            "reason": f"System classification, not a statement of market fact. {reason}",
            "confidence": classification["confidence"],
            "status": "open",
        }

    def _apply_state(self, alert: dict[str, Any]) -> None:
        if alert["level"] == 2 and alert["scope"] == "coin":
            for coin in alert.get("coins", []):
                self._level2[str(coin).upper()] = alert
        if alert["level"] == 3:
            self._level3 = alert

    def _event(self, kind: str, detail: Any) -> None:
        event = {"type": kind, "at": self._now().isoformat(), "detail": detail}
        self._events.append(event)
        if self._on_event:
            self._on_event(event)
