"""Loss Guard — the after-the-fact spot and futures protections (LG-01…LG-06).

Signals only. No order, wallet or withdrawal. No secret is read, logged or
stored here; fills are supplied by the caller through a read-only reader.
The delivery-rule ID for Loss Guard messages is not specified in docs/11, so
this package describes messages in plain English and never invents an ID.
"""

from __future__ import annotations

from .dca import DcaResult, check_dca1, check_dca2
from .guard import (
    FillsReader,
    LossGuard,
    LossGuardAction,
    read_fills,
)

__all__ = (
    "DcaResult",
    "check_dca1",
    "check_dca2",
    "FillsReader",
    "LossGuard",
    "LossGuardAction",
    "read_fills",
)
