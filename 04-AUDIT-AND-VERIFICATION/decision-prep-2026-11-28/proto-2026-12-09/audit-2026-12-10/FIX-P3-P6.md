# FIX-P3-P6 (2026-12-10)

Fixer: Claude agent. Worktree `D:\jarvis-work\audit\wt-fix-p3p6`, branch `fix/platform-audit-p3p6`,
base `c888993`. Local commits only. Nothing pushed. No kernel file (`core/`, `security/`,
`infrastructure/`), no `02-DOCUMENTATION` file and no `jarvis_platform/sim/` file was changed.

Sources: `AUDIT-P3-BODY.md`, `AUDIT-P6-PRODUCT.md`, owner decisions in
`OWNER-DECISIONS-2026-12-10.md` (as relayed by the lead).

## 1. Commits

| Hash | What |
|---|---|
| `08f299a` | API preflight gate, approval routing, daemon lifecycle audit, exit codes, cooldown persistence, tests |
| `e52535a` | systemd unit, platform env override, enforcement check, WSL scripts, installer script, tests |
| `4fab989` | Tauri `read_token`, approval pop-up text, contract, BUILD-NOTES/README corrections |

## 2. Test counts (real runs, from `01-CORE-ENGINE`)

| Suite | Before (`c888993`) | After (`4fab989`) |
|---|---|---|
| `tests\platform` | 411 passed, 12 skipped, 2 deselected | 471 passed, 12 skipped, 2 deselected |
| Kernel hermetic (`--ignore=tests\platform`) | 2034 passed, 2 failed, 16 skipped, 21 deselected, 26 xfailed | 2034 passed, 2 failed, 16 skipped, 21 deselected, 26 xfailed |

- The 2 kernel failures are the same before and after: the F-122 strict-XPASS cases
  `test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`. Not caused by this work.
- The kernel "before" run used a clean `git archive` export of `c888993`
  (`D:\jarvis-work\audit\tmp-fix-p3p6-base`), because the worktree already had edits by then.
- +60 platform tests: 3 new files (60 tests). One existing test was replaced by a stricter one
  and 4 were edited (list in section 5).
- Failing-then-passing: I copied the new and edited tests into the clean base export and ran them
  against the unfixed code: **28 failed, 1 file could not be imported (its 36 tests did not run),
  35 passed**. On the fixed tree all of them pass. New files: 13 + 36 + 11 = 60 tests.

## 3. Issue by issue

