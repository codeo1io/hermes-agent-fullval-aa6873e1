"""Exit-path races and knob bounds for the backend heartbeat refresher (rm-092).

* A refresh that races the signal-receipt clear (the iteration passed the loop-top
  check, the exit-flush signal then set stop and deleted the own row, and only then
  did the in-flight refresh write land) must not leave the own row resurrected: the
  refresher re-clears once more before its thread exits, because no later refresh
  can land once stop is set.
* The exit-path own-row delete runs at sub-second write patience: a leftover row
  ages out via the reclaim fence, so a contended store must never hold shutdown.
* The refresh knob is bounded on both sides of zero.
"""

from __future__ import annotations

import os
import time

import pytest

from hermes_state import SessionDB

POLL_DEADLINE_S = 5.0


@pytest.fixture
def db(tmp_path):
    return SessionDB(tmp_path / "state.db")


class TestRefreshRacingTheSignalClear:
    def test_refresher_re_clears_own_row_after_a_racing_refresh(self, db, monkeypatch):
        import threading as threading_mod

        from tui_gateway import server

        stop_events: list = []
        real_event = threading_mod.Event

        def _captured_event():
            event = real_event()
            stop_events.append(event)
            return event

        # Capture the loop's stop event so the daemon thread can be stopped BEFORE
        # monkeypatch teardown — a leaked tick would run the real refresh against the
        # launch-home state.db (same pattern as test_backend_heartbeat.py).
        monkeypatch.setattr(threading_mod, "Event", _captured_event)
        monkeypatch.setattr(server, "_get_db", lambda: db)
        monkeypatch.setattr(server, "_HEARTBEAT_REFRESH_S", 0.05)
        monkeypatch.setattr(server, "_heartbeat_refresher_started", False)
        monkeypatch.setattr(server, "_backend_id_for_this_process", lambda: "race-backend")

        def _racing_refresh():
            # Model the rm-092 interleaving. The boot call runs before the stop event
            # exists: it just writes the row like the real first refresh. Every tick
            # after that simulates the signal arriving mid-iteration — stop set, own row
            # deleted at receipt — followed by the in-flight refresh write landing,
            # i.e. exactly the resurrection the exit path must not leave behind.
            if stop_events:
                stop_events[0].set()
                db.clear_backend_heartbeat("race-backend")
            db.register_backend_heartbeat(
                backend_id="race-backend", pid=os.getpid(), started_at=time.time())

        monkeypatch.setattr(server, "_refresh_backend_heartbeat", _racing_refresh)

        server._start_backend_heartbeat_refresher()
        deadline = time.monotonic() + POLL_DEADLINE_S
        while time.monotonic() < deadline and db.list_backend_heartbeats():
            time.sleep(0.01)

        # The refresher is the only remaining writer once stop is set: its post-refresh
        # re-check must clear the resurrected row before the thread exits — an exiting
        # owner's row must not outlive the exit chain (the default disposition
        # re-raises the signal, so atexit never runs).
        assert db.list_backend_heartbeats() == [], (
            "own heartbeat row outlived the exit chain: a refresh that raced the "
            "signal-receipt clear resurrected it and the refresher never re-cleared")


class TestExitClearPatience:
    def test_exit_clear_delete_uses_sub_second_patience(self, monkeypatch):
        from tui_gateway import server

        seen: list[float] = []

        class _RecordingDb:
            def clear_backend_heartbeat(self, backend_id, **kwargs):
                seen.append(kwargs.get("patience_s"))
                return True

        monkeypatch.setattr(server, "_get_db", lambda: _RecordingDb())
        monkeypatch.setattr(server, "_backend_id_for_this_process", lambda: "exit-backend")
        server._clear_own_backend_heartbeat()
        assert seen and seen[0] is not None and seen[0] <= 1.0, (
            "exit-path own-row clear must not block a shutdown on a contended store")


@pytest.mark.parametrize("raw,expected", [
    (float("inf"), 60.0),
    (float("-inf"), 60.0),
    (float("nan"), 60.0),
    (1e309, 60.0),  # parses to inf — knob error, not a mode
    (0.005, 1.0),   # no write/scan hot loop
    (0.5, 1.0),
    (30.0, 30.0),
    (0.0, 0.0),     # register-once stays the deliberate opt-out
    (-5.0, 0.0),
])
def test_heartbeat_refresh_knob_is_bounded(raw, expected):
    from tui_gateway import session_reaper

    assert session_reaper._parse_heartbeat_refresh_s(raw) == expected
