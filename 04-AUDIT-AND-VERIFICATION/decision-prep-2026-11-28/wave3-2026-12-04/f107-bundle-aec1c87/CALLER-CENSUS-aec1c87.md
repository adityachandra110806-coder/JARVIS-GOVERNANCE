# F-107 caller census of `core.audit_log.AuditLog` at aec1c87

Status: NON-INDEPENDENT, prepared by Claude (the coding assistant); needs independent verification. Prepared for Council ruling B3-a (owner decision G-3). Javed or another independent reviewer should re-derive it before relying on it.

## Revision note (r8, 2026-12-04; supersedes r7 below)

Why: independent check `followups\wave3-2026-12-04\R-f107-evidence-verify-1204-r7\RESULT.md` section 3 found direct AuditLog uses the census omitted, because the scanner matched only public method names. Examples: `audit._checkpoint_lock()` and other private attributes in `tests/test_objection.py:315-328`; `AuditLog._hash()` in `tests/test_h0.py:1101-1112`; the bound originals of `_append_checkpoint` in `tests/test_h0.py:975,981` and `tests/test_review_regressions.py:244,247`. Under Council `COUNCIL-f107-packet-disposition-1204-r1`, direct sites must be exhaustive. Changes:

1. **Object tracking added to `census_scan_v2.py`.** For every `AuditLog(...)` construction, the bound object is followed and every use is reported:
   - public or private attribute access and calls;
   - instance-attribute replacement;
   - bound methods and their later calls;
   - passing-on, with the receiving parameter of a same-file helper or `submit` target followed;
   - aliasing, containers, return/yield;
   - fixture consumers.
   Every `<expr>.audit.<attr>` (Runtime.audit) use and every `AuditLog.<attr>` class use are reported too. The appendix has a new third table, "AuditLog object uses".
2. **Reconciliation: 35/35.** Every line in `census\auditlog-constructions-grep.txt` (35 `AuditLog(` lines) is accounted for:
   - 33 are code constructions. All 33 appear in the new "Direct AuditLog constructions and object uses" table below, each with its uses.
   - 2 are docstring text, not constructions: `core/audit_log.py:157` (the `_retry_on_lock` docstring: "Two `AuditLog(...)` instances racing...") and `tests/test_h0.py:870` (the docstring of `test_concurrent_first_init_of_a_fresh_db_does_not_crash`).
3. **Module-level helper check (non-test).** `core.audit_log` is imported by only two non-test modules: `core/bootstrap.py:21` (`AuditLog`) and `core/f108_launcher.py:17` (`ActionStatus`, `AuditLog`; `ActionStatus.SUCCEEDED` used at :104). Neither `Phase`, `Reconstruction` nor `StepReconstruction` is used outside `core/audit_log.py` in non-test code.
   `audit_checkpoint_paths` is **not** part of `core.audit_log`. It is `security/protected_state_registry.py:227-236`, which mirrors AuditLog's checkpoint path derivation (`f"{db_path}.checkpoint"` and `.lock`) without importing it. It is used only at `core/bootstrap.py:26,68`, to add the checkpoint witness and its lock to ScopeGuard's forbidden paths. That is a path-protection dependency, not an AuditLog call. The census already counts `bootstrap.py`.
   No non-test code passes `rt.audit` on as a value: the only bare `.audit` reference is the assignment at `bootstrap.py:75`.
   Module count unchanged at 11; production direct sites unchanged.

## Revision note (r7, 2026-12-04; final under Council ruling; supersedes r6 below)

Why: Council `followups\wave3-2026-12-04\COUNCIL-f107-packet-disposition-1204-r1\RESULT.md` ("Caller census standard"; "Before formal handoff" item 1) and independent check `R-f107-evidence-verify-1204-r6\RESULT.md` section 3. Changes, with the module count unchanged at 11:

1. **Helper-invocation edges added** (new section "Helper-invocation edges into direct AuditLog test helpers"):
   - `tests/test_objection.py` `_dispatch`: direct call at 288, pool submission at 304, and via the `writer` pool at 344/349.
   - `tests/test_review_regressions.py` `append`/`verify` pool submissions at 269 and 271.
   - `tests/test_h0.py` process writers (`_audit_process_writer` 24-35 via `Process` at 1178), the separate checkpoint-lock holder (`_hold_checkpoint_lock` 38-42 via `Process` at 1215), and thread writers (860, 897).
2. **BLOCKED/ESCALATED followed downstream** (new section): `MissionRunner.run()` stops the plan (`mission_runner.py:739-743, 833-834`); the memory/documents harness's status assertions (104-106, 149); reflection's non-DISPATCHED -> boolean ground-truth comparison and next mission (`reflection.py:74-78, 96-101`).
3. **Scanner extended** with `AuditLog-helper call` rows (same-file, transitive) and `helper-invocation` rows (`submit`/`map`/`apply_async`/`run_in_executor`/`Thread`/`Process`/`Timer` targets). The appendix was regenerated.
4. **New section "Scanner limits and known unresolved routes".** Claims that the indirect test-edge inventory is exhaustive are **removed**. Exhaustiveness is claimed only for direct AuditLog sites, non-test modules and production paths, per the Council standard.

## Revision note (r6, 2026-12-04; supersedes r5 below)

Why: the independent check `followups\wave3-2026-12-04\R-f107-evidence-verify-1204-r5\RESULT.md` (section 3 and section 5, first bullet) found the following items. All are fixed here; the module count stays 11.

1. **Module-entry links added:**
   - `core/f108_launcher.py` `__main__` (211) -> `serve(sys.argv[1])` (212) -> `launch_one` (207).
   - `core/f108_worker.py` `__main__` (125) -> `work(...)` (126) -> `_work(...)` (114) -> `run_one_step` (79).
