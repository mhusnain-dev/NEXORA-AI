"""Support notifier: app and Telegram delivery with an NW-07 fallback.

Signals only. No order placement, no invented rule ID and no secret value in
code, logs or event payloads. Message bodies come from ``messages``; channel
delivery comes from ``delivery`` through injected transports.
"""

from .delivery import FALLBACK_REASON, Notifier, Transport
from .messages import (
    KNOWN_KINDS,
    InvalidCandleCloseError,
    UnknownKindError,
    build,
)

__all__ = [
    "Notifier", "Transport", "FALLBACK_REASON", "build",
    "KNOWN_KINDS", "UnknownKindError", "InvalidCandleCloseError",
]
