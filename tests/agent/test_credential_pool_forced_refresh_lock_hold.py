"""Thread-safety of the REACTIVE (401-recovery) forced refresh path (rm-104).

``try_refresh_current`` / ``try_refresh_matching`` force-refresh the entry
that supplied a failed request. Single-use rows (anthropic, openai-codex,
xai-oauth) and plugin-hook rows serialize on the cross-process auth-store
flock (sync -> POST -> write-back, 20s+ possible), so these methods must run
that refresh OUTSIDE the in-process pool lock — the reactive sibling of the
deferred-sweep invariants pinned in ``test_credential_pool_deferred_refresh.py``.
Invariants:

1. A forced single-use refresh never holds the pool lock across its network
   window (a 401 recovery must not block every other select()/acquire_lease).
2. Rotation semantics are preserved: exactly one forced refresh, the
   refreshed row returned and adopted as current, and the cursor following
   the same outcome the pre-fix code produced.
"""

import threading
from dataclasses import replace

from agent.credential_pool import (
    AUTH_TYPE_OAUTH,
    CredentialPool,
    PooledCredential,
)


def _anthropic_entry(entry_id: str = "anthropic-1") -> PooledCredential:
    return PooledCredential(
        provider="anthropic",
        id=entry_id,
        label="test anthropic",
        auth_type=AUTH_TYPE_OAUTH,
        priority=0,
        source="oauth",
        access_token="at-stale",
        refresh_token="rt-stale",
        expires_at_ms=1,
    )


def _install_probing_refresh(pool, monkeypatch) -> dict:
    """Patch ``_refresh_entry`` to probe pool-lock availability mid-refresh.

    While the forced refresh runs, a helper thread tries to acquire the pool
    lock. The pool lock is an RLock, so a same-thread probe could not tell
    "held" from "free" — another thread is the honest witness of the harm
    this path exists to prevent. Mirrors the deferred-refresh battery's
    probe so both paths stay symmetric.
    """
    state = {"lock_free": None, "calls": 0, "entry_ids": []}

    def _probe_from_other_thread() -> None:
        acquired = pool._lock.acquire(timeout=0.5)
        state["lock_free"] = acquired
        if acquired:
            pool._lock.release()

    def _fake_refresh(entry, *, force):
        assert force is True, "the reactive path always force-refreshes"
        state["calls"] += 1
        state["entry_ids"].append(entry.id)
        probe = threading.Thread(target=_probe_from_other_thread)
        probe.start()
        probe.join(2.0)
        refreshed = replace(entry, access_token="at-fresh", expires_at_ms=2**53)
        pool._replace_entry(entry, refreshed)
        return refreshed

    monkeypatch.setattr(pool, "_refresh_entry", _fake_refresh)
    monkeypatch.setattr(pool, "_persist", lambda **kw: None)
    return state


def test_try_refresh_current_releases_pool_lock_across_forced_single_use_refresh(monkeypatch):
    """anthropic is in the single-use set: its forced refresh takes the cross-process
    auth-store flock, so try_refresh_current must not hold the pool lock across it."""
    pool = CredentialPool("anthropic", [_anthropic_entry()])
    pool._current_id = "anthropic-1"  # a prior select() left the cursor here
    state = _install_probing_refresh(pool, monkeypatch)

    refreshed = pool.try_refresh_current()

    assert state["lock_free"] is True, (
        "try_refresh_current held the pool lock during the forced single-use "
        "refresh network window — a 401 recovery stalls every other pool consumer"
    )
    assert refreshed is not None
    assert refreshed.access_token == "at-fresh"
    assert state["calls"] == 1


def test_try_refresh_matching_releases_pool_lock_across_forced_single_use_refresh(monkeypatch):
    """The 401-recovery route (auxiliary_client resolves the failed request's entry by
    id or key hint) must not hold the pool lock across the single-use forced refresh."""
    pool = CredentialPool("anthropic", [_anthropic_entry()])
    state = _install_probing_refresh(pool, monkeypatch)

    refreshed = pool.try_refresh_matching(credential_id="anthropic-1")

    assert state["lock_free"] is True, (
        "try_refresh_matching held the pool lock during the forced single-use "
        "refresh network window — a 401 recovery stalls every other pool consumer"
    )
    assert refreshed is not None
    assert refreshed.access_token == "at-fresh"
    assert state["calls"] == 1


def test_forced_refresh_rotation_semantics_preserved(monkeypatch):
    """Exactly one forced refresh; the refreshed row is returned, merged, and adopted
    as current; the cursor points at the entry matching tried."""
    pool = CredentialPool("anthropic", [_anthropic_entry()])
    state = _install_probing_refresh(pool, monkeypatch)

    refreshed = pool.try_refresh_matching(credential_id="anthropic-1")

    assert state["calls"] == 1
    assert state["entry_ids"] == ["anthropic-1"]
    assert refreshed is not None and refreshed.id == "anthropic-1"
    current = pool.current()
    assert current is not None
    assert current.access_token == "at-fresh"


def test_try_refresh_failure_returns_none_and_keeps_matching_cursor(monkeypatch):
    """A failed forced refresh returns None; try_refresh_matching's cursor still points
    at the entry it tried (pre-fix semantics, preserved across any lock release)."""
    pool = CredentialPool("anthropic", [_anthropic_entry()])

    def _failing_refresh(entry, *, force):
        return None

    monkeypatch.setattr(pool, "_refresh_entry", _failing_refresh)
    monkeypatch.setattr(pool, "_persist", lambda **kw: None)

    assert pool.try_refresh_matching(credential_id="anthropic-1") is None
    assert pool._current_id == "anthropic-1"


def test_try_refresh_current_with_no_current_entry_returns_none(monkeypatch):
    """No cursor set: try_refresh_current resolves nothing and never refreshes."""
    pool = CredentialPool("anthropic", [_anthropic_entry()])
    state = _install_probing_refresh(pool, monkeypatch)

    assert pool.try_refresh_current() is None
    assert state["calls"] == 0
    assert state["lock_free"] is None  # the refresh never ran, so no probe fired
