# RESULT: fix-platform (branch m1/fix-platform, worktree D:\jarvis-work\m1\fixplat)

Base: m1/host-pins 45430f1. Commits (local only, not pushed):
- 26c5671: Council COUNCIL-m1-safety-r1 S1-S4. Also includes the review-safety N2 isolation fix and the review-features S5 queue-reason redaction hunk in daemon.py.
- 01f0145: the remaining review fixes, the lead's requests and their tests.

No kernel edits (core/, security/, infrastructure/). No check was weakened.

## Council COUNCIL-m1-safety-r1

### S2 (a): done
- Code: `jarvis_platform/sandbox/__init__.py` adds `verify_runner_rootless(runner)`.
  - It asks the runner's own `engine_security()`, so the check covers the endpoint the run will use.
  - Docker-group membership means ADVISORY.
  - It returns ROOTLESS, ADVISORY, UNVERIFIED, NO_ENGINE or CHECK_FAILED. It never raises and starts no container.
- Caching: a positive answer is cached per endpoint fingerprint for at most 300 s.
  - The fingerprint covers the runner object, engine kind and path, the CLI binary's stat identity, the DOCKER_HOST/CONTEXT/CONFIG/TLS, CONTAINER_HOST/CONNECTION, CONTAINERS_CONF, XDG and HOME environment variables, and the stat of docker config.json.
  - Any change, an expired cache entry or `reset_runner_cache()` means a re-verify. The cache entry holds the runner, so its `id()` cannot be reused.
- `tools/sandbox_test.py` `_require_rootless()` runs before the workdir is resolved or the runner is called. Anything other than ROOTLESS with `ok=True` refuses, including a missing or raising checker.
- Unchanged: bound-worktree mount, `network=False`, attestation and tier-3 `terminal_admin`.
- For the PR Decision section: the platform gate does NOT downgrade the kernel's ENFORCED labels (`core/bootstrap.py` is unchanged).
- Tests (`tests/platform/tools1/test_sandbox_test_run_m1.py`, `test_s2_*`):
  - each refusal status, plus a missing or raising checker;
  - verified execution through the kernel, and a rootful refusal through the kernel;
  - the real checker's statuses, including docker group;
  - cache invalidation on endpoint change, engine-path change and TTL;
  - the real gate with a rootful runner, then a rootless one.
  - None of these tests launches a container or a host process (`spawn_spy` is empty).
- The e2e fake runner now reports rootless, and `_in_docker_group` is stubbed False (TEST-WAIVER comment).

### S3 (AMEND): done
- `workspace/isolation.py`: `task_scope(..., halted=)` passes the check to `_close_scope(ws, halted)`. `mission/engine.py` passes `halted=self._halted` (fail closed).
- When the HALT check is read:
  - before capture;
  - before release;
  - in `_git` before ANY git launch, including the hardened-args driver listing (`_launch`/`_guarded_git`).
- Each scope-close git is a Popen registered with `procs.register("<task>.scope-close", pid)`. On POSIX it gets its own session so killpg works. While HALTED, register kills it at once, and `kill_all` reaches it. `procs.forget_if_done()` drops the entry when it ends.
- On HALT the record says `captured:false`, `reason:"not captured: system halted"`, `released:false`, `kept_for_operator:true` and `release_skipped`, which holds the operator cleanup commands. The worktree is kept.
- When capture finished before the HALT, the evidence is kept and the record says "release skipped" or "release interrupted".
- A git killed mid-run while halted is recorded as the HALT, not as a plain failure.
- Tests (`tests/platform/workspace/test_scope_close_halt_s3.py`):
  - HALT on entry (no process launched after the HALT);
  - unreadable check = halt;
  - HALT between capture and release;
  - every guarded launch checks first (`_git` and `release`);
  - registry registration;
  - a git registered while halted is killed and the HALT recorded;
  - the engine passes its check.
- The e2e halt test now asserts the worktree is kept, `diff.captured is False` and the reason, and that the report shows "not captured: system halted".
- Not built: an automatic release of kept worktrees at a later start. The Council said operator cleanup.

