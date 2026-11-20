"""Framework-neutral dashboard handler for Phase 3.

One ``handle(method, path, headers, body)`` call maps to
``(status, response_headers, body_text)``. No web framework, no network and no
live data: the handler only renders records already held by ``DashboardState``.
It never confirms, relaxes or recalculates a signal. There is no ``docs/11``
rule ID for the dashboard, so it is described in words only.

All user-facing text is simple English. Every rendered signal carries its own
disclaimer and nothing here promises or implies profit.
"""

from __future__ import annotations

import html
import json
from http.cookies import CookieError, SimpleCookie
from typing import Any, Mapping
from urllib.parse import parse_qs, urlsplit

from .auth import Authenticator
from ..delivery.events import sse_frame
from ..delivery.state import DashboardState

SESSION_COOKIE = "nexora_session"


def _display(value: Any) -> str:
    """Readable text for a scalar or a recorded structure."""
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, sort_keys=True, default=str, ensure_ascii=False)
    return str(value)


def _esc(value: Any) -> str:
    """HTML-escape every dynamic value before it reaches a page."""
    return html.escape(_display(value), quote=True)


def _response(
    status: int,
    *,
    html_body: str | None = None,
    text: str | None = None,
    headers: Mapping[str, str] | None = None,
) -> tuple[int, dict[str, str], str]:
    final = dict(headers or {})
    if html_body is not None:
        final.setdefault("Content-Type", "text/html; charset=utf-8")
        body = html_body
    else:
        final.setdefault("Content-Type", "text/plain; charset=utf-8")
        body = text or ""
    return status, final, body


def _login_form(error: str | None = None) -> str:
    message = f"<p>{_esc(error)}</p>" if error else ""
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        "<title>Sign in</title></head><body>"
        "<h1>Sign in</h1>"
        "<p>This dashboard is private. Signals are shown only after sign in.</p>"
        f"{message}"
        '<form method="post" action="/login">'
        '<label>Username <input type="text" name="username"></label> '
        '<label>Password <input type="password" name="password"></label> '
        '<button type="submit">Sign in</button></form>'
        "</body></html>"
    )


def _unauthorized() -> tuple[int, dict[str, str], str]:
    return _response(
        401,
        html_body=(
            '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            "<title>Sign in required</title></head><body>"
            "<h1>Sign in required</h1>"
            '<p>This dashboard is private. <a href="/login">Sign in</a> to continue.</p>'
            "</body></html>"
        ),
    )


def _cookie_token(raw: str) -> str | None:
    """Read the session token from a Cookie header, ignoring other cookies."""
    jar = SimpleCookie()
    try:
        jar.load(raw)
    except CookieError:
        return None
    morsel = jar.get(SESSION_COOKIE)
    return morsel.value if morsel else None


def _popups(state: DashboardState) -> str:
    """Pop-up banners with a sound indication for the two alarm states."""
    parts: list[str] = []
    if state.session_problem:
        reason = state.session_problem.get("reason", "unspecified reason")
        parts.append(
            '<div class="popup session-popup" data-sound="on">'
            "<strong>Pop-up with sound: session problem</strong>"
            f"<p>{_esc(state.session_status)}</p>"
            f"<p>Reason: {_esc(reason)}</p>"
            "<p>Site use is stopped. The owner must fix this. Verification is never bypassed.</p>"
            "</div>"
        )
    if state.level3_active and bool(state.config.require("level3_popup_sound")):
        parts.append(
            '<div class="popup level3-popup" data-sound="on">'
            "<strong>Pop-up with sound: Level 3 caution</strong>"
            "<p>A Level 3 caution note is active. No new signal is released.</p>"
            "</div>"
        )
    return "".join(parts)


def _page(state: DashboardState, title: str, content: str) -> str:
    links = (
        ("/live", "Live signals"),
        ("/news", "News alerts"),
        ("/open", "Open signals"),
        ("/performance", "Performance"),
        ("/settings", "Settings"),
    )
    nav = " | ".join(f'<a href="{path}">{label}</a>' for path, label in links)
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{_esc(title)}</title></head><body>"
        f"{_popups(state)}"
        f"<nav>{nav}</nav>"
        f"<h1>{_esc(title)}</h1>"
        f"{content}"
        "</body></html>"
    )


def _signal_summary(signal: Mapping[str, Any]) -> str:
    """One signal in words, always with its own disclaimer."""
    signal_id = str(signal.get("signal_id", ""))
    return (
        '<article class="signal">'
        f"<h2>{_esc(signal.get('pair'))} — {_esc(signal.get('style'))}, "
        f"{_esc(signal.get('market'))}</h2>"
        f"<p>Status: {_esc(signal.get('status'))}</p>"
        f'<p><a href="/signal/{_esc(signal_id)}">See the proof for each vote</a></p>'
        f"<p class=\"disclaimer\">{_esc(signal.get('disclaimer', ''))}</p>"
        "</article>"
    )


