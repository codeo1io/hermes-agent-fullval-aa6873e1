"""Gateway active-session claim must fail CLOSED on a registry outage.

The TUI twin (``tui_gateway.session_lifecycle._claim_active_session_slot``) documents the
contract: an errored claim has NOT proven the session unowned, so proceeding lease-less opens
the silent double-writer hole (#94595 blocker 2). The gateway path must give the same answer
to the same outage — a refusal message the turn loop already renders (``run_inbound`` returns
any non-``None`` message instead of admitting the turn), never ``(None, None)``.
"""
from __future__ import annotations

from types import SimpleNamespace

from gateway.run_busy import GatewayBusySessionMixin


class _FakeGateway(GatewayBusySessionMixin):
    def _is_session_running(self, session_key):
        return False

    def _get_max_concurrent_sessions(self):
        return None


def test_claim_failure_fails_closed_with_refusal(monkeypatch):
    """A registry outage (the claim raises) refuses the turn instead of admitting it lease-less."""
    from hermes_cli import active_sessions

    def _explode(*args, **kwargs):
        raise RuntimeError("registry unreadable (simulated outage)")

    monkeypatch.setattr(active_sessions, "try_acquire_active_session", _explode)
    gateway = _FakeGateway()
    lease, message = gateway._claim_active_session_slot("sess-outage", None)
    assert lease is None
    assert message, (
        "an errored claim must refuse the turn (fail closed), not proceed lease-less — "
        "(None, None) is the fail-open double-writer hole the TUI twin already fixed"
    )


def test_claim_success_still_returns_lease_and_no_message(monkeypatch):
    """The fix must not over-refuse: a healthy claim passes straight through."""
    from hermes_cli import active_sessions

    sentinel = object()
    monkeypatch.setattr(active_sessions, "try_acquire_active_session", lambda **kwargs: (sentinel, None))
    gateway = _FakeGateway()
    lease, message = gateway._claim_active_session_slot("sess-healthy", None)
    assert lease is sentinel and message is None
