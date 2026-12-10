# B6 rebase branch: the Linux-only failures (2026-12-10)

Branch: fix/b6-rebase-1210 (worktree D:\jarvis-work\pr-ready\b6), HEAD b01ed87.
Verdict: **this is the test environment only. It is not a regression. No code was changed and no commit was made.**

## Symptom

The Linux run at 074eaab (label b6fix-f102s2-1210) gave 35 failed / 9 errors. Master gave 3 failed / 9 errors. The new failures are all in tests that start a child `python3` process, and every one of them failed with:

    ModuleNotFoundError: No module named 'pytest'

That error is raised inside the child process. The parent process only sees the child's wrong exit code: `assert 1 == 78` or `assert 1 == 0`.

## Root cause

- The offline runner `D:\jarvis-work\scripts\Invoke-CloneTests.ps1` does not install pytest into the guest's Python. It copies pytest into `~/pydeps` and makes it visible only through `PYTHONPATH=$HOME/pydeps` (runner lines 9-11 and 124).
- The tests below start the child process with PYTHONPATH **replaced** by the engine root. The child then cannot see `~/pydeps`.
  - `01-CORE-ENGINE/tests/test_cp0708_maintenance.py:33`: `env = {**os.environ, "PYTHONPATH": str(ENGINE)}`
  - `01-CORE-ENGINE/tests/test_cp0708_interlock.py:126`: same pattern
  - `01-CORE-ENGINE/tests/test_bootstrap_state_paths.py:539`: `child["PYTHONPATH"] = str(ENGINE_ROOT)`
- The child code imports pytest:
  - `01-CORE-ENGINE/tests/_cp0708_service_worker.py:168`: `from pytest import MonkeyPatch`
  - `test_bootstrap_state_paths.py`: the probe scripts import pytest at lines 547 and 567, for `pytest.MonkeyPatch()` in `emulate(...)`
- The earlier #83 Linux evidence ran on the Gate B VM with `/srv/jarvis/venv`. pytest is installed in that venv's site-packages, so replacing PYTHONPATH there was harmless (see wave5-2026-12-07/B6-EVIDENCE-1208 blocks: `/srv/jarvis/venv/bin/python`). The two runs did not test under the same conditions.
- Master shows none of this only because master has none of these test files.

## Bisect (Linux, offline runner, only the failing test files)

Run A, label `b6bisect-1210`: the runner unchanged (pytest only on PYTHONPATH).

Run B, label `b6bisect-us-1210`: a copied runner, `D:\jarvis-work\scripts\Invoke-CloneTests-UserSite.ps1`. It is identical to Run A except that the same pydeps tar is also unpacked into the guest's user site, `~/.local/lib/python3.12/site-packages`. Child processes whose PYTHONPATH is replaced can then still import pytest. No network, no sudo, and no change to the repository.

Files run: cp0708_maintenance + cp0708_interlock + bootstrap_state_paths. At b4a6a1e only the two cp0708 files were run, because test_bootstrap_state_paths.py does not exist there.

| Group (count) | b4a6a1e | 324fe5f | 0bf5eda | 074eaab | b01ed87 | All commits, Run B |
|---|---|---|---|---|---|---|
| maint: fresh_process_refuses_each_db_damage (8) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| maint: witness_damage_refuses_valid_armed_db (5) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| maint: independent_trip_sinks (5) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| maint: legacy_migration_starts_pending_tripped (3) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| maint: maintenance_boundaries_keep_fresh_process_halted (2) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| interlock: ordered_halt_fallback_and_fresh_launcher (6) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| interlock: exit_78_has_no_clean_marker (1) | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| bsp: cross_cwd_relative_halt_refused_absolute_halt_halted (1) | n/a (file absent) | FAIL | FAIL | FAIL | FAIL | pass |
| bsp: module_entry_point_status_in_enrolled_fixture (1) | n/a | n/a (test added in 074eaab) | n/a | FAIL | FAIL | pass |

Pytest summary lines (copied from the output):

- Run A
  - b4a6a1e: 30 failed, 84 passed in 31.12s
  - 324fe5f: 31 failed, 154 passed in 38.59s
  - 0bf5eda: 31 failed, 154 passed in 38.63s
  - 074eaab: 32 failed, 160 passed in 43.62s
  - b01ed87: 32 failed, 161 passed in 54.66s
- Run B
  - b4a6a1e: 114 passed in 122.94s (0:02:02)
  - 324fe5f: 185 passed in 120.83s (0:02:00)
  - 0bf5eda: 185 passed in 116.65s (0:01:56)
  - 074eaab: 192 passed in 112.15s (0:01:52)
  - b01ed87: 193 passed in 109.29s (0:01:49)

How this explains the numbers:

- The original #83 commit (b4a6a1e) fails the same 30 cp0708 tests in Run A as the rebased branch does.
- The failure count goes up only because the merges and 074eaab add more tests that start child processes. 324fe5f adds the cross-cwd test from #81. 074eaab adds the module-entry test.
- Once pytest can be imported in the child process, every commit passes every test in these files. That includes the fresh-process / exit-78 halt checks, which run end to end.

The 9 errors at 074eaab/master (numpy, Pillow, cv2, playwright) are the known offline-dependency gaps. They are outside these files and were ignored, as instructed.

## Fix or no fix

**No fix.**

- The failures appear at the original #83 commit under the same conditions, and they disappear at every commit once the child interpreter can import pytest. The merge and review-fix commits did not cause them.
- No production file is involved. The pytest import is in test-only worker and probe code.
- Changing the tests to keep the parent's PYTHONPATH would only be a convenience for the runner. It would also change the tests' controlled child environment, so it is not worth doing just for this.

Recommendation for future offline runs: use the UserSite variant of the runner, or a guest venv like the one on Gate B, for any suite that starts child processes.

## Windows kernel suite at b01ed87

Command: `python -m pytest -q --ignore=tests/platform -p no:cacheprovider --basetemp D:\jarvis-work\scratch\b6linux-tmp\win`, run from 01-CORE-ENGINE.

    FAILED tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]
    FAILED tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[sub/AUX:]
    2 failed, 2551 passed, 28 skipped, 21 deselected, 26 xfailed in 421.00s (0:07:01)

Only the 2 F-122 AUX failures, which are allowed. 2551 passed, the same as the baseline.

## Artifacts

- Run outputs: D:\jarvis-work\linux-runs\b6bisect-1210\out\ and D:\jarvis-work\linux-runs\b6bisect-us-1210\out\ (runner.log and SHA256SUMS.txt are in each run folder). The clones were deleted by the runner.
- Specs: D:\jarvis-work\scratch\b6linux-specs\b6bisect-1210.json and b6bisect-us-1210.json. The Windows output is in win-kernel.txt in the same folder.
- New runner copy: D:\jarvis-work\scripts\Invoke-CloneTests-UserSite.ps1. The original runner was not edited.
