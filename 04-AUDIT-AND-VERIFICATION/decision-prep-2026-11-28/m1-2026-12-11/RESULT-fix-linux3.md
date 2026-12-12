# RESULT: fix for the 3 Linux-only test failures on 451ae27 (2026-12-11)

STATUS: fixed on both branches. Only test files changed; no production code. Windows runs are green. **Not yet re-run on Linux.**

## Commits
- `m1/review-fixes` (worktree D:\jarvis-work\m1\revfix): **5d5a40d0cefe5078ae9a0a7fc9a64cac645be575** (parent 451ae27)
- `b6r1/integration` (worktree D:\jarvis-work\b6r1\integ): **c5799d941aa37ba01144e741fd4ec66652adcfd9** = `cherry-pick -x 5d5a40d` onto 89799f6. I cherry-picked only after `status --porcelain` came back clean: the other fixer's WP-C commit 89799f6 had landed by then. There were no conflicts.
- Trailer: "Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed)." + Co-Authored-By. Nothing pushed.

## Cause and fix for each test
1. `tests/platform/daemon/test_controller_reap_s1.py::test_standalone_api_construction_and_authorization_reap_nothing`
   - Cause: the `world` fixture did `monkeypatch.setattr(sandbox, "_controller", sandbox._controller)`. That saves whatever value is current and does not reset it. The sandbox controller id is shared by the whole process. Any earlier test in the same process that ran JarvisDaemon.start() / `set_controller(DAEMON_CONTROLLER)` without restoring it leaves the id at `'daemon'`, so this test starts already at `'daemon'`. That is why it failed only in the full suite.
   - Fix: the fixture now sets `sandbox._controller` to the module's own default `f"proc-{os.getpid()}"`, which is what a fresh standalone process has. monkeypatch restores the old value afterwards. The fixture also asserts this starting value is not DAEMON_CONTROLLER. The test's assertion at line 58 is unchanged, so it still proves that standalone construction and authorization do not take the daemon role.
   - Proof on Windows: a scratch test that calls `sandbox.set_controller("daemon")` ran first, then this file. All 4 passed. The scratch file was deleted afterwards. I did not identify which earlier test leaks the id (no test under tests/ calls set_controller directly, so it is probably one of the tests that start a daemon). This fix makes this file safe from that leak.
2. and 3. `tests/platform/workspace/test_approved_repos_p4f2.py::test_no_registry_approves_nothing` / `::test_relative_entries_are_ignored`
   - Cause: on POSIX, `approved_entries()` reads the `/etc/jarvis` stand-in (`ar.ETC_DIR` = `<tmp>/j/etc`) through the S4 trust check. That check walks every directory above the file before it tests whether the file exists. `/tmp` is world-writable (and the temp tree is not owned by root), so it adds the line "registry file .../j/etc/approved_repos.json is unsafe (...): ignored, it approves nothing" even though there is no file. This is correct fail-closed behaviour in the product code. The tests expected the Windows result (no problems / the relative-entry line as `problems[0]`).
   - Choice: assert the expected line on POSIX rather than pin `ar.POSIX=False`. Neither test is about the data file, so pinning would stop them testing the POSIX code path, which is the platform Linux runs on. A new helper, `without_standin_trust_problem(env, problems)`:
     - On POSIX it allows at most one problem line, and that line must match exactly `registry file <env.etc>/approved_repos.json is unsafe (` ... `): ignored, it approves nothing`.
     - It returns the other problems.
     - On Windows it returns the list unchanged.
     - It also works if the walk reports no problem at all, for example when the tests run as root.
   - No-registry test: still requires `entries == []` and NO other problem, and it still checks the NOT_APPROVED refusal text.
   - Relative-entries test: the old check was `"not an absolute path" in problems[0]`. It now requires that the remaining problems are exactly one line and that line contains "not an absolute path", which is slightly stricter.

## Tests (Windows, TMP/TEMP=D:\jarvis-work\m1\pt\revfix4)
- revfix: the two changed files (all 3 failing tests are in them): 44 passed, 2 skipped. `tests/platform/daemon` + `tests/platform/workspace`: 268 passed, 11 skipped, 0 failed (134 s).
- integ (c5799d9): the two changed files: 44 passed, 2 skipped.
- Still needed: a Linux re-run (only the targeted 2-file run is needed, plus ideally the full suite) to confirm on POSIX. I cannot exercise the POSIX branch of the helper on Windows.

## Files
- 01-CORE-ENGINE/tests/platform/daemon/test_controller_reap_s1.py
- 01-CORE-ENGINE/tests/platform/workspace/test_approved_repos_p4f2.py
