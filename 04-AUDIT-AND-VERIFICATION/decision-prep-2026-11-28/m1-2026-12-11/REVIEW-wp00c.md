# REVIEW WP-00c (branch m0/docs-quickwins, worktree D:\jarvis-work\m1\wp00c)

Reviewer: Claude (Opus 5.5), read-only, 2026-12-10. Diff base `integrate/m1-base-1210`; commits
`7c5bdad`, `1c510c6`, `1c2d2eb` (20 files, +1036/-71).

## Verdict: PASS-WITH-FIXES

The code changes are correct, small and fail-closed. No gate is weakened, no bypass flag or
production waiver path is added. The doc/deploy part is accurate against the tree, but it is now
partly overtaken by owner Decision 44 (root `deploy/systemd/jarvis-platform.service` is the unit of
record, `RestartPreventExitStatus=2 3`); finding 1 lists what still has to change. No finding is a
safety defect in the code.

## Focus answers

- **/api/halt** (`jarvis_platform/api/server.py` `_halt_post`): verified against `core/safety.py:423-444`.
  `trip()` calls `self._latch()` before any sink write and raises `TripPersistenceError` with the
  latch still set, so `TripPersistenceError` -> 200 `halted:true, durable:false` is honest. A full
  trip -> 200 `durable:true`. No code path builds `halted:false`; the route has no un-halt. The
  latch is never cleared. A non-kernel exception with the switch not reading halted -> 500 "halt
  FAILED" with no `halted` key. Auth is still required (`_dispatch` checks the token first).
  One weak spot: finding 2.
- **/api/autonomy 503**: `_dial()` raises on a missing/None dial; GET and POST catch it and any
  dial exception as 503. 400 (bad level) is checked first and 403 (raise, `AutonomyViolation`) is
  kept. Nothing is changed on the 503 path. Correct.
- **Status blockers** (`daemon.py` `_collect_blockers`): the halted path still latches, audits the
  refusal "kill switch is halted" and raises `DaemonHaltedAtStart` (exit 3); it only adds a
  read-only `Runtime.preflight()` call (checked `core/bootstrap.py:283+`: reads status, binding,
  enforcement reports, verify_chain, `os.access`; no writes). A raising preflight or a malformed
  report becomes a blocker (fail closed). Correct.
- **core/plan_safety.py**: 6 added lines (one import, one loop) after the step-count budget check;
  rejects any non-`Mapping` step with `PlanRejected`. Minimal, commit cites Decision 39 and the
  second-person check pending. Valid plans unaffected (caller suites green, below).
- **Waiver audit row** (`_preflight_note`): text-only change to the `started` / `api_authorized`
  rows; `_preflight is None` (production) still writes "strict preflight passed". Grep of
  `jarvis_platform/` (non-test) shows the only setters are the `JarvisDaemon(preflight=)`
  constructor argument and `sim/harness.py`; `build_daemon()` and `__main__` pass none. No CLI
  flag, env var or new argument. No production bypass added.

## Findings

1. **SHOULD-FIX: unit of record after Decision 44.** `HARDWARE_RUNBOOK.md:891-896`,
   `deploy/systemd/README.md:7-13`, `CLAUDE.md` (Status, "which is the unit of record is an open
   decision") and `README.md` ("the runbook's `jarvis.service` runs it") all say the unit of
   record is undecided or is `jarvis.service`. Decision 44 settles it. Still to change (a
   governance edit to the runbook; the second-person check is still needed):
   a. Runbook Stage 9: install `jarvis-platform.service` (put its text in a DEPLOY-SYNC block,
      or point at the root file and say how it reaches the host: root `deploy/` is NOT in the
      `/srv/jarvis/app` tree that Stage 3 copies). Retire or rename the `jarvis.service` block
      and its mirror `01-CORE-ENGINE/deploy/systemd/jarvis.service`; update `MIRRORS` in
      `tests/test_deploy_runbook_sync.py`.
   b. Every other `jarvis.service` reference in the runbook: lines 109, 878, 953, 960, 1020,
      1026, 1186, 1332, 1347-1348, 1596-1628 (Stage 13 test 1), 1652 (test 9), plus the Stage 12
      `90-backup-inhibit.conf` drop-in path for the daemon.
   c. The platform unit lacks `MemoryMax=4G`, `CPUQuota=200%`, `TasksMax=256`, which the runbook
      unit has (agent-5 D4). Switching units without adding them is a confinement regression.
   d. `RestartPreventExitStatus`: the platform unit has `2 3 64 78`; Decision 44 says `2 3`.
      Either confirm the superset with the owner or record that 64/78 are kept on purpose.
   e. Likely gap, check on the Gate B VM: as far as I know systemd tests `RestartPreventExitStatus`
      against the MAIN process exit status only. The HALT refusal is an `ExecStartPre` exit 3, so
      with `Restart=on-failure` it may still be retried every `RestartSec`. The daemon's own exit
      3 (kernel halted) would be stopped. Stage 13 test 1 only records `NRestarts`, so it stays
      valid either way.
   f. Replace `test_runbook_unit_matches_the_platform_unit_entry_point` (it compares selected
      keys of two units and skips if the root file is missing) with a byte-exact runbook-block vs
      root-unit check that does not skip.
   g. Smaller differences to settle when merging: `RestartSec` 10 vs 5; `Wants=network-online.target`;
      the platform unit's extra keys (`RestrictNamespaces`, `PrivateDevices`,
      `SystemCallArchitectures`, `RestrictAddressFamilies`) are fine to keep.

