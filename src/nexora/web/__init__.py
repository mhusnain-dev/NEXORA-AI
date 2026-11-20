"""Private dashboard web layer for Phase 3.

The pages only display records that the engine has already validated. There is
no rule ID for this dashboard in the traceability matrix: it is described in
words, never given an invented ID. Signals are private, so every page needs a
login and real-time events need the same login.
"""

from .app import SESSION_COOKIE, DashboardApp
from .auth import Authenticator

__all__ = ["Authenticator", "DashboardApp", "SESSION_COOKIE"]
