# SPOTCHECK: Phase 2 fix round (M0+M1), independent read-only check

- Checked by: Claude (Opus) spot-checker, 2026-12-10. Read-only: no edits, commits or checkouts. I did not touch `integ`.
- Method: I read REVIEW-<wp>.md, FIX-<wp>.md and the fix commit (`git diff HEAD~1 HEAD`; for wp00c, `HEAD~2..HEAD`). Then I read the code behind the priority items and ran one to three targeted test files per branch (`--basetemp D:\jarvis-work\m1\pt\spot\<wp>`, TMP/TEMP set to the same dir).
- Legend:
  - **FIXED (code)**: I read the fix in code.
  - **FIXED (claim+tests)**: the FIX file's claim and the passing tests support it, but I did not read every line.
  - **DEFERRED-OK**: deferred, with a valid reason.
  - **NOT-FIXED**.
- Line numbers are in the branch worktree, under `01-CORE-ENGINE/`.

## Test runs (this spot-check, Windows)

| Branch | Files | Result |
|---|---|---|
| wp09 | tests/platform/tools1/test_sandbox_test_run_m1.py | 165 passed, 1 skipped (the requires_docker e2e test; unknown-mark warning) |
| wp02 | tests/platform/daemon/test_task_intake_wp02.py, tests/platform/api/test_api_tasks_wp02.py | 83 passed |
| wp00c | tests/platform/api/test_api_halt_autonomy_aud1211.py, tests/test_deploy_runbook_sync.py | 40 passed |
| wp0708 | tests/platform/report (63 tests) | 63 passed |
| wp06 | tests/platform/budget | 48 passed |
| wp04 | tests/test_sandbox_runner.py | 117 passed |
| wp05 | tests/platform/daemon/test_halt_watcher_wp05.py | 38 passed, 5 skipped (POSIX-only) |
| wp03 | tests/platform/workspace/test_repo_isolation_wp03.py | 25 passed |
| wp00b | tests/test_dev_requirements_parity.py | 5 passed |
| wp00a | none run (the sim test runs about 60 s or more); I checked the excuse rule in code | n/a |

No failures. Nothing on Linux, nothing against a real container engine, and nothing under systemd.

---

## wp00a (fix/p4-containment4-linux, 4df8364)

| Finding | Verdict | Evidence |
|---|---|---|
| 1 SHOULD-FIX: Linux acceptance is green partly through skips | DEFERRED-OK | The venv clone runner is Phase 4 by instruction. The 14 isolated-pytest tests stay "unproven on Linux"; the FIX file says so honestly. |
| 2 SHOULD-FIX: sim excuses any F17/F19/F25 failure | FIXED (code) | `tests/platform/sim/test_sim_runall_p7.py:27` `PYTEST_MISSING`, `:57-58` `excused()` = `not isolated_pytest_ok and pytest_missing_only(r)`, `:102` requires zero unexcused failures (it was `fail <= 3`). Negative cases at `:138-183`. |

## wp00b (m0/test-parity, c89743b)

| Finding | Verdict | Evidence |
|---|---|---|
| 1 SHOULD-FIX: f108_clock latch race | DEFERRED-OK | Protected kernel file; the instruction was to register it, not fix it. Fail-closed (availability only), with no production multi-thread caller. **Needs registering as a finding plus an owner decision.** |
| 2 SHOULD-FIX: pytest pin differs from CI | FIXED (claim+tests), partly | The pin text is now 9.2.0, and `tests/test_dev_requirements_parity.py` passes (5). **Still pending:** re-freeze of the iniconfig/packaging/pluggy/Pygments pins against 9.2.0, `--require-hashes`, and CI switching to `-r requirements-dev.txt`. All need a network host. |

## wp00c (m0/docs-quickwins, f6092f1 + 875b14b)

