STATUS: FINAL
Worker: Claude implementation worker (no Codex). Date: 2026-12-09.
Authority: owner decision Aditya 2026-12-09 "register High + fix"; scope = COUNCIL-halt-parent-fix-scope-1209-r1 (binding).
Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed).

# W-f146-impl-1209-r1: F-146 HALT-parent fail-closed

## 1. Commit
- Branch `fix/halt-parent-fail-closed`, worktree `D:\jarvis-work\wave5-2026-12-07\wt-halt-parent`, base master `aec1c87`.
- Commit **`e0ca96b`**, LOCAL ONLY. Not pushed, no PR.
- Diff stat:
  ```
  01-CORE-ENGINE/core/safety.py            |  81 ++++++--
  01-CORE-ENGINE/tests/test_halt_parent.py | 328 +++++++++++++++++++++++++++++++
  2 files changed, 398 insertions(+), 11 deletions(-)
  ```
- `safety.py` hunks (`git diff -U0`), all inside ruling section 3:
  - `@@ -21 +21,4` module docstring item 2 (FAIL-CLOSED): the one permitted docstring paragraph
  - `@@ -44,0 +48` `import stat`
  - `@@ -130 +134,32` the FileNotFoundError branch of `status()`
  - `@@ -202 +237,9`, `@@ -213 +256,22`, `@@ -215,0 +280`, `@@ -219,7 +284` `enforcement_report()`
  - Not touched: `trip()`, `__init__`, the DB read in `status()`, the latch block, the DB stat logic in `enforcement_report()`, and the public API (no new method; one new dict key `halt_dir_exists`, which the ruling requires).
- No existing test or fixture was edited, and none was needed.

## 2. Behaviour as implemented
- B1: after `os.stat(halt)` raises FileNotFoundError, the code calls `os.lstat(halt)`.
  - lstat succeeds -> FAIL_CLOSED, detail `halt path exists but does not resolve (dangling symlink?): <path>`.
  - lstat raises any other Exception -> FAIL_CLOSED (`cannot lstat halt file: <exc>`).
  - lstat raises FileNotFoundError -> the code stats `parent = dirname(halt) or os.curdir`.
    - Any Exception -> FAIL_CLOSED, detail `halt directory missing or unreadable: <parent>: <exc>`.
    - Parent is not a directory (`S_ISDIR` False) -> FAIL_CLOSED, detail `halt directory is not a directory: <parent>`.
  - Otherwise there is no halt-file source.
- B2: unchanged. A present halt file gives HALT_FILE. Other first-stat OSError fails closed. DB and latch logic are as before.
- B3: `os_enforced = isabs(halt) and halt_dir_exists and not os.access(parent, W_OK)`.
  - Any stat error makes `halt_dir_exists` False.
  - The `or "/"` fallback is removed.
  - New key `halt_dir_exists`. All existing keys are kept.
  - ADVISORY verdicts name the cause: "halt path not absolute", "halt directory does not exist or is not a directory", or the existing writable text.
- B4: the fix only adds fail-closed outcomes. The DB stat logic is unchanged.

## 3. Before/after test evidence (Windows, Python 3.12.10)
`tests/test_halt_parent.py` has 19 tests: ruling tests 1-14 by their binding names, plus `test_dangling_halt_symlink_fails_closed_monkeypatched`, `test_parent_not_a_directory_fails_closed_real_fs` and `test_report_keeps_existing_keys`.

Before the fix, on unmodified `aec1c87` `safety.py` (`D:\jarvis-scratch\f146-mut\before.txt`): **14 failed, 1 passed, 4 skipped**.
- Passed: only the control `test_existing_parent_absent_halt_is_armed`.
- Failed:
  - missing_parent_dir
  - mistyped_parent (the repro: status read `armed`)
  - dangling_halt_symlink_monkeypatched
  - parent_stat_permission_error
  - parent_not_a_directory
  - parent_not_a_directory_real_fs (a Windows real-filesystem repro)
  - lstat_other_error
  - report_missing_parent
  - report_relative_halt
  - report_parent_stat_error
  - report_enforced_only_for_existing_unwritable_dir (KeyError `halt_dir_exists`)
  - report_keeps_existing_keys
  - preflight_blocks_on_missing_halt_parent
  - missing_parent_latches
