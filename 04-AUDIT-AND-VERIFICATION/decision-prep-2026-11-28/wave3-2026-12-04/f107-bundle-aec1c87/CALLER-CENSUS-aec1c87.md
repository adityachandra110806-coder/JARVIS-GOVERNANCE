# F-107 caller census of `core.audit_log.AuditLog` at aec1c87

Status: NON-INDEPENDENT, prepared by Claude (the coding assistant); needs independent verification. Prepared for Council ruling B3-a (owner decision G-3). Javed or another independent reviewer should re-derive it before relying on it.

## Revision note (r4, 2026-12-04; supersedes r3 below)

Why: the independent check `followups\wave3-2026-12-04\R-f107-evidence-verify-1204-r3\RESULT.md` (verdict NOT VERIFIED) confirmed that r3 fixed the r2 omissions. Its section 3 found remaining defects, all fixed here:

1. **Indirect test drivers were omitted.** New section "Indirect test drivers" lists every test call that reaches the census paths, by file:line. Examples: `capabilities/tests/test_reflection.py:8,25` (`run_reflection_cycle`) and `tests/test_spawn_boundary_integration.py:109,199` (`launcher.launch_one`). `census_scan_v2.py` now also lists, in tests as well as production:
   - calls to functions imported (alias-aware) from the census modules: launcher, worker, route/bootstrap/sweep `main`, continuous-cycle and harness entry points;
   - `"-m", "<census module>"` subprocess launches;
   - `-c` code strings that import a census module.

   The appendix was regenerated. 15 test files contain driver calls. 6 of them have no direct AuditLog site: `test_reflection.py`, `test_a4_recovery_integration.py`, `test_cp13_proposal.py`, `test_f108_recovery_proposal.py`, `test_reconciliation_scheduler.py`, `test_spawn_boundary_integration.py`.
2. **Runtime() count corrected from "6" to 5.** There are exactly five `Runtime()` expressions in non-test code: `bootstrap.py:168`, `route_entrypoint.py:479`, `f108_supervision.py:206`, `reconciliation_sweep.py:183`, `demo_harness.py:72`.
3. **Error handling corrected.**
   - Harness rows no longer say writer exceptions "propagate" without qualification. `run()` calls `run_step` (`mission_runner.py:737`), whose handler (898-930) turns a pre-dispatch failure into one of two results. After ledger admission it returns `ESCALATED` with no audit write. Before admission it calls `_refuse()`, which attempts an AUTHORIZATION-deny write and returns `BLOCKED` if that write succeeds. Only these cases propagate: post-dispatch failures, a failed `_refuse()` write, and `SystemHalted`/`AutonomyViolation`/`ScopeViolation` (892-897).
   - The OUTCOME-writer rows now qualify `UNKNOWN` for the D1 ambiguous-COMMIT case (patched `audit_log.py:528-534`).
4. **Current-source delta** now states the census-relevant test-file changes exactly (file:line), not only source changes.

## Revision note (r3, 2026-12-04; supersedes `f107-evidence\CALLER-CENSUS-87aaf21.md` r2)

Why: the independent check `followups\wave3-2026-12-04\R-f107-evidence-verify-1204-r2\RESULT.md` (verdict NOT VERIFIED, item 3 and item 5) found the r2 census incomplete and its citations drifted. Changes from r2:

