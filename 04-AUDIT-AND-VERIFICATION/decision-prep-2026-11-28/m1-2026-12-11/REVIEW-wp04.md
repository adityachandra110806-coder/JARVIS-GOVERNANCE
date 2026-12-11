# REVIEW WP-04: container sandbox runner (branch m1/sandbox-runner, commit 0565cbe)

Reviewer: Opus, independent, read-only. Diff base: integrate/m1-base-1210 (14 files, +1813/-6).
Docker/Podman are not installed on this host, so the docker argv was judged by reading the code and
the 17 `requires_docker` tests were judged by reading them, not by running them.

## Verdict: PASS-WITH-FIXES

The runner is well built. The fixed flag set matches the brief and nothing in a step can loosen it.
The contract matches BRIEF-M1, plus one documented extra keyword (`cwd`). No gate is weakened. The
label is honest and `get_runner()` never returns a fake. Four problems stop this from being
"done" for Night Shift:
- once a task worktree is registered, the sandbox is still optional (F1);
- with the expected WP-03 layout, routing does not reach code_run (F2);
- the rw mount lets the container leave files that host-side git later runs (F3);
- docker-group membership is disclosed, but only in a README (F4).

None of them makes this branch less safe than the base, because routing is inert until something
registers a task workspace. All four must be fixed before routing is turned on or the label is
relied on.

## Argv check (docker.py:233-246, build_run_argv)

| Requirement | Result |
|---|---|
| `--network none` by default; network=True refused unless the constructor allows it | OK. :224-229 refuse unless `allow_network is True` (literal, :160). `get_runner()` never sets it and no env var does. Routing hard-codes network=False (routing.py:106). Any value other than a bool is refused. |
| Read-only rootfs + tmpfs | OK. `--read-only --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m`. |
| Single bind mount | OK. One `--mount type=bind,source=<realpath>,target=/work`. The source is resolved through `pc.resolve`; the filesystem root, commas, quotes and newlines are refused (:166-179). No `-v`, no volumes-from. |
| Non-root user | OK. Numeric uid[:gid], uid 0 refused (:144). default_user() never returns root. Dockerfile `USER 10001`. |
| cap-drop ALL, no-new-privileges | OK. |
| pids/memory/cpu limits | OK. `--pids-limit`, `--memory`, `--memory-swap` set equal, `--cpus`. All are validated by regex and range. |
| No docker socket | OK for the argv: there is no socket mount. The top-level `docker.sock` name check in workdir (:176) is extra defence. |
| Label per task | OK. `jarvis.sandbox=1` + `jarvis.task=<id>` (id regex-checked) + a unique name. |
| Env allowlist | OK. Only `-e KEY=VALUE` for allowlisted keys, and HOME/TMPDIR are fixed. The daemon env is never forwarded (no bare `-e KEY`). |
| Timeout kill | Mostly OK. `<engine> kill <name>`, then the client is killed. Gap: see F6. |
| stop_task by label | OK. `ps -q` filtered by both labels, then `kill`. The count comes from the engine's echoed ids. The start race is disclosed. |
| get_runner() never a fake | OK. It returns a DockerRunner only if the engine binary is found and `image inspect` succeeds; otherwise None. The negative result is re-probed after 30 s. `test_production_package_has_no_fake_runner` checks this. The fake launcher lives only in tests. |

Not present, and acceptable as residual: `--init`, a custom seccomp/AppArmor profile (the engine
default is asserted by test 6), and `--ulimit nofile`.

## Findings

**F1. SHOULD-FIX (blocks turning routing on). A registered task workspace with no engine silently runs on the host.**
routing.py:97-99 returns None when `get_runner()` is None. run_cmd then runs the old best-effort
host path (_common.py:250-257) even though the cwd is inside a registered Night Shift worktree.
The roadmap asks that "all code/test/terminal tools route through it" (AC2/AC4). A Docker daemon
that is down or a missing image therefore downgrades isolation without anyone noticing.
There is also a WP-09 hazard. `is_sandboxed_test_run` checks `get_runner()` at authorization. If the
run then takes the host path (workspace not registered, or cwd outside it, see F2), a step that was
pre-authorized because it would be sandboxed runs unsandboxed.
Fix:
- When `task_for_path(cwd)` hits and the runner is None, return `_refused("no sandbox engine")`.
  Absence is not consent.
