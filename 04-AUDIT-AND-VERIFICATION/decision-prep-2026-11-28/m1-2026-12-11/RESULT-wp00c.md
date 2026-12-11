# RESULT WP-00c: docs reconciliation + quick wins

Status: **COMPLETE for the scope in the prompt** (items left out are listed in section 6).
Builder: Claude (Fable 5.2 agent), 2026-12-10. Owner Decision 39 (runtime host: Decisions 33/34/40).

## 1. Branch and commits

- Worktree: `D:\jarvis-work\m1\wp00c`, branch `m0/docs-quickwins` (base `b74ce9a`). Not pushed. Nothing else touched.
- Commits:
  - `7c5bdad` fix(plan_safety): reject non-object plan steps with PlanRejected (AUD-1211-019). Protected file; cites Decision 39.
  - `1c510c6` fix(platform): honest halt/autonomy answers, real blockers, waiver in audit row (AUD-1211-009, -010, -017, -022).
  - `1c2d2eb` docs+deploy: jarvis.service runs the real entry point; docs match the code (AUD-1211-020, -034).

## 2. What changed, by finding

| ID | Change | Files |
|---|---|---|
| AUD-1211-009 | `POST /api/halt` catches the trip failure. `TripPersistenceError` (kernel latches first) gives 200 `{"halted": true, "durable": false, "code", "restart_refusal_confirmed", "warning", "audited"}` and one AuditLog row (actor `api`, decision `info`) when the log is writable. A full trip gives `{"halted": true, "durable": true}`. Never `halted: false`: if a trip fails with some other error AND the switch does not read halted, the answer is a 500 "halt FAILED ..." with no `halted` key. | `jarvis_platform/api/server.py` (`_halt_post`, `_audit_api`) |
| AUD-1211-010 | `GET` and `POST /api/autonomy` answer 503 `autonomy store unavailable` when `rt.autonomy` is None/missing or the dial raises. 400 (bad level) and 403 (raise / AutonomyViolation) unchanged. | `jarvis_platform/api/server.py` (`_dial`, `_autonomy_post`) |
| AUD-1211-017 | When start is refused because the kill switch is already halted (incl. halted at build), the daemon also runs the read-only preflight and keeps the blockers in state, the snapshot file and `/api/state`. The refusal stays "halted" (exit 3) and the audited reason is unchanged. A preflight that raises or returns a malformed report is itself a blocker. | `jarvis_platform/daemon/daemon.py` (`_collect_blockers`, `_check_start`) |
| AUD-1211-019 | `validate_plan_graph` raises `PlanRejected("step N: must be an object, got <type>")` for any non-mapping step. 6 added lines. | `core/plan_safety.py` |
| AUD-1211-022 | With `_preflight` replaced, the `daemon.started` / `daemon.api_authorized` row reads `PREFLIGHT WAIVER (test/sim only): kernel preflight replaced in-process by '<name>' ...` instead of "strict preflight passed". Name = the hook's `waiver_name` attribute, else its `__qualname__`; non-printable characters replaced, 120-char cap. The sim harness names its hook `sim_preflight (SIM/TEST ONLY: host-OS blockers waived)`. No production bypass: no CLI flag, env var or `build_daemon` argument reaches the hook (test asserts this). | `jarvis_platform/daemon/daemon.py` (`_preflight_note`), `jarvis_platform/sim/harness.py` |
| AUD-1211-020 | Runbook Stage 9 block and its mirror: `ExecStart=... python -m jarvis_platform daemon --api` (only that unit line changed). Runbook note under the unit rewritten. Fixed extraction header changed in the test and all four mirrors (it said "python -m main ... no daemon entry point exists. No installer exists"). Sync test extended: every mirrored unit runs a module that exists; runbook unit and `deploy/systemd/jarvis-platform.service` agree on ExecStart, User/Group, WorkingDirectory, ExecStartPre, ReadWritePaths. | `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`, `01-CORE-ENGINE/deploy/{systemd,env}/*` (4 files), `tests/test_deploy_runbook_sync.py`, `deploy/systemd/README.md` |
| AUD-1211-034 | CLAUDE.md: layout (jarvis_platform/, 01-CORE-ENGINE/deploy/, 06-volume-i-specs, apps/, deploy/, .github/), daemon commands + exit codes, KillSwitch rewritten for B6 (witness, FAIL_CLOSED, trip contract, manifest, Stage 5b), new "Platform Layer" section (incl. WSL2 runtime host, Decisions 33/34/40), Environment (PLANNER_PROVIDER is read; CODEX_BIN / SYSTEMCTL_BIN required by preflight and set nowhere; safety DB location; platform variables), Testing, Status (dated notes on B-1, B-2, B-6, C-4, F-2, H-1; "No daemon entry point exists" paragraph replaced by the real entry point + a list of what still stops a start; where the current record lives). README.md: platform layer, apps/ and deploy/ rows, "The daemon" section (WSL2, B6 witness, the two BIN variables, planner provider, tier 3). Env example: the wrong "every mission ends planning failed" claim replaced by what the code does; same stale sentence fixed in `jarvis_platform/daemon/BUILD-NOTES.md`. | `CLAUDE.md`, `README.md`, `deploy/env/jarvis-platform.env.example`, `jarvis_platform/daemon/BUILD-NOTES.md` |

