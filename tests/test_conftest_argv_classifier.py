"""Behavior contract for the gate conftest's argv classifier (assess NEW-3).

Filter-shaped gate invocations (``pytest -m slow``, ``-k expr``, space-form
``--deselect path``) put a dashless VALUE token in argv; the old
``any(not a.startswith("-"))`` heuristic read those as explicit test paths and
skipped the parallel re-exec, reproducing the serial 7200s wall the conftest
exists to close.
"""

from conftest import _argv_has_explicit_test_paths


def test_bare_and_flag_only_runs_have_no_explicit_paths() -> None:
    assert not _argv_has_explicit_test_paths(["-q"])
    assert not _argv_has_explicit_test_paths([])


def test_value_taking_options_do_not_count_as_paths() -> None:
    for args in (
        ["-m", "slow"],
        ["-k", "credential_pool"],
        ["--deselect", "tests/foo.py::test_x"],
        ["--ignore", "tests/slow"],
        ["-q", "-m", "not windows", "--maxfail", "3"],
    ):
        assert not _argv_has_explicit_test_paths(args)


def test_equals_form_carries_its_own_value() -> None:
    # ``--deselect=path`` consumes nothing; the NEXT token is a real path.
    assert _argv_has_explicit_test_paths(["--deselect=path", "tests/other.py"])


def test_attached_short_value_forms_are_single_tokens() -> None:
    assert not _argv_has_explicit_test_paths(["-n4", "-q"])


def test_explicit_paths_are_detected() -> None:
    assert _argv_has_explicit_test_paths(["tests/agent", "-q"])
    assert _argv_has_explicit_test_paths(["tests/a.py", "tests/b.py"])
    assert _argv_has_explicit_test_paths(["-q", "tests/a.py"])