- Add a `require_sandbox=True` parameter for run_cmd, set by the WP-09 path, that refuses unless
  `route()` actually ran the call (`result["sandboxed"] is True`).
- Add a test: a registered workspace with no runner gives ok=False, "nothing was run".

**F2. SHOULD-FIX (integration). code_run's run dir is outside any task worktree, so it is never routed.**
code.py:42 runs in `scratch_dir()` = `workspace_root()/.jarvis_runs/...` (_common.py:139-144). If
WP-03 puts the task worktree anywhere other than exactly `workspace_root()` (e.g.
`<root>/night/<id>`), `task_for_path(d)` misses. code_run then falls back to the host silently. It
is not refused; the RESULT note 2 covers only the pytest case. The pytest step is refused when the
cwd has no config file, because the generated `private/pytest.ini` lies outside the mount.
Fix:
- Make `run_dir()` task-aware: create it under `<task worktree>/.jarvis_runs` when a task is active
  (the WP-03 hook), and exclude it from capture_diff.
- Or have route() bind-mount the run dir as a second, task-owned rw mount.
- Add a test with the worktree as a subdirectory of `workspace_root()`.

**F3. SHOULD-FIX (blocks turning routing on). Writes to the rw worktree reach host-side git.**
The whole worktree is mounted rw, including `.git`. In a `git worktree` (WP-03 uses one), `.git` is a
file: `gitdir: <host path>`. Model code in the container can rewrite that file to point at a
directory it creates inside /work, with a crafted `config`. The next host-side git command then
runs repo-config programs on the host, as the daemon (WP-03 `capture_diff`, the WP-08 report).
`hardened_git_args()` covers hooksPath, fsmonitor and pager only. It does not cover
`diff.external`, textconv, `filter.*`, `core.sshCommand` or `gpg.program`, and it cannot fix a
moved gitdir. This is AUD-1211-029 reached through the container. I did not craft it; I report it
from reading.
Fix:
- Add a second, read-only bind of `<ws>/.git` over `/work/.git`, and update the "only one host
  mount" test to allow exactly that one.
- And/or make WP-03 recompute the gitdir from its own record instead of reading `.git`, and run
  git with `--no-ext-diff --no-textconv` and `GIT_CONFIG_NOSYSTEM=1`.
- Put this in the integration checklist for WP-03 and WP-08.

**F4. SHOULD-FIX (blocks deployment). Docker-group membership is root-equivalent; it is disclosed too narrowly.**
deploy/sandbox/README.md ("Things to check on the host") and the RESULT risks say this correctly.
It is missing from:
- the code docstring (sandbox/__init__.py);
- HARDWARE_RUNBOOK;
- bootstrap/preflight enforcement reporting.

Consequence: the daemon user becomes able to remove the root-owned `/etc/jarvis/HALT`, rewrite
root-owned governance files and change the env file (via `docker run -v /:/host`). Any code
execution inside the daemon process breaks H0's "Layer 1 OS-enforced" premise. The container
confines model code; it does not confine the daemon.
Fix:
- State it in the module docstring and in HARDWARE_RUNBOOK (the stage that installs the engine).
- Make preflight report the kill switch and ScopeGuard as ADVISORY, not ENFORCED, when the daemon
  user can reach a rootful engine (`docker info` SecurityOptions has no `rootless`).
- Prefer rootless Docker/Podman as the target, or a root-owned fixed-flag helper behind a sudoers
  allowlist instead of the `docker` group.
- Get an owner decision on which engine to use (D-B).

