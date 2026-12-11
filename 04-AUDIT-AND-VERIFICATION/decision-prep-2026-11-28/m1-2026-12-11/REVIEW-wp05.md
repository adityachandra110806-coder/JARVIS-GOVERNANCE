# REVIEW — WP-05 process-tree kill + halt watcher

- Reviewer: independent Opus reviewer (read-only), 2026-12-10
- Branch `m1/halt-watcher`, worktree `D:\jarvis-work\m1\wp05`, commit `cfaeeaa` (one commit on `integrate/m1-base-1210`)
- Fixes AUD-1211-006. Commit title cites Decision 39 + AUD-1211-006.

## Verdict: PASS-WITH-FIXES

The core works and I checked it in the code, not just the RESULT file:
- Every platform spawn path that goes through `containment.spawn` registers the child to the current task. On Windows that happens while the child is still suspended, so the whole tree lands in the task job.
- A timeout kills the whole tree.
- The watcher only reads the kill switch, fails closed and never un-halts.
- The AC6 test really proves that the child and grandchild die while the daemon thread lives, and that it was the **watcher** that killed them.

Nothing is BLOCKING for this branch's scope. The roadmap's second AC6 clause (controller-death interlock: daemon `kill -9`) is not built and must stay on the WP-05 open list (F-1). The SHOULD-FIX items below are small.

## Focus questions

1. **Job Object per task, KILL_ON_JOB_CLOSE, terminated by kill_task (Windows): YES.**
   - `procs._attach` (procs.py:151-161) creates `cm.Job(None)` with the default `kill_on_close=True`, so the KILL_ON_JOB_CLOSE flag is set (containment.py `Job.__init__`).
   - `_kill_windows` (procs.py:211-230) calls `TerminateJobObject` and then `close()`.
   - In `spawn()`, `_track(p.pid)` runs *before* `adopt_suspended`. The per-run limit job therefore nests under the task job (Windows 8+ nested jobs). Verified by `test_windows_task_job_holds_the_whole_tree_and_nests_the_limit_job`.
   - The return value of `TerminateJobObject` is ignored (containment.py `Job.kill`). This is masked by the KILL_ON_JOB_CLOSE `close()` right after it (NIT N-1).
2. **killpg TERM then KILL (POSIX): code is correct, but NOT RUN.** `_kill_posix` (procs.py:233-265) works as follows:
   - SIGTERM, a grace wait, then SIGKILL to the survivors only.
   - It never kills our own group: `pgid == pid and pgid != getpgid(0)`.
   - It skips a pid that was reused (Linux start-time token).
   - The contained path already uses `setsid`, and `posix_preexec(None)` returns `os.setsid`, so every spawned child leads its own group.

   The 2 POSIX tests skip on Windows. The other 18 tests are platform-neutral and have never run on Linux. A Linux run is needed before merge (Decision 37 bar).
3. **Every platform spawn registered: YES for production paths.** A repo grep for `Popen`/`subprocess.run` under `jarvis_platform/` finds 4 spawn sites:
   - `containment.spawn` (tracked).
   - `procs.run` → spawn (tracked).
   - `app_builder.py:130`, the uncontained `containment=False` path: registered *after* start (N-2).
   - `tier3/ops/infrastructure.py:23` (`_default_runner`, frozen module, 30 s probes): NOT tracked, and the builder disclosed this.
   - Injected `runner=` (tests only) bypasses tracking. No production caller injects a runner.
4. **Timeout kills the tree: YES.** `procs.run` (procs.py:336-349) calls `cm._kill_tree(p, job)` on the per-run job (Windows) or `killpg` (POSIX). `test_timeout_kills_grandchildren_of_an_uncontained_command` passes.
5. **HaltWatcher:**
   - It fails closed: `status()` raising returns halted (procs.py:381-386).
   - It never writes the switch. The test uses a switch whose `__getattr__` asserts on any other attribute.
   - It re-arms only by observation, and clears only its own `_halted` mirror.
   - The interval is clamped to ≤1 s.
   - It writes one audit row per halt. While halted, a sweep that kills something is audited again.
   - The audit row (AUTHORIZATION deny, fresh correlation id, no INTENT) follows the existing `JarvisDaemon._audit` lifecycle pattern. AuditLog uses per-thread connections, so the watcher-thread write is safe.
