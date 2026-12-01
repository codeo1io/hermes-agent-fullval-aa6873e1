"""Bridge the conductor local-validation gate to this repo's canonical runner.

WHY: ``hermes-conductor`` validates broad suites through
``scripts/local_validation_gate.py``, which observes host capacity, admits a
worker budget, and exports it as ``CONDUCTOR_LOCAL_VALIDATION_WORKERS``. The
gate only ever CAPS an existing pytest-xdist ``-n`` flag (it never adds one),
and this repo dropped xdist entirely (per-file subprocess isolation via
``scripts/run_tests_parallel.py`` — see its docstring for why). A bare
``python -m pytest -q`` under the gate therefore runs SERIAL, which at ~50k
tests cannot finish inside the gate's typed 7200s bound: every recorded
full-suite receipt at scale ended in a typed timeout (the structural wall
behind the 2026-11 rejected full_tests attempts).

This conftest closes that loop with the repo's own engine: when — and only
when — the gate has admitted a budget, ``pytest_cmdline_main`` (a
firstresult hook; returning a value replaces the default in-process main)
re-execs the EXACT command through ``scripts/run_tests_parallel.py`` with
``HERMES_TEST_WORKERS`` set to the admitted budget. Without that variable the
hook returns ``None`` and pytest behaves exactly as before. The admitted cap
is honored, never exceeded: the runner is a subprocess pool, so the gate's
process-group teardown (TERM+KILL on timeout) still reaches everything.
"""

from __future__ import annotations

import os
import subprocess
import sys

_WORKERS_ENV = "CONDUCTOR_LOCAL_VALIDATION_WORKERS"
_RUNNER = "scripts/run_tests_parallel.py"

# run_tests.sh pins these for every run; replicate them so a gate-launched
# pytest matches CI determinism (the gate env is inherited, not hermetic).
_HERMETIC = {
    "TZ": "UTC",
    "LANG": "C.UTF-8",
    "LC_ALL": "C.UTF-8",
    "PYTHONHASHSEED": "0",
    "PYTHONUTF8": "1",
}


# Options that consume the following argv token as a VALUE rather than a test path.
# ``pytest -m slow`` / ``-k expr`` / ``--deselect path`` put a dashless VALUE in argv, so a
# naive dash-heuristic misread them as explicit test paths and skipped the re-exec —
# exactly the serial-7200s wall this conftest exists to close (NEW-3).
_VALUE_OPTIONS = frozenset({
    "-k", "-m", "-p", "-n", "--deselect", "--ignore", "--ignore-glob",
    "--rootdir", "--basetemp", "--cache-dir", "--maxfail", "--numprocesses",
    "--dist", "--junitxml", "--html",
})


def _argv_has_explicit_test_paths(args: list[str]) -> bool:
    """Whether argv names test paths; dashless tokens consumed as option values are not paths."""
    consume_next = False
    for arg in args:
        if consume_next:
            consume_next = False
            continue
        if arg.startswith("-"):
            # ``--opt=value`` carries its value; the next token stays inspectable.
            consume_next = "=" not in arg and arg in _VALUE_OPTIONS
            continue
        return True
    return False


def pytest_cmdline_main(config):
    admitted = os.environ.get(_WORKERS_ENV, "").strip()
    if not admitted.isdigit() or int(admitted) < 1:
        return None  # ordinary pytest run: default in-process main proceeds
    args = sys.argv[1:]
    if _argv_has_explicit_test_paths(args):
        # Explicit test paths were given: a per-file pool adds no value (each
        # file would run serially anyway) — keep the default main.
        return None
    runner = os.path.join(os.path.dirname(__file__), _RUNNER)
    # health: allow PS-P05 -- the gate env must propagate: the re-exec child honors the gate's own admitted variables (CONDUCTOR_*); a hermetic child env would drop them (NEW-2)
    env = dict(os.environ)
    env.pop(_WORKERS_ENV, None)  # per-file children must not re-enter this hook
    env["HERMES_TEST_WORKERS"] = admitted
    env.update(_HERMETIC)
    # The re-exec'd runner runs the whole battery: its deadline is the gate's
    # typed bound, enforced by process-group TERM+KILL (module docstring). A
    # local subprocess timeout would race that bound and kill a legitimate run.
    # health: allow HX006 -- deadline is the gate's process-group teardown, by design
    return subprocess.call([sys.executable, runner, *args], env=env)
