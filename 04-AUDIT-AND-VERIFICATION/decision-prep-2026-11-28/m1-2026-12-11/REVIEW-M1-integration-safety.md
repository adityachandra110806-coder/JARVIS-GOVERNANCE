# REVIEW: M1 Night Shift integration, SAFETY and WIRING (Council ruling 8b)

- Reviewer: independent Opus integration reviewer (read-only). 2026-12-11.
- Scope: `git diff b74ce9a ec1c093` (branch `integrate/m1-night-shift`, 137 files). This review covers safety and wiring. Features, tests and docs are covered by the second reviewer.
- Method: read the whole kernel diff. Read at tip `ec1c093` (worktree `D:\jarvis-work\m1\integ`, clean): `task_wiring.py`, `mission/engine.py` (diff), `daemon/daemon.py` + `queue.py` + `__main__.py` (diff), `daemon/procs.py`, `daemon/intake.py` (entry points), `api/server.py` (diff), `workspace/approved_repos.py`, `workspace/isolation.py`, `sandbox/__init__.py`, `sandbox/docker.py`, `sandbox/routing.py`, `tools/sandbox_test.py`, `permissions/sandboxed_test_run.py`, `tools/dispatcher.py` + `_common.py` + `terminal.py` + `code.py` + `app_builder.py` + `projects.py` + `outcome.py` + `containment.py` + `_containment_boot.py` (diff), `budget/hook.py`, `budget/guard.py` (check/watchdog), `evidence/testparse.py`, `deploy/nightshift/*` (units, nightly script), the kernel-test diffs. Context: RESULT-integ, RESULT-p4f1/p4f2, FINDING-CANDIDATES-p4, LOGBOOK-M1 tail, owner Decisions 39-46.
- Nothing was run. No file was changed except this one.
- Paths below are relative to `01-CORE-ENGINE/` unless they start with `deploy/`.

## VERDICT: PASS-WITH-FIXES

No BLOCKING finding. No gate is weakened on the production path, no scope is widened beyond Decisions 41/43, no step can choose a binary or a mount, and no path reports a sandboxed or test success without the runner's attestation. Five SHOULD-FIX items (two are owner decisions that are already disclosed) and nine NITs.

---

## What I checked and found correct

1. **Kernel diff (protected files): two files only.**
   - `core/recovery_authorization.py:73-85,179` (Decision 46). After `_norm` (trim, lowercase, strip trailing `.service` repeatedly) the base name is everything before the first `@`, `:` or `.`; it is denied when it equals `jarvis` or starts with `jarvis-`. This is exactly the Council text. The check runs after the ASCII malformed-name regex and before the pre-authorization check, so `JARVIS_AUTORECOVER_SERVICES` cannot override it. `PersistentRecoveryAuthorizer.authorize` (`core/persistent_recovery_authorizer.py:169-185`) delegates to a base-class `RecoveryAuthorizer.authorize`, so it gets the rule too. `reserve_recovery` returns FORBIDDEN before charging. Tests (`tests/test_review_regressions.py:49-95`) cover `jarvis-platform.service`, `jarvis-interlock.service`, templated, colon-qualified, `.timer`, case and whitespace variants, plus negatives (`jarvisx`, `jarvis_tools`, `myjarvis`, `notjarvis-platform`).
   - `core/plan_safety.py:74-77`: a non-mapping step is now `PlanRejected` (a tightening).
   - No other `core/`, `security/` or `infrastructure/` file changed.