6. **Watcher started in `run()` instead of `start()` (the deviation): acceptable, with one fix.**
   - The reason is real. `KillSwitch.status()` latches process-wide on a read failure, and many tests call `start()` without `stop()`. A leaked thread would poison later tests.
   - `run()` always ends in `stop()`.
   - `daemon` and `daemon --api` are covered.
   - `once` and hand-driven `start()/tick()` are covered by `_latch()` → `kill_all()` **only at the next halted tick** (`test_halted_tick_kills_registered_trees_even_without_the_watcher_thread` proves that).
   - `once` runs ONE tick. A trip during a long step in `once` is not acted on until that step's `run_cmd` timeout (30–600 s). On POSIX, trees left behind survive process exit. On Windows they die at exit, because the task job closes.
   - `once` is not used by any deploy unit (grep), so this is a manual verb. Still a gap; see F-2.
   - The standalone `api` verb runs `/api/chat` missions in-process with no watcher (F-3; the builder disclosed this).
7. **run_cmd behaviour change:** the uncontained path now raises `ProcessTrackingUnavailable` (`RuntimeError`) when spawn cannot set up the tree handle, and nothing runs. That is fail-closed and correct. Where it lands:
   - It reaches `MissionEngine.run`, whose generic `except Exception` (engine.py:282) gives `FAILED "runner error"`.
   - No production code catches only `ToolError`.
   - It is inconsistent with the contained path, which raises `ToolError` (F-5).
   - Decoding is now `errors="replace"` (was strict). This is benign.
   - On Windows, uncontained commands (git, terminal, deploy) are now created suspended and placed in a job. On POSIX they get `preexec_fn=os.setsid` (F-4).
8. **AC6 test proves child+grandchild death while the daemon runs: YES (Windows).**
   - It uses a real KillSwitch (b6_binding), a real AuditLog and the real `run_cmd` → `procs.run` → `cm.spawn` path.
   - It spawns a real child and a real grandchild.
   - `JarvisDaemon.tick` is synchronous (daemon.py ~392 `engine.run(mid)`). While the step runs, the loop thread is blocked inside the 120 s `run_cmd`, so the daemon's own `_latch` backstop cannot be the killer.
   - The test also asserts that the watcher's single row has `killed>=2`. If `_latch` had killed first, the watcher's row would read `killed=0` and the test would fail.
   - Mutation reasoning: with the watcher removed, the trees live until the 120 s timeout and `wait_dead(within=5)` fails. I did not run that mutation (read-only rules).
   - Weaknesses:
     - The Engine is a stub that calls `set_current_task` itself. The real engine hook is pinned separately in `test_engine_marks_each_step_with_the_mission_as_current_task`.
     - The interval is 0.2 s, not the production 1.0 s (still well under 5 s).
     - Containers are only covered by a fake runner (they depend on WP-04).

## Findings

**F-1 SHOULD-FIX (acceptance gap; lead tracking): controller-death interlock not built.**
- Roadmap WP-05 AC: "daemon `kill -9` mid-task → container reaped, halt still latched, restart refuses until operator resume". No test exists, and the RESULT discloses this ("Not done" item 2).
- Windows: the task jobs die with the daemon (KILL_ON_JOB_CLOSE), but no test pins it.
- POSIX: the setsid'd trees survive daemon death unless the systemd unit uses `KillMode=control-group`.
- Fix:
  - Add a `requires_linux_host` test (or a cp0708 unit check) that asserts `KillMode=control-group` / OnFailure in the unit.
  - Add a Windows test: spawn a helper daemon process that starts a tracked tree, `TerminateProcess` the helper, and assert the tree is gone.
  - Do not mark WP-05 AC6 complete until this exists.

**F-2 SHOULD-FIX: `once` has no watcher during its tick** (`__main__.py` ~241-244: `d.start(); d.tick(); d.stop()`). A mid-step trip waits for the step timeout.
- Fix without touching WP-02's verb table: add `JarvisDaemon.run_once()` in daemon.py, which runs `start()`, then `_halt_watch(True)` and `tick()` inside a `try`, with `stop()` in the `finally`. Then switch the `once` branch to call it (1 line, or let the lead do it at merge).
- The thread cannot leak, for the same reason as `run()`.

