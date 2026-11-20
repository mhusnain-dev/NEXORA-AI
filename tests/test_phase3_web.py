"""Phase 3 dashboard — recorded-fixture tests only.

Covers tasks A1, A2, A4, A5, A6, B1, B2 and the signal-detail proof (E1).
No live data, no network, no real secret and no invented rule ID or threshold.
"""

from __future__ import annotations

import hashlib
import html
import json

from conftest import AS_OF, recorded_vote
from nexora.delivery.state import DashboardState
from nexora.orchestrator.confirmation import Confirmator
from nexora.orchestrator.decisions import DecisionLog
from nexora.signals import SignalEngine
from nexora.web import SESSION_COOKIE, Authenticator, DashboardApp

USER = "owner"
PASSWORD = "recorded-test-password"
FAKE_SECRET = "FAKE_TELEGRAM_TOKEN_VALUE_MUST_NOT_APPEAR_12345"

PAGES = ("/live", "/news", "/open", "/performance", "/settings")
FORBIDDEN = ("guaranteed profit", "risk-free", "will make money", "certain profit")


def _password_hash() -> str:
    return hashlib.sha256(PASSWORD.encode("utf-8")).hexdigest()


def _expected(value: object) -> str:
    """The escaped form the app must render for a recorded value."""
    if isinstance(value, (dict, list, tuple)):
        value = json.dumps(value, sort_keys=True, default=str, ensure_ascii=False)
    return html.escape(str(value), quote=True)


def _logged_in(config, monkeypatch, **state_kwargs):
    """Sign in with fake credentials held only in the process environment."""
    monkeypatch.setenv("DASHBOARD_ADMIN_USER", USER)
    monkeypatch.setenv("DASHBOARD_ADMIN_PASSWORD_HASH", _password_hash())
    state = DashboardState(config=config, **state_kwargs)
    app = DashboardApp(state)
    status, headers, _ = app.handle(
        "POST", "/login", body=f"username={USER}&password={PASSWORD}"
    )
    assert status == 303
    token = headers["Set-Cookie"].split(";", 1)[0].split("=", 1)[1]
    return app, state, {"Cookie": f"{SESSION_COOKIE}={token}"}


def _build_signal(config, listings):
    """A schema-valid signal from recorded votes, through confirmation."""
    votes = [
        recorded_vote(worker, pair="BTCUSDT")
        for worker in (
            "method-hidden-bullish", "method-support-rsi", "method-engulfing-candle"
        )
    ]
    current = {
        vote["worker"]: {item["name"]: dict(item["actual"]) for item in vote["conditions"]}
        for vote in votes
    }
    confirmed = Confirmator(config, DecisionLog()).confirm(
        "SCAN-1", "BTCUSDT", "spot", "long", votes,
        gates_passed=True, news_allows=True, recent_keys=set(),
        current_by_worker=current, now=AS_OF,
    )
    assert confirmed.confirmed is True, confirmed.reason
    built = SignalEngine(config, now=lambda: AS_OF).build(confirmed, listings, AS_OF)
    assert built.ok is True, built.reason
    return built.signal


# --- A1 / SY-01: six pages behind login ------------------------------------
def test_a1_six_pages_open_authenticated_and_blocked_without_login(
    config, listings, monkeypatch
):
    signal = _build_signal(config, listings)
    app, state, auth = _logged_in(config, monkeypatch)
    state.publish_signal(signal)

    paths = (*PAGES, f"/signal/{signal['signal_id']}")
    assert len(paths) == 6
    for path in paths:
        code, _, public_body = app.handle("GET", path)
        assert code == 401, path
        assert "BTCUSDT" not in public_body
        code, headers, body = app.handle("GET", path, auth)
        assert code == 200, (path, code)
        assert headers["Content-Type"].startswith("text/html")
        assert "<h1>" in body


# --- E1: proof per vote ----------------------------------------------------
def test_e1_signal_detail_shows_proof_per_vote_and_disclaimer(
    config, listings, monkeypatch
):
    signal = _build_signal(config, listings)
    app, state, auth = _logged_in(config, monkeypatch)
    state.publish_signal(signal)

    code, _, body = app.handle("GET", f"/signal/{signal['signal_id']}", auth)
    assert code == 200
    assert "Proof for each vote" in body
    for vote in signal["votes"]:
        assert _expected(vote["worker"]) in body
        assert _expected(vote["vote_id"]) in body
        for rule_id in vote["rule_ids"]:
            assert _expected(rule_id) in body
        for condition in vote["conditions"]:
            for field in ("name", "required", "actual", "passed", "data_time", "rule_id"):
                assert _expected(condition[field]) in body, (field, condition)
        for item in vote["evidence"]:
            assert _expected(item) in body
    assert _expected(signal["disclaimer"]) in body


