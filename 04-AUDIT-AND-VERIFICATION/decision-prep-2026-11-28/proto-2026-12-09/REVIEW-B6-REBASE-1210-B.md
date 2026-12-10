# REVIEW-B6-REBASE-1210-B: independent adversarial review of fix/b6-rebase-1210

Date: 2026-12-10. Reviewer: Claude (independent, read-only). Did not read REVIEW-B6-REBASE-1210-A.md.
I formed the view below from the code (`git show --remerge-diff`, three-way diffs against each parent and the merge base, and the merged sources) before reading B6-REBASE-1210.md. The comparison is in section 6.

- Branch: `fix/b6-rebase-1210` (worktree `D:\jarvis-work\pr-ready\b6`)
- `324fe5f`: #81 `bundle/path-safety` @ 7bada3f merged into #83 `bundle/killswitch-b6` @ b4a6a1e (merge base b42e31e)
- `0bf5eda`: #87 `bundle/kernel-safety` @ 10de2ce merged in after that
- Nothing was edited, committed or pushed. The scratch worktree `D:\jarvis-work\scratch\review83b` has been removed again.

## VERDICT: PASS-WITH-FIXES

Neither merge loses, weakens, reorders or bypasses a safety property from either side. The fixes below are diagnostics, test naming, and a Linux test run. None of them is a safety regression. F5 is a pre-existing #83-vs-runbook gap that this merge did not introduce.

## 1. Safety properties (Q1)

What I checked, and what I found:

- **Validation still comes before KillSwitch and sqlite.** In `core/bootstrap.py:182-195`, #81's `_resolve_audit_db` and `_resolve_state_path` (DATA, SAFETY_DB, AUTONOMY_DB, HALT_FILE) all run on the *effective* values. That happens before `ExecutableBinding` (196) and before `KillSwitch(...)` (210). KillSwitch construction only calls `load_binding()`, which reads the fixed `/etc/jarvis` manifest. `_defer_status=True` means no sqlite opens until `status()` at 258, after the binding and store-separation checks. AutonomyDial and AuditLog open only at 265-266, when there is no blocker. #81's "refused before any resource" property holds. The F-109/F-144 event-spy tests are unchanged and pass.
- **No derived or relative path reaches KillSwitch.** Lines 207-208 pass the validated value verbatim, and only when the variable is present; otherwise they pass None. `KillSwitch._check_overrides` (`core/safety.py:339-345`) latches on any override that is not string-equal to the canonical manifest path. A relative, non-canonical or mismatched override therefore halts, and #81's validation refuses a relative override before that point anyway. I checked every caller: `bootstrap.py:210` is the only `KillSwitch(` call site in core/capabilities/infrastructure/security.
- **No override is silently accepted.** There is no path where an override is ignored. A mismatch gives `binding.BindingError` → latch + `_store_blocker` → stores are not opened and preflight reports go=False.
- **HALT read errors fail closed.** `status()` is byte-identical to #83's (`git diff b4a6a1e 0bf5eda -- core/safety.py core/safety_binding.py` touches only the docstring, imports and `enforcement_report`). The HALT check at `safety.py:394-401` reads the fixed `ANCHOR/HALT` through `pin_directory` (O_NOFOLLOW|O_DIRECTORY on every component, root-owned, non-writable) and `verified_flag`. Only a FileNotFoundError on a no-follow `stat(dir_fd=)` inside a pinned directory reads as absent, and `directory.verify()` after the yield catches an anchor that was removed or replaced in the meantime. Any other exception becomes FAIL_CLOSED. All F-146 cases are therefore still fail-closed: missing or mistyped anchor, anchor not a directory, dangling HALT symlink, non-ENOENT error on the entry, and a mistyped configured path (latches, and the operator's protected HALT is still reported as HALT_FILE).
- **enforcement_report can only be lowered.** At `safety.py:478-536`, the merged result is #83's evidence (binding + require_daemon + halt_present + anchor unwritable) AND F-146's `isabs(halt_file)` AND `S_ISDIR(stat(halt_dir))`. An unusable halt_file type yields "not absolute" instead of raising. ENFORCED is never more likely than under either parent.
- **Auto-merged files honour both sides:**
  - `security/protected_state_registry.py` is the exact union: #83's `safety_binding` source artifact and `safety_protected_paths()`, plus #87's `objections.pending` / `.tmp` registry entries.
  - `core/objection.py` and `tests/test_objection_durability.py` are identical to #87.
  - The F-115 files (`core/f108_clock.py`, `f108_launcher.py`, `f108_supervision.py`, `f108_worker.py`) and `core/reconciliation_sweep.py` are identical to #81. Their `Runtime()` callers catch `AuditConfigurationError` and gate on `preflight()["go"]` before touching `rt.audit` or `rt.autonomy`, so #83's `audit/autonomy = None` blocked state cannot crash them.
  - `main()` (`bootstrap.py:382-408`) keeps #81's typed `AuditConfigurationError` branch before the generic handler, and keeps #83's `status` guard (`rt.audit is not None`).
