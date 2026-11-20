"""Logging that never emits an API key, cookie or token (AT-30).

Secret *names* come from the single config file; the values are read from the
environment at log time so a rotated key is still masked. Nothing here writes a
secret to disk, and the filter never logs the value it removes.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Iterable, Mapping
from typing import Any

_REDACTED = "***REDACTED***"


def _secret_values(names: Iterable[str]) -> tuple[str, ...]:
    values: list[str] = []
    for name in names:
        value = os.environ.get(name)
        if value:
            values.append(value)
    # Longest first so a short value that is a prefix cannot leave a tail.
    return tuple(sorted(set(values), key=len, reverse=True))


def redact(text: str, secrets: Iterable[str]) -> str:
    result = text
    for secret in secrets:
        result = result.replace(secret, _REDACTED)
    return result


def _redact_value(value: Any, secrets: Iterable[str]) -> Any:
    if isinstance(value, str):
        return redact(value, secrets)
    if isinstance(value, Mapping):
        return {key: _redact_value(item, secrets) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(_redact_value(item, secrets) for item in value)
    return value


class SecretRedactingFilter(logging.Filter):
    """Mask environment-held secrets in every log record."""

    def __init__(self, secret_env_names: Iterable[str]) -> None:
        super().__init__()
        self._secret_env_names = tuple(secret_env_names)

    def filter(self, record: logging.LogRecord) -> bool:
        secrets = _secret_values(self._secret_env_names)
        if not secrets:
            return True
        record.msg = redact(str(record.msg), secrets)
        if record.args:
            if isinstance(record.args, Mapping):
                record.args = _redact_value(dict(record.args), secrets)
            else:
                record.args = tuple(_redact_value(arg, secrets) for arg in record.args)
        return True


def build_logger(name: str, secret_env_names: Iterable[str]) -> logging.Logger:
    """Create a logger with the redaction filter attached to it and its handler."""
    logger = logging.getLogger(name)
    logger.addFilter(SecretRedactingFilter(secret_env_names))
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.addFilter(SecretRedactingFilter(secret_env_names))
        logger.addHandler(handler)
    logger.propagate = False
    return logger
