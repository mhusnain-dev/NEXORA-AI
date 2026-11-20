"""AT-29, AT-30, SY-10, OI-18: model self-test is fail-closed and measured."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from nexora.selftest import InMemoryResultSink, ModelSelfTest

NOW = datetime(2026, 11, 18, 0, 30, tzinfo=timezone.utc)


class FakeClient:
    """Recorded capability outcomes. No live API call, no key material."""

    def __init__(self, capabilities: dict[str, tuple[bool, bool, bool]],
                 headers: dict[str, str] | None = None) -> None:
        self.capabilities = capabilities
        self.response_headers = headers or {}
        self.response_body: dict[str, object] = {}

    def list_models(self):
        return [{"id": name} for name in self.capabilities]

    def chat(self, model, prompt):
        ok = self.capabilities[model][0]
        return ok, "" if ok else "chat test failed"

    def tool_call(self, model, schema):
        ok = self.capabilities[model][1]
        return ok, "" if ok else "tool test failed"

    def vision(self, model, fixture):
        ok = self.capabilities[model][2]
        return ok, "" if ok else "vision test failed"


def _run(config, client, monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "fake-nvidia-key-999")
    monkeypatch.setenv("NVIDIA_BASE_URL", "https://nvidia.example/v1")
    sink = InMemoryResultSink()
    selftest = ModelSelfTest(client, config, sink, now=lambda: NOW)
    return selftest.run(), sink


def test_capabilities_and_role_recommendations(config, monkeypatch):
    overlay = config.overlay({"rate_limit_header_names": ["X-RateLimit-Limit"]})
    client = FakeClient({"model-a": (True, True, False), "model-b": (True, True, True)},
                        headers={"X-RateLimit-Limit": "17"})
    record, sink = _run(overlay, client, monkeypatch)
    assert record.valid is True
    assert record.recommendations["chat"][0] == "model-a"
    assert record.recommendations["tool_calling"][0] == "model-a"
    assert record.recommendations["vision"][0] == "model-b"
    assert record.capabilities[0].vision is False
    assert len(sink.records) == 1


def test_vision_is_not_a_blocking_gate(config, monkeypatch):
    client = FakeClient({"m": (True, True, False)})
    record, _ = _run(config, client, monkeypatch)
    assert record.valid is True
    assert "vision" not in record.recommendations
    assert "Vision: not available" in record.status_text()


def test_no_model_or_all_failing_blocks_signal(config, monkeypatch):
    empty, _ = _run(config, FakeClient({}), monkeypatch)
    assert empty.no_valid_model is True
    assert empty.recommendations == {}
    failing, _ = _run(config, FakeClient({"bad": (False, False, False)}), monkeypatch)
    assert failing.no_valid_model is True


def test_measured_rate_limit_is_stored_not_substituted(config, monkeypatch):
    overlay = config.overlay({"rate_limit_header_names": ["X-RateLimit-Limit"]})
    client = FakeClient({"m": (True, True, True)}, headers={"X-RateLimit-Limit": "17"})
    record, _ = _run(overlay, client, monkeypatch)
    assert record.measured_rate_limit.value == "17"
    assert record.measured_rate_limit.measured_at == NOW
    assert record.rate_limit_status == "measured"
    assert "30-40" not in str(record)


def test_missing_measurement_never_defaults_to_report(config, monkeypatch):
    record, _ = _run(config, FakeClient({"m": (True, True, True)}), monkeypatch)
    assert record.measured_rate_limit is None
    assert record.rate_limit_status == "not_available"


def test_no_key_in_record_or_status(config, monkeypatch):
    record, _ = _run(config, FakeClient({"m": (True, True, True)}), monkeypatch)
    assert record.base_url_host == "nvidia.example"
    assert "fake-nvidia-key-999" not in str(record)
    assert "fake-nvidia-key-999" not in record.status_text()
    assert "Signals are blocked" not in record.status_text()


def test_first_start_and_daily_schedule(config):
    selftest = ModelSelfTest(FakeClient({}), config, InMemoryResultSink(), now=lambda: NOW)
    assert selftest.should_run(None) is True
    assert selftest.should_run(NOW - timedelta(hours=23)) is False
    assert selftest.should_run(NOW - timedelta(hours=25)) is True
