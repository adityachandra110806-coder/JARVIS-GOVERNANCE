# REVIEW-B6-REBASE-1210-A: independent review of the #83 rebase merges

Date: 2026-12-10. Reviewer: Claude (independent adversarial reviewer A, read-only). Nothing was edited, committed or pushed in any repo worktree. I did not read REVIEW-B6-REBASE-1210-B.md.

Subject: branch `fix/b6-rebase-1210` in `D:\jarvis-work\pr-ready\b6`
- `324fe5f` merges #81 (`7bada3f`) into #83 (`b4a6a1e`)
- `0bf5eda` merges #87 (`10de2ce`) into that result

Worker's record checked against the code: `B6-REBASE-1210.md`.

Method:
- `git show --remerge-diff` on both merges. This shows every manual edit, in code and in tests, made on top of the automatic merge.
- `git diff b4a6a1e 0bf5eda` on core/bootstrap.py, core/safety.py and security/protected_state_registry.py.
- Every file #81 or #87 touched, diffed from that parent to `0bf5eda`.
- Test-function inventories compared between each parent and the merge.
- Read of `core/safety_binding.py` (`pin_directory`, `verified_flag`, `load_binding`), `tests/_cp0708_service_worker.py` (the emulation), and HARDWARE_RUNBOOK.md Stage 1.
- Full hermetic run in a detached scratch worktree.

## Verdict: PASS-WITH-FIXES

No safety check from #81, #87 or #83 disappears, gets weaker, or moves in order. The fixes below are cosmetic or about test strength and documentation. None of them blocks the merge on safety grounds.

## 1. Lost-protection ruling (question 1): none lost

Line numbers are in `0bf5eda:01-CORE-ENGINE/`.

### #81: F-109, F-144 and the HALT path

`core/bootstrap.py:182-195` runs `_resolve_audit_db`, then `_resolve_state_path` for DATA, SAFETY_DB, AUTONOMY_DB and HALT_FILE. These checks:
- use the effective values (override or derived default)
- run before both `ExecutableBinding`s (`:196-197`) and before every resource constructor
- are byte-identical to #81's helpers (`:57-173`)

`main()` still catches `AuditConfigurationError` before the generic handler (`:384`). The preflight re-test is verbatim at `:315-333`.

The #81 values now reach KillSwitch as follows (`:207-208`):
- an explicit override reaches it as the validated, verbatim value
- an absent variable reaches it as `None`

Under #83 an absent variable was also `None`, so this matches B6. It is also stricter than #83 alone. In #83, a set but empty `JARVIS_SAFETY_DB=""` went into KillSwitch as `""`. It is now refused at `:188` with `SAFETY_DB_BLANK`.

### #81: F-115 boot deadline

The merge changes none of these, relative to `7bada3f`: `core/f108_clock.py`, `f108_launcher.py`, `f108_supervision.py`, `f108_worker.py`, `reconciliation_sweep.py`, `infrastructure/persistent_guards.py`, `tests/test_f115_clock.py`. Each diff is 0 lines.

### #87: F-002 Track 2A and F-015

`core/objection.py` and `tests/test_objection_durability.py` are identical to `10de2ce`.

`security/protected_state_registry.py` contains both sides:
- #87's `objections.pending` and `objections.pending.tmp` entries
- #83's `core/safety_binding.py` PROTECTED source entry and `safety_protected_paths()`

### #87: F-146

