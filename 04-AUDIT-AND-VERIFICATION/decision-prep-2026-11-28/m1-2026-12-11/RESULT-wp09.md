# RESULT — WP-09 Sandboxed test-run class (AUD-1211-013; Decisions 39, 41)

Status: **COMPLETE on the platform side; one design point needs an owner/reviewer look (tier 1, see "Design").**

- Worktree: `D:\jarvis-work\m1\wp09`
- Branch: `m1/sandboxed-tests`
- Commit: `4cdf9ae2f936f124c94d39c9eb26c30950d826b1` (one commit; not pushed)

## Files changed (paths under `01-CORE-ENGINE/`)

| File | Change |
|---|---|
| `jarvis_platform/permissions/sandboxed_test_run.py` | NEW. Policy data: `SANDBOXED_TEST_COMMANDS`, `SANDBOXED_TEST_ACTION = "sandbox_test_run"`, `SANDBOXED_TEST_TIER = 1`, `SANDBOXED_TEST_SCOPE`; `validate_argv()`; `is_sandboxed_test_run(step, sandbox_result_or_runner)`. |
| `jarvis_platform/tools/sandbox_test.py` | NEW. The tool `sandbox_test_run` (`run_sandboxed_test`), plus `bind_task(workdir, task_id)` for trusted wiring. |
| `jarvis_platform/tools/dispatcher.py` | +27 lines. Scope `proc.spawn.sandbox_test` added to `DAEMON_SCOPES`; `_sandbox_test_binding_error()` called at two marked hook points (construction and every call). |
| `tests/platform/tools1/test_sandbox_test_run_m1.py` | NEW. 132 tests. |

**No kernel file is changed** (`core/`, `security/`, `infrastructure/` untouched). `terminal.py` is untouched.

## Design, and why it changes the least kernel code

The kernel diff is zero.

- `core/autonomy.py` already admits tier <= 1 unattended at APPROVE_TO_ACT, tier <= 2 at ACT_AND_REPORT, and blocks every tool call at OBSERVE / PROPOSE.
- The new action is registered at **tier 1** and its only implementation is sandbox-bound, so the existing gates give exactly the Decision 41 behaviour with no approval-logic change.
- `terminal_admin` is not touched, so `python -m pytest` on the host is still tier 3 and DENIED with no approver.

**Deviation from the task's stated preference (tier 2): please confirm.** The task preferred a recorded tier of 2. Tier 2 does not run unattended at APPROVE_TO_ACT: the autonomy table's ceiling there is 1, so a tier-2 step is `blocked_by_autonomy`. Meeting "pre-authorized at APPROVE_TO_ACT and above" with tier 2 would need an edit to `core/autonomy.py` or `core/mission_runner.py`. I chose tier 1 over touching the kernel. If the owner wants tier 2 (unattended only at ACT_AND_REPORT), change `SANDBOXED_TEST_TIER` to 2; the tests for (a) at APPROVE_TO_ACT would then have to change.

What makes tier 1 defensible is entirely inside the tool:

1. It re-validates argv on every call (the step is planner-controlled). Token-exact prefix match against the allowlist; shell metacharacters, NUL and newlines refused; absolute paths and `..` refused (best-effort, not a boundary).
2. It runs only through `jarvis_platform.sandbox.get_runner()`, with the literal `network=False`.
3. If the runner is None, the module is missing, `get_runner` raises, or the object has no `run`, it refuses. The module does not import `subprocess` or `run_cmd`; a structural test pins that.
4. Unknown step params (`network`, `env`, `runner`, ...) are refused, so nothing about the sandbox is step-controlled.
5. A result that does not attest `sandboxed is True` is discarded and marked final (never retried).
6. The dispatcher refuses the action name unless it is bound to exactly `run_sandboxed_test`, at the policy tier and scope. This is the "runtime assertion that the dispatcher bound to it is the sandbox-only tool", placed in the platform dispatcher rather than the kernel.

The action is deliberately **not** recorded in `core/tool_registry.py`. That keeps the kernel untouched, and it means a planner that over-declares the tier (e.g. 3) just gets the approval path (fail-safe) instead of a `MalformedStep`. A one-line kernel record (`"sandbox_test_run": ToolEntry(risk_tier=1)`) is possible later if the owner wants the tier pinned in the kernel.

## Tests run