- Skipped: the 4 real-symlink tests. `os.symlink` raised WinError 1314 because this host lacks the symlink privilege.

After the fix (`after.txt`), `test_halt_parent.py` + `test_h0.py` + `test_bootstrap.py`: **126 passed, 5 skipped** (the 4 symlink skips above plus 1 existing test_h0 symlink skip).

## 4. Mutation table
All 10 variants were killed. The driver is `D:\jarvis-scratch\f146-mut\mutate.py`. It mutates only the scratch copy `D:\jarvis-scratch\f146-mut\tree\core\safety.py` and restores it afterwards (restored: True). Output: `mutations.txt`.

| Mutation | Killing test(s) | Result |
|---|---|---|
| M1 delete lstat/dangling branch | test_dangling_halt_symlink_fails_closed_monkeypatched (real-symlink test 3 skipped on Windows) | KILLED |
| M2 delete parent check | test_missing_parent_dir_fails_closed, test_mistyped_parent_hides_operator_halt_no_longer (+ parent_stat_permission_error, parent_not_a_directory x2, preflight, latches) | KILLED |
| M3 drop S_ISDIR | test_parent_not_a_directory_fails_closed (monkeypatched) + _real_fs | KILLED |
| M4 parent stat OSError treated as absent | test_parent_stat_permission_error_fails_closed (+ missing_parent, mistyped, preflight, latches) | KILLED |
| M5 catch only FileNotFoundError on parent | test_parent_stat_permission_error_fails_closed | KILLED |
| M6a drop isabs | test_report_relative_halt_not_enforced | KILLED |
| M6b restore `or "/"` + drop isabs | test_report_relative_halt_not_enforced | KILLED |
| M7 drop existence check in report | test_report_missing_parent_not_enforced (+ report_parent_stat_error, preflight) | KILLED |
| M8 report stat error treated as directory | test_report_parent_stat_error_not_enforced (+ report_missing_parent, preflight) | KILLED |
| M9 invert to os_enforced = can_write | test_report_enforced_only_for_existing_unwritable_dir (+ report_keeps_existing_keys) | KILLED |

## 5. Full hermetic suite (Windows; `python -m pytest -q -p no:cacheprovider --basetemp=...` from 01-CORE-ENGINE)
| Tree | Result | Failures |
|---|---|---|
| Base master `aec1c87` (detached worktree `D:\jarvis-scratch\f146-base`, removed afterwards) | 2 failed, 2023 passed, 16 skipped, 21 deselected, 26 xfailed | `test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]`, `[sub/AUX:]` (F-122 pair) |
| Branch `e0ca96b` | 2 failed, 2038 passed, 20 skipped, 21 deselected, 26 xfailed | the same two F-122 tests only |

The branch adds 19 tests: 15 pass and 4 skip. No new failure. Logs: `D:\jarvis-scratch\f146-mut\suite-base.txt`, `suite-branch.txt`.

## 6. Taint scan (`python -m tools.interpreter_trace .`)
- Base: `CRITICAL: 0   HIGH: 10   total: 15`.
- Branch: `CRITICAL: 0   HIGH: 10   total: 15`.
- The two outputs are byte-identical (Compare-Object: 0 differences). No CRITICAL and no new HIGH.

## 7. Deviations
None.

## 8. What Linux must verify (director runs it; WSL2 / hermetic CI / disposable VM clone, never jarvis-gateb2)
1. Run the full hermetic suite on the base and on `e0ca96b`. The failure lists must match. Allowed: the F-122 POSIX XPASS `test_write_file_through_a_regular_file_raises_the_dispatcher_error`, and F-138 `test_hardlink_check_and_write_are_bound_to_the_same_descriptor` on pytest 9.2 only.
2. These 4 tests must RUN (not skip) and PASS on Linux:
   - `test_dangling_halt_symlink_fails_closed`
   - `test_dangling_parent_symlink_fails_closed`
   - `test_halt_symlink_to_file_is_halt_file_source`
   - `test_symlinked_parent_to_real_dir_is_armed`