**F-3 SHOULD-FIX (wiring; owner WP-00c/WP-02): the standalone `api` verb runs missions with no watcher.**
- Fix as the builder suggests in `run_from_env`: set `d.halt_watcher.interrupt_queue = False`, then `start()` before `serve_forever`, and `stop()` in the `finally`.
- Track it in the lead's integration list so it does not get lost.

**F-4 SHOULD-FIX: `posix_preexec(None)` returns `os.setsid` as a `preexec_fn`** (containment.py ~258-259). This now runs for EVERY uncontained command (git, terminal, deploy) in a process that is guaranteed multi-threaded: the watcher thread, plus the API threads.
- CPython documents `preexec_fn` as unsafe when threads are present (deadlock risk in the forked child).
- Fix: in `spawn()`, when `limits is None` on POSIX, use `subprocess.Popen(argv, start_new_session=True, **popen_kw)`. That is `setsid` done in C, with no Python in the child.
- The existing limited path also uses `preexec_fn`. That is pre-existing and out of scope, but worth a note for WP-04.

**F-5 SHOULD-FIX: inconsistent error type** (`_common.py` ~250-255). `ProcessTrackingUnavailable` escapes `run_cmd` as a `RuntimeError`, while the contained path wraps `ContainmentUnavailable` as a `ToolError`.
- It is fail-closed today because the engine catches `Exception`. But the step record only says `runner error: ProcessTrackingUnavailable`, and any future `except ToolError` caller would crash.
- Fix: in `run_cmd`, wrap `p = run(argv, **kw)` with `except _procs.ProcessTrackingUnavailable as exc: raise ToolError(str(exc)) from None`. Do this only when `runner is None`.

**F-6 SHOULD-FIX: silent degradation when the task-job assignment fails (Windows).**
- In `_attach` (procs.py:158-160), a failed `Job.assign` puts the pid in `loose` and records only a `_note`. A halt then `TerminateProcess`es the direct pid only, and grandchildren survive.
- `track()` never raises, so `spawn()` carries on. For uncontained runs, the per-run job (without kill-on-close) is closed at the end of `run()`, so nothing else holds the tree.
- Fix (fail closed): have `track()` return bool and raise `ContainmentUnavailable` from `spawn()` when the task-job assignment failed. The existing kill-and-raise branch covers it. At minimum, put `procs.last_errors()` into the halt audit row.

**F-7 SHOULD-FIX: the watcher's start is not fail-closed and its liveness is unchecked.**
- `_halt_watch` (daemon.py ~189-204) swallows any exception from `hw.start()`, so the daemon runs missions with no watcher and leaves no record of that.
- Fix: on a start failure, write `self._audit("halt_watcher_unavailable", "deny", ...)` and set a status field. Optionally refuse missions (`mission_refusal`).
- In `tick()`: when `self.halt_watcher` is set and `not running` while the loop is active, audit once and restart it.

**F-8 NIT: the current task is never cleared.** `engine.py` (~272-274) sets `set_current_task(mid)` at each step and never resets it.
- Processes started later by non-mission code, and threads that never set TLS (which fall back to the global `_current`), are attributed to the last mission.
- A WP-06 `kill_task(mid)` after the mission ended would also kill those processes.
- Fix: call `set_current_task(None)` in `MissionEngine._finish` (or a `finally`), as part of the same single hook.

**F-9 NIT: `_latch` swallows kill failures** (daemon.py ~124-128, `except Exception: pass`), and the "halted" audit row has no kill count.
- Fix: `n = procs.kill_all()` and append `killed=n` plus `procs.last_errors()[-3:]` to the `_audit("halted", ...)` detail.

**F-10 NIT: kill errors drop the entry.** `kill_task`/`kill_all` pop tasks before killing.
- POSIX: if `killpg` fails with EPERM, the entry is lost and the next sweep will not retry it.
- Windows is safe, because `close()` kills.
- Fix: re-insert tasks whose kill reported errors, or keep them until `_empty()`.

