"""Load the single configuration file.

No trading number lives in this module. Values are read from ``defaults.yaml``;
callers may supply an optional overlay (used by tests and by deployment config),
but every default originates in that one file with its rule ID and status.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).with_name("defaults.yaml")


class ConfigError(RuntimeError):
    """Raised when the configuration file is missing or malformed."""


_MISSING = object()


class Config:
    """Read-only view over the single config file.

    ``get(key)`` looks first in the flattened named parameters, then in the
    ``values`` of each numeric rule. ``status(key)`` and ``source(key)`` expose
    provenance so callers can refuse to use OPEN or not-specified values.
    """

    def __init__(self, document: Mapping[str, Any]) -> None:
        self._document = dict(document)
        self._flat: dict[str, Any] = {}
        self._meta: dict[str, dict[str, Any]] = {}

        for name, entry in (self._document.get("parameters") or {}).items():
            if not isinstance(entry, Mapping) or "value" not in entry:
                raise ConfigError(f"parameter {name!r} must be a mapping with a 'value'")
            self._flat[name] = entry["value"]
            self._meta[name] = {
                "status": entry.get("status", "UNKNOWN"),
                "source": entry.get("source", "UNKNOWN"),
                "id": name,
            }

        for rule_id, entry in (self._document.get("numeric_rules") or {}).items():
            if not isinstance(entry, Mapping):
                raise ConfigError(f"numeric rule {rule_id!r} must be a mapping")
            for key, value in (entry.get("values") or {}).items():
                if key in self._flat:
                    raise ConfigError(f"duplicate config key {key!r} in {rule_id}")
                self._flat[key] = value
                self._meta[key] = {
                    "status": entry.get("status", "UNKNOWN"),
                    "source": entry.get("source", "UNKNOWN"),
                    "id": rule_id,
                }

    @property
    def version(self) -> str:
        return str(self._document.get("config_version", "unknown"))

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(sorted(self._flat))

    @property
    def rule_ids(self) -> tuple[str, ...]:
        return tuple(sorted((self._document.get("numeric_rules") or {}).keys()))

    def get(self, key: str, default: Any = _MISSING) -> Any:
        if key in self._flat:
            return self._flat[key]
        if default is _MISSING:
            raise KeyError(f"config key {key!r} is not defined in the single config file")
        return default

    def status(self, key: str) -> str:
        return self._meta[key]["status"]

    def source(self, key: str) -> str:
        return self._meta[key]["source"]

    def rule_id(self, key: str) -> str:
        return self._meta[key]["id"]

    def require(self, key: str) -> Any:
        """Return a value, refusing OPEN / not-specified entries.

        Used by source layers so a missing official address fails closed rather
        than being replaced by a guessed URL.
        """
        value = self.get(key)
        if value is None or self.status(key) == "OPEN":
            raise ConfigError(
                f"config key {key!r} is not available (status {self.status(key)}); "
                f"record it from official documentation during discovery, do not guess"
            )
        return value

    def overlay(self, updates: Mapping[str, Any]) -> Config:
        """Return a copy with named parameter overrides (tests / deployment)."""
        document = dict(self._document)
        parameters = {k: dict(v) for k, v in (document.get("parameters") or {}).items()}
        for key, value in updates.items():
            if key not in parameters:
                raise KeyError(f"overlay key {key!r} is not a named parameter")
            parameters[key]["value"] = value
        document["parameters"] = parameters
        return Config(document)


def load_config(path: str | os.PathLike[str] | None = None) -> Config:
    """Load defaults.yaml, optionally replaced by NEXORA_CONFIG_PATH."""
    chosen = Path(path or os.environ.get("NEXORA_CONFIG_PATH") or DEFAULT_CONFIG_PATH)
    if not chosen.is_file():
        raise ConfigError(f"single config file not found: {chosen}")
    with chosen.open(encoding="utf-8") as handle:
        document = yaml.safe_load(handle)
    if not isinstance(document, Mapping):
        raise ConfigError(f"config file must contain a mapping: {chosen}")
    return Config(document)