# --- A2 / AT-31: server-sent events ----------------------------------------
def test_a2_sse_shows_published_signal_without_refresh(config, listings, monkeypatch):
    signal = _build_signal(config, listings)
    app, state, auth = _logged_in(config, monkeypatch)

    code, headers, before = app.handle("GET", "/events?after=0", auth)
    assert code == 200
    assert headers["Content-Type"] == "text/event-stream"
    assert signal["signal_id"] not in before

    state.publish_signal(signal)
    code, headers, frame = app.handle("GET", "/events?after=0", auth)
    assert code == 200
    assert headers["Content-Type"] == "text/event-stream"
    assert "event: new_signal" in frame
    assert signal["signal_id"] in frame
    assert signal["pair"] in frame
    assert signal["disclaimer"] in frame

    code, _, public_frame = app.handle("GET", "/events?after=0")
    assert code == 401
    assert signal["signal_id"] not in public_frame

    cursor = len(state.bus.all())
    code, _, later = app.handle("GET", f"/events?after={cursor}", auth)
    assert code == 200
    assert signal["signal_id"] not in later


# --- A5 / AT-32: manual pause ----------------------------------------------
def test_a5_manual_pause_post_changes_state(config, monkeypatch):
    app, state, auth = _logged_in(config, monkeypatch)
    assert state.paused is False

    code, _, _ = app.handle("POST", "/settings/pause", {}, "paused=true")
    assert code == 401
    assert state.paused is False

    code, _, _ = app.handle("POST", "/settings/pause", auth, "paused=true")
    assert code == 303
    assert state.paused is True
    code, _, body = app.handle("GET", "/settings", auth)
    assert "Manual pause is currently: on" in body

    code, _, _ = app.handle("POST", "/settings/pause", auth, "paused=false")
    assert code == 303
    assert state.paused is False


# --- B1 / B2: pop-ups with sound -------------------------------------------
def test_b1_session_popup_with_sound_and_b2_level3_flag(config, monkeypatch):
    app, state, auth = _logged_in(config, monkeypatch)
    state.report_session_problem({"reason": "Login wall on TradingView"})

    code, _, body = app.handle("GET", "/live", auth)
    assert code == 200
    assert "session-popup" in body
    assert "sound" in body.lower()
    assert "Login wall on TradingView" in body

    state.set_caution("danger", level3_active=True)
    code, _, body = app.handle("GET", "/live", auth)
    assert code == 200
    assert "level3-popup" in body

    app_off, state_off, auth_off = _logged_in(
        config.overlay({"level3_popup_sound": False}), monkeypatch
    )
    state_off.set_caution("danger", level3_active=True)
    code, _, off_body = app_off.handle("GET", "/live", auth_off)
    assert code == 200
    assert "level3-popup" not in off_body


# --- A4 / AT-30: key names only, never a value -----------------------------
def test_a4_health_shows_key_names_only_and_no_secret_value(config, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", FAKE_SECRET)
    app, state, auth = _logged_in(config, monkeypatch)

    health = state.health()
    assert health["keys"]["TELEGRAM_BOT_TOKEN"] == "set"
    assert health["keys"]["DASHBOARD_ADMIN_USER"] == "set"

    bodies = []
    for path in PAGES:
        code, _, body = app.handle("GET", path, auth)
        assert code == 200
        bodies.append(body)
    all_body = "\n".join(bodies)

    assert "TELEGRAM_BOT_TOKEN" in all_body
    assert "set" in all_body
    assert FAKE_SECRET not in all_body
    assert PASSWORD not in all_body
    assert _password_hash() not in all_body


# --- A6 / AT-31: simple English, disclaimers, no profit promise ------------
def test_a6_disclaimer_on_every_signal_and_no_profit_promise(
    config, listings, monkeypatch
):
    signal = _build_signal(config, listings)
    app, state, auth = _logged_in(config, monkeypatch)
    state.publish_signal(signal)

    paths = (*PAGES, f"/signal/{signal['signal_id']}")
    for path in paths:
        code, _, body = app.handle("GET", path, auth)
        assert code == 200, path
        lowered = body.lower()
        for phrase in FORBIDDEN:
            assert phrase not in lowered, (path, phrase)
        if path == "/news":
            assert "caution notes for workers" in lowered
            assert "not facts about the market" in lowered

    for path in ("/live", "/open", f"/signal/{signal['signal_id']}"):
        code, _, body = app.handle("GET", path, auth)
        assert code == 200
        assert _expected(signal["disclaimer"]) in body, path


# --- auth contract: env names from config, fail closed ---------------------
def test_auth_fails_closed_without_credentials(config, monkeypatch):
    monkeypatch.setenv("DASHBOARD_ADMIN_USER", USER)
    monkeypatch.setenv("DASHBOARD_ADMIN_PASSWORD_HASH", _password_hash())

    auth = Authenticator(config)
    assert auth.login(USER, "wrong-password") is None
    assert auth.is_valid("made-up-token") is False

    token = auth.login(USER, PASSWORD)
    assert token
    assert auth.is_valid(token) is True

    monkeypatch.delenv("DASHBOARD_ADMIN_PASSWORD_HASH", raising=False)
    assert auth.login(USER, PASSWORD) is None
