STATUS: FINAL
Ruled by: Council (delegated by Aditya)
Date: 2026-12-09

# COUNCIL-halt-parent-fix-scope-1209-r1: scope for the HALT-parent fix

The Council is a fresh, read-only Claude agent (G-3 EDIT 12-04). No Codex was used. Aditya may overrule this ruling. Second-person check: pending (Javed).
This ruling decides SCOPE only. The decision to register the finding as High and to fix it is Aditya's (owner decision 2026-12-09, Phase 0 batch, `JARVIS-OPEN-DECISIONS-2026-11-27.md:508`).

## 1. Checks (origin/master = aec1c87; paths relative to 01-CORE-ENGINE/)
- `core/safety.py:127-130`: `os.stat(self.halt_file)` raising FileNotFoundError is read as "absent", which means armed. `os.stat` follows symlinks and raises FileNotFoundError (ENOENT on POSIX, ERROR_PATH_NOT_FOUND on Windows) in two cases:
  - (a) the parent directory does not exist. Example: a mistyped `/etc/jarvsi/HALT`. The operator's `touch /etc/jarvis/HALT` is never seen.
  - (b) the halt path is a dangling symlink.
  In both cases `status()` returns `SafetyStatus(False, [], "armed")` (`:159`).
- `core/safety.py:202-213`: `halt_dir = dirname(halt_file) or "/"`, then `os.access(halt_dir, W_OK)`. `os.access` returns False for a directory that does not exist, so `os_enforced` becomes True and the verdict reads "ENFORCED". The same happens on Windows for the default `/etc/jarvis/HALT`. The `or "/"` fallback also tests `/` for a bare relative name (the F-145 sibling).
- `core/bootstrap.py:89,105,126`: preflight trusts `ks["os_enforced"]`. A missing directory therefore clears the `kill_switch_os_enforced` blocker. It is a false GO input.
- PR #68 (`fix/f144-halt-state-paths-absolute`, stacked on #65 -> #60) changes only `core/bootstrap.py`, `core/f108_supervision.py`, `core/reconciliation_sweep.py` and tests. Its Council scope forbade `safety.py` (COUNCIL-f144-halt-fix-scope-1208-r1). #68 refuses relative or blank paths. It cannot detect an absolute path whose parent is missing.
- PR #49 (DRAFT, not for merge) rewrites `KillSwitch` (`safety.py` +587/-175, new `safety_binding.py`), and #50 is stacked on it. A textual conflict with this fix is certain.
- Open PRs that touch `tests/test_h0.py`: #49, #50, #57. New tests therefore go in a new file.
- All direct `KillSwitch(...)` test calls pass a tmp halt path whose parent exists. Runtime fixtures that use a nested `halt/HALT` either create the directory (`test_reconciliation_scheduler.py:227`) or expect construction to fail anyway (`test_bootstrap.py:394`). Expected fixture breakage: none. The worker must confirm this by running the suite.

## 2. Base branch: MASTER (not #68)
Branch `fix/halt-parent-fail-closed` from origin/master (aec1c87 or newer). Reasons:
1. There is no textual overlap. The fix edits only `core/safety.py` plus a new test file. #68 never touches `safety.py`.
2. There is no semantic dependency. #68 validates the configured string at bootstrap. This fix validates the filesystem state at every `status()` call. Each is correct without the other, and they compose: after both, a value must be absolute AND its parent must exist.
3. Stacking on #68 would chain this fix behind #60 -> #65 -> #68 for no gain. Merging #68 would then become a prerequisite for a fix to a different file.
4. The owner wants it "in PR-0". If PR-0 aggregates branches, this branch goes in unchanged as its own commit(s). The aggregation must not squash it into the #68 commits, so that each protected-file Decision stays traceable.

#49 port rule: whichever of #49 and this fix lands second must carry the behaviour in section 4 into the new `KillSwitch`. Do not edit #49 here. The worker reads #49's `status()`/binding code (read-only) and records in the PR body whether #49 already fails closed on a missing anchor directory and on a dangling HALT symlink.

## 3. Files allowed to change
| File | Protected? | Allowed change |
|---|---|---|
| `01-CORE-ENGINE/core/safety.py` | YES: `scope_guard.py` FORBIDDEN_RELATIVE `"core/safety.py"`; `protected_state_registry.py:92` PROTECTED | `import stat`; the FileNotFoundError branch of `status()` (`:127-139`); `enforcement_report()` (`:200-226`); one docstring paragraph. Nothing else: not `trip()`, not the DB logic, not `__init__`, no new public API. |
| `01-CORE-ENGINE/tests/test_halt_parent.py` | no (new) | All new tests. Do not put "kill_switch" or "autonomy" in the filename (FORBIDDEN_PATTERNS are advisory, but avoid the noise). |
| Existing test files | no | Fixture-only edits, and only if a test fails because its HALT parent directory does not exist. Fix it by creating the directory. Never fix it by asserting the old "armed" result. List every such edit in the PR body. |

