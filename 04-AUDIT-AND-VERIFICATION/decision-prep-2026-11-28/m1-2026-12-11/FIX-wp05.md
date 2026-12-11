# FIX — WP-05 process-tree kill + halt watcher (Phase 2, Decision 45)

Status: **all review findings fixed on Windows. POSIX paths are written but NOT RUN** (5 tests skip here; a Linux run is still required).

- Branch: `m1/halt-watcher` (worktree `D:\jarvis-work\m1\wp05`)
- Fix commit: `7576e5e` (on top of builder commit `cfaeeaa`). Not pushed, not merged.
- Review: `D:\jarvis-work\m1\REVIEW-wp05.md` (PASS-WITH-FIXES).

## Findings

| ID | Status | What changed |
|---|---|---|
| F-1 | **Fixed (Windows tested; POSIX variant written, not run)** | New test kills a real daemon process hard in the middle of a mission step, then checks the next start. Details below. |
| F-2 | Fixed | `JarvisDaemon.run_once()`: start, one tick with the watcher running, `stop()` in a `finally`. The `once` verb calls it. |
| F-3 | Fixed | `api/server.py` `run_from_env`: one block marked WP-05 starts the watcher with `owns_queue=False`, and stops it in the `finally`. |
| F-4 | Fixed | Uncontained POSIX spawn uses `start_new_session=True` (new `containment._posix_popen`). `posix_preexec(None)` now raises. The limited path still uses `preexec_fn` (older code, out of scope; note for WP-04). |
| F-5 | Fixed | `run_cmd` wraps `ProcessTrackingUnavailable` as `ToolError`. Nothing runs. |
| F-6 | Fixed | A child that cannot join its task job is refused: killed while still suspended, `ContainmentUnavailable` / `ToolError`. The "direct pid only" bucket (`loose`) is removed. `register()` raises `ProcessTrackingUnavailable`; `track()` returns `False`. |
| F-7 | Fixed | Watcher start failure: one audit row (`daemon.halt_watcher_unavailable`, deny), missions refused (`mission_refusal`), `DaemonRefused` raised. `tick()` audits a dead watcher once (`daemon.halt_watcher_died`) and restarts it; if it cannot restart, it refuses. |
| F-8 | Fixed | Current task cleared in `MissionEngine._finish` and in the daemon's `_run_item`. |
| F-9 | Fixed | `daemon.halted` audit row carries `killed=N` and kill errors. A failing `kill_all` is written in the row, not swallowed. |
| F-10 | Fixed | POSIX: a tree that could not be signalled (e.g. EPERM) stays registered for the next sweep. |
| N-1 | Fixed | `Job.kill()` returns the `TerminateJobObject` result; a failure is noted. |
| N-2 | Fixed | Uncontained `app_run` goes through `containment.spawn(argv, None)`, so it is registered before it runs. |
| N-3 | Fixed | `kill_all` stops the current task's containers even when the registry is empty. |
| extra | Added | Halt-watcher audit rows list kill errors (review F-6 "at minimum"). |

**Left for Phase 4 (not done, as instructed):** WP-04 must call `procs.register(task_id, container_task=True)`.

## F-1 in detail

Test: `test_controller_death_windows_daemon_killed_mid_task[no-trip|tripped]`, helper `tests/platform/daemon/_wp05_daemon_worker.py` (TEST-ONLY).

What it proves on Windows:
- The daemon process is killed with `TerminateProcess` while its step's child and grandchild run. Both are gone within 5 s (the task job closes with the daemon).
- Tripped case: a fresh process refuses to start (exit 3), twice. `resume()` needs `operator=True` and still refuses while the switch is tripped.
- The interrupted mission is INTERRUPTED and not re-run. `requeue` needs an operator.
- Audit rows present (`daemon.refused` / `daemon.recovered`); chain intact.

Mutation check (run, then reverted): with the task job created without kill-on-close, both cases fail.

New behaviour added for POSIX, where a tree in its own session outlives the daemon:
- `procs` writes tracked process groups to a ledger file (`<JARVIS_DATA>/tracked_procs.jsonl`, pid + `/proc` start time).
- `JarvisDaemon.start()` calls `procs.reap_leftovers()` before the halt check, so a refused start reaps too. A pid is only touched when its start time still matches. Audited as `daemon.reaped`.
- The logic is tested on Windows with a fake `killpg` (`test_next_start_reaps_ledgered_leftovers_and_never_a_reused_pid`). The real POSIX test (`test_controller_death_posix_daemon_sigkill_mid_task`) is marked posix-only and has not run.

Honest limits:
- **No Windows interlock trips the halt when the daemon dies.** The test pins that a halt tripped before the death stays latched; it does not make controller death itself a halt. On Linux that is the cp0708 death-check unit, which this branch does not test.
- "Operator resume" is tested as a refusal only. Re-arming a tripped switch is the root maintenance tool; no test here re-arms and restarts.
- The ledger needs `/proc` (Linux). On other POSIX systems nothing is written, so nothing is reaped at the next start.
- `start()` assumes one daemon per data directory (same assumption as the existing queue recovery). Running `once` beside a live daemon would reap the live daemon's children.

## Behaviour changes the lead should know

- A watcher that cannot start now stops the daemon (`refused`, exit 2) instead of running without it.
- `build_daemon` configures the ledger path (process-global in `procs`); the standalone `api` turns it off for its own process.
- `tick()` has one new call at the top (`_check_halt_watch`); `start()` has one new first line (`_reap_leftovers`). WP-02 may touch the same functions.
- `api/server.py` and the `once` branch of `__main__.py` were edited (small, marked WP-05) — expect textual conflicts with WP-02 / WP-00c.

## Tests run

All from `D:\jarvis-work\m1\wp05\01-CORE-ENGINE`, Windows, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\fix-wp05`. Prefix: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp05\<bt>`.

| Command | Result |
|---|---|
| `tests/platform/daemon/test_halt_watcher_wp05.py` | **38 passed, 5 skipped** (POSIX-only) |
| `tests/platform/daemon tests/platform/api tests/platform/tools1 tests/platform/tier3build tests/platform/deploy tests/platform/test_b6_test_binding_scope.py` | **554 passed, 17 skipped, 1 deselected** |
| `tests/platform/brain tests/platform/tools2 tests/platform/tier3ops tests/platform/sim` | **221 passed** |

The single-file run was made before one extra assert line was added to `test_build_daemon_wires_a_watcher_on_the_daemons_queue`; the `tests/platform/daemon` run in the second row includes it and passed. Full suite not run (brief rule). Linux not run.

The mutation run left 8 sleeping test processes behind; I stopped them and added cleanup to the test so a failing run cannot leak them again.