Command (from `01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\wp09`):

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp09\bt tests\platform\tools1\test_sandbox_test_run_m1.py tests\platform\core\test_dispatcher_scopes_p1.py tests\platform\brain\test_review_fixes_1210.py tests\platform\brain\test_audit_fixes_p2.py tests\platform\tools1\test_tools1_p4.py
```

Result: **185 passed, 1 skipped, 0 failed** (the skip is pre-existing, in a file I did not change). The new file alone is 132 tests (132 passed when run on its own). The full suite and the sim were not run (brief rule 4).

## Acceptance tests (all automated, all passing)

The kernel tests use a real `Runtime`, the real `MissionRunner`, the real `production_dispatcher()` and no approver.

| Required | Test | Result |
|---|---|---|
| (a) runs unattended at APPROVE_TO_ACT with a fake runner | `test_a_runs_unattended_at_approve_to_act_inside_the_sandbox` (+ ACT_AND_REPORT) | DISPATCHED, tier 1 |
| (b) `get_runner()` None: refused, no host process | `test_b_same_argv_without_a_sandbox_is_refused_and_no_host_process_starts`, `test_b_no_runner_...`, `test_b_sandbox_module_absent_or_broken_...` | FAILED with `ToolError` (non-retriable); spawn spy empty |
| (c) `terminal_admin python -m pytest`, no approver: DENIED | `test_c_terminal_admin_pytest_without_approver_is_still_denied` (+ under-declared tier, + `git push`) | DENIED, "absence is not consent", even with a sandbox runner present |
| (d) `; rm`, `python -c` etc. refused | `test_d_*` (41 bad argvs at tool level, 5 through the kernel) | refused; runner never called |
| (e) blocked at OBSERVE | `test_e_blocked_at_observe_and_propose` | BLOCKED `blocked_by_autonomy` |
| (f) `network=True` never requested | `test_f_*` (3 tests) | every call `network is False`; a step `network` param is refused |

The fake runner is injected TEST-ONLY by replacing `jarvis_platform.sandbox` in `sys.modules`. The tool has no production injection parameter.

## Not done, and why

- **No real container run.** `jarvis_platform/sandbox` (WP-04) is not in this worktree and there is no docker here. Roadmap acceptance "pytest runs unattended inside the container" is proven only against the fake runner. A `requires_docker` end-to-end test should be added at integration, once WP-04 is merged.
- **Task worktree wiring.** A tool receives only the step's `args`, not `context["task"]`. So the workdir is: the worktree pinned by `sandbox_test.bind_task(workdir, task_id)` if the lead/WP-03 wiring calls it; otherwise the configured workspace root via `_common.workspace()`. Nobody calls `bind_task` yet; the lead needs to add that call where the task worktree is prepared. `bind_task` is a process-wide global, so it assumes one task at a time.
- `core/tool_registry.py` has no entry and no `is_sandboxed_test_run`; the contract allowed "or a platform policy module", which is what I used.
- `terminal.py`'s docstring still says a real sandbox is "not built". Left as is; it stays true for `terminal_admin`.

## Risks

1. **Tier 1 rests entirely on the WP-04 runner being a real sandbox.** If `get_runner()` ever returns something that is not a no-network container, tests (arbitrary workspace code) run unattended. The contract says "never a fake"; the tool also checks `sandboxed is True`, but that is self-attestation by the runner. WP-04's review should treat `get_runner()` as the security boundary for this class.
2. **`DAEMON_SCOPES` gained a scope.** It is an explicit owner-controlled list. I added `proc.spawn.sandbox_test` under Decision 41 so the action works in production; the PR Decision section should state this.
3. **Extra arguments after the allowlisted prefix are passed through** (e.g. `pytest -p plugin`, `go test -exec`, `npm test -- ...`). That is acceptable only because the whole command runs in the sandbox; the argv checks are best-effort, not a boundary.
4. **Other dispatchers** (sim harness, `tier3/build` dispatcher) discover the new tool too. Any test outside the 5 files above that pins a tool count or list was not run.
5. The kernel does not itself know this action is sandbox-bound; the binding assertion lives in `ToolDispatcher`. A different dispatcher class could bind the name to anything, as is true for every action name today.
6. Decision 41 carries "second-person check: pending (Javed)"; every PR touching this must carry the decision record.
