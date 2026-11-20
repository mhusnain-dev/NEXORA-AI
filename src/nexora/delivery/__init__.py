"""Delivery layer for Phase 3: events and shared dashboard state.

Only validated engine results and safety services publish here. The dashboard
renders these records; it never decides whether a signal is confirmed.
"""

from .events import (
    BLIND_TRADE_STEP,
    DCA_RESULT,
    NEWS_ALERT,
    NEW_SIGNAL,
    SESSION_EXPIRED,
    SYSTEM_ERROR,
    WITHDRAWN_SIGNAL,
    DeliveryEvent,
    EventBus,
    sse_frame,
)
from .state import DashboardState

__all__ = [
    "NEW_SIGNAL", "DCA_RESULT", "NEWS_ALERT", "WITHDRAWN_SIGNAL",
    "SESSION_EXPIRED", "SYSTEM_ERROR", "BLIND_TRADE_STEP",
    "DeliveryEvent", "EventBus", "sse_frame", "DashboardState",
]
