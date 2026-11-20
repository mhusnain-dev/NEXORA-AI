"""Phase 3 single-config contract: sourced, flagged values, no inline numbers."""

from __future__ import annotations

from pathlib import Path

import pytest

from nexora.config import load_config
from nexora.schemas import SCHEMA_NAMES


@pytest.fixture
def config():
    return load_config()


def test_config_version_and_phase3_parameters(config):
    assert config.version == "phase-3-delivery-and-loss-guard-1"
    assert config.require("level3_popup_sound") is True
    assert config.status("level3_popup_sound") == "APPROVED"
    assert config.require("dca_check_4h_points") == 7
    assert config.require("dca_check_1d_points") == 6
    assert config.require("loss_guard_watch_pct") == 1
    assert config.require("loss_guard_dca_pct") == 3
    assert config.require("loss_guard_weighted_average_display") == "disabled"
    assert config.status("loss_guard_weighted_average_display") == "PROPOSED"


def test_numeric_rules_used_by_phase3_are_approved(config):
    assert config.require("telegram_send_retries") == 1
    assert config.rule_id("telegram_send_retries") == "NR-27"
    assert config.require("watch_arrival_pct") == 0.2
    assert config.rule_id("watch_arrival_pct") == "NR-22"
    assert config.require("cooldown_hours") == 24
    assert config.rule_id("cooldown_hours") == "NR-24"
    assert config.require("news_level2_timeout_hours") == 6
    assert config.rule_id("news_level2_timeout_hours") == "NR-26"
    assert config.require("news_interval_minutes") == 5
    assert config.require("manual_pause") is False


def test_secret_names_are_names_only(config):
    names = set(config.require("secret_env_names"))
    assert {
        "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHANNEL_ID", "DISCORD_WEBHOOK_URL",
        "DASHBOARD_ADMIN_USER", "DASHBOARD_ADMIN_PASSWORD_HASH", "SESSION_STATE_DIR",
    } <= names
    text = Path("src/nexora/config/defaults.yaml").read_text(encoding="utf-8")
    for marker in ("bot-fake-token", "webhook-value", "password-value"):
        assert marker not in text


def test_decision_log_still_has_no_schema(config):
    assert "decision_log" not in SCHEMA_NAMES
    assert not Path("schemas/decision_log.schema.json").exists()
