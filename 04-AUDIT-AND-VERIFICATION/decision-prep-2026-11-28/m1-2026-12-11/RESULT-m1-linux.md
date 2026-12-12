# RESULT: M1 review-fix stack, full Linux suite (2026-12-11)

STATUS: **NOT GREEN. 3 failed** in the full run. The POSIX-only S4 trust-check tests and the B1 sample-path test **PASSED (not skipped)**, proven in a separate targeted `-v -rA` run on the same commit.

- Tree: `m1/review-fixes` = `451ae275c22f702ee703a98319feab8c74a3ea90` (`git -C C:\Users\DELL\Downloads\jarvis-h0 rev-parse m1/review-fixes`, after RESULT-fix-delta.md reported commit 451ae27).
- Runner: `D:\jarvis-work\scripts\Invoke-CloneTests-Venv2.ps1 -SpecFile <spec> -Memory 2048` (no -IsolatedVenv; venv with system site-packages, pytest 9.1.1; no Pillow/cv2/numpy/playwright wheels). Free RAM before the runs: 3.11 GB and 3.64 GB; no VM running.
- Guest: linked clone of jarvis-cleanbase, Ubuntu 24.04.5 LTS, kernel 6.8.0-155, 2 CPUs / 2048 MB, Python 3.12.3, runs as the unprivileged user `jarvisadmin`. Clones deleted after each run; base untouched; runner.log "hash verification PASS for 2 guest output files" and "=== end" for both runs.

## 1. Full run (spec D:\jarvis-work\m1\m1-revfix-451ae27.spec.json, label m1-revfix-451ae27, run "full", args `--continue-on-collection-errors -rs -rfE`)
- **3 failed, 4570 passed, 187 skipped, 25 deselected, 2 xfailed, 8 warnings in 1125.07 s.** Driver 10:51:35Z to 11:10:27Z, pytest rc=1.
- Log: `D:\jarvis-work\linux-runs\m1-revfix-451ae27\out\revfix-full.txt`, sha256 `65ffd58771f2d8ba5f4b9d5f268e060795c9515d9d5e8aef850ad011f2cc7e3f` (SHA256SUMS.txt). Skip reasons are not itemized (the later `-rfE` overrides `-rs`).
- Failures (every one):
  1. `tests/platform/daemon/test_controller_reap_s1.py::test_standalone_api_construction_and_authorization_reap_nothing` - line 58 `assert sandbox.controller_id() != sandbox.DAEMON_CONTROLLER` -> `AssertionError: assert 'daemon' != 'daemon'`. **Order-dependent:** it PASSED in the targeted run (section 2). The process-global controller id was already `daemon` when this test ran in the full suite (state left by an earlier test), so the test or its fixture does not reset `sandbox` controller state.
  2. `tests/platform/workspace/test_approved_repos_p4f2.py::test_no_registry_approves_nothing` - line 77 `assert ar.approved_entries() == ([], [])` -> got `([], ['registry file /tmp/pytest-of-jarvisadmin/pytest-0/test_no_registry_approves_noth0/j/etc/approved_repos.json is unsafe (directory /tmp is world-writable): ignored, it approves nothing'])`.
  3. `tests/platform/workspace/test_approved_repos_p4f2.py::test_relative_entries_are_ignored` - line 125 `assert entries == [] and "not an absolute path" in problems[0]` -> `problems[0]` is the same "registry file ... is unsafe (directory /tmp is world-writable): ignored, it approves nothing" message.
  - Failures 2 and 3 **reproduce** in the targeted run. Reading of the evidence (not a code change): these two p4f2 tests are not pinned to `ar.POSIX=False` (the four other data-file tests are, lines 92/100/109/437), and their `/etc/jarvis` stand-in lives under `/tmp`, which is world-writable, so the S4 POSIX trust check reports the stand-in file as unsafe. Approvals are still zero in both (fail closed); the tests fail on the extra problem message. They are test expectations written for Windows; they need a fix (pin POSIX=False or expect the problem line) and a re-run. No containment denial or other failure appears.

## 2. Targeted run (spec D:\jarvis-work\m1\m1-revfix-451ae27-t.spec.json, label m1-revfix-451ae27-t, args `-v -rA` + 4 files)
- Files: `tests/platform/workspace/test_approved_repos_s4.py`, `tests/deploy_nightshift/test_nightshift_host_scripts.py`, `tests/platform/workspace/test_approved_repos_p4f2.py`, `tests/platform/daemon/test_controller_reap_s1.py`.
- **2 failed, 128 passed, 8 skipped in 30.09 s.** Log `D:\jarvis-work\linux-runs\m1-revfix-451ae27-t\out\revfix-targeted.txt`, sha256 `64f15e79bff6dddd2ea7f9c38a07ac7ec4c93725507d4b56c985fe3d7da99702`.
- **S4 POSIX trust checks: all 9 tests in `test_approved_repos_s4.py` PASSED**, including the four `@POSIX_ONLY` ones:
  `test_posix_a_file_not_owned_by_root_is_ignored_and_reported`, `test_posix_a_symlinked_registry_file_is_rejected`, `test_posix_trusted_file_accepted_only_when_not_daemon_replaceable`, `test_posix_invalid_trusted_file_contributes_zero_approvals` (plus `test_posix_daemon_written_data_file_approves_nothing`, `test_posix_add_and_remove_helpers_refuse_and_write_nothing`, `test_posix_env_approvals_still_work`, `test_module_check_command_exit_codes`, `test_windows_data_file_is_labelled_advisory`).
- **B1 sample-path test PASSED:** `test_documented_sample_path_clears_the_deny_list_and_the_old_one_does_not`; also PASSED `test_clone_under_the_new_root_is_refused_until_registered_and_old_root_stays_denied`, all 6 `test_ns_submit_reads_the_id_from_stdout_only` cases (B2), and all 17 `test_ac7_git_cross_check` cases including `released-patch-symlink` (skipped on Windows, ran here), `released-wrong-base`, `released-patch-not-applicable`, `released-empty-agree`, `released-bad-branch`.
- All 3 `test_controller_reap_s1.py` tests PASSED (failure 1 above is order-dependent).
- Skipped 8: `test_nightshift_host_scripts.py:209`, `:230`, `:239` (x6) "no powershell/pwsh on this host".
- Failed 2: the same two p4f2 tests as above.

## 3. Verdict for the PR
- Linux on 451ae27 is **red: 3 failures, all test-side** (one order-dependent global-state leak in a test, two Windows-only test expectations); no failure in product safety code was observed, but the stack is not green until they are fixed and re-run.
- REVIEW-M1-fixes finding 2 condition "POSIX S4 and sample-path tests passed, not skipped": **met** (section 2). Condition "0 failed": **not met**.
- Nothing pushed; no code changed by this agent.