**F5. SHOULD-FIX. Acceptance test 1 does not prove that the rootfs is read-only.**
test_sandbox_validation_docker.py:85-93 writes to /etc, /usr, /, /home, /var and /root as a non-root
uid. Those writes fail with EACCES even without `--read-only`, so the test passes if the flag is
dropped. The same applies to the child's `/etc/child_wrote` in test 4 (:181-184).
Fix: assert `os.statvfs('/').f_flag & os.ST_RDONLY`, or that the `/` line in mountinfo has `ro`, or
write to a path the run uid owns in the image. Keep the EACCES probes as extras.

**F6. SHOULD-FIX. Timeout or interrupt while the container is still starting can leave a container running.**
docker.py:327-336:
- `kill <name>` fails if the container is not created yet.
- Killing the CLI client (SIGKILL) does not stop an attached container.

A slow-start container can therefore outlive the timeout until the next daemon start (reaper only).
Fix: after killing the client, retry `kill <name>` (or `stop_task(task)` / `rm -f <name>`) a few
times over ~10 s. Add a hermetic test where the first kill returns non-zero.

**F7. SHOULD-FIX. Container stdout goes to the engine's log driver without a bound.**
The json-file log on the host (`/var/lib/docker/containers/...`) grows without limit while a chatty
process runs. output_cap only trims the client-side tail. A print loop can fill the host disk
before the timeout.
Fix: add `--log-driver none` (attached stdio still reaches the client; verify on the host), or
`--log-opt max-size=1m --log-opt max-file=1`. Add it to the argv test.

**F8. SHOULD-FIX. The pids-limit test will probably fail on a real host, for the wrong reason.**
:277-291 starts up to 200 Python sleepers (about 8-10 MB RSS each) under the 96 MB memory limit.
The cgroup OOM killer will act before the 32-pid limit is reached, so the result is a flaky
failure, not a false pass.
Fix: use `/bin/sleep 30` children (present in python:3.12-slim) or a runner with `memory="512m"`
for this test.