def _vote_proof(vote: Mapping[str, Any]) -> str:
    """Show the recorded proof of one vote; nothing is recalculated here."""
    rule_ids = ", ".join(str(item) for item in vote.get("rule_ids", []))
    parts = [
        '<section class="vote-proof">',
        f"<h3>Vote from {_esc(vote.get('worker'))}</h3>",
        f"<p>Vote id: {_esc(vote.get('vote_id', ''))}</p>",
        f"<p>Rule ids: {_esc(rule_ids)}</p>",
        f"<p>Summary: {_esc(vote.get('summary', ''))}</p>",
        f"<p>Skill version: {_esc(vote.get('skill_version', ''))}</p>",
        "<h4>Conditions</h4><ul>",
    ]
    for condition in vote.get("conditions", []):
        parts.append(
            "<li>"
            f"Name: {_esc(condition.get('name', ''))}. "
            f"Required: {_esc(condition.get('required', ''))}. "
            f"Actual: {_esc(condition.get('actual', ''))}. "
            f"Passed: {_esc(condition.get('passed', ''))}. "
            f"Data time: {_esc(condition.get('data_time', ''))}. "
            f"Rule id: {_esc(condition.get('rule_id', ''))}."
            "</li>"
        )
    parts.append("</ul><h4>Evidence</h4><ul>")
    for item in vote.get("evidence", []):
        parts.append(f"<li>{_esc(item)}</li>")
    parts.append("</ul></section>")
    return "".join(parts)


