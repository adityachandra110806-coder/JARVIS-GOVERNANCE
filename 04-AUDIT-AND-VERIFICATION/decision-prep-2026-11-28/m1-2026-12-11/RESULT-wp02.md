# RESULT — WP-02 Task intake (AUD-1211-003; Decision 39)

Status: **DONE** (not pushed, not merged; lead integrates).

- Worktree: `D:\jarvis-work\m1\wp02`
- Branch: `m1/task-intake`
- Commit: `97d12cb` (one commit, on top of `b74ce9a`)

## Files changed (paths relative to `01-CORE-ENGINE/`)

| File | Change |
|---|---|
| `jarvis_platform/daemon/queue.py` | `repo`, `budget_json`, `actor` columns (`TEXT NOT NULL DEFAULT ''`), added to old DBs by `_migrate()` on every open. `QueueItem` gains the three fields and a `budget` dict property. `enqueue(..., *, repo="", budget=None, actor="")`. `claim_next()` now updates only a row that is still QUEUED. New `close()`. |
| `jarvis_platform/daemon/intake.py` (new) | Shared rules for CLI and API: validation, budget JSON, audit rows, `task_view`, `task_context`, `submit_task`, `cancel_task`, and the CLI `main(argv)`. |
| `jarvis_platform/__main__.py` | One marked hook (`# --- WP-02 ...`) that routes `submit|list|cancel|report` to `intake.main`; the usage text prints the intake usage too. Nothing else touched. |
| `jarvis_platform/api/server.py` | Two marked route blocks plus a `tasks` handler section: POST `/api/tasks`, GET `/api/tasks`, GET `/api/tasks/<id>`, POST `/api/tasks/<id>/cancel`. |
| `jarvis_platform/daemon/daemon.py` | `_run_item` passes `{"task": {"id","repo","budget"}}` to `engine.run` for intake tasks (3 lines + import). |
| `tests/platform/daemon/test_task_intake_wp02.py` (new) | 38 tests. |
| `tests/platform/api/test_api_tasks_wp02.py` (new) | 34 tests. |

## Interface facts other WPs need

- **Mission context:** `context["task"] = {"id": "<queue id as str>", "repo": "<realpath>", "budget": {...}}`.
  - Passed only when the queue row has a repo or a budget. An internal `enqueue("goal")` (sim, tests) keeps the old `engine.run(mid)` call, so existing fake engines with `run(self, mid)` still work.
- **Budget dict keys** (only the limits that were given are present): `wall_clock_s` (float, from `--max-minutes` × 60), `max_cost_usd` (float), `max_steps` (int). These are the WP-06 `Budget` field names; WP-06 fills the rest from `default_budget()`. Intake stores limits and enforces none.
- **Task id** = the integer queue row id. `report <id>` calls `jarvis_platform.report.morning.render(str(id))`.
- **Actor:** CLI = `cli:<OS user>`; API = `api` (token holder; the API has no per-person identity and never takes the actor from the request body).
- **API bodies:** POST `/api/tasks` takes `{"goal", "repo", "max_minutes"?, "max_cost"?, "max_steps"?}`; any other field is a 400. Returns 201 `{"id", "task", "missions_blocked"}`. Cancel returns 200, 404 (unknown), 409 (RUNNING or already finished), 503 (audit not writable / no queue).
- **CLI:** `submit` prints only the task id on stdout (the human line goes to stderr). Exit codes: 0 ok, 1 failed/unknown id, 2 cancel refused (RUNNING or finished), 3 HALT file present, 64 bad input, 78 data dir missing.

## Tests run (Windows, from `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\wp02`)

1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp02\bt tests/platform/daemon/test_task_intake_wp02.py tests/platform/api/test_api_tasks_wp02.py` → **72 passed**, 0 failed.
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp02\bt tests/platform/daemon tests/platform/api` (the existing tests of the files I edited, plus the new ones) → **221 passed**, 0 failed.

Not run: the full suite, the sim, any Linux run (brief rules 4 and 5).

## Acceptance test status

Roadmap: "a submitted task appears in the queue, survives a daemon restart, runs at the next tick; cancel works before start." → **automated, passing**:

- `test_submit_list_survives_restart_and_runs_at_next_tick`: CLI `submit` → `list` shows it → the queue DB is reopened (restart) → `daemon.tick()` claims it and hands repo + budget to the mission → DONE. Also checks the two audit rows and the actor.
- `test_submitted_task_reaches_the_real_mission_engine_through_build_daemon`: same through `build_daemon()` (production wiring, `b6_binding` fixture, offline fake planner). The preflight pass is SIMULATED (injected in-process hook), as in the existing tests; the test asserts the task was claimed and the context delivered, not that the mission succeeded.
- `test_cancel_before_start`: cancel → CANCELLED → the next tick runs nothing.
- API: 401 without/with a wrong token on all four routes; 400 on 21 bad bodies; 404 for unknown ids.

The restart is a reopen of the DB file in the same process, not a second OS process.

## Decisions I made that were not in the task text

1. **`claim_next()` race fix.** The old code picked a QUEUED row and then set it RUNNING without re-checking the state. With cancel now reachable from another process, a task cancelled in that gap would have run. The update is now conditional. Tested with a second connection cancelling in the gap.
2. **Audit before write, fail closed.** Submit and cancel write the AuditLog row first; if it cannot be written, the queue is not changed (CLI exit 1, API 503). Submit writes a second, best-effort row `task.queued: id=N` with the same correlation id, because the id does not exist until the row is inserted.
3. **Submit is refused while halted.** API: 503 using the kill switch. CLI: exit 3 if the HALT file exists. The CLI check is best-effort, not a boundary: it looks at the file only, so a halt held only in the safety DB is not seen by the CLI (the daemon's kill switch still stops all work). Cancel stays allowed while halted.
4. **Repo:** must be an existing directory; a non-git directory is accepted with a note on stderr (the task said "git repo (or a directory)"). The API requires an absolute path. The stored value is the realpath.
5. **No `--priority`**, and `list` has no filters; neither was asked for.

## Not done

- `report` has nothing to render until WP-08 lands `jarvis_platform/report/morning.py`; until then it prints a clear "report unavailable" message with the task's state and exits 1. Both paths are tested (the present case with a stand-in module).
- The planner does not read `context["task"]`; the repo is not yet in the planning prompt or used as the working directory. That is WP-03 / WP-06 / WP-07 work.
- No Linux run.

## Risks

- **CLI needs write access** to `JARVIS_DATA` (queue DB) and to the audit DB and its checkpoint files. On a deployed host it must run as the daemon's user (or a group with access). Run as another user, submit fails closed with "audit log not available". If root runs it, it may create root-owned files in the data dir that the daemon then cannot write; not tested on a host.
- **Two processes on the queue DB** (daemon + CLI) use SQLite's default rollback journal and 5 s busy timeout. Fine for intake volumes; not load-tested.
- **Any API token holder can queue work on any existing directory.** The repo is not checked against an approved-repo list (roadmap D-H) or the governance paths at intake; the gates and ScopeGuard act at execution. Worth a decision before the first real night.
- `intake._open_audit` imports the private `core.bootstrap._resolve_audit_db` so the CLI uses exactly the Runtime's audit-path rule. No kernel file was edited.
- Merge: `__main__.py`, `server.py` and `daemon.py` edits are small and marked `WP-02`; conflicts with WP-00c (server) and WP-05/06/04 (`build_daemon`) should be trivial.
