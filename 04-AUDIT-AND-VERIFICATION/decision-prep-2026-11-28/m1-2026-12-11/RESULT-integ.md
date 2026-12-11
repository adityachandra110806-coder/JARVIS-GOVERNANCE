# RESULT — M0+M1 integration (Phase 3, owner Decision 45)

Status: **DONE.** All 10 branches are merged into `integrate/m1-night-shift`. Nothing pushed. Master untouched (`aec1c87`).

- Worktree: `D:\jarvis-work\m1\integ`, branch `integrate/m1-night-shift`
- Base: `b74ce9a` (`integrate/m1-base-1210`). Tip: **`484ce96`**. Working tree clean.
- Windows host only. No Linux run, no real container engine, full suite NOT run (brief rule).
- PowerShell only. Commit messages via `git commit -F`.

## 1. Commits (first-parent order)

| # | Commit | What |
|---|---|---|
| 1 | `c6fae5a` | Merge `fix/p4-containment4-linux` (4df8364) |
| 2 | `b875ec0` | Merge `m0/test-parity` (c89743b) |
| 3 | `eae025a` | Merge `m0/docs-quickwins` (875b14b) |
| 4 | `428f138` | Merge `m1/task-intake` (a63921d) |
| 5 | `b250096` | Merge `m1/repo-isolation` (3034a25) |
| 6 | `7816c32` | Merge `m1/sandbox-runner` (100e11f) |
| 7 | `6572a18` | Merge `m1/halt-watcher` (7576e5e) |
| – | `b1b74b7` | integration fix: procs resolves the sandbox module through sys.modules |
| 8 | `f57d70f` | Merge `m1/budget-guard` (28f593b) |
| – | `9647154` | integration fix: budget test context without a fake repo; tests for the merged run() chain |
| 9 | `95afb9e` | Merge `m1/evidence-report` (f4847ed) |
| – | `44688d5` | integration fix: WP-07/08 report tests use the real workspace and budget modules |
| 10 | `484ce96` | Merge `m1/sandboxed-tests` (1f14d29) |

Every merge is `--no-ff`; each message names the branch, its SHA and Decision 45.

## 2. Conflicts and how each was resolved

Merges 3, 4, 5, 6, 7 and 10 had no textual conflict (git merged `__main__.py`, `_common.py`, `terminal.py`, `api/server.py`, `daemon.py`, `pytest.ini` and the runbook by itself; I read the merged `run_cmd`, `build_daemon`, `terminal.py` and `daemon.start()` and they are correct).

| Merge | File | Resolution |
|---|---|---|
| 1 | `tests/platform/conftest.py` (add/add) | Union: `b6_binding` (base) + `isolated_pytest_ok` / `needs_isolated_pytest` (WP-00a). One docstring covers both. |
| 2 | `tests/platform/sim/test_sim_runall_p7.py` | Union of WP-00a (pytest-missing excuse) and WP-00b (optional-package skip). Feature test: skip when an optional package is missing, else WP-00a's `check_feature_result`. Report test: a failure is tolerated only if the scenario's optional package is absent OR it is excused for a missing isolated pytest; all WP-00a excuse tests kept unchanged. |
| 8 | `mission/engine.py` `run()` | ONE chain: `run()` -> budget hook (outermost, WP-06) -> new `_run_scoped()` (WP-03 task scope, body unchanged) -> `_run()`. Note: REVIEW-wp03 suggested isolation outermost; I followed the lead's order (budget outermost). A budget stop raised in the loop leaves `task_scope` first (its `finally` captures the diff and releases the worktree), then the hook ends the mission. Pinned by a new test. |
| 8 | `mission/engine.py` step boundary | Order is now: WP-05 `set_current_task` -> **halt check** -> **budget check** -> dispatch. WP-06 had the budget check before the halt check. To keep a budget stop out of the generic `runner error` handler it is carried out of the `try` and re-raised unchanged. Effect: on a halt no budget step is counted and the mission ends "halted by kill switch". |
| 9 | `mission/engine.py` step boundary | Kept all: WP-05 hook, budget stop, WP-07 `begin_capture()` before the try, WP-07 `record_step_evidence` for the halted step and the normal step. On a budget stop the (empty) capture is dropped before re-raising. |
| 9 | `mission/engine.py` `_finish` | Kept both: WP-05 `set_current_task(None)` first, then WP-07 reason redaction and `_capture_diff`. |
| 9 | `daemon/daemon.py` lifecycle audit wording | Kept WP-00c's `_preflight_note()` text at both call sites (`started`, `api_authorized`): "PREFLIGHT WAIVER (test/sim only): kernel preflight replaced in-process by '<name>' ...". WP-07's `_preflight_label()` is kept as an alias that returns the same text (one wording). WP-07's test `test_lifecycle_audit_row_names_a_preflight_waiver` now asserts "PREFLIGHT WAIVER" instead of "preflight WAIVED" (still asserts the replacement's name and no "strict preflight passed"). This test edit is inside merge commit `95afb9e`. |

