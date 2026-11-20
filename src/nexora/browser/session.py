"""Fail-closed session problems for TradingView and Coinglass (SY-03, NW-05).

A login wall, verification request or block must stop page use and raise this
exception. No code in this package bypasses captchas or site verification.
"""

from __future__ import annotations


class SessionProblem(RuntimeError):
    """Raised when a browser session cannot be used legitimately."""

    def __init__(self, site: str, reason: str) -> None:
        self.site = site
        self.reason = reason
        super().__init__(f"{site}: {reason}")

    def as_status(self) -> dict[str, str]:
        """Plain-English status for the app pop-up and Telegram alert."""
        return {
            "site": self.site,
            "reason": self.reason,
            "action": "Page use stopped. Please check the session and try again.",
        }