| Finding | Verdict | Evidence |
|---|---|---|
| 2 SHOULD-FIX: /api/halt claims a halt on an unknown error plus an unreadable status | FIXED (code) | `jarvis_platform/api/server.py:377` uses `_halt_confirmed()` (`:421-427`, True only when `status().halted is True`, False on an exception) and answers 500 "halt FAILED". `_halted()` (`:414-419`) stays fail-closed for gating. A TripPersistenceError is still reported as a halt; that is correct, because trip() latches first. |
| 1a-1c, 1f: unit of record (Decision 44) | FIXED (code) | `deploy/systemd/jarvis-platform.service` names itself the unit of record. It carries MemoryMax=4G, CPUQuota=200%, TasksMax=256 and RestartPreventExitStatus=2 3 64 78. The legacy `01-CORE-ENGINE/deploy/systemd/jarvis.service` is deleted. The byte-exact runbook test passes. |
| 1d: 2 3 vs 2 3 64 78 | FIXED (as instructed) | Kept 64/78 and explained why in the unit comment. |
| 1e: does RestartPreventExitStatus cover the ExecStartPre exit 3? | DEFERRED-OK | Labelled UNVERIFIED in the unit, runbook and README; needs a Gate-B VM check. Correct: systemd's behaviour for a failing ExecStartPre is not settled by the docs. |
| 3: restart-loop reasoning | FIXED | Overtaken by 1d. |
| Commit slip | Note | The jarvis.service deletion landed in f6092f1, so f6092f1 alone fails the runbook sync test. Merge both commits together, never cherry-pick one. |

**New finding from WP-00c: PERMANENT_DENY lacks jarvis-platform. CONFIRMED.**
- `core/recovery_authorization.py:65-71` lists only `jarvis` and `jarvis-daemon` as self-names. `_authorize` (`:164`) compares exactly, after lowercasing, stripping `.service` and cutting at `@`/`:`.
- I ran it with `pre_authorized={jarvis-platform.service, jarvis.service, jarvis-interlock.service}`:

| Service | Verdict |
|---|---|
| `jarvis-platform.service` | **AUTO_APPROVED** |
| `jarvis-interlock.service` | **AUTO_APPROVED** |
| `jarvis.service` | FORBIDDEN |
| `jarvis-platform@x` | REQUIRES_APPROVAL (not FORBIDDEN) |

- Other self-units that exist in the tree and are also not denied: `jarvis-platform-compose`, `jarvis-reconciliation-sweep`, `jarvis-halt-alert@`.
- Exploiting it needs root to list the unit in `JARVIS_AUTORECOVER_SERVICES`, so this is defence-in-depth, not a live bypass. But it breaks the stated "JARVIS cannot add itself to the recovery list / recovering itself is a loop" invariant for the Decision 44 unit of record.
- **Recommendation:** a protected-file change with an owner decision. Deny by prefix, e.g. `base == "jarvis" or base.startswith("jarvis-")`, rather than adding names one by one. Add the regression cases above to `tests/test_review_regressions.py::test_service_units_cannot_escape_permanent_denial`.

## wp02 (m1/task-intake, a63921d)

| Finding | Verdict | Evidence |
|---|---|---|
| F1: audit None lets the write through, for submit AND cancel | FIXED (code) | `jarvis_platform/daemon/intake.py:135-136`: `audit_task` returns None for `audit is None` (and `:142-143` on a raise). `submit_task` `:153-154` raises AuditUnavailable before `enqueue`. `cancel_task` `:175-177` returns ("audit", ...) before `queue.cancel`. In `api/server.py`, submit gives 503 at `:553-554` and cancel gives 503 at `:568` (`"audit": 503`). The CLI exits 1 (`intake.py:365-366`). Tests `test_a_runtime_with_no_audit_log_gets_503_and_nothing_changes` and `test_a_missing_audit_log_is_audit_unavailable_not_success` pass. |
| F2: any directory accepted as repo | DEFERRED-OK (Phase 4) | Same gap as WP-03 F2. It must be closed before real-repo activation (see the BLOCKING list). |
| F3: CLI halt check reads only the HALT file and fails open | FIXED (claim+tests) | `halt_state()` builds a `core.safety.KillSwitch`; any exception counts as halted. Six F3 tests pass. |
| F4: restart test never restarts a daemon | FIXED (claim+tests) | Two daemons on q1/q2. |

## wp03 (m1/repo-isolation, 3034a25)

