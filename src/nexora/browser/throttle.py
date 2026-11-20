"""Global page-load throttle — at most N loads per minute (SY-11, AT-34).

The limit is injected from the single config file; it is not hard-coded here.
A clock callable makes the rule testable without waiting or live page loads.
"""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

from ..config import Config

ThrottleEventCallback = Callable[["ThrottleEvent"], None]


@dataclass(frozen=True)
class ThrottleEvent:
    """Record of a blocked page load. No site verification is bypassed."""

    at: float
    blocked_count: int
    limit_per_minute: int


class PageLoadThrottle:
    """Sliding-window limiter shared by all Playwright page loads."""

    def __init__(
        self,
        limit_per_minute: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
        on_block: ThrottleEventCallback | None = None,
    ) -> None:
        if limit_per_minute <= 0:
            raise ValueError("page-load limit must be positive")
        if window_seconds <= 0:
            raise ValueError("throttle window must be positive")
        self.limit_per_minute = limit_per_minute
        self.window_seconds = window_seconds
        self._clock = clock
        self._on_block = on_block
        self._loads: deque[float] = deque()
        self._blocked = 0

    def try_acquire(self) -> bool:
        """Return True if a page load may proceed; otherwise block and log."""
        now = self._clock()
        self._expire(now)
        if len(self._loads) >= self.limit_per_minute:
            self._blocked += 1
            event = ThrottleEvent(now, self._blocked, self.limit_per_minute)
            if self._on_block is not None:
                self._on_block(event)
            return False
        self._loads.append(now)
        return True

    def _expire(self, now: float) -> None:
        cutoff = now - self.window_seconds
        while self._loads and self._loads[0] <= cutoff:
            self._loads.popleft()

    @property
    def loads_in_window(self) -> int:
        self._expire(self._clock())
        return len(self._loads)


def build_page_load_throttle(
    config: Config,
    clock: Callable[[], float] = time.monotonic,
    on_block: ThrottleEventCallback | None = None,
) -> PageLoadThrottle:
    """Build the shared throttle from the single config file (SY-11)."""
    return PageLoadThrottle(
        limit_per_minute=int(config.require("browser_page_loads_per_minute")),
        window_seconds=float(config.require("browser_throttle_window_seconds")),
        clock=clock,
        on_block=on_block,
    )
