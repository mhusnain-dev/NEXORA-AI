"""Phase 0 task A2: the single config file matches docs/04; no number inline."""

from __future__ import annotations

import re
from pathlib import Path

from nexora.config import load_config

ROOT = Path(__file__).resolve().parents[1]


def test_every_numeric_rule_from_docs_04_is_in_the_single_config():
    text = (ROOT / "docs" / "04_numeric_rules_draft.md").read_text(encoding="utf-8")
    defined = set(re.findall(r"\bNR-\d{2}\b", text))
    config = load_config()
    assert set(config.rule_ids) == defined


def test_every_rule_has_status_and_source():
    document = load_config()._document
    for rule_id, entry in document["numeric_rules"].items():
        assert entry.get("status"), f"{rule_id} has no status"
        assert entry.get("source"), f"{rule_id} has no source"
    for name, entry in document["parameters"].items():
        assert entry.get("status"), f"{name} has no status"
        assert entry.get("source"), f"{name} has no source"


def test_status_labels_are_from_the_allowed_set():
    allowed = {"COURSE", "APPROVED", "PROPOSED", "OPEN"}
    document = load_config()._document
    for rule_id, entry in document["numeric_rules"].items():
        assert entry.get("status") in allowed, f"{rule_id} has invalid status"
    for name, entry in document["parameters"].items():
        assert entry.get("status") in allowed, f"{name} has invalid status"


def test_proposed_values_are_parameters_not_approved_rules():
    config = load_config()
    rule_values = config._document["numeric_rules"]["NR-15"]["values"]
    assert "bearish_rsi_low" not in rule_values
    assert "bearish_rsi_high" not in rule_values
    assert config.get("nr15_bearish_rsi_low") == 60
    assert config.get("nr15_bearish_rsi_high") == 75
    assert config.status("nr15_bearish_rsi_low") == "PROPOSED"


def test_removed_and_owner_values_are_honoured():
    config = load_config()
    assert config.get("stop_max_pct") is None          # NR-23 removed under Q-17 part 2
    assert config.get("telegram_send_retries") == 1    # NR-27, owner Q-35
    assert config.get("candle_close_minutes_utc") == [0, 15, 30, 45]
    assert config.get("selftest_interval_hours") == 24
    assert config.get("scan_interval_minutes") == 15
    assert config.get("news_interval_minutes") == 5
    assert config.get("browser_page_loads_per_minute") == 6
    assert config.get("browser_throttle_window_seconds") == 60


def test_unreviewed_addresses_fail_closed():
    config = load_config()
    for key in ("binance_spot_rest_base_url", "cmc_api_base_url", "cmc_listings_path",
                "gains_monitoring_tag_source", "futures_liquidation_source"):
        assert config.get(key) is None
        try:
            config.require(key)
        except Exception as exc:
            assert "do not guess" in str(exc)
        else:
            raise AssertionError(f"{key} must not be usable until discovered")


def test_config_is_the_only_source_of_defaults():
    """Source modules must not carry trading numbers as literals."""
    for path in (ROOT / "src" / "nexora").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "30" not in re.findall(r"rate_limit[^\n]*?(\d+)", text, re.I), path
        assert "telegram_send_retries = 1" not in text, path
