"""LLM model self-test — SY-10, AT-29, AT-30 (Phase 0 tasks B4/B5).

Runs at first start and daily (interval from the single config file). Lists the
models the key can use, tests chat / tool calling / image input with fixed
fixtures, measures the real rate limit from configured headers or counters, and
recommends one model per role. No model passes -> no signal is released.

The API key is never printed, logged or stored; only the base URL *host* is
kept. The permanent result-record schema and storage location are OPEN in the
planning docs, so results are handed to an injected sink instead of being
written to a guessed location.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlsplit

from ..config import Config

@dataclass(frozen=True)
class CapabilityResult:
    model: str
    chat: bool
    tool_calling: bool
    vision: bool
    errors: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RateLimitMeasurement:
    value: str
    measured_at: datetime
    source_name: str


@dataclass(frozen=True)
class SelfTestRecord:
    run_at: datetime
    base_url_host: str | None
    available_models: tuple[str, ...]
    capabilities: tuple[CapabilityResult, ...]
    measured_rate_limit: RateLimitMeasurement | None
    rate_limit_status: str
    recommendations: dict[str, tuple[str, str]]
    config_version: str
    valid: bool

    @property
    def no_valid_model(self) -> bool:
        return not self.valid

    def status_text(self) -> str:
        """Plain-English status for Settings and health. No key material."""
        usable = sum(1 for item in self.capabilities if item.chat or item.tool_calling or item.vision)
        if self.no_valid_model:
            return "No usable model was found. Signals are blocked."
        vision = "available" if self.recommendations.get("vision") else "not available"
        return f"Last run: {self.run_at.isoformat()}. Usable models: {usable}. Vision: {vision}."


class ResultSink(Protocol):
    def save(self, record: SelfTestRecord) -> None: ...


class InMemoryResultSink:
    """Sink for tests and local runs; persistence location is an OPEN item."""

    def __init__(self) -> None:
        self.records: list[SelfTestRecord] = []

    def save(self, record: SelfTestRecord) -> None:
        self.records.append(record)


class ModelClient(Protocol):
    """OpenAI-style client. Implemented by the deployment layer, not here."""

    def list_models(self) -> list[dict[str, Any]]: ...
    def chat(self, model: str, prompt: str) -> tuple[bool, str]: ...
    def tool_call(self, model: str, schema: dict[str, Any]) -> tuple[bool, str]: ...
    def vision(self, model: str, fixture: dict[str, Any]) -> tuple[bool, str]: ...
    @property
    def response_headers(self) -> dict[str, str]: ...
    @property
    def response_body(self) -> dict[str, Any]: ...


class ModelSelfTest:
    """Coordinate the approved self-test mechanism without inventing values."""

    def __init__(self, client: ModelClient, config: Config, sink: ResultSink, now: Any = None) -> None:
        self._client = client
        self._config = config
        self._sink = sink
        self._now = now or (lambda: datetime.now(timezone.utc))

    def run(self) -> SelfTestRecord:
        run_at = self._normalise(self._now())
        models = [str(item["id"]) for item in self._client.list_models() if isinstance(item, dict) and item.get("id")]
        fixtures = self._fixtures()

        results: list[CapabilityResult] = []
        for model in models:
            errors: dict[str, str] = {}
            chat_ok, chat_error = self._client.chat(model, fixtures["chat_prompt"])
            if chat_error:
                errors["chat"] = chat_error
            tool_ok, tool_error = self._client.tool_call(model, fixtures["tool_schema"])
            if tool_error:
                errors["tool_calling"] = tool_error
            vision_ok, vision_error = self._client.vision(model, fixtures["image"])
            if vision_error:
                errors["vision"] = vision_error
            results.append(
                CapabilityResult(model=model, chat=chat_ok, tool_calling=tool_ok, vision=vision_ok, errors=errors)
            )

        recommendations: dict[str, tuple[str, str]] = {}
        for role, key in (("chat", "chat"), ("tool_calling", "tool_calling"), ("vision", "vision")):
            for result in results:
                if getattr(result, key):
                    recommendations[role] = (result.model, f"passed the {role} capability test")
                    break

        measurement, status = self._measure_rate_limit(run_at)
        record = SelfTestRecord(
            run_at=run_at,
            base_url_host=self._host_only(),
            available_models=tuple(models),
            capabilities=tuple(results),
            measured_rate_limit=measurement,
            rate_limit_status=status,
            recommendations=recommendations,
            config_version=self._config.version,
            # SKILL.md step 6 blocks only when NO model passes any capability.
            # Vision is conditional (step 8), so it must not be a gating rule.
            valid=bool(models) and any(
                result.chat or result.tool_calling or result.vision for result in results
            ),
        )
        self._sink.save(record)
        return record

    def should_run(self, last_run: datetime | None) -> bool:
        """True at first start or after the configured interval."""
        if last_run is None:
            return bool(self._config.require("selftest_run_at_first_start"))
        interval = float(self._config.require("selftest_interval_hours"))
        elapsed_hours = (self._normalise(self._now()) - self._normalise(last_run)).total_seconds() / 3600
        return elapsed_hours >= interval

    def _fixtures(self) -> dict[str, Any]:
        paths = {
            "chat_prompt": self._config.require("selftest_fixture_chat_prompt_path"),
            "tool_schema": self._config.require("selftest_fixture_tool_schema_path"),
            "image": self._config.require("selftest_fixture_image_path"),
        }
        loaded: dict[str, Any] = {}
        for name, raw_path in paths.items():
            path = Path(str(raw_path))
            if not path.is_file():
                raise FileNotFoundError(f"recorded self-test fixture is missing: {path}")
            text = path.read_text(encoding="utf-8")
            loaded[name] = text if name == "chat_prompt" else json.loads(text)
        return loaded

    def _measure_rate_limit(self, run_at: datetime) -> tuple[RateLimitMeasurement | None, str]:
        # An empty list means the official header/counter is not discovered yet.
        # No value is substituted for it (never the documented 30-40 report).
        for name in self._config.get("rate_limit_header_names", []):
            value = self._client.response_headers.get(str(name))
            if value:
                return RateLimitMeasurement(str(value), run_at, str(name)), "measured"
        for path in self._config.get("rate_limit_body_paths", []):
            value = self._resolve_path(self._client.response_body, str(path).split("."))
            if value is not None:
                return RateLimitMeasurement(str(value), run_at, str(path)), "measured"
        # Never substitute the documented 30-40 requests/minute report.
        return None, "not_available"

    @staticmethod
    def _resolve_path(document: Any, parts: list[str]) -> Any:
        current = document
        for part in parts:
            if not isinstance(current, dict) or part not in current:
                return None
            current = current[part]
        return current

    def _host_only(self) -> str | None:
        raw = os.environ.get("NVIDIA_BASE_URL")
        if not raw:
            return None
        return urlsplit(raw).hostname

    @staticmethod
    def _normalise(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