| # | Issue | Result | Notes |
|---|---|---|---|
| 1 | `api` command skips preflight; `daemon --api` window | **Fixed** | Standalone `api` runs the same halt check + strict preflight (`JarvisDaemon.authorize_missions`). `/api/chat` is 503 unless the daemon started (or that check passed) and nothing is halted. Status, audit and halt stay served. The standalone process does not touch queue rows or the status snapshot. In `daemon --api` chat is 503 until `start()` succeeds. |
| 2 | Env template names provider `deterministic` | **Fixed by workaround (owner decision)**; template itself **not changed** | `01-CORE-ENGINE\deploy\env\jarvis.env.template` is a byte-locked extract of the runbook, so it stays. Added `deploy\env\jarvis-platform.env.example` (`JARVIS_PLANNER_PROVIDER=fake`), loaded by the platform unit after `jarvis.env`. An unknown provider now prints a clear config error and exits 78, which the unit does not restart. The runbook line goes to docs PR #80 (not mine). |
| 3 | Unit `ReadWritePaths` leaves out workspace; wrong test; no API on a deployed host | **Fixed** (not run under systemd) | `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups`. Test now checks the exact line. API choice: `--api` on `ExecStart` (in-daemon, 127.0.0.1), documented in `deploy\systemd\README.md`. |
| 4 | `enforcement_check.py` can never say ENFORCED | **Fixed** | Parses the check lines `core.bootstrap` really prints (`[ok  ] name = True`, `BLOCKERS:`, `Preflight passed.`, exit codes, `halted:`, audit `intact`). `core.bootstrap` has no JSON output. The words ENFORCED / NOT ENFORCED are no longer trusted. `enforcement-check.sh` only calls the Python file; its comments were corrected. |
| 5 | LIST and STATUS sent to one socket; silent empty list | **Fixed** (not run against a real broker on Linux) | LIST/SHOW go to `JARVIS_APPROVAL_OPERATOR_SOCKET`, STATUS to `JARVIS_APPROVAL_SOCKET`. A failed or refused LIST gives `broker: false` plus `error`. |
| 6 | Approve/Deny return fake 200 | **Fixed** | Never 2xx. No broker: 409 `broker required` (unchanged). Broker hook present: 501 `approval decisions not supported yet (F-102 pending)`, `decision_recorded: false`. Pending items carry `id`, and `action`, `tier`, `mission_id`, `reason` parsed from the broker's SHOW text when available. The pop-up says decisions are not supported. |
| 7 | Halt in `daemon --api` kills the API | **Fixed** | With `--api` the loop keeps idling after a halt (`run(hold_on_halt=True)`); a latched tick runs nothing. `/api/state` shows `daemon: "halted"`, `halted: true`. The phase is no longer overwritten by `stopped`. |
| 8 | Lifecycle events only on the bus; restart loop on refusal | **Fixed** | Started, refused, halted, stopped and crash recovery are written to the kernel AuditLog through `record_authorization` (actor `daemon`). If the start row cannot be written, the daemon refuses to start. Exit codes: 2 refused, 3 halted, 78 config; unit has `RestartPreventExitStatus=2 3 64 78`. |
| 9 | Initiative cooldowns lost on restart | **Fixed** | Saved in `$JARVIS_DATA\initiative_cooldowns.json`. A corrupt file is ignored (the notice is raised again, never suppressed). |
| 10 | `status` returns 0 when refused | **Fixed** | 0 only for `running` (or `api-only`); refused 2, halted 3, anything else 1. |
| 11 | Installer: missing icon breaks the build | **Fixed as asked (fail early); no installer exists** | `build-installer.ps1` checks prerequisites first and lists what is missing. No icon was invented. README states the backend is not bundled. Also fixed a pre-existing bug: `$PSScriptRoot` in a `param()` default is empty in Windows PowerShell 5.1, so the script failed on its first line. The dead PyInstaller step (output never packaged, unpinned `pip install`) was removed. |
| 12 | Tauri `read_token` reads any path | **Fixed in source, NOT COMPILED** | Only a regular file named `api_token`, at most 512 bytes, holding one token-shaped string. No Rust toolchain here, so it has never been built. |
| 13a | `... or True` assertion | **Fixed** | Real assertion; the two backends no longer share a name. |
| 13b | Stale BUILD-NOTES | **Fixed** | LAN bind, per-gate record, wrapped responses, pyttsx3, ambient described as library-only. |
| 13c | WSL caveat | **Documented, not "fixed"** | `deploy\wsl\README.md`: any Windows process of the user can `wsl.exe -u root` and remove HALT. |
| 13d | `bootstrap-in-wsl.sh` should start halted | **Fixed** (never run) | Creates root-owned HALT always, then stops if `jarvis` can remove it or write in `/etc/jarvis`. Adds `apt-get update`. |

## 4. Sim scenarios

No sim scenario needs to change. All sim tests pass unedited.

Two behaviours were kept the way the sim expects, on purpose:
- S05 expects `409 {"error": "broker required"}` with no broker. Kept. 501 is used only when a
  broker hook exists.
- S01 expects that after a halt a new chat mission is created and fails at the kernel gate. The
  sim builds its own `ApiContext` without a mission gate, so it still sees that. In production
  (`build_api_context`) the gate is always set and chat after a halt is 503 with no mission created.

One thing for the lead to decide at integration: the sim harness does not use
`build_api_context()`, so it does not exercise the new chat gate. Passing
`mission_gate=self.daemon.mission_refusal` in `sim\harness.py` would make it match production; S01's
last two checks would then have to expect a 503 instead of a failed mission.

## 5. Existing tests changed, and why

- `test_api_p6.py::test_approvals_forward_when_broker` replaced by
  `test_approval_post_with_broker_is_honest_501_never_fake_success`: the old test asserted the fake 200.
- `test_daemon_p3.py::test_run_loop_exits_on_halt`: phase after a halt is now `halted`, not `stopped`.
- `test_ambient_p3.py::test_failing_backend_does_not_raise`: removed `or True`.
- `test_ambient_p3.py::test_systemd_unit_hardening_keys`: checks the corrected `ReadWritePaths` line.
- `test_ambient_p3.py::test_enforcement_summarize`: the made-up string "kill switch ENFORCED" must
  now give ADVISORY.

## 6. Probe re-runs (copies of the auditors' scripts pointed at the fixed worktree)