class DashboardApp:
    """A small run-through app: methods and paths in, response tuples out."""

    def __init__(
        self, state: DashboardState, authenticator: Authenticator | None = None
    ) -> None:
        self.state = state
        self.authenticator = authenticator or Authenticator(state.config)

    def handle(
        self,
        method: str,
        path: str,
        headers: dict[str, str] | None = None,
        body: str = "",
    ) -> tuple[int, dict[str, str], str]:
        parts = urlsplit(path)
        route = parts.path.rstrip("/") or "/"
        query = parse_qs(parts.query)
        verb = str(method).upper()

        if route == "/login":
            return self._login(verb, body)
        if route == "/events":
            if verb != "GET":
                return _response(405, text="Use GET for events.")
            if not self._authorized(headers):
                return _unauthorized()
            return self._events(query)
        if route == "/settings/pause":
            if verb != "POST":
                return _response(405, text="Use POST to change the pause setting.")
            if not self._authorized(headers):
                return _unauthorized()
            return self._pause(body)

        if not self._authorized(headers):
            return _unauthorized()
        if verb != "GET":
            return _response(405, text="Use GET for dashboard pages.")

        if route == "/live":
            return self._live()
        if route.startswith("/signal/"):
            return self._detail(route[len("/signal/"):])
        if route == "/news":
            return self._news()
        if route == "/open":
            return self._open()
        if route == "/performance":
            return self._performance()
        if route == "/settings":
            return self._settings()
        return _response(404, text="Page not found.")

    # --- login and safety controls -----------------------------------------
    def _authorized(self, headers: dict[str, str] | None) -> bool:
        for key, value in (headers or {}).items():
            if str(key).lower() == "cookie":
                return self.authenticator.is_valid(_cookie_token(str(value)))
        return False

    def _login(self, verb: str, body: str) -> tuple[int, dict[str, str], str]:
        if verb == "GET":
            return _response(200, html_body=_login_form())
        if verb != "POST":
            return _response(405, text="Use GET or POST for sign in.")
        form = parse_qs(body, keep_blank_values=True)
        username = (form.get("username") or [""])[0]
        password = (form.get("password") or [""])[0]
        token = self.authenticator.login(username, password)
        if token is None:
            return _response(
                401,
                html_body=_login_form(
                    "Sign in failed. Check your username and password."
                ),
            )
        cookie = f"{SESSION_COOKIE}={token}; HttpOnly; Path=/; SameSite=Strict"
        return _response(
            303,
            text="Signed in. Opening Live signals.",
            headers={"Set-Cookie": cookie, "Location": "/live"},
        )

    def _events(self, query: dict[str, list[str]]) -> tuple[int, dict[str, str], str]:
        raw = (query.get("after") or ["0"])[0]
        try:
            index = int(raw)
        except (TypeError, ValueError):
            return _response(400, text="Use a whole number for after.")
        frames = "".join(sse_frame(event) for event in self.state.bus.since(max(index, 0)))
        return 200, {"Content-Type": "text/event-stream", "Cache-Control": "no-cache"}, frames

    def _pause(self, body: str) -> tuple[int, dict[str, str], str]:
        form = parse_qs(body, keep_blank_values=True)
        value = (form.get("paused") or [""])[0].strip().lower()
        if value not in {"true", "false"}:
            return _response(400, text="Use paused=true or paused=false.")
        self.state.set_paused(value == "true")
        return _response(303, text="Pause setting saved.", headers={"Location": "/settings"})

    # --- the six pages ------------------------------------------------------
    def _live(self) -> tuple[int, dict[str, str], str]:
        signals = self.state.live_signals()
        content = ["<p>Signals confirmed by the engine appear here.</p>"]
        if not signals:
            content.append("<p>No confirmed signals yet.</p>")
        for signal in signals:
            content.append(_signal_summary(signal))
        return _response(200, html_body=_page(self.state, "Live signals", "".join(content)))

    def _detail(self, signal_id: str) -> tuple[int, dict[str, str], str]:
        signal = self.state.signal_detail(signal_id)
        if signal is None:
            return _response(404, text="Signal not found.")
        content = [_signal_summary(signal), "<h2>Proof for each vote</h2>"]
        for vote in signal.get("votes", []):
            content.append(_vote_proof(vote))
        content.append(
            f"<p class=\"disclaimer\">{_esc(signal.get('disclaimer', ''))}</p>"
        )
        return _response(200, html_body=_page(self.state, "Signal detail", "".join(content)))

    def _news(self) -> tuple[int, dict[str, str], str]:
        content = [
            '<div class="caution-note"><strong>Caution note</strong>'
            "<p>Level 1 (Watch), Level 2 (Warning) and Level 3 (Danger) are "
            "caution notes for workers. They are not facts about the market.</p>"
            f"<p>Current caution mode: {_esc(self.state.caution_mode)}</p></div>"
        ]
        alerts = self.state.news_alerts()
        if not alerts:
            content.append("<p>No news alerts yet.</p>")
        for alert in alerts:
            content.append(
                '<article class="news-alert">'
                f"<p>Level: {_esc(alert.get('level', ''))}</p>"
                f"<p>Reason: {_esc(alert.get('reason', ''))}</p>"
                f"<p>Pair: {_esc(alert.get('pair', ''))}</p>"
                f"<p>Headline: {_esc(alert.get('headline', ''))}</p>"
                "</article>"
            )
        return _response(200, html_body=_page(self.state, "News alerts", "".join(content)))

    def _open(self) -> tuple[int, dict[str, str], str]:
        content = ["<p>Open signals and their Loss Guard state appear here.</p>"]
        signals = self.state.open_signals()
        if not signals:
            content.append("<p>No open signals yet.</p>")
        for signal in signals:
            content.append(_signal_summary(signal))
        return _response(200, html_body=_page(self.state, "Open signals", "".join(content)))

    def _performance(self) -> tuple[int, dict[str, str], str]:
        report = self.state.performance_report
        if not report:
            content = "<p>No validator report is available yet.</p>"
        else:
            parts = ["<p>Validator report:</p><ul>"]
            for key, value in report.items():
                parts.append(f"<li>{_esc(key)}: {_esc(value)}</li>")
            parts.append("</ul>")
            content = "".join(parts)
        return _response(200, html_body=_page(self.state, "Performance", content))

    def _settings(self) -> tuple[int, dict[str, str], str]:
        health = self.state.health()
        parts = [
            "<h2>Health</h2><ul>",
            f"<li>Config version: {_esc(health.get('config_version', ''))}</li>",
            f"<li>Model status: {_esc(health.get('model', ''))}</li>",
            f"<li>Session status: {_esc(health.get('session', ''))}</li>",
            f"<li>Caution mode: {_esc(health.get('caution_mode', ''))}</li>",
            f"<li>Level 3 active: {_esc(health.get('level3_active', ''))}</li>",
            f"<li>Level 3 pop-up with sound: "
            f"{_esc(health.get('level3_popup_sound', ''))}</li>",
            "</ul>",
            "<h2>Keys</h2>",
            "<p>Secret values are never shown. Only names and whether they are set.</p><ul>",
        ]
        for name, presence in (health.get("keys") or {}).items():
            parts.append(f"<li>{_esc(name)}: {_esc(presence)}</li>")
        parts.extend(
            [
                "</ul>",
                "<h2>Manual pause</h2>",
                f"<p>Manual pause is currently: "
                f"{'on' if self.state.paused else 'off'}.</p>",
                '<form method="post" action="/settings/pause">'
                '<label><input type="radio" name="paused" value="true"> On</label> '
                '<label><input type="radio" name="paused" value="false"> Off</label> '
                '<button type="submit">Save pause setting</button></form>',
            ]
        )
        return _response(200, html_body=_page(self.state, "Settings", "".join(parts)))
