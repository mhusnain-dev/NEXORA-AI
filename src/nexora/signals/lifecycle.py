"""Shadow-mode signal state machine (F4, AT-26, AT-33).

The documented states are candidate -> voting -> confirmed -> published ->
active, with watching_dca, closed, withdrawn, expired and blocked_by_news as
terminal or branch states. Phase 1 never sets ``published``: no signal goes
live in shadow mode. Every state change is returned for the decision log.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timezone
from typing import Any, Mapping

from ..config import Config
from ..schemas import validate
from ..storage.stores import MemoryStore

_OPEN_STATUSES = frozenset({"candidate", "voting", "confirmed", "active", "watching_dca"})


class ShadowLifecycle:
    def __init__(self, config: Config) -> None:
        self._config = config

    def transition(self, signal: Mapping[str, Any], event: str, at: datetime | None = None) -> dict[str, Any]:
        """Return a copied signal in its new state, or raise on an invalid change."""
        current = str(signal.get("status", "confirmed"))
        if current == "published":
            raise ValueError("a shadow signal can never be published as live")
        allowed = {
            "candidate": {"voting", "withdrawn", "expired", "blocked_by_news"},
            "voting": {"confirmed", "withdrawn", "expired", "blocked_by_news"},
            "confirmed": {"watching_dca", "closed", "withdrawn", "expired", "blocked_by_news", "active"},
            "active": {"watching_dca", "closed", "withdrawn", "expired", "blocked_by_news"},
            "watching_dca": {"active", "closed", "withdrawn", "expired", "blocked_by_news"},
        }
        targets = allowed.get(current)
        if targets is None or event not in targets:
            raise ValueError(f"cannot go from {current} to {event}")
        changed = dict(signal)
        changed["status"] = event
        if at is not None:
            if at.tzinfo is None:
                at = at.replace(tzinfo=timezone.utc)
            changed["state_changed_at"] = at.astimezone(timezone.utc).isoformat()
        validate(changed, "signal")
        return changed

    def mark_blocked_by_news(
        self,
        signals: MemoryStore,
        blocked_coins: Iterable[str],
        at: datetime | None = None,
    ) -> tuple[str, ...]:
        """AT-09: mark open signals for the named coins, leave other coins alone."""
        coins = {str(coin).upper() for coin in blocked_coins}
        changed: list[str] = []
        for record in tuple(signals.replay()):
            signal = record.value
            if signal.get("status") not in _OPEN_STATUSES:
                continue
            pair = str(signal.get("pair", ""))
            coin = pair[:-len("USDT")] if pair.endswith("USDT") else pair
            if coin.upper() not in coins:
                continue
            updated = self.transition(signal, "blocked_by_news", at=at)
            signals.put(record.key, updated)
            changed.append(record.key)
        return tuple(changed)

    def is_expired(self, signal: Mapping[str, Any], at: datetime) -> bool:
        """True when the configured 2-candle expiry has passed (AT-33)."""
        if at.tzinfo is None:
            at = at.replace(tzinfo=timezone.utc)
        expires = datetime.fromisoformat(str(signal["expires_at"]).replace("Z", "+00:00"))
        return at >= expires
