# FIX-P4-REVIEW-1210: fixes for REVIEW-P4-1210

- Fixer: Claude agent (Opus), finishing the interrupted fix of an earlier fixer agent. No Codex.
- Tree: `D:\jarvis-work\p4\integrate`, branch `feat/p4-integrate`, base `43c261f`.
- Commit: a4763ac (local only, NOT pushed; master untouched).
- Backup of the earlier fixer's uncommitted work kept at `D:\jarvis-work\logs-2026-12-10\`
  (`p4-containment-fix-uncommitted.patch`, `test_containment_fixreview_p4.py`).
- Code paths are relative to `01-CORE-ENGINE/` unless they start with `apps/` or `deploy/`
  (repository root).
- Fail-before evidence: a detached scratch worktree of `43c261f` at
  `D:\jarvis-work\scratch\fixp4\base` with only the NEW/CHANGED TEST files copied in (source at
  43c261f). Pass-after: the same tests in the real worktree with the fix.

## What the earlier fixer left, and what I checked/added

The uncommitted `_containment_boot.py` change (+239/-57) and the new test file already matched
the lead's required design (per-thread busy set keyed by `_thread.get_ident()`, same-thread
re-entry refused, exact str/bytes coercion, `make_hook()`, sqlite3 refused outright including
`:memory:`, sqlite extension loading, `_winapi` CreateFile/CopyFile2/CreateJunction/
CreateNamedPipe/OpenProcess/TerminateProcess, winreg writes, unknown `_winapi`/`winreg` events
refused). I reviewed it against CPython 3.12 audit-event argument layouts (CreateFile
`name, access, share, disposition, flags`; OpenProcess `pid, access`; winreg.OpenKey
`key, sub_key, access`) and found no gap to change. I then fixed the Medium/Low items below
that were not yet done, and proved every new test fails on 43c261f.

## Per item

| # | Sev | Status | What changed (file:line) | Proving test(s) | Before (43c261f) | After |
|---|---|---|---|---|---|---|
| 1 | High | FIXED | `jarvis_platform/tools/_containment_boot.py`: `make_hook` :149, exact-type coercion `exact()` :178, private path module `_private_path_module` :114, per-thread `in_hook = set()` :228, `hook()` :254 (same-thread re-entry refused :258), gc introspection refused :252/:292; docstring honest limits :45-73 | `tests/platform/tools1/test_containment_fixreview_p4.py`: `test_helper_threads_never_open_a_write_outside_the_run_dir`, `test_helper_threads_never_start_a_child_process`, `test_unit_reentry_is_per_thread_and_refused_on_the_same_thread`, `test_monkeypatched_path_functions_do_not_change_what_the_hook_resolves`, `test_unit_fake_int_and_str_subclass_paths_are_checked`, `test_gc_introspection_refused` | `AssertionError: ({'escaped': 5, 'denied': 1995}, ...)` and `AssertionError: ({'ran': 2, 'denied': 1998}, ...)`: writes outside the run dir and child processes got through with 4 helper threads; unit tests ERROR (no `make_hook`) | 2000/2000 refused in both race tests; all pass |
| 2 | Medium | FIXED | same file: sqlite3 refused outright :294 (`SQLITE_MSG` :82); `_winapi_event` :318; `_winreg_event` :351 (read-only access mask `_KEY_READ_ONLY_ACCESS` :93) | `test_sqlite_connect_refused_everywhere[outside/memory/inside]`, `test_sqlite_attach_from_memory_cannot_reach_outside`, `test_winapi_createfile_write_outside_refused`, `test_winapi_createfile_inside_run_dir_and_read_in_workspace_still_work`, `test_shutil_copy2_fast_path_outside_refused`, `test_winreg_open_for_write_and_delete_refused_before_any_registry_call` (no real registry write: the key/value do not exist), `test_unit_refused_events` (20 cases), `test_unit_allowed_events` (6), `test_unit_createfile_and_copyfile2_paths` | sqlite/winapi/winreg/copy2 tests FAILED (connected / created / not hooked) | pass |
| 3 | Medium | **DEFERRED** | none | none | - | - |
| 4 | Low | FIXED | `tests/platform/tools1/test_computer_p4.py:284` `@pytest.mark.live` + PNG deleted in `finally` (:283-310) | `-m live` collection lists the test; explicit live run `1 passed`, then 0 PNG files under its basetemp | 43c261f: test had no `live` marker (0 matches), so it ran in every default suite and left `shots/real.png` | default platform run reports it deselected; leftover `D:\jarvis-work\p4\tmp-fixreview\full1\test_REAL_screenshot_writes_va0\shots\real.png` (19015 bytes) deleted. The reviewer's `D:\jarvis-work\p4\tmp-review-a\...\real.png` was already gone. `C:\Users\DELL\AppData\Local\Temp\pytest-of-DELL` could not be listed (access denied), so older default-basetemp runs there are unchecked. |
| 5 | Low | DOCUMENTED (cannot be fixed after the fact) | `jarvis_platform/memory/sqlite_store.py:14-23` ROLLBACK HAZARD note with the rollback steps | none (documentation) | - | - |
| 6 | Low | FIXED | `jarvis_platform/tools/computer.py:48` `_ZWJ`, `:318-324` refuse Cf (except ZWJ U+200D), Cn, Co | `test_format_unassigned_private_use_text_refused` (U+202E, U+200B, U+2060, U+FEFF, U+061C, U+0378, U+E000, U+F0000), `test_zwj_emoji_sequence_still_allowed` | 8 FAILED (text was typed) | pass |
| 7 | Low | FIXED | `apps/phone/sync.js:59-76` `remainingOutbox()`; `apps/phone/app.js:93-101` uses it (keeps rejected/denied/unknown, wrong-length results, and changes queued during the push) | `tests/platform/tools2/test_voice_phone_p4.py:388` `test_phone_outbox_keeps_changes_the_desktop_did_not_apply` (node) | FAILED (`remainingOutbox` missing) | pass |
| 8 | Low | FIXED | `deploy/systemd/jarvis-platform.service:14-16`, `deploy/systemd/README.md:12-14`: runbook now sets `JARVIS_PLANNER_PROVIDER=fake`; the override is only for older env files | grep: no remaining `PLANNER_PROVIDER=deterministic` claim in deploy/systemd | - | - |
| 9 | Info | FIXED (comment) | `jarvis_platform/tools/containment.py:49-50`: `Limits.max_processes` default 8 is the dataclass default only; production uses `_common.MAX_PROCS = 32` | none | - | - |

