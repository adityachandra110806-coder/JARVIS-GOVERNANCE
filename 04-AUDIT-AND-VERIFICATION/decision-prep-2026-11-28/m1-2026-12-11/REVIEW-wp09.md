# REVIEW: WP-09 sandboxed test-run class (branch m1/sandboxed-tests, commit 4cdf9ae)

Reviewer: independent Opus reviewer (Decision 45). Read-only. Diff base `integrate/m1-base-1210`.

## Verdict: PASS-WITH-FIXES (one BLOCKING: workdir fallback)

The no-host-process path, the exact argv re-check, the literal `network=False`, the dispatcher
binding check, terminal_admin DENIED, and the zero kernel diff all hold, and I checked each in code.
The blocking problem is the workdir. When no task is bound (true today, because nothing calls
`bind_task`), the tool falls back to the whole `JARVIS_WORKSPACE` root, plus a subdirectory the
model chooses. WP-04 mounts that directory read-write into the container. That breaks the contract
clause "the workdir is the task worktree" and the focus item "not model-chosen".

## What I checked

| Focus item | Result | Evidence |
|---|---|---|
| Never spawns a host process, no fallback | HOLDS | `tools/sandbox_test.py` imports only `importlib`, the policy module and `_common.{ToolError, contained, workspace}`. No subprocess, run_cmd or os.system. If the runner is None, the module is missing, get_runner is not callable or raises, or `run` is not callable, the tool raises ToolError before doing anything (`_resolve_runner`, lines 55-68; refusal at 117-121). A structural test and a spawn spy (Popen, os.system, os.spawn*/exec*, run_cmd) pin this. |
| argv re-validated exactly | HOLDS | `validate_argv` runs on every call, compares a token-exact, case-sensitive prefix with the 6 contract entries (matches BRIEF-M1 line 105 exactly), refuses `;&|`$<>`, CR, LF and NUL, caps size, and refuses absolute, drive, `~` and `..` path arguments. The extra args after the prefix (e.g. `-p plugin`, `go test -exec x`) are disclosed as best-effort; the container is the control. |
| network=False literal | HOLDS | `runner.run(argv, ..., network=False, env=None, task_id=_TASK_ID)` (line 125). Unknown step params (`network`, `env`, `runner`, ...) are refused by `_ALLOWED_PARAMS`. WP-04's `build_run_argv` also refuses network unless the constructor allows it. |
| workdir bound to the task worktree, not model-chosen | **FAILS when unbound** | See finding 1. When bound it holds, except that the step may narrow to a subdirectory (finding 3). |
| Dispatcher binding prevents relabelling | HOLDS | `_sandbox_test_binding_error` runs at construction and on every `__call__`. The action name must map to exactly `run_sandboxed_test`, with tier `== 1` (not bool) and scopes `== ["proc.spawn.sandbox_test"]`. Relabelling another command as this action gives no host path, because the bound function re-validates argv and only uses the runner. Sim and tier3/build also build `ToolDispatcher`, so the check applies there too. |
| terminal_admin pytest still DENIED, no approver | HOLDS | `terminal.py` untouched. `test_c_*` (real Runtime, MissionRunner, production_dispatcher, approver None) gives DENIED, tier 3, and "absence is not consent" at APPROVE_TO_ACT and ACT_AND_REPORT, even with a sandbox runner installed. Under-declaring the tier is refused too. |
| Kernel diff really zero | HOLDS | `git diff --name-only base...HEAD -- core security infrastructure` is empty. Only 4 files changed (2 new modules, dispatcher.py +27, 1 new test file). pytest.ini and conftest are untouched. |
| Tier 1 / scope | Matches Decisions 41/43 | `SANDBOXED_TEST_TIER = 1`, scope `proc.spawn.sandbox_test`, added to `DAEMON_SCOPES` with the decision cited. Not recorded in `core/tool_registry.py`, which is allowed ("or a platform policy module"). |

## Findings

1. **BLOCKING: an unbound tool runs tests with the whole workspace root mounted read-write, and the workdir can be model-chosen.**
   `jarvis_platform/tools/sandbox_test.py:71-73` (`_task_workdir`: `if _TASK_WORKDIR is None: return workspace(params)`).
   - Nobody calls `bind_task` yet (the RESULT admits it), so in production every run takes this branch.
   - `_common.workspace(params)` returns `JARVIS_WORKSPACE`, or any directory under it named by the step's `workspace` param, and **creates** it (`os.makedirs`).
   - WP-04 (`sandbox/docker.py:166-179, 233`) bind-mounts that directory read-write at /work. So arbitrary test code (the workspace's own conftest.py, npm scripts, build.rs) runs with write access to every other task's worktree, `.jarvis_runs/*` and anything else under the root. Or it runs in another task's worktree that the model picked.
   - This breaks BRIEF-M1 line 106 ("the workdir is the task worktree").
   - Acceptance test (a) passes only because it asserts `workdir == kernel.ws` (the workspace root), so it proves the wrong thing.
   - **Fix:** fail closed when unbound. `if _TASK_WORKDIR is None: raise ToolError("sandbox_test_run refused: no task worktree is bound")`, and drop the `workspace(params)` fallback. Change test (a) to call `bind_task(<tmp worktree>, "task1")` and assert the runner's workdir is that path. Add a test that the unbound tool refuses and the runner is never called. This keeps the tool useless until the lead wires `bind_task`, which is the correct fail-closed state.

2. **SHOULD-FIX: `bind_task` is a process-wide mutable global with no scoping, so a stale or concurrent binding is possible.**
   `sandbox_test.py:38-52`. If the wiring binds at task start and an exception path skips the unbind, the next task's tests run in the previous task's worktree, under the previous task id. That mislabels the container for WP-05 `kill_task`/`stop_task`. Two tasks at once (any concurrent worker) race on one global.
   **Fix:** make it a context manager (`with sandbox_test.bound_task(ws.path, ws.task_id): ...`) that always restores None, and add a lock or `contextvars.ContextVar` so the binding is per-thread or per-context. Also require `task_id` whenever `workdir` is set (today `bind_task(path, None)` is accepted and the container is labelled NO_TASK, so halt cannot target it).

3. **SHOULD-FIX: the step can still pick a subdirectory inside the bound worktree.**
   `sandbox_test.py:79-85` (`params["workspace"]` goes through `contained(root, req)`). The subdirectory is contained, but it is model-chosen, and it becomes the mount source, so the mount shrinks to a subtree, which is harmless. The focus item says the workdir is not model-chosen, though.
   **Fix:** mount the bound worktree always, and pass a narrowed directory (if kept at all) as WP-04's `cwd=` extension (`docker.py:181`), which stays inside the same mount. Or remove `workspace` from `_ALLOWED_PARAMS`.

4. **SHOULD-FIX: a runner exception is retriable.**
   `sandbox_test.py:127-129` returns `{"ok": False, ...}` without `final`. WP-04 raises `SandboxRefused` (nothing ran: bad workdir, socket in workdir, bad task id) or `SandboxUnavailable`. Re-planning around those is pointless, and for an exception raised mid-run the outcome is unknown.
   **Fix:** for an exception after `run()` may have started, return `final: True` (outcome unknown). For `SandboxRefused`/`SandboxUnavailable`, raise `ToolError` (non-retriable). Match the class name, so there is no hard import dependency on WP-04.

5. **NIT:** `_resolve_runner` catches only `ImportError` at import time (line 59). Any other import-time exception propagates. This is still fail-closed (nothing runs), but the error is not the clean refusal message. Catch `Exception` there and return None.

6. **NIT:** `is_sandboxed_test_run` (the contract function) is not called on the production path. It also does not check the workdir condition from the contract. The tool enforces the same rules inline, so this is not unsafe, but the documented qualifying function and the enforcement could drift. Either call it from `run_sandboxed_test` after resolving the runner, or state in its docstring that it is advisory or for tests only.

7. **NIT:** `bind_task` accepts a relative path, which `pc.resolve` resolves against the process cwd. Require `os.path.isabs(workdir)`.

8. **NIT:** `_escapes_workdir` misses path values that come after a separate option token, such as `-o cache_dir=/x` or `--rootdir /x`. The second token is not dash-led, so it is not caught when it holds `=`, although a bare `/x` is caught. This is best-effort and disclosed as such. Only worth a comment.

## Safety checklist

- No gate weakened. The autonomy, scope and kill-switch paths are unchanged; the kill-switch test shows a halted switch blocks the run. Fail-closed holds everywhere except finding 1. "Absence is not consent" holds for terminal_admin.
- No TEST-ONLY waiver reachable from production. The fake runner is injected only through `sys.modules` in tests, and the tool has no injection parameter. `b6_binding` is used only in the test fixture.
- No bypass flag.
- Labels are honest. The argv checks are "best-effort, not a boundary"; the container is "sandbox-enforced (tested config)"; nothing claims "OS-enforced". The RESULT states honestly that the run was never against a real container.

## Acceptance

Tests (b) through (f) prove their criteria against the real kernel and dispatcher. Test (a) proves unattended dispatch at APPROVE_TO_ACT, but with the workspace root as workdir (finding 1), and only against a fake runner. The roadmap criterion "pytest runs unattended inside the container" is unproven until a `requires_docker` end-to-end test exists after the WP-04 merge. No such test exists yet; add it at integration.

## Test runs (worktree D:\jarvis-work\m1\wp09\01-CORE-ENGINE, TMP/TEMP = D:\jarvis-work\m1\pt\rev-wp09)

- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp09\bt tests\platform\tools1\test_sandbox_test_run_m1.py tests\platform\core\test_dispatcher_scopes_p1.py tests\platform\tools1\test_tools1_p4.py`: **161 passed, 1 skipped** (the skip is pre-existing, in test_tools1_p4).
- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp09\bt2 tests\platform\brain\test_audit_fixes_p2.py tests\platform\brain\test_review_fixes_1210.py` (these pin the tool catalog): **24 passed**.

## Integration notes for the lead

- **Wiring required:** where WP-03 `prepare_task_worktree()` returns a `TaskWorkspace`, bind it with `bind_task(ws.path, ws.task_id)` (after fix 2, a scoped context manager), and unbind on `release()`. Until then, after fix 1, the action refuses, which is the intended fail-closed state.
- **WP-04 interplay:** the call signature matches WP-04's `DockerRunner.run` (`workdir`, `timeout_s`, `network`, `env`, `task_id`). WP-04's `max_timeout_s` must be at least `MAX_TIMEOUT` (3600 s), or long runs are refused with `SandboxRefused`; check the defaults agree. The sandbox image must contain the toolchains (python+pytest, node/npm, go, cargo) and pre-installed dependencies, because the run has no network. Otherwise most allowlisted commands fail inside the container.
- **WP-05:** containers are labelled with `_TASK_ID`. While unbound, or bound without a task id, that is `NO_TASK`, and `kill_task(task_id)` will not stop them; only `kill_all` does. Fix 2's "task_id required" closes this.
- **Hot file `tools/dispatcher.py`:** two marked one-line hooks plus one `DAEMON_SCOPES` line. This is low collision risk, but any other branch that edits `DAEMON_SCOPES` or `ToolDispatcher.__init__`/`__call__` will produce a textual conflict. Keep both hook calls when merging.
- The PR's Decision section must cite Decision 41 (and 43 for tier 1 / scope approval) and the `DAEMON_SCOPES` addition. Second-person check: pending (Javed).
- `core/tool_registry.py` has no entry. A planner that over-declares the tier gets the approval path (fail-safe); under-declaring is refused by the dispatcher. An optional kernel pin later would be a protected-file change and needs its own decision.
