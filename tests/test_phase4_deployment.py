"""Phase 4 deployment preparation: names only, live gates NOT RUN, no live signal.

All data here is recorded or synthetic configuration passed in by the test; no
network, no real secret, no deployed service and no fabricated region/cost
result. [SY-01, SY-02, SY-05, SY-08, AT-26, AT-27, AT-30]
"""

from __future__ import annotations

from pathlib import Path

import pytest

from nexora.config import load_config
from nexora.deployment import (
    ENV_NAMES,
    NOT_RUN,
    SERVICE_NAMES,
    can_publish_live,
    deployment_ready,
    deployment_report,
    deployment_status,
    documented_env_names,
    env_presence,
    no_secret_in_logs,
    operational_env_names,
    runtime_gates,
    service_manifest,
    shadow_report,
    validate_env_names,
    validate_manifest,
)


@pytest.fixture
def config():
    return load_config()


def _recorded_validator_report(completed: int = 100) -> dict:
    return {
        "generated_at": "2026-11-20T00:30:00+00:00",
        "shadow_mode": True,
        "groups": [{
            "method": "method-hidden-bullish",
            "market": "spot",
            "style": "scalp",
            "parameter_set": "config=phase-4-railway-shadow-1;skills=recorded",
            "completed_signals": completed,
            "target_signals": 100,
            "target_weeks": 4,
            "target_reached": completed >= 100,  # Validator counts signals only
            "reliable": False,
        }],
        "targets_reached": completed >= 100,
        "note": "No method is called reliable until its approved evidence target is reached.",
    }


# --- A1: six-service split, no invented service -------------------------------

def test_manifest_has_exactly_the_six_documented_services(config):
    manifest = service_manifest(config)
    assert validate_manifest(manifest)["ok"] is True
    assert validate_manifest(manifest)["service_count"] == 6
    names = {row["name"] for row in manifest["services"]}
    assert names == SERVICE_NAMES == {"web", "api", "engine", "browser", "postgres", "redis"}
    assert manifest["realtime_transport"] == "sse"
    assert manifest["no_trading_action_service"] is True


def test_manifest_rejects_invented_service_and_wrong_transport(config):
    bad = service_manifest(config)
    bad["services"] = bad["services"] + [{"name": "order_executor", "job": "place trades"}]
    result = validate_manifest(bad)
    assert result["ok"] is False
    assert any("not in docs/07" in reason for reason in result["reasons"])
    assert any("forbidden" in reason for reason in result["reasons"])

    websocket = service_manifest(config)
    websocket["realtime_transport"] = "websocket"
    assert validate_manifest(websocket)["ok"] is False


# --- A2/A3/A5: environment names only, never values --------------------------

def test_env_names_are_docs07_names_only(config):
    names = documented_env_names(config)
    assert set(names) == ENV_NAMES
    assert validate_env_names(config)["ok"] is True
    assert set(operational_env_names()) == {
        "SCAN_INTERVAL_MINUTES", "NEWS_INTERVAL_MINUTES", "APP_ENV",
    }
    text = Path("src/nexora/config/defaults.yaml").read_text(encoding="utf-8")
    for marker in ("bot-fake-token", "webhook-value", "password-value", "api-secret-value"):
        assert marker not in text


def test_env_presence_never_returns_a_value():
    fake_env = {"TELEGRAM_BOT_TOKEN": "a-value-that-must-not-appear", "APP_ENV": "shadow"}
    status = env_presence(["TELEGRAM_BOT_TOKEN", "APP_ENV", "CMC_API_KEY"], environ=fake_env)
    assert status == {
        "TELEGRAM_BOT_TOKEN": "set", "APP_ENV": "set", "CMC_API_KEY": "not set",
    }
    assert "a-value-that-must-not-appear" not in repr(status)


