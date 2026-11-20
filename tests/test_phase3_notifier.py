"""Phase 3 notifier — recorded-fixture tests only (no live send, no secret).

Covers NW-04, NW-05, NW-06, NW-07, BT-05, SY-07, CF-10, NR-27 and
AT-30, AT-43, AT-44. All payloads below are fixed recorded examples.
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import asdict
from datetime import datetime, timezone

import pytest

from nexora.browser import SessionProblem
from nexora.config import load_config
from nexora.delivery.events import (
    BLIND_TRADE_STEP,
    DCA_RESULT,
    NEWS_ALERT,
    NEW_SIGNAL,
    SESSION_EXPIRED,
    SYSTEM_ERROR,
    WITHDRAWN_SIGNAL,
    EventBus,
)
from nexora.notifier import (
    FALLBACK_REASON,
    KNOWN_KINDS,
    InvalidCandleCloseError,
    Notifier,
    build,
)
from nexora.workers.blind_trade import evaluate as blind_trade

CLOSE = "2026-11-20T00:30:00+00:00"
OFF_CLOSE = "2026-11-20T00:07:00+00:00"


def _now() -> datetime:
    return datetime(2026, 11, 20, 0, 30, tzinfo=timezone.utc)


class RecordingTransport:
    """Injected sender with recorded outcomes; no network, no secret."""

    def __init__(self, outcomes: list[bool] | None = None) -> None:
        self._outcomes = list(outcomes) if outcomes is not None else None
        self.sent: list[str] = []

    def send(self, text: str) -> bool:
        self.sent.append(text)
        if self._outcomes:
            return bool(self._outcomes.pop(0))
        return True


class RaisingOnceTransport(RecordingTransport):
    """Fails once with a secret-looking exception message, then succeeds."""

    def __init__(self, marker: str) -> None:
        super().__init__()
        self.marker = marker
        self.failures = 1

    def send(self, text: str) -> bool:
        self.sent.append(text)
        if self.failures:
            self.failures -= 1
            raise RuntimeError(f"transport failed with {self.marker}")
        return True


def _payloads() -> dict[str, dict]:
    return {
        NEW_SIGNAL: {
            "signal_id": "S-1", "pair": "BTCUSDT", "style": "scalp",
            "status": "confirmed", "disclaimer": "Recorded signal disclaimer.",
        },
        DCA_RESULT: {
            "signal_id": "S-1", "pair": "BTCUSDT", "decision": "buy now",
            "reason": "Recorded DCA result.",
        },
        NEWS_ALERT: {
            "alert_id": "NA-1", "level": 3, "headline": "Recorded headline",
            "url": "https://example.invalid/news/1",
            "reason": "System classification, not a statement of market fact.",
        },
        WITHDRAWN_SIGNAL: {
            "signal_id": "S-1", "reason": "Recorded withdrawal reason.",
        },
        SESSION_EXPIRED: {
            "problem": SessionProblem("tradingview", "recorded login wall"),
        },
        SYSTEM_ERROR: {"detail": "Recorded system problem."},
        BLIND_TRADE_STEP: {
            "pair": "BTCUSDT", "step": 3, "lot": 3, "action": "buy",
            "price": 90.0, "data_time": CLOSE, "reason": "Recorded step touch.",
        },
    }


def _make(config, bus, telegram=None, discord=None) -> Notifier:
    return Notifier(
        config,
        telegram if telegram is not None else RecordingTransport(),
        bus,
        discord=discord,
        now=_now,
    )


def _fresh_bus() -> EventBus:
    return EventBus(now=_now)


def _rule_id_shape(identifier: str) -> bool:
    return re.fullmatch(r"(NW|BT|SY|CF|NR)-\d+", identifier) is not None


# --- message bodies ---------------------------------------------------------

def test_all_seven_kinds_build_plain_english_messages(config):
    payloads = _payloads()
    records = {kind: build(kind, payloads[kind], config) for kind in KNOWN_KINDS}
    assert set(records) == set(KNOWN_KINDS)
    assert len(KNOWN_KINDS) == 7
    for kind, record in records.items():
        assert record["kind"] == kind
        assert isinstance(record["text"], str) and record["text"]
        assert record["rule_ids"]
        assert all(_rule_id_shape(rule) for rule in record["rule_ids"])
        assert all(_rule_id_shape(rule) for rule in record["numeric_rule_ids"])


def test_at31_new_signal_carries_payload_disclaimer_verbatim(config):
    record = build(NEW_SIGNAL, {"disclaimer": "Custom recorded disclaimer."}, config)
    assert "Custom recorded disclaimer." in record["text"]
    assert record["disclaimer"] == "Custom recorded disclaimer."
    assert "SY-07" in record["rule_ids"]


def test_new_signal_uses_config_disclaimer_when_payload_has_none(config):
    disclaimer = config.require("signal_disclaimer")
    record = build(NEW_SIGNAL, {"pair": "BTCUSDT"}, config)
    assert disclaimer in record["text"]
    assert record["disclaimer"] == disclaimer


def test_nw04_news_alert_is_a_caution_note_with_headline_and_link(config):
    record = build(NEWS_ALERT, _payloads()[NEWS_ALERT], config)
    assert "caution note" in record["text"].lower()
    assert "not a statement of market fact" in record["text"].lower()
    assert "Recorded headline" in record["text"]
    assert "https://example.invalid/news/1" in record["text"]
    assert "NW-06" in record["rule_ids"]
    assert record["popup_with_sound"] == config.require("level3_popup_sound")

    level1 = dict(_payloads()[NEWS_ALERT], level=1)
    weaker = build(NEWS_ALERT, level1, config)
    assert "NW-06" not in weaker["rule_ids"]
    assert "popup_with_sound" not in weaker


def test_nw05_session_expired_uses_session_problem_status(config):
    problem = SessionProblem("tradingview", "recorded login wall")
    status = problem.as_status()
    record = build(SESSION_EXPIRED, {"problem": problem}, config)
    for value in status.values():
        assert value in record["text"]
    assert record["site"] == status["site"]
    assert record["reason"] == status["reason"]
    assert record["action"] == status["action"]
    assert "NW-05" in record["rule_ids"]


def test_bt05_step_message_has_step_lot_price_time_reason_and_no_vote(config):
    record = build(BLIND_TRADE_STEP, _payloads()[BLIND_TRADE_STEP], config)
    for fragment in ("step 3", "lot 3", "90.0", CLOSE, "Recorded step touch.", "not a vote"):
        assert fragment in record["text"]
    expected_fields = {"step": 3, "lot": 3, "price": 90.0, "data_time": CLOSE}
    assert all(record.get(key) == value for key, value in expected_fields.items())
    assert "BT-05" in record["rule_ids"]
    assert "CF-10" in record["rule_ids"]
    assert "votes" not in record

    with pytest.raises(InvalidCandleCloseError):
        build(BLIND_TRADE_STEP, dict(_payloads()[BLIND_TRADE_STEP], data_time=OFF_CLOSE), config)
    with pytest.raises(InvalidCandleCloseError):
        build(BLIND_TRADE_STEP, dict(_payloads()[BLIND_TRADE_STEP], data_time="not-a-time"), config)


# --- delivery ---------------------------------------------------------------

@pytest.mark.parametrize("kind", sorted(KNOWN_KINDS))
def test_every_kind_reaches_app_and_telegram(config, kind):
    bus = _fresh_bus()
    telegram = RecordingTransport()
    result = _make(config, bus, telegram).send(kind, _payloads()[kind])
    assert result["delivered"] is True
    assert result["status"] == "delivered"
    assert [item["channel"] for item in result["delivery_results"]] == ["app", "telegram"]
    assert all(item["status"] == "success" for item in result["delivery_results"])
    assert telegram.sent == [result["text"]]
    assert len(bus.of_kind(kind)) == 1
    assert bus.of_kind(kind)[0].payload["event_id"] == result["event_id"]
    # A system_error message is itself one such event; no other kind adds one.
    expected_errors = 1 if kind == SYSTEM_ERROR else 0
    assert len(bus.of_kind(SYSTEM_ERROR)) == expected_errors


def test_app_and_telegram_both_required_for_success(config):
    bus = _fresh_bus()
    telegram = RecordingTransport()
    result = _make(config, bus, telegram).send(NEW_SIGNAL, _payloads()[NEW_SIGNAL])
    assert result["delivered"] is True
    assert result["delivery_results"][0]["channel"] == "app"
    assert result["delivery_results"][0]["attempts"] == 1
    assert result["delivery_results"][1]["attempts"] == 1


def test_nr27_at44_telegram_retries_exactly_once_then_succeeds(config):
    assert config.require("telegram_send_retries") == 1
    bus = _fresh_bus()
    telegram = RecordingTransport([False, True])
    discord = RecordingTransport()
    result = _make(config, bus, telegram, discord).send(NEW_SIGNAL, _payloads()[NEW_SIGNAL])
    assert len(telegram.sent) == 2
    assert result["delivery_results"][1]["attempts"] == 2
    assert result["status"] == "delivered"
    assert result["delivered"] is True
    assert discord.sent == []
    assert "fallback_reason" not in result


def test_retry_after_a_raising_transport_does_not_log_exception_text(config, caplog):
    bus = _fresh_bus()
    marker = "SECRET-TRANSPORT-MARKER"
    telegram = RaisingOnceTransport(marker)
    with caplog.at_level(logging.DEBUG):
        result = _make(config, bus, telegram).send(NEW_SIGNAL, _payloads()[NEW_SIGNAL])
    assert len(telegram.sent) == 2
    assert result["status"] == "delivered"
    assert marker not in caplog.text


def test_nw07_at44_discord_fallback_has_plain_english_note(config):
    bus = _fresh_bus()
    telegram = RecordingTransport([False, False])
    discord = RecordingTransport([True])
    result = _make(config, bus, telegram, discord).send(NEW_SIGNAL, _payloads()[NEW_SIGNAL])
    assert result["status"] == "fallback"
    assert result["delivered"] is False
    assert result["fallback_reason"] == FALLBACK_REASON
    assert "NW-07" in result["rule_ids"]
    assert len(telegram.sent) == 2
    assert len(discord.sent) == 1
    assert "Telegram delivery failed" in discord.sent[0]
    assert result["text"] in discord.sent[0]
    assert result["delivery_results"][-1]["channel"] == "discord"
    assert result["delivery_results"][-1]["attempts"] == 1
    assert result["delivery_results"][-1]["fallback_reason"] == FALLBACK_REASON
    assert bus.of_kind(SYSTEM_ERROR) == ()


def test_nw07_both_channels_fail_publishes_system_error(config):
    bus = _fresh_bus()
    telegram = RecordingTransport([False, False])
    discord = RecordingTransport([False])
    result = _make(config, bus, telegram, discord).send(NEWS_ALERT, _payloads()[NEWS_ALERT])
    assert result["status"] == "failed"
    assert result["delivered"] is False
    errors = bus.of_kind(SYSTEM_ERROR)
    assert len(errors) == 1
    assert "Discord fallback also failed" in errors[0].payload["detail"]
    assert "NW-07" in errors[0].payload["rule_ids"]


def test_nw07_no_discord_transport_reports_failure_not_silence(config):
    bus = _fresh_bus()
    telegram = RecordingTransport([False, False])
    result = _make(config, bus, telegram, discord=None).send(NEW_SIGNAL, _payloads()[NEW_SIGNAL])
    assert result["status"] == "failed"
    assert [item["channel"] for item in result["delivery_results"]] == ["app", "telegram"]
    errors = bus.of_kind(SYSTEM_ERROR)
    assert len(errors) == 1
    assert "no Discord fallback is configured" in errors[0].payload["detail"]


def test_unknown_kind_is_rejected_with_a_logged_system_error(config, caplog):
    bus = _fresh_bus()
    telegram = RecordingTransport()
    with caplog.at_level(logging.DEBUG):
        result = _make(config, bus, telegram).send("made_up_kind", {"detail": "ignored"})
    assert result["status"] == "rejected"
    assert result["kind"] == "unknown"
    assert "delivery_results" in result and result["delivery_results"] == []
    assert telegram.sent == []
    assert len(bus.of_kind(SYSTEM_ERROR)) == 1
    assert "unknown alert type" in bus.of_kind(SYSTEM_ERROR)[0].payload["detail"].lower()
    assert "unknown alert type" in caplog.text.lower()


# --- BT-05 cadence ----------------------------------------------------------

def test_at43_one_alert_per_touched_step_at_a_15_minute_close(config):
    ladder_config = config.overlay({
        "blind_trade_steps": {"BTCUSDT": [100.0, 95.0, 90.0, 85.0, 80.0]}
    })
    bus = _fresh_bus()
    telegram = RecordingTransport()
    notifier = _make(ladder_config, bus, telegram)
    task = {"pair": "BTCUSDT"}

    step3 = blind_trade(task, {"data_time": CLOSE, "price": 90.0, "previous_price": 95.0},
                        ladder_config)
    assert step3["votes"] == 0 and len(step3["alerts"]) == 1
    first = notifier.send(BLIND_TRADE_STEP, step3["alerts"][0])
    assert "step 3" in first["text"]
    assert CLOSE in first["text"]
    assert len(telegram.sent) == 1

    step4 = blind_trade(task, {"data_time": CLOSE, "price": 85.0, "previous_price": 90.0},
                        ladder_config)
    assert len(step4["alerts"]) == 1
    second = notifier.send(BLIND_TRADE_STEP, step4["alerts"][0])
    assert "step 4" in second["text"]
    assert len(telegram.sent) == 2
    assert len(bus.of_kind(BLIND_TRADE_STEP)) == 2


def test_at43_unclosed_touch_produces_no_alert_and_off_boundary_is_refused(config):
    ladder_config = config.overlay({
        "blind_trade_steps": {"BTCUSDT": [100.0, 95.0, 90.0, 85.0, 80.0]}
    })
    bus = _fresh_bus()
    telegram = RecordingTransport()
    notifier = _make(ladder_config, bus, telegram)

    unclosed = blind_trade(
        {"pair": "BTCUSDT"},
        {"data_time": OFF_CLOSE, "price": 90.0, "previous_price": 95.0},
        ladder_config,
    )
    assert unclosed["alerts"] == []
    assert [alert["reason"] for alert in unclosed["alerts"]] == []

    fabricated = dict(_payloads()[BLIND_TRADE_STEP], data_time=OFF_CLOSE)
    result = notifier.send(BLIND_TRADE_STEP, fabricated)
    assert result["status"] == "rejected"
    assert "15-minute UTC candle close" in result["reason"]
    assert telegram.sent == []
    assert bus.of_kind(BLIND_TRADE_STEP) == ()


def test_bt05_duplicate_step_at_same_close_is_skipped(config):
    bus = _fresh_bus()
    telegram = RecordingTransport()
    notifier = _make(config, bus, telegram)
    payload = _payloads()[BLIND_TRADE_STEP]
    first = notifier.send(BLIND_TRADE_STEP, payload)
    repeat = notifier.send(BLIND_TRADE_STEP, dict(payload))
    assert first["status"] == "delivered"
    assert repeat["status"] == "duplicate_skipped"
    assert len(telegram.sent) == 1
    assert len(bus.of_kind(BLIND_TRADE_STEP)) == 1


# --- AT-30 secrets ----------------------------------------------------------

def test_at30_no_secret_value_in_text_records_events_or_logs(config, monkeypatch, caplog):
    secrets = {
        "TELEGRAM_BOT_TOKEN": "SECRET-BOT-TOKEN-VALUE",
        "TELEGRAM_CHANNEL_ID": "SECRET-CHANNEL-VALUE",
        "DISCORD_WEBHOOK_URL": "https://secret.invalid/hook/SECRET-WEBHOOK-VALUE",
    }
    for name in config.require("secret_env_names"):
        monkeypatch.delenv(name, raising=False)
    for name, value in secrets.items():
        monkeypatch.setenv(name, value)

    bus = _fresh_bus()
    telegram = RecordingTransport()
    notifier = _make(config, bus, telegram)
    with caplog.at_level(logging.DEBUG):
        clean = notifier.send(NEW_SIGNAL, _payloads()[NEW_SIGNAL])
        unsafe = notifier.send(SYSTEM_ERROR, {
            "detail": "Leaked SECRET-BOT-TOKEN-VALUE in a recorded payload."
        })

    assert clean["status"] == "delivered"
    assert unsafe["status"] == "rejected"
    assert telegram.sent == [clean["text"]]
    assert len(bus.of_kind(NEW_SIGNAL)) == 1
    assert len(bus.of_kind(SYSTEM_ERROR)) == 1
    assert bus.of_kind(SYSTEM_ERROR)[0].payload["detail"] != "Leaked SECRET-BOT-TOKEN-VALUE in a recorded payload."

    blob = json.dumps({
        "results": [clean, unsafe],
        "events": [asdict(event) for event in bus.all()],
        "sent": telegram.sent,
        "logs": caplog.text,
    }, sort_keys=True, default=str)
    for value in secrets.values():
        assert value not in blob
