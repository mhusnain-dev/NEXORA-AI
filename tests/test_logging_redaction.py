"""AT-30: no log output contains an API key, cookie or token."""

from __future__ import annotations

import io
import logging

from nexora.config import load_config
from nexora.logging_config import SecretRedactingFilter


def _capture(monkeypatch, secret_name: str, secret_value: str) -> tuple[logging.Logger, io.StringIO]:
    monkeypatch.setenv(secret_name, secret_value)
    logger = logging.getLogger(f"nexora.test.{secret_name}")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    redactor = SecretRedactingFilter(load_config().get("secret_env_names"))
    logger.addFilter(redactor)
    handler.addFilter(redactor)
    logger.addHandler(handler)
    logger.propagate = False
    return logger, stream


def test_key_is_masked_in_message_and_args(monkeypatch):
    secret = "nvidia-fake-key-abcdef"
    logger, stream = _capture(monkeypatch, "NVIDIA_API_KEY", secret)
    logger.info("using %s", secret)
    logger.info("payload %s", {"Authorization": secret})
    output = stream.getvalue()
    assert secret not in output
    assert output.count("***REDACTED***") >= 2


def test_token_and_webhook_values_are_masked(monkeypatch):
    bot_token = "bot-fake-token-123"
    webhook = "https://discord.example/fake-webhook"
    logger, stream = _capture(monkeypatch, "TELEGRAM_BOT_TOKEN", bot_token)
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", webhook)
    logger.info("telegram=%s discord=%s", bot_token, webhook)
    output = stream.getvalue()
    assert bot_token not in output
    assert webhook not in output
    assert "***REDACTED***" in output
