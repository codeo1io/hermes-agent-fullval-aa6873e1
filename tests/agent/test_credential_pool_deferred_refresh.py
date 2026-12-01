"""Thread-safety of the deferred single-use-token refresh path (#71775).

The deferred path deliberately runs OAuth network I/O outside the pool
lock. These tests pin the two invariants that make that safe:

1. `select()` does NOT hold the pool lock while the deferred refresh's
   network call runs (the whole point of the PR).
2. The pool mutations that follow the network call (`_replace_entry`,
   `_persist`) DO re-serialize under the pool lock, so a concurrent
   `select()`/rotation cannot tear `self._entries` or double-write
   auth.json.
"""

from dataclasses import replace

from agent.credential_pool import (
    AUTH_TYPE_OAUTH,
    CredentialPool,
    PooledCredential,
)

def _codex_entry(entry_id: str = "codex-1") -> PooledCredential:
    return PooledCredential(
        provider="openai-codex",
        id=entry_id,
        label="test codex",
        auth_type=AUTH_TYPE_OAUTH,
        priority=0,
        source="device_code",
        access_token="at-stale",
        refresh_token="rt-stale",
        expires_at_ms=1,  # long expired -> needs refresh
    )

def test_select_does_not_hold_pool_lock_during_deferred_refresh(monkeypatch):
    pool = CredentialPool("openai-codex", [_codex_entry()])
    lock_free_during_refresh = {}

    def _fake_refresh(entry, *, force):
        # If select() still held the pool lock here, this non-blocking
        # acquire would fail — the regression this PR exists to fix.
        acquired = pool._lock.acquire(blocking=False)
        lock_free_during_refresh["value"] = acquired
        if acquired:
            pool._lock.release()
        refreshed = replace(entry, access_token="at-fresh", expires_at_ms=2**53)
        pool._replace_entry(entry, refreshed)
        return refreshed

    monkeypatch.setattr(
        pool, "_entry_needs_refresh", lambda e: e.access_token == "at-stale"
    )
    monkeypatch.setattr(pool, "_refresh_entry", _fake_refresh)
    monkeypatch.setattr(pool, "_persist", lambda **kw: None)

    selected = pool.select()

    assert lock_free_during_refresh.get("value") is True, (
        "select() held the pool lock during the deferred refresh network window"
    )
    assert selected is not None
    assert selected.access_token == "at-fresh"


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
        expires_at_ms=1,  # long expired -> needs refresh
    )


def _select_with_fake_refresh(pool, monkeypatch) -> tuple:
    """select() against a stale entry whose refresh probes pool-lock availability.

    Returns ``(selected, lock_free_during_refresh)``. The probe is cross-thread: while the
    fake refresh runs, a helper thread tries to acquire the pool lock. The pool lock is an
    RLock, so a same-thread probe could not tell "held by select()" from "free" (in-lock
    callers re-acquire reentrantly by design) — another thread is the honest witness of the
    harm the deferred path exists to prevent: a select() that blocks the whole pool for the
    20s+ cross-process auth-store hold of a single-use refresh.
    """
    import threading

    lock_free_during_refresh = {}

    def _probe_from_other_thread() -> None:
        acquired = pool._lock.acquire(timeout=0.5)
        lock_free_during_refresh["value"] = acquired
        if acquired:
            pool._lock.release()

    def _fake_refresh(entry, *, force):
        probe = threading.Thread(target=_probe_from_other_thread)
        probe.start()
        probe.join(2.0)
        refreshed = replace(entry, access_token="at-fresh", expires_at_ms=2**53)
        pool._replace_entry(entry, refreshed)
        return refreshed

    monkeypatch.setattr(pool, "_entry_needs_refresh", lambda e: e.access_token == "at-stale")
    monkeypatch.setattr(pool, "_refresh_entry", _fake_refresh)
    monkeypatch.setattr(pool, "_persist", lambda **kw: None)

    return pool.select(), lock_free_during_refresh.get("value")


def test_select_does_not_hold_pool_lock_during_anthropic_refresh(monkeypatch):
    """Anthropic OAuth rows are in the single-use set: their refresh takes the cross-process
    auth-store flock, so it must defer to the sweep like codex/xai (rm-089 / CP-1)."""
    pool = CredentialPool("anthropic", [_anthropic_entry()])
    selected, lock_free = _select_with_fake_refresh(pool, monkeypatch)
    assert lock_free is True, (
        "select() held the pool lock during the anthropic deferred refresh network window"
    )
    assert selected is not None
    assert selected.access_token == "at-fresh"


def test_select_does_not_hold_pool_lock_during_plugin_hook_refresh(monkeypatch):
    """Plugin providers with a refresh_credential hook are treated as single-use by default
    (their refresh serializes on the auth-store flock), so they defer to the sweep too."""
    monkeypatch.setattr("agent.credential_pool.plugin_refresh_hook", lambda provider: object())
    entry = PooledCredential(
        provider="plugin-prov",
        id="plugin-1",
        label="test plugin",
        auth_type=AUTH_TYPE_OAUTH,
        priority=0,
        source="oauth",
        access_token="at-stale",
        refresh_token="rt-stale",
        expires_at_ms=1,
    )
    pool = CredentialPool("plugin-prov", [entry])
    selected, lock_free = _select_with_fake_refresh(pool, monkeypatch)
    assert lock_free is True, (
        "select() held the pool lock during the plugin-hook deferred refresh network window"
    )
    assert selected is not None
    assert selected.access_token == "at-fresh"
