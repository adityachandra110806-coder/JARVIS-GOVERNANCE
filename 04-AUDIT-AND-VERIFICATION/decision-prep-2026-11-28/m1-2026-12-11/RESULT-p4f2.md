# RESULT — Phase 4 lane F2 (safety hardening)

Status: **DONE.** Nothing pushed. No other branch or worktree touched.

- Worktree: `D:\jarvis-work\m1\p4f2`, branch `m1/safety-hardening` (from `integrate/m1-night-shift` `c488431`).
- Commit: **`d782e86`** (one commit; working tree clean).
- Cites: Decisions 39 and 45, AUD-1211-029, REVIEW-wp02 F2, REVIEW-wp03 finding 2 (and finding 9).
- Windows host only. No Linux run, no real container engine. PowerShell only; commit via `git commit -F`.
- No kernel file (`core/`, `security/`, `infrastructure/`) was changed. No gate or fail-closed path was weakened.

All paths below are relative to `01-CORE-ENGINE/`.

## 1. Files changed

| File | Change |
|---|---|
| `jarvis_platform/workspace/approved_repos.py` (new) | Registry, always-deny list, operator helper `main(argv)` |
| `jarvis_platform/workspace/isolation.py` | Registry check in `prepare_task_worktree`; copy cap; extended `hardened_git_args` |
| `jarvis_platform/daemon/intake.py` | `repo_refusal`, `audit_repo_refusal`; CLI `submit` check |
| `jarvis_platform/api/server.py` | `POST /api/tasks` check (one block in `_task_submit`) |
| `jarvis_platform/tools/terminal.py` | Passes the working directory to `hardened_git_args`; network form only for `git push` |
| `jarvis_platform/tools/app_builder.py` | `app_test` / `app_run` sandbox routing |
| `jarvis_platform/tools/projects.py` | `project_run` runs inside `routing.active_task`; result label |
| `tests/platform/workspace/test_approved_repos_p4f2.py` (new) | 43 tests |
| `tests/platform/workspace/test_git_hardening_p4f2.py` (new) | 17 tests |
| `tests/platform/tools1/test_app_sandbox_routing_p4f2.py` (new) | 15 tests |
| 4 existing test files | Fixtures only, see section 5 |

Not touched: `engine.py`, `daemon.py`, `sandbox/*`, `sandbox_test.py`, `procs.py`, `report/*`, `budget/*` (F1); `core/recovery_authorization.py`, `sim/scenarios.py` (F3); docs (F4). No stub was needed in another lane's file.

## 2. What was built

### 2.1 Approved-repo registry and always-deny list
- A task repo must be listed in **`JARVIS_APPROVED_REPOS`** (absolute paths, `os.pathsep`-separated) or in **`<JARVIS_DATA>/approved_repos.json`** (`{"repos": [...]}`). The two are merged.
- An entry approves exactly that directory (after realpath). Not its parents, not its children.
- No registry, an empty one or an unreadable one approves nothing.
- **Always denied, even if listed** (equal to, inside, or containing): `JARVIS_APP`, the directory of the running code, `JARVIS_HOME`, `JARVIS_DATA`, `/etc/jarvis`, the HALT file's directory, and the directory of an explicitly set safety / autonomy / audit DB.
- Also always denied: filesystem roots; the daemon user's home (or anything containing it); `/root`; `/home`, `/Users`, `<drive>:\Users` and each directory directly inside them. A listed project *inside* a home directory is allowed.
- Containment uses `security/path_containment.py`.
- Checked three times:
  - CLI `submit`: exit 2, clear message, one `deny` audit row, nothing queued.
  - `POST /api/tasks`: HTTP 403, one `deny` audit row, nothing queued.
  - `isolation.prepare_task_worktree`: `IsolationError` before any worktree, branch or copy exists. The mission then ends FAILED with the message as its reason (no separate audit row at this layer; the module has no audit handle).
- If the check itself fails (exception), that is a refusal.
- Copy mode (a non-git directory): capped at 50,000 files / 500 MiB (`COPY_MAX_FILES`, `COPY_MAX_BYTES`). Counted before anything is copied.
- Operator helper, no new CLI verb: `python -m jarvis_platform.workspace.approved_repos list | check <path> | add <path> | remove <path>`. `add`/`remove` write the data file only after an audit row is written. `add` refuses a denied path.

