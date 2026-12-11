# FIX: WP-02 task intake (branch `m1/task-intake`), Phase 2 (Decision 45)

Status: **DONE**. Not pushed, not merged, not rebased.

- Worktree: `D:\jarvis-work\m1\wp02`
- Commit: `a63921d` (`a63921defc8130aa5604ff14f3e869b94c4369e7`), on top of `97d12cb`
- Files changed (relative to `01-CORE-ENGINE/`): `jarvis_platform/daemon/intake.py`, `jarvis_platform/api/server.py`, `tests/platform/daemon/test_task_intake_wp02.py`, `tests/platform/api/test_api_tasks_wp02.py`
- No `core/`, `security/` or `infrastructure/` file was touched. No gate was weakened.

## Findings

| Finding | Result | What changed |
|---|---|---|
| F1 (must fix) | **fixed** | `intake.audit_task` returns `None` for `audit is None` (there is no success value for a missing audit log). `submit_task` raises `AuditUnavailable("audit log unavailable: task not queued")`; `cancel_task` returns `("audit", "audit log unavailable: task not cancelled")`. The API answers 503 on submit and on cancel and changes nothing. The CLI refuses with `failed: audit log unavailable: nothing was changed` (exit 1). |
| F2 | **deferred** | Left for Phase 4 by the lead (approved-repo registry / deny list). Not built. |
| F3 | **fixed** (option a) | New `intake.halt_state()` replaces `halt_file_present()`. It builds `core.safety.KillSwitch` with the same path rules as `core.bootstrap.Runtime` (`_resolve_state_path`; only an explicit `JARVIS_SAFETY_DB` / `JARVIS_HALT_FILE` is passed as an override; `_defer_status=True`) and reads `status()`. Any exception counts as halted. CLI `submit` exits 3 with `refused: JARVIS is halted (<detail>) ... task not queued`. Cancel still has no halt check, same as the API. |
| F4 | **fixed** | The acceptance test now starts and stops a first `JarvisDaemon` on `q1`, checks the task is still QUEUED, calls `q1.close()`, then starts a second daemon on a fresh `MissionQueue`, checks `start()` left the task QUEUED, and ticks. |
| F5 (NIT) | **fixed** | `_task_submit` checks the queue and the halt before it validates the goal and the repo. |
| F6 (NIT) | **fixed** | `_report` catches `Exception` around the report import and prints "report unavailable". |
| F7 (NIT) | **fixed** | `list` prints `(showing the first N tasks in queue order; there may be more)` when it reaches `LIST_LIMIT` (1000). |
| F8 (NIT) | **not changed** | The review says being strict is fine. |
| F9 (NIT) | **not changed** | Whether to keep the goal text in the audit row is a decision, not a fix. |
| F10 (NIT) | **not changed** | It would change which `JARVIS_DATA` values the CLI accepts. Note: `halt_state()` already applies `_resolve_state_path` to the data dir, so `submit` with a relative `JARVIS_DATA` is refused as halted. |
| `context["task"]["workspace"]` wiring | **deferred** | Left for Phase 4 by the lead. Not built. |

## Behaviour changes the lead should know

- The CLI halt message changed from "the HALT file is present" to "JARVIS is halted (<kill switch detail>)". Exit code 3 is unchanged.
- On a host, CLI `submit` now needs a readable, verifiable safety binding for the user who runs it. `KillSwitch.status()` calls `require_daemon()`, so a user who is not the daemon's user is expected to get "halted" and exit 3. This is fail closed and matches the existing advice to run the CLI as the daemon's user. It has not been run on a Linux host.
- On this Windows host without the test binding, CLI `submit` is refused as halted. That is the same answer the production `Runtime` gives here (Owner Decision 33).
- A bad body sent to `POST /api/tasks` while halted now gets 503, not 400.

## Tests

Windows, from `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\fix-wp02`.

1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp02\bt tests/platform/daemon/test_task_intake_wp02.py tests/platform/api/test_api_tasks_wp02.py`: **83 passed**, 0 failed (72 before the fixes, 11 added).
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp02\bt2 tests/platform/daemon tests/platform/api`: **232 passed**, 0 failed.
3. Negative check: the same command as run 1 with `intake.py` and `server.py` put back to `97d12cb` (new tests kept): **11 failed**, 72 passed. The 11 failures are the tests for F1 (2), F3 (6), F5 (1), F6 (1) and F7 (1).

Two changed tests pass with or without the source fixes, as expected: the F4 acceptance test (it strengthens the test, the daemon code was already right) and `test_cancel_is_still_possible_while_halted` (it pins behaviour that F3 must not change).

Not run: the full suite, the sim, any Linux run.

## New or changed tests

`tests/platform/daemon/test_task_intake_wp02.py`
- `test_submit_list_survives_restart_and_runs_at_next_tick` (F4, changed)
- `test_submit_is_refused_while_the_halt_file_is_present` (F3, changed message; also checks the audit DB was not opened)
- `test_submit_is_refused_on_a_halt_held_only_in_the_safety_db` (F3; the process latch is cleared so the DB source is what is read)
- `test_submit_fails_closed_when_the_halt_state_cannot_be_read` (F3; PermissionError, OSError, RuntimeError)
- `test_submit_fails_closed_on_a_halt_path_the_runtime_would_refuse` (F3)
- `test_cancel_is_still_possible_while_halted` (F3 guard)
- `test_a_missing_audit_log_is_audit_unavailable_not_success` (F1; functions and CLI)
- `test_list_says_when_it_stops_at_the_limit` (F7)
- `test_report_says_clearly_when_the_report_module_is_broken` (F6)

`tests/platform/api/test_api_tasks_wp02.py`
- `test_a_runtime_with_no_audit_log_gets_503_and_nothing_changes` (F1; `rt.audit = None` and no `audit` attribute, kill switch not halted)
- `test_while_halted_the_repo_is_not_looked_at` (F5)