2. **Six fixture-bound `m.run()` calls in `tests/test_continuous_cycle.py` added**, at 665, 714, 781, 793, 836 and 847. The fixture `run()` (594-598) wraps `run_one_continuous_cycle` and is yielded as `SimpleNamespace(run=run, ...)` (600-601). The autouse seam (35-40) routes `supervise` to `run_one_step`.
3. **Continuous-cycle error row:** `WITHHELD_AT_EXECUTE_RECHECK` is outside `_TERMINAL_OUTCOMES` (`continuous_cycle.py:220-226`), so the outer loop iterates again, up to `max_cycles`. Also corrected: `supervise` (:439) is reached through `_consume_active_handoff` (def 317, called at :310).
4. **Delta section:** the runtime/audit-close test is at `capabilities/tests/test_demo_harness.py:66-95`. Its insertion (+30, then +34 after 87aaf21:101) shifted every later AuditLog citation in that file; the census now has an old->new table.
5. **Extended link search.** The scanner now also lists:
   - every call in a `__main__` block of a census-relevant file;
   - every same-file wrapper of a driver call (by name or `<obj>.<name>()`);
   - every non-call reference to a driver or wrapper.
   The confirmed links are listed in "r6 link search" under "Indirect test drivers". No new caller module was found. (r6 called this search "exhaustive"; r7 withdraws that claim for test edges. See "Scanner limits and known unresolved routes".)

## Revision note (r5, 2026-12-04; supersedes r4 below)

Why: the independent check `followups\wave3-2026-12-04\R-f107-evidence-verify-1204-r4b\RESULT.md`, section 3, found three remaining items. All are fixed here; the module count stays 11.

1. **Two missing driver routes added:**
   - `capabilities/memory_documents_integration_harness.py` `main()` (174-184) -> `run_development_integration_harness(root)` (:178).
   - `core/continuous_cycle.py` outer loop `run_continuous_cycle` (470-511) -> `run_one_continuous_cycle(...)` (:501-505).
   Both rows are in the indirect-driver table.
2. **F-108 handling followed through for BLOCKED/ESCALATED and similar results:**
   - `run_one_step` returns these as `"dispatched": True, "status": <value>` (`route_entrypoint.py:562-575`).
   - The worker packages any returned route as `terminal` (`f108_worker.py:79-81`; legacy exceptions at 91-93).
   - The launcher's `reconcile_terminal` rejects any non-legacy route whose status is not `"dispatched"` (`f108_launcher.py:83-85`), and `launch_one` then marks the attempt `uncertain` (190-194).
   - The launcher row's verification requirement is now qualified. The legacy terminal branch (79-82) bypasses the intent-ledger check and the AuditLog verify/read (90-108). Also noted: at aec1c87, the containment verifier is `lambda _: False` (:183), so `reconcile_terminal` returns `False` at :88 before any AuditLog read.
3. **`tests/test_review_regressions.py` delta row made explicit:** its citations did **not** shift. The only insertion is at :287; lines 255 and 263 are unchanged.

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
7. **Module count unchanged at 11.** Reflection was already counted. No other non-test module constructs `Runtime()`, `MissionRunner(` or `AuditLog(`, or calls `run_step`/`run(`/`preflight(` on them (see "Search for other non-test callers").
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

## Direct AuditLog constructions and object uses (r8; exhaustive at aec1c87)

Every `AuditLog(...)` construction at aec1c87 (33 in code; the 2 other grep lines are docstrings, see the r8 note) and every use of the constructed object found by `census_scan_v2.py` object tracking. Use lines are aec1c87 line numbers. `->` means the object is passed on; `[in f]` means the use is inside the helper `f` that received it. Fixture consumers are summarized; full rows are in `census-lexical-aec1c87.md`, third table.