**N-1 NIT:** `Job.kill` ignores the `TerminateJobObject` return value, and `_kill_windows` counts `active` even if the call failed. Check the BOOL and `_note` the failure.

**N-2 NIT:** in `app_builder.py:130` (uncontained, trusted-wiring only), `Popen` is registered after it starts. On Windows, early grandchildren escape the job. On POSIX there is no setsid, so only the direct pid is killed. Use `cm.spawn(argv, None, ...)` there too. Not reachable from production wiring (no `containment=False` caller).

**N-3 NIT:** `kill_all` adds the current task to the container stop list only when the registry is non-empty (procs.py:313-315). A container-only task that never called `register(container_task=True)` is missed. WP-04 must register (see integration).

## Safety checklist
- No gate weakened. The watcher is read-only on the kill switch and fails closed. `check_path`/kernel are untouched. No `core/`, `security/` or `infrastructure/` files changed.
- No bypass flag. No TEST-ONLY waiver is reachable from production: `b6_binding` is used only in tests.
- Labels are honest:
  - `LABEL = "best-effort process-tree kill, NOT a security boundary"`.
  - The docstring states the limits (setsid escape, late registration, daemon death on POSIX).
  - Nothing claims OS-enforced.
- Fail-closed: a `run_cmd` tracking failure refuses. Gaps: F-6 (silent loose fallback) and F-7 (watcher start failure is silent).

## Test runs (Windows, `D:\jarvis-work\m1\wp05\01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\rev-wp05`)
1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp05\bt tests/platform/daemon/test_halt_watcher_wp05.py` → **18 passed, 2 skipped** (POSIX-only), 8.7 s.
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp05\bt2 tests/platform/tools1/test_containment_p4.py tests/platform/tools1/test_containment_all_p7.py tests/platform/tools1/test_containment_fixreview_p4.py tests/platform/tools1/test_tools1_p4.py tests/platform/tools1/test_audit_fixes_p4.py tests/platform/tier3build/test_build_tools_p7.py tests/platform/daemon tests/platform/test_b6_test_binding_scope.py` → **242 passed, 11 skipped**, 44.5 s.

Not run: Linux (forbidden for reviewers). The mutation check (watcher removed → AC6 fails) was reasoned from the code, not executed.

## Integration notes for the lead
- **`tools/_common.py` `run_cmd`** (~250-255): WP-05 replaced `run = runner or subprocess.run` with the `procs.run` fallback.
  - The WP-04 sandbox route must come BEFORE this fallback.
  - The WP-03 workspace resolution only touches `cwd`, so it does not conflict logically, but the lines are adjacent.
  - The `isolate` path (`cm.run`) is tracked via `spawn`.
- **`__main__.py` `build_daemon`:** `halt_watcher=halt_watcher` is inserted as the FIRST kwarg of the `JarvisDaemon(...)` call, and there is a wiring block just above the return. WP-04 and WP-06 blocks will sit next to it, so expect a textual conflict.
- **`mission/engine.py`** (~272-274): the hook sits immediately before the `kill_switch.assert_running` try. The WP-06 budget check and the WP-07 step-record changes are in the same loop. Keep the order: `set_current_task`, then the budget check, then `assert_running`.
- **`daemon/daemon.py`:** new `halt_watcher` kwarg, `_halt_watch`, `_latch` backstop, `stop()`/`run()` changes. WP-02 (queue/cancel) may touch `run`/`tick` too.
- **WP-04 contract dependency:** containers must call `procs.register(task_id, container_task=True)` with the same task id (= mission id). Otherwise `kill_all` cannot stop them (N-3). `procs.current_task()` gives the id.
- **WP-06:** a budget stop should call `procs.kill_task(mission_id)`. Clear the current task at mission end (F-8) first.
- **WP-00c/WP-02:** standalone `api` watcher start (F-3). `once` → `run_once()` (F-2).
- **Contract:** `register`, `kill_task`, `kill_all`, `HaltWatcher(rt, interval_s=1.0)`, `start()` and `stop()` match BRIEF-M1. A keyword-only `queue=` was added; this is a compatible extension.
- A Linux run of `test_halt_watcher_wp05.py` (all 20 tests) is required before the branch counts as green on both platforms.