2. **SHOULD-FIX: an unknown trip failure plus an unreadable status is reported as a halt.**
   `server.py` `_halt_post`: for a non-`TripPersistenceError` exception it calls `self._halted()`,
   which returns True when `status()` raises (`server.py:407-411`, fail-closed for gating). The
   route then answers 200 `halted:true, durable:false`, which tells the operator the halt worked
   when nothing confirms it. Fix: in this route use a strict read (status exception -> the 500
   "halt FAILED" answer), keep `_halted()` fail-closed for the gating callers. Add a test for
   `FakeSwitch(raises=OSError, latch_first=False, status_raises=True)` -> 500. Not reachable with
   the real kernel today (it latches first and its `status()` is fail-closed itself), so not
   blocking.

3. **SHOULD-FIX: builder's reason for leaving the restart loop is weak.** RESULT section 7.2 says
   Stage 13 relies on the current restart behaviour. Test 1 (runbook 1580-1640) only stops the
   unit and records `NRestarts`; it does not need retries. With Decision 44 the key should be
   present anyway (finding 1d/1e).

4. **NIT: stale "open decision" text spreads into four files** (runbook note, root systemd
   README, CLAUDE.md, README). Fixing finding 1 should fix them in one pass.

5. **NIT: dated audit claim in a shipped env example.** `deploy/env/jarvis-platform.env.example`
   cites "the 2026-12-11 audit run (M12-R5b)" and its tier-3 outcome. The behaviour description
   (fixed plan of the first three tools in sorted order, `planner/providers.py:101-116`) is right;
   drop the run citation or move it to BUILD-NOTES, since it goes stale when the tool set changes.

6. **NIT: the halt audit row is a lone AUTHORIZATION row with decision `info`.** `record_authorization`
   does not validate the decision, so it works; it does not create an INTENT, so no UNKNOWN status.
   Consider decision `allow` or `deny` used elsewhere, or a dedicated event, for audit readers.

7. **NIT: waiver detection only covers `_preflight`** (builder's risk 7.5). Patching
   `rt.preflight` in a test still writes "strict preflight passed". Test-only logs; acceptable, keep
   it disclosed.

## Doc accuracy (CLAUDE.md / README vs code) — spot-checked, all correct

Exit codes 0/1/2/3/64/78 and `allowed = {"daemon": {"--api"}, "status", "once", "api"}`
(`__main__.py:164,200`); `api_token` in `JARVIS_DATA`; `JARVIS_API_PORT`, `JARVIS_API_BIND_LAN`
refused, approval socket names, `JARVIS_OBJECTION_LOG`, Ollama variables (grep); Stage 5
`JARVIS_SAFETY_DB=/srv/jarvis/safety/...` and `JARVIS_PLANNER_PROVIDER=fake` (runbook 438, 448);
18 runbook sections (0-15 + 5b + 9b); `deploy/{check,compose,env,installer,systemd,wsl}`,
`02-DOCUMENTATION/06-volume-i-specs`, `CONTRIBUTING.md`, `.github/workflows/hermetic-tests.yml`
(PRs + pushes to master) exist; trip contract text matches `core/safety.py:423-444`. Only the
unit-of-record statements are stale (finding 1). Note CI installs only
`capabilities/requirements.txt`, consistent with "some platform tests need
`jarvis_platform/requirements.txt`".

## Test runs (worktree `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\rev-wp00c`)

1. `python -m pytest -q -p no:cacheprovider --basetemp ...\a tests/test_deploy_runbook_sync.py tests/test_plan_safety_non_dict_steps.py tests/test_patch.py` -> **145 passed**.
2. `... --basetemp ...\b tests/platform/api tests/platform/daemon tests/platform/deploy -rs` -> **230 passed, 1 skipped** (`test_wsl_deploy_w8_w9.py:236`, WSL bash on Windows; pre-existing, reason given).
3. `... --basetemp ...\c tests/platform/sim` -> **48 passed**.
4. `... --basetemp ...\e tests/test_mission_runner.py tests/test_coordinator.py tests/test_continuous_cycle.py` (plan_safety callers) -> **260 passed**.

New tests have real assertions (status codes, body keys, `halted` never False, audit row text,
snapshot contents, contract match); the one skip has a reason. No existing test was weakened; the
sync-test header change tracks the mirror header change.

## Integration notes for the lead

- Hot files: `api/server.py` (halt/autonomy routes only, plus `_audit_api`, `_dial`; WP-02 task
  routes should merge cleanly), `daemon/daemon.py` `_check_start` (now calls `_collect_blockers`;
  anyone touching start/refusal must keep the halted-path order: latch, audit, blockers, snapshot,
  raise), `sim/harness.py` (the `_waiver` wrapper), `CLAUDE.md`/`README.md` (any other WP editing
  these will conflict textually).
- `apps/contract/api-contract.json` now requires `durable` on halt 200; apps (Decision 42 freeze)
  ignore it but still work.
- `core/plan_safety.py` is protected: the second-person check (Javed) is pending per the commit.
- Decision 44 follow-up (finding 1) is a separate runbook governance edit, best done as one
  change with the mirror/test update; it collides with this branch's Stage 9 note, so land this
  branch first or fold the two.
- Pre-existing pytest quirk the builder found (b6_binding fixture lost when platform paths are
  split) is real per the brief; worth recording.
