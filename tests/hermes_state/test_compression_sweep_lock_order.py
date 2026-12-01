"""The turn-lease maintenance sweep must not hold its write txn while judging the client's
``extra_dead_holder`` predicate.

The predicate (``agent/turn_facade_lease.turn_lease_holder_is_orphaned``) takes each live
lease's ``_lock``; a lease whose turn is being interrupted mid-fence holds that lock while
waiting on THIS store's write lock — so judging the predicate inside ``BEGIN IMMEDIATE``
starves every other writer of the shared state.db for the predicate's duration. The sweep
must judge its candidates outside the write txn (or under a bounded lock) and re-verify each
row inside it.
"""
from __future__ import annotations

import os
import threading
import time

from hermes_state import SessionDB


def test_sweep_write_txn_does_not_wait_on_the_extra_dead_holder_predicate(tmp_path):
    db = SessionDB(tmp_path / "state.db")
    now = time.time()
    holder = f"pid={os.getpid()}::relay-sweep-starve"
    db._execute_write(lambda conn: conn.execute(
        "INSERT INTO session_turn_leases (conversation_id, holder, acquired_at, expires_at) "
        "VALUES (?, ?, ?, ?)",
        ("conv-sweep-starve", holder, now - 400.0, now - 1.0)))  # expired, inside the sweep grace
    entered = threading.Event()
    release = threading.Event()

    def _slow_predicate(candidate_holder):
        entered.set()
        release.wait(5.0)
        return False

    result: dict = {}

    def _sweep():
        result["removed"] = db.sweep_expired_turn_leases(extra_dead_holder=_slow_predicate)

    sweeper = threading.Thread(target=_sweep, daemon=True)
    sweeper.start()
    assert entered.wait(2.0), "sweep never reached the extra_dead_holder predicate"
    # While the predicate is stuck, another writer with a short patience must still make progress.
    try:
        db._execute_write(
            lambda conn: conn.execute(
                "INSERT INTO session_turn_leases (conversation_id, holder, acquired_at, expires_at) "
                "VALUES (?, ?, ?, ?)",
                ("conv-sweep-probe", holder, now, now + 300.0)),
            patience_s=0.6)
    except Exception as exc:
        raise AssertionError(
            "a concurrent writer starved while the sweep judged extra_dead_holder inside its "
            f"write txn: {type(exc).__name__}: {exc}") from exc
    finally:
        release.set()
        sweeper.join(10.0)
    assert result.get("removed") == 0, "the predicate said False: nothing was retired"
    rows = {r["conversation_id"] for r in db._read_all("SELECT conversation_id FROM session_turn_leases")}
    assert rows == {"conv-sweep-starve", "conv-sweep-probe"}
