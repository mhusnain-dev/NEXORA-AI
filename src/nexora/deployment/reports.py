"""Plain-English Phase 4 reports built only from recorded data (R-01, SY-06).

No win rate, no profit promise and no invented pass level: the owner decides
pass levels (R-03). Both the completed-signal count and the minimum period must
be met before a target is reported as reached (AT-27). The deployment report
shows which live gates are still NOT RUN and checks logs for secret values
without ever printing a value (AT-30).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from ..config import Config
from .environment import documented_env_names
from .readiness import NOT_RUN, can_publish_live, runtime_gates
from .services import validate_manifest

_NO_PROFIT_NOTE = (
    "Information only. Signals are shadow records, not live trades. No order is "
    "placed, no profit is promised or implied, and no method is called reliable "
    "before its approved target is reached."
)


def _now_iso(now: datetime | None) -> str:
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc).isoformat()


def shadow_report(
    validator_report: Mapping[str, Any],
    *,
    config: Config | None = None,
    weeks_elapsed: int = 0,
    failure_cases: int = 0,
    session_problems: int = 0,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Rebuild the Validator report with the approved count *and* period rule.

    The Validator counts completed signals; this report adds the elapsed weeks
    so a target is only reached when both conditions hold. Raw outcome records
    are carried as counts only — no percentage or win-rate is computed.
    """
    groups: list[dict[str, Any]] = []
    any_reached = False
    for group in validator_report.get("groups", []):
        target_signals = int(group.get("target_signals", 0))
        target_weeks = int(group.get("target_weeks", 0))
        completed = int(group.get("completed_signals", 0))
        count_ok = completed >= target_signals
        period_ok = weeks_elapsed >= target_weeks
        reached = count_ok and period_ok
        any_reached = any_reached or reached
        groups.append({
            "market": group.get("market", "not specified"),
            "style": group.get("style", "not specified"),
            "parameter_set": group.get("parameter_set", "not specified"),
            "completed_signals": completed,
            "target_signals": target_signals,
            "weeks_elapsed": weeks_elapsed,
            "target_weeks": target_weeks,
            "count_met": count_ok,
            "period_met": period_ok,
            "target_reached": reached,
            "reliable": False,
        })

    return {
        "generated_at": _now_iso(now),
        "shadow_mode": True,
        "live_signal_published": can_publish_live(),
        "groups": groups,
        "failure_cases": int(failure_cases),
        "session_problems": int(session_problems),
        "targets_reached": any_reached,
        "note": _NO_PROFIT_NOTE,
    }


def no_secret_in_logs(
    log_lines: Mapping[str, str] | tuple[str, ...] | list[str],
    *,
    config: Config,
    environ: Mapping[str, str],
) -> dict[str, Any]:
    """AT-30: check secret values never appear in log text.

    Only a secret *name* is returned if it leaked; the value is never included
    in the result. Names are read from the config, values from a supplied
    mapping (tests pass a fake one, never a real environment).
    """
    lines = list(log_lines.values()) if isinstance(log_lines, Mapping) else list(log_lines)
    joined = "\n".join(str(line) for line in lines)
    leaked_names: list[str] = []
    checked = 0
    for name in config.require("secret_env_names"):
        value = environ.get(str(name))
        if not value:
            continue
        checked += 1
        if str(value) in joined:
            leaked_names.append(str(name))
    return {
        "ok": not leaked_names,
        "names_checked": checked,
        "leaked_names": leaked_names,
    }


def deployment_report(
    gates: Mapping[str, str],
    env_status: Mapping[str, str],
    manifest: Mapping[str, Any],
    *,
    config: Config,
    log_lines: Mapping[str, str] | tuple[str, ...] | list[str] = (),
    environ: Mapping[str, str] | None = None,
    cost_estimate: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Build the deployment report; live results unknown stay NOT RUN."""
    gate_rows = []
    for gate in runtime_gates():
        status = str(gates.get(gate["task"], NOT_RUN))
        gate_rows.append({
            "task": gate["task"],
            "gate": gate["gate"],
            "status": status if status != NOT_RUN else NOT_RUN,
            "note": gate["note"],
        })

    region_row = next(row for row in gate_rows if row["task"] == "A4")
    environment_rows = [
        {"name": name, "status": str(env_status.get(name, "not set"))}
        for name in documented_env_names(config)
    ]
    secret_check = no_secret_in_logs(
        log_lines, config=config, environ=environ if environ is not None else {},
    )

    return {
        "generated_at": _now_iso(now),
        "services": validate_manifest(manifest),
        "realtime_transport": manifest.get("realtime_transport", "not specified"),
        "region_test": {
            "candidate": config.get("deployment_region", "not specified"),
            "status": region_row["status"],
            "note": region_row["note"],
        },
        "gates": gate_rows,
        "environment": environment_rows,
        "no_secret_in_logs": secret_check,
        "cost_estimate": cost_estimate or "not estimated — needs the owner's live Railway account",
        "live_signal_published": can_publish_live(),
        "note": _NO_PROFIT_NOTE,
    }
