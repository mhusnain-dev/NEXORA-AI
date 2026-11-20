"""Shared vote building for the first three method workers (task E5).

Workers only interpret readings that TradingView supplies through Playwright.
No indicator is calculated here and no value or state is invented. The schema
has no size field, so the 30% first-entry size is recorded in reasoning and
evidence (a known schema gap, not a new field). It also has no `notes` field,
so the C-02 course/standard names are recorded in `reasoning`, not invented as
a new field.

``valid_until`` is copied from the worker task's `deadline` (schema field). No
vote lifetime is invented from the scan interval.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ..browser import SessionProblem
from ..config import Config
from ..schemas import validate


def require_readable(readings: dict[str, Any]) -> None:
    """Fail closed when a recorded page raised a session problem.

    Workers never bypass a login wall, verification request, captcha or block.
    A dependent worker stops voting instead of substituting a value.
    [SY-03, NW-05, AT-12]
    """
    problem = readings.get("session_problem")
    if problem:
        site = str(readings.get("session_site", "page"))
        reason = str(readings.get("session_reason", "session problem"))
        raise SessionProblem(site, reason)


def info_evidence(name: str, detail: Any) -> dict[str, str]:
    """Record a book target or condition as information only (Q-05, C-02).

    The vote schema has no free-form notes field, so schema-compatible evidence
    is used; the same text is repeated in ``reasoning`` for plain-English output.
    """
    return {"type": f"information_only:{name}", "ref": str(detail)}


def condition(
    name: str,
    rule_id: str,
    required: Any,
    actual: Any,
    passed: bool,
    data_time: str,
) -> dict[str, Any]:
    """One fully evaluable check; ``passed`` is true only when fully true."""
    return {
        "name": name,
        "rule_id": rule_id,
        "required": required,
        "actual": actual,
        "passed": bool(passed),
        "data_time": data_time,
    }


def build_vote(
    config: Config,
    task: dict[str, Any],
    *,
    worker: str,
    rule_ids: tuple[str, ...],
    conditions: list[dict[str, Any]],
    reasoning: str,
    timeframes: list[str],
    entry_price: float | None = None,
    entry_rule: str = "NR-16",
    watch_levels: list[dict[str, Any]] | None = None,
    invalidation: dict[str, Any] | None = None,
    evidence: list[dict[str, str]] | None = None,
    verdict: str = "none",
    style: str = "scalp",
    direction: str = "long",
    size_key: str = "spot_entry_sizes_pct",
    size_rule: str = "PR-05",
) -> dict[str, Any]:
    """Build and schema-validate a vote, or raise on an invalid object.

    ``size_key``/``size_rule`` let a futures worker quote the first entry size
    from the single config (FU-05) instead of the spot 30% note. Every caller
    keeps the same vote schema: there is no size field to invent.
    """
    as_of = datetime.fromisoformat(str(task["as_of"]).replace("Z", "+00:00"))
    if as_of.tzinfo is None:
        as_of = as_of.replace(tzinfo=timezone.utc)
    if not task.get("deadline"):
        raise ValueError("worker task has no deadline; no vote is built")
    valid_until = datetime.fromisoformat(str(task["deadline"]).replace("Z", "+00:00"))
    if valid_until.tzinfo is None:
        valid_until = valid_until.replace(tzinfo=timezone.utc)
    if valid_until < as_of:
        raise ValueError("worker task deadline is before the candle close; no vote is built")
    first_size = config.require(size_key)[0]
    size_note = f"First entry {first_size}% of planned capital ({size_rule}). "
    vote: dict[str, Any] = {
        "vote_id": f"V-{task['task_id']}-{worker}",
        "scan_id": task["scan_id"],
        "worker": worker,
        "skill_version": config.version,
        "pair": task["pair"],
        "market": task["market"],
        "direction": direction,
        "style": style,
        "timeframes": timeframes,
        "verdict": verdict,
        "conditions": conditions,
        "rule_ids": list(rule_ids),
        "reasoning": size_note + reasoning,
        "created_at": as_of.isoformat(),
        "valid_until": valid_until.isoformat(),
        "evidence": list(evidence or []),
    }
    if entry_price is not None:
        vote["entry"] = {"price": float(entry_price), "rule": entry_rule}
    if watch_levels:
        vote["watch_levels"] = watch_levels
    if invalidation:
        vote["invalidation"] = invalidation
    validate(vote, "vote")
    return vote