2. **Intake -> daemon -> engine -> MissionRunner.** `POST /api/tasks` and CLI `submit` validate, check the repo (registry + always-deny list), audit before the queue write, and start nothing. `claim_next` is now conditional on `state=QUEUED` (a cancel race cannot be claimed). `_run_item` passes `{"task": {id, repo, budget}}` (`daemon/daemon.py:547`). `MissionEngine.run -> budget hook -> _run_scoped -> task_scope -> task_runtime -> _run`. Every step still goes through `runner.run_step` (MissionRunner), with the kill-switch check first and the budget check second (`mission/engine.py` step loop). `_run` returns at once unless the mission is PLANNED, so nothing runs outside the scope.
3. **Task key (`task_wiring.py:65-81`).** One key everywhere (isolation, procs, budget, routing, `bound_task`, report). An id that is present but unusable is refused, never replaced. `planner_context` removes `context["task"]` for the first plan and for every revision.
4. **Repo isolation.** Worktree on `jarvis/night/<key>`; re-check of the registry inside `prepare_task_worktree` (`workspace/isolation.py:316-321`) before anything is created; copy cap counted before copying; outside-pointing links refused in copy mode. Terminal git inside a task: only `status/log/diff/add/commit`, push refused at every tier, top level and common dir verified, commit only on the task branch (`isolation.py:601-632`). Tool paths with a `.git` component refused (`isolation.py:579-592`, `_common.contained`, `terminal._check_path_args`). `original_fingerprint` honestly lists what it does not cover (object store, worktrees/, logs/).
5. **Git hardening (`isolation.py:124-221`).** hooksPath = verified-empty dir (fail closed if not empty), fsmonitor, pager, editor, sequence.editor, askPass, credential.helper, diff.external, gpg/ssh/x509 programs, core.sshCommand, all signing off, protocol.allow=never (+file), submodules not descended, every configured filter/diff/merge driver listed and blanked (`required=false` for filters), `--no-pager`, `GIT_CONFIG_NOSYSTEM`, ceiling dirs. A model-supplied `--ext-diff`/`--textconv` after the inserted `--no-ext-diff --no-textconv` finds no program to run, because the programs themselves are blanked. Every host-side platform git call goes through it.
6. **Sandbox routing.** A call with a container form whose cwd is in a registered task workspace goes to the container or is refused; with no engine it is refused (`sandbox/routing.py:158-162`). `require_sandbox=True` refuses anything not routed (`tools/_common.py` run_cmd). A runner result that does not attest `sandboxed is True` and the sandbox label is discarded. The model never chooses the program: every `sandbox_argv` is a fixed literal (`python -I ...`). Absolute argv paths outside the workspace are refused. `docker run` flags are fixed at construction (`--network none`, `--read-only`, one rw mount + read-only `.git`, non-root `--user`, `--cap-drop ALL`, `no-new-privileges`, pids/memory/cpus, no engine socket in the mount).
7. **Rootful engine = ADVISORY.** `engine_enforcement_report` reports ADVISORY for docker-group membership or a non-rootless engine, and UNVERIFIED (also advisory) when it cannot tell. The daemon shows it in the status snapshot, `/api/state` and the `daemon.started` row. It is a report only (see S2).
8. **Halt watcher.** Polls at <= 1 s, fail closed (unreadable = halted), never writes the kill switch, kills every registered tree plus the current task's containers on every poll while halted, interrupts RUNNING queue rows (only when it owns the queue), audits once per halt. A process registered while halted is killed at once. Missions are refused when the watcher cannot start; a dead watcher is audited and restarted. `_latch()` backstop also kills. Windows task jobs are kill-on-close (controller death kills the trees); POSIX uses a ledger with /proc start tokens, reaped at the next `start()`.
9. **BudgetGuard.** `budget.run` is outermost; a guard that cannot begin refuses the run; step, retry and final checks; the wall-clock watchdog latches and fires once; `_on_exceeded` audits and calls the real `procs.kill_task(key)` once; the budget record wins over a DONE. The model never sees the limits.
10. **sandbox_test_run (Decisions 41, 43).** Tier 1, scope exactly `proc.spawn.sandbox_test`; the dispatcher refuses the action at registration and at every call unless it is bound to `run_sandboxed_test` at that tier and scope (`tools/dispatcher.py:41-57,108,131`). The tool has no host path (no subprocess import, never `run_cmd`), refuses with no runner or no bound worktree, re-validates argv against the allowlist, forces `network=False`, mounts only the bound worktree, labels with the bound key, and requires `sandboxed is True` on the result. `terminal_admin` stays tier 3 and is denied without an approver (`tests/platform/tools1/test_sandbox_test_run_m1.py:654,711-723`).
11. **Containment changes.** POSIX lib-dynload allowlist additions are pure-computation modules; `mmap.__new__`, `fcntl.ioctl`, `setrlimit` still raise unlisted events (refused). Allowing `cpython.PyInterpreterState_Clear` is justified (teardown event; creation stays refused). `spawn` now registers every child with the task before it is resumed (Windows) or kills it if it cannot be registered (POSIX): fail closed.
12. **Test-only kernel test edits** (`test_bootstrap.py`, `test_f108_proposal.py`, `test_spawn_boundary_integration.py`): fake clocks and wider deadlines for in-process threads. No safety assertion removed (see N7 for one relaxed bound).

