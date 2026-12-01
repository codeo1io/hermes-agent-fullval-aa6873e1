"""Lock-order invariant for the turn-lease sweep's orphan predicate (rm-090).

``turn_lease_holder_is_orphaned`` runs INSIDE the store's write transaction
(``sweep_expired_turn_leases`` → ``_retire_stale_turn_lease_rows_on_conn``). Taking
``lease._lock`` there orders the write txn behind ``_interrupt_turn``, which holds
that lock across ``agent.interrupt`` → the compression-commit fence wait that needs
the same write lock: the cross-lock wait that froze every writer on the store
(assess F-1). The sweep must complete — predicate consulted, expired row retired —
while a lease lock is held indefinitely, as it is while an interrupt is in flight.
"""

from __future__ import annotations

import contextlib
import os
import sqlite3
import threading
import time
from types import SimpleNamespace

from agent.turn_facade_lease import (
    DurableTurnLease,
    register_live_turn_lease,
    turn_lease_holder_is_orphaned,
    unregister_live_turn_lease,
)
from hermes_state import SessionDB

SWEEP_DEADLINE_S = 5.0


def _fake_agent() -> SimpleNamespace:
    return SimpleNamespace(_session_turn_lease_refresh_interval=60.0)


def test_sweep_retires_expired_row_while_a_lease_lock_is_held_across_an_interrupt(tmp_path):
    path = tmp_path / "state.db"
    db = SessionDB(path)
    db.create_session("s1", source="test")
    holder = f"pid={os.getpid()}:turn=sweep-lock-order"
    assert db.try_acquire_session_turn_lease("s1", holder, ttl_seconds=300.0)
    # Backdate the row into the sweep's expired-within-grace window — the only zone where
    # the extra_dead_holder predicate is consulted.
    backdate = sqlite3.connect(path)
    backdate.execute(
        "UPDATE session_turn_leases SET expires_at = ? WHERE conversation_id = ? AND holder = ?",
        (time.time() - 10.0, "s1", holder))
    backdate.commit()
    backdate.close()

    lease = DurableTurnLease(_fake_agent(), db, "s1", holder)
    register_live_turn_lease(lease)
    try:
        # Simulate _interrupt_turn mid-interrupt: lease._lock held across the fence wait.
        with lease._lock:
            outcome = {}

            def run_sweep():
                outcome["removed"] = db.sweep_expired_turn_leases(
                    extra_dead_holder=turn_lease_holder_is_orphaned)

            sweep = threading.Thread(target=run_sweep, daemon=True)
            sweep.start()
            sweep.join(timeout=SWEEP_DEADLINE_S)
            assert not sweep.is_alive(), (
                "sweep blocked on lease._lock held across an interrupt — lock-order "
                "inversion between the write txn and the interrupt path")
            assert outcome.get("removed") == 1
    finally:
        unregister_live_turn_lease(holder)
        with contextlib.suppress(Exception):
            db.release_session_turn_lease("s1", holder)