Not a conflict but a brief item: `tools/_common.py run_cmd` composes as required without edits — WP-04 sandbox routing first (`require_sandbox` refusals), then the contained path, then the uncontained path through WP-05 `procs.run` (tree-tracked, `ProcessTrackingUnavailable` -> `ToolError`). WP-03 workspace resolution sits in `workspace_root()` / `contained()`.

## 3. Integration fixes (separate commits)

1. `b1b74b7` — `daemon/procs.py` `_stop_containers`: `importlib.import_module("jarvis_platform.sandbox")` instead of `from jarvis_platform import sandbox`. With the real sandbox package in the tree, two WP-05 tests that put a stand-in runner in `sys.modules` got the real `get_runner()` (None here) and counted 0. Same module in production; no behaviour change.
2. `9647154` — test-only:
   - `test_budget_guard_wp06.py::test_model_never_sees_the_limits` passed `"repo": "r"`; with WP-03 merged that starts real isolation and a fake path is refused (fail closed). It now carries `"actor": "op"`; budget assertions unchanged.
   - New `tests/platform/brain/test_integration_wrapper_chain_m1.py` (4 tests): halt before budget and no budget step counted; a budget stop is not a "runner error"; budget is outside the task scope and a budget stop releases the worktree (real git, user repo unchanged); no budget hook still runs inside the scope.
3. `44688d5` — test-only, `tests/platform/report/`:
   - `conftest.py` `fake_workspace` replaced the whole `jarvis_platform.workspace` package with a partial stand-in, which broke the engine's isolation hook (ImportError in 25 tests). It now uses the real module and stubs only `capture_diff`.
   - `test_no_workspace_module_is_recorded_not_raised` refuses the import only for `jarvis_platform.evidence.store`.
   - Two tests expected "budget module not available"; with WP-06 present the report says "no budget database exists in the data directory" (still NOT RECORDED).

No gate, fail-closed path or kernel file (`core/`, `security/`, `infrastructure/`) was changed by the integration itself.

## 4. Tests run