- **No test was removed by the merges.** In a three-way census of every `def test_*` across base/p1/p2/merge, the only tests absent from the merge are `test_bootstrap.py::test_absent_halt_file_reports_armed` and `test_h0.py::test_armed_by_default_when_nothing_is_set`. #83 itself removed both (present in base, absent in p1). Neither merge added any skip or xfail marker beyond `_symlink_or_skip` uses that were already in #87.

## 2. Symlink ruling (Q2)

| Case | #87 (F-146) alone | #83 alone | Merged (0bf5eda) |
|---|---|---|---|
| HALT is a dangling symlink | halted, FAIL_CLOSED | halted, FAIL_CLOSED (no-follow stat succeeds, regular-file check refuses) | same as #83 |
| HALT symlink to a real file | halted, source HALT_FILE | halted, FAIL_CLOSED (not S_ISREG) | same as #83 |
| Anchor/HALT parent is a symlink to a real dir | **ARMED** (os.stat follows) | halted, FAIL_CLOSED (O_NOFOLLOW pin refuses; load_binding fails at startup → latch + store blocker) | same as #83 |
| Anchor/parent is a dangling symlink | halted, FAIL_CLOSED | halted, FAIL_CLOSED | same as #83 |

- The merged behaviour is exactly #83's, which is strictly stricter than #87's. Every symlink case halts, and none reads as armed. That is fail-closed and acceptable.
- **Documented deployment.** HARDWARE_RUNBOOK.md creates `/etc/jarvis` with `mkdir`/`chown`/`chmod 755` (lines 130-132) and HALT as a plain `touch`ed regular file (150-151, 987-989). It uses no symlinks anywhere on the anchor or HALT path, so the symlink behaviour does not break it. (A separate, pre-existing runbook-vs-B6 gap is listed as F5.)
- **Ruling: ACCEPT.** One condition is recorded as F2: two F-146 control tests that the Council ruling named now assert the opposite outcome of their names. That supersession should be written down. It does not block the merge.

## 3. Findings