---

## Findings

### S1 (SHOULD-FIX): `build_daemon()` reaps sandbox containers and shares the process ledger, and the standalone `api` process calls it

- Evidence: `jarvis_platform/__main__.py:160-161` (`startup_reap()` inside `build_daemon`), `__main__.py:168-172` (`configure_ledger(<data>/tracked_procs.jsonl)`); `api/server.py:873-875` (the `api` verb calls `build_daemon()`); `sandbox/docker.py:484-493` (`reap_orphans` = `rm -f` of EVERY `jarvis.sandbox=1` container, "assumes one controller per engine"); `daemon/procs.py:415-435` (`reap_leftovers` kills every live ledger entry and then empties the file).
- Effect: starting `python -m jarvis_platform api` next to a running daemon (a supported layout: `authorize_missions` says "another process may be the daemon that owns the queue") force-removes the daemon's running task containers (a running `sandbox_test_run` / sandboxed `app_run`). The two processes also write one ledger, so a daemon restart kills live children of the API process and empties the API process's entries. Availability and attribution only: the killed run is reported as a failure (no false success), and nothing un-halts.
- Fix: move `startup_reap()` out of `build_daemon()` into `JarvisDaemon.start()` next to `_reap_leftovers()` (`daemon/daemon.py:360`), i.e. only the queue-owning process reaps. Give the standalone API process no ledger (or its own file), e.g. `configure_ledger(None)` in `api/server.run_from_env` before `authorize_missions`. Add a test: building/authorizing the standalone API does not call `reap_orphans` or `reap_leftovers`.

### S2 (SHOULD-FIX, owner decision): a rootful or unverified engine is reported ADVISORY but changes nothing

- Evidence: `jarvis_platform/daemon/daemon.py` `_sandbox_engine` docstring ("Platform-level REPORT only ... blocks nothing"); `sandbox/__init__.py:92-120` (`_build_runner` builds a runner whatever `engine_enforcement_report` says); `core/bootstrap.py` not changed (the kernel can still print ENFORCED); RESULT-p4f1 section 7 ("Engine check is a report, not a control").
- Effect: with a rootful or unverifiable engine, (a) kernel preflight labels the kill switch and ScopeGuard ENFORCED while `sandbox_engine` says ADVISORY, and (b) the tier-1 unattended `sandbox_test_run` (Decision 43: "Its safety rests on the sandbox being real") still runs. A container escape on a rootful engine lands as host root, not as the jarvis user. The night-shift script refuses unless ROOTLESS (`deploy/nightshift/nightshift-nightly.sh:188-193`), but the daemon itself does not.
- Fix (pick one, owner): (1) in `run_sandboxed_test`, refuse unless `engine_enforcement_report()["status"] == "ROOTLESS"` (cache per daemon start), keeping code_run/app routing as is; or (2) make `get_runner()` return None when the report is advisory (every routed run then refuses); or (3) record in the PR Decision section that a rootful engine is accepted for tier-1 runs. Independently, the PR body must say in plain words that the kernel's ENFORCED labels are not downgraded by this check.

### S3 (SHOULD-FIX, owner decision): host git runs after a HALT when the task scope closes