| Finding | Verdict | Evidence |
|---|---|---|
| 1: AC3 not the real AUD-1211-005 setup | FIXED (claim+tests) | New test with JARVIS_WORKSPACE = the user repo, plus a control that moves master. 25 passed. |
| 2: no approved-repo registry or deny list | DEFERRED-OK (Phase 4) | See the BLOCKING list (before real-repo activation). |
| 3: tier-3 git push moves the user's branches | FIXED (claim+tests) | `TASK_GIT_VERBS` = status/log/diff/add/commit inside a task; push refused at every tier. |
| 4: fingerprint gaps | FIXED (claim+tests) | Now covers config, config.worktree, info/, untracked and ignored content, and the hooks path via `--git-path hooks`. Bounded: past the cap, files are compared by size+mtime and `not_fully_hashed` is set. |
| 5: task scope not propagated to threads | FIXED for coordination; residual disclosed | Other threads still fall back to the global workspace silently. Same class as the WP-09 per-context binding; see recommendations. |
| 6: `.git` redirect guard | FIXED (claim+tests) | `check_task_git` runs before each terminal git call, and `.git` path components are refused. |

## wp04 (m1/sandbox-runner, 100e11f)

| Finding | Verdict | Evidence |
|---|---|---|
| F1: no silent host fallback | FIXED (code) | `jarvis_platform/sandbox/routing.py:158-162`: a registered workspace with `get_runner() is None` gives `_refused(...)` with sandboxed=False and sandbox_refused=True, never None. With `require_sandbox=True`, a non-sandbox call is refused (`:150-156`; `_common.py:276,289`). An unregistered path with require=False still takes the old labelled best-effort host path, which is in scope. |
| F2: code_run run dir outside the worktree | FIXED (claim+tests) | `run_dir(near=)` under `<worktree>/.jarvis_runs`. |
| F3: `.git` read-only | FIXED (code, container side) | `sandbox/docker.py:221-237` `_git_mount` adds a `readonly` bind of `<workdir>/.git` over `/work/.git`, added after the rw mount (`:296-297`). A symlink, junction or special `.git` is refused. Host-side git hardening is WP-03 / Phase 4. **Not validated on a real engine.** |
| F4: rootful = ADVISORY | FIXED (function + docs); preflight wiring DEFERRED | `sandbox/__init__.py:163-208`: docker group, rootful or unverifiable engine gives ADVISORY/UNVERIFIED with `downgrades=[kill_switch_os_enforced, scope_guard_os_enforced]`. Not yet called from `core/bootstrap.py` preflight, so the ENFORCED labels are not yet downgraded. Must land before deployment. Minor: `docker_group=None` (unknown) with no engine gives NO_ENGINE, not advisory. |
| F5-F8 | FIXED (claim+tests) | F5 checks statvfs ST_RDONLY plus mountinfo; F6 adds `_cleanup_by_name` (`:389-414`); F7 adds log-opt caps; F8 adds the 512m runner. All 26 requires_docker tests skip here. |

## wp05 (m1/halt-watcher, 7576e5e)

| Finding | Verdict | Evidence |
|---|---|---|
| F-1: controller-death interlock test | FIXED on Windows; POSIX written, not run | `test_controller_death_windows_daemon_killed_mid_task[no-trip\|tripped]` passed here. The POSIX variant and `reap_leftovers` ledger are skipped. Disclosed limit: controller death does not itself trip a halt (cp0708 territory). |
| F-6: refuse when the job assignment fails | FIXED (code) | `daemon/procs.py:176-187` `_attach` raises ProcessTrackingUnavailable (the `loose` bucket is gone). `track()` `:100-110` returns False. `tools/containment.py:328-339` (Windows): the child is killed while still suspended, then ContainmentUnavailable. `:345-351` does the same on POSIX. |
| F-2, F-3, F-4, F-5, F-7 | FIXED (claim+tests) | F-2: `run_once()`. F-3: watcher in `run_from_env`. F-4: `start_new_session=True` (`containment.py:308-309`). F-5: ToolError wrap. F-7: watcher start failure refuses the daemon, and a dead watcher is audited and restarted. |

## wp06 (m1/budget-guard, 28f593b)

