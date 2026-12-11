# Agent 1: Safety kernel audit (master aec1c87)

Scope: `01-CORE-ENGINE/{core,security,infrastructure,tools,configs}`. This is a read-only static inspection. All evidence is E1 (inspected). I ran no tests and executed no code. All paths below are relative to `C:\Users\DELL\Downloads\jarvis-h0\01-CORE-ENGINE\`.

## Summary

- **The five gates are real code with tests (L-c).** Each one is fail-closed in its own read path. "OS-enforced" depends on root-owned files on a Linux host. Every gate is ADVISORY on Windows, and the gates report that honestly.
- **There is no daemon or long-running entry point in the kernel.** The process-style entry points are:
  - `core/bootstrap.py` (preflight/status)
  - `core/route_entrypoint.py` (one step per process)
  - `core/f108_launcher.py serve` (polling loop, POSIX only, "proposed")
  - `core/reconciliation_sweep.py`
  - `core/coordinator.py release`
  - `tools/interpreter_trace.py`

  `core/continuous_cycle.run_continuous_cycle()` is a library function. Nothing in the kernel calls it outside tests.
- **The production path cannot finish a step successfully on master (CONFIRMED by inspection):**
  1. **Preflight `go=True` looks impossible to reach.** `data_writable` and `scope_guard_os_enforced` contradict each other (D1). Tests reach `go=True` only by monkeypatching both enforcement reports.
  2. **Every route step ends UNCERTAIN.** `route_entrypoint.main()` now always goes through the F-108 launcher. The launcher's containment verifier is hard-coded to `lambda _: False`, so every dispatched step ends `uncertain` (exit 9) even though it did run (D2).
  3. **On Windows nothing can dispatch.** `ExecutableBinding` refuses every non-POSIX executable, and the launcher refuses `os.name == "nt"` (D3).
- **The A0–A5 pipeline is reachable from tests only.**
  - `core/executor.py` (A3) has zero non-test callers and can do exactly one hard-coded sandbox write.
  - `configs/objectives.json` holds placeholder objectives (`objective_a/b/c`).
  - I found no TODO, FIXME or NotImplementedError markers in the kernel.
- **Night-Shift building blocks:**
  - Absent: BudgetGuard (no token or cost accounting anywhere), repo isolation (no git worktree or copy), container sandbox, KillSwitch-to-child-process propagation, Morning Report generator.
  - Partial (useful fragments exist): per-dispatch timeouts, output caps, plan caps, recovery retry and blast-radius limits, POSIX process-group kill in the F-108 launcher, hash-chained audit with `reconstruct()`.
- **Reuse outlook:**
  - REUSE AS-IS: KillSwitch, AutonomyDial, AuditLog, path_containment, plan_safety, idempotency.
  - REUSE WITH FIXES: ScopeGuard, bootstrap/preflight, MissionRunner, CodexCliDispatcher, route_entrypoint/F-108.
  - NOT RELEVANT for the first milestone: the systemd recovery stack and most of A0–A5.

## Module inventory

Levels: L-a code exists · L-b implemented · L-c tested independently · L-d wired into a production path · L-e user-operable · L-f deployable. "Tests" is the number of `tests/*.py` files importing the module (git grep).

| Module | Purpose | Level | Evidence | Night-Shift verdict |
|---|---|---|---|---|
| core/safety.py KillSwitch | Halt file OR DB row OR process latch, all fail-closed; `trip()` only, no arm | L-d (route path, GATE 1 + recheck) | safety.py:110-159, 176-196; mission_runner.py:885, 1169; 12 tests | REUSE AS-IS for the gate check. It must be extended for child-process propagation (it is poll-only) |
| core/autonomy.py AutonomyDial | 4 levels; raise needs `operator=True`; Tier 3 never unattended; unreadable DB means OBSERVE | L-d | autonomy.py:65-70, 87-98, 102-131, 162-175; mission_runner.py:988; 13 tests | REUSE AS-IS. Note that `operator=True` is just a boolean any in-process caller can pass (autonomy.py:116). The real protection is DB ownership |
| security/scope_guard.py | L1 OS-ownership report; L2 realpath + hardlink identity check of declared paths; L3 advisory command scan | L-d (GATE 3, declared `write_paths` only) | scope_guard.py:153-249, 260-312; mission_runner.py:1022-1030; 8 tests | REUSE WITH FIXES: D1 contradiction; protected list misses gate code (D6); checks declared paths only, not real writes |
| security/path_containment.py | Shared realpath and component-aware containment | L-c | path_containment.py:63-93; 3 tests | REUSE AS-IS (good primitive for workspace containment) |
| security/exec_verify.py | fd-bound executable identity (root-owned, no group/other write) | L-d on Linux; refuses on Windows | exec_verify.py:45-52, 101-110 | REUSE WITH FIXES: Linux only. A Windows path is needed if the laptop is the target (D3) |
| security/protected_state_registry.py | Classification of protected source/runtime artifacts | L-c | protected_state_registry.py:84-212, 239-245 | REUSE WITH FIXES (D1, D6) |
| core/audit_log.py | SHA-256 chain + watermark + external checkpoint witness file; INTENT/AUTH/APPROVAL/OUTCOME; `reconstruct()` | L-d | audit_log.py:51-77, 345-454, 500-569; mission_runner.py:1379-1387, 1461, 1482; 11 tests | REUSE AS-IS as the evidence source for the Morning Report. Possible O(n) cost per append (D9) |
| core/recovery_authorization.py | WIDTH/TIME/CLASS blast radius, permanent deny list, in-memory events | L-d only for `service` steps (replaced by the persistent version in route) | recovery_authorization.py:65-71, 139-213; route_entrypoint.py:499-514; 7 tests | NOT RELEVANT to the first milestone (systemd recovery). Its sliding-window design is a template for BudgetGuard |
| infrastructure/guards.py | Recovery debounce, cooldown, rolling attempt budget, circuit breaker, SQLite lease | L-d for recovery steps | guards.py:154-299; 12 tests | NOT RELEVANT (recovery). The retry-budget and breaker pattern can be reused for BudgetGuard retries |
| infrastructure/persistent_guards.py, core/persistent_recovery_authorizer.py, core/reconciliation_sweep.py, core/recovery_executor.py | Durable recovery admission, heartbeat sweep, closed start/stop/restart via systemctl | L-d (recovery leg of route) | route_entrypoint.py:352-413; header docstrings | NOT RELEVANT (systemd recovery, Linux) |
| core/mission_runner.py | The gate chokepoint: validate_step, gates 1→1b→2→3→4→5→recheck→6→7, dispatch, outcome audit | L-d | mission_runner.py:847-1517; 14 tests | REUSE WITH FIXES: tier is self-declared for non-recovery steps (D4); no wall-clock or retry budget; no halt watch during dispatch |
| core/route_entrypoint.py | One step per process; preflight hard-stop; FixedApprover digest binding; JSON in/out | L-d, L-e via `/route` skill, but effectively blocked (D1, D2) | route_entrypoint.py:473-575, 578-660; 11 tests | REUSE WITH FIXES: it is the closest thing to an L1 entry point, but single-step and not a daemon |
| core/f108_supervision.py, f108_launcher.py, f108_worker.py, f108_output.py | Durable admission journal, separately launched worker, MAC'd result, deadline, process-group kill, 8 MiB output cap | L-c (module text says "proposed"); route is wired to it | f108_supervision.py:186-255; f108_launcher.py:120-208; f108_output.py:19-110; 2-4 tests | REUSE WITH FIXES: best existing base for L4 (deadline) and L5 (group kill). Currently unusable (D2, D3; store never initialized, D5) |
| core/codex_cli_dispatcher.py | `codex exec -s workspace-write -C workspace`, shell=False, `--` guard, timeout, 4 KiB excerpt | L-d | codex_cli_dispatcher.py:187-279; 4 tests | REUSE WITH FIXES: no grandchild kill outside F-108 (its own docstring, :45-54); Codex sandbox unverified (:29-37); Codex is barred by the current owner rule, so a provider-neutral dispatcher is needed |
| core/bootstrap.py | Runtime from env; preflight go/no-go; status CLI | L-e (`python -m core.bootstrap`) | bootstrap.py:37-160, 163-204; 9 tests | REUSE WITH FIXES (D1; `autonomy_is_observe` is reported but is not a blocker, bootstrap.py:108) |
| core/plan_safety.py | DAG acyclicity, depth 15, 25 steps, 3 high-risk; allowlisted lesson rendering | L-d (route skill + continuous_cycle) | plan_safety.py:44-127 | REUSE AS-IS (bounded plan for NS3) |
| core/idempotency.py | Intent-before-dispatch ledger, leases, resume semantics | L-d | mission_runner.py:1320-1429 | REUSE AS-IS (crash-safe step accounting) |
| core/tool_registry.py | Frozen action→tier lookup; 4 entries; unknown means None | L-d (validate_step) | tool_registry.py:1-43; mission_runner.py:493-500 | REUSE WITH FIXES: it must become the authoritative tier source (D4) |
| core/identity.py | Crockford IDs, STRICT/LEGACY/SEALED | L-d (mission_id validation) | route_entrypoint.py:494 | REUSE AS-IS |
| core/decision_ledger.py (A0), objective_selector.py (A1), a5_gate.py, planner.py (A2), coordinator.py, continuous_cycle.py, campaign_state.py, campaign_registration.py, eligibility_streak.py | Deterministic objective → plan → occupancy → walk pipeline | L-c; non-test callers are only each other; no `__main__` except `coordinator release` | git grep importers (see trace 3); continuous_cycle.py:470-511 | NOT RELEVANT for the first milestone. The planner is deterministic over an operator envelope with no LLM. continuous_cycle is a possible future loop shell, but needs pacing (D7) |
| core/executor.py (A3) | Exactly one hard-coded write `write_sandbox_file` → `payload.bin` | L-c, dead in production (no non-test caller of `execute_plan`) | executor.py:92-98, 224-275 | NOT RELEVANT |
| core/objection.py, evidence.py, event_ingress.py, event_instance.py, event_taxonomy_checker.py, observation_sources.py, resource_kind_constraint.py | Dissent log; evidence confidence; event taxonomy; observation classification | L-c; docstrings state zero production callers; evidence.py is used only by capabilities/reflection.py | objection.py:1-25; event_ingress.py:1-15; observation_sources.py:1-20 | NOT RELEVANT (Phase 2+) |
| tools/interpreter_trace.py | AST taint trace to subprocess/eval/SQL/fs | L-e CLI | interpreter_trace.py:576-616; 2 tests | REUSE AS-IS as a CI or pre-merge check on Night-Shift code |
| configs/objectives.json, operational_event_taxonomy.json | A1 authority source (placeholder data); CR-014 taxonomy, marked "not yet committed to master" in its own comment | data | objectives.json:1-8; taxonomy:2 | NOT RELEVANT; objectives are placeholders |

## Execution-path traces

### 1. `/route` → one step (the only production dispatch path)
1. `python -m core.route_entrypoint`. It reads JSON from stdin and requires `mission_id` and `step` (route_entrypoint.py:578-588).
2. `f108_supervision.supervise(payload)` (route_entrypoint.py:589-591):
   1. Builds `Runtime()` and runs `preflight()`. If `go` is false, it returns `dispatched: False` and exit 2 (f108_supervision.py:204-209, route_entrypoint.py:660).
   2. Opens `data/f108_attempts.sqlite3` with `mode=rw`, so it **cannot create the store** (f108_supervision.py:94-101). Only `initialize_store()` creates it, and that function says it is "never called by route" (:104-116). A missing store gives `uncertain` and exit 9.
   3. `admit()` writes a `requested` row plus a per-attempt HMAC key (:123-160). It then polls until the deadline, which is `30 + dispatcher timeout + 5` seconds (:202, :226-246).
3. A separately run `python -m core.f108_launcher <data>` picks up `requested` rows (f108_launcher.py:197-208):
   - On Windows it marks the row `not_dispatched` (:133-138).
   - On POSIX it runs `Popen(... core.f108_worker, start_new_session=True)` (:140-143), sets the row to `go`, and waits until the deadline. It then sends `killpg(pgid, 9)` and checks that the group is empty (:162-180).
   - Containment verifier: `contained = lambda _: False` (:183). Because of this, `reconcile_terminal()` always returns False (:88-89) and the row becomes `uncertain` (:193-194).
4. The worker (f108_worker.py:46-103) waits for `go`, sets the `JARVIS_F108_*` environment variables, then calls `route_entrypoint.run_one_step(payload)` (:71-79).
5. `run_one_step` (route_entrypoint.py:473-575):
   1. Runs preflight again.
   2. Validates the payload's executable fields.
   3. Validates the mission_id (STRICT).
   4. If the step has a `service`, swaps in `PersistentRecoveryAuthorizer`.
   5. Builds `FixedApprover`, which binds both `step_id` and the content digest.
   6. Builds `MissionRunner(rt, mission_id, CodexCliDispatcher(workdir=rt.workspace), recovery_dispatcher=RecoveryExecutor, health_check=SystemctlHealthCheck, guard_provider=PersistentRecoveryGuard)` and calls `run_step()`.
6. `MissionRunner.run_step` (mission_runner.py:847-1495) runs these checks in order:
   - `validate_step`
   - GATE 1 `kill_switch.assert_running`
   - GATE 1b `recovery.authorize` (service steps only)
   - GATE 2 `autonomy.check_execution(effective_tier)`
   - GATE 3 `scope_guard.check_path` on each declared `write_paths` entry
   - GATE 4 approver for Tier 3
   - GATE 5 recovery guard
   - a recheck of halt and autonomy (:1137-1220)
   - GATE 6 idempotency preview
   - recovery reservation
   - GATE 7 `ledger.claim`
   - audit `INTENT` and `AUTHORIZATION allow` (:1379-1387)
   - `assert_release()` fence (:1400-1402)
   - `_dispatch` (:1497-1517)
   - ledger complete/fail, then audit `OUTCOME` (:1461, :1482)
7. `CodexCliDispatcher.__call__` (codex_cli_dispatcher.py:221-279) builds the prompt from `action` and `args` only. Inside the worker it calls `f108_output.managed_run` (8 MiB cap, deadline, `proc.kill()` of the direct child only, f108_output.py:64-68).
8. Result: the worker writes the MAC'd result, but the launcher refuses terminal promotion (step 3), so supervise returns `uncertain` (exit 9). Tests assert this outcome (tests/test_spawn_boundary_integration.py:121-123).

### 2. Preflight (`python -m core.bootstrap preflight`)
`Runtime()` builds all five gates from environment variables (bootstrap.py:40-84). Construction is not side-effect free: it creates the SQLite DBs.

**Checks** (bootstrap.py:104-120):
- kill switch OS-enforced (halt dir not writable)
- scope guard OS-enforced (no protected target or its parent writable)
- audit chain intact
- autonomy is OBSERVE (reported only)
- workspace strictly nested under app
- workspace writable
- data writable
- not root
- codex and systemctl executables fd-bound (both required, even for a non-recovery step)

**Blockers**: halted, advisory KillSwitch or ScopeGuard, broken chain, root, nesting, writability, executable (bootstrap.py:121-145).

**The suite never runs preflight with live enforcement reports.** tests/test_bootstrap.py:49-77 monkeypatches both `enforcement_report`s and `os.access` to reach `go=True`.

### 3. A0–A5 reachability
- Non-test importers (from a git grep run with tests/ and campaigns/ excluded):
  - `continuous_cycle`: only a mention in core/executor.py
  - `executor`: none
  - `objection`: none
  - `observation_sources`: none
  - `resource_kind_constraint`: none
  - `f108_launcher`: none
- The planner, a5_gate, coordinator, decision_ledger, objective_selector, campaign_* and eligibility_streak are imported only by each other. There is no production root above `continuous_cycle`, and it has no `__main__`.
- `run_continuous_cycle(max_cycles=None)` loops with no sleep (continuous_cycle.py:483, 491-511). It stops only on PREFLIGHT_REFUSED, STOPPED or MALFORMED_HANDOFF (:222-226).
- Steps the coordinator creates carry no `risk_tier`, so they default to Tier 3. The driver passes `approval=None`, so every such step is DENIED (continuous_cycle.py:63-71, 435). The pipeline cannot act unattended, by design.

## Night-Shift-relevant capabilities

| Vision item | Found in kernel | Location | Status |
|---|---|---|---|
| L1 local daemon (task intake, lifecycle, state) | No daemon. Closest: route_entrypoint (one step per process, stdin JSON); f108_launcher `serve()` is an infinite poll loop (POSIX, "proposed") | route_entrypoint.py:578; f108_launcher.py:197-208 | NOT IMPLEMENTED (fragments only) |
| L2 isolated repo copy / branch | Nothing. No git, copytree, mkdtemp or worktree code in core/security/infrastructure/tools (grep). Codex `-C workspace` is a fixed directory, not a copy | codex_cli_dispatcher.py:231-237 | NOT IMPLEMENTED |
| L3 container sandbox | Nothing. No docker/podman/cgroup/namespace/seccomp/rlimit code. Codex's own `--sandbox workspace-write` is not verified (its docstring, :29-37). The F-108 launcher explicitly lacks a cgroup verifier | f108_launcher.py:181-183 | NOT IMPLEMENTED |
| L4 external BudgetGuard | No token, cost or provider-usage accounting anywhere. Partial limits that do exist:<br>• dispatcher timeout (default 600 s in route, route_entrypoint.py:334)<br>• F-108 deadline (f108_supervision.py:202)<br>• output caps 4 KiB / 8 MiB (codex_cli_dispatcher.py:121; f108_output.py:13)<br>• plan caps (plan_safety.py:44-47)<br>• runner iteration cap len+1 (mission_runner.py:733)<br>• recovery blast radius and retry budget (recovery_authorization.py:86-91; guards.py:154-162)<br>• executor byte limit (executor.py:256)<br>• `max_cycles` (continuous_cycle.py:483, None means unbounded) | see cells | NOT IMPLEMENTED (no overall wall-clock, retry, token or cost guard) |
| L5 KillSwitch including children | KillSwitch is polled only at gates (mission_runner.py:885, 1169). Nothing watches the halt file during a dispatch. Child kill exists only as POSIX `killpg` on the F-108 deadline (f108_launcher.py:155, 166, 173). There is no Windows Job Object (refused, :133-138). The non-F-108 path kills only the direct child (codex_cli_dispatcher.py:45-54) | see cells | PARTIAL (halt does not stop in-flight work or grandchildren) |
| L6 evidence-backed Morning Report | No generator. The evidence sources are:<br>• AuditLog `reconstruct()`/`reconstruct_step()`/`verify_chain()` (audit_log.py:500-579)<br>• `MissionReport.statuses()` (mission_runner.py:631-643)<br>• `StepOutcome` (result with returncode, stdout and stderr excerpts)<br>• idempotency ledger<br>No git diff capture and no test-result parsing | see cells | NOT IMPLEMENTED (good raw evidence exists) |
| G6 every consequential path through the gates | True for route → MissionRunner. Not true for capabilities/ dispatchers (outside my scope) | mission_runner.py:1497-1517 | PARTIAL |
| PO1 declarative policy file | None. Policy is spread across env vars, `FORBIDDEN_RELATIVE` (code), `PERMANENT_DENY` (code) and tool_registry (code). `configs/permissions.yaml`, `risk_tiers.yaml` and `services.yaml` are listed as protected but do not exist | scope_guard.py:66-101; recovery_authorization.py:65-71 | NOT IMPLEMENTED |

## Defects

### CONFIRMED (seen in code)

**D1. Preflight `go=True` looks unreachable on a real host.**
- Where: scope_guard.py:295-297; bootstrap.py:63-70, 110-111, 128-129, 144-145; protected_state_registry.py:154-188.
- Cause:
  - The ScopeGuard enforcement report flags any protected target whose parent directory is writable.
  - The protected set includes the safety, audit and autonomy DBs plus `resolve_runtime_protected_paths(data)` (f108 store, intent ledger, recovery stores), all under `JARVIS_DATA`.
  - Preflight separately makes `data_writable` (`os.access(data, W_OK)`) a blocker.
  - So `scope_guard_os_enforced` and `data_writable` cannot both be true. On top of that, the daemon must write the audit DB, the ledger and the f108 store, all of which the enforcement report requires to be non-writable.
- Test evidence: the only `go=True` test mocks both reports (tests/test_bootstrap.py:54-75).
- Impact: route and continuous_cycle refuse every step in a truthful environment. Or operators learn to ignore preflight.
- Fix:
  - Split "protected governance state" (read-only to the daemon) from "daemon-owned runtime state" (writable by the daemon, tamper-evident via the checkpoint witness).
  - Do not flag the parent directory for daemon-owned runtime state.
  - Add an un-mocked integration test of preflight on the VM.

**D2. Every route dispatch ends `uncertain` (exit 9), even though the step really ran.**
- Where: f108_launcher.py:181-183 (`contained = lambda _: False`), :88-89, :193-194; route_entrypoint.py:589-591, 658-659.
- Asserted by tests/test_spawn_boundary_integration.py:121-123.
- Impact:
  - No caller can get a terminal "dispatched" result.
  - The audit and ledger show SUCCEEDED/COMPLETED while route reports "dispatched: unknown".
  - A Morning Report built on route output would be wrong.
- Fix: implement and verify a containment verifier (cgroup or container) before promoting results, or make the F-108 path opt-in until one exists.

**D3. The kernel cannot execute anything on Windows.**
- Where: exec_verify.py:46-48 (refuses `os.name != "posix"`); bootstrap.py:115-123 makes this a preflight blocker; f108_launcher.py:133-138 marks Windows attempts `not_dispatched`; f108_output.py:24 uses `/proc/self/fd`.
- Impact: the owner's Windows-laptop goal (memory: investor goal) is unreachable with this kernel unchanged. Night Shift must either run on the Linux VM/WSL/container host, or get a Windows executor (Job Object).
- Fix: a decision is needed (target = Linux container host is simplest). Document it.

**D4. For non-recovery steps the risk tier comes from the planner (the model).**
- Where:
  - mission_runner.py:940, 975, 988: the effective tier is `declared_tier` unless a `service` is present.
  - mission_runner.py:493-500: tool_registry overrides only for its 4 known actions (tool_registry.py).
  - An unknown free-text `action`, which becomes a prompt to a coding agent with workspace-write (codex_cli_dispatcher.py:229-237), can declare `risk_tier: 0`. At APPROVE_TO_ACT it then runs unattended (autonomy.py:65-70).
- Impact: contradicts "model never the authority engine". It also violates the module's own reasoning at mission_runner.py:958-969, which is applied only to recovery.
- Fix: treat an unknown action, or any action with a free-form agent prompt, as Tier >= the policy floor. Make tool_registry or the policy the only source of tiers; a planner may only raise its tier.

**D5. The F-108 attempt store is never created by any production path.**
- Where: f108_supervision.py:94-101 (`mode=rw`), :104-116 (`initialize_store` is "never called by route"). No CLI or runbook hook exists in the kernel.
- Impact: on a fresh install every route call returns `uncertain` ("attempt evidence unavailable").
- Fix: add an operator-gated `init` CLI, and have preflight check for the store.

**D6. ScopeGuard leaves most gate-enforcing code writable.**
- Where: scope_guard.py:66-101 lists mission_runner, safety, autonomy and others. It does not list `core/route_entrypoint.py`, `core/f108_*.py`, `core/codex_cli_dispatcher.py`, `core/plan_safety.py`, `core/idempotency.py`, `infrastructure/guards.py`, `infrastructure/persistent_guards.py`, `core/persistent_recovery_authorizer.py`, `core/recovery_executor.py`, or `security/exec_verify.py`. `repo_root` = JARVIS_APP (bootstrap.py:71-74), so writes there pass `check_path`.
- Mitigation: the real protection is root ownership of the whole app tree (Layer 1).
- Impact: only if Layer 1 is not deployed.
- Fix: protect the whole `core/`, `security/` and `infrastructure/` trees by prefix, not file by file.

**D7. `run_continuous_cycle(max_cycles=None)` is an unbounded busy loop with no pacing.**
- Where: continuous_cycle.py:483, 491-511. Non-terminal outcomes (NOT_PROCEED, NO_PLAN, WITHHELD, CONSUMED) repeat immediately.
- Impact: CPU spin, plus heavy DecisionLedger and streak writes, if it is ever wired into a daemon.
- Fix: require a finite `max_cycles` and an external pacing/BudgetGuard.

**D8. A KillSwitch halt does not interrupt in-flight work.**
- Where: mission_runner.py:885, 1169 (the only checks, both before dispatch). The Codex dispatch can run up to 600 s (route_entrypoint.py:334). Nothing polls `status()` during the dispatch (grep: no kill_switch use in f108_launcher.py or f108_output.py).
- Impact: AC6/G8 are not met. Grandchildren survive on the non-F-108 path (codex_cli_dispatcher.py:45-54).
- Fix: an external supervisor (the launcher) should watch the halt sources and killpg / terminate the Job Object or container on halt. Add a test.

**D9. KillSwitch latches permanently on a transient DB read error.**
- Where: safety.py:141-158. Any exception, including sqlite "database is locked" after the default 5 s timeout, adds FAIL_CLOSED and sets `_latched`, which nothing clears until a restart.
- Impact: this is the correct fail-closed behaviour, but in a long-running night daemon a brief lock contention ends the whole night. That should be a known trade-off.
- Fix: keep fail-closed, but record the reason in the audit log. Consider a supervised restart policy instead of an in-process clear.

### SUSPECTED (needs runtime confirmation)

- **S1. Audit append costs O(n) per row.**
  - Where: audit_log.py:400-405. Every `_append` reads all checkpoints and `SELECT seq,row_hash FROM audit_log` over the whole table.
  - Impact: over many nights, append latency grows linearly. Gate overhead and lock-hold time (30 s lock timeout, :346) could eventually fail closed.
  - Fix: incremental tip and checkpoint tracking.
- **S2. KillSwitch can report ENFORCED when the halt directory does not exist.**
  - Where: safety.py:202-213. `os.access(nonexistent_dir, W_OK)` returns False, so `os_enforced=True`.
  - On Windows, the default `/etc/jarvis/HALT` lives in a directory that usually does not exist, so the KillSwitch half of preflight may wrongly pass.
  - Fix: require the halt directory to exist and be owned by root/another account.
- **S3. `AutonomyDial.request_raise()`/`pending_requests()` have no error handling** (autonomy.py:133-151). A DB error raises instead of fail-closed. Low impact.
- **S4. Recovery steps require an operator-scheduled reconciliation sweep heartbeat** (route_entrypoint.py:139-154). Without a timer, every recovery step is refused. This is correct behaviour but an operational trap. Not relevant to Night Shift.

### UNVERIFIED
- Whether Codex's `workspace-write` sandbox actually confines writes (its docstring says INSPECTED, not PROVEN: codex_cli_dispatcher.py:29-37). Codex use is currently barred by owner rule.
- The documented Gate B VM "PASS" on preflight conflicts with D1. I did not see how it was achieved. Possibilities: env overrides placing the DBs outside JARVIS_DATA, or a different revision.

## Open questions for runtime testing (lead)

Run from `01-CORE-ENGINE` against a throwaway env, for example `$env:JARVIS_HOME`, `JARVIS_DATA` and `JARVIS_HALT_FILE` under a D:\ scratch directory.

1. **D1 on Windows.**
   ```powershell
   $env:JARVIS_HOME='D:\scratch\jh'; $env:JARVIS_APP='D:\scratch\jh\app'; $env:JARVIS_WORKSPACE='D:\scratch\jh\app\ws'; $env:JARVIS_DATA='D:\scratch\jh\data'; $env:JARVIS_HALT_FILE='D:\scratch\jh\etc\HALT'
   python -m core.bootstrap preflight
   ```
   Create the directories first. Expected blockers: `executable configuration: FD_EXEC_UNAVAILABLE` and `scope guard is advisory`. This confirms D1 and D3.
2. **D1 on the Linux VM** with the runbook's real ownership: run `python -m core.bootstrap preflight` as the service user. Record whether `data_writable` and `scope_guard_os_enforced` can both be true.
3. **D5.**
   ```bash
   echo '{"mission_id":"<STRICT id>","step":{"action":"noop","risk_tier":0}}' | python -m core.route_entrypoint
   ```
   On a fresh data directory, expect exit 2 (preflight). If preflight is forced to pass, expect exit 9 / "attempt evidence unavailable".
4. **D2.** On the VM, initialize the store (`python -c "from core.f108_supervision import initialize_store; initialize_store('<data>')"`), run `python -m core.f108_launcher <data>` in the background, then send one Tier-0 step. Expect `status: uncertain` and exit 9, while `jarvis_audit.db` reconstructs SUCCEEDED.
5. **D4.** Run `pytest -q tests/test_mission_runner.py -k tier`. Also check whether any test dispatches an unknown action that declares `risk_tier=0` at APPROVE_TO_ACT. If none does, add a scratch test: it should dispatch, which confirms D4.
6. **D8.** On the VM, with a dispatcher that sleeps 60 s and spawns a grandchild: create the HALT file mid-dispatch. Confirm the work keeps running until the deadline, and that only the F-108 path kills the grandchild.
7. Run the hermetic baseline and check the counts against claims: `pytest -q` from the repo root. Memory states 687 tests and 41 simulated, but that is E0.
8. Get S1 timings: append 10k audit rows in scratch and time the last 100 appends.
9. Run `python -m tools.interpreter_trace .` and record CRITICAL/HIGH counts as the kernel taint baseline.

Report: C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\audit-2026-12-11\agent-1-kernel.md
