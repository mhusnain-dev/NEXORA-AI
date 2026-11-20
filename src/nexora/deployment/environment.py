"""Environment-variable *names* only (SY-02, AT-30, docs/07).

No secret value is read, stored, printed or logged here. Only the presence of a
name in a supplied mapping is reported as the words ``set`` / ``not set``. The
deployable names come from the single config file; ``ENV_NAMES`` is the
canonical docs/07 list kept as a guard against an invented name. [SY-02,
AT-30, OI-19, docs/07]
"""

from __future__ import annotations

import os
from typing import Mapping

from ..config import Config

# The three docs/07 variables that are operational settings, not secrets.
OPERATIONAL_ENV_NAMES: tuple[str, ...] = (
    "SCAN_INTERVAL_MINUTES",
    "NEWS_INTERVAL_MINUTES",
    "APP_ENV",
)

# Canonical docs/07 list (names only), used to detect an invented name.
ENV_NAMES = frozenset({
    "NVIDIA_API_KEY", "NVIDIA_BASE_URL", "BINANCE_API_KEY", "BINANCE_API_SECRET",
    "CMC_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHANNEL_ID",
    "DISCORD_WEBHOOK_URL", "DATABASE_URL", "REDIS_URL", "DASHBOARD_ADMIN_USER",
    "DASHBOARD_ADMIN_PASSWORD_HASH", "SESSION_STATE_DIR",
    "SCAN_INTERVAL_MINUTES", "NEWS_INTERVAL_MINUTES", "APP_ENV",
})


def documented_env_names(config: Config) -> tuple[str, ...]:
    """All docs/07 names from config (secrets + operational), sorted."""
    names = set(config.require("secret_env_names")) | set(OPERATIONAL_ENV_NAMES)
    return tuple(sorted(names))


def operational_env_names() -> tuple[str, ...]:
    """Names that are settings rather than secrets."""
    return OPERATIONAL_ENV_NAMES


def env_presence(
    names: Mapping[str, object] | tuple[str, ...] | list[str] | set[str],
    environ: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Report only whether each name is present; never return a value.

    ``names`` may be the documented names or an explicit iterable. ``environ``
    defaults to ``os.environ`` so tests can pass a fake mapping with no secret.
    """
    source: Mapping[str, object] = environ if environ is not None else os.environ
    if isinstance(names, Mapping):
        iterable = names.keys()
    else:
        iterable = names
    return {
        str(name): ("set" if str(name) in source else "not set")
        for name in iterable
    }


def validate_env_names(config: Config) -> dict[str, object]:
    """Check the config names match the canonical docs/07 list exactly."""
    names = set(documented_env_names(config))
    missing = sorted(ENV_NAMES - names)
    extra = sorted(names - ENV_NAMES)
    return {
        "ok": not missing and not extra,
        "missing": missing,
        "extra": extra,
        "count": len(names),
    }