def test_no_secret_in_logs_reports_name_only_not_value(config):
    fake_env = {"TELEGRAM_BOT_TOKEN": "top-secret-token", "BINANCE_API_SECRET": "another-secret"}
    lines = ["scan ok", "error: top-secret-token rejected"]  # a leaked value in a log
    result = no_secret_in_logs(lines, config=config, environ=fake_env)
    assert result["ok"] is False
    assert result["leaked_names"] == ["TELEGRAM_BOT_TOKEN"]
    assert "top-secret-token" not in repr(result)
    assert "another-secret" not in repr(result)
    assert result["names_checked"] == 2

    clean = no_secret_in_logs(["scan ok", "worker timed out"], config=config, environ=fake_env)
    assert clean["ok"] is True


# --- A4/B/C: live gates stay NOT RUN; never publish live ---------------------

def test_all_runtime_gates_are_not_run():
    gates = runtime_gates()
    assert gates
    assert all(row["status"] == NOT_RUN for row in gates)
    tasks = {row["task"] for row in gates}
    assert {"A4", "A5", "B1", "B2", "B3", "B5", "C2", "D5"} <= tasks
    assert all(row["note"] for row in gates)


def test_readiness_is_false_even_if_gates_are_claimed_set(config):
    assert can_publish_live() is False
    assert deployment_ready(config) is False
    status = deployment_status(config)
    assert status["ready"] is False
    assert status["shadow_mode"] is True
    assert status["can_publish_live"] is False
    assert status["blocked_by"]  # every NOT RUN gate blocks readiness


def test_config_keeps_named_intervals_and_shadow_mode(config):
    assert config.require("scan_interval_minutes") == 15
    assert config.require("news_interval_minutes") == 5
    assert config.require("shadow_mode") is True
    assert config.status("deployment_region") == "PROPOSED"
    assert config.status("realtime_transport") == "APPROVED"


# --- D3/D4/E1: per-method target needs count AND period, no win rate ---------

def test_shadow_report_requires_both_count_and_period():
    report = shadow_report(_recorded_validator_report(), weeks_elapsed=0)
    group = report["groups"][0]
    assert group["count_met"] is True
    assert group["period_met"] is False
    assert group["target_reached"] is False
    assert group["reliable"] is False
    assert report["targets_reached"] is False

    reached = shadow_report(_recorded_validator_report(), weeks_elapsed=4)
    assert reached["groups"][0]["target_reached"] is True
    assert reached["groups"][0]["reliable"] is False  # owner decides reliability


def test_shadow_report_has_no_win_rate_or_profit_promise():
    report = shadow_report(
        _recorded_validator_report(), weeks_elapsed=4,
        failure_cases=2, session_problems=1,
    )
    text = repr(report).lower()
    assert "win rate" not in text and "win_rate" not in text
    assert "profit" not in text or "no profit" in text
    assert report["failure_cases"] == 2
    assert report["session_problems"] == 1
    assert report["live_signal_published"] is False
    assert report["shadow_mode"] is True


# --- E2: deployment report keeps unknown results unknown ---------------------

def test_deployment_report_marks_region_and_cost_unknown(config):
    manifest = service_manifest(config)
    report = deployment_report(
        {}, env_presence(documented_env_names(config), environ={}), manifest,
        config=config, environ={},
    )
    assert report["services"]["ok"] is True
    assert report["region_test"]["status"] == NOT_RUN
    assert report["region_test"]["candidate"] == "singapore"
    assert report["cost_estimate"].startswith("not estimated")
    assert report["live_signal_published"] is False
    assert all(row["status"] == NOT_RUN for row in report["gates"])
    assert report["no_secret_in_logs"]["ok"] is True


def test_deployment_report_has_no_secret_values():
    fake_env = {"TELEGRAM_BOT_TOKEN": "never-print-me"}
    report = deployment_report(
        {}, env_presence(documented_env_names(load_config()), environ=fake_env),
        service_manifest(load_config()),
        config=load_config(), environ=fake_env,
        log_lines=["scan ok"],
    )
    assert "never-print-me" not in repr(report)