`p6_live_server_fix.py` (real `python -m jarvis_platform api` subprocess, this ADVISORY Windows host):
- `JARVIS_API_BIND_LAN=1`: exit 1, `LanBindRefused` (unchanged).
- Provider unset: **exit 78**, `config error: JARVIS_PLANNER_PROVIDER is unset; it must be one of claude, fake, ollama` (was exit 1, `PlanRefused`).
- Server output: `refused: preflight blockers: executable configuration: FD_EXEC_UNAVAILABLE; kill switch is advisory ...; scope guard is advisory ...; workspace not nested under app ...`, then it serves status and halt only. This refusal is expected and correct on this host.
- GET `/api/state`: 401 without token; 200 with token, `daemon: "refused"`, `missions_blocked: "preflight refused: ..."`, `preflight_blockers` listed. CORS unchanged.
- POST `/api/chat` (both messages): **503** `missions unavailable: preflight refused: ...` (was 200, mission created). GET `/api/missions`: `[]`.
- GET `/api/audit`: first row `authorization / daemon / deny / daemon.refused: preflight blockers: ...`.
- GET `/api/approvals`: `{"approvals": [], "broker": false}`. POST: 409 `broker required`.
- POST `/api/halt`: 401 without token, 200 with. State then `halted: true`. Chat after halt: **503** `halted by kill switch` (was: new mission created and planner called).

`p6_daemon_api_fix.py` (`daemon --api` flow, preflight injected = SIMULATED pass):
- Before: 200 `daemon: "running"`. Halt: 200.
- "daemon loop ended + API shut down: **False**" (was True).
- After halt GET `/api/state`: **200**, `daemon: "halted"`, `halted: true` (was URLError).

`p3_restart.py` (unchanged script, real `build_daemon()`, separate processes, preflight SIMULATED):
- run1: deadline notice fired. run2 (after restart, inside the cooldown): `notices: []` (was fired again).

CLI on this host: provider `deterministic` -> exit 78 with the config message; provider `fake` ->
`refused: preflight blockers ...`, exit 2; `status` -> exit 2 (was 0).
`enforcement_check.py` -> `VERDICT: ADVISORY`, exit 1, with the kernel's own blockers listed.
`build-installer.ps1 -CheckOnly` -> exit 1, 5 items: icon, cargo, rustc, node_modules, backend not bundled.

## 7. What is still not verified

- No ENFORCED verdict has been seen on a real host. The "passing" enforcement test uses the real
  kernel printing code with a substituted verdict; it proves the format is read, nothing more.
- The systemd unit, the WSL scripts and the installer build steps have never been run.
- `main.rs` has never been compiled.
- The approval hooks have not been run against a real broker on Linux. Whether the API user may
  open the operator socket is a deployment decision nobody has made.
- A passing preflight in the API tests is simulated (patched `Runtime.preflight`); the refusing
  case uses the real, unpatched kernel preflight.
- `status` does not detect a stale `running` snapshot left by a killed process.

## 8. Deferred (not attempted, as instructed)

- Wiring ambient presence into the daemon.
- Real deadline / world data for the initiative engine.
- Real F-102 approval (runner approver, decision verb, FIDO2).
- Code signing.
- Bundling the Python backend into the installer; Windows service / autostart.
- Phone LAN access / HTTPS.
- `JARVIS_CODEX_BIN` / `JARVIS_SYSTEMCTL_BIN`: recorded only. No env file or runbook stage sets
  them, so a correctly built host still fails the kernel preflight with
  `executable configuration: INVALID_EXECUTABLE_CONFIG`.

Also seen, not in my scope, not changed:
- Missions queued through the daemon get no tool list in their planning context (P3 issue 7).
- A step already running is not stopped by a halt (P6 issue 5; kernel "finish then halt" policy).
- Chat runs whole missions inside the HTTP request, outside the daemon queue (P6 issue 9).
- `apps\desktop\src\api.ts` `State` type does not list the two new optional `/api/state` fields
  (`missions_blocked`, `preflight_blockers`); the UI does not show them yet.
- The unit's `ExecStartPre` uses a fixed `/etc/jarvis/HALT` path (same as the runbook's unit).

## 9. Scratch outside the repo (safe to delete)

`D:\jarvis-work\audit\tmp-fix-edit*.py`, `tmp-fix-msg.txt`, `tmp-fix-p3p6-base\` and `.tar`,
`tmp-fix-p3p6`, `tmp-fix-p3p6b`, `tmp-fix-p3p6c`, `tmp-fix-p3p6-live`, `tmp-fix-p3p6-daemonapi`,
`tmp-fix-p3p6-cli`, `tmp-fix-p3p6-restart`; probe copies
`C:\Users\DELL\AppData\Local\Temp\claude\s\664474459288\scratchpad\p6_live_server_fix.py` and
`C:\Users\DELL\AppData\Local\Temp\claude\s\664474459288\scratchpad\p6_daemon_api_fix.py`.