**F1 (Low, diagnostics; merge interaction): misleading "state path not absolute" blockers when the binding or stores are unavailable.**
- Where: `core/bootstrap.py:318-333` (#81's preflight re-test) reads `self.kill_switch.db_path`, `self.autonomy.db_path` and `self.kill_switch.halt_file`. Under #83 these can be None or the default when the binding fails or stores are unopened (`bootstrap.py:207-214`, `255-266`; `safety.py:323-335`).
- Reproduced on 0bf5eda (Windows, every env path absolute, JARVIS_SAFETY_DB unset, no manifest). Preflight listed `state path not absolute: JARVIS_SAFETY_DB` **and** `state path not absolute: JARVIS_AUTONOMY_DB`, alongside the real cause (`safety binding unavailable at startup ...`).
- When JARVIS_HALT_FILE is unset, the `/etc/jarvis/HALT` default also trips the HALT_FILE re-test on Windows.
- Impact: fail-closed (blockers are only added), but an operator is sent to chase a non-existent path misconfiguration.
- Fix: in the re-test, skip None attributes when `_store_blocker` is set or the binding is unverified (or report "unavailable").
- The worker noted only the AUTONOMY_DB case. The SAFETY_DB case is additional.

**F2 (Low, test naming / record): two Council-named F-146 controls are inverted under their old names.**
- Where: `tests/test_halt_parent.py:209` `test_halt_symlink_to_file_is_halt_file_source` and `:221` `test_symlinked_parent_to_real_dir_is_armed` now assert halted + FAIL_CLOSED.
- The behaviour is stricter and correct for B6. But the names (binding names from COUNCIL-halt-parent-fix-scope-1209-r1) state the opposite, and the ruling's pass criterion 8 is now satisfied in the reverse direction.
- Fix: rename the tests, or add a docstring that cites the supersession, and record a one-line owner/Council acknowledgement that B6 supersedes those two controls.

**F3 (Low, diagnostics; deliberate): F-146's cause-specific status detail is gone.**
- `status()` now reports a generic `cannot verify protected HALT: <OSError>` where F-146 reported "halt directory missing or unreadable: <dir>", "halt directory is not a directory" or "dangling symlink?".
- The ported tests replaced those detail assertions with `"cannot verify protected HALT"` plus `_names_path`. Every case still asserts halted + FAIL_CLOSED, so behaviour coverage is intact and only the diagnostic text is weaker.
- The report verdicts do keep F-146's cause phrases.

**F4 (Medium, verification gap): the HALT/anchor tests on Windows exercise the emulation, not the real pin.**
- `tests/_cp0708_service_worker.py:61-70` (`test_pin` / `TestDirectory`) replaces `safety_binding.pin_directory` (`core/safety_binding.py:373-409`) with a path-walk lstat emulation. The real Linux code (O_NOFOLLOW component walk, `dir_fd` stat) is not executed on Windows.
- Also skipped on Windows:
  - 4 real-symlink tests (`test_halt_parent.py:140, 155, 209, 221`)
  - the POSIX branch of `test_bootstrap_state_paths.py:204`
- Run the merged branch on Linux (CI or the Gate B VM) before stating that the F-146 properties hold on the deployment platform.

**F5 (Info, pre-existing in #83, NOT introduced by this merge): the runbook does not describe B6's enrollment.**
- HARDWARE_RUNBOOK.md:
  - line 146 makes `/srv/jarvis/data` jarvis:jarvis 0750
  - line 365 sets `JARVIS_SAFETY_DB=/srv/jarvis/data/jarvis_safety.db`
  - there is no `/etc/jarvis/safety-manifest.json` step, and nothing enforces HALT mode 0644 at lines 150-151
- `deploy/cp0708/README.md:11-15, 55` expects instead:
  - the fixed manifest
  - a root-owned sticky store at mode 1770 (and #83's own runbook edit adds `/srv/jarvis/safety`)
  - a HALT that is exactly root:root 0644
- Following the runbook verbatim on #83 alone, or on this merge, never reaches go=False→go. This is fail-closed, not unsafe.
- This is a documentation/owner item for #83, outside the merge's scope.

## 4. Test assertions changed vs the parents (Q3)

**`tests/test_bootstrap.py`**
- The F-109 "nothing created" checks changed from `list(data.iterdir()) == []` to `_assert_nothing_created`: exact names == the two enrollment files, plus an inventory of data + HALT dir (is_dir, size, mtime_ns) captured before the call and unchanged after it. This is a fixture-only change and it is not weaker. It also now covers the HALT dir.
- `_construct_with_fakes` now builds a real KillSwitch against the emulated enrollment. This is a fixture change.
- The constructor-order assertion now puts AutonomyDial after ScopeGuard. That matches #83's deliberate reorder, so it is not a weakening.
- The `events == ["runtime_attempt"]`, code, message and cwd-empty assertions are unchanged.

**`tests/test_bootstrap_state_paths.py`**
- The fixture now enrolls.
- `_tree` now also compares size and mtime, which is stronger.
- KillSwitch kwargs `halt_file`/`db_path` are now asserted `None` when the variable is absent, plus the bound path. This reflects #83's design (the manifest supplies the defaults). The effective default is still validated, because Runtime constructs without refusal.
- The safety DB and HALT moved from `forbidden_absolute` to `safety_paths`, and each value is still asserted protected.
- In `test_cross_cwd_relative_halt_refused_absolute_halt_halted`, the absolute case now runs `bootstrap.main(["status"])` through a probe script with emulation instead of `python -m core.bootstrap status`. Coverage of the `-m` entry point is slightly reduced (same `main`). The relative-refusal case is unchanged. This is acceptable.

**`tests/test_halt_parent.py`**
- All 14 binding scenarios were ported onto the enrollment, and each fail-closed case still asserts halted + FAIL_CLOSED.
- The detail-text assertions are weaker (F3).
- Two controls are inverted (F2).
- The mistyped-path case is stronger: it also asserts HALT_FILE is still seen, plus the mismatch message.
- Test 13 now blocks because of the override mismatch. The anchor-missing-after-startup case is covered by the new `test_preflight_blocks_when_anchor_dir_disappears`.
- The new `test_report_halt_dir_check_alone_blocks_enforced` keeps the F-146 RA1 mutation-killer on the B6 report.
- No test was removed, skipped or xfailed by the merges (section 1).

## 5. Hermetic run (Q4)

- Detached scratch worktree at 0bf5eda, run from `01-CORE-ENGINE`:
  `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\scratch\review83b-tmp --ignore=tests/platform`
- Result: **2 failed, 2543 passed, 28 skipped, 21 deselected, 26 xfailed** (371.7 s).
- The only failures are the known F-122 AUX pair: `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`, both XPASS(strict). This matches the expectation and the worker's counts exactly.

## 6. Comparison with the worker's notes (B6-REBASE-1210.md, read after forming the above)

- I agree with the conflict inventory, the bootstrap resolution, the status()/enforcement_report resolution, the symlink "opposite direction" point, the per-test table and the counts.
- What the notes do not mention:
  - F1's SAFETY_DB (and Windows HALT_FILE) variant of the spurious blocker
  - F5, the runbook/B6 enrollment gap, which matters if anyone deploys from the runbook
  - F4's point that Windows runs exercise the emulated pin, not just "4 symlink tests skip"
- The merge commit messages were not needed to reach these conclusions.
