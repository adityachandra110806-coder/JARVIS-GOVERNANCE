# RESULT — Phase 4 lane F1 (cross-wiring), M1 Night Shift

Status: **DONE.** All 8 items are built and tested on Windows. Nothing pushed. No kernel file touched.

- Worktree `D:\jarvis-work\m1\p4f1`, branch `m1/wiring` (from `integrate/m1-night-shift` c488431).
- Commit: **`f6426e5`** "M1 Phase 4 F1: cross-wire the Night Shift work packages on one task key" (cites Decisions 39/41/43/45). Working tree clean.
- Not run: Linux, a real container engine, the full suite (brief rule).

## 1. The task key (the choice)

**The queue task id (`context["task"]["id"]`, as text) when the daemon supplied one; otherwise the mission id.**

- Why the queue id: it is the id the operator already has (`submit`, `list`, `cancel`, `report <id>`, `/api/tasks/<id>`); the budget row must survive a re-queue; it fits a container label.
- A mission with no queue task (chat, tests) uses its mission id.
- The rule lives in one place: new `jarvis_platform/task_wiring.py` (`task_key`). Its docstring is the written record of the choice.
- An id that is present but unusable (bool, float, list, blank) is refused, not replaced (fail closed).
- One detail: if the worktree/branch name `jarvis/night/<key>` was used before, isolation still appends `-r2`, `-r3` to the **directory and branch name only**. Procs, budget, sandbox and the report keep the plain key.

## 2. What was done, per item

| # | Item | Where |
|---|---|---|
| 1 | One key for WP-03/05/06/09/04 | `task_wiring.task_key`; used by `isolation._task_id_of`, `MissionBudgetHook.task_id_for`, the engine's `procs.set_current_task` |
| 2 | Sandbox routing + `bound_task` entered in the dispatching thread, removed at mission end | `task_wiring.task_runtime`, entered in `MissionEngine._run_scoped` inside the WP-03 task scope |
| 3 | `procs.register(key, container_task=True)` | same scope; at scope end `procs.kill_task(key)` runs before the worktree is released |
| 4 | Budget kill = the real `procs.kill_task(key)`, once | `budget/hook.py` `_on_exceeded` (it used to try task id and mission id) |
| 5 | Mission-end diff from `isolation.last_result()`; report reads `read_budget_record` | `evidence/store.py` `isolation_diff`, engine `_record_task_diff`; `report/morning.py` `_usage` (read-only, no `BudgetGuard` opened) |
| 6 | Planner never gets `context["task"]` | `task_wiring.planner_context`, used for the first plan and for revisions |
| 7 | `engine_enforcement_report()` surfaced | `JarvisDaemon._sandbox_engine`: status snapshot, `/api/state` (`sandbox_engine`), "daemon.started" audit row. `core/bootstrap.py` not edited |
| 8 | End-to-end test + halt variant + budget variant | `tests/platform/daemon/test_night_shift_e2e_m1.py` |

## 3. Files changed

New:
- `01-CORE-ENGINE/jarvis_platform/task_wiring.py`
- `01-CORE-ENGINE/tests/platform/daemon/test_night_shift_e2e_m1.py` (3 tests)
- `01-CORE-ENGINE/tests/platform/brain/test_task_wiring_p4f1.py` (38 tests)

Edited (platform): `mission/engine.py`, `budget/hook.py`, `evidence/store.py`, `report/morning.py`, `workspace/isolation.py` (`_task_id_of` only), `daemon/daemon.py`, `daemon/state.py`, `api/server.py` (one line in `_state`), `sandbox/__init__.py` (docstring only), `apps/contract/api-contract.json` (optional `sandbox_engine` property).

Existing tests changed (5 assertions/fixtures in 4 files; the commit message says "two", which undercounts):
- `tests/platform/budget/test_budget_guard_wp06.py`: kill list is `["T-1"]`, not `["T-1", mid]` (2 places); the planner context has no `task` at all.
- `tests/platform/budget/test_budget_fixes_wp06.py`: same kill list.
- `tests/platform/daemon/test_daemon_blockers_waiver_aud1211.py`: the "started" row now starts with the old text and continues with `; sandbox engine <status>`.
- `tests/platform/report/test_review_fixes_wp0708.py`: the budget stand-in now provides `read_budget_record` and fails if a `BudgetGuard` is constructed.

No safety assertion was weakened.

## 4. Tests run

From `D:\jarvis-work\m1\p4f1\01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\p4f1`, prefix `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\p4f1\bt-<label>`.