- Evidence: `workspace/isolation.py:689-711` (`_close_scope`: `capture_diff` runs `git add -A` with a temp index and two `git diff`, then `release` runs `git worktree remove/prune`), called from `task_scope`'s `finally` (`isolation.py:741-743`) whatever ended the mission; `isolation._git` uses `subprocess.run` directly (`isolation.py:237`), so these processes are not registered with procs and are not killed by the halt watcher. Contrast `mission/engine.py` `_capture_diff`, which deliberately starts nothing after a halt. Disclosed in RESULT-p4f1 section 7.
- Effect: after a HALT, up to five hardened, bounded (120 s each) git processes still start on model-written files. The hardening makes this low risk, but it breaks "nothing new starts after a halt", and `git add -A` over a large tree can take a while.
- Fix: in `_close_scope`, read the kill switch (pass a `halted()` callable from the engine, fail closed = halted); when halted, write the record with `{"captured": false, "reason": "not captured: system halted", "released": false}` and keep the worktree for the operator (it is reaped or released on the next non-halted start). Test: trip, close the scope, assert no git process was started and the record says so.

### S4 (SHOULD-FIX): the approved-repo registry has a source the daemon itself can write

- Evidence: `workspace/approved_repos.py:13-17,159-205` (`<JARVIS_DATA>/approved_repos.json` merged with `JARVIS_APPROVED_REPOS`); docstring lines 33-38 admit the data file "is not protected from the daemon itself"; the `add` helper (`approved_repos.py:258-304`) is usable by any process running as the daemon user.
- Effect: the same pattern CLAUDE.md rules out for recovery ("JARVIS cannot add itself to the recovery list") is open here for repositories: code running as the daemon user that escapes the best-effort host containment (non-task missions still use it) can approve a repository for itself. The always-deny list still protects JARVIS's own trees, so the blast radius is "any other directory the daemon can read and write".
- Fix: on POSIX accept the data file only when `lstat` shows `st_uid == 0` and `st_mode & 0o022 == 0` and its directory is not writable by the daemon uid; otherwise ignore it with a registry problem ("registry file is writable by the daemon: ignored"). Simpler alternative: in production honour only `JARVIS_APPROVED_REPOS` (root-set env file) and keep the data file for tests / Windows. Add the matching test.

### S5 (SHOULD-FIX, process): tip `ec1c093` is red on Linux

- Evidence: brief (4 containment failures on Linux at `ec1c093`, fixed on `m1/nproc-linux-fix`); LOGBOOK 14:20 (stack `ec1c093 -> m1/pin-sandbox-base -> m1/nproc-linux-fix -> m1/host-pins`; Linux green 4497/0 on `2be407b`).
- Effect: the M1 draft PR, read alone, is not green on the target OS.
- Fix: the M1 PR body must name the stack and merge order, state that Linux is green only with `m1/nproc-linux-fix` on top, and cite the Linux run id. Do not mark the M1 PR ready on its own.

### N1 (NIT, latent): a nested `project_run` mission would escape the parent task's budget and process key

