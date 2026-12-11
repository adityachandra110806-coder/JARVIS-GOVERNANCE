# REVIEW: WP-02 task intake (branch `m1/task-intake`, commit `97d12cb`)

Reviewer: an independent Opus reviewer, read-only. Diff base: `integrate/m1-base-1210`. Worktree: `D:\jarvis-work\m1\wp02`.
Files: `jarvis_platform/daemon/{queue.py,intake.py(new),daemon.py}`, `jarvis_platform/__main__.py`, `jarvis_platform/api/server.py`, plus two new test files. No `core/`, `security/` or `infrastructure/` file was touched. The commit cites Decision 39 and AUD-1211-003.

## Verdict: PASS-WITH-FIXES

The builder's main claims hold up when checked against the code:
- The schema migration is safe.
- The CLI keeps its existing verbs, exit codes and unknown-flag refusal.
- The API routes sit behind the existing `_authed()` check, and they validate input before acting.
- The `claim_next()` race fix is correct, and its test tells the old code from the new.
- The audit row is written before the queue changes, in normal operation.

One fail-open audit path is reachable in production (F1), and it must be fixed before merge. The other findings are smaller.

## Findings

**F1: SHOULD-FIX (fix before merge): when `rt.audit is None`, a write goes through with no audit row.**
- Where: `jarvis_platform/daemon/intake.py:132-133` (`audit_task` returns `""` when `audit is None`). Callers treat `""` as success: `submit_task` (line 150) and `cancel_task` (line 169).
- The API passes `getattr(self.ctx.rt, "audit", None)` (`api/server.py:551,566`).
- In production, `Runtime.audit` is None whenever there is a store blocker (`core/bootstrap.py:259-270`). The standalone API (`run_from_env`, `server.py:799ff`) and `daemon --api` with `hold_on_halt` both keep serving in that state.
- Submit is still saved by the halt check, because a store blocker latches the kill switch, so `_halted()` is True. **Cancel has no halt check by design.** So `POST /api/tasks/<id>/cancel` changes the queue with no audit row.
- This breaks the module's own promise ("No audit row, no write", line 11) and the WP brief ("audited before acting").
- Fix: in production paths, treat `audit is None` as `AuditUnavailable` (return `None`, not `""`). Let the in-process test doubles pass a recording fake audit instead. Add an API test with `rt.audit = None` that expects 503 on both submit and cancel.

**F2: SHOULD-FIX (needs a decision): intake accepts any existing directory as `repo`, including JARVIS's own trees.**
- Where: `intake.py:64-76`.
- A token holder, or any local user who can write the audit DB, can queue a task on `JARVIS_APP`, `JARVIS_DATA`, `/etc/jarvis` or `/`.
- The gates and ScopeGuard still act at execution time, and WP-03 works in a separate worktree. But intake is the cheapest place to refuse obvious self-targeting.
- The builder raised this honestly under Risks (roadmap D-H).
- Fix: refuse a repo that equals, contains, or lies inside `JARVIS_APP`, `JARVIS_DATA` or the halt/safety/audit paths, using `security/path_containment.py`. Add tests. Or record an explicit owner decision to defer this to D-H.

**F3: SHOULD-FIX: the CLI halt check differs from the API's, and fails open on an error.**
- Where: `intake.py:198-203`. Only the HALT file is checked, with `os.path.lexists`.
- A halt held in the safety DB or the latch is not seen. The API refuses on any halt source (`server.py:363-367`).
- `lexists` returns False when the parent directory cannot be read, so the early refusal fails open.
- Safety impact is low. The daemon's kill-switch check on every tick (`daemon.py:277`) is the real boundary. A task queued during a halt cannot run until the halt clears, and the docstring labels this check "best-effort, not a boundary". Two side effects remain:
  - After the operator clears a DB-held halt, tasks queued during it run, which the operator may not expect.
  - The CLI and the API behave differently.
- Fix (pick one):
  - (a) Read halt state through `core.safety.KillSwitch(...).status()` in read-only form (`_defer_status`) with the same path resolution as `Runtime`, treating any error as halted.
  - (b) At minimum, treat an `OSError` from `os.stat` (anything other than "not found") as halted, and print in the message that only the file was checked.