| Construction | Bound as | Uses (line, kind) |
|---|---|---|
| `core/bootstrap.py:75` | `self.audit` | 91 call .verify_chain |
| `core/f108_launcher.py:99` | `audit` | 101 call .verify_chain(); 103 call .reconstruct(); 108 call .close() |
| `tests/test_f108_proposal.py:317` | `audit` | 319 call .record_intent(); 321 call .record_authorization(); 322 call .record_outcome(); 324 call .close() |
| `tests/test_h0.py:25` | `log` | 29 call .record_intent(); 34 call .close() |
| `tests/test_h0.py:39` | `log` | 40 call ._checkpoint_lock() |
| `tests/test_h0.py:782` | `a` | 783 returned/yielded; 784 call .close(); fixture consumers: 21 uses in test functions taking the fixture parameter (see appendix) |
| `tests/test_h0.py:850` | `log` | 856 call .record_intent(); 864 call .verify_chain() |
| `tests/test_h0.py:891` | `log` | 892 call .record_intent(); 893 -> logs.append(...); 902 container logs[...].verify_chain |
| `tests/test_h0.py:908` | `log` | 910 call .record_intent(); 911 call .verify_chain(); 912 attr .conn; 913 call .verify_chain() |
| `tests/test_h0.py:919` | `log` | 920 call .record_intent(); 921 attr .conn; 922 call .verify_chain() |
| `tests/test_h0.py:926` | `log` | 928 call .record_intent(); 929 attr .conn; 930 attr .conn; 932 call .verify_chain() |
| `tests/test_h0.py:939` | `log` | 940 call .record_intent(); 941 attr .checkpoint_path; 943 call .verify_chain() |
| `tests/test_h0.py:950` | `log` | 952 call .record_intent(); 953 attr .checkpoint_path; 955 attr .checkpoint_path; 958 call .verify_chain(); 964 call .record_intent(); 965 attr .conn; 966 attr .checkpoint_path; 968 call .verify_chain() |
| `tests/test_h0.py:974` | `log` | 975 attr ._append_checkpoint; 975 bound method ._append_checkpoint -> append_checkpoint; 981 bound-call append_checkpoint() (= ._append_checkpoint); 984 -> monkeypatch.setattr(...); 986 call .record_intent(); 987 -> monkeypatch.setattr(...); 989 attr .conn; 990 call ._read_checkpoints(); 992 call .verify_chain(); 996 call .record_intent(); 998 attr .conn; 999 call ._read_checkpoints(); 1000 call .verify_chain() |
| `tests/test_h0.py:1006` | `log` | 1009 attr .checkpoint_path; 1011 call ._append_checkpoint(); 1013 call .record_intent(); 1015 call .record_intent(); 1017 call .record_intent(); 1020 call .record_intent(); 1022 call .verify_chain(); 1023 attr .conn |
| `tests/test_h0.py:1029` | `log` | 1030 call .record_intent(); 1033 call ._read_checkpoints(); 1034 call ._append_checkpoint(); 1035 call .record_intent(); 1038 call .verify_chain(); 1040 attr .conn |
| `tests/test_h0.py:1046` | `log` | 1047 call .record_intent(); 1048 call ._append_checkpoint(); 1049 call ._append_checkpoint(); 1051 call .verify_chain(); 1056 call .record_intent(); 1057 attr .conn; 1058 call ._read_checkpoints() |
| `tests/test_h0.py:1062` | `log` | 1063 call .record_intent(); 1064 call ._append_checkpoint(); 1065 call .record_intent(); 1067 call .record_intent(); 1068 attr .checkpoint_path; 1070 attr .checkpoint_path; 1073 call .verify_chain(); 1078 call .record_intent(); 1079 attr .conn; 1082 call ._read_checkpoints() |
| `tests/test_h0.py:1086` | `log` | 1087 call .record_intent(); 1088 attr .checkpoint_path; 1091 attr .checkpoint_path; 1094 call .verify_chain() |
| `tests/test_h0.py:1101` | `log` | 1102 call .record_intent(); 1109 attr .checkpoint_path; 1112 call .verify_chain() |
| `tests/test_h0.py:1121` | `log` | 1123 call .record_intent(); 1125 attr .conn; 1128 call .record_intent(); 1129 call .close() |
| `tests/test_h0.py:1132` | `restored` | 1133 call .verify_chain(); 1134 call .close() |
| `tests/test_h0.py:1143` | `log` | 1145 call .record_intent(); 1146 call .verify_chain(); 1147 call .close() |
| `tests/test_h0.py:1149` | `final` | 1150 call .verify_chain(); 1151 attr .checkpoint_path; 1153 call .close() |
| `tests/test_h0.py:1161` | `log` | 1164 call .record_intent(); 1165 call .verify_chain() |
| `tests/test_h0.py:1196` | `log` | 1197 call .verify_chain(); 1198 attr .conn; 1199 attr .checkpoint_path; 1201 call .close() |
| `tests/test_h0.py:1223` | `log` | 1224 call .record_intent(); 1225 call .verify_chain(); 1226 attr .checkpoint_path; 1228 call .close() |
| `tests/test_objection.py:287` | `audit` | 277 call .record_intent() [in _dispatch (via submit)]; 277 call .record_intent() [in _dispatch]; 278 call .record_authorization() [in _dispatch (via submit)]; 278 call .record_authorization() [in _dispatch]; 280 call .record_outcome() [in _dispatch]; 280 call .record_outcome() [in _dispatch (via submit)]; 281 call .reconstruct() [in _dispatch (via submit)]; 281 call .reconstruct() [in _dispatch]; 288 -> _dispatch(...); 304 -> pool.submit(...); 311 call .verify_chain(); 312 call .close() |
| `tests/test_objection.py:316` | `audit` | 317 attr .db_path; 318 attr .db_path; 319 attr .db_path; 320 attr ._append_lock; 321 attr ._checkpoint_lock_path; 322 attr ._append_lock; 322 call ._checkpoint_lock(); 323 attr .conn; 328 attr .conn; 330 call .close() |
| `tests/test_objection.py:334` | `audit` | 277 call .record_intent() [in _dispatch]; 278 call .record_authorization() [in _dispatch]; 280 call .record_outcome() [in _dispatch]; 281 call .reconstruct() [in _dispatch]; 344 -> _dispatch(...); 346 call .close(); 354 call .verify_chain(); 355 call .verify_chain(); 358 call .close() |
| `tests/test_patch.py:1134` | `log` | 1135 returned/yielded; 1136 call .close(); fixture consumers: 14 uses in test functions taking the fixture parameter (see appendix) |
| `tests/test_review_regressions.py:240` | `writer` | 244 attr ._append_checkpoint; 244 bound method ._append_checkpoint -> original; 247 bound-call original() (= ._append_checkpoint); 251 assigns ._append_checkpoint (replaced); 255 call .record_intent(); 257 call .close(); 260 attr .db_path; 282 call .close() |
| `tests/test_review_regressions.py:260` | `reader` | 263 call .verify_chain(); 265 call .close() |

Uses not tied to one construction:
- **Runtime.audit, production** (the object built at `bootstrap.py:75`): `bootstrap.py:91` (`self.audit.verify_chain`), `bootstrap.py:187`, `mission_runner.py:1379, 1382, 1461, 1482, 1713, 1767, 1794`, `demo_harness.py:580`, `memory_documents_integration_harness.py:130` (`.conn`), `:150`, `:169`, `reflection.py:114`. This is the same set as the production tables above.
- **Runtime.audit, tests:** listed in the appendix third table (`Runtime.audit ...` rows).
- **Class attribute:** `tests/test_h0.py:1107` `AuditLog._hash(...)` (fabricated-checkpoint test; a static hash helper, no instance).
- **Bound originals replaced and called:**
  - `tests/test_h0.py:975` `append_checkpoint = log._append_checkpoint`, called at 981 inside the crash injection, with `monkeypatch.setattr(log, ...)` at 984 and 987.
  - `tests/test_review_regressions.py:244` `original = writer._append_checkpoint`, called at 247 inside `pause`, with the instance attribute replaced at 251.