Why the protected edit is permitted: there is an explicit owner decision to FIX (2026-12-09). It is limited to the two code regions named. The PR body must carry a Decision section: "Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed)." The change only adds fail-closed outcomes. It removes no halt source and no check, and it adds no path to "running".

FORBIDDEN in this PR:
- `core/bootstrap.py` (#68's territory);
- `security/scope_guard.py`, `security/protected_state_registry.py`;
- `core/mission_runner.py`, `core/autonomy.py`, `core/audit_log.py`;
- `tests/test_h0.py`, `tests/test_bootstrap.py` (except as allowed in the table above);
- `HARDWARE_RUNBOOK.md`, `FINDINGS.md` (registration goes in the register PR, section 8);
- any #49/#50 file.

## 4. Required behaviour (precise, testable)
B1. `status()`. After `os.stat(halt_file)` raises FileNotFoundError:
  - `os.lstat(halt_file)` succeeds -> FAIL_CLOSED, detail `halt path exists but does not resolve (dangling symlink?): <path>`.
  - lstat raises any error other than FileNotFoundError -> FAIL_CLOSED.
  - lstat raises FileNotFoundError -> check the parent, where `parent = os.path.dirname(halt_file) or os.curdir`:
    - `os.stat(parent)` raises anything (FileNotFoundError, PermissionError, NotADirectoryError, any OSError or other Exception) -> FAIL_CLOSED, detail `halt directory missing or unreadable: <parent>: <exc>`.
    - `parent` exists but `stat.S_ISDIR(st_mode)` is False -> FAIL_CLOSED, detail `halt directory is not a directory: <parent>`.
  - Only when the parent is an existing directory and the halt entry is truly absent is there no halt-file source.
B2. These are unchanged:
  - halt file present (including a symlink to an existing file) -> HALT_FILE;
  - other OSError on the first stat (e.g. ELOOP, EACCES) -> FAIL_CLOSED;
  - the DB source and the latch semantics;
  - any halted result sets the process latch (existing `:154-157`).
B3. `enforcement_report()`:
  - `os_enforced` is True only if ALL of these hold: (i) `os.path.isabs(halt_file)`; (ii) `os.stat(parent)` succeeds and `S_ISDIR` is True; (iii) `os.access(parent, W_OK)` is False.
  - Any stat error -> not enforced.
  - The `or "/"` fallback is removed.
  - Add the key `halt_dir_exists: bool`. Every existing key stays, with its current meaning.
  - When not enforced, the verdict starts with "ADVISORY ONLY" and names the cause: "halt path not absolute", "halt directory does not exist or is not a directory", or the existing writable text.
B4. Fail-closed only. No input that halts today may become armed. The DB stat logic (`:204-212`) is unchanged.

## 5. PASS CRITERIA
Tests in `tests/test_halt_parent.py` (names are binding; add more if useful):
1. `test_missing_parent_dir_fails_closed`: halt path `<tmp>/nope/HALT` -> halted, FAIL_CLOSED, detail names the parent.
2. `test_mistyped_parent_hides_operator_halt_no_longer`: the operator creates `<tmp>/jarvis/HALT`, and the configured path is `<tmp>/jarvsi/HALT` -> halted (the before-fix repro).
3. `test_dangling_halt_symlink_fails_closed` (skip only if `os.symlink` raises OSError; it MUST run on Linux).
4. `test_dangling_parent_symlink_fails_closed` (the same skip rule).
5. `test_parent_stat_permission_error_fails_closed` (monkeypatched `os.stat` on the parent).
6. `test_parent_not_a_directory_fails_closed`: monkeypatched, so that stat(halt) and lstat(halt) give FileNotFoundError and stat(parent) returns a regular-file mode. Also a real-filesystem variant.
7. `test_lstat_other_error_fails_closed` (monkeypatched).
8. Controls:
   - `test_existing_parent_absent_halt_is_armed`: no over-blocking; `halted` is False.
   - `test_halt_symlink_to_file_is_halt_file_source`.
   - `test_symlinked_parent_to_real_dir_is_armed`.
9. `test_report_missing_parent_not_enforced`: no `os.access` patch; `os_enforced` False, `halt_dir_exists` False, verdict starts "ADVISORY ONLY".
10. `test_report_relative_halt_not_enforced`: `os.access` patched to always return False; a relative halt path -> `os_enforced` False.
11. `test_report_parent_stat_error_not_enforced` (monkeypatched).
12. `test_report_enforced_only_for_existing_unwritable_dir`: `os.access` patched to False for the real tmp parent -> True. This is the positive control.
13. `test_preflight_blocks_on_missing_halt_parent`: a real `Runtime` with absolute tmp paths, where only the HALT parent is missing -> `preflight()["go"]` False, the blockers include "kill switch halted" (`bootstrap.py:124-125`), and `kill_switch_os_enforced` False. No bootstrap edit.
14. `test_missing_parent_latches`: after one halted `status()`, creating the parent and removing nothing still leaves the switch halted (the latch).

Mutations. Each must be killed by a named test, and each result is recorded in the PR body:
- M1 delete the lstat/dangling branch (kills 3).
- M2 delete the parent check (kills 1, 2).
- M3 drop `S_ISDIR` (kills 6, monkeypatched).
- M4 treat a parent stat OSError as absent (kills 5).
- M5 catch only FileNotFoundError on the parent (kills 5).
- M6 restore `or "/"` / drop `isabs` (kills 10).
- M7 drop the existence check in the report (kills 9).
- M8 treat a report stat error as a directory (kills 11).
- M9 invert to `os_enforced = can_write` (kills 12).
On Windows, M1/3/4 may show as "skipped" in their real-filesystem variants. They must be killed by the monkeypatched variants on both operating systems and by the real symlink tests on Linux.

Suite:
- Full hermetic suite on Windows AND on Linux (WSL2, the hermetic CI workflow, or a disposable VM clone; never the official VM jarvis-gateb2).
- Run the base master suite first and record its failure list. The fix branch may fail only those tests.
- Known pre-existing failures:
  - Windows: the F-122 pair in `tests/test_fable_periph_capabilities_validation.py` (`test_write_file_wraps_every_os_error`, strict-xfail).
  - Linux: `test_write_file_through_a_regular_file_raises_the_dispatcher_error` (F-122 POSIX XPASS, fixed by #38) and, on pytest 9.2 only, `tests/test_a3_bounded_execution.py::test_hardlink_check_and_write_are_bound_to_the_same_descriptor` (F-138, fixed by #45).
  - Anything else red = FAIL.
- `python -m tools.interpreter_trace .`: no new CRITICAL/HIGH compared with base.

Reviews:
- TWO independent reviews (fresh Claude agents; no Codex), each given these pass criteria verbatim.
- Each reviewer re-runs at least M1, M2, M6 and M7 personally, and confirms that no `safety.py` line outside section 3 changed (`git diff --stat` plus a hunk list).
- Both must PASS before the branch leaves draft. The PR stays a draft and Javed merges.

## 6. Out of scope
- Bootstrap string validation (F-144/F-145, #68).
- Root-owned ancestor checks: a writable grandparent can rename the halt directory. That is an F-006-class claim and needs its own ruling.
- `trip()` writing the halt file.
- #49's binding design.
- Runbook text.
- Closing any finding.
- Production install.

## 7. Next free finding ID: F-146
Checked:
- FINDINGS.md on origin/master: highest F-1xx below F-140 only.
- Register PR branches: #62 `docs/register-candidates-1208` = F-140..F-143; #58, #44/#45 `test/f-pytest92-fstat-isolation`, #39, #48 = F-140 max; #53/#52 none above.
- F-144 and F-145 are taken by owner decisions (2026-12-08 evening, 2026-12-09 Phase 0) and wait for a register PR stacked on #62.
- No record under `followups/wave5-2026-12-07/` uses F-146 or higher.
So the next free ID is **F-146**. If the F-144/F-145 register PR lands with different numbers, renumber before merge.

## 8. Proposed register entry (for the F-144/F-145 register PR, record-only)
| F-146 | **A HALT file whose parent directory is missing or mistyped, or a dangling HALT symlink, reads "armed", and `enforcement_report()` then claims ENFORCED.** `KillSwitch.status()` treats any FileNotFoundError from `os.stat(halt_file)` as "absent" (`core/safety.py:127-130`). A non-existent parent (e.g. a mistyped `/etc/jarvsi/HALT`) and a dangling symlink both raise it, so an operator's `touch` of the intended path is never seen. `enforcement_report()` (`:202-213`) calls `os.access()` on the missing directory, gets False and reports `os_enforced` True, which clears preflight's `kill_switch_os_enforced` blocker (`core/bootstrap.py:105,126`). The DB and latch sources are unaffected. Precondition: root-set misconfiguration or a broken symlink. Absolute paths pass F-144/F-145 (#68), so #68 does not cover this. Sibling of F-145/F-007. Found by step-19 review B (WAVE5-TRACKER:145). | High (owner decision 2026-12-09) | Code-path derived at aec1c87; reproduction is part of the fix PR's tests 1-4 | `OPEN` -> fix branch `fix/halt-parent-fail-closed` (COUNCIL-halt-parent-fix-scope-1209-r1). Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed). |
