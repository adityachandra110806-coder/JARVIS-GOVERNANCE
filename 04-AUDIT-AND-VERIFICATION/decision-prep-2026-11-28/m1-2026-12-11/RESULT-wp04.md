# RESULT WP-04: Container sandbox (AUD-1211-007, -028)

**Status: code COMPLETE and hermetically tested. The real-container acceptance tests are written
but have NEVER RUN (no Docker, Podman or WSL2 on this host). The sandbox image was not built.**

- Worktree: `D:\jarvis-work\m1\wp04`
- Branch: `m1/sandbox-runner`
- Commit: `0565cbe` (one commit, not pushed)
- Decisions cited: 39, 40. Label used everywhere: "sandbox-enforced (tested config)", never "OS-enforced".

## Files changed

New:
- `01-CORE-ENGINE/jarvis_platform/sandbox/__init__.py`: the contract (`SandboxResult`, `SandboxRunner`, `get_runner`, `SANDBOX_LABEL`), plus `SandboxRefused` / `SandboxUnavailable`, `reset_runner_cache()`, `startup_reap()`.
- `01-CORE-ENGINE/jarvis_platform/sandbox/docker.py`: `DockerRunner`, `detect_engine`.
- `01-CORE-ENGINE/jarvis_platform/sandbox/routing.py`: `route()` (the run_cmd hook target), `register_task_workspace` / `unregister_task_workspace`.
- `deploy/sandbox/Dockerfile`, `deploy/sandbox/README.md` (repo-root `deploy/`, next to `deploy/wsl`).
- `01-CORE-ENGINE/tests/test_sandbox_runner.py` (88 hermetic tests).
- `01-CORE-ENGINE/tests/test_sandbox_validation_docker.py` (17 `requires_docker` tests).

Edited (small, marked hook points):
- `jarvis_platform/tools/_common.py` `run_cmd`: one new keyword `sandbox_argv` and one marked block calling `routing.route(...)`.
- `jarvis_platform/tools/code.py`: passes `sandbox_argv=["python", "-I", <main.py>]`.
- `jarvis_platform/tools/terminal.py`: passes `sandbox_argv=["python", "-I", "-m", "pytest", ...]` for the approved pytest step.
- `jarvis_platform/__main__.py` `build_daemon`: ONE commented block calling `startup_reap()`.
- `pytest.ini` and `01-CORE-ENGINE/pytest.ini`: `requires_docker` marker registered in both; `addopts` untouched. The second file is the governed, ScopeGuard-protected one: the change is one marker line.
- `deploy/.gitattributes`: `sandbox/Dockerfile text eol=lf`.

## What every run looks like

`<engine> run --rm --pull never --name jarvis-sbx-<task>-<rand> --label jarvis.sandbox=1 --label jarvis.task=<id> --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m --mount type=bind,source=<workdir>,target=/work --workdir /work[/sub] --user <non-root> --cap-drop ALL --security-opt no-new-privileges --pids-limit N --memory M --memory-swap M --cpus C -e KEY=VALUE... <image> <argv>`

- Engine: `JARVIS_SANDBOX_ENGINE` = `auto` (docker, then podman) | `docker` | `podman` | `none`. Any other value means no engine. The path is bound at construction, never taken from a step.
- Other settings from the daemon environment: `JARVIS_SANDBOX_IMAGE` (default `jarvis-sandbox:py312`), `JARVIS_SANDBOX_MEMORY` (`1g`), `JARVIS_SANDBOX_CPUS` (`1.0`), `JARVIS_SANDBOX_PIDS` (`128`).
- Network: `network=True` raises `SandboxRefused` unless the runner was constructed with the literal `allow_network=True`. `get_runner()` never sets it and no environment variable does.
- Env: explicit allowlist only, always as `-e KEY=VALUE`. The daemon's own environment is never forwarded. `HOME` and `TMPDIR` are fixed to `/tmp`.
- Timeout: `<engine> kill <name>`; if the client still hangs, the client is killed too.
- `stop_task(task_id)`: `ps -q` filtered by both labels, then `kill`. Returns the count.
- `reap_orphans()`: `rm -f` of every container labelled `jarvis.sandbox=1`. `build_daemon` calls it at start.
- `get_runner()` returns a runner only when an engine binary is found AND `<engine> image inspect <image>` succeeds. Otherwise `None`. A positive result is cached; a negative one is re-probed after 30 s.

## Tests run

All from `D:\jarvis-work\m1\wp04\01-CORE-ENGINE`, with `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\wp04`.