- **Private-attribute uses** (not public API) are in tests only:
  - `tests/test_objection.py:316-330`: `.db_path` 317-319, `._append_lock` 320 and 322, `._checkpoint_lock_path` 321, `._checkpoint_lock()` 322, `.conn` 323 and 328.
  - `tests/test_h0.py`: `._checkpoint_lock()` 40; `._append_checkpoint` / `._read_checkpoints` at 975-999 and 1011-1082; `.checkpoint_path` at many sites; `.conn` at many sites.
  - `tests/test_review_regressions.py:244-251`.

  Production code uses only the public API (`record_*`, `verify_chain`, `reconstruct`, `close`) plus `.conn` in the memory/documents harness (:130).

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
| `core/f108_worker.py` | Module entry (spawned by the launcher as `python -m core.f108_worker <data_dir> <attempt_id>`): `if __name__ == "__main__":` (125) -> `work(sys.argv[1], sys.argv[2])` (126) -> `work()` (106-122) -> `_work(data_dir, attempt_id)` (114) -> `run_one_step(...)` at :79, after `assert_release()` (77-78) | A **returned** route dict is packaged as `status="terminal"` with `result={"request_digest", "route"}` (79-81). This includes a `BLOCKED`/`ESCALATED`/`DENIED`/`FAILED`/`SKIPPED` StepOutcome, which `run_one_step` returns as `"dispatched": True, "status": outcome.status.value` (`route_entrypoint.py:562-575`). `UncertainDispatch` gives `uncertain` (82-84). A legacy exception (`SystemHalted`, `InvalidId`, `ClaimReconciled`, `RecordRecoveryRetryExhausted`, `RecoveryAuthorizerUnavailable`; `legacy_cli_exception` 24-43) gives `terminal` with a `legacy_exception` route (91-93). Any other `BaseException` (audit `sqlite3.Error`, `RuntimeError`, the patched `AuditWriteError`) gives `uncertain`, `"worker exception: <Type>"` (85-90). |
| `core/f108_launcher.py` (**NEW row** in r3) | Module entry `if __name__ == "__main__":` (211) -> `serve(sys.argv[1])` (212) -> `serve` (197-208) -> `launch_one(...)` (207; def 120) -> `Popen(... "-m", "core.f108_worker" ...)` (140-141). On Windows (`os.name == "nt"`) no worker is created: `not_dispatched` (133-138). | `OSError` at spawn gives `uncertain` (144-146). After the worker exits: a non-empty group, no result or a state other than `go` gives `uncertain` (190-192), and any `reconcile_terminal` failure gives `uncertain` (193-194).<br>`reconcile_terminal` (61-117) needs an authenticated `terminal` record (72-75). It then branches on the route:<br>- **Non-legacy route:** accepted only if `status == "dispatched"` with a matching `step_id` and a string `correlation_id` (83-85). So a worker-packaged `blocked`/`escalated`/`denied`/`failed`/`skipped` route is **rejected, and the attempt is marked `uncertain`**, not terminal. For an accepted non-legacy route, promotion further requires a COMPLETED intent (90-98), an intact `verify_chain` (101) and a `SUCCEEDED` `reconstruct` with a matching intent (103-106).<br>- **Legacy route** (`status == "legacy_exception"`, `cli_exit` 4-8, string `error`; 79-82): skips the `if not legacy:` block (90-108). **It bypasses the intent-ledger check and the AuditLog verify/read entirely.** So the "verify_chain intact + SUCCEEDED" requirement applies to non-legacy routes only.<br>Both branches also need `proc.poll() == 0`, an empty group (86-87) and `containment_verifier(proc)` (88). At aec1c87, `launch_one` passes `contained = lambda _: False` (183) because the cgroup verifier is "intentionally absent pending platform evidence" (181-182). `reconcile_terminal` therefore returns `False` at :88 before reaching the AuditLog read, and every launched attempt ends `uncertain` (observed by code reading, not by running). |
| `core/f108_supervision.py` | `supervise`: `Runtime()` if `rt is None` (204-206), `preflight` (207), admits a `requested` attempt (219-221), polls the attempt row (226-240) | `uncertain` state returns `uncertain(...)` (233-235). A non-fresh prior attempt gives `escalated` with `attempt_id` (222-225). |
| `core/continuous_cycle.py` (A5 section 6; implementation authorized, not activated) | Outer loop `run_continuous_cycle` (470-511) calls `run_one_continuous_cycle(...)` at :501-505 once per cycle until a terminal `CycleOutcome` or `max_cycles` (499-510). `run_one_continuous_cycle` (240) runs `rt.preflight()` (:280), then `return _consume_active_handoff(...)` (:310), and `_consume_active_handoff` (def 317) calls `supervise(payload, rt)` (:439). (r5 and earlier placed :439 directly in `run_one_continuous_cycle`.) | `uncertain`, or `escalated` with `attempt_id` (441-442), gives `WITHHELD_AT_EXECUTE_RECHECK` (443-449). **No persistent admission hold, latch or kill-switch trip.** **`WITHHELD_AT_EXECUTE_RECHECK` is not in `_TERMINAL_OUTCOMES`** (`continuous_cycle.py:220-226`: only `PREFLIGHT_REFUSED`, `STOPPED`, `MALFORMED_HANDOFF`). So the outer loop (`run_continuous_cycle` 499-510) does not stop on it: it iterates again (bounded only by `max_cycles`; `None` means unbounded) and calls `run_one_continuous_cycle` again. That later cycle's `supervise` then meets the prior attempt as non-fresh, which gives `escalated` with `attempt_id` (`f108_supervision.py:222-225`) and so `WITHHELD_AT_EXECUTE_RECHECK` again (this is what `tests/test_spawn_boundary_integration.py:211-218` asserts for two direct calls). Nothing durable stops the loop except `max_cycles` or a terminal outcome such as a preflight refusal. Relevant to review question 4 and B21-4(d), as in r2. |
| `capabilities/demo_harness.py` | `run_project` (123-150): `MissionRunner` :143, `runner.run(steps)` :147. Called by every demo (185, 200, 223, 277, 302, 354, 369, 380, 406, 417, 458, 495, 522, 532) from `main` (549-556). | `run()` (`mission_runner.py:709-743`) has no handler of its own. Each step goes through `run_step` (:737), whose handler (898-930) decides:<br>- **Before admission:** a write failure goes to `_refuse()` (922), which attempts an AUTHORIZATION-deny write and returns `BLOCKED` if it succeeds.<br>- **After admission** (`intent_recorded`): it returns `ESCALATED` with no further write (904-921).<br>- **Propagates out of `run()` to the harness:** post-dispatch failures (899-903), a failed `_refuse()` write, and `SystemHalted`/`AutonomyViolation`/`ScopeViolation` (892-897).<br>`ledger.close()` runs in `finally` (148-149). Development harness only. |
| `capabilities/memory_documents_integration_harness.py` | `main()` (174-184; `__main__` at 187-188) -> `run_development_integration_harness(root)` at :178 -> `build_throwaway_runtime` :80, `preflight` :81, `MissionRunner(...).run(plan)` at :97-103 and the replay at :142-148, `verify_chain` :150 | Same `run_step` handling as the demo row: pre-dispatch failures give `BLOCKED` (via `_refuse`) or `ESCALATED`. Post-dispatch and halt failures propagate to the harness caller. Development harness only. |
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

