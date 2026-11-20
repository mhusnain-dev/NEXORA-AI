"""Reading path for TradingView and Coinglass pages (SY-03, SY-04, SY-11).

Session handling and the reading path are implemented here: the page's own data
responses are used first, screenshots only as a last resort, page loads share the
configured throttle, and any login wall, verification request, captcha or block
raises :class:`SessionProblem` so dependent workers stop voting.

The *indicator-extraction method* is **OPEN — not implemented** pending the
owner-reviewed Phase 0 deliverable (Q-10, OI-16). This module never calculates an
indicator, never invents a state, never automates login and never bypasses a
verification hurdle. It only returns a recorded page response to the caller.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .session import SessionProblem
from .throttle import PageLoadThrottle

# Plain-English hurdle labels from docs/06 (login wall, verification request,
# captcha, block). These are page conditions, not trading rules or thresholds.
_HURDLE_MARKERS = ("login wall", "captcha", "verification request", "access denied", "blocked")

EXTRACTION_STATUS = "OPEN — not implemented (Q-10, OI-16): no indicator is extracted or calculated here"


class ReadingUnavailable(RuntimeError):
    """A page could not be read legitimately; the caller must fail closed."""


@dataclass(frozen=True)
class PageResponse:
    """A recorded page response, kept so a vote can be replayed (CF-07)."""

    site: str
    label: str
    payload: Any
    captured_at: str
    source_ref: str
    reading_method: str = "page_data"

    def as_evidence(self) -> dict[str, str]:
        return {"type": f"page:{self.site}:{self.label}", "ref": self.source_ref}


def check_hurdle(response: PageResponse) -> None:
    """Raise SessionProblem on a recorded hurdle; never try to get around it."""
    text = response.payload if isinstance(response.payload, str) else json.dumps(response.payload)
    lowered = text.lower()
    if any(marker in lowered for marker in _HURDLE_MARKERS):
        raise SessionProblem(response.site, f"recorded page hurdle for {response.label}: page use stopped")


class RecordedPageReader:
    """Read page responses from recorded fixtures; no network access.

    ``documents`` maps a page key to a captured response document containing
    ``payload``, ``captured_at`` and ``source_ref``. A document marked
    ``image_only`` is refused: choosing a vision model is OPEN — not implemented.
    """

    def __init__(
        self,
        documents: Mapping[str, Mapping[str, Any]],
        throttle: PageLoadThrottle | None = None,
    ) -> None:
        self._documents = documents
        self._throttle = throttle
        self.reads: list[tuple[str, str]] = []

    def read(self, site: str, label: str, *, key: str | None = None) -> PageResponse:
        name = key or label
        if self._throttle is not None and not self._throttle.try_acquire():
            raise ReadingUnavailable(
                f"page-load limit reached before {site} {label}; load blocked, no site check bypassed"
            )
        document = self._documents.get(name)
        if document is None:
            raise ReadingUnavailable(f"no recorded page for {site} {label}; fail closed")
        if document.get("image_only"):
            raise ReadingUnavailable(
                f"{site} {label} is image-only; a vision reading method is OPEN — not implemented"
            )
        response = PageResponse(
            site=site,
            label=label,
            payload=document["payload"],
            captured_at=str(document.get("captured_at", "")),
            source_ref=str(document.get("source_ref", "")),
        )
        check_hurdle(response)
        self.reads.append((site, label))
        return response


class PlaywrightPageReader:
    """Playwright reading-path adapter; no extraction and no login automation.

    A Playwright page object is injected by the deployment layer. Only its own
    network responses are read; screenshots are a last resort and are refused
    until a self-test-approved vision reading method is documented (OPEN).
    """

    def __init__(self, page: Any, throttle: PageLoadThrottle | None = None) -> None:
        self._page = page
        self._throttle = throttle

    def read(self, site: str, label: str, *, url: str) -> PageResponse:
        if self._throttle is not None and not self._throttle.try_acquire():
            raise ReadingUnavailable(
                f"page-load limit reached before {site} {label}; load blocked, no site check bypassed"
            )
        if self._page is None:
            raise ReadingUnavailable(
                "Playwright is not available in this build; no page was loaded (OPEN — not implemented)"
            )
        self._page.goto(url)
        body = self._page.content()
        response = PageResponse(
            site=site,
            label=label,
            payload=body,
            captured_at=str(getattr(self._page, "captured_at", "")),
            source_ref=url,
        )
        check_hurdle(response)
        return response
