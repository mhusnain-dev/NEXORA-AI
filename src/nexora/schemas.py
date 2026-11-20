"""Load and apply the five JSON schemas from the repo root.

Only the schemas named in the planning docs exist. There is deliberately no
decision-log schema (Q-31 part A); asking for one raises ``KeyError``.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA_DIR = Path(__file__).resolve().parents[2] / "schemas"

SCHEMA_NAMES = (
    "vote",
    "signal",
    "news_alert",
    "worker_task",
    "trading_recommendation",
)


@lru_cache(maxsize=None)
def load_schema(name: str) -> dict[str, Any]:
    if name not in SCHEMA_NAMES:
        raise KeyError(
            f"no schema named {name!r}; the decision log has no schema by design (Q-31 part A)"
        )
    import json

    path = SCHEMA_DIR / f"{name}.schema.json"
    return json.loads(path.read_text(encoding="utf-8"))


def validate(instance: Any, name: str) -> None:
    """Raise ``jsonschema.ValidationError`` when an object does not match."""
    Draft202012Validator(load_schema(name), format_checker=FormatChecker()).validate(instance)