| Run | Paths | Result |
|---|---|---|
| Wide (before the last fixes) | `tests/platform/brain budget workspace report daemon api tools1/test_sandbox_test_run_m1.py tools1/test_tools1_p4.py tier3build planner core sim tools2 test_b6_test_binding_scope.py` | **4 failed**, 1051 passed, 13 skipped, 2 deselected (log `pt\p4f1\log-plat.txt`). All 4 were expectations of the old behaviour (two-key kill, `task` in planner context, report opening `BudgetGuard`) |
| After the fixes | `tests/platform/budget tests/platform/report tests/platform/brain/test_task_wiring_p4f1.py tests/platform/brain/test_integration_wrapper_chain_m1.py tests/platform/daemon/test_night_shift_e2e_m1.py tests/platform/daemon/test_daemon_blockers_waiver_aud1211.py tests/platform/api/test_api_contract_p7.py` | 190 passed |
| | `tests/test_sandbox_runner.py` | 117 passed |

Gap: the wide run was not repeated after the last fixes. The fixes touched `report/morning.py` (import line) and three test files; the directories they affect were re-run. The lead's integration run covers the rest.

## 5. Acceptance test (item 8)

`test_night_shift_e2e_m1.py`, real `build_daemon()`, real API server, real queue, engine, MissionRunner, kernel gates, real tools and real git:

1. **Happy path**: `POST /api/tasks` → daemon tick → worktree `jarvis/night/1` → `app_write_files` + `git add` + `git commit` + `sandbox_test_run` → DONE. `morning.verify("1") == []`. The report shows the diff (`calc/app.py`), exit codes and `3 passed, 0 failed`. The user repo's `original_fingerprint` digest is unchanged. Seen from inside the test step: isolation, procs, routing, `bound_task` and the budget all hold key `"1"`.
2. **Halt mid-run**: the kill switch is tripped while the "container" runs. The halt watcher calls `stop_task("1")`; mission FAILED "halted by kill switch"; queue INTERRUPTED; report verifies.
3. **Budget mid-run**: the wall-clock budget runs out while the "container" runs. The watchdog calls the real `procs.kill_task("1")` → `stop_task("1")`; mission `BUDGET_EXCEEDED:wall_clock`; the diff is still in the report (taken after the release); report verifies.

**[TEST-WAIVER]** `b6_binding` fixture (emulated kill-switch binding), sim preflight (named in the audit row), fake `SandboxRunner` injected by test DI, scripted planner. **No container was started; container isolation is not proven by this file.**

## 6. Behaviour changes the lead should know

1. **Sandbox routing is now live for tasks that name a repo.** On a host with no usable engine, `code_run`, `code_fix_loop`, the approved pytest and `sandbox_test_run` inside a task worktree are REFUSED (never run on the host). This is the designed fail-closed state; on this laptop it means such steps cannot succeed until the engine exists.
2. At the end of a repo task, everything still registered to the key is killed (process trees and containers) before the worktree is removed.
3. `/api/state` and the status snapshot have a new optional field `sandbox_engine`. The "daemon.started" audit row is longer.
4. A context task id of the wrong type now fails the mission ("budget guard unavailable: TaskKeyError") where the budget hook used to fall back to the mission id.

## 7. Not done, risks, merge notes

- **Merge with F2 (approved-repo registry, seen uncommitted in `p4f2`)**: my two new test files already set `JARVIS_APPROVED_REPOS` and keep the test repo outside `JARVIS_HOME`/`JARVIS_DATA`. Not tested against F2's code. F2 also edits `isolation.py`, `api/server.py`; my edits there are in other regions (`_task_id_of`, `_state`).
- **Engine check is a report, not a control.** The kernel preflight labels are not downgraded (instruction: do not edit `core/bootstrap.py`). On a rootful host the kernel can still print ENFORCED while `sandbox_engine` says ADVISORY. Owner decision still needed for the kernel side.
- The engine check now runs at every `JarvisDaemon.start()` (plus once in `startup_reap`). On a host with docker installed this is one extra `docker info` per start, also in tests.
- **Isolation still runs git after a halt** (diff capture and worktree removal when the scope closes). WP-07 review F4 wanted nothing started after a halt. I record what isolation captured; I did not change isolation's behaviour. Needs a decision.
- After a halt kills a step, the engine still asks the planner for one revision before it sees the halt at the next step boundary (existing behaviour, visible in the halt test: 2 planner calls).
- The legacy `_capture_diff` path (a caller passing `context["task"]["workspace"]`) is kept for the WP-07 tests; the daemon does not use it.
- WP-06 `_stop` still rewrites the mission reason without write-time redaction (known, unchanged).
- Threads not started with a copied context still see no task (WP-03/WP-09 named gap, unchanged): the test-run tool refuses there; workspace tools fall back to the global workspace.
- Docs/runbook not edited (lane F4). The key choice is documented in `task_wiring.py` only.