- Evidence: `tools/projects.py:64-71` (sub-mission `engine.run(mid, {"project": True})`), `budget/hook.py:68-83,176-177` (the nested run gets `task_key(sub_mid)` = its own mission id, a fresh budget row from env defaults, and replaces the thread's metered task), `mission/engine.py:359` (sub-steps register processes to `sub_mid`). `project_run` is tier 2 with scope `mission.create` (in `DAEMON_SCOPES`).
- Why only a NIT: production `build_daemon()` never calls `projects.configure`, so `project_run` refuses; only the sim harness wires it (`sim/harness.py:270`). If it is ever wired, the parent's wall-clock kill would not stop the nested mission, its model calls would be billed to the nested row, and `kill_task(parent)` would miss its host processes.
- Fix (before wiring it): in `MissionBudgetHook.run`, when `self.current_task()` is already set, run the nested mission under that task id (no new `begin`, same counters); and/or refuse `project_run` while `isolation.active_workspace()` is set; and make the engine reuse the enclosing task key for `set_current_task`.

### N2 (NIT): a non-`RepoRefused` exception from the registry check escapes isolation

- Evidence: `workspace/isolation.py:318-321` catches only `RepoRefused`; `_run_scoped` (`mission/engine.py:319-330`) catches only `IsolationError` / `TaskWiringError`.
- Effect: e.g. an `OSError` from `realpath` propagates to `_run_item`; the queue row is FAILED but the mission row stays CREATED. Nothing runs (fail closed), the record is just untidy.
- Fix: `except approved_repos.RepoRefused as exc: raise IsolationError(str(exc))` plus `except Exception as exc: raise IsolationError(f"repo check failed: {type(exc).__name__}") from None`.

### N3 (NIT): budget rows keyed by queue id survive a queue DB reset

- Evidence: `budget/guard.py:331-355` (`start` keeps an existing row's limits, counters and state); the key is `str(queue row id)` (`task_wiring.py:65-81`).
- Effect: if `platform_queue.db` is recreated while `platform_budget.db` is kept, new task `1` inherits old task `1`'s row: either refused at once (old row EXCEEDED) or run under the OLD limits instead of the operator's new ones (which may be larger).
- Fix: store the queue row's `created_at` (or a queue DB UUID) in the budget row and refuse `start` when it differs ("budget row belongs to another task"); or include it in the key.

### N4 (NIT): the engine CLI is found through PATH

- Evidence: `sandbox/docker.py:102-120` (`shutil.which("docker"/"podman")`).
- Effect: a daemon-writable directory early on PATH (venv `bin`, `~/.local/bin`) would let a planted `docker` run as the daemon. Not step-controlled today.
- Fix: accept `JARVIS_SANDBOX_ENGINE_PATH` (absolute, from the root-owned env file) and, on POSIX, refuse an engine binary or parent directory writable by the daemon uid.

### N5 (NIT): container code can create nested `.git` directories in the worktree

- Evidence: only the top-level `.git` is mounted read-only (`sandbox/docker.py:221-237`); `capture_diff` runs `git add -A` on the host (`isolation.py:392`).
- Mitigation already present: `diff.ignoreSubmodules=all`, `submodule.recurse=false`, `check_task_git` top-level and common-dir checks, `refuse_git_internal` for host tools. I found no path where git runs a program from a nested repo's config.
- Fix: in `capture_diff`, list nested `.git` entries (bounded walk, skipping `.jarvis_runs`) and record them in the result as a warning (or exclude them with `:(exclude)`), so a night branch never silently carries an embedded repository.

### N6 (NIT): Decision 46 scope note

- `jarvis_platform` (underscore) and similar are not denied. This matches the Council text ("jarvis or jarvis-*") and the negative tests. Mention it in the PR Decision section so nobody reads it as a gap later.

### N7 (NIT): one kernel-test bound relaxed

- `tests/test_f108_proposal.py`: "supervise returned at its own short deadline" went from `< 0.5 s` to `< 10 s` (BOUNDED_SECONDS), with a new reason assertion. Test-only and justified (AUD-1211-038), but the timing property it proves is weaker; say so in the PR body.

### N8 (NIT): sandboxed `app_run` answers `ok: True` before any attestation

- Evidence: `tools/app_builder.py:237-244` (`ok: True`, `running: True`, `sandboxed: None`, label "not yet attested by the runner").
- The label is honest. Make sure no report or evidence path counts this `ok` as a successful sandboxed run; only `sandbox_server_status(handle)["result"]` with `was_sandboxed()` should count.

### N9 (NIT): known candidates unchanged by M1

- `core/f108_clock.py` latch race and the Linux `/usr` read root (FINDING-CANDIDATES-p4 1 and 2) are unchanged and not regressions of this diff. They wait for the owner's registration decision (Council: both Low).

---

## Summary for the caller

- File: `D:\jarvis-work\m1\REVIEW-M1-integration-safety.md`
- Verdict: **PASS-WITH-FIXES**
- BLOCKING: **none**.
- SHOULD-FIX: S1 (standalone `api` reaps the daemon's containers and shares its process ledger), S2 (rootful/unverified engine is report-only; tier-1 `sandbox_test_run` still runs; owner decision), S3 (host git after a HALT at scope close; owner decision), S4 (daemon-writable `approved_repos.json` allows self-approval), S5 (tip is Linux-red without `m1/nproc-linux-fix`; PR body must state the stack).
