# B6-REBASE-1210: making #83 (B6 kill switch) merge cleanly after #81 and #87

Date: 2026-12-10. Worker: Claude (kernel integration worker). Nothing has been pushed. Master was not touched.

- Worktree: `D:\jarvis-work\pr-ready\b6`, branch `fix/b6-rebase-1210`, started at `b4a6a1e` (the #83 head, `origin/bundle/killswitch-b6`)
- Merged in: `origin/bundle/path-safety` @ `7bada3f` (#81, which includes F-115), then `origin/bundle/kernel-safety` @ `10de2ce` (#87)
- Commits (local only):
  - `324fe5f` Merge origin/bundle/path-safety (#81: F-109, F-144, HALT path, F-115) into B6 (#83)
  - `0bf5eda` Merge origin/bundle/kernel-safety (#87: F-146 HALT parent fail-closed, F-002 Track 2A / F-015) into B6 (#83)
- Each merge commit message explains the resolution hunk by hunk.

## 1. What conflicted

| Merge | File | Hunks |
|---|---|---|
| #81 into #83 | `01-CORE-ENGINE/core/bootstrap.py` | 2 (the helpers after `env()`; the path setup in `Runtime.__init__`) |
| #87 into #83 | `01-CORE-ENGINE/core/safety.py` | 4 (module docstring; imports; the HALT read in `status()`; `enforcement_report()`) |

Everything else auto-merged: `tests/test_bootstrap.py`, `security/protected_state_registry.py`, `core/objection.py`, and the F-115 files. Afterwards, though, 50 of #81's tests and every test in `test_halt_parent.py` failed against the B6 structure. They had to be ported (section 4).

No protection on one side truly contradicts the other. There is one point in the opposite direction, and it is not a lost protection (section 3.4): two F-146 *controls* expected "armed" or a HALT_FILE source for a symlinked anchor or HALT, and B6 halts instead.

## 2. bootstrap.py (#81 with #83)

### Hunk 1: helpers
Both sides are kept verbatim: #83's `_same_path()` first, then all of #81's code (AuditConfigurationError, AUDIT_DB_* constants, `_is_absolute`, `_resolve_audit_db`, StateConfigurationError, STATE_PATH_* constants, `_resolve_state_path`). Nothing was dropped.

### Hunk 2: Runtime.__init__ path setup
- #81's validation block is unchanged and still runs first. It checks the audit DB, then DATA, SAFETY_DB, AUTONOMY_DB and HALT_FILE, using the effective values (override or derived default). It runs before ExecutableBinding and before any resource.
- #83's re-reads of JARVIS_DATA, JARVIS_AUTONOMY_DB and JARVIS_AUDIT_DB from the environment were dropped. #81's validated locals are used instead. They are the same values, now checked.
- #83's startup binding is kept. Only an explicit override reaches KillSwitch, because the fixed manifest supplies the defaults and an override that differs from it latches. The code is now:
  `safety_db = safety_db if "JARVIS_SAFETY_DB" in os.environ else None` and
  `halt_override = halt_file if "JARVIS_HALT_FILE" in os.environ else None`.
  KillSwitch therefore receives either the validated, verbatim, absolute override or None. It never receives a derived or relative path.
- `self.halt_file` is #83's `self.kill_switch.halt_file` (the bound path) instead of #81's local.

Why nothing is lost:
- Every #81 refusal happens at the same point, with the same codes and messages, before any constructor or sqlite call. The event-spy assertions (`events == ["runtime_attempt"]`, `counted == []`) are unchanged and pass.
- Every #83 step is unchanged and in the same order: binding, store-separation check, ScopeGuard safety_paths, stores opened only after verification.
- I also considered passing #81's derived default to KillSwitch. That would make every default deployment latch whenever `JARVIS_DATA/jarvis_safety.db` differs from the manifest's DB. It would change #83's design, and it is not needed for #81's protection, so I did not do it.

### Auto-merged regions (checked by hand)
- `preflight()`: #81's `state_paths_absolute` re-test and its blocker sit alongside #83's binding blocker and its handling of unopened stores. The re-test is verbatim.
- One side effect: when #83 leaves the autonomy store unopened, `self.autonomy` is None. The system is already halted and blocked in that state. The re-test then adds `state path not absolute: JARVIS_AUTONOMY_DB`. This is fail-closed and adds a blocker only, but the text is imprecise in that one case. **Reviewer nit, left unchanged on purpose** (changing it would mean editing #81's check).
- `main()`: #81's `except AuditConfigurationError` branch comes before #83's generic handler. The `status` guard (`rt.audit is not None`) is #83's.

## 3. safety.py (#87 / F-146 with #83)

As the merge guide prescribes, #83's KillSwitch structure is kept and F-146's items are carried over.

1. **Docstring.** #83's one-liner is kept. Added a paragraph restating F-146's invariant in B6 terms: HALT reads "absent" only when the pinned anchor is an existing, verified directory and the entry is truly absent; a missing, mistyped or non-directory anchor, or any HALT symlink, fails closed; there is no ENFORCED for a relative path or a missing directory. #87's long docstring describes the pre-B6 design and was dropped.
2. **Imports.** Both kept: `sys` (#83) and `stat` (#87, now used).
3. **status() HALT read.** #83's code is kept. F-146's `os.stat`/`os.lstat`/parent-`S_ISDIR` block was written for the pre-B6 configured halt path. B6 replaced that with the fixed `ANCHOR/HALT`, read through `pin_directory` + `verified_flag`. Every F-146 case already fails closed in B6:
   - missing or mistyped anchor: open/stat error, so FAIL_CLOSED "cannot verify protected HALT"
   - anchor not a directory: O_DIRECTORY (or test_pin) refuses it
   - dangling HALT symlink, or any HALT symlink: the no-follow stat succeeds, then the regular-file check refuses it
   - a non-ENOENT error on the entry: only FileNotFoundError reads as absent
   - a configured path different from the manifest latches, and the operator's protected HALT is still seen (HALT_FILE)

   B6's status detail text replaces F-146's phrases ("halt directory missing or unreadable", "dangling symlink?"). The safety outcome (halted + FAIL_CLOSED) is asserted in every ported case.
4. **enforcement_report().** #83's evidence is the first requirement (binding, require_daemon, `halt_present()`, anchor not writable). F-146's checks were added as extra conjuncts:
   - `enforced = enforced and halt_path_absolute and halt_dir_exists`, with `S_ISDIR(os.stat(halt_dir))`
   - `os.curdir` for a bare file name, no `or "/"` anywhere (grep confirms)
   - an unusable `halt_file` type yields not-absolute rather than an exception

   ENFORCED can only become rarer. Added the `halt_dir_exists` key. Added F-146's cause-specific ADVISORY verdicts, in this order:
   1. "halt path not absolute"
   2. "halt directory does not exist or is not a directory"
   3. "this process can modify its own halt file" (when the anchor is verified and writable)
   4. otherwise #83's "protected HALT enforcement is unverified"

   The ENFORCED text stays #83's. `halt_dir_writable_by_this_process` keeps #83's conservative `not enforced`.

**Point in the opposite direction (not a contradiction, flagged for Javed):** F-146 had two controls:
- "HALT symlink to a real file gives a HALT_FILE source"
- "symlinked parent dir to a real dir gives armed"

B6 refuses aliases (no-follow pin, regular-file flag only), so both now halt with FAIL_CLOSED. That is stricter and still halted. I kept B6's behaviour and recorded it in the tests.

## 4. Every edited test (before → after)

### tests/test_bootstrap.py
New helpers:
- `ENROLLMENT_FILES = ["jarvis_safety.db", "jarvis_safety.db.witness"]`
- `_state_inventory()`: every entry under JARVIS_DATA and the HALT dir, with `(is_dir, st_size, st_mtime_ns)`. This covers the safety DB, witness, manifest, audit DB and sidecars.
- `_assert_nothing_created(data, before)` asserts both of these:
  - `sorted(names in data) == ENROLLMENT_FILES`
  - `_state_inventory() == before`

The `before` inventory is captured just before the refused call(s). Reason for the change: #83's `env` fixture now enrolls a disposable safety DB, witness and manifest before the test body runs.

| Test | Before | After |
|---|---|---|
| `test_f109_blank_audit_db_refused_before_any_resource` | `assert list(data.iterdir()) == []` | `before = _state_inventory()` (before the call) … `_assert_nothing_created(data, before)` |
| `test_f109_blank_refusal_in_fresh_children_with_spies` | `assert list(data.iterdir()) == []` | same pattern (inventory before the child loop) |
| `test_f109_sweep_cli_blank_refusal` | `assert list(Path(os.environ["JARVIS_DATA"]).iterdir()) == []` | same pattern |
| `test_f109_sweep_and_route_module_subprocess_blank` | `assert list(Path(os.environ["JARVIS_DATA"]).iterdir()) == []` | same pattern |
| `test_f109_a1_refused_before_any_resource_on_every_surface` (31 params) | `assert list(data.iterdir()) == []` | same pattern (covers Runtime, CLI ×2, supervise, sweep, route) |
| `test_f109_a1_refusal_in_fresh_children_with_spies` | `assert list(data.iterdir()) == []` | same pattern |
| `_construct_with_fakes` (used by `test_f109_absent_audit_db_uses_data_derived_default` and `test_f109_accepted_audit_db_reaches_auditlog_and_inventory_verbatim`) | all 7 resources replaced by SimpleNamespace fakes | KillSwitch is recorded, then built for real against the emulated enrollment (Runtime now reads `bound_paths`, `binding_report`, `status`); the other 6 stay recorded fakes |
| `test_f109_accepted_audit_db_reaches_auditlog_and_inventory_verbatim` order | `[EB, EB, "KillSwitch", "AutonomyDial", "ScopeGuard", "AuditLog", BR, RA]` | `[EB, EB, "KillSwitch", "ScopeGuard", "AutonomyDial", "AuditLog", BR, RA]` (#83 deliberately opens stores only after the binding and separation checks) |

All `events == ["runtime_attempt"]`, cwd-empty, code and message assertions are unchanged.

### tests/test_bootstrap_state_paths.py

| Item | Before | After |
|---|---|---|
| `state_env` fixture | no enrollment | adds `setup_enrollment(data/"jarvis_safety.db", halt_file, monkeypatch)` (as in test_bootstrap's env) |
| `_tree(root)` | sorted relative names | sorted `(name, is_dir, size, mtime_ns)`, which is strictly stronger; used by all refused tests (`tree == before`, `counted == []` unchanged) |
| `_construct_with_fakes` | all fakes | KillSwitch recorded, then real (as above) |
| `test_halt_default_refused_on_windows_accepted_on_posix` (POSIX branch only; Windows branch unchanged) | `kwargs("KillSwitch")["halt_file"] == "/etc/jarvis/HALT"` | `kwargs("KillSwitch")["halt_file"] is None` and `runtime.halt_file == str(state_env.halt_file)` (the effective default is still validated; no derived path is passed) |
| `test_accepted_absolute_values_reach_constructors_verbatim` | KillSwitch kwargs `{"db_path": S, "halt_file": H}`; S, AUT and H all in `forbidden_absolute`; old order | `setup_enrollment(S, H)` first (an override must match the manifest); kwargs `{"db_path": S, "halt_file": H, "_defer_status": True}`; `rt.kill_switch.db_path == S`; AUT in `forbidden_absolute`; S and H in ScopeGuard `safety_paths` (#83 moved them there); #83 order |
| `test_absolute_data_derives_absolute_dbs` | `kwargs("KillSwitch")["db_path"] == data/jarvis_safety.db` | `kwargs("KillSwitch")["db_path"] is None` and `runtime.kill_switch.db_path == data/jarvis_safety.db` (manifest-bound) |
| `test_posix_defaults_accepted_under_posixpath` | KillSwitch kwargs = derived defaults | emulated enrollment in tmp_path (so no real /etc/jarvis is read and no latch leaks); kwargs `{"db_path": None, "halt_file": None, "_defer_status": True}`; bound DB = the enrolled one; AutonomyDial assertion unchanged |
| `test_preflight_state_paths_check_passes_for_valid_runtime`, `..._blocks_mutated_attribute` (5), `..._refuses_missing_attribute` (2) | unchanged text | pass unchanged with the enrolled fixture |
| `test_cross_cwd_relative_halt_refused_absolute_halt_halted` | absolute case: `python -m core.bootstrap status` gives rc 0 and `halted:   True` | relative case unchanged; the absolute case runs `bootstrap.main(["status"])` in a child behind the same emulation (`_STATUS_PROBE`), with the same assertions (rc 0, first line `halted:   True`) |

### tests/test_halt_parent.py (ported from #87)
- All 14 binding names are kept and every scenario runs through the emulated enrollment. "The halt directory" is the B6 anchor.
- Every fail-closed case asserts `halted`, `FAIL_CLOSED in sources` and "cannot verify protected HALT". Missing-anchor and permission-error cases also assert that the anchor path is in the detail.
- The mistyped-path case asserts `FAIL_CLOSED` + `HALT_FILE` (the operator's protected HALT is still seen) + "differs from the fixed manifest".
- Report tests 9–12 keep `halt_dir_exists` and the verdict phrases. The two controls that changed direction are described in section 3.
- Merge additions:
  - `test_report_halt_dir_check_alone_blocks_enforced`: the F-146 RA1 mutation killer for the B6 report. Binding and pin succeed and the anchor is unwritable, but the report's own S_ISDIR check fails, so the verdict must not be ENFORCED.
  - `test_preflight_blocks_when_anchor_dir_disappears`: a clean startup, then the anchor vanishes.
- Windows: the 4 real-symlink tests skip (no symlink privilege). Monkeypatched variants cover them. The Linux CI or VM will run them.

## 5. Test counts

| Run | Result |
|---|---|
| Branch: bootstrap, state_paths, h0, f115 (after merge 1) | 466 passed, 5 skipped |
| Branch: halt_parent, h0, bootstrap, state_paths, cp0708 interlock and maintenance, objection_durability (after merge 2) | 539 passed, 11 skipped |
| Branch, full hermetic suite (Windows, from 01-CORE-ENGINE, `--basetemp D:\jarvis-work\pr-ready\tmp-b6`) | 2 failed, 2543 passed, 28 skipped, 21 deselected, 26 xfailed. The only failures are the known F-122 pair (`test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`, XPASS(strict)), fixed by #86, which is not in this branch |
| Simulated order (origin/master + #82, #86, #81, #87, #85, local bundle/docs, then this branch) | SIM_RESULT |

For the simulation, each of the 6 bundles merged with exit 0. The bundle/docs merge did not hit the expected FINDINGS.md conflict. This branch then merged with **no conflict**.

## 6. interpreter_trace (`python -m tools.interpreter_trace core`)
- Branch: CRITICAL 0, HIGH 5, total 7.
- Simulated tree (with #85's scanner): CRITICAL 0, HIGH 5, total 7.
- The HIGH sites are in `core/executor.py` (3, pre-existing on master) and `core/safety_binding.py:379/397` (2, from #83 itself). Neither file is changed by these merges (`git diff b4a6a1e HEAD` on both is empty).
- No new CRITICAL.

## 7. For the reviewers
1. Section 2: the extra AUTONOMY_DB blocker when stores are unopened (imprecise text, fail-closed).
2. Section 3: the two F-146 controls that B6 makes stricter (symlinked HALT or anchor now halt).
3. Status detail text in the HALT cases is B6's, not F-146's phrases. The report phrases are carried over.
4. The 4 symlink tests and the POSIX branch of `test_halt_default_refused_on_windows_accepted_on_posix` did not run on Windows. They need a Linux run.

## Review fixes (2026-12-10)

Worker: Claude (review-fix worker). One local commit `074eaab` on `fix/b6-rebase-1210` (parent `0bf5eda`). Nothing pushed; master not touched; no VM started. Inputs: REVIEW-B6-REBASE-1210-A.md, REVIEW-B6-REBASE-1210-B.md, OWNER-DECISIONS-2026-12-10.md Decision 13. Line numbers below are in `074eaab:01-CORE-ENGINE/` (runbook: `02-DOCUMENTATION/03-governance/`).

| Item | Change (file:line) | Test | Status |
|---|---|---|---|
| A F-1 / B F2: inverted control names (Decision 13) | `tests/test_halt_parent.py:250` `test_halt_symlink_to_file_is_halt_file_source` renamed `test_halt_symlink_to_file_halts_fail_closed` (also asserts HALT_FILE is NOT a source); `:266` `test_symlinked_parent_to_real_dir_is_armed` renamed `test_symlinked_parent_to_real_dir_halts_fail_closed`. Docstrings cite owner Decision 13 (Aditya, 2026-12-10) and that B6 supersedes the two Council-ruled F-146 controls; module docstring `:28-40` records the rename. No other file referenced the old names (grep). | both are real-symlink tests: skip on Windows (no symlink privilege), need the Linux run | FIXED |
| A F-2 / B F3: cause specificity lost | `tests/test_halt_parent.py:129-148` new `_halt_cause(st)`: asserts fail-closed and returns the single `cannot verify protected HALT: <cause>` segment. Per test: missing anchor `:156` and anchor PermissionError `:205` assert the anchor path is named and the HALT path is not (plus "Permission denied"); entry PermissionError `:235` asserts the HALT path is named; non-directory anchor (monkeypatched and real fs) and dangling/real anchor symlinks assert cause == `test path contains a directory alias`; dangling HALT symlink (real and monkeypatched) and HALT symlink to file assert cause == `test path is not a unique regular file`. These are the refusal texts of the emulated pin (`tests/_cp0708_service_worker.py:40,67`), which `setup_enrollment` installs on every platform, Linux included. Causes taken from a probe run of the merged code (not assumed). No production message changed. | `tests/test_halt_parent.py` (all 22 functions; 4 skip on Windows) | FIXED |
| B F1 / A F-5: false "state path not absolute" blockers (PROTECTED `core/bootstrap.py`) | Diagnostic-only. `core/bootstrap.py:145-148` new `STATE_PATH_UNAVAILABLE_BLOCKER = "state path unavailable ({reason}): {name}"`. `:321-357` preflight re-test: a value that is `None` because the switch never bound (`kill_switch.bound_paths is None`, so no override) is reported `state path unavailable (safety binding unavailable): JARVIS_SAFETY_DB`; a `None` because the autonomy store was never opened (`self.autonomy is None` and `_store_blocker` set) is reported `state path unavailable (store not opened): JARVIS_AUTONOMY_DB`. Same number of blockers, `state_paths_absolute` still False, go still False. Every other value (a relative value while unbound, a missing attribute on an opened store) keeps the not-absolute text. The Windows HALT_FILE variant is not reachable through `Runtime()` (the `/etc/jarvis/HALT` default is refused in `__init__` on Windows and is absolute on POSIX), so HALT_FILE is not relabelled. | `tests/test_bootstrap_state_paths.py:443-530`: (a) `test_preflight_unbound_switch_reports_unavailable_not_relative` and `..._with_safety_override_names_only_store`, both FAIL on `0bf5eda` with the old text (`'state path not absolute: JARVIS_SAFETY_DB'`, `'state path not absolute: JARVIS_AUTONOMY_DB'`, reproduced in a scratch worktree, since removed) and pass on `074eaab`; (b) both assert go False, `kill switch halted` and `safety binding or restart block unverified` blockers; (c) `test_preflight_unbound_switch_still_refuses_relative_path` (4 params: DATA, kill_switch.db_path, halt_file, kill_switch.halt_file) still gets `state path not absolute: <name>`. Existing `..._blocks_mutated_attribute` (5) and `..._refuses_missing_attribute` (2) pass unchanged. | FIXED |
| A F-4 (Decision 13): runbook symlink note | `HARDWARE_RUNBOOK.md:155-160` after the Stage 1 HALT/anchor script: `/etc/jarvis` must be a real directory and HALT a real regular file, never symlinks (nor under a symlinked `/etc`); halt with `touch`, never `ln -s`; a symlink makes JARVIS halt permanently (FAIL_CLOSED), by design (Decision 13). Script itself unchanged. | n/a (docs) | FIXED |
| B F5: runbook vs B6 enrollment | Not changed. **Known #83 documentation gap:** HARDWARE_RUNBOOK.md (Stage 1 `install -d ... jarvis:jarvis 0750 /srv/jarvis/data`; Stage 5 `JARVIS_SAFETY_DB=/srv/jarvis/data/jarvis_safety.db`; HALT `touch` + `chown` with no mode) does not describe B6's enrollment, which `deploy/cp0708/README.md` (lines 11-15, 55 per review B) requires: the fixed `/etc/jarvis/safety-manifest.json`, a root-owned sticky safety store at mode 1770, and a HALT that is exactly `root:root 0644`. Following the runbook verbatim on #83 never reaches go (fail-closed, not unsafe). Needs an owner-approved runbook rewrite for #83. | n/a | DEFERRED (recorded) |
| A weakening 1: POSIX literal `/etc/jarvis/HALT` | `tests/test_bootstrap_state_paths.py:223-234` new `_spy_resolve_state_path`; `:214-218` POSIX branch of `test_halt_default_refused_on_windows_accepted_on_posix` asserts `("JARVIS_HALT_FILE", "/etc/jarvis/HALT", "HALT_FILE")` was validated; `:356-361` the same assertion in `test_posix_defaults_accepted_under_posixpath`, which also runs on Windows. | the posixpath test passes on Windows; the POSIX branch needs the Linux run | FIXED |
| A weakening 2: `python -m core.bootstrap status` entry point | `tests/test_bootstrap_state_paths.py:536-583` new `test_module_entry_point_status_in_enrolled_fixture`: a child runs `runpy.run_module("core.bootstrap", run_name="__main__", alter_sys=True)` (the machinery `python -m` uses, so the `if __name__ == "__main__"` block runs) after installing the same emulation; asserts rc 0 and `halted:   False  (armed)` / `autonomy: ` / `audit:    `, then after the operator writes HALT, rc 0 and `halted:   True` with `halt file present`. A literal `python -m` child is not feasible: the fixture's emulation (monkeypatch) cannot cross the process boundary, and without it the child reads the real `/etc/jarvis`. | passes on Windows | FIXED (runpy form) |
| A F-3 / B F4: Linux run | Not in scope (lead runs it). | n/a | OPEN (lead) |

### Test counts (Windows, from `01-CORE-ENGINE`, basetemp under `D:\jarvis-work\scratch\b6fix-tmp`)

| Run | Result (copied from output) |
|---|---|
| `tests/test_halt_parent.py tests/test_bootstrap.py tests/test_bootstrap_state_paths.py tests/test_h0.py` | `412 passed, 8 skipped in 69.74s` (skips: 4 real-symlink tests in test_halt_parent, 2 F-115 R4 Linux-gated, 1 Linux special file, 1 test_h0 symlink) |
| `0bf5eda` + new test_bootstrap_state_paths.py, `-k unbound` (reproduction) | `2 failed, 4 passed, 72 deselected in 1.87s` |
| Full hermetic: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\scratch\b6fix-tmp\full --ignore=tests/platform` | `2 failed, 2550 passed, 28 skipped, 21 deselected, 26 xfailed in 393.74s (0:06:33)`. 2550 = baseline 2543 + 7 new tests. The only failures are the known F-122 pair `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]` (XPASS(strict)). |