| Finding | Verdict | Evidence |
|---|---|---|
| 1: watchdog hit during the final step leaves DONE | FIXED (code) | `mission/engine.py:283` runs `self._budget_check(mid, "final")` before `_finish(DONE)`. `budget/hook.py:122-140`: after the loop, stop the clock, re-read the record, and change DONE to FAILED with `BUDGET_EXCEEDED:<limit> (hit during the final step...)`. Tests pass. |
| 2: guard error leaves the mission RUNNING | FIXED (code) | `hook.py:90-93` turns a guard error into BudgetGuardError. `:185-195` ends the mission FAILED (fail closed). |
| 3: unmetered callers | FIXED for vision and ProviderRoleLLM; 2 named gaps | The sim adapter (fake LLM) and `executive/agent.py` (no production wiring) remain, and both are disclosed. |
| 4, 5 | DEFERRED-OK (Phase 4) | Context wiring and the run()/_run() merge with WP-03. |
| 6: reason rewrite bypasses the ledger | FIXED (claim+tests) | `{mid}:budget` ledger record and the `read_budget_record` read-only API. |
| 9 NIT: defaults | FIXED: retries 3 to 2, steps 25 to 50 | `budget/guard.py:82` `_DEFAULTS`; maxima `:83` steps 200, retries 10. |

**Is 50 steps sensible, given plan_safety caps a plan at 25?**
- Yes; keep 50.
- The step budget is charged at every loop step (`engine.py:286`), including SKIPPED re-runs of already-completed steps, across re-plans.
- With `max_retries=2`, the structural ceiling is 3 plans x 25 = 75 step checks. 50 allows one full plan plus one full re-plan, and bites only on a second full-size re-plan. That is a useful runaway limit, below the structural maximum, so it is not dead config. 25 would bite on the first full re-plan, which is too tight.
- Two follow-ups for the lead:
  - (a) Correct RESULT-wp06.md, which still shows 25 and 3.
  - (b) Decide whether SKIPPED steps should count. They cost nothing, and counting them makes a long plan that fails late burn the budget twice. If not, charge only DISPATCHED/FAILED steps. If yes, document it in the guard docstring.
- Also keep `max_retries` (engine) and the budget `retries` default equal by test, so the retry limit cannot drift back into never firing.

## wp0708 (m1/evidence-report, f4847ed)

| Finding | Verdict | Evidence |
|---|---|---|
| F1 BLOCKING: unredacted error text in the report | FIXED (code) | `report/morning.py:92-100` `_clean()` pattern-redacts before any cut. `code()` `:103` and `prose()` `:110` both use it. `_excerpt` `:118` redacts. `_command_text` `:333` uses `redact_argv`. I walked every emit site in `render_records`/sections (`:474-806`): goal, queue fields, mission/step reason, objection evidence, budget usage values, diff fields and RECORD INCONSISTENCY text all go through `code()`/`prose()`/`_excerpt`. Values printed raw: status enums, int seq/idx/returncode, `chain['status']`, audit `phase`/`decision`, and the internal `why` strings (fixed text plus an exception class name only, `:225-279`). None of these carries tool or model text. Write-time redaction was also added in `tools/outcome.py`, `engine._move/_finish` and `ObjectionHook.record`. |
| F2-F7 | FIXED (claim+tests) | F2 compares the whole report except the footer clock (`:846`). F3 adds `redact_argv`. F4 stops diff capture after a halt. F5 pairs the k-th row with the k-th OUTCOME. F6 opens a read-only audit view. F7 adds BudgetGuard usage. 63 report tests pass. |
| F8 | DEFERRED-OK (Phase 4) | `context["task"]` wiring. |
| Residual | Note | WP-06's `_stop` rewrites the reason through `store.update`, which skips write-time redaction; render-time redaction still covers it. BudgetGuard is opened read-write by the report; WP-06's new `read_budget_record` (mode=ro) should replace that at integration. |

## wp09 (m1/sandboxed-tests, 1f14d29)

