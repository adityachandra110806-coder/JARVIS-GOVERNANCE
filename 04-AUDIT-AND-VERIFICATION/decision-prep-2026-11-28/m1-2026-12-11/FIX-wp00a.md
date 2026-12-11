# FIX wp00a (Phase 2, Decision 45): REVIEW-wp00a findings

Worktree `D:\jarvis-work\m1\wp00a`, branch `fix/p4-containment4-linux`. Not pushed, not merged.

## Commit
- `4df8364` fix(platform): REVIEW-wp00a fixes - excuse sim F17/F19/F25 only for a missing pytest (Decision 45)
  (on top of `b8a579d`)

## Findings
| # | Severity | Status | What |
|---|---|---|---|
| 1 | SHOULD-FIX | DEFERRED to Phase 4 (lead) | venv-based Linux clone runner. Not written, as instructed. The 14 isolated-pytest tests stay "skipped on clone, unproven on Linux". |
| 2 | SHOULD-FIX | FIXED | Sim F17/F19/F25 are excused only for a pytest-missing failure (details below). |
| 3 | NIT | FIXED | "WHAT THIS DOES NOT DO" docstring now names `_STDLIB_EXT_ALLOWED_POSIX` too. Test added. |
| 4 | NIT | FIXED (verified by test, reworded) | The comment now says "OBSERVED, not read from the CPython source" and names the test. |
| 5 | NIT | DEFERRED (lead) | `/usr` read root on Linux: register as a finding; not a fix for this WP. |

### Finding 2 in detail
Files: `tests/platform/sim/test_sim_runall_p7.py`, `jarvis_platform/sim/scenarios.py`.
- Before: on a host where `python -I` cannot import pytest, any failure of F17/F19/F25 was skipped.
- The scenario evidence did not carry the cause at all (I reproduced the condition on Windows:
  the rows only said "rc=1" / "tests still failing"). So `scenarios.py` gained
  `note_pytest_failures()`: for each failed contained-pytest call it adds an evidence note with the
  return code, the exception summary lines and an output tail. Evidence only; no verdict changes.
- Now a scenario is excused only when ALL hold:
  1. the host cannot import pytest in isolated mode (`isolated_pytest_ok` False);
  2. every failed pytest call's note has `ImportError: No module named pytest` in its exception
     summary lines (not only in the free-text tail);
  3. every failed check is on a per-scenario list of checks that depend on that pytest run
     (F17: only the `pytest --version` check, so the git and pip checks stay asserted;
     F25: "roles ran in order" and the approvals check stay asserted);
  4. the scenario did not raise.
- The report test now requires `fail == number of excused rows` (it was `fail <= 3`).

## Tests (Windows, Python 3.12.10, from `01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\fix-wp00a`)
Command:
`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp00a\bt4 -rs tests/platform/sim/test_sim_runall_p7.py tests/platform/tools1/test_containment_linux_p4.py tests/platform/tools1/test_containment_p4.py tests/platform/tools1/test_containment_review2_p4.py tests/platform/tools1/test_containment_review4_p4.py`
Result: **150 passed, 6 skipped, 0 failed** (all 6 skips are POSIX-only reasons or "session already runs from a venv").

New tests:
- `test_pytest_missing_failure_is_excused_only_on_a_host_without_isolated_pytest` (3 cases).
- `test_any_other_failure_is_not_excused_even_without_isolated_pytest` (9 cases).
  Fails without the fix: run against the old rule (temporary file, deleted), **8 of 9 failed**
  (the 9th is a non-pytest scenario the old rule also refused).
- `test_scenarios_report_the_missing_pytest_cause_when_python_I_cannot_import_it`: end to end.
  Runs F17/F19/F25 from a `python -m venv --without-pip` venv with pytest reachable only through
  PYTHONPATH (the clean-clone condition). All three FAIL and are recognised as pytest-missing only.
  Passed on Windows (not skipped). Takes about 60 s. Without the scenario notes it fails.
- `test_a_hook_error_at_interpreter_teardown_is_discarded_by_cpython` (finding 4): the hook sees
  `cpython.PyInterpreterState_Clear` and raises; exit code 0, no traceback.
- `test_honest_limits_section_names_both_extension_allowlists` (finding 3).

## Not done / limits
- **Nothing was run on Linux** in this phase (no clone runner, as instructed). Unproven there:
  - that the pytest-missing note carries the `ImportError` line on Ubuntu. The helper lists the
    exception lines separately because apport adds refusal lines after the traceback, but if the
    tool output is cut before that line, F17/F19/F25 will FAIL on the clone instead of skipping.
    That is the safe direction (never a false pass), but the lead should expect it as a possibility.
  - the teardown test on Linux 3.12.3 (verified on Windows 3.12.10 only).
- The CPython claim is verified by behaviour, not by reading the source.
- Seen, not changed (out of scope): F17's check "pytest printed its version" is weak. It passes
  when pytest is missing, because the error text contains the word "pytest".
- No gate, allowlist or refusal changed. `_containment_boot.py` changes are comment/docstring only.
- The pip-less venv used for probing is at `D:\jarvis-work\m1\pt\fix-wp00a\venv` (scratch; can be deleted).