**F4: SHOULD-FIX (minor): the restart part of the acceptance test never restarts a daemon.**
- Where: `tests/platform/daemon/test_task_intake_wp02.py:146-178`.
- After the CLI closes its connection, the test opens a fresh `MissionQueue` on the same file. That is a real reopen of the DB state, and the build_daemon test (line 181) also opens the file through production wiring.
- But no daemon is started and stopped before the "restart". So the path that actually runs on a restart, `start()` → `interrupt_running()` (`daemon.py:214`), is not shown to leave a QUEUED task alone.
- Fix: start and stop a first `JarvisDaemon` on `q1`, call `q1.close()`, then tick a second daemon on `q2` and assert the task ran. A second OS process is not needed.

**F5: NIT: the API checks the repo before the halt and queue checks.**
- Where: `server.py:540-549`. `validate_repo` runs before the halt check, so a token holder can probe whether directories exist even while halted.
- Fix: move the halt and queue checks above validation. (The token holder is trusted, so this is cosmetic.)

**F6: NIT: a non-ImportError from the report module escapes `_report`.**
- Where: `intake.py:342-349`. Only `ImportError` is caught around `from jarvis_platform.report import morning`. Any other error at import time (a SyntaxError or RuntimeError inside WP-08's module) escapes `main()` as a traceback.
- Fix: catch `Exception` there and report "report unavailable".

**F7: NIT: `list` silently cuts off at 1000 rows.**
- Where: `intake.py:299`. Rows are picked in priority order, so old low-priority rows can drop out of the list without notice.
- Fix: print a "(showing first 1000)" note.

**F8: NIT: a goal that starts with `-` cannot be submitted.**
- Where: `intake.py:236`. The parser treats it as an unknown flag, and there is no `--` separator.
- Fix: accept `--` as the end of flags, or document this. (Being strict here is fine.)

**F9: NIT: the audit reason stores up to 120 characters of the goal in plain text.**
- Where: `intake.py:149`. A goal containing a secret would land in the tamper-evident (append-only) log.
- Fix: keep the sha256 only, or keep it and document it.

**F10: NIT: the CLI resolves the data directory differently from `Runtime`.**
- Where: `intake.py:185-188`. `data_dir()` skips `Runtime`'s `_resolve_state_path` checks (absolute path, no whitespace), so a relative `JARVIS_DATA` would make the CLI and the daemon use different files.
- Fix: reuse `core.bootstrap._resolve_state_path`, as `_open_audit` already reuses `_resolve_audit_db`.

## Focus items from the lead

### Queue schema migration
- `ALTER TABLE ADD COLUMN ... TEXT NOT NULL DEFAULT ''` is valid in SQLite and leaves existing rows intact.
- It runs on every open and is idempotent. A partial migration (crash between columns) is completed at the next open.
- Two processes racing: a "duplicate column" error is absorbed. A lock error with the column still absent re-raises, so the queue fails to open (fail closed). `sqlite3.connect` has a 5 s busy timeout.
- Downgrade: old code reads and inserts with explicit column lists, so it still works on a migrated DB.
- Tested: `test_old_queue_db_is_migrated_and_keeps_its_rows`. OK.

### CLI verbs
- The hook runs before the existing `allowed` check. `daemon`, `status`, `once` and `api` behave as before, and unknown flags and `--no-strict` are still refused with 64.
- The intake parser is strict: it refuses unknown flags with 64, and nothing is written (the test checks that neither DB file exists).
- Exit codes 0/1/2/3/64/78 match the values in `__main__`.
- Tested: `test_existing_verbs_and_unknown_flag_refusal_are_unchanged` plus 21 refusal cases. OK.

### API routes
- `_dispatch` checks the token before `_route` (`server.py:286`), and the token check fails closed on a weak token. 401 is tested on all four routes.
- Bodies are a strict allowlist: an unknown field (`actor`, `priority`, `operator`) gets 400, and the actor is never taken from the body.
- Writes are audited before the queue changes, except for F1.

### `claim_next()` race fix
- Correct. `UPDATE ... WHERE id=? AND state='QUEUED'` is atomic in SQLite across connections. If `rowcount == 0`, it selects again, and that cannot loop forever because the row has left QUEUED.
- `cancel()` was already conditional on QUEUED. `cancel_task` handles the opposite race (the daemon claims first) with a "running" message and an info audit row.
- The proxy test cancels from a second connection between the SELECT and the UPDATE. The old, unconditional UPDATE would fail this test, so it does discriminate.

### Submit while halted
- API: correct and fail-closed. CLI: see F3.

### `context["task"]` shape
- BRIEF-M1 does not actually define `context["task"]`. Its WP-02 section lists only the queue columns, the CLI and the API. The shape `{"id": str, "repo": realpath, "budget": {wall_clock_s?, max_cost_usd?, max_steps?}}` is the builder's own choice.
- I checked it against the consumers on the other branches:
  - **WP-03** (`workspace/isolation.py:349-372`, `task_repo_of` and `_task_id_of`) reads `task["repo"]` and `task["id"]`: compatible. Its `-r2` suffix handles an id reused after a requeue.
  - **WP-06** (`budget/hook.py:51-60`, `guard.py:budget_for_task`) reads `task["id"]`, and `task["budget"]` with the keys `wall_clock_s`, `max_cost_usd` and `max_steps`: compatible. Missing fields fall back to `default_budget()`, clamped.
  - **WP-07** (`evidence/store.py:task_workspace`) reads `task["workspace"]`, or a dict holding `path` and `base_commit`. WP-02 supplies neither, and WP-03 does not inject them either. So WP-07's mission-end diff capture will find no workspace unless the lead wires WP-03's `TaskWorkspace` (or `last_result(task_id)`) into `context["task"]["workspace"]`. This is not WP-02's defect, but it is a real gap at integration.
- Recommend adding the `context["task"]` shape to BRIEF-M1 as a contract.

### Restart test
- It reopens the DB state for real (a new connection after `close()`, and through `build_daemon()` in the second test), in the same OS process. No daemon restart happens before the tick: see F4.

### Other safety checks
- No gate weakened, no bypass flag, no TEST-ONLY waiver reachable from production. The only test-time substitution is the existing in-process `d._preflight` pattern, used in a test.
- The labels are honest: the CLI halt check is called best-effort, and the API actor "api" is described as having no per-person identity.

## Test runs (Windows, from `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\rev-wp02`)
1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp02\bt tests/platform/daemon/test_task_intake_wp02.py tests/platform/api/test_api_tasks_wp02.py`: **72 passed**, 0 failed (23.7 s).
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp02\bt2 tests/platform/daemon tests/platform/api`: **221 passed**, 0 failed (53.6 s).

Both match the builder's counts.

## Integration notes for the lead
- **`daemon.py`:** WP-02 changes only `_run_item` (3 lines plus an import of `task_context`). The other branches' hunks do not overlap: WP-00c (preflight note and blockers, around lines 146-230), WP-05 (halt watcher, lines 40, 120, 180, 249, 411) and WP-07/08 (`_preflight_label`, around line 167). Note that WP-00c and WP-07/08 both rewrite the same "started"/"api_authorized" audit wording, which conflicts between those two, not with WP-02.
- **`server.py`:** WP-02's route blocks (base lines 316-335) sit next to WP-00c's hunks at 309 and 341+, which should merge cleanly or with a trivial conflict. WP-00c's halt/autonomy fixes do not touch `_halted()`, which WP-02 depends on. Re-check this after the merge.
- **`__main__.py`:** WP-02 changes `main()` only. WP-04, WP-05 and WP-06 touch only `build_daemon()`, so no overlap is expected.
- **Wiring needed:** put WP-03's workspace into `context["task"]["workspace"]` for WP-07 (see the `context["task"]` section above). Decide F2, approved repos (D-H).
- **Deployment risk** (the builder flagged this): the CLI needs write access to the queue DB, the audit DB, the checkpoint files and the lock file. Run it as the daemon's user. A root-run CLI could leave root-owned `*.checkpoint.lock` files that the daemon then cannot open (`audit_log.py:355`, which opens with `a+b`), and that would fail closed on every audit write. This is untested on a host.