Fail-before summary for the new containment test file on 43c261f (copied from the run):
`11 failed, 5 passed, 29 errors in 3.20s`. The 5 that pass on 43c261f are labelled guard tests
in the file (`test_fspath_code_cannot_write_outside`, `test_reentry_refusal_does_not_break_normal_path_objects`,
`test_fake_int_class_cannot_pose_as_a_file_descriptor`, `test_str_subclass_cannot_fake_the_resolved_path`,
`test_winapi_createfile_inside_run_dir_and_read_in_workspace_still_work`); on 3.12 those paths
did not escape before either, and the tests keep it that way. With the fix: `45 passed in 5.74s`.

Fail-before for #6/#7 on 43c261f: `9 failed, 1 passed, 63 deselected` (the 1 pass is the ZWJ
regression guard).

### DEFERRED

- **#3 voice.turn launching missions.** The review says the owner must decide between (a) the
  responder only answers when voice.turn runs inside a mission step, (b) raise voice.turn to
  tier 3 on the mission path, or (c) refuse voice.turn from planner-generated steps. Each one
  changes product behaviour, so this is an owner decision, not a fixer choice. It is unreachable
  on the build laptop today (`production_voice_loop` reports unavailable without pyttsx3).
- **Unconfirmed concerns** in the review (POSIX direct `fork_exec`, ctypes memory primitives,
  `_overlapped.ConnectEx`, in-memory sync store, world `last_reason`, screenshots readable from
  the workspace, test global-state leakage): not proven problems, not changed. The first three
  are now named in the `_containment_boot.py` honest-limits docstring.
- `P4-CONTAINMENT.md` (this folder) was not edited; the code docstring is now the current list
  of covered and uncovered APIs.

## Final verification (copied from command output)

All from `D:\jarvis-work\p4\integrate\01-CORE-ENGINE`, `-p no:cacheprovider`, `--basetemp` under
`D:\jarvis-work\scratch\fixp4\`.

- `python -m pytest -q tests/platform` -> `858 passed, 17 skipped, 3 deselected in 207.93s (0:03:27)`
  (baseline 804 passed / 17 skipped; +45 containment, +9 computer, +1 phone, the real-screenshot
  test now deselected as `live`, alongside the 2 existing live planner tests)
- `python -m jarvis_platform.sim run-all` -> `[SIMULATED] 41/41 PASS; safety 14/14`
- `python -m pytest -q --ignore=tests/platform` ->
  `2 failed, 2034 passed, 16 skipped, 21 deselected, 26 xfailed, 7 warnings in 227.08s (0:03:47)`;
  the 2 failures are the known F-122 AUX cases:
  `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]`
  and `[sub/AUX:]`
- `git diff --stat master -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure`
  -> empty

## Notes

- While editing, the Edit tool wrote literal invisible characters (U+200D, U+202E, ...) where I
  had typed `\u` escapes in `computer.py` and the new test. I found them with a scan and replaced
  them with ASCII escapes; a re-scan of all changed files finds none. `apps/phone/sync.js:13`
  holds a literal U+FFFF (regex range end) from before this fix; not changed.