All from `D:\jarvis-work\m1\integ\01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\integ`. Prefix for every command: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\integ\bt-<label>`. Platform paths were always on one command line. Logs: `D:\jarvis-work\m1\pt\integ\log-*.txt` (from merge 2 on).

| After | Paths | Result |
|---|---|---|
| Merge 1 | `tests/platform/tools1 tests/platform/tier3build tests/platform/sim tests/platform/daemon tests/platform/api` | 544 passed, 14 skipped, 1 deselected |
| Merge 2 | `tests/test_dev_requirements_parity.py tests/test_optional_deps_lazy_import.py tests/test_bootstrap.py tests/test_f108_proposal.py tests/test_spawn_boundary_integration.py tests/test_review_regressions.py` + 5 `capabilities/tests` files (messaging_whatsapp, local_dispatcher, demo_harness, image_understanding, video_understanding) | 529 passed, 5 skipped, 9 deselected |
| Merge 2 | `tests/platform/sim/test_sim_runall_p7.py tests/platform/daemon tests/platform/api` | 205 passed |
| Merge 3 | `tests/test_deploy_runbook_sync.py tests/test_plan_safety_non_dict_steps.py tests/test_review_regressions.py` | 107 passed |
| Merge 3 | `tests/platform/daemon tests/platform/api tests/platform/deploy tests/platform/ambient/test_ambient_p3.py` | 243 passed, 1 skipped |
| Merge 4 | `tests/test_dev_requirements_parity.py` | 5 passed |
| Merge 4 | `tests/platform/daemon tests/platform/api` | 270 passed |
| Merge 5 | `tests/platform/workspace tests/platform/tools1 tests/platform/brain tests/platform/tier3build/test_coordination_p5.py tests/platform/test_b6_test_binding_scope.py tests/platform/daemon tests/platform/api` | 651 passed, 9 skipped, 1 deselected |
| Merge 6 | `tests/test_sandbox_runner.py tests/test_sandbox_validation_docker.py tests/test_deploy_runbook_sync.py` | 134 passed, 26 skipped (all `requires_docker`) |
| Merge 6 | `tests/platform/workspace tests/platform/tools1 tests/platform/deploy tests/platform/daemon tests/platform/api` | 625 passed, 10 skipped, 1 deselected |
| Merge 7 | `tests/test_sandbox_runner.py` | 117 passed |
| Merge 7 | `tests/platform/daemon tests/platform/api tests/platform/workspace tests/platform/tools1 tests/platform/tier3build tests/platform/brain tests/platform/test_b6_test_binding_scope.py` | **2 failed**, 729 passed, 19 skipped, 1 deselected -> fix `b1b74b7` |
| Fix `b1b74b7` | `tests/platform/daemon/test_halt_watcher_wp05.py` | 38 passed, 5 skipped (POSIX-only) |
| Merge 8 | `tests/platform/budget tests/platform/brain tests/platform/workspace tests/platform/planner/test_planner_p2.py tests/platform/tier3build/test_wiring_p7.py tests/platform/tools2/test_tools2_p4.py tests/platform/daemon tests/platform/api` | **1 failed**, 478 passed, 6 skipped, 2 deselected -> fix `9647154` |
| Fix `9647154` | `tests/platform/budget` ; `tests/platform/brain/test_integration_wrapper_chain_m1.py` | 48 passed ; 4 passed |
| Merge 9 | `tests/platform/report tests/platform/brain tests/platform/budget tests/platform/workspace tests/platform/tools2/test_voice_phone_p4.py tests/platform/tools2/test_tools2_p4.py tests/platform/tools2/test_tools2_audit_p4b.py tests/platform/tools1/test_audit_fixes_p4.py tests/platform/daemon tests/platform/api` | **3 failed, 25 errors**, 591 passed, 5 skipped (all in `tests/platform/report`) -> fix `44688d5` |
| Fix `44688d5` | `tests/platform/report tests/platform/brain tests/platform/budget tests/platform/workspace` | 193 passed |
| Merge 10 | `tests/test_sandbox_runner.py tests/test_sandbox_validation_docker.py` | 117 passed, 26 skipped |
| Merge 10 | `tests/platform/tools1/test_sandbox_test_run_m1.py tests/platform/tools1/test_tools1_p4.py tests/platform/core/test_dispatcher_scopes_p1.py tests/platform/brain tests/platform/daemon tests/platform/api` | 559 passed, 7 skipped |
| Final tip `484ce96` | `tests/test_deploy_runbook_sync.py tests/test_dev_requirements_parity.py tests/test_optional_deps_lazy_import.py tests/test_plan_safety_non_dict_steps.py tests/test_review_regressions.py` | 120 passed |
| Final tip `484ce96` | `tests/platform/sim tests/platform/tools1 tests/platform/tools2 tests/platform/tier3build tests/platform/tier3ops tests/platform/deploy tests/platform/planner tests/platform/core tests/platform/workspace tests/platform/budget tests/platform/report tests/platform/test_b6_test_binding_scope.py` | 989 passed, 17 skipped, 3 deselected |

Gaps in the evidence:
- After merge 9's fix, `tests/platform/daemon` + `api` were not re-run on their own; they ran green on the next tip (merge 10: 559 passed). The 3 files of the 9th merge's tools1/tools2 list ran green at the final tip.
- Not run at the final tip: the kernel suite (`tests/*.py` beyond the 5 files above), `capabilities/tests`, `tests/platform/ambient|approval|infra|p4world`. No integration edit touched them, but they are unproven on the tip.
- pytest on this host is 9.1.1 (the pin is 9.2.0).

## 5. Dropped, changed or uncertain

Nothing from any branch was dropped. Changed on purpose:
1. Audit wording: WP-07's "preflight WAIVED ..." text is gone; WP-00c's "PREFLIGHT WAIVER ..." is the one text (lead's rule). One WP-07 assertion changed to match.
2. Step-boundary order: halt check now runs before the WP-06 budget check (lead's rule). Behaviour difference from the WP-06 branch: a halted step is not counted against the step budget.
3. Four test files adapted to the merged tree (section 3). All are expectation/stand-in changes; no assertion about a safety property was weakened.

Things the lead should know (not fixed here; Phase 4 or owner):
1. **Isolation and per-task budgets are already live in the daemon path.** WP-02's `_run_item` passes `context["task"] = {id, repo, budget}`, WP-03 reads `repo`, WP-06 reads `id`/`budget`. So REVIEW-wp03 finding 2 is now an open exposure on this branch: **any directory is accepted as a task repo** (no approved-repo registry, no deny list for `JARVIS_APP`/`JARVIS_HOME`/`JARVIS_DATA`, no copy cap).
2. **Sandboxed runs are NOT registered with procs.** The brief's "sandboxed run registered with procs" needs `procs.register(task_id, container_task=True)`, which is on the do-not-do Phase 4 list, so I left it. Today `kill_all` stops only the *current* task's containers (WP-05 N-3 backstop); `kill_task` for a container-only task returns 0.
3. Sandbox routing is still inert (`register_task_workspace` / `active_task` not called), and `sandbox_test_run` refuses in production (`bound_task` not called). Both are the intended fail-closed state until Phase 4.
4. WP-07 `_capture_diff` needs `context["task"]["workspace"]`, which nobody sets, so the mission-end diff is not stored yet. When wiring it: with the budget outermost, a budget stop calls `_finish` AFTER the task scope closed (worktree already released) — take the diff from `isolation.last_result(task_id)`, not from a live worktree. Same for `IsolationError` -> `_finish`.
5. Three "current task" keys still exist (WP-03 ContextVar with `-rN` ids, WP-05 `set_current_task(mid)`, WP-06 thread-local task id). The budget kill tries both task id and mission id, so it works today; unification is Phase 4.
6. WP-06 `_stop` rewrites the mission reason through `store.update`, bypassing WP-07's write-time redaction in `_move` (report-side redaction still applies). Known from FIX-wp0708; unchanged.
7. The engine imports `jarvis_platform.workspace.isolation` and `jarvis_platform.daemon.procs` unconditionally per run/step. A broken install of either fails the mission (fail closed) — intended, but no test pins it.
8. Unused imports left in `tests/platform/report/conftest.py` (`sys`, `types`, `dataclass`) after the fixture change. Cosmetic.
9. Owner findings from Phase 2 are untouched: `PERMANENT_DENY` lacks `jarvis-platform`; `f108_clock` latch race; `/usr` read root; HARDWARE_RUNBOOK Stage 4 still says collection imports Pillow/OpenCV/Playwright.
