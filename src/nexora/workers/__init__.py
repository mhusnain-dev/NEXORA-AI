"""The three first method workers."""

from .base import build_vote, condition
from .engulfing import evaluate as engulfing
from .hidden_bullish import evaluate as hidden_bullish
from .support_rsi import evaluate as support_rsi

WORKERS = {
    "method-hidden-bullish": hidden_bullish,
    "method-support-rsi": support_rsi,
    "method-engulfing-candle": engulfing,
}

__all__ = ["WORKERS", "build_vote", "condition", "hidden_bullish", "support_rsi", "engulfing"]
