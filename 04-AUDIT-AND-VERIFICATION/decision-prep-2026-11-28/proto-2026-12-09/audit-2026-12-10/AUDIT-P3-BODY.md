# AUDIT-P3-BODY (2026-12-10)

Auditor: independent Claude agent, read-only. Code: `D:\jarvis-work\audit\wt-platform`, detached at
`c888993` (origin/bundle/platform, PR #84). Scope: `jarvis_platform/daemon`, `jarvis_platform/ambient`,
the Tier 2 features (identity, visible state, persona, ambient), `deploy/wsl`, `deploy/systemd`,
`deploy/check`, and how preflight reports ENFORCED or ADVISORY.
Exit criterion: "the daemon survives restart; initiative fires; preflight ENFORCED in WSL2 and on the server."

All issues below are CANDIDATES. None is registered.

## 1. Verdict

The daemon is real code, not a stub. It has a real loop (`run()`/`tick()`), a durable SQLite queue,
fail-closed halt latching and strict preflight. I ran it through the real `build_daemon()` wiring in
three separate processes. The queue, mission store and memory survived the restart. An item left
RUNNING at the "crash" became INTERRUPTED and was not re-run. A HALT file made the restart refuse.
`--no-strict` really is gone (exit 64), and there is no environment variable or flag that bypasses
preflight. There is one hole: the standalone `python -m jarvis_platform api` command builds the daemon
but never calls `start()`, so it runs missions with no preflight at all. I confirmed this on this
ADVISORY host. The exit criterion is **NOT MET** as shipped:
- **Initiative**: the engine works when you feed it data. In production its main triggers have no
  data source. Nothing writes deadline metadata, the world model is empty and not shared, and the
  stalled-RUNNING rule can never see a RUNNING item. Notice cooldowns are lost on restart.
- **Ambient presence**: never wired into the daemon. It is library-only.
- **Deploy path is broken in three independent ways**, so the daemon cannot reach ENFORCED/running
  on the server or in WSL2 as written:
  1. The authoritative env template sets `JARVIS_PLANNER_PROVIDER=deterministic`, which is not a
     known provider. The daemon dies before preflight.
  2. The systemd unit's `ReadWritePaths` leaves out the workspace, so preflight blocks with
     "workspace not writable".
  3. `JARVIS_CODEX_BIN`/`JARVIS_SYSTEMCTL_BIN` are set nowhere, so preflight blocks with
     INVALID_EXECUTABLE_CONFIG.
- **`enforcement_check.py`**: it can never print ENFORCED for a host that really passes, because
  the kernel never prints the word it looks for.

Real ENFORCED status in WSL2 or on a server is UNVERIFIABLE-HERE: no WSL2, VM or systemd was used.
No document claims F-093/F-094 are solved. All deploy files still say they are blocked.

## 2. Verdict table

| Criterion / component | Verdict | Evidence |
|---|---|---|
| Daemon main loop | REAL | daemon.py:250-266 (`run` -> `start` -> `tick` loop, SIGTERM/SIGINT -> `request_stop`); ran it for real |
| State persists across restart (queue, missions, memory) | REAL (my run; preflight SIMULATED via DI) | queue.py:39-51 SQLite; run1 -> run2: QUEUED item kept, RUNNING -> INTERRUPTED, mission store kept `mis_5VX00A8AEZ` |
| Crash recovery (no auto re-run) | REAL | daemon.py:114, queue.py:105-111; run2 `INTERRUPTED: daemon restarted while running` |
| Halt latch / refuses start when halted | REAL | daemon.py:100-103, 163-168; run3 with HALT file -> `refused: kill switch is halted` |
| Strict preflight, `--no-strict` gone | REAL for `daemon`/`once`; **PARTIAL overall** | `__main__.py:85-90` exit 64 (ran it); no env bypass (grep); **`api` command skips preflight** (`api/server.py:467-477`, issue 1) |
| Daemon-level visible state (snapshot JSON, `status`) | REAL, minor gaps | state.py:56-76; `status` printed the real snapshot; exit 0 even for `refused`, no staleness check |
| Initiative engine (rules logic) | REAL (unit-tested with fakes; deadline fired in my real-wiring run with a hand-inserted item) | initiative.py:45-115; run1/run2 `notices: ["deadline:project:ship-report"]` |
| Initiative fires in production | **PARTIAL / mostly unreachable** | no production writer of `metadata["deadline"]` (grep); `WorldModel()` empty and unshared (`__main__.py:59`); stalled-RUNNING rule unreachable; cooldown not persisted (issue 6) |
| Scheduler `schedule.due` on tick | REAL (tested), output only on in-memory bus | daemon.py:196-203; test_wiring_p5.py:11-18 |
| Identity / recall | PARTIAL | identity.py:24-42; run2 greeting = "Last time you were working on: daemon ran 1 ticks" (recalls its own session marker, not work) |
| Persona | REAL but trivial | executive/agent.py:29-36 (`persona.json`, default fallback) |
| Ambient presence (state -> light/voice/phone) | PARTIAL: library real, **not wired** | presence.py:30-50; `AmbientPresence` is built only in tests (grep); daemon never calls `set_state` |
| Ambient backends (TTS, Home Assistant, ntfy) | UNVERIFIABLE-HERE (need pyttsx3/SAPI, an HA instance + token, an ntfy URL); logic SIMULATED-ONLY in tests via injected posters | backends.py:52-143 |
| Kernel gate use by daemon | REAL (no bypass in daemon) | daemon.py:209-239 only calls `engine.create/run`; `runner_factory` -> `MissionRunner` (`__main__.py:61`) |
| Daemon test suite quality | SIMULATED-ONLY for integration | test_daemon_p3.py uses FakeRt/FakeEngine; P7 tests monkeypatch `rt.preflight` |
| `deploy/wsl/setup-wsl.ps1` | PARTIAL (plausible, interactive, not run) | prints manual steps; does not set WSL2/systemd |
| `deploy/wsl/bootstrap-in-wsl.sh` | PARTIAL (not run); differs from runbook | does not start HALTED (runbook Stage 2 l.148-151), no "jarvis cannot rm HALT" check, no app/workspace |
| `deploy/systemd/jarvis-platform.service` | **Broken as written** (unprivileged user OK) | `User=jarvis` OK; `ReadWritePaths=/srv/jarvis/data` only (l.25) vs runbook l.546 includes workspace+backups |
| `deploy/check/enforcement_check.py` + `.sh` | **Broken (can never report ENFORCED)** | regex at l.35 vs kernel output core/bootstrap.py:191-203; my harness (issue 4) |
| Preflight ENFORCED in WSL2 / server | UNVERIFIABLE-HERE; also blocked by issues 2, 3, 5 | Windows run: ADVISORY with 3 blockers (expected) |
| F-093/F-094 claimed solved? | NO such claim (good) | all 5 mentions say "still block deployment" |

## 3. Issues (candidates)

1. **High: standalone `api` command runs missions with no preflight.** `__main__.py:100-102` ->
   `api/server.py:467-477`: `run_from_env` calls `build_daemon()` but never `d.start()`, so neither
   `rt.preflight()` nor the start-time halt check runs. `/api/chat` -> `executive.handle` ->
   `engine.run` (`executive/agent.py:132,141`) creates and runs missions. Confirmed: on this
   ADVISORY host (3 blockers), my probe created `mis_G9ZH8S88WW` and ran it to planning with the
   daemon phase still `created`. MissionRunner's per-step gates still apply, but this is the
   "strict preflight" bypass the owner removed, coming back through a side door. `daemon --api` has
   the same problem for a short window: the API starts (`__main__.py:108-110`) before `d.run()`
   does preflight.
2. **High: the authoritative env template names a planner provider that does not exist.**
   `01-CORE-ENGINE/deploy/env/jarvis.env.template:27` (runbook Stage 5 copy) sets
   `JARVIS_PLANNER_PROVIDER=deterministic`. `planner/factory.py:11` knows only
   claude/ollama/fake. Confirmed by running it: `failed: PlanRefused: unknown planner provider
   'deterministic'`, exit 1. Under `Restart=on-failure` (service l.18-19) that is an endless
   5-second crash loop.
3. **High: the systemd unit makes preflight fail every time.** `jarvis-platform.service:23-25`
   has `ProtectSystem=strict` with `ReadWritePaths=/srv/jarvis/data` only. Preflight requires
   `os.access(JARVIS_WORKSPACE, W_OK)` (core/bootstrap.py:110,142-143), and the workspace is
   `/srv/jarvis/app/workspace` (env template l.13), which is now read-only, so start is refused.
   The runbook's own `jarvis.service` (HARDWARE_RUNBOOK.md:546) includes the workspace and
   `/srv/jarvis/backups`. Confirmed by reasoning, not run: access(2) returns EROFS on a read-only
   bind mount. The test `test_systemd_unit_hardening_keys` (test_ambient_p3.py:95) locks in the
   wrong line.
4. **High: `enforcement_check.py` can never return ENFORCED on a host that passes.**
   `enforcement_check.py:35` looks for the uppercase word `ENFORCED`. `core.bootstrap main()`
   prints only `kill_switch_os_enforced = True` and "Preflight passed..." (bootstrap.py:191-203).
   The "ENFORCED: ..." verdict string is in the report dict but is never printed. Confirmed: I fed
   it the exact passing output and got `('ADVISORY', ['no ENFORCED marker in bootstrap output'])`.
   It also fails open on text like "NOT ENFORCED" (got `ENFORCED`). The kernel does not print that
   today, so this is latent. Any status line containing the halt path `/etc/jarvis/HALT` counts as
   a blocker (`\bHALT\b`). The unit test (test_ambient_p3.py:116) uses a made-up string
   "kill switch ENFORCED" that the real kernel never prints. Result: "preflight ENFORCED" cannot
   be shown with this tool.
5. **High (deploy): executable binding is configured nowhere.** `core/bootstrap.py:41-42,115-123`
   gives `ExecutableBinding(None)` -> `INVALID_EXECUTABLE_CONFIG` (security/exec_verify.py:49-52)
   -> a preflight blocker. Neither the env template, nor the runbook (0 hits), nor the platform
   unit sets `JARVIS_CODEX_BIN`/`JARVIS_SYSTEMCTL_BIN`. A correctly built server still fails
   preflight. This may be a kernel-level known issue; check before registering.
6. **Medium: initiative triggers are mostly dead in production, and dedupe does not survive a
   restart.**
   (a) Nothing writes PROJECT memory with `metadata["deadline"]` (grep for `metadata=`: none
   outside the stores).
   (b) `build_daemon` passes a fresh empty `WorldModel()` that nothing else holds
   (`__main__.py:59,72`), so `world_alert` never fires.
   (c) `_stalled` RUNNING-branch (initiative.py:70-74) cannot run: missions run synchronously in
   `tick()` before `initiative.check()`, and `start()` turns any leftover RUNNING into INTERRUPTED.
   (d) `_last_raised`/`_outcomes` live only in memory (initiative.py:38-39). Confirmed: the same
   deadline notice fired again straight after the restart (run1 and run2), inside the 1-hour
   cooldown.
   (e) Deadline and recall use `search(...limit=50)` ranked by hash-embedding similarity
   (sqlite_store.py:60-73). Past 50 items, deadlines or the newest sessions can silently drop out.
7. **Medium: missions queued through the daemon cannot be planned in production wiring.**
   daemon.py:217 calls `engine.run(mid)` with no context, and the executive passes only
   `{"history": ...}`. `allowed_tools()` returns `[]` without `tools`/`snapshot`
   (planner/providers.py:21-29). FakeProvider returns an empty plan, so PlanRefused. ClaudeProvider
   is prompted with "- (none)" tools. Confirmed: every mission in run1, run2 and the API probe
   ended `planning failed: PlanRefused`. The "Mission Engine" area should check this further.
8. **Medium: ambient presence is not connected to anything.** `AmbientPresence` is built only in
   tests (grep). The daemon's halt latch, mission start/finish and approvals never signal
   light/voice/phone. `deploy/BUILD-NOTES-P3.md:8` presents it as a delivered feature.
9. **Medium: refusal crash-loop and no audit trail of daemon lifecycle.** Refusal returns exit 2
   (`__main__.py:117-119`). `Restart=on-failure` with `RestartSec=5` stays under the default
   StartLimitBurst (5 in 10 s), so it retries forever, rebuilding the runtime and rewriting the
   snapshot each time. Daemon start, refusal, halt latch and interrupted items go only to the
   in-memory bus (daemon.py:60-67). No AuditLog row is written for them.
10. **Medium: WSL2 enforcement caveat missing from the docs.** `deploy/wsl/README.md:11-14` and
    `setup-wsl.ps1:35-36` say enforcement is "real" inside WSL2. Any process running as the
    Windows user can run `wsl.exe -u root` and remove `/etc/jarvis/HALT`. The root-owned HALT
    only binds the Linux `jarvis` account, not the Windows side. HARDWARE_RUNBOOK has 0 mentions
    of WSL or jarvis-platform, so "ENFORCED in WSL2" has no runbook procedure behind it.
11. **Medium: `bootstrap-in-wsl.sh` differs from the runbook.** It creates HALT only when `HALT=1`
    (l.36-39); the runbook says "Start HALTED" (HARDWARE_RUNBOOK.md:148-151). There is no
    `sudo -u jarvis rm -f /etc/jarvis/HALT` must-fail check (runbook l.158-159). It runs
    `apt install` without `apt update`. It does `sudo pip install` of unpinned requirements
    (playwright, faster-whisper, anthropic...) into a root venv.
12. **Low: identity recall shows its own bookkeeping.** `stop()` writes "daemon ran N ticks"
    (daemon.py:148-150) into the same episodic namespace that `recall()` reads. Missions run by
    the daemon write no episodic memory. Result (run2):
    `greeting = "At your service. Last time you were working on: daemon ran 1 ticks"`.
13. **Low: `status` is misleading.** `__main__.py:91-96` returns 0 for any snapshot, including
    `phase: refused` (confirmed) or a stale `running` left after a SIGKILL. `last_tick_at` is not
    checked. After a halt, `stop()` overwrites the phase to `stopped` (daemon.py:145).
14. **Low: test quality.**
    - test_ambient_p3.py:26 `assert ... == {"fake": False} or True` is a tautology.
    - `Boom` and `FakeBackend` share the name "fake", so the results dict collides.
    - `test_run_loop_stops_on_request_and_writes_session` (test_daemon_p3.py:246-258) never checks
      that the session was written.
    - All daemon tests use FakeRt/FakeEngine. No test drives the real Runtime preflight unpatched.
15. **Low: stale or inaccurate docs.**
    - `deploy/BUILD-NOTES-P3.md:13` says "pyttsx3 not in requirements", but it is in
      `jarvis_platform/requirements.txt`.
    - The env template header says "no daemon entry point exists" and `jarvis.service` uses
      `python -m main`, which conflicts with the new `python -m jarvis_platform daemon` and has no
      runbook update.
    - The service hard-codes `/etc/jarvis/HALT` in ExecStartPre (l.16) instead of following
      `JARVIS_HALT_FILE`.
    - `ambient.DaemonState` clashes in name with `daemon.DaemonState`.
16. **Low: the sim preflight waiver ships in the production package.** `sim/harness.py:33-43,153`
    waives the host-OS blockers. It is reachable only in-process, not from `__main__` (checked),
    but it is one import away.

Security checks:
- No shell injection in scope. `enforcement_check` uses list-form `subprocess.run`.
- No unsafe deserialization (json only).
- No secrets in files. Home Assistant and ntfy secrets come from `get_secret`/env, and a test checks
  the token is not logged.
- The Home Assistant/ntfy URLs are operator-configured with `urlopen` and have no scheme allowlist
  (backends.py:82-85). Low.

## 4. Commands run (real output)

- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-p3\pt1 tests\platform\daemon tests\platform\ambient` -> **34 passed in 0.31s**
- `python -m pytest ... tests\platform\tier3build\test_wiring_p7.py tests\platform\sim\test_sim_preflight_p7.py` -> **15 passed in 5.21s**
- `python -I deploy\check\enforcement_check.py --engine ...01-CORE-ENGINE` (temp JARVIS_* env under tmp-p3\run1) -> VERDICT ADVISORY, exit 1. The 3 kernel blockers were: FD_EXEC_UNAVAILABLE, kill switch advisory, scope guard advisory. That is correct for Windows.
- Same temp env, `python -m jarvis_platform daemon`:
  - with `JARVIS_PLANNER_PROVIDER=deterministic` -> `failed: PlanRefused: unknown planner provider 'deterministic'`, exit 1
  - with `fake` -> `refused: preflight blockers: ...`, exit 2
  - `daemon --no-strict` -> `refused: --no-strict was removed`, exit 64
  - `status` -> printed snapshot `phase: refused`, exit 0
- Scratch harness `p3_enf.py` (real kernel passing-output format through `summarize`): passing host -> `ADVISORY ['no ENFORCED marker']`; "NOT ENFORCED" -> `ENFORCED`.
- Scratch driver `p3_restart.py` (real `build_daemon()`, preflight injected = SIMULATED pass, separate processes, data in `D:\jarvis-work\audit\tmp-p3\run2`):
  - run1: 3 enqueued; tick ran item 1 (FAILED, PlanRefused); deadline notice fired; item 2 claimed then the process exited (simulated crash).
  - run2: before start `QUEUED 1, RUNNING 1, FAILED 1`; after start `INTERRUPTED 1`; mission store kept run1 mission; greeting recalled "daemon ran 1 ticks"; tick ran item 3; **deadline notice fired again** (cooldown lost).
  - run3 with HALT file: `refused: kill switch is halted`.
- `api-bypass` probe (no preflight injected, `start()` never called): `/api/chat`-equivalent `executive.handle("write a status report")` created and ran `mis_G9ZH8S88WW` (failed at planning), daemon phase `created`.
- Nothing was written in the worktree (PYTHONDONTWRITEBYTECODE=1, `-p no:cacheprovider`, basetemp on D:). `git status --short` is clean. No WSL, VM, Docker or network used.