## Search for other non-test callers (task C; exhaustive for non-test modules and production paths)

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
| `tests/test_spawn_boundary_integration.py` | `f108_worker.work` 89, 184.<br>`launcher.launch_one` 109, 199, inside the `launch_requested()` helpers (def 102 and its second copy), run as `threading.Thread(target=launch_requested)` at 115 and 205.<br>`route_entrypoint.main` 117; `supervise` 133.<br>The wrapper `def one(): return run_one_continuous_cycle(...)` (207-210) is called at **211, 217** (two cycles, both asserted `WITHHELD_AT_EXECUTE_RECHECK`). | no |
| `tests/test_f108_proposal.py` | `supervise` 55, 63, 117, 329, 378; `route_entrypoint.main` 130, 176; `f108_worker.work` 166, 361; `launch_one` 274; `reconcile_terminal` 305, 307, 308, 316, 325, 370, 372 | yes |
| `tests/test_f108_recovery_proposal.py` | The wrapper `assert_blocked()` (def 46, calls `supervise` at 47) is called at 72, 94, 113, 132, 153, 179. `supervise` 159; subprocess `-c "from core.f108_worker import work"` 58, 103, 122, 141; `-m core.f108_worker` 169 | no |
| `tests/test_cp13_proposal.py` | `run_one_step` 59, 65; `route_entrypoint.main` 72, 97 | no |
| `tests/test_route_entrypoint.py` | `run_one_step` 36, 215, 246, 265, 280, 298, 324 (+15 more); `Runtime()` 100, 397, 928; `preflight` 110, 207; `-m core.route_entrypoint` 231, 612, 627, 636; `main` 707, 723, 745 | yes |
| `tests/test_continuous_cycle.py` | **Autouse fixture seam** (35-40): `monkeypatch.setattr(cycle, "supervise", lambda payload, rt: cycle.run_one_step(payload, rt))`. In every test of this file, supervision therefore runs `route_entrypoint.run_one_step` in-process (real `MissionRunner` writers), not the F-108 worker.<br>`Runtime()` 111, 944; `preflight` 124, 237; `run_one_continuous_cycle` 246, 262, 277, 292, 316, 344 (+9 more); `run_continuous_cycle` 383, 401, 419, 453, 1104.<br>**Fixture-bound driver (r6):** the fixture's `def run(): return run_one_continuous_cycle(...)` (594-598) is yielded as `SimpleNamespace(run=run, ...)` (600-601). It is called as `m.run()` at **665, 714, 781, 793, 836, 847** (6 sites), and those tests assert real audit rows.<br>`simulate_hardened_preflight(rt)` wrapper (def 114, calls `rt.preflight`) is called 16 times (first 255).<br>`_authorized_rt_for` (def 936, builds `Runtime()`) is called at 1038.<br>`@pytest.mark.parametrize("driver", [run_one_continuous_cycle, run_continuous_cycle])` (1119) calls `driver(...)` at 1122. It raises `TypeError` for the missing keyword before any work, so it has no AuditLog reach. | yes |
| `tests/test_reconciliation_scheduler.py` | `Runtime()` 229, 446; `run_one_sweep` 254, 305, 336, 373, 390 (reaches preflight :129); `MissionRunner`/`run_step` 477/486, 506/515, 540/549 | no |
| `tests/test_a4_recovery_integration.py` | `Runtime()` 66, 73; `MissionRunner`/`run_step` 189/194, 209/218, 239/246, 268/275, 295/300, 321/326 (+5 more pairs) | no |
| `tests/test_codex_cli_dispatcher.py` | `Runtime()` 470; `MissionRunner` 479; `run_step` 486 | yes |
| `tests/test_bootstrap.py` | `Runtime()` 51, 203, 213, 239, 255, 279 (+6 more); `preflight` 83, 95, 105, 119, 130, 146 (+11 more); `bootstrap.main` 338, 351, 363, 372, 400, 413 | yes |
| `tests/test_mission_runner.py` | `Runtime()` 28 sites (first 75); `MissionRunner(` 88 sites (first 153); `.run(` 69; `.run_step(` 14 (first 768) | yes |

Coverage (scanner output, not a proof of every transitive test-helper edge): the scanner parsed every test `*.py`, including the support modules `tests/cp13_test_support.py` and `tests/_a1_cycle_worker.py`/`_a2_plan_worker.py`/`_a3_execute_worker.py`, for calls to `run_project`, `MissionRunner(...)`, `.run`/`.run_step`, `launch_one`/`serve`/`reconcile_terminal`, `supervise`, `Runtime()`, `.preflight`, `run_one_step`, `route_entrypoint`/`bootstrap`/`reconciliation_sweep` `main`, `f108_worker.work`, the continuous-cycle entry points, the harness entry points, and subprocess launches of census modules. No support module has a driver call. Three string-only hits in an earlier scanner draft (module-name lists in `tests/test_observation_sources.py:379`, `tests/test_resource_kind_constraint.py:247`, `tests/test_tool_registry.py:76`, which are forbidden-import checks) were false positives. The final scanner excludes them by requiring a preceding `"-m"`.