| Finding | Verdict | Evidence |
|---|---|---|
| 1 BLOCKING: unbound run falls back to the workspace root | FIXED (code) | `jarvis_platform/tools/sandbox_test.py:98-104` `_binding()` raises ToolError "no task worktree is bound". It is called at `:187`, before the runner lookup. `_common.workspace` is no longer imported (`:37`). The mount is always `binding.workdir` (`:195`, `:206`). Test (a) now asserts the bound worktree. |
| 2: global mutable binding | FIXED (code) | ContextVar `_BOUND` (`:63-64`). `bound_task` context manager (`:67-95`): absolute path, a task_id matching WP-04's regex, no nesting, always reset in `finally`, and `active=False` defeats copied contexts. |
| 3: model-chosen subdirectory | FIXED (code) | `workspace` is no longer accepted (`_ALLOWED_PARAMS`, `:43`). Optional relative `cwd` (`:134-152`) is passed as the runner's `cwd=`; the mount does not change. WP-04 `_container_cwd` (`docker.py:239-248`) resolves it relative to the workdir, so the two are compatible. |
| 4: runner exception retriable | FIXED (code) | `:208-218`: SandboxRefused/SandboxUnavailable (by MRO name) raise ToolError. Any other exception returns `final: True`. |
| Timeout alignment | OK | WP-09 MAX_TIMEOUT 3600 = WP-04 DEFAULT_MAX_TIMEOUT_S 3600. |

---

## Still BLOCKING (before the stated milestone; nothing blocks the merge into integ)

None of the fixed branches has an unfixed BLOCKING finding. Both original BLOCKINGs (WP-09 #1, WP-07/08 F1) are fixed in code. These remain gating items:

1. **Before real-repo daemon activation:** the approved-repo registry or deny list (WP-02 F2 = WP-03 F2). Today any existing directory, including JARVIS_APP, JARVIS_DATA or `/`, is accepted as a task repo. Against "absence is not consent".
2. **Before deployment:** call `sandbox.engine_enforcement_report()` from bootstrap preflight and downgrade the two ENFORCED labels when the engine is rootful or in the docker group (WP-04 F4 wiring).
3. **Before turning sandbox routing on:** the Phase 4 wiring that makes the fixes live:
   - `routing.register_task_workspace` / `active_task` (WP-04);
   - `sandbox_test.bound_task` (WP-09);
   - `procs.register(task_id, container_task=True)` (WP-05);
   - `context["task"]` passed by the daemon (WP-06/07/08).

   Until then WP-09 refuses every run, which is the correct fail-closed state, and AC5/AC7 do not hold end to end.
4. **Owner decision (protected kernel file):** PERMANENT_DENY self-unit gap (confirmed above).
5. **Owner decision / finding registration:** the f108_clock latch race (WP-00b #1).

## Recommendations

1. **PERMANENT_DENY:** prefix rule for `jarvis` / `jarvis-*` (covers platform, compose, interlock, sweep, halt-alert, @instances), plus regression cases. Decision record required.
2. **WP-06 steps:** keep 50. Decide whether SKIPPED steps are charged. Pin `budget retries == engine max_retries` by test. Fix RESULT-wp06.md.
3. **New integration risk (not raised by any reviewer):** the Decision 44 unit sets `NoNewPrivileges=true`, `RestrictNamespaces=true`, `ProtectHome=true` and `PrivateDevices=true`.
   - Rootless Podman/Docker (WP-04's documented default) needs user-namespace creation and setuid `newuidmap`/`newgidmap`, and usually `$HOME/.local/share/containers`. Under this unit, a rootless engine started by the daemon will very likely fail, leaving only the rootful socket (ADVISORY) or no sandbox at all.
   - Validate this on the Gate-B VM together with 1e, and decide the unit or engine layout. One option is a separate rootless engine service with only its socket exposed.
4. **WP-03/WP-09 thread scope:** both bindings are per-context. Any tool reached from a thread not started via `copy_context()` falls back: WP-03 to the global workspace silently, WP-09 by refusing. Make the WP-03 fallback refuse while any task is active in the daemon (API threads can be exempted explicitly). Do not leave it silent.
5. **Merge order hint:** wp00c's two commits go together. WP-06 and WP-03 both rewrite `engine.run()`/`_run()`; use WP-06 review F5's resolution, with the budget hook outermost and `"final"` inside `task_scope`. WP-05 also edits `__main__.py` `once` and `api/server.py`, so expect conflicts with WP-02 and WP-00c.
6. **WP-0708:** switch the report's usage read to WP-06 `read_budget_record` (mode=ro) at integration, so the report never opens the budget DB read-write.
7. **Linux and real engine:** the WP-04 26 requires_docker tests, the WP-05 POSIX controller-death test, the WP-09 e2e test and the WP-00a clone runner are all unrun. They are the acceptance evidence for AC2/AC4/AC6, so do not record those ACs as met before they run.
