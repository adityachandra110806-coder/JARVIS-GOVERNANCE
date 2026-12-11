# FIX — WP-09 sandboxed test-run class (Phase 2, Decision 45)

- Worktree: `D:\jarvis-work\m1\wp09`, branch `m1/sandboxed-tests`
- Fix commit: `1f14d29b97c4d9fe89e72a531dd9ad6d30ed16ed` (on top of `4cdf9ae`). Not pushed, not merged.
- Policy: owner Decisions 41 and 43 (tier 1 approved). Review: `REVIEW-wp09.md`.
- Files changed (under `01-CORE-ENGINE/`): `jarvis_platform/tools/sandbox_test.py`, `jarvis_platform/permissions/sandboxed_test_run.py`, `tests/platform/tools1/test_sandbox_test_run_m1.py`.
- No kernel file changed (`core/`, `security/`, `infrastructure/`). `tools/dispatcher.py` and `pytest.ini` not changed.

## Findings

| # | Severity | Status | What changed |
|---|---|---|---|
| 1 | BLOCKING | FIXED | With no bound task worktree, `run_sandboxed_test` raises `ToolError("... no task worktree is bound ...")` (non-retriable). The fallback to `JARVIS_WORKSPACE` / a step-chosen `workspace` directory is removed (`_common.workspace` is no longer imported). Nothing is created. Acceptance test (a) now runs in a bound task worktree and asserts the runner's workdir is that worktree, not the workspace root, with the bound task id. |
| 2 | SHOULD-FIX | FIXED | `bind_task` and its two module globals are deleted. New `sandbox_test.bound_task(workdir, task_id)` context manager, held in a `ContextVar`: per thread / context, always removed when the block ends (also on an exception), nesting refused, and a context copied while the block was open cannot use the binding after it ends. `task_id` is required and must match the shape WP-04 accepts for the container label (`^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$`). |
| 3 | SHOULD-FIX | FIXED | The mount is always the bound worktree. `workspace` is no longer an accepted parameter (refused as unsupported). Optional `cwd`: a relative path to an existing directory inside the bound worktree (no absolute path, drive, `~`, `..`; containment re-checked with `path_containment`), passed as the runner's `cwd=`. If the runner's `run` does not declare `cwd`, the step is refused; without `cwd` the call is the plain contract call. |
| 4 | SHOULD-FIX | FIXED | Runner exception: `SandboxRefused` / `SandboxUnavailable` (matched by class name over the MRO, no import of WP-04) raise `ToolError` (nothing ran, non-retriable). Any other exception returns `{"ok": False, "final": True, ...}`, which becomes `ToolOutcomeUnknown` at the dispatch boundary (never retried or re-planned). |
| 5 | NIT | FIXED | `_resolve_runner` treats any import-time exception as "no sandbox" (clean refusal). |
| 6 | NIT | FIXED | `is_sandboxed_test_run` is called on the production path (with the runner before the run, with the result after). Its docstring states that the workdir condition is enforced by the tool, not by this function. |
| 7 | NIT | FIXED | `bound_task` requires an absolute workdir. |
| 8 | NIT | FIXED (best-effort) | The path check also inspects the value after `=` in a bare `name=value` token (`-o cache_dir=/x`). Still labelled best-effort; the sandbox mount is the control. |
| — | Acceptance | ADDED (placeholder) | `test_e2e_pytest_runs_unattended_inside_the_real_container`, marked `requires_docker`: real gates, real production dispatcher, no approver, the real WP-04 runner, a bound worktree. It skips in this branch because `jarvis_platform.sandbox` is not here. It has never run against a real container. |

## Left for Phase 4 (lead), not done here

- Call the binder where WP-03 prepares the task worktree: `with sandbox_test.bound_task(ws.path, ws.task_id): <run the mission>`. Until then the action refuses in production (the intended fail-closed state).
- The binding is per thread / context. The `with` block must be entered in the same thread that dispatches the mission's steps. A worker thread started inside the block starts unbound and will be refused.
- `ws.task_id` must match the regex above, or `bound_task` raises `ToolError`.
- The `requires_docker` marker is registered in `pytest.ini` by WP-04, not here (governed file; avoids a merge conflict). Until that merge, this file gives one `PytestUnknownMarkWarning`.
- After the WP-04 merge, run the e2e test on a host with the sandbox image. Its last assertion expects `ToolFailed:` for a failing test inside the container; that was written against `outcome.check_result` but never executed.

## Tests

From `D:\jarvis-work\m1\wp09\01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\fix-wp09`:

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp09\bt tests\platform\tools1\test_sandbox_test_run_m1.py tests\platform\core\test_dispatcher_scopes_p1.py tests\platform\tools1\test_tools1_p4.py tests\platform\brain\test_audit_fixes_p2.py tests\platform\brain\test_review_fixes_1210.py
```

Result: **218 passed, 2 skipped, 0 failed**, 1 warning (unknown mark `requires_docker`). The skips: the new e2e placeholder, and one pre-existing skip in `test_tools1_p4.py`. The full suite and the sim were not run (brief rule).

Fails-without-the-fix check: the new test file run against the pre-fix versions of the two modules (taken from `4cdf9ae`, then restored and hash-verified) gave **25 failed, 26 errors, 114 passed, 1 skipped**.
- The 25 failures cover findings 1, 2, 7 and 8 directly.
- The 26 errors are tests that use the new `bound_task` fixture, which does not exist in the old code. So the tests for findings 3, 4, 5 and 6 were shown to not pass on the old code, but through a fixture error, not through their own assertions.

## Notes

- Behaviour change for planners: the step parameter `workspace` is refused; use `cwd` (relative) or none.
- The unbound check runs before the runner lookup, so an unbound step reports "no task worktree is bound" even when no sandbox exists. Both are refusals.
- Second-person check: pending (Javed). The PR Decision section must cite Decisions 41 and 43.