**r6 link search.** The scanner was extended to list four more kinds of link, in production and tests:
- every call inside an `if __name__ == "__main__":` block of a census-relevant file;
- every **wrapper**: a function in the same file whose body makes a driver call, when it is called by name or as `<obj>.<name>()`, which catches fixture-bound drivers such as `m.run()`;
- every non-call **reference** to a driver function or wrapper (parametrize lists, `run=run`, `Thread(target=...)`, fixture-parameter uses);
- `serve`/`_work` calls.

Confirmed links beyond the earlier lists (all now in the tables above):
- **Production module entries:**
  - `bootstrap.py:208` → `main` (163) → `rt.preflight` (190).
  - `route_entrypoint.py:664` → `main` (578) → `supervise` (591).
  - `reconciliation_sweep.py:190` → `main` (182) → `Runtime()` (183) / `run_one_sweep` (184).
  - `f108_launcher.py:212` → `serve` → `launch_one` (207).
  - `f108_worker.py:126` → `work` → `_work` (114).
  - `demo_harness.py:590` → `main` (541).
  - `memory_documents_integration_harness.py:188` → `main` (174) → :178.
- **Production wrappers:**
  - `demo_harness.main` (549-556) → each `demo_*` function → `run_project`.
  - `reflection.py:97,100` → `_run_one_mission` (47) → `run_project` (73).
  - `continuous_cycle.py:310` → `_consume_active_handoff` (317) → `supervise` (439).
- **Test wrappers / fixtures:**
  - `test_continuous_cycle.py` `m.run()` ×6 and the autouse seam (35-40).
  - `test_spawn_boundary_integration.py` `one()` 211, 217 and the `launch_requested` threads 115, 205.
  - `test_f108_recovery_proposal.py` `assert_blocked()` ×6.
  - `test_bootstrap.py` `nominal_preflight()` (def 49, builds `Runtime()`), called 11 times (first 83).
  - `test_reconciliation_scheduler.py` `_fake_rt()` (def 212) at 233, 274, 322, 359, and `_real_rt_and_ledger()` (def 429) at 471, 500, 528.
  - `test_route_entrypoint.py` `simulate_hardened_preflight()` (def 103) ×20 and `_authorized_rt_for()` (def 391) at 427, 492, 779, 909.
  - Fixture-parameter runtimes `rt`/`authorized_rt`/`integrated_runtime` in `test_mission_runner.py`, `test_a4_recovery_integration.py`, `test_continuous_cycle.py`, `test_route_entrypoint.py` and `test_memory_documents_mission_integration.py`.

`tests/_a1_cycle_worker.py:95` (`__main__` → `main`) was checked and has no census driver call. No new caller module was found; the count stays 11. The full rows are in the appendix. Wrapper rows match by function name, so for example most `test_mission_runner.py` "wrapper run()" rows are `MissionRunner.run` calls, which are listed separately anyway.

## Helper-invocation edges into direct AuditLog test helpers (r7)

These are the routes by which tests run their AuditLog-calling helpers directly, through a thread or process pool, or through `Thread`/`Process` targets. Each line was confirmed at aec1c87. The scanner reports these as `AuditLog-helper call` and `helper-invocation ... [resolved]` rows.

| Test file | Helper (AuditLog calls inside) | Invocations |
|---|---|---|
| `tests/test_objection.py` | `_dispatch(log, cid)` (275-282: `record_intent` 277, `record_authorization` 278, `record_outcome` 280, `reconstruct` 281) | **Direct:** `_dispatch(audit, "baseline")` at 288. **Pool:** `pool.submit(_dispatch, audit, "alongside")` at 304 (`ThreadPoolExecutor(max_workers=2)` 300), run while an `ObjectionLog` checkpoint append is stalled. |
| `tests/test_objection.py` | `writer(index)` (337-346: even indexes call `_dispatch(audit, ...)` at 344; `audit.close()` at 346) | `pool.submit(writer, index)` for 8 workers at 349 (`ThreadPoolExecutor(max_workers=8)` 348). Then `audit.verify_chain()` at 354-355 (180 rows). |
| `tests/test_review_regressions.py` | `append()` (253-257: `writer.record_intent` 255, `writer.close` 257); `verify()` (259-265: `reader = AuditLog(...)` 260, `reader.verify_chain()` 263, `close` 265) | `pool.submit(append)` at 269 and `pool.submit(verify)` at 271 (`ThreadPoolExecutor(max_workers=2)` 268). `writer._append_checkpoint` is replaced by `pause` (246-251) to hold the writer after its checkpoint write. |
| `tests/test_h0.py` | `_audit_process_writer(db_path, count, results)` (24-35: `AuditLog(db_path)` 25, `record_intent` 29, `close` 34) | `ctx.Process(target=_audit_process_writer, ...)` at 1178-1181, inside the list at 1177-1183 (spawn context, 1172; 4 processes; start 1185-1186; join 1187-1188). Then `verify_chain` at 1197. |
| `tests/test_h0.py` | `_hold_checkpoint_lock(db_path, ready)` (38-42: `AuditLog(db_path)` 39, `with log._checkpoint_lock()` 40; sleeps 60 s) | **Separate checkpoint-lock holder process:** `ctx.Process(target=_hold_checkpoint_lock, ...)` at 1215 (spawn context 1212), started at 1216 and terminated at 1219 to test that an abandoned lock does not wedge writers. |
| `tests/test_h0.py` | `writer(i)` (853-858: `log.record_intent` 856) | `threading.Thread(target=writer, args=(i,))` ×4 at 860 (start 861, join 862). Then `verify_chain` at 864. |
| `tests/test_h0.py` | `initializer()` (888-895: `AuditLog(db_path)` 891, `record_intent` 892) | `threading.Thread(target=initializer)` ×`worker_count` at 897 (barrier 886; start/join 898-899). Then `logs[0].verify_chain()` at 902. |