### 2.2 app_test, app_run, project_run and the sandbox
- The decision is `routing.task_for_path(<app dir>)`: is the app inside a task workspace that trusted wiring registered with the sandbox routing?
- **Inside one:** `app_test` and `app_run` call `run_cmd(..., sandbox_argv=..., require_sandbox=True)`. The result must pass `routing.was_sandboxed` or be a refusal; anything else is discarded (`ToolError`).
- **Outside one:** the old path, unchanged, labelled "best-effort, NOT a security sandbox".
- `app_run` in the sandbox:
  - runs in a background thread through the routing API, with a fixed 900 s lifetime;
  - calls `procs.register(task_id, container_task=True)` before it starts; the container carries `jarvis.task=<task id>` (set by the routing), so `kill_task` / `kill_all` stop it;
  - returns `pid: None`, `url: None`, `reachable_from_host: False` (the container has no network), `sandboxed: None` (the runner attests only when the run ends) and a `handle`;
  - `stop_sandbox_servers()` and an `atexit` hook stop leftovers.
- `project_run` starts no process itself. Inside a registered task workspace it runs its sub-mission inside `routing.active_task(<task id>)`, so path-less code runs of the sub-mission belong to the task. The result carries `sandbox_routing` (`on` / `refusing` / `off`) and an honest `containment` label.

### 2.3 Host-side git hardening
- `hardened_git_args(repo=None, *, network=False)`. The old no-argument form still works.
- New fixed overrides: `diff.external=`, `credential.helper=`, `core.askPass=`, `commit/tag/push.gpgSign=false`, `log.showSignature=false`, `gpg.program` / `gpg.ssh.program` / `gpg.x509.program` and `core.sshCommand` pointing at a file that cannot exist (inside the verified-empty hooks dir), `sequence.editor=true`, `protocol.allow=never` + `protocol.file.allow=user`, `diff.ignoreSubmodules=all`, `submodule.recurse=false`, and `--no-pager`.
- **Filters:** git has no wildcard override for `filter.*`. With `repo` given, the configured filter / diff / merge driver keys are listed (`git config --get-regexp`) and each is blanked, plus `filter.<name>.required=false`. A name that `-c` cannot express (contains `=`) is a refusal.
- Every host-side git call goes through it: `isolation._git` (worktree setup, `capture_diff` that the report reads, fingerprint) and `tools/terminal.py`. I found no other git call site in `jarvis_platform/` (the report and evidence modules call no git themselves).
- `network=True` is used only for `git push` in the terminal tool (tier 3, already refused inside a task): https and ssh stay allowed and ssh is plain `ssh`, never a configured command.

## 3. Tests run

