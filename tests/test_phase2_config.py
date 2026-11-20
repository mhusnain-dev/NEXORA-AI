"""Phase 2 single-config contract: named parameters, defaults and OPEN values."""

from __future__ import annotations

import pytest

from nexora.config import ConfigError, load_config


def test_config_version_and_four_proposed_flags_default_disabled():
    config = load_config()
    assert config.version == "phase-3-delivery-and-loss-guard-1"
    for key in (
        "methods.scalp.support_rsi.enabled",
        "methods.scalp.engulfing.enabled",
        "methods.scalp.consolidation.enabled",
        "methods.scalp.order_block_trades.enabled",
    ):
        assert config.get(key) == "disabled"
        assert config.status(key) == "PROPOSED"


def test_phase2_named_parameters_keep_documented_defaults():
    config = load_config()
    assert config.get("vi_transparent_body_ratio") == 0.10
    assert config.status("vi_transparent_body_ratio") == "PROPOSED"
    assert config.get("gains_price_action_timeframe") == "1h"
    assert config.status("gains_price_action_timeframe") == "PROPOSED"
    assert config.get("futures_bullish_long") is True
    assert config.get("insider_trend_candles") == 18
    assert config.get("blind_trade_lot_count") == 5
    assert config.get("blind_trade_lot_usd") == 200
    assert config.get("fear_greed_levels")["fear_max"] == 49


def test_no_owner_price_steps_are_invented():
    config = load_config()
    assert config.get("blind_trade_steps") == {}
    assert config.get("method.engulfing.uptrend_timeframe") is None
    assert config.get("gains_monitoring_tag_source") is None
    assert config.get("gains_delisting_source") is None
    assert config.get("method.hidden_bullish.e3_1d_rsi_band") is None


def test_open_values_still_fail_closed_and_overlay_only_accepts_named_keys():
    config = load_config()
    with pytest.raises(ConfigError):
        config.require("gains_monitoring_tag_source")
    with pytest.raises(KeyError):
        config.overlay({"invented_parameter": 1})
    enabled = config.overlay({"methods.scalp.consolidation.enabled": "enabled"})
    assert enabled.get("methods.scalp.consolidation.enabled") == "enabled"
    assert config.get("methods.scalp.consolidation.enabled") == "disabled"


def test_secret_names_are_names_only():
    names = load_config().require("secret_env_names")
    assert "DISCORD_WEBHOOK_URL" in names
    assert all(isinstance(name, str) and "=" not in name for name in names)
