"""Runtime-gate tracking for Phase 4 (OI-19, SY-05, SY-08, AT-30).

Every genuinely live gate is marked NOT RUN. This module never performs a
deployment, a region test, a secret wiring or a shadow run, and never publishes
a signal. A human must supply those results from the owner's infrastructure;
no value is fabricated here. [OI-19, SY-01, SY-05, SY-08, AT-30]
"""

from __future__ import annotations

from typing import Any, Mapping

from ..config import Config

NOT_RUN = "NOT RUN"
NOT_VERIFIED = "not verified"

# (task id from specs/phase-4/tasks.md, plain-English name, rule/doc refs, note)
_GATE_DEFINITIONS = (
    (
        "A4", "Singapore Binance access test", "OI-19 / D20 / R-06",
        "Owner must run the simple Binance call from Singapore. If it fails, "
        "report it and propose another region; no result is invented.",
    ),
    (
        "A5", "Telegram and Discord alert credentials", "OI-19 / Q-35 / SY-02",
        "Owner supplies TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ID and "
        "DISCORD_WEBHOOK_URL at deployment. Only names are in the config.",
    ),
    (
        "B1", "Railway deployment of the six services", "SY-08 / SY-01 / docs/07",
        "No service was deployed from this repository.",
    ),
    (
        "B2", "Browser persistent volume and protected upload route", "docs/07 / SY-02",
        "No session volume or upload route was created here; no session file is stored.",
    ),
    (
        "B3", "Health checks and automatic restarts", "SY-08 / docs/07",
        "No live health check or restart was observed.",
    ),
    (
        "B5", "Railway usage-based cost estimate", "docs/07",
        "Cost depends on a live account; no figure is guessed.",
    ),
    (
        "C2", "Daily PostgreSQL backup and restore check", "docs/07",
        "No live database was backed up or restored.",
    ),
    (
        "D03", "NVIDIA model self-test measurement", "D03 / Q-20 / docs/06",
        "The live model measurement needs owner access; no model result is invented.",
    ),
    (
        "D5", "Spot scalp shadow-run evidence", "SY-06 / AT-27 / Q-07",
        "Needs 100 completed signals and 4 weeks; futures and swing counters also run.",
    ),
)


def runtime_gates() -> tuple[dict[str, str], ...]:
    """One NOT RUN record per live gate, in plain English."""
    return tuple(
        {
            "task": task,
            "gate": name,
            "refs": refs,
            "status": NOT_RUN,
            "note": note,
        }
        for task, name, refs, note in _GATE_DEFINITIONS
    )


def can_publish_live() -> bool:
    """SY-05 / D01: Phase 4 never publishes a live signal.

    Live publication needs a new owner decision (R-03); it cannot be enabled by
    a config overlay or by any gate result in this phase.
    """
    return False


def deployment_ready(
    config: Config,
    gates: Mapping[str, str] | None = None,
) -> bool:
    """False until every live gate is owner-supplied; shadow mode must be on."""
    return deployment_status(config, gates)["ready"]


def deployment_status(
    config: Config,
    gates: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Detailed readiness record; never claims a live gate was run."""
    supplied = gates or {}
    blocked = [
        gate["task"] for gate in runtime_gates()
        if str(supplied.get(gate["task"], NOT_RUN)) == NOT_RUN
    ]
    shadow = config.get("shadow_mode", True) is True
    return {
        "ready": not blocked and shadow and not can_publish_live(),
        "shadow_mode": shadow,
        "can_publish_live": can_publish_live(),
        "blocked_by": blocked,
        "gate_count": len(runtime_gates()),
    }