All from `D:\jarvis-work\m1\p4f2\01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\p4f2`. Prefix: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\p4f2\bt<N>`.

| Paths | Result |
|---|---|
| `tests/platform/tools1 tests/platform/workspace tests/platform/daemon/test_task_intake_wp02.py tests/platform/api/test_api_tasks_wp02.py tests/platform/brain tests/platform/budget tests/platform/test_b6_test_binding_scope.py` | 747 passed, 12 skipped, 1 deselected |
| `tests/platform/report` | 63 passed |
| `tests/test_sandbox_runner.py` | 117 passed |
| `tests/platform/daemon tests/platform/api tests/platform/tier3build tests/platform/sim` | 418 passed, 10 skipped |

New files on their own: approved repos 41 passed + 2 skipped (this host cannot create symlinks); git hardening 17 passed, 0 skipped (every plain-git control fired, so "marker absent" is meaningful here); app sandbox routing 15 passed.

Not run: the full suite, the kernel suite, `capabilities/tests`, anything on Linux, anything against a real container engine.

## 4. Decisions I made that the lead should check

1. **Task workspace with no engine = refusal, not the host path.** The task text says "when a runner exists and a task workspace is active; otherwise keep today's path". I kept today's path only when no task workspace is registered. With a registered workspace and no engine, `app_test` / `app_run` are refused. Reason: that is what the WP-04 routing API does for every other tool (REVIEW-wp04 F1), and falling back to the host there would weaken it. Say so if you want the literal reading.
2. **HTTPS `git push` no longer has credentials.** Credential helpers and askpass are off for every git call, including the human-approved push. SSH push with keys or an agent still works. An HTTPS push that needs a stored credential will now fail.
3. **Git LFS and similar filters are off** for JARVIS's git calls. A user with LFS gets pointer files in the task worktree, and a large file added by a task is committed as a normal blob on the night branch.
4. **Submodules are skipped** by `status` / `diff` (`diff.ignoreSubmodules=all`), because `-c` overrides do not reach a submodule's own config. Small addition beyond the task list.
5. `/etc/jarvis`, `/root`, `/home`, `/Users` are checked on Windows too (they resolve to harmless drive-relative paths).

## 5. Merge notes (will bite other lanes)

1. **Every test that gives a task a repo now needs two things:** the repo listed in `JARVIS_APPROVED_REPOS`, and the repo outside `JARVIS_HOME` / `JARVIS_APP` / `JARVIS_DATA` / the HALT directory. Many fixtures set `JARVIS_HOME = tmp_path` and put the repo in `tmp_path/...`; that is now always denied. I fixed these four files this way (fixture changes only, no assertion weakened): `test_repo_isolation_wp03.py`, `test_task_intake_wp02.py`, `test_api_tasks_wp02.py`, `test_integration_wrapper_chain_m1.py`. New tests on F1's branch that run a task on a repo will fail after the merge until they do the same.
2. **Host scripts and docs (F4 / host lane):** `submit --repo` needs `JARVIS_APPROVED_REPOS` in the daemon's environment file (and in the CLI's environment) or an entry in `approved_repos.json`. Not yet in the env example, the runbook or the host scripts.
3. **F1 wiring this lane depends on:** `routing.register_task_workspace(ws.task_id, ws.path)` when the task worktree is prepared. Until F1 does that, item 2.2 is inert and the app tools keep the host path.
4. Stale comment in F1's `sandbox/routing.py` docstring: "app_test / app_run / project_run are not routed yet: Phase 4". Not edited (not my file).
5. Running `tests/platform/brain` and `tests/platform/report` in one command with other directories first gave a collection error (`from conftest import FakePlanner` resolved to the report conftest). This exists without my change; I ran `report` separately.

## 6. Not done, and risks

- **Everything here is app-level, best-effort, not an OS boundary.**
  - `approved_repos.json` is in `JARVIS_DATA`, which the daemon user can write. A daemon-side process could add an entry. The deny list does not depend on it; the environment variable is the stronger source when the env file is root-owned.
  - The git driver list is read just before each command; a config change in between is not excluded.
  - The fixed override list covers the config-driven programs I know of in git 2.53. A git version with another one is not covered.
- **Sandboxed `app_run` is unproven on a real engine.** Tested with a recording runner that follows the `SandboxRunner` contract. Not checked: that the container really stops on `stop_task`, and what happens to it if the daemon is hard-killed (the documented start-up reaper would have to remove it).
- **Sandboxed `app_run` is not reachable from the host** (no network, no published port). It only shows that the app starts. If a task needs to probe the server, that needs a design decision.
- `procs.register(task, container_task=True)` leaves one registry entry per task until `kill_task` / `kill_all` (procs has no unregister; F1's file).
- Each git call now starts one extra `git config` process (driver list). The isolation and terminal tests are slower for it; no timeout was hit.
- A refusal at `prepare_task_worktree` writes no audit row of its own (mission reason only).
- During an experiment (not a test) one plain `git credential fill` reached the host's Git Credential Manager, which tried to resolve `example.invalid` and hung; I stopped it. The committed tests set `GIT_CONFIG_NOSYSTEM` / `GIT_CONFIG_GLOBAL` for plain-git controls so this cannot happen in the suite.
- Scratch left in `D:\jarvis-work\m1\pt\p4f2` (basetemps, `exp1`, `patch1.py`, `commit-msg.txt`, `log-run2.txt`) and one empty `jarvis_git_empty_hooks_*` directory in the user temp folder.
