"""Fail-closed data errors (SY-03)."""

from __future__ import annotations


class DataUnavailable(RuntimeError):
    """A read failed or returned nothing usable; no signal may be produced."""


class StaleData(DataUnavailable):
    """A cached value is older than the caller's allowed age."""


class NotConfigured(DataUnavailable):
    """A required source address or field is not recorded yet (OPEN item)."""


class InvalidPayload(DataUnavailable):
    """A payload does not match the documented provider shape."""


def require_source(config, key: str):
    """Read a source address/path, failing closed with the data-layer error.

    OPEN addresses are never guessed; the config layer reports why.
    """
    from ..config.loader import ConfigError

    try:
        return config.require(key)
    except ConfigError as exc:
        raise NotConfigured(str(exc)) from exc
