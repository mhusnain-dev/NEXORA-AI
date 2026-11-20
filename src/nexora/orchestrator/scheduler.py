"""Scan trigger at the 15-minute UTC candle close (SY-09, NR-01, Q-28, AT-40).

"Just after" the close is the boundary itself: no delay is added and no other
timeframe or future candle is used. The same boundary is the single shared
``as_of`` for every worker in the scan.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from ..config import Config


class ScanScheduler:
    def __init__(self, config: Config) -> None:
        self._boundaries = frozenset(int(x) for x in config.require("candle_close_minutes_utc"))

    def is_scan_boundary(self, moment: datetime) -> bool:
        """True only at a closed 15-minute UTC candle boundary."""
        if moment.tzinfo is None:
            return False
        utc = moment.astimezone(timezone.utc)
        return utc.minute in self._boundaries and utc.second == 0 and utc.microsecond == 0

    def as_of(self, moment: datetime) -> datetime:
        """The candle-close time the scan is evaluated as of, or fail closed."""
        if not self.is_scan_boundary(moment):
            raise ValueError("scan start is not a 15-minute UTC candle close")
        return moment.astimezone(timezone.utc)

    def previous_boundary(self, moment: datetime) -> datetime:
        """The latest closed boundary at or before ``moment`` (no look-ahead)."""
        if moment.tzinfo is None:
            raise ValueError("moment must be timezone-aware (UTC)")
        utc = moment.astimezone(timezone.utc)
        candidate = utc.replace(second=0, microsecond=0)
        while candidate.minute not in self._boundaries:
            candidate -= timedelta(minutes=1)
        return candidate