Other `[resolved]` helper-invocation rows that reach driver paths rather than AuditLog helpers:
- `tests/test_spawn_boundary_integration.py:85,180` (`Thread(target=self._run / self._work)`) and `:115,205` (`launch_requested`).
- `tests/test_continuous_cycle.py:500` and `tests/test_mission_runner.py:1706,1760` (`Thread(target=worker)`).
- `tests/test_mission_runner.py:2156` (`map(run, ...)`).
- `tests/test_a1_objective_selection.py:651,991` (`_race`). This is a false positive: it matches `DecisionLedger.reconstruct`.

## Downstream handling of BLOCKED / ESCALATED (r7)

This section follows a pre-dispatch audit-write failure that `run_step` converts into `BLOCKED` (via `_refuse`) or `ESCALATED` (`mission_runner.py:898-930`).
- **`MissionRunner.run()` stops the current plan on either status.** After each step, `run()` calls `self._next_index(step, index, outcome, len(steps))` (739). `_next_index` returns `None` for `DENIED`, `BLOCKED` or `ESCALATED` (833-834: "A refused step takes its dependents with it"), and `run()` breaks (740-741) and returns `self.report()` (743). The remaining steps of that plan are not run. Nothing persistent is set: a later `run()` or a later plan is not blocked by this.
- **Production `/route` path:** the route returns the status (`route_entrypoint.py:562-575`). The worker records it as terminal (`f108_worker.py:79-81`), and the launcher rejects it and marks the attempt `uncertain` (`f108_launcher.py:83-85, 193-194`). See the F-108 rows above.
- **`capabilities/memory_documents_integration_harness.py`:** asserts every outcome is `DISPATCHED` (104-106) on the first run and `SKIPPED` on the replay (149). It also asserts the three audit rows per step (135-139) and `verify_chain` intact with 9 rows (150-151). A `BLOCKED` or `ESCALATED` outcome therefore makes the harness fail with `AssertionError`, after `run()` has already stopped the plan. No hold is set.
- **`capabilities/reflection.py`:** `_run_one_mission` takes the final outcome's status (`report.outcomes[-1].status`, 74) and sets `reported_success = final_status == StepStatus.DISPATCHED` (75). So `BLOCKED`/`ESCALATED` become `reported_success = False`. The result `reported_success == content_is_correct` (78) is a boolean ground-truth match, recorded as evidence by `rule.record_outcome(ARM_..., matched, now)` (98, 101). The loops (96-101) then **proceed to the next mission** on the same throwaway runtime. An audit-write failure is thus consumed as a "mismatch/match" data point, not as an admission hold.
- **`capabilities/demo_harness.py`:** each `demo_*` asserts its expected statuses on the returned report. A `BLOCKED`/`ESCALATED` that a demo did not expect fails that demo's assertion, and `main` (549-556) stops at the first failure. Not traced per demo.
- **Relevance to the review question** about whether callers consume a writer failure as an admission hold: no caller listed here persists one. `run()` stops only the current plan, the harnesses assert or record a boolean, and the continuous cycle can iterate again (see the continuous-cycle row).

## Scanner limits and known unresolved routes (r7)

Per Council `COUNCIL-f107-packet-disposition-1204-r1` ("Caller census standard"), this census claims to be **exhaustive at aec1c87 only for** three things:
- direct `AuditLog` sites;
- non-test modules that reach them (11);
- production paths whose handling of a write, verify, read, failure or uncertain result could affect admission, dispatch, reconciliation or recovery.

**For indirect test drivers it does not claim exhaustiveness.** It publishes reproducible scanner output (`census_scan_v2.py`, run with `python -I`, and `census-lexical-aec1c87.md`) plus the known real routes listed above, including the r6 findings and the r7 helper edges.