### S4 (AMEND): done
- Code: `workspace/approved_repos.py`.
- The POSIX registry file is `<ETC_DIR>/approved_repos.json` (`/etc/jarvis/approved_repos.json`).
- `trusted_file_problem()` requires:
  - the file: regular, not a link, root:root, mode exactly 0644, one link;
  - every directory from `/` down: root-owned, a real directory, not world-writable, not group-writable by a non-root or daemon group (supplementary groups via `getgroups`), no `system.posix_acl_*` xattr (unknown = unsafe);
  - `access(W_OK)` false for the daemon user (skipped only when euid is 0).
- `_read_trusted_posix()` opens the file with O_NOFOLLOW and checks with fstat that it is the same inode, root:root, 0644, regular and single-link before reading.
- Missing file = zero approvals, silent. Unsafe or invalid = zero approvals, reported.
- On POSIX, `<JARVIS_DATA>/approved_repos.json` is ignored and reported, and `add`/`remove` refuse ("operator-only"). The env list, the deny list and the pre-worktree recheck are unchanged.
- Windows keeps the data file, labelled `ADVISORY (Windows development)` (`registry_label()`, shown in `list`).
- `python -m jarvis_platform.workspace.approved_repos check <path>` already existed. It prints `approved: <path>` and exits 0, or prints the reason and exits 2. This is now tested through a real subprocess.
- Tests: `tests/platform/workspace/test_approved_repos_s4.py`.
  - The daemon-written data file approves nothing; add/remove refuse and write nothing; env approvals still work and the deny list still wins; check-command exit codes; Windows ADVISORY label.
  - POSIX-only cases (skipped on Windows): a non-root-owned file is ignored; a symlink is rejected; acceptance only when not daemon-replaceable (mode, group- and world-writable directories, hard link, access(2), ACL); invalid JSON gives zero approvals.
  - The four data-file tests in `test_approved_repos_p4f2.py` are pinned to the Windows behaviour (`ar.POSIX=False`).

### S1: done
- `__main__.build_daemon()` no longer calls `startup_reap()` or `configure_ledger()`. It hands `proc_ledger=<data>/tracked_procs.jsonl` and `reap_containers=True` to JarvisDaemon.
- `JarvisDaemon.start()` → `_take_controller_role()` configures the ledger, sets the controller to `daemon` and reaps.
- Reaping is scoped: `DockerRunner` labels every container `jarvis.controller=<sandbox.controller_id()>`. The id is `daemon` for the queue-owning daemon and `proc-<pid>` otherwise. `reap_orphans(controller=...)` filters on that label.
- The standalone `api` builds no reaper and no ledger, and keeps its in-memory HALT watcher.
- Tests (`tests/platform/daemon/test_controller_reap_s1.py`):
  - `standalone_context()` reaps nothing, opens no ledger, does not take the daemon controller id and keeps its watcher;
  - daemon start reaps only `controller=daemon` and owns the ledger;
  - argv carries the label and the reaper filters on it.
- `test_halt_watcher_wp05.py` and `tests/test_sandbox_runner.py` expectations were updated.
- Limit: two queue-owning daemons on one engine would share the `daemon` label. That is a one-daemon-per-host design.

## REVIEW-M1-integration-features

- **S3: done.**
  - `intake` `report <id> [--verify|--report F|--out F]` delegates to `morning.main(argv, sources=Sources(data_dir=JARVIS_DATA, audit_db=core.bootstrap._resolve_audit_db(data)))`.
  - Exit codes: 0 / 1 MISMATCH / 2 no mission (for example QUEUED) / 64 usage. Unknown task gives 1. `--data-dir` on the verb is a usage error (64).
  - `evidence/store.py` `default_paths` falls back to `/srv/jarvis/data`, never `./data`.
  - For the host fixer to document: `--out` together with `--verify` is now refused (64), and an unwritable `--out` gives 64.
- **S4: done.** `apps/contract/api-contract.json` gains a `Task` definition and `GET /api/tasks`, `GET /api/tasks/{id}`, `POST /api/tasks` (201/400/403/503) and `POST /api/tasks/{id}/cancel` (200/404/409/503). Test: `tests/platform/api/test_api_contract_tasks_s4.py`.
  - Real responses for every code are validated.
  - A guard parses `server._route` and fails when any route is missing from the contract.
- **S5: done.**
  - `intake.redact_text` (`evidence.redact.redact`, which covers patterns and secret-looking environment values; fail closed) is applied to the task_view goal and reason, the `list` goal, the report fallback reason and the error prints.
  - The daemon redacts the queue reason before `queue.finish`, so the stored reason is clean.
  - Tests: redaction through the API and through the fallback.