3. Re-run M1, M3 and M4 on Linux. M1 must also be killed by the real `test_dangling_halt_symlink_fails_closed`.
4. Check `test_parent_not_a_directory_fails_closed_real_fs` on Linux. It should reach FAIL_CLOSED through the existing NotADirectoryError branch, so it passes before and after the fix (Windows reaches it through the new S_ISDIR check).
5. Optional: run as an unprivileged user with a real root-owned 0755 halt dir. `enforcement_report()["os_enforced"]` must be True only when that dir exists. With a mistyped dir, preflight must show `kill_switch_os_enforced` False and a "kill switch halted" blocker.
6. Run the taint scan on Linux: no CRITICAL and no new HIGH compared with base.

## 9. Carryover note for PR #49 (draft text for this PR body)
I read #49 (`fix/b6-killswitch-cp0708` @ `80c9f5c`, `core/safety.py` + `core/safety_binding.py`) read-only. Findings:
- **Missing anchor directory:** #49 already fails closed.
  - `status()` checks HALT via `binding.pin_directory(binding.ANCHOR)`. That opens each component with `O_DIRECTORY|O_NOFOLLOW`, so a missing `/etc/jarvis` raises FileNotFoundError. The `except Exception` there turns it into FAIL_CLOSED ("cannot verify protected HALT").
  - The anchor is a fixed constant, `/etc/jarvis`. A `JARVIS_HALT_FILE` that differs from the manifest is a BindingError, which latches. So the mistyped-parent case cannot arise.
  - `enforcement_report()` sets `os_enforced` True only after `pin_directory` and `halt_present()` succeed. A missing directory therefore gives not-enforced.
- **Dangling HALT symlink:** #49 already fails closed. `verified_flag()` lstat-equivalent `directory.stat(name)` (`follow_symlinks=False`) succeeds on the link. `directory.regular()` then rejects it (`S_ISREG` false, and also `O_NOFOLLOW`), which is a BindingError and gives FAIL_CLOSED.
  - #49 is stricter than this fix for a symlink to an existing file: it gives FAIL_CLOSED, where this fix gives HALT_FILE. Both are halted, so this is acceptable.
- **If #49 lands SECOND, its author must preserve:**
  - (a) Every halt-path state that this fix fails closed (missing or non-directory parent, dangling symlink, lstat or parent-stat error) still returns halted, and still latches.
  - (b) `enforcement_report()` keeps the key `halt_dir_exists: bool`. Its `os_enforced` stays False unless the halt path is absolute, its parent is an existing directory, and this process cannot write the parent.
  - (c) ADVISORY verdicts still start with "ADVISORY ONLY". `tests/test_halt_parent.py` asserts the cause phrases "halt directory does not exist or is not a directory" and "halt path not absolute". #49's single "ADVISORY ONLY: protected HALT enforcement is unverified" text would fail those tests. Port the phrases, or amend those assertions in a reviewed edit that keeps the "ADVISORY ONLY" prefix and the False result.
  - (d) Port `tests/test_halt_parent.py` to #49's manifest-bound construction. Under #49, `KillSwitch(db_path, halt_file)` with tmp paths and no manifest latches at init. The three "armed" controls and `test_report_enforced_only_for_existing_unwritable_dir` then need a binding fixture; they must not be deleted. The fail-closed tests should still pass as they are.
  - (e) Do not reintroduce `dirname(...) or "/"`.
- **If this fix lands SECOND:** expect a textual conflict in `status()` and `enforcement_report()`. Keep #49's binding design, and check that (a)-(c) hold under it. On #49's code they already hold for (a); (b) needs `halt_dir_exists` added and (c) needs the cause phrases.

## 10. Scratch artifacts
In `D:\jarvis-scratch\f146-mut\`:
- `before.txt`, `after.txt`
- `mutate.py`, `mutations.txt`, `tree\` (the mutation copy)
- `suite-base.txt`, `suite-branch.txt`
- `trace-base.txt`, `trace-branch.txt`
- `commit-msg.txt`
- `pr49-safety.py`, `pr49-binding.py` (read-only extracts)

Basetemps: `D:\jarvis-scratch\f146-pt*`. The baseline worktree was removed.
