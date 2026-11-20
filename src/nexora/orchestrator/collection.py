"""Vote collection, one retry, LLM budget and dispatch shortlist (B2, B3, B11).

Workers receive a task only for finalists that passed both gates. A failed or
timed-out worker yields no vote: it is retried exactly once, then the failure is
recorded in the plain-English decision log and the scan continues. With no valid
LLM model no vote is collected and no signal can be released (AT-29).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from ..selftest.model_selftest import SelfTestRecord
from .decisions import DecisionLog

Worker = Callable[[dict[str, Any]], dict[str, Any] | None]


class WorkerTimeout(RuntimeError):
    """A worker did not answer in time; it gives no vote."""


class ModelBudget:
    """A single gate for model availability, shared by gates and workers."""

    def __init__(self, record: SelfTestRecord | None, decisions: DecisionLog) -> None:
        self._record = record
        self._decisions = decisions

    @property
    def has_model(self) -> bool:
        return self._record is not None and not self._record.no_valid_model

    def status_text(self) -> str:
        if self._record is None:
            return "No model self-test result is available. Signals are blocked."
        return self._record.status_text()

    def allow(self, scan_id: str) -> bool:
        if self.has_model:
            return True
        self._decisions.record(scan_id, "No valid LLM model: no signal can be released")
        return False


def shortlist(
    pairs: list[str],
    coin_passed: Mapping[str, bool],
    news_allows: Callable[[str], bool],
    decisions: DecisionLog,
    scan_id: str,
) -> list[str]:
    """Keep only pairs that passed coin hunting and are not news-blocked."""
    finalists: list[str] = []
    for pair in pairs:
        if not coin_passed.get(pair, False):
            decisions.record(scan_id, f"Coin hunting did not pass for {pair}", pair)
            continue
        if not news_allows(pair):
            decisions.record(scan_id, f"News caution blocks {pair}", pair)
            continue
        finalists.append(pair)
    return finalists


def collect_votes(
    tasks: list[dict[str, Any]],
    workers: Mapping[str, Worker],
    budget: ModelBudget,
    decisions: DecisionLog,
) -> list[dict[str, Any]]:
    """Run each known worker once, retry once on failure, never invent a vote."""
    votes: list[dict[str, Any]] = []
    for task in tasks:
        scan_id = task["scan_id"]
        pair = task["pair"]
        name = task["worker"]
        worker = workers.get(name)
        if worker is None:
            decisions.record(scan_id, f"No worker is registered for {name}", pair, name)
            continue
        if not budget.has_model:
            decisions.record(scan_id, "No valid model; worker returned no vote", pair, name)
            continue
        for attempt in (1, 2):
            try:
                vote = worker(task)
            except Exception as exc:  # one retry for any worker failure, then fail closed
                reason = "worker timed out" if isinstance(exc, WorkerTimeout) else "worker failed"
                if attempt == 1:
                    decisions.record(scan_id, f"{reason}; retrying once", pair, name)
                    continue
                decisions.record(scan_id, f"{reason} again; no vote from {name}", pair, name)
                break
            if vote is None:
                # A disabled PROPOSED worker or an OPEN reading returns no vote
                # by design (fail closed). That is not a failed/slow worker, so
                # CF-06/SY-03's single retry does not apply. Exceptions and
                # WorkerTimeout above are retried once.
                decisions.record(scan_id, f"{name} returned no vote", pair, name)
                break
            votes.append(vote)
            break
    return votes
