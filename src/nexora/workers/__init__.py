"""Method worker registry.

``WORKERS`` is the Phase 1 three-worker catalogue and is kept unchanged so the
Phase 1 recorded-fixture contract still holds. Phase 2 adds ``PHASE2_WORKERS``
(the eight new vote-casting methods) and ``ALL_METHOD_WORKERS`` (all eleven
vote-casting spot methods). Blind trade never votes (CF-10), so it is exported
as a function only and is not part of either catalogue.
"""

from .base import build_vote, condition, info_evidence, require_readable
from .blind_trade import evaluate as blind_trade
from .consolidation import evaluate as consolidation
from .fut_hidden_bearish import evaluate as fut_hidden_bearish
from .fut_insider_trend import evaluate as fut_insider_trend
from .fut_rsi_extremes import evaluate as fut_rsi_extremes
from .fut_vi_ema_cross import evaluate as fut_vi_ema_cross
from .engulfing import evaluate as engulfing
from .gains import evaluate as gains
from .hidden_bullish import evaluate as hidden_bullish
from .order_block_trades import evaluate as order_block_trades
from .price_action import evaluate as price_action
from .sentiment import evaluate as sentiment
from .support_rsi import evaluate as support_rsi
from .swing_fear_greed import evaluate as swing_fear_greed
from .swing_order_block import evaluate as swing_order_block
from .vi_smoothed_ha import evaluate as vi_smoothed_ha

# Phase 1 catalogue — unchanged.
WORKERS = {
    "method-hidden-bullish": hidden_bullish,
    "method-support-rsi": support_rsi,
    "method-engulfing-candle": engulfing,
}

# Phase 2 vote-casting methods. Consolidation and order-block-trades return
# None unless their named PROPOSED flag is enabled (default disabled).
PHASE2_WORKERS = {
    "method-price-action": price_action,
    "method-vi-smoothed-ha": vi_smoothed_ha,
    "method-sentiment": sentiment,
    "method-gains": gains,
    "method-consolidation": consolidation,
    "method-order-block-trades": order_block_trades,
    "method-swing-fear-greed": swing_fear_greed,
    "method-swing-order-block": swing_order_block,
}

ALL_METHOD_WORKERS = {**WORKERS, **PHASE2_WORKERS}

# Phase 5 futures catalogue, registered separately from the spot methods so the
# Phase 1/2 spot contract stays unchanged (CF-05, CF-09).
FUTURES_WORKERS = {
    "method-fut-insider-trend-bearish": fut_insider_trend,
    "method-fut-hidden-bearish": fut_hidden_bearish,
    "method-fut-rsi-extremes": fut_rsi_extremes,
    "method-fut-vi-ema-cross": fut_vi_ema_cross,
}
BLIND_TRADE_WORKER = "method-blind-trade"

__all__ = [
    "WORKERS", "PHASE2_WORKERS", "ALL_METHOD_WORKERS", "FUTURES_WORKERS", "BLIND_TRADE_WORKER",
    "build_vote", "condition", "info_evidence", "require_readable",
    "hidden_bullish", "support_rsi", "engulfing", "price_action", "vi_smoothed_ha",
    "sentiment", "gains", "consolidation", "order_block_trades", "swing_fear_greed",
    "swing_order_block", "blind_trade",
    "fut_insider_trend", "fut_hidden_bearish", "fut_rsi_extremes", "fut_vi_ema_cross",
]