1. **Pin moved** from `87aaf21` to `aec1c878fde45c68620283d60f312f44b1f5aeeb`. Every line number below was re-read from the aec1c87 extraction.
2. **`capabilities/reflection.py` reaches the writers** (reviewer omission 1). `_run_one_mission` calls `run_project(rt, steps)` at `reflection.py:73`; `run_project` (`demo_harness.py:123-150`) builds `MissionRunner` (:143) and calls `runner.run(steps)` (:147), and `MissionRunner.run` calls `run_step` (`mission_runner.py:737`). r2 listed only its runtime construction and `close`.
3. **Both harnesses reach `verify_chain` through `Runtime.preflight()`** (reviewer omission 2): `demo_harness.py:545` and `memory_documents_integration_harness.py:81`. In neither harness does the preflight result gate anything (demo prints it; memory harness only returns it).
4. **Lexical appendix regenerated with a new scanner** (reviewer omission 3). `census_scan_v2.py` matches AuditLog method names on any receiver. The five calls v1 missed now appear: `tests/test_h0.py:902,1133,1150` (`verify_chain`) and `tests/test_review_regressions.py:255` (writer `record_intent`), `:263` (reader `verify_chain`). The line numbers are the same at aec1c87 and 87aaf21.
5. **demo_harness citations re-cited after F-008 drift** (reviewer item 5): the F-008 `_demo_dispatcher` helper (27 lines inserted at :75) moved `MissionRunner` from :122 to **:143**, `run()` to **:147**, and `close` from :559 to **:580**. `build_throwaway_runtime`'s `Runtime()` stays at :72.
6. **NEW (found in this pass, not in the reviewer's list):**
   - **`core/f108_launcher.py` is also an indirect writer driver.** Its `serve()` loop (:197-208) calls `launch_one()` (:120), which spawns the F-108 worker with `subprocess.Popen([sys.executable, "-m", "core.f108_worker", ...])` at :140-141. The worker then runs `run_one_step` and the writers. r2 said `f108_supervision.supervise` "launches the worker"; at aec1c87, `supervise` only admits a `requested` attempt row and polls it (:216-240). The separately supervised launcher service spawns the worker. On `os.name == "nt"`, `launch_one` spawns no worker and moves the attempt to `not_dispatched` (:133-138), so the `/route` production path reaches the writers only on POSIX. This changes no module count, because `f108_launcher.py` was already counted as a direct constructor.
   - **`core/bootstrap.py:190`** (`main` default command) calls `rt.preflight()`, and so `verify_chain`. r2 listed `:187` (`status`) but not this path.
   - **`core/route_entrypoint.py:591`**: production `main` calls `supervise(payload)` with no `rt`. The production `Runtime()` and preflight for `/route` are therefore `f108_supervision.py:206-207` in the parent, and `route_entrypoint.py:479-481` again inside the worker. r2 presented `run_one_step:481` as if it ran in the route parent.
7. **Module count unchanged at 11.** Reflection was already counted. No other non-test module constructs `Runtime()`, `MissionRunner(` or `AuditLog(`, or calls `run_step`/`run(`/`preflight(` on them (see "Exhaustive search").
8. `core/audit_log.py` at aec1c87 has sha256 `ddef284776ec921e92cda21697dff0b66af95777f67dee48072369ed7b00a200`, the same as at 87aaf21 (blob `47c1c4d`). AuditLog line numbers cited below (569-577 and others) are unchanged.

## Scope and method

- Source: `D:\jarvis-work\f107-b3a-aec1c87\unpatched\` (clean `git archive` of aec1c87, not a git repository). Paths are relative to `01-CORE-ENGINE/`. The 87aaf21 comparison tree `D:\jarvis-work\f107-evidence\unpatched\` has the **same** five-section layout.
- Method:
  1. `census_scan_v2.py` (AST: AuditLog method calls on any receiver, plus a driver table of `Runtime(`, `MissionRunner(`, `.run_step(`, `.preflight(`, MissionRunner `.run(`, `supervise(`, `run_one_step(`, `run_project(`, `build_throwaway_runtime(`).
  2. A repo-wide text grep, non-test, all file types, for `MissionRunner|Runtime|preflight(|run_step|run_one_step|supervise|run_project|build_throwaway_runtime|core.bootstrap|core.mission_runner|core.route_entrypoint|f108_launcher|AuditLog|audit_log|.audit`.
  3. A manual read of every production and harness site and the exception handling around it.
- "Direct" means the code constructs `AuditLog` or imports `core.audit_log`. "Indirect" means it reaches an `AuditLog` through `Runtime.audit` (`core/bootstrap.py:75`) or a worker subprocess.

## Summary

| | Count / sites (aec1c87) |
|---|---|
| Production modules that construct `AuditLog` (direct) | 2: `core/bootstrap.py:75` (`Runtime.__init__`), `core/f108_launcher.py:99` (`reconcile_terminal`) |
| Production modules that call AuditLog methods | 3: `core/bootstrap.py`, `core/f108_launcher.py`, `core/mission_runner.py` |
| Production writer call sites | 7, all in `core/mission_runner.py`: 1379, 1382, 1461, 1482, 1713, 1767, 1794 |
| Production direct verify call sites | 3: `bootstrap.py:91` (`preflight`), `bootstrap.py:187` (`main status`), `f108_launcher.py:101` |
| Production callers of `Runtime.preflight()` (and so of `verify_chain`) | `bootstrap.py:190` (**NEW**), `f108_supervision.py:207`, `route_entrypoint.py:481` (inside the worker), `reconciliation_sweep.py:129`, `continuous_cycle.py:280` |
| Production read call sites | 1: `f108_launcher.py:103` (`reconstruct`) |
| Indirect production writer drivers | `core/route_entrypoint.py` (`run_one_step` 473-552: `MissionRunner` :530, `run_step` :538; `main` -> `supervise` :591), `core/f108_worker.py:79`, `core/f108_launcher.py:140-141` (**NEW**: spawns the worker), `core/f108_supervision.py` (`supervise`: admits the attempt), `core/continuous_cycle.py:439` (`supervise(payload, rt)`) |
| Harness/capability modules | 3, all of which **reach the writers** and two of which **reach verify through preflight**: `capabilities/demo_harness.py`, `capabilities/memory_documents_integration_harness.py`, `capabilities/reflection.py` (details below) |
| Constructors of `Runtime()` (and so of `AuditLog`) | 5 `Runtime()` expressions (r3 wrongly said 6): `core/bootstrap.py:168`, `core/route_entrypoint.py:479`, `core/f108_supervision.py:206`, `core/reconciliation_sweep.py:183`, `capabilities/demo_harness.py:72` (`build_throwaway_runtime`, used by `demo_harness.py:544`, `memory_documents_integration_harness.py:80`, `reflection.py:94`). `continuous_cycle.py` receives an injected `rt` |
| Test files with direct-confidence AuditLog sites (v2 scanner) | 13, the same 13 files as r2 |
| Test files with indirect driver calls (r4) | 15. 6 of them have no direct AuditLog site. See "Indirect test drivers" |

Census caller count: **11 distinct non-test modules** reach AuditLog. This is unchanged from r2; the corrections are about reach, not membership.
- 2 direct constructors: `core/bootstrap.py`, `core/f108_launcher.py`.
- 1 writer module: `core/mission_runner.py`.
- 5 indirect `core/` modules: `route_entrypoint.py`, `f108_supervision.py`, `f108_worker.py`, `reconciliation_sweep.py`, `continuous_cycle.py`.
- 3 capability harnesses: `demo_harness.py`, `memory_documents_integration_harness.py`, `reflection.py`.

## Production call sites

### Writers (all through `self.rt.audit`, in `core/mission_runner.py`, unchanged since 87aaf21)

| Site | Method | Phase / meaning | What happens if the write raises (aec1c87) |
|---|---|---|---|
| `mission_runner.py:1379` | `record_intent` | INTENT, after `ledger.begin()` IN_FLIGHT admission (`state["intent_recorded"] = True` at 1378), before dispatch | Inner `except BaseException` (1388) closes the recovery guard and re-raises. `run_step` (898-921) sees `intent_recorded` and returns `ESCALATED` with no further audit row. |
| `mission_runner.py:1382` | `record_authorization` (allow) | AUTHORIZATION allow, before dispatch | Same as 1379. |
| `mission_runner.py:1461` | `record_outcome` (error) | OUTCOME after a dispatch that raised | `state["dispatched"]`, so `run_step` re-raises (899-903). This goes to `route_entrypoint.run_one_step` (539-552: cleanup, re-raise), then to `f108_worker._work` (85-90: non-legacy exception gives `status="uncertain"`, `"worker exception: <Type>"`). `supervise` returns `uncertain` (233-235) and `route_entrypoint.main` exits 9 (658-659). `reconstruct()` reports `UNKNOWN` (INTENT without OUTCOME; `audit_log.py:521-526`) **only if the OUTCOME row is not durable.** In the unpatched code, a failure before `COMMIT` (`audit_log.py:429-452`) rolls back, so `UNKNOWN` holds. **D1 patched qualification:** a raised `COMMIT` becomes `AuditWriteError("commit", "commit_ambiguous", ...)` (patched `audit_log.py:528-534`). The OUTCOME row may then be committed even though the caller saw an exception, and `reconstruct()` returns `FAILED` here (or `SUCCEEDED` for 1482) from the durable row (`audit_log.py:517-520`), not `UNKNOWN`. The status must therefore be read from durable state, not inferred from the exception. The unpatched `COMMIT` at :446 has the same theoretical ambiguity (an error raised after durability) but does not signal it. |
| `mission_runner.py:1482` | `record_outcome` (ok) | OUTCOME after a successful dispatch | Same as 1461, including the ambiguous-COMMIT qualification. |
| `mission_runner.py:1713` | `record_approval` (deny, no approver) | APPROVAL deny, before ledger admission | It raises into `run_step`'s `except Exception`. Neither `intent_recorded` nor `dispatched` is set, so `_refuse()` (922) attempts **another** write (1794). If that also fails, the exception propagates out of `run_step`. Nothing was dispatched. |
| `mission_runner.py:1767` | `record_approval` (approve/deny) | APPROVAL with principal and binding, before admission | Same as 1713. |
| `mission_runner.py:1794` | `record_authorization` (deny) in `_refuse()` | AUTHORIZATION deny, no INTENT, no dispatch | Called from `_gated_step`, a failure reaches `run_step`'s handler, which calls `_refuse()` again. Called from the handler itself, it propagates uncaught. Nothing was dispatched. |

### Indirect writer drivers and how they consume writer failures

| Module | Path to the writers (aec1c87) | Handling of a writer exception or uncertain result |
|---|---|---|
| `core/route_entrypoint.py` | `run_one_step` builds `Runtime()` if none is injected (478-479), runs preflight (481), builds `MissionRunner` (530-537) and calls `run_step` (538). Production `main` calls `supervise(payload)` (591). | `except BaseException`: `_close_step_resources_after_failure`, then re-raise (539-552). `main` maps `uncertain` to exit 9 (658-659). |
| `core/f108_worker.py` | `_work` calls `run_one_step(...)` at :79, after `assert_release()` (77-78) | `UncertainDispatch` gives `uncertain` (82-84). Any other non-legacy `BaseException` (audit `sqlite3.Error`, `RuntimeError`, the patched `AuditWriteError`) gives `uncertain`, `"worker exception: <Type>"` (85-90). |
| `core/f108_launcher.py` (**NEW row**) | `serve` (197-208) -> `launch_one` (120) -> `Popen(... "-m", "core.f108_worker" ...)` (140-141). On Windows (`os.name == "nt"`) no worker is created: `not_dispatched` (133-138). | `OSError` at spawn gives `uncertain` (144-146). After the worker exits, an unverified result gives `uncertain` (190-194). `reconcile_terminal` (61-117) promotes to `terminal/verified` only if `verify_chain` is intact and `reconstruct` is `SUCCEEDED` with a matching intent. |
| `core/f108_supervision.py` | `supervise`: `Runtime()` if `rt is None` (204-206), `preflight` (207), admits a `requested` attempt (219-221), polls the attempt row (226-240) | `uncertain` state returns `uncertain(...)` (233-235). A non-fresh prior attempt gives `escalated` with `attempt_id` (222-225). |
| `core/continuous_cycle.py` (A5 section 6; implementation authorized, not activated) | `supervise(payload, rt)` at :439 | `uncertain`, or `escalated` with `attempt_id` (441-442), gives `WITHHELD_AT_EXECUTE_RECHECK` (443-449). **No persistent admission hold, latch or kill-switch trip.** Relevant to review question 4 and B21-4(d), as in r2. |
| `capabilities/demo_harness.py` | `run_project` (123-150): `MissionRunner` :143, `runner.run(steps)` :147. Called by every demo (185, 200, 223, 277, 302, 354, 369, 380, 406, 417, 458, 495, 522, 532) from `main` (549-556). | `run()` (`mission_runner.py:709-743`) has no handler of its own. Each step goes through `run_step` (:737), whose handler (898-930) decides:<br>- **Before admission:** a write failure goes to `_refuse()` (922), which attempts an AUTHORIZATION-deny write and returns `BLOCKED` if it succeeds.<br>- **After admission** (`intent_recorded`): it returns `ESCALATED` with no further write (904-921).<br>- **Propagates out of `run()` to the harness:** post-dispatch failures (899-903), a failed `_refuse()` write, and `SystemHalted`/`AutonomyViolation`/`ScopeViolation` (892-897).<br>`ledger.close()` runs in `finally` (148-149). Development harness only. |
| `capabilities/memory_documents_integration_harness.py` | `MissionRunner(...).run(plan)` at :97-103 and the replay at :142-148 | Same `run_step` handling as the demo row: pre-dispatch failures give `BLOCKED` (via `_refuse`) or `ESCALATED`. Post-dispatch and halt failures propagate to the harness caller. Development harness only. |
| `capabilities/reflection.py` (**corrected: writer reach**) | `run_reflection_cycle` (81) -> `_run_one_mission` (47, called at 97 and 100) -> `run_project(rt, steps)` at :73 -> `demo_harness.py:143/147` -> `MissionRunner.run` -> `run_step` | Same `run_step` handling as the demo row: pre-dispatch failures give `BLOCKED`/`ESCALATED`, and post-dispatch and halt failures propagate out of `run_reflection_cycle`. `close` runs in `finally` (111-116). Development/self-improvement loop on a throwaway runtime; no preflight. |

### Verify paths

| Site | Call | Handling |
|---|---|---|
| `core/bootstrap.py:91` (`Runtime.preflight`) | `self.audit.verify_chain()` | `OSError`/`sqlite3.Error` become `intact: False` (audit_log.py:569-577). Checkpoint `ValueError`/`RuntimeError` inside `_verify_chain_locked` also become `intact: False`. preflight blocks (`go` False). Fail-closed. A `RuntimeError`/`TypeError` raised outside those try blocks propagates out of preflight. |
| `core/bootstrap.py:187` (`main status`) | `rt.audit.verify_chain()` | Printed only. |
| `core/bootstrap.py:190` (`main` default; **NEW row**) | `rt.preflight()` -> :91 | Report printed; go/no-go operator check. |
| `core/f108_supervision.py:207` | `rt.preflight()` -> :91 | Not `go` returns `{"preflight": ..., "dispatched": False}` (208-209) before admission. This is the `/route` parent's gate. |
| `core/route_entrypoint.py:481` | `rt.preflight()` -> :91 (inside the F-108 worker, on a fresh `Runtime()` at :479) | Not `go` returns `dispatched: False` (482-483). |
| `core/reconciliation_sweep.py:129` | `rt.preflight()` -> :91 (`main` builds `Runtime()` at :183) | Not `go` returns `swept: False` (130-131). |
| `core/continuous_cycle.py:280` | `rt.preflight()` -> :91 | Not `go` gives `PREFLIGHT_REFUSED` (281-285) before AUTHORITY. |
| `core/f108_launcher.py:101` | `audit.verify_chain()["intact"]` | Not intact returns `False` (no promotion). |
| `capabilities/demo_harness.py:545` (**NEW row**) | `rt.preflight()` -> :91 | Printed (546-547). Not gating ("expected go=False on this dev machine"). |
| `capabilities/memory_documents_integration_harness.py:81` (**NEW row**) | `rt.preflight()` -> :91 | Stored and returned in the result dict (155). Not gating. |
| `capabilities/memory_documents_integration_harness.py:150` | `rt.audit.verify_chain()` | Asserted `intact is True and rows == 9` (151). |

### Read paths

| Site | Call | Handling |
|---|---|---|
| `core/f108_launcher.py:103-106` | `audit.reconstruct(route["correlation_id"])`; requires `SUCCEEDED` and `intended == step_payload(...)` | Anything else returns `False`. |
| `capabilities/memory_documents_integration_harness.py:130` | `rt.audit.conn.execute("SELECT ... FROM audit_log ...")` | Raw SQL read, throwaway runtime. |

### Construction and lifecycle

| Site | Detail | Errors |
|---|---|---|
| `core/bootstrap.py:75` | `self.audit = AuditLog(db_path=audit_db)` in `Runtime.__init__` | Propagates out of `Runtime()`. `bootstrap.main` catches it (167-181, returns 1). `route_entrypoint.run_one_step:479` and `f108_supervision.supervise:206` do not catch it (in the worker it becomes `uncertain`). |
| `core/f108_launcher.py:99` | Fresh `AuditLog` for verify and read; `close()` in `finally` (108) | `reconcile_terminal` catches `(OSError, ValueError, KeyError, sqlite3.Error, TypeError)` (109). **`RuntimeError` is not caught**: this is a latent edge, unchanged from r2. The patch adds no RuntimeError on this path. |
| `close()` sites | `f108_launcher.py:108`, `demo_harness.py:580` (re-cited from :559), `memory_documents_integration_harness.py:169`, `reflection.py:114` | Closes only the calling thread's cached connection. demo_harness (581-582) and reflection (115-116) guard it. |

Note on F-108 / CP-13 scope: under B3-b, Javed's F-108 input is limited to this AuditLog dependency (`f108_launcher.py:99-108`, now also the worker-spawn row 140-141 as the route to the writers).

## Exhaustive search for other callers (task C)

Every non-test `*.py` was parsed. Driver table: `census-lexical-aec1c87.md`, second section. The text grep was also run over all non-test files.
- `Runtime(` constructors: only the 5 expressions listed above.
- `MissionRunner(`: only `route_entrypoint.py:530`, `demo_harness.py:143`, `memory_documents_integration_harness.py:97` and `:142`.
- `.run_step(`: `route_entrypoint.py:538`, `mission_runner.py:737`.
- `.preflight(`: the 7 sites in "Verify paths".
- `supervise(`: `route_entrypoint.py:591`, `continuous_cycle.py:439`.
- `run_one_step(`: `f108_worker.py:79`. `continuous_cycle.py:119` imports it as a "legacy test injection seam" but does not call it in the loop.
- `AuditLog(`: `bootstrap.py:75`, `f108_launcher.py:99`.
- Checked and excluded, because they import only `Step`/constants or mention these names in prose: `capabilities/local_dispatcher.py:112`, `core/codex_cli_dispatcher.py:103`, `security/protected_state_registry.py:45`, `core/recovery_executor.py`, `core/coordinator.py`, `core/executor.py`, `core/persistent_recovery_authorizer.py`, `core/a5_gate.py`, `infrastructure/*.py`, `core/objection.py` (independent `ObjectionLog`; the scanner's `_append`/checkpoint rows there are its own methods), `capabilities/scheduling.py`, `capabilities/research.py`, `tools/interpreter_trace.py`, and `campaigns/**/*.py`.
- No non-Python launcher was found: no `.sh`, config or unit file under `01-CORE-ENGINE/` names these modules. Deployment units described in `HARDWARE_RUNBOOK.md` are outside this tree and were not checked.
- NEW findings from this search: the `f108_launcher.py` worker-spawn row, `bootstrap.py:190`, and the `route_entrypoint.py:591` clarification (revision item 6). No new module.

## Patch effect (re-checked against `APPLIED-DIFF-aec1c87.diff`)

- The diff touches only `core/audit_log.py` (`index 47c1c4d..d44ec00`; patched sha256 `c75d9a72...001520f`) and adds `tests/test_f107_writer_order.py` (264 lines). Its hunks are: imports (:39), `AuditWriteError` (:94), new `_require_terminated_checkpoint_tail` and `_validate_append_fields` (:295), and `_append` (:384, :394, :418, :443). There are **no hunks** in `verify_chain`, `_verify_chain_locked`, `_read_checkpoints`, `_checkpoint_orphans`, `reconstruct` or `close`.
- New failure signal: `AuditWriteError(RuntimeError)` (patched :98), with `admission_hold = True` (:104). It is raised from `_require_terminated_checkpoint_tail` (`witness-tail`/`uncertain`, :318) and from `_append` (`stored-value`/`rolled_back` :508, `witness-publication`/`uncertain` :514, `rollback`/`uncertain` :523, `commit`/`commit_ambiguous` :531).
- New pre-write `TypeError` from `_validate_append_fields` (:326-344). It includes `type(tier) is not int` (:340), which rejects `bool`/`IntEnum` tiers. Production writers are unaffected because `MissionRunner._risk_tier` returns `int(...)` (`mission_runner.py:1807`).
- Order change: INSERT and stored-value read-back run inside `BEGIN IMMEDIATE` before the witness checkpoint is published.
- All new errors are `Exception` subclasses, so the MissionRunner handling above is unchanged in kind.
- **Gap, observation only (unchanged from r2, re-confirmed at aec1c87):** `admission_hold`/`AuditWriteError` appear only in `core/audit_log.py` and the new test in the patched tree. No production caller reads `.admission_hold`, `.stage` or `.outcome`. No caller converts `commit_ambiguous`/`uncertain` into a persistent hold or a kill-switch trip. Through the F-108 path, the signal arrives at `continuous_cycle.py` and `route_entrypoint.main` only as a generic `uncertain`.
- `_refuse()` second-write-after-`AuditWriteError` question: unchanged from r2. It is guarded by the patched terminated-tail, orphan and `checkpoint append refused` checks. Whether that is sufficient is left to the reviewer.
- The patch adds no RuntimeError on the `f108_launcher` verify/read path, so the `RuntimeError`-not-caught edge at `f108_launcher.py:109` is unchanged.

## Test callers (summary; full list in `census-lexical-aec1c87.md`)

Direct-confidence rows from the v2 scanner (possible-FP rows are listed in the appendix and need a manual read):

| Test file | Direct rows | Role |
|---|---|---|
| `tests/test_h0.py` | 129 (+1 genuine possible-FP at :902) | Core AuditLog unit coverage, including the 3 v1-missed `verify_chain` calls (902, 1133, 1150) |
| `tests/test_mission_runner.py` | 22 | Writer sequencing, reconstruct expectations |
| `tests/test_patch.py` | 17 | Integration |
| `tests/test_objection.py` | 13 (plus possible-FP rows; :277-281 are genuine AuditLog calls via the `_dispatch(log, ...)` parameter) | AuditLog co-existence and lock independence |
| `capabilities/tests/test_demo_harness.py` | 12 | Harness raw reads, reconstruct, close |
| `capabilities/tests/test_memory_documents_mission_integration.py` | 12 | Harness chain, reconstruct |
| `tests/test_review_regressions.py` | 8 | Includes the v1-missed writer (:255) and reader (:263) |
| `tests/test_f108_proposal.py` | 6 | `reconcile_terminal` against a real AuditLog |
| `tests/test_continuous_cycle.py`, `tests/test_route_entrypoint.py` | 4 each | Route-level chain checks |
| `tests/test_codex_cli_dispatcher.py` | 2 | |
| `tests/test_bootstrap.py`, `capabilities/tests/test_reflection_integration_evidence.py` | 1 each | |
| `tests/test_f107_writer_order.py` | patched tree only | D1 r2 tests (264 lines) |

## Indirect test drivers (r4)

These are test calls that reach the census production paths without (or as well as) a direct AuditLog call. The source is the v2 scanner driver table in `census-lexical-aec1c87.md` (test area), which gives every line. Caveat: the list is lexical. Some calls run against injected fakes or monkeypatched collaborators (for example a stub dispatcher, or a `work`/`_work` override), so a listed call proves that the test calls the entry point, not that it reaches a real AuditLog write. Long lists are truncated with "+N more"; the appendix has every line.

| Test file | Driver calls (aec1c87 lines) | Direct AuditLog site too? |
|---|---|---|
| `capabilities/tests/test_reflection.py` | `run_reflection_cycle` 8, 25 (reaches the writers via `reflection.py:73`) | no |
| `capabilities/tests/test_reflection_integration_evidence.py` | `build_throwaway_runtime` 9; `run_project` 22, 31; `run_reflection_cycle` 24 | yes |
| `capabilities/tests/test_demo_harness.py` | `demo_harness.main` 45 (reaches preflight-verify :545 and the writers); `build_throwaway_runtime` 80, 99, 157, 191, 238, 281; `run_project` 124, 165, 199, 250, 291, 311 | yes |
| `capabilities/tests/test_memory_documents_mission_integration.py` | `build_throwaway_runtime` 41; `MissionRunner(...).run` 134/138, 183, 217, 227, 237, 247 (+3 more) | yes |
| `tests/test_spawn_boundary_integration.py` | `f108_worker.work` 89, 184; `launcher.launch_one` 109, 199; `route_entrypoint.main` 117; `supervise` 133; `run_one_continuous_cycle` 208 | no |
| `tests/test_f108_proposal.py` | `supervise` 55, 63, 117, 329, 378; `route_entrypoint.main` 130, 176; `f108_worker.work` 166, 361; `launch_one` 274; `reconcile_terminal` 305, 307, 308, 316, 325, 370, 372 | yes |
| `tests/test_f108_recovery_proposal.py` | `supervise` 47, 159; subprocess `-c "from core.f108_worker import work"` 58, 103, 122, 141; `-m core.f108_worker` 169 | no |
| `tests/test_cp13_proposal.py` | `run_one_step` 59, 65; `route_entrypoint.main` 72, 97 | no |
| `tests/test_route_entrypoint.py` | `run_one_step` 36, 215, 246, 265, 280, 298, 324 (+15 more); `Runtime()` 100, 397, 928; `preflight` 110, 207; `-m core.route_entrypoint` 231, 612, 627, 636; `main` 707, 723, 745 | yes |
| `tests/test_continuous_cycle.py` | `run_one_step` 40; `Runtime()` 111, 944; `preflight` 124, 237; `run_one_continuous_cycle` 246, 262, 277, 292, 316, 344 (+9 more); `run_continuous_cycle` 383, 401, 419, 453, 1104 | yes |
| `tests/test_reconciliation_scheduler.py` | `Runtime()` 229, 446; `run_one_sweep` 254, 305, 336, 373, 390 (reaches preflight :129); `MissionRunner`/`run_step` 477/486, 506/515, 540/549 | no |
| `tests/test_a4_recovery_integration.py` | `Runtime()` 66, 73; `MissionRunner`/`run_step` 189/194, 209/218, 239/246, 268/275, 295/300, 321/326 (+5 more pairs) | no |
| `tests/test_codex_cli_dispatcher.py` | `Runtime()` 470; `MissionRunner` 479; `run_step` 486 | yes |
| `tests/test_bootstrap.py` | `Runtime()` 51, 203, 213, 239, 255, 279 (+6 more); `preflight` 83, 95, 105, 119, 130, 146 (+11 more); `bootstrap.main` 338, 351, 363, 372, 400, 413 | yes |
| `tests/test_mission_runner.py` | `Runtime()` 28 sites (first 75); `MissionRunner(` 88 sites (first 153); `.run(` 69; `.run_step(` 14 (first 768) | yes |

Exhaustiveness: the scanner checked every test `*.py`, including the support modules `tests/cp13_test_support.py` and `tests/_a1_cycle_worker.py`/`_a2_plan_worker.py`/`_a3_execute_worker.py`, for calls to `run_project`, `MissionRunner(...)`, `.run`/`.run_step`, `launch_one`/`serve`/`reconcile_terminal`, `supervise`, `Runtime()`, `.preflight`, `run_one_step`, `route_entrypoint`/`bootstrap`/`reconciliation_sweep` `main`, `f108_worker.work`, the continuous-cycle entry points, the harness entry points, and subprocess launches of census modules. No support module has a driver call. Three string-only hits in an earlier scanner draft (module-name lists in `tests/test_observation_sources.py:379`, `tests/test_resource_kind_constraint.py:247`, `tests/test_tool_registry.py:76`, which are forbidden-import checks) were false positives. The final scanner excludes them by requiring a preceding `"-m"`.

## Current-source delta 87aaf21 -> aec1c87

Both trees use the five-section layout. File-content hashes were compared across `01-CORE-ENGINE/`, ignoring `__pycache__` (present in the aec1c87 tree from the evidence runs).

**Unchanged census-relevant files:** `core/audit_log.py`, `core/bootstrap.py`, `core/mission_runner.py`, `core/route_entrypoint.py`, `core/f108_launcher.py`, `core/f108_supervision.py`, `core/f108_worker.py`, `core/continuous_cycle.py`, `core/reconciliation_sweep.py`, `capabilities/reflection.py`, `capabilities/memory_documents_integration_harness.py`, `tests/test_h0.py`, `tests/test_mission_runner.py`. Their citations carry over from 87aaf21.

**Changed `.py` files and their census effect** (diff lines matching AuditLog/Runtime/MissionRunner/preflight/run_step/verify/record/reconstruct terms are counted in parentheses):

| File | +/- | Census effect |
|---|---|---|
| `capabilities/demo_harness.py` | +28/-7 (0) | F-008 `_demo_dispatcher` inserted at :75. **Citations moved:** MissionRunner 122->143, run 126->147, close 559->580, preflight 524->545 (old numbers read from the 87aaf21 extraction). Reach unchanged. |
| `capabilities/local_dispatcher.py` | +39/-17 (1, docstring) | Dispatcher behaviour (F-008 opt-in); no AuditLog reach. No row affected. |
| `core/objection.py` | +34/-9 (0) | `ObjectionLog` only; independent of AuditLog. No row affected. |
| `core/plan_safety.py`, `core/planner.py`, `core/executor.py`, `core/identity.py`, `core/campaign_state.py`, `infrastructure/persistent_guards.py` | various (0) | No AuditLog, Runtime or MissionRunner change. No row affected. |
| `capabilities/{scheduling,scheduling_demo,deployment,cross_device_sync,voice,security_assistant,smart_home,image_understanding}.py` | various (0) | No row affected. |
| `capabilities/tests/test_demo_harness.py` | +34/-0 (2) | **Added runtime/audit-close test:** `test_demo_opt_in_does_not_leak_into_the_process_environment` at aec1c87 :66-95 (hunk `@@ -65,0 +66,30 @@`). It builds a throwaway runtime with `build_throwaway_runtime(root)` at :80 and calls `rt.audit.close()` at :90. It does not call `run_project` or a writer. A second hunk `@@ -101,0 +132,4 @@` adds two error-text assertions. **Shifted citations:** lines after 87aaf21:65 move +30, and lines after 87aaf21:101 move +34. Example: the `rt.audit.` sites at 87aaf21 104, 134, 143, 147, 169, 179, 219, 233, 260, 281, 298 are at aec1c87 138, 168, 177, 181, 203, 213, 253, 267, 294, 315, 332 (the new test adds :90). Spot-checked against the file: 138, 181, 213, 267, 332 are `rt.audit.close()`. |
| `tests/test_objection.py` | +92/-3 (0) | Hunks: +1 at :6 (import), :19-20 rewritten (the `from core.audit_log import ActionStatus, AuditLog, Phase` line moves 18->19), +88 ObjectionLog tests inserted at aec1c87 :187-274, and :428->:517 changed (forbidden-module test). **Shifted AuditLog citations:** `_dispatch(log, cid)` 186->275; `AuditLog(...)` 198->287, 227->316, 245->334. The r2 co-existence range 198-269 is 287-358 at aec1c87. None of the AuditLog lines' content changed. |
| `tests/test_review_regressions.py` | +1/-0 (0) | One line inserted at aec1c87 :287 (`@@ -286,0 +287 @@`), after the cited lines. The v1-missed 255 and 263 are the same at both pins. |
| `tests/test_f108_proposal.py` | +6/-4 (0) | Shared test clock in `test_launcher_kills_process_group_on_cleanup` (hunks at :244 and :246; commit `4d976b7`). **Shifted AuditLog citations +2:** the real-AuditLog `reconcile_terminal` lines (r2/B3-b cited 280, 315) are at aec1c87 282, 317 (with 319, 321, 322, 324). Their content is unchanged. |
| `tests/test_patch.py` | +14/-0 (0) | +1 import at :5 and +13 at aec1c87 :418-430 (plan-depth test). AuditLog test lines shift +1 (after :4) or +14 (after :416). Example: 1120->1134. Their content is unchanged. |
| `tests/test_h0.py`, `tests/test_mission_runner.py`, `tests/test_route_entrypoint.py`, `tests/test_continuous_cycle.py`, `tests/test_bootstrap.py`, `tests/test_codex_cli_dispatcher.py`, `capabilities/tests/test_memory_documents_mission_integration.py`, `capabilities/tests/test_reflection_integration_evidence.py`, `capabilities/tests/test_reflection.py`, `tests/test_spawn_boundary_integration.py`, `tests/test_f108_recovery_proposal.py`, `tests/test_cp13_proposal.py`, `tests/test_reconciliation_scheduler.py`, `tests/test_a4_recovery_integration.py` | 0 | Byte-identical at both pins (hash comparison). Their citations carry over. |
| `tests/test_campaign_state.py`, `tests/test_persistent_recovery_guard.py`, `tests/test_a2_bounded_planning.py`, `capabilities/tests/test_{local_dispatcher,cross_device_sync,image_understanding}.py` | various (0) | No row affected. |
| Added tests: `tests/test_fable_periph_{path_containment,research_ssrf,scope_guard,interpreter_trace,capabilities_validation}.py`, `tests/test_identity.py`, `tests/test_f016_bootstrap_repro.py`, `tests/test_f092_unauth_drain.py`, `tests/test_rendered_lessons.py`, `capabilities/tests/test_scheduling_demo.py`, `capabilities/tests/test_capability_h0_disclosures.py` | new | None has a direct-confidence AuditLog site or a driver construct (v2 scanner). |

Only `demo_harness.py` changes production/harness census rows, and only their line numbers.

## Not verified here

- Behaviour was established by reading code, not by running it. No tests were run for this census.
- Deployment units outside `01-CORE-ENGINE/` (systemd units described in `HARDWARE_RUNBOOK.md`) were not checked for additional entry points.