Also changed: `apps/contract/api-contract.json` (additive: halt 200 fields + `durable` required, halt 500, autonomy 503).

New test files: `tests/test_plan_safety_non_dict_steps.py`, `tests/platform/api/test_api_halt_autonomy_aud1211.py`, `tests/platform/daemon/test_daemon_blockers_waiver_aud1211.py`, `tests/platform/deploy/test_env_example_fake_planner_aud1211.py`.

## 3. Tests run (Windows host, from `01-CORE-ENGINE/`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\wp00c`)

Full suite NOT run (brief rule 4). Final runs on the committed tree (`1c2d2eb`):

1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp00c\bt tests/test_deploy_runbook_sync.py tests/test_plan_safety_non_dict_steps.py tests/test_patch.py`
   - **145 passed, 0 failed.**
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp00c\bt tests/platform/api tests/platform/daemon tests/platform/deploy tests/platform/sim tests/platform/ambient/test_ambient_p3.py tests/platform/infra/test_infra_p1.py tests/platform/p4world/test_p4_world_presence.py tests/platform/tier3build/test_wiring_p7.py -rs`
   - **330 passed, 3 skipped, 0 failed** (181 s). The skips are pre-existing and host-related: `test_wsl_deploy_w8_w9.py:236` (Windows `bash` may be WSL's), `test_infra_p1.py:86` (no `yaml` module), `test_infra_p1.py:204` (needs a POSIX sh).

Earlier runs of the same files in smaller groups (before the commit, same content) were all green: new tests 73 passed; api + daemon + sim-preflight + test_patch 283 passed; api + daemon + deploy + ambient + infra + sim-preflight 265 passed / 3 skipped; sim + objection-log + world-presence + wiring 77 passed.

Not run: Linux (only WP-00a may use the clone runner). The new tests use no Windows-only behaviour, but `test_real_kill_switch_unprovisioned_host_halt_is_200_not_500` and `test_real_runtime_halted_at_build_reports_real_preflight_blockers` depend on an unprovisioned host reading halted; the second skips with a reason if a host ever verifies a binding without provisioning.

**Pre-existing pytest quirk found (not caused by this branch):** if platform test paths are separated on the command line by a non-platform path, the second platform group loses the `b6_binding` fixture from `tests/platform/conftest.py` ("fixture 'b6_binding' not found"). Reproduced with untouched files only: `tests/platform/deploy/test_wsl_deploy_w8_w9.py tests/test_patch.py tests/platform/api/test_api_p6.py` gives 10 errors. Keep platform paths together (as above), or run from the root. The lead may want this recorded.

## 4. Acceptance test status (roadmap WP-00c)

- "`test_deploy_runbook_sync` green": **MET** on Windows (part of run 1).
- "a doc-claims checklist re-run by an independent agent": **NOT DONE here** (it must be an independent Opus agent). Suggested checklist: every claim in the new CLAUDE.md "Platform Layer", "Environment" and "Status" text, plus the README "The daemon" section, against the tree at `1c2d2eb`.

## 5. FINDINGS.md register updates needed (NOT made: owner decision)

FINDINGS.md was not edited. Based on the code in this tree, the owner may want to decide:

| Row | Register now | Suggested update | Evidence |
|---|---|---|---|
| F-109 | OPEN | FIXED / waiting for independent review | `core/bootstrap.py` `_resolve_audit_db` refuses blank, `:memory:`, `file:` (agent-5 section 6) |
| F-144 | OPEN | same | `_resolve_state_path` + absolute-path checks in `core/bootstrap.py` |
| F-145 | OPEN | same | `_resolve_state_path("JARVIS_HALT_FILE")` in `core/bootstrap.py` |
| F-146 | OPEN | same | `core/safety.py` module docstring and the pinned-anchor HALT check |
| F-098 | OPEN | probably FIXED by B6 (enrollment row + witness epoch compare); needs a check before any status change | `core/safety.py` `status()` |
| F-099 | OPEN | PARTIAL: `trip()` now raises unless both sinks confirm; the API now reports `durable: false` (this branch). If both sinks fail, a restart can still come up armed | `core/safety.py` `trip()`, commit `1c510c6` |
| F-002 | OPEN (P0) | Text update only: the kernel `Runtime` still builds no ObjectionLog, but the platform daemon builds one, ON by default (Owner Decision 6) | `jarvis_platform/__main__.py` `build_objection_hook` |
| F-057 | (JARVIS_PLANNER_PROVIDER read nowhere) | Superseded: read by `jarvis_platform/planner/factory.py` and `__main__.py` | grep |
| F-006 | OPEN (P0) | No status change; note that B6 adds binding/absolute-path/dir-exists conditions; host proof still missing | agent-5 section 6 |
| AUD-1211-009, -010, -017, -019, -020, -022, -034 | not registered | If the owner registers the AUD-1211 list: fixed on `m0/docs-quickwins` (commits above), pending review; -034 is partial (see section 6) | this file |
| New candidate | not registered | `JARVIS_CODEX_BIN` / `JARVIS_SYSTEMCTL_BIN` are required by preflight and set nowhere (12-10 H19, agent-5 D5/R6). Now documented, still not provisioned | CLAUDE.md Environment |
| New candidate | not registered | Two units now run the same daemon (`jarvis.service` in the runbook, `deploy/systemd/jarvis-platform.service`); which is the unit of record is undecided | runbook Stage 9 note |

Also stale and not edited: `02-DOCUMENTATION/03-governance/NOT_DONE_YET.md` (B-1, B-6, F-2, H-1, C-4 verdicts predate the platform; agent-5 D11) and `PRODUCT-SCOPE-AND-LIFECYCLE-2026-11-28.md` line 74 (still mentions `python -m main`; it is a dated ruling record).

## 6. Not done, and why

- **agent-5 D2 "regenerate mirrors"**: the mirrors already matched the runbook in this tree (B6 text present); only the header and ExecStart needed changing. Done as part of AUD-1211-020.
- **D3 (runbook stage for the platform daemon, requirements install, compose path)** and **D4 (MemoryMax/CPUQuota/TasksMax on jarvis-platform.service)**: need an owner/Council decision (G5 hold) and a VM check; not in the prompt's scope. The runbook note records the gaps.
- **D5 provisioning**: the two BIN variables are now documented as required, but NOT added to the runbook Stage 5 env block or any unit. The right values and ownership rules for a real host need a reviewed decision; adding untested values to a root-owned env template would be a guess.
- **D6 full env list**: the kernel and main platform variables are listed; capability switches (`JARVIS_HA_URL`, `JARVIS_SECURITY_AUTHORIZED`, `JARVIS_SYNC_*`, `JARVIS_OPS_*`, `JARVIS_F108_*`, PG/REDIS/MINIO) are not.
- **D8 register statuses**: not changed, by instruction (section 5).
- **D9 (fresh sim LAST-RUN-REPORT), D11 (NOT_DONE_YET re-reconciliation), D12 (`core.bootstrap` CLI rejects unknown subcommands), D13 (pin requirements), D14 (enforcement labels in BUILD-NOTES / VERIFY-FIXES)**: not in the prompt's list. D12 touches a protected file and D13 is WP-00b/install territory.
- **Roadmap line "runbook describes apps/ and deploy/"**: the runbook now names `jarvis_platform` and `deploy/systemd/jarvis-platform.service` in Stage 9 only. A wider runbook edit is a governance change.
- **Desktop/phone apps** do not yet show the new `durable: false` warning (apps are on the Decision 42 freeze list); they still work, since `halted` is unchanged.

## 7. Risks and things a reviewer should look at

1. **Runbook entry-point change is a governance edit.** The old runbook text said not to substitute another module "without a separately reviewed decision". This branch does it under Decision 39 / WP-00c ("remove or fix `jarvis.service`") and the prompt; the second-person check is pending. If the owner prefers, the alternative is to delete the Stage 9 unit and point the runbook at `jarvis-platform.service`.
2. **Restart loop on refusal.** The runbook unit has `Restart=on-failure`, `RestartSec=10` and no `RestartPreventExitStatus` for 2/3, so a refused or halted daemon would be retried every 10 s (each retry writes a `daemon.refused` audit row). I did not add the key because runbook Stage 13 text relies on the current restart behaviour of the HALT refusal. Disclosed in the runbook note. The platform unit already has the key.
3. **AUD-1211-017 runs preflight on the halted path too.** It is read-only (`Runtime.preflight`), but it is one more call at a refused start, and a blocker list now appears where `[]` was. One existing test style could be affected elsewhere: anything asserting `preflight_blockers == []` after a halted start (none found in api/daemon/sim tests).
4. **`durable: false` covers two kernel codes.** `HALT_PERSIST_DEGRADED` (one of two sinks confirmed) is also reported `durable: false`, with `restart_refusal_confirmed: true`. That is the conservative reading.
5. **Waiver detection covers `_preflight` only.** A test that monkeypatches `core.bootstrap.Runtime.preflight` or `rt.preflight` directly still gets "strict preflight passed" in its (test-only) audit log. That cannot be detected from inside the daemon without changing the kernel.
6. **CLAUDE.md is long-lived guidance.** The new text makes dated claims ("not yet enabled", "set nowhere") that go stale once WP-01 provisions a host. They are marked with dates.
7. **Shared hot file.** `api/server.py` edits are confined to the halt/autonomy routes (owned by WP-00c per the brief); WP-02's task routes should merge cleanly. `daemon/daemon.py` `_check_start` changed; WP-05/06 do not own it but may touch nearby code.
8. **Line endings.** Docs and mirrors were edited byte-exactly, keeping each file's CRLF/LF. The four new test files were written with LF (git will normalise per repo settings).
