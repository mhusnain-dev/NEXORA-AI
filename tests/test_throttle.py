"""AT-34 / SY-11: the 7th and later page loads in a minute are blocked."""

from __future__ import annotations

from nexora.browser import PageLoadThrottle


def test_seventh_load_in_a_minute_is_blocked_and_logged(fake_clock):
    events = []
    throttle = PageLoadThrottle(limit_per_minute=6, window_seconds=60,
                                clock=fake_clock, on_block=events.append)
    for _ in range(6):
        assert throttle.try_acquire() is True
    assert throttle.try_acquire() is False
    assert throttle.try_acquire() is False
    assert len(events) == 2
    assert events[0].blocked_count == 1
    assert events[0].limit_per_minute == 6
    assert throttle.loads_in_window == 6


def test_loads_resume_after_window(fake_clock):
    throttle = PageLoadThrottle(6, 60, clock=fake_clock)
    for _ in range(6):
        assert throttle.try_acquire() is True
    assert throttle.try_acquire() is False
    fake_clock.advance(61)
    assert throttle.try_acquire() is True


def test_factory_reads_the_single_config(config, fake_clock):
    from nexora.browser import build_page_load_throttle

    throttle = build_page_load_throttle(config, clock=fake_clock)
    assert throttle.limit_per_minute == config.get("browser_page_loads_per_minute")
    assert throttle.window_seconds == config.get("browser_throttle_window_seconds")
    for _ in range(throttle.limit_per_minute):
        assert throttle.try_acquire() is True
    assert throttle.try_acquire() is False


def test_no_bypass_helper_exists():
    """Throttling is the only mechanism; no verification bypass is provided."""
    import nexora.browser as browser

    for name in dir(browser):
        assert "bypass" not in name.lower()
        assert "captcha" not in name.lower()