| Command | Result |
|---|---|
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp04\bt -rs tests/test_sandbox_runner.py tests/test_sandbox_validation_docker.py` | 88 passed, 17 skipped (all 17 skips carry the `requires_docker` reason) |
| `... --basetemp ...\bt2 tests/platform/tools1` (regression: code, terminal, containment, one build_daemon user) | 264 passed, 6 skipped, 1 deselected |
| `... --basetemp ...\bt5 tests/platform/daemon/test_daemon_lifecycle_fix.py tests/platform/tier3build tests/platform/deploy` | 128 passed, 6 skipped |
| `python -m tools.interpreter_trace jarvis_platform/sandbox` | CRITICAL 0, HIGH 0 |

One thing seen once: when the same three targets were run together with `tests/test_interpreter_trace_exit_status.py` and `tests/test_fable_periph_interpreter_trace.py`, four tests in `tests/platform/deploy/test_enforcement_check_fix.py` reported fixture ERRORs (247 passed, 4 errors). That file passes alone (11 passed) and in the mix without the two tracer files. I did not find the cause. It does not touch the sandbox code, but I have not proven it predates this branch. The lead's full run will show it either way.

The full suite was not run (brief rule 4).

## Acceptance-test status (vision §7.2 list)

All nine exist as automated tests in `tests/test_sandbox_validation_docker.py`. **All skip here; none has ever executed against a real engine, so they may need fixes on first contact with a real host.**

| # | Item | Test(s) | Status |
|---|---|---|---|
| 1 | ro/rw mounts honoured | `test_workdir_is_read_write_and_everything_else_is_read_only`, `test_only_one_host_mount_exists` | written, skipped |
| 2 | host paths invisible | `test_host_paths_are_invisible` | written, skipped |
| 3 | symlink to host not followed | `test_symlink_to_host_is_not_followed`, `test_symlink_made_inside_cannot_write_to_the_host` | written, skipped |
| 4 | subprocess confined | `test_subprocess_is_confined_like_its_parent` | written, skipped |
| 5 | network blocked | `test_network_is_blocked`, `test_network_request_is_refused_by_the_production_runner` | written, skipped |
| 6 | not privileged | `test_container_is_not_privileged` | written, skipped |
| 7 | limits enforced | `test_memory_limit_is_enforced`, `test_pids_limit_is_enforced`, `test_cgroup_limits_are_visible`, `test_timeout_kills_the_container` | written, skipped |
| 8 | children die on stop | `test_children_die_when_the_task_is_stopped`, `test_stop_task_leaves_other_tasks_alone` | written, skipped |
| 9 | no container left after a controller crash | `test_no_container_is_left_after_a_controller_crash` | written, skipped |

Host command once the image exists: `python -m pytest -q -m requires_docker tests/test_sandbox_validation_docker.py`. All must pass, not skip.

## For the lead at integration

1. **Routing is inert until a task workspace is registered.** Nothing in this branch calls `routing.register_task_workspace(task_id, path)`. WP-03's wiring (or the lead) must call it after `prepare_task_worktree` and call `unregister_task_workspace(task_id)` on `release`. Until then every run takes today's best-effort path, even with Docker present. I chose this so that a machine that merely has Docker installed (CI, a dev box) does not change behaviour.
2. **Run dirs must lie inside the registered workspace.** `code_run` and the pytest step create their private dir under `workspace_root()/.jarvis_runs`. If WP-03 registers a task worktree that is not the tools' workspace root, a pytest step with no `pytest.ini` in its cwd is REFUSED (its generated config would be a host path outside the mount). That is fail closed, but it needs WP-03's workspace resolution to line up.
3. **`cwd` is an extension to the contract.** `DockerRunner.run` takes an extra optional keyword `cwd` (a directory inside `workdir`). Routing passes it only when cwd differs from the workspace root. A runner that implements only the Protocol will get a `TypeError`, which routing turns into a refusal.
4. **A qualifying call never falls back.** Refusal or engine failure returns `ok=False`, "nothing was run", with `containment` = the sandbox label and `sandboxed=True`. WP-09 should require `ok` as well, not just `sandboxed`.
5. **Result dict from the sandbox path** adds `sandboxed` and `sandbox_task` to the usual run_cmd keys; `returncode` is `None` on timeout, as on the legacy path.
6. Expected merge conflicts: the `markers` block in both `pytest.ini` files (other WPs add markers), and `run_cmd` in `_common.py` (WP-03, WP-05).
7. `stop_task` has a start race: a container whose `docker run` is still in flight is not listed by `ps` yet. WP-05's kill path should also kill the engine client process, or call `stop_task` again.

## Not done, and why

- Image not built, no real container run: no engine on this host (as instructed).
- Only `code_run`, `code_fix_loop` and the approved `python -m pytest` are routed. `app_test`, `app_run`, `project_run` and the plain allowlisted terminal commands still take the old path. The roadmap says "all code/test/terminal tools"; the task asked for one small hook, so the rest is left for a follow-up.
- No WSL-side install script for Docker/Podman (host setup, owner step).
- No seccomp/AppArmor profile beyond the engine default; no `--init`.

## Risks

- **Unvalidated on a real engine.** The flag set is standard, but nothing proves it on the target host yet. The label wording needs the owner's sign-off (roadmap "Roles").
- **Docker group membership is root-equivalent.** If the daemon user reaches Docker Engine through the `docker` group, the daemon itself can escape via the engine. The container confines model code, not the daemon. Noted in `deploy/sandbox/README.md`; rootless Docker or Podman avoids it.
- **Rootless Podman** may not be able to write `/work` with the non-root `--user`. Not solved; Docker Engine is the first target.
- **The reaper assumes one daemon per engine.** A second daemon starting on the same engine would remove the first one's sandbox containers.
- **Shared kernel.** A container is not a VM; kernel bugs remain a residual risk.
- **The governed `pytest.ini` was edited** (one marker line). It needs the usual second-person check.
- The Dockerfile pins `pytest==8.3.4`; the pin was chosen without network access and should be checked at build time.
