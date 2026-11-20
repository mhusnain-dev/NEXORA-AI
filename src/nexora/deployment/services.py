"""The six Railway services documented in docs/07 (SY-01, SY-08, Q-21).

This is a representation of the APPROVED deployment topology, not a deployer:
it never starts a service, opens a network port or places a trade. The service
names and technology choices come from the single config file (sourced from
docs/07 and Q-21); the canonical docs/07 set is kept here so an invented or
extra service is detected. No order-placement, wallet or withdrawal service is
allowed. [SY-01, SY-08, docs/07, Q-21]
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from ..config import Config

# Canonical docs/07 service names. Kept in code only as a guard against an
# invented service; the deployable list itself is read from the config file.
DOCUMENTED_SERVICES = frozenset({
    "web", "api", "engine", "browser", "postgres", "redis",
})

# Words that must never name a Phase 4 service (SY-01: signals only).
FORBIDDEN_SERVICE_WORDS = ("order", "wallet", "withdraw", "trade_execution")

_SERVICE_DETAILS: dict[str, tuple[str, str]] = {
    "web": ("JavaScript (Next.js)", "Dashboard with login."),
    "api": ("Python (FastAPI)", "API for the dashboard and real-time updates (SSE, Q-21)."),
    "engine": (
        "Python",
        "Scheduler, orchestrator, workers, signal engine, Loss Guard, Validator, Notifier.",
    ),
    "browser": (
        "Python with Playwright (official Playwright container image) and a persistent volume",
        "TradingView and Coinglass access, News Watch-Dog, saved sessions.",
    ),
    "postgres": ("PostgreSQL", "Signals, votes, outcomes, decisions, logs."),
    "redis": ("Redis", "Job queue and cache."),
}


@dataclass(frozen=True)
class Service:
    """One documented service entry; status and source are carried for review."""

    name: str
    technology: str
    job: str
    status: str = "APPROVED"
    source: str = "docs/07; Q-21"


SERVICES: tuple[Service, ...] = tuple(
    Service(name, *_SERVICE_DETAILS[name])
    for name in ("web", "api", "engine", "browser", "postgres", "redis")
)

SERVICE_NAMES = frozenset(service.name for service in SERVICES)


def service_manifest(config: Config) -> list[dict[str, Any]]:
    """Build the deploy manifest from the single config file.

    The transport is recorded from ``realtime_transport`` (Q-21). Names come
    from ``deployment_services`` so an owner overlay is reflected here; an
    unknown or forbidden name is rejected by ``validate_manifest``.
    """
    transport = config.require("realtime_transport")
    configured = list(config.require("deployment_services"))
    manifest: list[dict[str, Any]] = []
    for name in configured:
        details = _SERVICE_DETAILS.get(name)
        if details is None:
            # Keep the unknown name visible for validate_manifest to reject;
            # invent no technology or job for it.
            manifest.append({
                "name": name, "technology": "not specified",
                "job": "not specified", "status": "NOT_IN_DOCS_07",
            })
            continue
        manifest.append({
            "name": name,
            "technology": details[0],
            "job": details[1],
            "status": "APPROVED",
            "source": "docs/07; Q-21",
        })
    return {
        "services": manifest,
        "realtime_transport": transport,
        "config_version": config.version,
        "no_trading_action_service": True,
    }


def validate_manifest(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Check a manifest against docs/07; never loosen the service split.

    Returns a plain result with ``ok`` and a list of reasons. A manifest with an
    extra, missing or forbidden service is not ok.
    """
    reasons: list[str] = []
    services = manifest.get("services") or []
    names = [str(item.get("name", "")) for item in services]

    if set(names) != set(DOCUMENTED_SERVICES):
        missing = sorted(DOCUMENTED_SERVICES - set(names))
        extra = sorted(set(names) - set(DOCUMENTED_SERVICES))
        if missing:
            reasons.append("documented services missing: " + ", ".join(missing))
        if extra:
            reasons.append("services not in docs/07: " + ", ".join(extra))
    if len(names) != len(set(names)):
        reasons.append("duplicate service entry")

    for item in services:
        name = str(item.get("name", ""))
        text = f"{name} {item.get('job', '')}".lower()
        for word in FORBIDDEN_SERVICE_WORDS:
            if word in text:
                reasons.append(f"forbidden trading-action word {word!r} in service {name!r}")
        if not item.get("technology") or not item.get("job"):
            reasons.append(f"service {name!r} has no technology or job")

    if manifest.get("realtime_transport") != "sse":
        reasons.append("real-time transport must be sse (Q-21)")

    return {
        "ok": not reasons,
        "reasons": reasons,
        "service_count": len(names),
    }
