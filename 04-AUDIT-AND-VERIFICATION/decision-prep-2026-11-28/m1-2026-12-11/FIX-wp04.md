# FIX WP-04: container sandbox runner (REVIEW-wp04 findings)

- Worktree: `D:\jarvis-work\m1\wp04`, branch `m1/sandbox-runner`
- Commit: `100e11f` (on top of `0565cbe`; not pushed, no merge, no rebase)
- Decisions cited: 45 (fix round), 40 (engine), 41/43 (a pre-authorized sandboxed step must be able to require the sandbox). 44 not touched.
- **Nothing here ran against a real engine.** No Docker or Podman on this host. All 26 `requires_docker` tests skip. The rootless modes, the log flags and the nested read-only `.git` mount are unvalidated.

## Findings

| ID | Status | What changed |
|---|---|---|
| F1 | fixed | `routing.route()`: registered task workspace + no usable engine = refusal ("nothing was run"), never the host path. `run_cmd(..., require_sandbox=True)` refuses unless a container runs the call (ToolError when a runner/containment override would bypass the hook). `routing.was_sandboxed(result)`. Refusals now carry `sandboxed=False`, `sandbox_refused=True`; `sandboxed is True` means a container actually ran it. |
| F2 | fixed | `_common.run_dir(prefix, near=None)` creates run dirs under `<task worktree>/.jarvis_runs` (`routing.run_dir_base`, `routing.active_task(task_id)` for calls with no path, i.e. code_run). The pytest step passes `near=cwd`. A `.jarvis_runs` link leading out of the worktree is refused. |
| F3 | fixed (container side) | `<workdir>/.git` (file or dir) is bind-mounted read-only over `/work/.git`; a symlink/junction `.git` is refused. Host-side git hardening (gitdir from the daemon's record, no ext-diff/textconv) is WP-03 / Phase 4, noted in the docstring and README. |
| F4 | fixed (function + docs); preflight wiring deferred | `DockerRunner.engine_security()` and `sandbox.engine_enforcement_report()`: rootful engine, unverifiable engine, or docker-group membership = `advisory: True`, label `"rootful engine: docker group is root-equivalent"`, `downgrades: [kill_switch_os_enforced, scope_guard_os_enforced]`. Fail closed. Logged at daemon start (`startup_reap`). Rootless is the documented default in the module docstrings, `deploy/sandbox/README.md` and a HARDWARE_RUNBOOK note. Rootless Podman gets `--userns keep-id` from `get_runner()`. `core/bootstrap.py` is not changed: calling the report from preflight is Phase 4. |
| F5 | fixed | Read-only rootfs proven by `statvfs("/").f_flag & ST_RDONLY` and the mountinfo `ro` option, in the parent and in the child process. EACCES probes kept as extras. |
| F6 | fixed | After a failed kill-by-name (or a hung client) the client is killed and the container is looked up and force-removed by name over about 10 s (`_cleanup_by_name`). Hermetic test with a failing first kill; real-engine test with a 0.05 s timeout. |
| F7 | fixed | Docker: `--log-driver json-file --log-opt max-size=1m --log-opt max-file=1`. Podman: `--log-driver k8s-file --log-opt max-size=1mb`. Flags not verified on a host. |
| F8 | fixed | pids test uses `sleep 30` children and a 512m runner; asserts the run was not OOM-killed. |
| F9 | fixed | Engine exit 125 sets `engine_error: True`, prefixes stderr, and resets the runner cache. A program that itself exits 125 is flagged too (ok stays False). |
| F10 | partly | `register_task_workspace` validates the id with the runner's pattern. The socket-name check is still top-level only (a full tree walk per run was not worth it; no socket is ever mounted by name). |
| F11 | fixed | Real-engine tests poll up to 10 s for `--rm` removal. |
| F12 | partly | Dockerfile base image carries a PIN-PENDING block (no network here). Hermetic test: pin and marker must change together. `requires_docker` test `test_sandbox_base_image_is_digest_pinned` fails while unpinned on a host with an engine. `pip --require-hashes` and the "image has only pytest" gap are documented, not fixed. |
| F13 | deferred (Phase 4, per prompt) | Routing `app_test` / `app_run` / `project_run` and wiring `register_task_workspace`. |

New `requires_docker` tests: env allowlist, `code_run` / pytest step / `require_sandbox` end to end, `.git` read-only (file and dir), timeout shorter than container start, engine-mode report.

## For the lead (Phase 4)

1. Call `routing.register_task_workspace(task_id, ws.path)` after WP-03 `prepare_task_worktree`, wrap the task in `routing.active_task(task_id)`, and `unregister_task_workspace` on release. The id must match `[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`.
2. Behaviour change: with a workspace registered and no engine, `code_run` and the approved pytest step are refused. They no longer run best-effort on the host.
3. A refusal result has `sandboxed=False` (was `True`). Use `routing.was_sandboxed(result)` or `require_sandbox=True`.
4. Call `sandbox.engine_enforcement_report()` from preflight and downgrade the two checks it lists when `advisory` is true.
5. Rootless Docker: write access to `/work` for the non-root container uid is not solved (README). Rootless Podman is the simplest target.
6. `.git` is protected from the container only. A host-side tool that writes files in the worktree can still change it: WP-03 host-side hardening.
7. `HARDWARE_RUNBOOK.md` (governance doc) has one added note; needs the usual second-person check.

## Tests run

From `D:\jarvis-work\m1\wp04\01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\fix-wp04`.

| Command | Result |
|---|---|
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp04\bt2 -rs tests/test_sandbox_runner.py tests/test_sandbox_validation_docker.py` | 117 passed, 26 skipped (all `requires_docker`) |
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp04\bt3 tests/test_sandbox_runner.py tests/test_deploy_runbook_sync.py tests/platform/tools1 tests/platform/daemon/test_daemon_lifecycle_fix.py tests/platform/tier3build tests/platform/deploy` | 521 passed, 12 skipped, 1 deselected |
| Same hermetic file against a copy of the pre-fix code (`git archive 0565cbe`) | 33 failed, 2 errors, 82 passed: every new or changed test fails without the fix |
| `python -m tools.interpreter_trace jarvis_platform/sandbox` | CRITICAL 0, HIGH 0 |

The container-side snippets of the changed real-engine tests were compile-checked only. The full suite was not run.
