# P4-B6-FIXTURE-1210 - TEST-ONLY B6 binding for platform tests and the sim (2026-12-10)

Owner Decision 33: #83 (B6 kill switch) stays strictly fail-closed in production. The laptop runs the kernel in WSL2. The tests and sim in #84 get a test-only fixture "as #83's own tests do". There is no production bypass.

- Branch: `fix/p4-b6-test-fixture` (local, NOT pushed). Worktree: `D:\jarvis-work\p4\b6fixture`. Base: feat/p4-integrate `3c9dc1f`. **Commit `0839afd`**.
- Kernel diff against master (`01-CORE-ENGINE/core`, `security`, `infrastructure`): **empty**. I checked this with `git diff --stat master HEAD -- ...`.
- Nothing was pushed. Master was not touched. The integrate and containment3 worktrees were not touched. Codex was not used.

## Problem (reproduced)

On the trial merge `3843541`, `tests/platform/brain/test_real_runner_p2.py` gave 4 ERRORs with `AttributeError: 'NoneType' object has no attribute 'set_level'`, the same as in TRIAL2-1210. The cause is in #83's `Runtime.__init__`: when `kill_switch.binding_report()` is not verified, it latches halt and leaves `autonomy`/`audit` as None. On Windows the binding check fails with `core/safety_binding.py` "Linux descriptor and mount checks unavailable". That behaviour is correct for production and I did not change it.

## Design