**F9. NIT. Engine-level failure looks like a test failure.**
If the engine is down after the positive cache, `docker run` exits 125 and route() returns
`ok=False, returncode=125, sandboxed=True`. WP-08 could report that as "tests failed".
Fix: map rc 125 (the engine's own error code) to `_refused(...)`, "nothing was run". Alternatively,
drop the cached runner on rc 125 / SandboxUnavailable.

**F10. NIT. Inputs checked late or narrowly.**
- `register_task_workspace` accepts any non-empty task_id, but DockerRunner refuses ids outside
  `_TASK_RE`, so the run is refused late. Validate with the same regex at registration.
- The socket-name check (docker.py:176) looks only at the top level of the worktree.

**F11. NIT. Possible flakes from asynchronous removal.**
Test assertions `containers(...) == []` right after a timeout or stop (:318, :349) can flake because
`--rm` removal is asynchronous. Poll for up to 10 s.

**F12. NIT. Dockerfile.**
- The `python:3.12-slim` base is not digest-pinned. Pin `@sha256:...` at first build and record it.
- `pip install` has no `--require-hashes`.
- The image has only pytest, not "the repo toolchain" (roadmap). Real repos' tests will fail for
  missing dependencies. Record this as a known gap, or define the per-repo image story.
- The README's "no shell tools added" is accurate (slim still has sh/coreutils); test 4 relies on
  `sh`.

**F13. NIT. Scope.**
Only code_run, code_fix_loop and approved pytest are routed. app_test, app_run, project_run and
allowlisted terminal commands still run on the host (disclosed). This is a roadmap gap, to be
tracked as a follow-up.

## Are the §7.2 requires_docker tests real once Docker exists?

Yes, mostly. They go through the production `DockerRunner.run` and `build_run_argv`, and
`get_runner()` supplies the engine and image. Notes per item:

| # | Item | Assessment |
|---|---|---|
| 1 | ro/rw mounts | The rw write-through and the single mount (mountinfo) are real. The ro-rootfs proof is weak (F5). |
| 2 | Host paths invisible | Real for the engine sockets and `/mnt/c`. The host tmp_path probes pass trivially (container /tmp is tmpfs), which is acceptable. |
| 3 | Symlinks | Real: an absolute host symlink in /work resolves inside the container namespace. |
| 4 | Subprocess | Real for uid and network. "ro" is weak (F5). |
| 5 | Network | Strong: `/sys/class/net == ['lo']`, connect and DNS fail, and the production runner refuses network=True. |
| 6 | Not privileged | CapBnd == 0, NoNewPrivs and Seccomp active are the meaningful checks. CapEff/CapPrm and setuid are trivially 0 for non-root. |
| 7 | Limits | Memory and cgroup values are real. Pids will probably flake (F8). The timeout test is real. |
| 8 | Children die | Real: the file-growth check after stop. |
| 9 | Crash | Real: the controller is SIGKILLed while the CLI client is orphaned, then the reaper runs. Gap: no test that `build_daemon` calls `startup_reap` against a real engine (hermetic coverage only). |

Missing:
- A real-engine test of the env allowlist: set a secret in os.environ and pass it in `env`, then
  assert the container cannot see it.
- An end-to-end test through `run_cmd`/`code_run` with a registered workspace (currently only
  DockerRunner directly).

Note: once an engine exists, these tests run in the default `pytest -q`, because addopts excludes
only `live`.

## Safety checklist
- No gate weakened: yes. The run_cmd hook sits inside `isolate and runner is None and containment
  is True` and returns early only when routed. Otherwise the old path is unchanged.
- Fail closed: yes, for qualifying calls (refusal = nothing run, no fallback). There is a gap for
  "registered + no engine" (F1).
- TEST-ONLY waiver: none reachable. The fake launcher is test-only; the `launcher=` constructor
  keyword is used only by trusted wiring/tests.
- Bypass flag: none. There is no env var that opens the network or relaxes flags.
- Labels: honest. It says "sandbox-enforced (tested config)", never "OS-enforced", and the README
  and RESULT state "never run".
- Protected files: the governed `01-CORE-ENGINE/pytest.ini` gets one marker line (addopts
  unchanged). The commit cites Decisions 39/40 and AUD-1211-007/-028, with a second-person check
  pending. It should also cite Decision 41 per BRIEF rule 7 only if test-run policy is touched;
  it is not touched.
- interpreter_trace on the sandbox package: CRITICAL 0 / HIGH 0, per the builder. Not re-run.

## Test runs (this review)
Run from `D:\jarvis-work\m1\wp04\01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\rev-wp04`:
- `python -m pytest -q -p no:cacheprovider --basetemp ...\bt1 -rs tests/test_sandbox_runner.py tests/test_sandbox_validation_docker.py`:
  **88 passed, 17 skipped**. All skips carry the requires_docker reason.
- `python -m pytest -q -p no:cacheprovider --basetemp ...\bt2 tests/platform/tools1`:
  **264 passed, 6 skipped, 1 deselected**.

## Integration notes for the lead
1. Routing is inert until `routing.register_task_workspace(task_id, path)` is called. Wire it into
   WP-03 `prepare_task_worktree` and `unregister_task_workspace` into `release`. Resolve F1, F2 and
   F3 at the same time.
2. WP-09 `is_sandboxed_test_run` must require the routed result (`sandboxed is True and ok`), not
   just `get_runner() is not None` (F1).
3. WP-05 `kill_task` should call `get_runner().stop_task(task_id)` and also kill the engine CLI
   client process (start race, F6).
4. Conflicts:
   - `run_cmd` in `_common.py` (WP-03 workspace resolution, WP-05 registration). This hook is the
     first statement inside the `isolate` branch; keep it before `cm.run`.
   - The `markers` block in both pytest.ini files.
   - `build_daemon`: one block after `computer.configure`.
5. `DockerRunner.run(..., cwd=)` is an extension. Other runners that implement only the Protocol
   will get a TypeError, which becomes a refusal.
6. The reaper removes every `jarvis.sandbox=1` container on the engine, which assumes one daemon
   per engine. Keep it that way, or add a daemon-instance label.
7. The host step before any label claim: build the image, record its digest, and run
   `python -m pytest -q -m requires_docker tests/test_sandbox_validation_docker.py` with all tests
   passing, none skipped. Fix F5 and F8 first.
