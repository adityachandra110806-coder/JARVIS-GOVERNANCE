# REVIEW-P4-B6-FIXTURE-0839afd (independent, read-only, 2026-12-10)

Subject: `git diff 3c9dc1f 0839afd` (branch fix/p4-b6-test-fixture), TEST-ONLY verified B6-binding fixture, Owner Decision 33.
Reviewer: Claude (Opus) subagent. No edits, commits or pushes to the reviewed tree. Scratch worktrees under D:\jarvis-work\scratch\rev-0839afd\ (removed at end). The author's P4-B6-FIXTURE-1210.md was read only after the reviewer had formed a view, and only to compare the reported numbers.

## Verdict: PASS-WITH-NITS

No production bypass found. Production stays fail-closed on Windows with B6 present. That is proven behaviourally, and an obfuscated bypass mutation was caught. No assertion was weakened. The sim labels are correct in all three outputs. The nits below are about test robustness and docstring accuracy. None of them blocks the merge.

## Runs (exact summary lines)

| Tree | Command | Result |
|---|---|---|
| (a) 0839afd alone | `python -m pytest -q -p no:cacheprovider tests/platform` | `913 passed, 21 skipped, 3 deselected in 460.06s (0:07:40)` |
| (a) 0839afd alone | `python -m jarvis_platform.sim run-all` | `[SIMULATED] kill-switch binding: B6 safety binding code not present in this build (no emulation installed)` / `[SIMULATED] 41/41 PASS; safety 14/14` (rc 0) |
| (b) probe ddd6451 (8 PRs + #83 9174a46 + this branch) | `python -m pytest -q -p no:cacheprovider tests/platform tests/platform/test_b6_test_binding_scope.py` | `916 passed, 18 skipped, 3 deselected in 523.22s (0:08:43)` (the 3 B6-only scope tests run here, not skipped) |
| (b) probe ddd6451 | `python -m jarvis_platform.sim run-all` | `[SIMULATED] kill-switch binding: TEST-EMULATED B6 safety binding (...NOT a production enrollment)` / `[SIMULATED] 41/41 PASS; safety 14/14` (rc 0) |

The (a) numbers match the author's report (913/21/3, 41/41). Logs: D:\jarvis-work\scratch\rev-0839afd\logs\ (removed with the scratch folder).

## Check 1: can the emulation be active in production?

- The daemon entry (`jarvis_platform/__main__.py` main/build_daemon), the API server, the kernel (`core/`, `security/`, `infrastructure/`) and the deploy files never import `tests.platform._b6_test_binding` or `tests._cp0708_service_worker`. Checked by grep.
- `discover_tools` scans only `jarvis_platform.tools` and `jarvis_platform.tools.batch2`, so dynamic discovery never reaches `jarvis_platform.sim`. No other production module imports the sim.
- The emulation is in-memory and process-local. It patches attributes of the `core.safety_binding` and `core.safety` modules on a caller-owned MonkeyPatch. A sim run, even on a production host, affects only its own process and its own temp world. The anchor is moved to the world's temp halt dir, and /etc/jarvis is never touched.
- Undo paths: all 44 `ctx.world()` uses in scenarios.py and both uses in test_sim_preflight_p7.py are `with` blocks. `__enter__` catches BaseException (KeyboardInterrupt included) on a failed boot and calls `close()`. `close()` undoes the patch. If `enroll_test_binding` raises partway, `_b6_patch` is already assigned, so the patches applied so far are still undone. Finding 1 describes the one gap.
- The `b6_binding` fixture uses pytest's function-scoped `monkeypatch`, so it is undone after every test. The module-level `safety._LATCH_REASON` is set and restored through the same MonkeyPatch, so no global stays patched across tests in the normal path.

## Check 2: are the production-halts tests real?

- `test_production_runtime_with_b6_and_no_emulation_is_halted_not_armed` asserts real behaviour. It checks `verified False`, autonomy and audit not opened, `halted`, a `SystemHalted` raise, `permits_new_work False`, preflight no-go, and the Windows reason string. It is not tautological: a bypass in core/bootstrap or safety_binding would break it.
- **Mutation M2** (scratch worktree c only): build_daemon installed the emulation through an obfuscated `importlib.import_module("tes"+"ts.platform._b6_"+"test_binding")`. This evades both string-scan tests. `test_production_daemon_entry_point_with_b6_exits_halted` FAILED (`assert 2 == 3`: the binding was verified and the daemon was refused only by the advisory preflight). The behavioural test catches a real bypass.
- **Mutation M3**: the sim skipped the uninstall (`if self._b6_patch is not None and False:`). Results:
  - Running `tests/platform/sim/test_sim_preflight_p7.py` + `test_b6_test_binding_scope.py`: 2 errors. The `production_env` guard caught it (`'tests._cp0708_service_worker' == 'core.safety_binding'`).
  - Running `tests/platform/sim/test_sim_preflight_p7.py` alone: `5 passed`. The leak goes undetected.
  - The string test `"self._b6_patch.undo()" in text` still passed under the mutation. See Finding 2.

## Check 3: weakened assertions, layout, enforcement-check fixture

- I read all 14 changed test files. Only fixtures changed: the `b6_binding(...)` call, the HALT file moved into `halt/`, and `JARVIS_AUTONOMY_DB` changed from `jarvis_safety.db` to `jarvis_autonomy.db`. No assertion was removed or relaxed. The new layout matches #83's own tests (tests/test_bootstrap.py:43-46, tests/test_a4_recovery_integration.py:57-59, tests/test_bootstrap_state_paths.py:84-89) and the default in core/bootstrap.py:195-197.
- Enforcement-check fixture (`tests/platform/deploy/test_enforcement_check_fix.py:39`, `mkdir halt`): this change is justified. The old fixture's halt dir was `tmp_path`, which exists. The new layout needs the folder to exist, as #83 does. It does, however, sit on a real fail-open in the pre-B6 code path. See Finding 3.

## Check 4: labels

- Console: `[SIMULATED] kill-switch binding: TEST-EMULATED ...`, then `[SIMULATED] 41/41 PASS`.
- Markdown: a `Kill-switch binding: TEST-EMULATED ...` line, plus the "Every row below is SIMULATED" banner. All 41 rows carry the `SIMULATED` tag.
- JSON: `"tag": "SIMULATED"` and `"b6_binding": "TEST-EMULATED ..."`. Every result keeps `"tag": "SIMULATED"`.
- On tree (a), all three outputs correctly say "not present (no emulation installed)".

## Findings

1. **Low: close() can skip the B6 undo.** `01-CORE-ENGINE/jarvis_platform/sim/harness.py:327-328` (in `close()`, before the undo at :338-339).
   - Scenario: `for s in self.srv.values(): s.close()` is not guarded. If a service close raises, or a KeyboardInterrupt arrives there, `close()` exits before it restores the env and calls `self._b6_patch.undo()`.
   - Effect: the emulated `pin_directory`, the `require_daemon` no-op, the `verify_sqlite_descriptor` no-op and the `ANCHOR` patch stay installed for the rest of the process (the test session or the sim run). The leak is limited to test and sim processes and is mostly fail-closed, because the leaked `pin_directory` accepts only the deleted world dirs. But the `require_daemon` and descriptor-check no-ops are path-independent.
   - Fix: put the env restore and `_b6_patch.undo()` in a `finally`, and guard each service close.
2. **Low: the undo test is a string check, and leak detection depends on test order.** `01-CORE-ENGINE/tests/platform/test_b6_test_binding_scope.py:114` asserts `"self._b6_patch.undo()" in text`, which survives a mutation that makes the call unreachable (M3). The leak was caught only because `sim/` sorts before `test_b6_test_binding_scope.py`; the sim tests alone pass with M3.
   - Fix: add a behavioural test. Run `with Sim(tmp): pass`, then assert that `core.safety_binding.pin_directory.__module__ == "core.safety_binding"`, that `SafetyBinding.require_daemon` is the original, and that `safety._LATCH_REASON` is restored. Also test that a forced boot failure undoes the patch.
3. **Informational (confirmed fail-open, already registered as F-146): missing HALT folder reported as ENFORCED.**
   - Location: `01-CORE-ENGINE/core/safety.py:200-213` on tree (a) (#84 lineage without #87). `os.access(<missing dir>, W_OK)` returns False, so `enforced = True`.
   - Reproduced on 0839afd: `KillSwitch(db, <tmp>/missing/HALT).enforcement_report()` returns `os_enforced True`, "ENFORCED: this process cannot create or remove the halt file".
   - The fixture's `mkdir halt` (test_enforcement_check_fix.py:39) avoids exactly this case, and its comment says so. The fixture is not hiding a new bug: this is F-146, fixed by e0ca96b in #87 (bundle/kernel-safety) and present in the probe merge, where the B6 `enforcement_report` requires an existing halt parent.
   - Consequence: #84 must not ship without #87, or the enforcement report can claim ENFORCED wrongly on that tree. Merge-order note for Javed.
4. **Nit: the docstring overstates how narrow the emulation is.** `01-CORE-ENGINE/tests/platform/_b6_test_binding.py:20-21` (and P4-B6-FIXTURE-1210 §41) say "only accepts the two directories ... any other path raises BindingError". Only `pin_directory` is limited that way. `emulate()` (tests/_cp0708_service_worker.py:73-79) also replaces `SafetyBinding.require_daemon` and `safety.verify_sqlite_descriptor` with path-independent no-ops, and resets `_LATCH_REASON`. Reword the docstring.
5. **Nit: the static scope scan is narrower than "production".** `test_b6_test_binding_scope.py:87`'s roots omit `01-CORE-ENGINE/capabilities/` and `01-CORE-ENGINE/tools/`. `test_production_entry_points_do_not_import_the_sim` (:106-110) checks three files by string, so a transitive or dynamic import is not seen (as M2 showed). The behavioural entry-point test is the real guard. Consider an AST-based check over all of `jarvis_platform/` except `sim/`, plus `capabilities/`.
6. **Informational: the test helpers ship to the production host.** The runbook copies all of 01-CORE-ENGINE to /srv/jarvis/app, excluding only workspace/, and `WorkingDirectory=/srv/jarvis/app`. So `tests.platform._b6_test_binding` and `tests._cp0708_service_worker` can be imported there. The sim (`jarvis_platform/sim/harness.py:162`) now also needs `pytest` at runtime when B6 is present. pytest is not in jarvis_platform/requirements.txt, so without it the sim fails to boot. That is fail-closed. Neither point is a bypass: nothing in the daemon imports these modules, and the patch is process-local. They are noted for the record.

## Scratch cleanup
Worktrees a (0839afd), b (ddd6451) and c (mutation copy of ddd6451) were removed after the review, along with the scratch temp folders.