1. **`tests/platform/_b6_test_binding.py`** (TEST-ONLY, under tests/):
   - `enroll_test_binding(db, halt, monkeypatch)` calls #83's own `tests/_cp0708_service_worker.enroll_runtime`. That helper emulates Linux directory pinning for one disposable (db, halt) layout (`disposable_pin` refuses any other directory). It runs the real enrollment primitives from `deploy/cp0708/jarvis-safety-maintenance` and puts every patch on a MonkeyPatch that the caller owns.
   - It returns False and does nothing when `core/safety_binding.py` is absent (#84 alone).
   - If B6 is present but #83's helper is missing, it raises an error rather than silently doing nothing.
   - It refuses to run without a MonkeyPatch.
2. **`tests/platform/conftest.py`**: adds the fixture `b6_binding(db, halt)`, which wraps the function above with the test's own `monkeypatch`. The patches are undone at teardown.
3. **Platform fixtures and tests that build a real Runtime/KillSwitch** call `b6_binding(...)` before construction:
   - brain, tier3build and p4world conftests
   - approval_kernel_p5, ops_kernel_gates_p5, computer_p4, voice_phone_p4
   - api_preflight_gate_fix, daemon_lifecycle_fix, enforcement_check_fix
   - api_p6, api_contract_p7, api_adversarial_p7

   They also take the two layout changes that #83 made to its own tests:
   - `JARVIS_AUTONOMY_DB` is now `jarvis_autonomy.db`. B6 refuses an autonomy store that overlaps the safety DB.
   - The HALT file sits in its own `halt/` directory. B6 refuses a DB inside the anchor directory.

   No assertion was removed or relaxed. In `test_enforcement_check_fix`, the halt directory is created explicitly so that #84's pre-B6 kernel still reports ADVISORY. A missing directory had made that kernel report the kill switch as `os_enforced = True`.
4. **Sim (`jarvis_platform/sim/harness.py`, `runner.py`)**:
   - Each `Sim` world enrolls the TEST-ONLY emulation for its own temp layout, and only when B6 is present. It undoes the emulation in `close()`.
   - `__enter__` now calls `close()` when boot fails. Before this, a failed boot leaked `JARVIS_*` environment variables into later tests, which caused the 2 `capabilities/tests/test_memory_documents_mission_integration.py` failures in TRIAL2.
   - The autonomy DB is separated from the safety DB here too.
   - `run-all` prints `[SIMULATED] kill-switch binding: TEST-EMULATED B6 safety binding (tests/platform/_b6_test_binding.py: emulated Linux directory pinning on a disposable enrollment; NOT a production enrollment)`. It writes the same line into the Markdown and JSON reports (`b6_binding` key).
   - Without B6 it says "B6 safety binding code not present in this build (no emulation installed)".

## Why it is test-only and cannot reach production

- The emulation lives under `tests/`. It does nothing unless a caller passes it a MonkeyPatch, and it accepts only the two directories of the disposable layout it enrolled.
- `jarvis_platform/__main__.py`, the daemon, the API server, the kernel and the deploy files never import it. The only non-test caller is the `[SIMULATED]` sim harness, and only when B6 is present.
- `tests/platform/test_b6_test_binding_scope.py` checks this statically:
  - No file in `jarvis_platform/` (except `sim/harness.py`), `core/`, `security/` or `infrastructure/` names `_b6_test_binding`, `_cp0708_service_worker`, `enroll_test_binding` or `enroll_runtime`.
  - No deploy file names the emulation.
  - The production entry points do not import the sim or `tests.`.
- The kernel is unchanged, so a production process on Windows with B6 present still halts. The test below proves it.

## The production-halts tests (`tests/platform/test_b6_test_binding_scope.py`)

Both tests skip when B6 is absent. They use the platform temp layout with **no** emulation, reset the process latch first, and assert that `pin_directory`/`require_daemon` are the real `core.safety_binding` functions.

- `test_production_runtime_with_b6_and_no_emulation_is_halted_not_armed` asserts:
  - `binding_report()["verified"] is False`
  - `rt.autonomy is None and rt.audit is None`
  - `status().halted is True`
  - `assert_running()` raises `SystemHalted`
  - `permits_new_work() is False`
  - preflight `go is False` with blockers
  - on win32, the detail contains "Linux descriptor and mount checks unavailable"
  - the switch is still halted on a second read
- `test_production_daemon_entry_point_with_b6_exits_halted`: `jarvis_platform.__main__.main(["once"]) == EXIT_HALTED == 3`, and the output starts with `refused:` and contains "halted".

Also in the same file: a test that the emulation does nothing without B6, a test that it refuses without a MonkeyPatch, and a test that the sim label is correct.

## Verification

**(1) `fix/p4-b6-test-fixture` alone (`0839afd`, no B6 code)**, run from `01-CORE-ENGINE`:
- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\scratch\b6fix2-tmp\v1d tests/platform` gave **`913 passed, 21 skipped, 3 deselected in 226.69s`**, 0 failed. Log: `D:\jarvis-work\scratch\b6fix2-tmp\v1d.log`. The 3 B6-only tests in the scope file skip here.
- `python -m jarvis_platform.sim run-all` gave **`[SIMULATED] 41/41 PASS; safety 14/14`**. Log: `v1-sim.log`.

**(2) Scratch merge on the trial base**: `3843541` + fix/b6-rebase-1210 at its current HEAD **`9174a46`** (merged cleanly) + `fix/p4-b6-test-fixture` `0839afd` (merged cleanly), giving HEAD `ddd6451` on the local branch `scratch/p4-b6fixture-probe`.
- From the repo root, `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\scratch\b6fix2-tmp\full1` gave **`3591 passed, 46 skipped, 25 deselected, 5 xfailed, 8 warnings in 853.67s`**. That is **0 failed and 0 errors**; TRIAL2 step 8b had 91 failed and 31 errors. Log: `full1.log`.
- The sim on the merged tree printed the TEST-EMULATED label line, then **`[SIMULATED] 41/41 PASS; safety 14/14`**. Log: `full1-sim.log`.

**(3) Kernel diff against master** for core/security/infrastructure on `fix/p4-b6-test-fixture`: empty.

## Housekeeping

- The probe worktree `D:\jarvis-work\scratch\b6fix-probe2` was removed. Its branch `scratch/p4-b6fixture-probe` (`ddd6451`, local only) was kept.
- I dropped the temporary probe stash.
- `fix/p4-b6-test-fixture` is not pushed. It needs the usual decision record and review before any PR.

## Review fixes (REVIEW-P4-B6-FIXTURE-0839afd, PASS-WITH-NITS) - commit `ed1e487`

This is one new commit on `fix/p4-b6-test-fixture`, on top of `0839afd`. It is not an amend and it is not pushed. The kernel diff against master is still empty.

- **F1:** `jarvis_platform/sim/harness.py` `Sim.close()` now undoes the TEST-ONLY emulation and restores the saved env in `finally`, using nested `try/finally`.
  - Each service close is guarded. The remaining services still close, and the first error is re-raised after cleanup.
  - A raising close, or a `KeyboardInterrupt`, can no longer leave the patch installed.
- **F2:** I added behaviour tests to `tests/platform/test_b6_test_binding_scope.py` and dropped the old text check for `self._b6_patch.undo()`. All of them need B6.
  - `test_sim_world_installs_then_uninstalls_the_emulation`
  - `test_sim_world_uninstalls_the_emulation_after_a_failed_boot`: `build_daemon` is forced to raise after the emulation is installed.
  - `test_sim_close_uninstalls_the_emulation_when_a_service_close_raises`: run once with `RuntimeError` and once with `KeyboardInterrupt`.

  Each test holds a sentinel halt-latch value and a clean env. It then asserts that every patched object is again the identical original object (`is`), that the latch is back to the sentinel, and that the env is restored. The patched objects are `safety_binding.ANCHOR`, `pin_directory`, `SafetyBinding.require_daemon`, `safety.verify_sqlite_descriptor` and `_sqlite_descriptor_identities`.

  **Mutation proof** (scratch copy in `D:\jarvis-work\scratch\b6fix-probe3`, each test run on its own):
  - Skipping the uninstall (`if self._b6_patch is not None and False:`): all 4 failed (`1 failed` each), for example "safety_binding.ANCHOR was not restored after the Sim world closed".
  - Putting back the pre-fix `close()` from `0839afd`: both service-close cases failed.
  - The file was restored afterwards and its hash matches the branch.
- **F4:** the `_b6_test_binding.py` docstring now states exactly what the emulation changes:
  - Narrowed to the disposable layout: directory pinning (`ANCHOR` and `pin_directory`, accepting only the halt directory and the DB directory).
  - Replaced for all paths while installed: `SafetyBinding.require_daemon`, `safety.verify_sqlite_descriptor` and `_sqlite_descriptor_identities` become no-ops.
  - Reset: `_LATCH_REASON` is set to None and restored when the MonkeyPatch is undone.
- **F5:** the forbidden-reference scan now also covers `tools/`, with all names. It also covers `capabilities/`, but only for this emulation's names. #83's own `capabilities/demo_harness.py` uses its `_cp0708_service_worker` helpers; that is a #83 matter and out of scope here.
- **F3 (informational, F-146) and F6 (informational):** no change.
  - F3: #84 must not ship without #87. That is a merge-order note for Javed.
  - F6: the test helpers are copied to the host with 01-CORE-ENGINE. The sim needs pytest when B6 is present.

### Re-verification after `ed1e487`

- **(1) Branch alone:** `tests/platform` gave **`913 passed, 25 skipped, 3 deselected in 436.25s`**, 0 failed. The 4 new B6-only tests skip here. Log: `D:\jarvis-work\scratch\b6fix2-tmp\v2.log`. The sim gave **`[SIMULATED] 41/41 PASS; safety 14/14`** (`v2-sim.log`).
- **(2) Probe merge:** new scratch worktree `D:\jarvis-work\scratch\b6fix-probe3`, branch `scratch/p4-b6fixture-probe3`. It is `3843541` + `9174a46` + `0839afd` + `ed1e487`, HEAD `a4bd573`, and every merge was clean.
  - Full suite from the repo root gave **`3595 passed, 46 skipped, 25 deselected, 5 xfailed, 8 warnings in 735.81s`**, with 0 failed and 0 errors (`full2.log`). The 4 extra passes compared with the earlier 3591 are the new B6-only tests. This run includes all 41 sim scenarios through `tests/platform/sim/test_sim_runall_p7.py`, and all 41 passed.
  - The standalone `python -m jarvis_platform.sim run-all` on this merge **was not completed**. Claude Code stopped the background job because the system was critically low on memory, and that sim command was the last step. `full2-sim.log` is empty. I did not restart it, as the tool instructed.
  - To finish the check, run this from `D:\jarvis-work\scratch\b6fix-probe3\01-CORE-ENGINE` when memory allows: `python -m jarvis_platform.sim run-all`. That is why the probe3 worktree is still there; remove it with `git worktree remove` afterwards and keep the branch.
- **(3) Kernel diff against master:** empty.