The status-side F-146 code (#87's `os.lstat` and parent `S_ISDIR` block) was deliberately not carried over. I checked each case it covered against B6's read path at `core/safety.py:394-401`: `pin_directory(ANCHOR)` plus `verified_flag()`. `pin_directory` is in `core/safety_binding.py:373-409` and `verified_flag` at `:493-501`.

| F-146 case | How B6 handles it |
|---|---|
| Missing anchor, or a typo in its directory name | Halt directory missing: the `O_DIRECTORY\|O_NOFOLLOW` open raises, giving FAIL_CLOSED. Mistyped configured path: `_check_overrides` (`safety.py:339-345`) refuses any `JARVIS_HALT_FILE` other than the manifest's path. `load_binding` (`safety_binding.py:519`) forces the manifest's HALT to be `ANCHOR/HALT`. The operator's real HALT is still read: HALT_FILE plus FAIL_CLOSED. This is stronger than F-146. |
| Anchor is not a directory | `O_DIRECTORY` refuses it, giving FAIL_CLOSED. |
| Dangling HALT symlink, or any HALT symlink | `directory.stat(..., follow_symlinks=False)` succeeds, then `check_file` requires `S_ISREG` and nlink 1. BindingError, giving FAIL_CLOSED. |
| A non-ENOENT error on the entry | Only `FileNotFoundError` reads as absent (`:496`). |

`enforcement_report()` (`safety.py:478-536`) works as follows:
- B6's evidence (binding, `require_daemon`, `halt_present`, anchor not writable) comes first.
- F-146's `halt_path_absolute and halt_dir_exists` are added as AND conditions (`:497`). They can only lower the verdict.
- There is no `or "/"` fallback; `os.curdir` is used.
- An unusable `halt_file` type is caught.
- F-146's cause-specific ADVISORY verdicts are carried over.

### #83: B6

The b4a6a1e-to-0bf5eda diff of `core/safety.py` adds lines only, so nothing was removed. In `core/bootstrap.py` the only lines removed are #83's environment re-reads, which #81's validated locals replace. The B6 order is unchanged:

KillSwitch (`:210`) → bound protected paths (`:216-222`) → binding check → store-separation `_same_path` latch (`:224-237`) → ScopeGuard with `safety_paths` (`:250-254`) → deferred `status()` re-check (`:257-261`) → stores opened only if there is no blocker (`:262-266`).

The manifest, the latch and the store separation are untouched. `core/safety_binding.py` is unchanged by both merges.

## 2. Section 3.4 ruling: ACCEPT

Two F-146 controls now halt FAIL_CLOSED in the merged tree:
- "HALT symlink to a real file gives HALT_FILE"
- "symlinked anchor to a real directory gives armed"

**Correct and safe.** Both cases now end halted. Neither can end armed. A halt intent expressed through a symlinked HALT is still honoured: the daemon halts and the process latch is set (`safety.py:402-404`). Only the diagnostic changes (FAIL_CLOSED instead of HALT_FILE). The refusal closes an alias route, a symlink or reparse point in a root path, which B6 refuses everywhere else (manifest, DB, witness, flags). Allowing it only for HALT would be inconsistent.

**Consistent with F-146's intent.** F-146's invariant is that HALT reads "absent" only when that is certain, and that anything ambiguous fails closed. The two "armed" and "HALT_FILE" controls were liveness controls, not safety requirements. They stopped the pre-B6 fix from over-halting legitimate symlinked configurations. Under B6 those configurations are not legitimate: B6's manifest design fixes the HALT at a root-owned `/etc/jarvis/HALT` with no aliases. Halting is the conservative direction, so the safety goal is met.

**No break to the documented deployment.** HARDWARE_RUNBOOK.md Stage 1 (`:130-151`) creates `/etc/jarvis` as a real `root:root 755` directory with `mkdir`, and HALT as a real file with `touch` and `chown`. The runbook sets `JARVIS_HALT_FILE=/etc/jarvis/HALT` (`:364`), which equals the manifest path. The systemd `ExecStartPre` `test -f /etc/jarvis/HALT` follows symlinks. That is consistent: a symlinked HALT blocks start in both places.

Two cases are affected:
- a host where `/etc` or `/etc/jarvis` is itself a symlink
- an operator who halts with `ln -s` instead of `touch`

Both end permanently halted rather than unsafe. This behaviour comes from #83's own design, not from this merge. See F-4 for the runbook note.

## 3. Findings

**F-1 (Low, test strength). The renamed controls assert the opposite of what their names say.**
- Where: `tests/test_halt_parent.py`, `test_halt_symlink_to_file_is_halt_file_source` and `test_symlinked_parent_to_real_dir_is_armed`.
- Problem: both now assert FAIL_CLOSED. A reader or a later bisect will misread them.
- Fix: rename, for example to `..._fails_closed_under_b6`. Section 3.4 above records the ruling. Binding names 1-14 come from the Council ruling, so the rename needs a recorded note.

**F-2 (Low, test strength). Several F-146 fail-closed tests no longer assert the cause or the path.**
- Where: `tests/test_halt_parent.py`.
  - `test_parent_not_a_directory_fails_closed` lost `"halt directory is not a directory: {parent}"`.
  - `test_dangling_halt_symlink_fails_closed` lost `str(halt) in st.detail`.
  - The monkeypatched dangling-symlink test lost `"dangling symlink"`.
- What remains: halted, FAIL_CLOSED, and "cannot verify protected HALT".
- Risk: a regression that fails closed for the wrong reason would pass. For example, the DB being unreadable while the HALT check is skipped. Safety is still OK because the result is still halted.
- Fix: assert that `binding.ANCHOR` or the HALT name appears in `st.detail`, or that the failure comes from `pin_directory` or `verified_flag`.

**F-3 (Low, test realism, already disclosed). On Windows these tests exercise the emulation, not production code.**
- `setup_enrollment` and `emulate` replace `binding.pin_directory` with `test_pin` (`tests/_cp0708_service_worker.py:61-79`). That is an lstat walk with a reparse-point check, not production's per-component `O_NOFOLLOW` openat.
- So on Windows these tests prove `verified_flag` and `check_file` plus the emulated pin. The 4 real-symlink tests skip.
- The production no-follow behaviour behind section 3.4 is verified only by reading the code here.
- Required: run `tests/test_halt_parent.py` and the POSIX branch of `test_halt_default_refused_on_windows_accepted_on_posix` on Linux (the VM or CI) before merge. The worker's record (section 7 item 4) says the same.

**F-4 (Info, docs).** HARDWARE_RUNBOOK.md does not say that `/etc/jarvis` and `/etc/jarvis/HALT` must not be symlinks or other aliases, and that halting with `ln -s` gives FAIL_CLOSED instead of HALT_FILE. Add one line to Stage 1. This is a follow-up on #83's documentation, not a fix to this merge.

**F-5 (Info, a broader version of the worker's nit).** The preflight re-test adds imprecise "state path not absolute" blockers in more cases than the worker reported.
- Worker's case: `self.autonomy` is None, which adds a JARVIS_AUTONOMY_DB blocker.
- When the binding is unavailable and `JARVIS_SAFETY_DB` is absent, `kill_switch.db_path` stays None (`safety.py:323`). That adds "state path not absolute: JARVIS_SAFETY_DB" (`bootstrap.py:320`).
- On Windows with `JARVIS_HALT_FILE` absent, `DEFAULT_HALT_FILE` (`/etc/jarvis/HALT`) is not absolute, which adds a HALT_FILE blocker.
- Impact: all three are fail-closed extra blockers in an already halted state. The only cost is a misleading diagnostic.
- Optional fix: skip the re-test for attributes that are None because the store was never opened.

**F-6 (Info).** The F-146 `halt_path_absolute` condition in `enforcement_report()` (`safety.py:492,497`) can never be the deciding check when the binding succeeds. `load_binding._absolute` already forces an absolute manifest HALT.
- `test_report_relative_halt_not_enforced` therefore runs it only with the binding broken, where B6's own evidence already gives False.
- It is harmless defence in depth. No mutation test can kill it on the bound path.

## 4. Test edits (question 3): every changed, removed, skipped or xfailed assertion

There are no new skip or xfail markers. The only skips are the existing `_symlink_or_skip` helper, which skips on Windows without symlink privilege. No test function was deleted. `test_absent_halt_file_reports_armed` appears to be missing from `7bada3f`, but #83 renamed it to `test_absent_halt_file_with_enrollment_reports_armed`; the merge did not.

Test function counts, parent → merge:
- `test_bootstrap.py`: 56 (#81) / 32 (#83) → 62
- `test_bootstrap_state_paths.py`: 14 → 14
- `test_halt_parent.py`: 20 → 22 (2 added)

### tests/test_bootstrap.py (merge 1)

| Change | Ruling |
|---|---|
| 6 F-109 tests: `test_f109_blank_audit_db_refused_before_any_resource`, `test_f109_blank_refusal_in_fresh_children_with_spies`, `test_f109_sweep_cli_blank_refusal`, `test_f109_sweep_and_route_module_subprocess_blank`, `test_f109_a1_refused_before_any_resource_on_every_surface`, `test_f109_a1_refusal_in_fresh_children_with_spies`. `list(data.iterdir()) == []` became `_assert_nothing_created(data, before)`: the data names must equal exactly `[jarvis_safety.db, jarvis_safety.db.witness]`, and the full inventory of data plus the HALT directory, recursive, with `(is_dir, size, mtime_ns)`, must be unchanged. | Justified: the only difference is the fixture, which pre-enrolls. **The guardrail holds.** Nothing created: the exact name set catches any new file or sidecar in data, and the inventory also covers the HALT directory, which the old check did not. Nothing opened: the unchanged `events == ["runtime_attempt"]`, `counted == []` and child `calls == []` spies cover it. Every snapshot is taken after fixture setup and before the refused call. |
| `_construct_with_fakes`: KillSwitch is recorded and then built for real; the other 6 resources stay fakes. | Justified: Runtime now reads `bound_paths`, `binding_report` and `status`. |
| `test_f109_accepted_audit_db_reaches_auditlog_and_inventory_verbatim`: constructor order now puts ScopeGuard before AutonomyDial. | Justified: this is #83's deliberate store-after-verification order. It is still an exact list assertion. |

### tests/test_bootstrap_state_paths.py (merge 1)

| Change | Ruling |
|---|---|
| `state_env` gains `setup_enrollment`. | Fixture only. |
| `_tree` now records `(name, is_dir, size, mtime_ns)`. | Stronger. |
| `test_halt_default_refused_on_windows_accepted_on_posix`, POSIX branch: `halt_file == "/etc/jarvis/HALT"` became `is None` plus `runtime.halt_file == enrolled HALT`. | Justified. The default is still validated: Runtime must not raise. The Windows branch is unchanged. It is weaker only in that it no longer pins the literal default value. This branch did not run on Windows (F-3). |
| `test_accepted_absolute_values_reach_constructors_verbatim`: SAFETY_DB and HALT moved from `forbidden_absolute` to `safety_paths`; kwargs gain `_defer_status`; `kill_switch.db_path` is asserted. | Justified. #83 moved those paths. Their protection is still asserted, and `test_runtime_protects_all_configured_state_paths_under_wide_root` checks it through `check_path`. |
| `test_absolute_data_derives_absolute_dbs`: KillSwitch receives `db_path is None`, and the bound db must equal the data-derived path. | Justified. |
| `test_posix_defaults_accepted_under_posixpath`: emulated enrollment; kwargs are None plus `_defer_status`; the bound db is checked. | Justified. It also stops the test from reading the real `/etc/jarvis`. |
| `test_cross_cwd_relative_halt_refused_absolute_halt_halted`, absolute case: `python -m core.bootstrap status` became a probe script that calls `bootstrap.main(["status"])` behind `emulate()`. | Justified, because monkeypatching does not cross processes. It is slightly weaker: the `__main__` entry is no longer exercised in that case. The relative case is unchanged. |

### tests/test_halt_parent.py (merge 2)

| Change | Ruling |
|---|---|
| Tests 1-7 and 7b run through the emulated anchor. Detail-text assertions were replaced by `_assert_fail_closed` (halted, FAIL_CLOSED, "cannot verify protected HALT"). Path-in-detail is kept for the missing-anchor and permission tests. | Justified, with the weakening in F-2. |
| `test_mistyped_parent_hides_operator_halt_no_longer` now also asserts HALT_FILE and "differs from the fixed manifest". | Stronger. |
| The two controls flip from armed/HALT_FILE to FAIL_CLOSED. | Accepted (section 2). Rename them (F-1). |
| Report tests 9-12 keep their assertions. `test_report_relative_halt_not_enforced` now deletes the manifest. | Justified (F-6). |
| `test_preflight_blocks_on_missing_halt_parent`: same assertions, with a mistyped configured path on an enrolled anchor. | Justified. |
| Added `test_report_halt_dir_check_alone_blocks_enforced`, the RA1 mutation killer that uses an `os` proxy local to the safety module. | A good addition. |
| Added `test_preflight_blocks_when_anchor_dir_disappears`. | A good addition. |
| `test_missing_parent_latches`: rename-away and rename-back. Asserts PROCESS_LATCH as before. | Justified. |

## 5. Test run (question 4)

Scratch worktree: `git worktree add --detach D:\jarvis-work\scratch\review83a 0bf5eda`. The worktree has since been removed.

Command, from 01-CORE-ENGINE:
`python -m pytest -q --basetemp D:\jarvis-work\scratch\review83a-tmp --ignore=tests/platform -p no:cacheprovider`

Result: **2 failed, 2543 passed, 28 skipped, 21 deselected, 26 xfailed** in 365.5 s, on Windows.

The only 2 failures are the known F-122 AUX pair (XPASS(strict)):
- `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]`
- `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[sub/AUX:]`

This is exactly what was expected, and it matches the worker's count in section 5 of the record.

## 6. Required before merge

1. Linux run of `tests/test_halt_parent.py`, `tests/test_bootstrap_state_paths.py` and `tests/test_bootstrap.py` (F-3).
2. Rename the two flipped controls, or record the ruling next to them (F-1). Optionally tighten the fail-closed cause assertions (F-2).
3. The section 3.4 ACCEPT changes the meaning of two Council-bound F-146 test names, so the owner decision record should note it ("Decided by: Aditya (owner) ... Second-person check: pending (Javed)"). I recommend ACCEPT. The decision is the owner's.
