# RESULT — WP-05 Process-tree kill + halt watcher

Status: **DONE on Windows; POSIX paths written and tested by code only (their 2 tests skip here, not run on Linux).**

- Branch: `m1/halt-watcher` (worktree `D:\jarvis-work\m1\wp05`)
- Commit: `cfaeeaa` — "WP-05: process-tree kill + halt watcher (AUD-1211-006; Decision 39)". Not pushed.
- Fixes: AUD-1211-006. AUD-1211-009 (API halt 500) is WP-00c's and is untouched.

## Files changed (paths relative to `01-CORE-ENGINE/`)

| File | Change |
|---|---|
| `jarvis_platform/daemon/procs.py` (new) | Registry (`register`, `kill_task`, `kill_all`, thread-safe), `HaltWatcher`, plus helpers `track(pid)`, `set_current_task`, `current_task`, `run` (tracked `subprocess.run` replacement), `registered`, `last_errors` |
| `jarvis_platform/tools/containment.py` | `Job(limits=None, kill_on_close=...)` tree handle, `Job.assign`, `Job.active_processes`, `posix_preexec(None)`, one `_track(p.pid)` hook in `spawn()` |
| `jarvis_platform/tools/_common.py` | `run_cmd` uncontained path uses `procs.run` instead of `subprocess.run` (one hook) |
| `jarvis_platform/tools/app_builder.py` | uncontained `app_run` path registers (one line) |
| `jarvis_platform/mission/engine.py` | one step-boundary hook: `procs.set_current_task(mid)` (lazy import) |
| `jarvis_platform/daemon/daemon.py` | `halt_watcher=` kwarg; started in `run()`, stopped in `stop()`; `_latch()` calls `procs.kill_all()` |
| `jarvis_platform/__main__.py` | one wiring block in `build_daemon()` |
| `tests/platform/daemon/test_halt_watcher_wp05.py` (new) | 20 tests |

## How it works

- **Task id = mission id.** The engine sets it before each step. A process started outside a mission goes to task `"untracked"`; `kill_all()` still kills it.
- **Windows:** one Job Object per task (KILL_ON_JOB_CLOSE). The child is assigned while suspended, so its whole tree is in the job. The existing per-run limit job nests under it. Verified here, including two limited runs in one task.
- **POSIX:** each tracked child is its own process group; kill is `killpg` SIGTERM, then SIGKILL after 2 s. Never our own group. Linux start-time check guards against pid reuse.
- **Containers:** `sandbox.get_runner().stop_task(task_id)` when `jarvis_platform.sandbox` imports and a runner exists.
- **HaltWatcher:** reads `kill_switch.status()` every ≤ 1 s (interval is clamped to 1 s). On halt: `kill_all()`, `queue.interrupt_running(...)`, one audit row (`actor=halt_watcher`, `halt_watcher.kill: ...; killed=N; queue_interrupted=M`). Once per halt; later polls sweep again and audit only if something was killed. It only reads the kill switch. `status()` raising counts as halted.
- While the watcher reads halted, a newly registered process is killed at once.

## Tests run

All from `D:\jarvis-work\m1\wp05\01-CORE-ENGINE`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\wp05`, Windows only.

| Command (prefix `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp05\bt`) | Result |
|---|---|
| `tests/platform/daemon/test_halt_watcher_wp05.py` | 18 passed, 2 skipped (POSIX-only) |
| `tests/platform/tools1 tests/platform/brain tests/platform/daemon` | 401 passed, 8 skipped, 1 deselected |
| `tests/platform/tools2 tests/platform/tier3ops tests/platform/sim tests/platform/api tests/platform/test_b6_test_binding_scope.py` | 262 passed |
| `tests/platform/tier3build tests/platform/deploy` | 92 passed, 6 skipped |

Full suite not run (brief rule 4).

## Acceptance test status

- **AC6 — PASS on Windows:** `test_ac6_trip_kills_child_and_grandchild_within_5s_while_the_daemon_keeps_running`. Real KillSwitch (b6_binding fixture), real AuditLog, real `run_cmd` child plus grandchild; after `trip()` both are gone in about 1 s, the daemon loop thread is still alive, the queue item is INTERRUPTED, one audit row is present, the chain verifies.
- `test_app_run_server_stops_on_halt_while_the_daemon_process_lives` reproduces the audit scenario directly — PASS.
- Timeout kills grandchildren — PASS. Watcher fail-closed on `status()` exception — PASS. `kill_task` on unknown task returns 0 — PASS.
- I did not run a mutation check (removing the watcher to confirm AC6 then fails).

## Not done, and why

1. **POSIX tests not executed.** `test_posix_sigterm_then_sigkill_after_the_grace_period` and `test_posix_kill_uses_the_process_group_and_never_our_own` skip on Windows; only WP-00a may use the Linux runner. The other 18 tests are platform-neutral and should also run on Linux, but have not.
2. **Roadmap items outside my prompt's build list:** the controller-death interlock test (daemon `kill -9` mid-task, systemd OnFailure / cp0708) and the API halt `durable` flag (WP-00c). On Windows the task jobs close when the daemon dies, so trees die with it; on POSIX nothing in this module runs after daemon death.
3. **Standalone `api` verb starts no watcher.** It has no loop and no tick, and `api/server.py` is not mine. Fix is two lines in `run_from_env`: `d.halt_watcher.interrupt_queue = False; d.halt_watcher.start()` before `serve_forever`, `stop()` in the `finally`.
4. **`tier3/ops/infrastructure.py` `_default_runner`** still calls `subprocess.run` directly (systemctl/docker probes, 30 s timeout). Left alone: frozen module per roadmap §5.
5. **Watcher is started by `run()`, not `start()`** — a deviation from the prompt's wording. Reason: `KillSwitch.status()` latches a process-global on any read failure, and many existing tests call `start()` without `stop()`. A watcher left running after a test's B6 emulation was removed halted every later test in the process (I hit this: 4 failures in the api and b6-scope tests). `run()` always ends in `stop()`, so the thread cannot leak. `once` and hand-driven `start()/tick()` are covered by the `_latch()` backstop instead.

## Risks and notes for the lead

- **Behaviour change in `run_cmd`:** uncontained commands (git, terminal_read/exec, deploy) now go through `containment.spawn(argv, None)`. If the tree handle cannot be set up, `procs.run` raises `ProcessTrackingUnavailable` (a `RuntimeError`, not `ToolError`) and nothing runs. Output decoding now uses `errors="replace"`.
- **Merge hot spots:** `run_cmd` (WP-03/WP-04 also edit it), `build_daemon` return call (I added `halt_watcher=halt_watcher` as the first kwarg), `engine.run` step loop (WP-06/07).
- **WP-04 must call `procs.register(task_id, container_task=True)`** (or pass the same task id): `kill_all()` can only stop containers of task ids it knows, plus the current task.
- **WP-06:** `kill_task(mission_id)` is the call for a budget stop. It kills everything the task started, including an `app_run` server from that mission.
- POSIX limits: a descendant that calls `setsid()` itself escapes `killpg`; unreaped zombie leaders make a kill wait the full 2 s grace. Label used in code: "best-effort process-tree kill, NOT a security boundary".
- On Windows a venv `python.exe` is a launcher plus a child, so kill counts are processes, not commands (tests assert `>=`).
- Windows handles: one job handle per task is held until the task is killed or found empty when a new task registers.