- **N2 (budget clamp): done.** `intake.budget_ceiling_notes()` adds a stderr note on submit and a `budget_notes` field in the task view and contract.
- **N3 (lead): done.** A missing exit code prints "test result NOT RECORDED (no exit code was recorded; not counted as passed)".
- **N5 (lead): done.** An unwritable `--out` is reported with exit 64.
- **N8: done.** `interrupt_running` caps the reason at 500 characters.
- Not done (outside my files or not requested): N1 (`build-sandbox-image.sh` is deploy/), N4, N6, N7.

## REVIEW-M1-integration-safety NITs

- **N1: partial.**
  - Done: `MissionBudgetHook.run` runs a nested mission under the enclosing task's budget row (same counters and clock, no new row).
  - I tried refusing `project_run` inside a task workspace, then reverted it: it contradicts the accepted p4f2 design and its tests (`project_run` in a task workspace runs in the sandbox task).
  - Not done: engine reuse of the parent's process key. This is still latent, because production does not wire `projects.configure`.
- **N2: done** (in 26c5671). Any exception from the repo check becomes `IsolationError("repo check failed: <type>")`.
- **N3: done.**
  - `budget_tasks.owner` column (migration), filled with the queue row's `created_at`, which intake now adds to `context["task"]`. The planner never sees `context["task"]`.
  - `BudgetGuard.start(owner=)` raises `BudgetOwnerMismatch` when an existing row belongs to another owner. The hook then refuses the run (fail closed).
- **N8: done.** A tool result with `sandboxed` present but not True is recorded as `evidence.sandbox_attested=false`. The report adds a line saying it is NOT counted as a successful sandboxed run.
- Tests: `tests/platform/budget/test_budget_review_nits_m1.py` and `tests/platform/report/test_report_verb_fixes_m1.py`.

## Lead requests (coordinator message)

1. `/srv/jarvis-repos` was appended to the expected ReadWritePaths in `tests/platform/deploy/test_wsl_deploy_w8_w9.py:251`, `tests/platform/deploy/test_enforcement_check_fix.py:153` and `tests/platform/ambient/test_ambient_p3.py:106`. **These 3 tests FAIL on this branch alone. They pass only once m1/fix-host (ab98226) is stacked.**
2. morning.py N3: done (above).
3. morning.py N5: done (above).

## For the host fixer (not my files)

- Document `approved_repos check <path>`.
- POSIX approvals: either a root-edited `/etc/jarvis/approved_repos.json` (root:root 0644, root-owned directories) or `JARVIS_APPROVED_REPOS` in the root-owned env file. `approved_repos add` refuses on POSIX.
- CLAUDE.md line 74: the verb `python -m jarvis_platform report <id> --verify` now works. Its exit codes are 0 / 1 MISMATCH / 64 usage; 2 means no mission record (render path only); `--out` and `--verify` are exclusive.

## Tests run (Windows, from D:\jarvis-work\m1\fixplat\01-CORE-ENGINE)

`TMP=TEMP=D:\jarvis-work\m1\pt\fixplat`, then `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fixplat\bt-<label> <paths>`:

| Paths | Result |
|---|---|
| `tests/platform/workspace tests/platform/daemon tests/platform/brain tests/platform/tools1 tests/platform/budget tests/test_sandbox_runner.py` | 1004 passed, 23 skipped, 7 failed |
| The 7 failures fixed, then re-run: `tests/platform/daemon/test_task_intake_wp02.py tests/platform/tools1/test_app_sandbox_routing_p4f2.py tests/platform/budget` | 113 passed |
| `tests/platform/report tests/platform/api tests/platform/budget tests/platform/ambient tests/platform/deploy` | 317 passed, 1 skipped, 3 failed (the stack-dependent ReadWritePaths tests above) |
| `tests/platform/sim` | 76 passed |
| `tests/platform/p4world` | 12 passed |

- The 7 failures were the reverted `project_run` refusal (3) and test_task_intake_wp02 (4: the exact-context asserts gained `created_at`, and the report stub now uses `morning.main`).
- Combining `tests/platform/p4world` with `tests/platform/brain` in one pytest call hits a pre-existing conftest name clash, so they were run separately.
- The POSIX-only S4 tests were skipped here. They need a Linux run.
- No full-suite run (memory limit).