Known scanner limits:
1. **Name matches can hit unrelated receivers.** Method-name rules (`record_outcome`, `reconstruct`, `verify_chain`, `.run`, wrapper names) also match `RuleEvidence.record_outcome`, `DecisionLedger.reconstruct`, `ObjectionLog.verify_chain`, `MissionRunner.run`, and so on. Examples: the `AuditLog-helper` rows for `tests/test_campaign_registration.py` `_decision_ledger_truth` and `core/a5_gate.py` `is_objective_claimed`, and the helper-invocation row for `test_a1_objective_selection.py` `_race`. Rows marked `possible-FP`, wrapper rows and `reference` rows need a manual read.
2. **Fixtures can substitute fakes.** A listed driver call may run against a stub dispatcher, a fake runtime (`test_reconciliation_scheduler.py` `_fake_rt`), a monkeypatched `supervise` (the `test_continuous_cycle.py` seam, 35-40) or a stubbed `work`/`_work`. A row proves that the test calls the entry point, not that it reaches a real AuditLog write.
3. **Dynamic bindings and callbacks escape static detection.** Not resolved:
   - callables stored in containers or attributes and invoked later;
   - `getattr`/`importlib` dispatch;
   - pytest fixture injection by parameter name (only approximated by `reference` rows);
   - cross-file helpers. Wrapper and helper detection is same-file only, so a helper imported from `tests/cp13_test_support.py` is not followed.
   - more than one level of indirection through objects (for example `Thread(target=self._run)` is listed but `self._run`'s body is not followed);
   - subprocess code built at run time.

   **Direct-site completeness despite these limits (r8):** every AuditLog object originates at one of the 33 constructions, so all of them are tracked. An object that leaves its scope does so in one of four ways, each handled:
   - **Runtime.audit:** every `<expr>.audit.<attr>` is reported wherever it occurs.
   - **Fixtures:** followed into same-file consumers. No conftest or cross-file fixture constructs AuditLog.
   - **Same-file helpers / `submit` targets:** the receiving parameter is followed.
   - **Containers:** followed.

   The remaining gap: if a test passed an AuditLog object to a cross-file function or stored it for `getattr` dispatch, uses inside that function would not be tracked. The 35/35 reconciliation found no construction whose object is passed to a cross-file function. Every `-> ...` passing-on row targets a same-file helper, `monkeypatch.setattr`, a pool `submit`, or `logs.append`.
4. **Known unresolved rows listed by the scanner** as `helper-invocation ... [unresolved]`, read and judged not to reach AuditLog:
   - `tests/test_objection.py:157,301,326,474,494` (`ObjectionLog` paths);
   - `tests/test_patch.py:268,314,667,1001,1038` (guard and contention workers);
   - `tests/test_review_regressions.py:150,226,311,366` (HTTP servers, `reserve`);
   - and the rows in `test_a0`, `test_a1`, `test_a2`, `test_a5_gate`, `test_campaign_registration`, `test_coordinator`, `test_decision_ledger_concurrency`, `test_f108_recovery_proposal` and `test_reconciliation_scheduler`.

   These were judged from the target names. Only the first three groups were opened.
5. Under the Council standard, an additional test-only wrapper edge found later is a correction. It blocks handoff only if it exposes a missing direct site, changes module-level reach, or materially changes how the review evidence is read.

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
| `capabilities/tests/test_demo_harness.py` | +34/-0 (2) | **Added runtime/audit-close test:** `test_demo_opt_in_does_not_leak_into_the_process_environment` at aec1c87 :66-95 (hunk `@@ -65,0 +66,30 @@`). It builds a throwaway runtime with `build_throwaway_runtime(root)` at :80 and calls `rt.audit.close()` at :90. It does not call `run_project` or a writer. A second hunk `@@ -101,0 +132,4 @@` adds two error-text assertions. **The insertion shifted every later AuditLog citation in this file:** lines after 87aaf21:65 move +30, and lines after 87aaf21:101 move +34. Each line was re-read at aec1c87. Old -> new: `close` 104->138; `conn.execute` 134->168; `reconstruct` 143->177; `close` 147->181; `conn.execute` 169->203; `close` 179->213; `conn.execute` 219->253; `close` 233->267; `conn.execute` 260->294; `video_rows = ...conn.execute` 281->315; `close` 298->332. The new test adds one more `close`, at :90.<br>The driver citations in this file shifted the same way: `build_throwaway_runtime` is now at 80 (new), 99, 157, 191, 238, 281, and `run_project` at 124, 165, 199, 250, 291, 311. `main()` at :45 is before both hunks and is unchanged. The AuditLog call text is unchanged; only the line numbers moved. |
| `tests/test_objection.py` | +92/-3 (0) | Hunks: +1 at :6 (import), :19-20 rewritten (the `from core.audit_log import ActionStatus, AuditLog, Phase` line moves 18->19), +88 ObjectionLog tests inserted at aec1c87 :187-274, and :428->:517 changed (forbidden-module test). **Shifted AuditLog citations:** `_dispatch(log, cid)` 186->275; `AuditLog(...)` 198->287, 227->316, 245->334. The r2 co-existence range 198-269 is 287-358 at aec1c87. None of the AuditLog lines' content changed. |
| `tests/test_review_regressions.py` | +1/-0 (0) | **No AuditLog citation shifted.** The only insertion is one line at aec1c87 :287 (`@@ -286,0 +287 @@`), after the AuditLog test. The v1-missed lines 255 (`writer.record_intent`) and 263 (`reader.verify_chain`) are identical at both pins. (The r4 hand-off message wrongly listed this file among the shifted ones; the census text itself did not.) |
| `tests/test_f108_proposal.py` | +6/-4 (0) | Shared test clock in `test_launcher_kills_process_group_on_cleanup` (hunks at :244 and :246; commit `4d976b7`). **Shifted AuditLog citations +2:** the real-AuditLog `reconcile_terminal` lines (r2/B3-b cited 280, 315) are at aec1c87 282, 317 (with 319, 321, 322, 324). Their content is unchanged. |
| `tests/test_patch.py` | +14/-0 (0) | +1 import at :5 and +13 at aec1c87 :418-430 (plan-depth test). AuditLog test lines shift +1 (after :4) or +14 (after :416). Example: 1120->1134. Their content is unchanged. |
| `tests/test_h0.py`, `tests/test_mission_runner.py`, `tests/test_route_entrypoint.py`, `tests/test_continuous_cycle.py`, `tests/test_bootstrap.py`, `tests/test_codex_cli_dispatcher.py`, `capabilities/tests/test_memory_documents_mission_integration.py`, `capabilities/tests/test_reflection_integration_evidence.py`, `capabilities/tests/test_reflection.py`, `tests/test_spawn_boundary_integration.py`, `tests/test_f108_recovery_proposal.py`, `tests/test_cp13_proposal.py`, `tests/test_reconciliation_scheduler.py`, `tests/test_a4_recovery_integration.py` | 0 | Byte-identical at both pins (hash comparison). Their citations carry over. |
| `tests/test_campaign_state.py`, `tests/test_persistent_recovery_guard.py`, `tests/test_a2_bounded_planning.py`, `capabilities/tests/test_{local_dispatcher,cross_device_sync,image_understanding}.py` | various (0) | No row affected. |
| Added tests: `tests/test_fable_periph_{path_containment,research_ssrf,scope_guard,interpreter_trace,capabilities_validation}.py`, `tests/test_identity.py`, `tests/test_f016_bootstrap_repro.py`, `tests/test_f092_unauth_drain.py`, `tests/test_rendered_lessons.py`, `capabilities/tests/test_scheduling_demo.py`, `capabilities/tests/test_capability_h0_disclosures.py` | new | None has a direct-confidence AuditLog site or a driver construct (v2 scanner). |

Only `demo_harness.py` changes production/harness census rows, and only their line numbers.

## Not verified here

- Behaviour was established by reading code, not by running it. No tests were run for this census.
- Deployment units outside `01-CORE-ENGINE/` (systemd units described in `HARDWARE_RUNBOOK.md`) were not checked for additional entry points.

## r8 correction (after independent verification R-f107-evidence-verify-1204-r8c)
- Class-level reference not listed earlier: `tests/test_h0.py:818` `assert not hasattr(AuditLog, banned)` checks that banned methods are absent from the class (not a construction, not a method call).
