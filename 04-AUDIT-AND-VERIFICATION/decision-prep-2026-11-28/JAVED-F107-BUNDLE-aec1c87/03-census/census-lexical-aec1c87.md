# Lexical/AST appendix: AuditLog call sites at aec1c87 (r8)

r8 (2026-12-04, after R-f107-evidence-verify-1204-r7): new third table **AuditLog object uses**. For every `AuditLog(...)` construction the bound name or attribute target is followed in its scope (closures included) until rebound, and every use is listed: public and private attribute access or call (`conn`, `db_path`, `checkpoint_path`, `_append_lock`, `_checkpoint_lock()`, `_checkpoint_lock_path`, `_append_checkpoint`, `_read_checkpoints`, ...), instance-attribute replacement, bound methods and their later calls (`original = writer._append_checkpoint` -> `original(...)`), passing-on (with the receiving parameter of a same-file helper or `submit` target followed), aliasing, containers (`logs.append(log)` -> `logs[0].verify_chain()`), return/yield, and pytest fixtures that yield an AuditLog (followed into every same-file test taking the fixture parameter). Also listed: every `<expr>.audit.<attr>` use (Runtime.audit) and every `AuditLog.<attr>` class use (`AuditLog._hash`). Reconciliation against the 35 `AuditLog(` grep lines: 33 code constructions found; the other 2 (`core/audit_log.py:157`, `tests/test_h0.py:870`) are docstring text.

r7 (2026-12-04, per Council `COUNCIL-f107-packet-disposition-1204-r1` and R-f107-evidence-verify-1204-r6): the driver table also lists (a) `AuditLog-helper call` rows: direct calls of a same-file function whose body constructs AuditLog or calls an AuditLog-specific method (transitively within the file), e.g. `tests/test_objection.py:288,344` `_dispatch`; (b) `helper-invocation` rows: callables handed to `submit`/`map`/`apply_async`/`run_in_executor`/`Thread(target=)`/`Process(target=)`/`Timer(target=)`, tagged `[resolved]` when the callable is such a helper, a driver wrapper, a driver function or an AuditLog/driver method, else `[unresolved]` (listed only in files with other rows). The `AuditLog-helper` rule matches method names on any receiver, so it also flags helpers around `DecisionLedger.reconstruct` (for example `tests/test_campaign_registration.py` `_decision_ledger_truth`, `core/a5_gate.py` `is_objective_claimed`): those are false positives. **This appendix is reproducible scanner output, not a proof of every transitive test-helper edge** (see the census section 'Scanner limits and known unresolved routes').

r6 (2026-12-04, after R-f107-evidence-verify-1204-r5): the driver table also lists (a) every call inside an `if __name__ == "__main__":` block of a census-relevant file (for example `f108_launcher.py:212` -> `serve`, `f108_worker.py:126` -> `work`); (b) `serve`/`_work` calls (`f108_worker.py:114` `work` -> `_work`); (c) **wrapper** calls: a def in the same file whose body makes a driver call, called by name or as `<obj>.<name>()` (for example the `test_continuous_cycle.py` fixture `run()` at :594 bound as `m.run`); (d) non-call **references** to driver functions or wrappers (parametrize lists, `run=run`, `threading.Thread(target=...)`, fixture-parameter uses). Wrapper and reference rows are lexical and noisy by design: a wrapper is matched by function name only (for example `test_mission_runner.py`'s `run()` rows mostly are `MissionRunner.run`), and `reference rt` rows are uses of a fixture parameter whose fixture builds `Runtime()`. They are listed so that no binding is skipped; the census text gives the confirmed links.

r5 (2026-12-04, after R-f107-evidence-verify-1204-r4b): same-module calls of census entry points (`run_development_integration_harness`, `run_one_continuous_cycle`, `run_continuous_cycle`, `run_reflection_cycle`, `launch_one`, `reconcile_terminal`, `run_one_sweep`) are now listed too.

r4 (2026-12-04, after independent check R-f107-evidence-verify-1204-r3): the second table now also lists indirect-driver calls in TESTS and production. These are calls to functions imported (alias-aware) from census modules (launcher `launch_one`/`serve`/`reconcile_terminal`, worker `work`/`_work`, route/bootstrap/sweep `main`, `run_one_step`, `run_one_sweep`, continuous-cycle and harness entry points), plus `"-m", "<census module>"` subprocess launches and `-c` code strings importing a census module. Driver rows are lexical: a call may target an injected fake.

Status: NON-INDEPENDENT, prepared by Claude (the coding assistant); needs independent verification.

- Tree: `D:\jarvis-work\f107-b3a-aec1c87\unpatched\01-CORE-ENGINE` (clean `git archive` of `aec1c878fde45c68620283d60f312f44b1f5aeeb`; `__pycache__` directories left by the evidence test runs are excluded). `core/audit_log.py` itself is excluded.
- Generator: `census\census_scan_v2.py` (sha256 `6088cbed11d6790768d89ebdfde58490fefba3e87bd0fb5f5dbf2a744ee3f72f`), run as `python -I census_scan_v2.py <tree>`. It replaces `f107-scripts\census_scan.py` (v1), which matched only a fixed list of receiver names and missed 5 real direct test calls (independent check `R-f107-evidence-verify-1204-r2`).
- v2 parses every `*.py` with `ast` and reports every attribute call whose name is an AuditLog method, on any receiver. Confidence `direct` = receiver is `AuditLog(...)`, a name/attribute assigned from `AuditLog(...)` somewhere in the same file, or an expression ending in `.audit`. `possible-FP` = method-name match only. Both kinds need a manual read: the file-scoped binding rule can mark a reused name as `direct`, and `possible-FP` rows include genuine AuditLog calls through parameters or containers (for example `tests/test_h0.py:902` `logs[0].verify_chain()` and `tests/test_objection.py:277-281` `_dispatch(log, ...)`, both genuine AuditLog calls) as well as real false positives (`ObjectionLog`, `DecisionLedger.reconstruct`, `RuleEvidence.record_outcome`).
- `close`/`conn` are reported only at `direct` confidence, because many classes have them.

## Check of the 5 calls v1 missed (all present in v2)

| Site | v2 kind / confidence | Manual read |
|---|---|---|
| `tests/test_h0.py:902` | verify_chain / possible-FP | genuine: `logs` holds `AuditLog` instances appended at 891-893 |
| `tests/test_h0.py:1133` | verify_chain / direct | genuine: `restored = AuditLog(db_path)` at 1132 |
| `tests/test_h0.py:1150` | verify_chain / direct | genuine: `final = AuditLog(db_path)` at 1149 |
| `tests/test_review_regressions.py:255` | record_intent / direct | genuine writer call on `writer` (an AuditLog) |
| `tests/test_review_regressions.py:263` | verify_chain / direct | genuine reader call on `reader = AuditLog(writer.db_path)` at 260 |

These 5 lines have the same numbers at 87aaf21 (`tests/test_h0.py` is unchanged; `tests/test_review_regressions.py` gained one line after 263).
## AuditLog method / constructor / import sites

| Area | Site | Kind | Confidence | Expression |
|---|---|---|---|---|
| production/harness | `capabilities/demo_harness.py:580` | close | direct | `rt_ref.audit.close()` |
| production/harness | `capabilities/memory_documents_integration_harness.py:130` | conn | direct | `rows = rt.audit.conn.execute(` |
| production/harness | `capabilities/memory_documents_integration_harness.py:150` | verify_chain | direct | `chain = rt.audit.verify_chain()` |
| production/harness | `capabilities/memory_documents_integration_harness.py:169` | close | direct | `rt.audit.close()` |
| production/harness | `capabilities/reflection.py:98` | record_outcome | possible-FP | `rule.record_outcome(ARM_APPLIED, matched, now)` |
| production/harness | `capabilities/reflection.py:101` | record_outcome | possible-FP | `rule.record_outcome(ARM_HOLDOUT, matched, now)` |
| production/harness | `capabilities/reflection.py:114` | close | direct | `rt_ref.audit.close()` |
| production/harness | `core/a5_gate.py:163` | reconstruct | possible-FP | `for record in ledger.reconstruct()` |
| production/harness | `core/bootstrap.py:21` | import | direct | `from core.audit_log import AuditLog` |
| production/harness | `core/bootstrap.py:75` | AuditLog() | direct | `self.audit = AuditLog(db_path=audit_db)` |
| production/harness | `core/bootstrap.py:91` | verify_chain | direct | `chain = self.audit.verify_chain()` |
| production/harness | `core/bootstrap.py:187` | verify_chain | direct | `print(f"audit:    {rt.audit.verify_chain()}")` |
| production/harness | `core/f108_launcher.py:17` | import | direct | `from core.audit_log import ActionStatus, AuditLog` |
| production/harness | `core/f108_launcher.py:99` | AuditLog() | direct | `audit = AuditLog(db_path=str(Path(data_dir) / "jarvis_audit.db"))` |
| production/harness | `core/f108_launcher.py:101` | verify_chain | direct | `if not audit.verify_chain()["intact"]:` |
| production/harness | `core/f108_launcher.py:103` | reconstruct | direct | `reconstruction = audit.reconstruct(route["correlation_id"])` |
| production/harness | `core/f108_launcher.py:108` | close | direct | `audit.close()` |
| production/harness | `core/mission_runner.py:1379` | record_intent | direct | `self.rt.audit.record_intent(` |
| production/harness | `core/mission_runner.py:1382` | record_authorization | direct | `self.rt.audit.record_authorization(` |
| production/harness | `core/mission_runner.py:1461` | record_outcome | direct | `self.rt.audit.record_outcome(correlation_id, result=None, error=dispatch_error)` |
| production/harness | `core/mission_runner.py:1482` | record_outcome | direct | `self.rt.audit.record_outcome(correlation_id, result=result, error=None)` |
| production/harness | `core/mission_runner.py:1713` | record_approval | direct | `self.rt.audit.record_approval(` |
| production/harness | `core/mission_runner.py:1767` | record_approval | direct | `self.rt.audit.record_approval(` |
| production/harness | `core/mission_runner.py:1794` | record_authorization | direct | `self.rt.audit.record_authorization(` |
| production/harness | `core/objection.py:287` | _read_checkpoints | possible-FP | `checkpoints = self._read_checkpoints()` |
| production/harness | `core/objection.py:288` | _checkpoint_orphans | possible-FP | `pending = self._checkpoint_orphans(rows, checkpoints)` |
| production/harness | `core/objection.py:305` | _append_checkpoint | possible-FP | `self._append_checkpoint(seq, row_hash, checkpoints)` |
| production/harness | `core/objection.py:360` | _append | possible-FP | `seq, row_hash = self._append(objection)` |
| production/harness | `core/objective_selector.py:272` | reconstruct | possible-FP | `all_records = ledger.reconstruct()` |
| production/harness | `core/objective_selector.py:324` | reconstruct | possible-FP | `fresh_records = ledger.reconstruct()` |
| production/harness | `core/planner.py:435` | reconstruct | possible-FP | `(r.decision_key for r in ledger.reconstruct()` |
| test | `capabilities/tests/test_demo_harness.py:90` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:138` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:168` | conn | direct | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:177` | reconstruct | direct | `reconstructed = rt.audit.reconstruct(outcome.correlation_id)` |
| test | `capabilities/tests/test_demo_harness.py:181` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:203` | conn | direct | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:213` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:253` | conn | direct | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:267` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:294` | conn | direct | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:315` | conn | direct | `video_rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:332` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:18` | import | direct | `from core.audit_log import ActionStatus` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:58` | close | direct | `rt.audit.close()` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:64` | conn | direct | `return rt.audit.conn.execute(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:173` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.SUCCEEDED` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:175` | verify_chain | direct | `assert rt.audit.verify_chain() == {` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:178` | verify_chain | direct | `"tip": rt.audit.verify_chain()["tip"],` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:192` | verify_chain | direct | `assert rt.audit.verify_chain()["rows"] == 9` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:314` | conn | direct | `audit_outcome = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:326` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:327` | verify_chain | direct | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:368` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:369` | verify_chain | direct | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `capabilities/tests/test_reflection_integration_evidence.py:42` | close | direct | `rt.audit.close()` |
| test | `tests/_a1_cycle_worker.py:59` | reconstruct | possible-FP | `for record in ledger.reconstruct()` |
| test | `tests/test_a0_persistent_state.py:163` | reconstruct | possible-FP | `all_rows = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:142` | reconstruct | possible-FP | `for record in verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:176` | reconstruct | possible-FP | `record for record in verifier.reconstruct() if record.decision_id == decision_id` |
| test | `tests/test_a1_objective_selection.py:232` | reconstruct | possible-FP | `records = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:279` | reconstruct | possible-FP | `records = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:327` | reconstruct | possible-FP | `record for record in ledger.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:368` | reconstruct | possible-FP | `records = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:437` | reconstruct | possible-FP | `records = ledger.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:537` | reconstruct | possible-FP | `records = super().reconstruct()` |
| test | `tests/test_a1_objective_selection.py:614` | reconstruct | possible-FP | `records = super().reconstruct()` |
| test | `tests/test_a1_objective_selection.py:626` | reconstruct | possible-FP | `all_records = ledger.reconstruct()  # barrier-synchronized` |
| test | `tests/test_a1_objective_selection.py:717` | reconstruct | possible-FP | `records = super().reconstruct()` |
| test | `tests/test_a1_objective_selection.py:757` | reconstruct | possible-FP | `records = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:812` | reconstruct | possible-FP | `records = super().reconstruct()` |
| test | `tests/test_a1_objective_selection.py:849` | reconstruct | possible-FP | `records = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:927` | reconstruct | possible-FP | `reconstructed = verifier.reconstruct()` |
| test | `tests/test_a1_objective_selection.py:971` | reconstruct | possible-FP | `records = super().reconstruct()` |
| test | `tests/test_a1_objective_selection.py:1028` | reconstruct | possible-FP | `records = verifier.reconstruct()` |
| test | `tests/test_a2_bounded_planning.py:742` | reconstruct | possible-FP | `r for r in ledger.reconstruct()` |
| test | `tests/test_a2_bounded_planning.py:829` | reconstruct | possible-FP | `r for r in verifier.reconstruct()` |
| test | `tests/test_a5_gate.py:145` | reconstruct | possible-FP | `r for r in ledger.reconstruct()` |
| test | `tests/test_a5_gate.py:408` | reconstruct | possible-FP | `r for r in final_ledger.reconstruct()` |
| test | `tests/test_bootstrap.py:428` | conn | direct | `runtime.audit.conn.close()` |
| test | `tests/test_campaign_registration.py:47` | reconstruct | possible-FP | `rows = [r for r in ledger.reconstruct() if r.decision_id == decision_id]` |
| test | `tests/test_codex_cli_dispatcher.py:29` | import | direct | `from core.audit_log import ActionStatus` |
| test | `tests/test_codex_cli_dispatcher.py:493` | reconstruct | direct | `reconstruction = rt.audit.reconstruct(outcome.correlation_id)` |
| test | `tests/test_continuous_cycle.py:623` | conn | direct | `return rt.audit.conn.execute(` |
| test | `tests/test_continuous_cycle.py:684` | reconstruct | direct | `assert rt.audit.reconstruct(step_result["correlation_id"]).status.value == "succeeded"` |
| test | `tests/test_continuous_cycle.py:789` | conn | direct | `audit_before = rt.audit.conn.execute("SELECT * FROM audit_log ORDER BY seq").fetchall()` |
| test | `tests/test_continuous_cycle.py:804` | conn | direct | `assert rt.audit.conn.execute("SELECT * FROM audit_log ORDER BY seq").fetchall() == (` |
| test | `tests/test_coordinator.py:428` | reconstruct | possible-FP | `before = {r.decision_id for r in ledger.reconstruct() if r.decision_id.startswith("a1-claim:")}` |
| test | `tests/test_coordinator.py:430` | reconstruct | possible-FP | `after = {r.decision_id for r in ledger.reconstruct() if r.decision_id.startswith("a1-claim:")}` |
| test | `tests/test_decision_ledger_concurrency.py:53` | reconstruct | possible-FP | `assert ledger.reconstruct() == []` |
| test | `tests/test_decision_ledger_concurrency.py:74` | reconstruct | possible-FP | `assert ledger.reconstruct() == [found]` |
| test | `tests/test_decision_ledger_concurrency.py:85` | reconstruct | possible-FP | `assert verifier.reconstruct() == [expected]` |
| test | `tests/test_decision_ledger_concurrency.py:157` | reconstruct | possible-FP | `rows = verifier.reconstruct()` |
| test | `tests/test_decision_ledger_concurrency.py:296` | reconstruct | possible-FP | `assert len(ledger.reconstruct()) == 3` |
| test | `tests/test_decision_ledger_concurrency.py:343` | reconstruct | possible-FP | `assert len(ledger.reconstruct()) == 1` |
| test | `tests/test_decision_ledger_concurrency.py:348` | reconstruct | possible-FP | `assert ledger.reconstruct() == []` |
| test | `tests/test_f108_proposal.py:282` | import | direct | `from core.audit_log import AuditLog` |
| test | `tests/test_f108_proposal.py:317` | AuditLog() | direct | `audit = AuditLog(db_path=str(tmp_path / "jarvis_audit.db"))` |
| test | `tests/test_f108_proposal.py:319` | record_intent | direct | `audit.record_intent(route["correlation_id"], actor="test", tool="fake",` |
| test | `tests/test_f108_proposal.py:321` | record_authorization | direct | `audit.record_authorization(route["correlation_id"], "allow", "test")` |
| test | `tests/test_f108_proposal.py:322` | record_outcome | direct | `audit.record_outcome(route["correlation_id"], result={"ok":True})` |
| test | `tests/test_f108_proposal.py:324` | close | direct | `audit.close()` |
| test | `tests/test_h0.py:14` | import | direct | `from core.audit_log import ActionStatus, AuditLog, Phase` |
| test | `tests/test_h0.py:25` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:29` | record_intent | direct | `log.record_intent(` |
| test | `tests/test_h0.py:34` | close | direct | `log.close()` |
| test | `tests/test_h0.py:39` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:782` | AuditLog() | direct | `a = AuditLog(os.path.join(tmp, "a.db"))` |
| test | `tests/test_h0.py:784` | close | direct | `a.close()` |
| test | `tests/test_h0.py:788` | record_intent | direct | `log.record_intent("cor_A", "agent", "shell", {"cmd": "ls"})` |
| test | `tests/test_h0.py:789` | record_authorization | direct | `log.record_authorization("cor_A", "allow", "tier 0", risk_tier=0)` |
| test | `tests/test_h0.py:790` | record_outcome | direct | `log.record_outcome("cor_A", result="ok")` |
| test | `tests/test_h0.py:791` | reconstruct | direct | `r = log.reconstruct("cor_A")` |
| test | `tests/test_h0.py:797` | record_intent | direct | `log.record_intent("cor_B", "agent", "send_whatsapp", {"to": "x"})` |
| test | `tests/test_h0.py:798` | record_authorization | direct | `log.record_authorization("cor_B", "allow", "approved", risk_tier=3)` |
| test | `tests/test_h0.py:800` | reconstruct | direct | `r = log.reconstruct("cor_B")` |
| test | `tests/test_h0.py:807` | record_intent | direct | `log.record_intent("cor_C", "agent", "shell", {"cmd": "rm -rf /"})` |
| test | `tests/test_h0.py:808` | record_authorization | direct | `log.record_authorization("cor_C", "deny", "unrecoverable operation", risk_tier=3)` |
| test | `tests/test_h0.py:809` | reconstruct | direct | `assert log.reconstruct("cor_C").status is ActionStatus.DENIED` |
| test | `tests/test_h0.py:813` | reconstruct | direct | `assert log.reconstruct("cor_NOPE").status is ActionStatus.NOT_ATTEMPTED` |
| test | `tests/test_h0.py:823` | record_intent | direct | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:824` | record_outcome | direct | `log.record_outcome(f"cor_{i}", result=i)` |
| test | `tests/test_h0.py:825` | verify_chain | direct | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:829` | record_intent | direct | `log.record_intent("cor_X", "agent", "shell", {"cmd": "safe"})` |
| test | `tests/test_h0.py:830` | record_outcome | direct | `log.record_outcome("cor_X", result="ok")` |
| test | `tests/test_h0.py:831` | conn | direct | `log.conn.execute("UPDATE audit_log SET payload_json = ? WHERE phase = ?",` |
| test | `tests/test_h0.py:833` | verify_chain | direct | `v = log.verify_chain()` |
| test | `tests/test_h0.py:840` | record_intent | direct | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:841` | conn | direct | `log.conn.execute("DELETE FROM audit_log WHERE seq = 2")` |
| test | `tests/test_h0.py:842` | verify_chain | direct | `assert log.verify_chain()["intact"] is False` |
| test | `tests/test_h0.py:850` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "t.db"))` |
| test | `tests/test_h0.py:856` | record_intent | direct | `log.record_intent(f"cor_{i}_{j}", "agent", "tool", {"j": j})` |
| test | `tests/test_h0.py:864` | verify_chain | direct | `v = log.verify_chain()` |
| test | `tests/test_h0.py:891` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:892` | record_intent | direct | `log.record_intent("c1", "agent", "tool", {})` |
| test | `tests/test_h0.py:902` | verify_chain | possible-FP | `v = logs[0].verify_chain()` |
| test | `tests/test_h0.py:908` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "w.db"))` |
| test | `tests/test_h0.py:910` | record_intent | direct | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:911` | verify_chain | direct | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:912` | conn | direct | `log.conn.execute("DELETE FROM audit_log")` |
| test | `tests/test_h0.py:913` | verify_chain | direct | `v = log.verify_chain()` |
| test | `tests/test_h0.py:919` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "w2.db"))` |
| test | `tests/test_h0.py:920` | record_intent | direct | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:921` | conn | direct | `log.conn.execute("DELETE FROM chain_head")` |
| test | `tests/test_h0.py:922` | verify_chain | direct | `assert log.verify_chain()["intact"] is False` |
| test | `tests/test_h0.py:926` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "coordinated.db"))` |
| test | `tests/test_h0.py:928` | record_intent | direct | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:929` | conn | direct | `log.conn.execute("DELETE FROM audit_log")` |
| test | `tests/test_h0.py:930` | conn | direct | `log.conn.execute("DELETE FROM chain_head")` |
| test | `tests/test_h0.py:932` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:939` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "missing.db"))` |
| test | `tests/test_h0.py:940` | record_intent | direct | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:943` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:950` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "truncated.db"))` |
| test | `tests/test_h0.py:952` | record_intent | direct | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:958` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:964` | record_intent | direct | `log.record_intent("after-truncation", "agent", "tool", {})` |
| test | `tests/test_h0.py:965` | conn | direct | `assert log.conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 3` |
| test | `tests/test_h0.py:968` | verify_chain | direct | `after_refusal = log.verify_chain()` |
| test | `tests/test_h0.py:974` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "checkpoint-first-crash.db"))` |
| test | `tests/test_h0.py:986` | record_intent | direct | `log.record_intent("interrupted", "agent", "tool", {"attempt": 1})` |
| test | `tests/test_h0.py:989` | conn | direct | `assert log.conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 0` |
| test | `tests/test_h0.py:990` | _read_checkpoints | direct | `checkpoints = log._read_checkpoints()` |
| test | `tests/test_h0.py:992` | verify_chain | direct | `interrupted = log.verify_chain()` |
| test | `tests/test_h0.py:996` | record_intent | direct | `log.record_intent("recovered", "agent", "tool", {"attempt": 2})` |
| test | `tests/test_h0.py:998` | conn | direct | `assert log.conn.execute("SELECT seq FROM audit_log").fetchall() == [(2,)]` |
| test | `tests/test_h0.py:999` | _read_checkpoints | direct | `assert [entry["seq"] for entry in log._read_checkpoints()] == [1, 2]` |
| test | `tests/test_h0.py:1000` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1006` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "two-separated-crashes.db"))` |
| test | `tests/test_h0.py:1011` | _append_checkpoint | direct | `log._append_checkpoint(next_seq, "f" * 64, 1.0)` |
| test | `tests/test_h0.py:1013` | record_intent | direct | `log.record_intent("a0", "agent", "tool", {})` |
| test | `tests/test_h0.py:1015` | record_intent | direct | `log.record_intent("a1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1017` | record_intent | direct | `log.record_intent(f"clean_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1020` | record_intent | direct | `log.record_intent("after_second_crash", "agent", "tool", {})` |
| test | `tests/test_h0.py:1022` | verify_chain | direct | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:1023` | conn | direct | `assert log.conn.execute("SELECT seq FROM audit_log ORDER BY seq").fetchall() == (` |
| test | `tests/test_h0.py:1029` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "three-separated-crashes.db"))` |
| test | `tests/test_h0.py:1030` | record_intent | direct | `log.record_intent("initial", "agent", "tool", {})` |
| test | `tests/test_h0.py:1033` | _read_checkpoints | direct | `next_seq = len(log._read_checkpoints()) + 1` |
| test | `tests/test_h0.py:1034` | _append_checkpoint | direct | `log._append_checkpoint(next_seq, "f" * 64, float(crash_number))` |
| test | `tests/test_h0.py:1035` | record_intent | direct | `log.record_intent(` |
| test | `tests/test_h0.py:1038` | verify_chain | direct | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:1040` | conn | direct | `assert log.conn.execute("SELECT seq FROM audit_log ORDER BY seq").fetchall() == [` |
| test | `tests/test_h0.py:1046` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "overlapping-orphans.db"))` |
| test | `tests/test_h0.py:1047` | record_intent | direct | `log.record_intent("initial", "agent", "tool", {})` |
| test | `tests/test_h0.py:1048` | _append_checkpoint | direct | `log._append_checkpoint(2, "e" * 64, 1.0)` |
| test | `tests/test_h0.py:1049` | _append_checkpoint | direct | `log._append_checkpoint(3, "f" * 64, 2.0)` |
| test | `tests/test_h0.py:1051` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1056` | record_intent | direct | `log.record_intent("refused", "agent", "tool", {})` |
| test | `tests/test_h0.py:1057` | conn | direct | `assert log.conn.execute("SELECT seq FROM audit_log").fetchall() == [(1,)]` |
| test | `tests/test_h0.py:1058` | _read_checkpoints | direct | `assert len(log._read_checkpoints()) == 3` |
| test | `tests/test_h0.py:1062` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "old-committed-truncation.db"))` |
| test | `tests/test_h0.py:1063` | record_intent | direct | `log.record_intent("initial", "agent", "tool", {})` |
| test | `tests/test_h0.py:1064` | _append_checkpoint | direct | `log._append_checkpoint(2, "f" * 64, 1.0)` |
| test | `tests/test_h0.py:1065` | record_intent | direct | `log.record_intent("resolved", "agent", "tool", {})` |
| test | `tests/test_h0.py:1067` | record_intent | direct | `log.record_intent(f"later_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1073` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1078` | record_intent | direct | `log.record_intent("after-truncation", "agent", "tool", {})` |
| test | `tests/test_h0.py:1079` | conn | direct | `assert log.conn.execute("SELECT seq FROM audit_log ORDER BY seq").fetchall() == [` |
| test | `tests/test_h0.py:1082` | _read_checkpoints | direct | `assert len(log._read_checkpoints()) == 2` |
| test | `tests/test_h0.py:1086` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "corrupt.db"))` |
| test | `tests/test_h0.py:1087` | record_intent | direct | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1094` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1101` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "fabricated.db"))` |
| test | `tests/test_h0.py:1102` | record_intent | direct | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1112` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1121` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1123` | record_intent | direct | `log.record_intent(f"old_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1125` | conn | direct | `log.conn.backup(snapshot)` |
| test | `tests/test_h0.py:1128` | record_intent | direct | `log.record_intent(f"new_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1129` | close | direct | `log.close()` |
| test | `tests/test_h0.py:1132` | AuditLog() | direct | `restored = AuditLog(db_path)` |
| test | `tests/test_h0.py:1133` | verify_chain | direct | `verification = restored.verify_chain()` |
| test | `tests/test_h0.py:1134` | close | direct | `restored.close()` |
| test | `tests/test_h0.py:1143` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1145` | record_intent | direct | `log.record_intent(f"cor_{cycle}_{row}", "agent", "tool", {"row": row})` |
| test | `tests/test_h0.py:1146` | verify_chain | direct | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:1147` | close | direct | `log.close()` |
| test | `tests/test_h0.py:1149` | AuditLog() | direct | `final = AuditLog(db_path)` |
| test | `tests/test_h0.py:1150` | verify_chain | direct | `verification = final.verify_chain()` |
| test | `tests/test_h0.py:1153` | close | direct | `final.close()` |
| test | `tests/test_h0.py:1161` | AuditLog() | direct | `log = AuditLog(os.path.join(tmp, "write-failure.db"), checkpoint_path=tmp)` |
| test | `tests/test_h0.py:1164` | record_intent | direct | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1165` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1196` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1197` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1198` | conn | direct | `db_rows = log.conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]` |
| test | `tests/test_h0.py:1201` | close | direct | `log.close()` |
| test | `tests/test_h0.py:1223` | AuditLog() | direct | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1224` | record_intent | direct | `log.record_intent("after-crash", "agent", "tool", {})` |
| test | `tests/test_h0.py:1225` | verify_chain | direct | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1228` | close | direct | `log.close()` |
| test | `tests/test_mission_runner.py:23` | import | direct | `from core.audit_log import ActionStatus` |
| test | `tests/test_mission_runner.py:140` | conn | direct | `return rt.audit.conn.execute(` |
| test | `tests/test_mission_runner.py:161` | verify_chain | direct | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:197` | reconstruct | direct | `assert rt.audit.reconstruct(report.outcomes[0].correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:270` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:290` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_mission_runner.py:459` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:892` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:1131` | reconstruct | direct | `assert authorized_rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:1144` | conn | direct | `rows = authorized_rt.audit.conn.execute(` |
| test | `tests/test_mission_runner.py:1361` | verify_chain | direct | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:1478` | verify_chain | direct | `assert rt.audit.verify_chain()["rows"] == 0, "a rejected plan wrote an audit trail"` |
| test | `tests/test_mission_runner.py:1588` | verify_chain | direct | `chain = rt.audit.verify_chain()` |
| test | `tests/test_mission_runner.py:1591` | reconstruct | direct | `statuses = [rt.audit.reconstruct(o.correlation_id).status for o in report.outcomes]` |
| test | `tests/test_mission_runner.py:1602` | verify_chain | direct | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `tests/test_mission_runner.py:1616` | reconstruct | direct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `tests/test_mission_runner.py:1617` | verify_chain | direct | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `tests/test_mission_runner.py:1650` | reconstruct | direct | `status = rt.audit.reconstruct(outcome.correlation_id).status` |
| test | `tests/test_mission_runner.py:1878` | verify_chain | direct | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:1960` | reconstruct | direct | `assert rt.audit.reconstruct(correlation_id).status is ActionStatus.UNKNOWN` |
| test | `tests/test_mission_runner.py:2015` | reconstruct | direct | `assert rt.audit.reconstruct(correlation_id).status is ActionStatus.UNKNOWN` |
| test | `tests/test_mission_runner.py:2153` | close | direct | `rt.audit.close()` |
| test | `tests/test_objection.py:19` | import | direct | `from core.audit_log import ActionStatus, AuditLog, Phase` |
| test | `tests/test_objection.py:108` | verify_chain | possible-FP | `assert restarted.verify_chain()["rows"] == 3` |
| test | `tests/test_objection.py:130` | verify_chain | possible-FP | `assert log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:138` | _append | possible-FP | `older = log._append(objection(2))` |
| test | `tests/test_objection.py:139` | _append | possible-FP | `newer = log._append(objection(3))` |
| test | `tests/test_objection.py:277` | record_intent | possible-FP | `log.record_intent(cid, "operator", "direct_read", {"value": 7})` |
| test | `tests/test_objection.py:278` | record_authorization | possible-FP | `log.record_authorization(cid, "allow", "test authorization", risk_tier=0)` |
| test | `tests/test_objection.py:280` | record_outcome | possible-FP | `log.record_outcome(cid, result=result.decode("utf-8"))` |
| test | `tests/test_objection.py:281` | reconstruct | possible-FP | `assert log.reconstruct(cid).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_objection.py:287` | AuditLog() | direct | `audit = AuditLog(str(tmp_path / "action.sqlite3"))` |
| test | `tests/test_objection.py:311` | verify_chain | direct | `assert audit.verify_chain()["intact"]` |
| test | `tests/test_objection.py:312` | close | direct | `audit.close()` |
| test | `tests/test_objection.py:316` | AuditLog() | direct | `audit = AuditLog(str(tmp_path / "audit.sqlite3"))` |
| test | `tests/test_objection.py:323` | conn | direct | `audit.conn.execute("BEGIN IMMEDIATE")` |
| test | `tests/test_objection.py:328` | conn | direct | `audit.conn.execute("ROLLBACK")` |
| test | `tests/test_objection.py:329` | verify_chain | possible-FP | `assert log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:330` | close | direct | `audit.close()` |
| test | `tests/test_objection.py:334` | AuditLog() | direct | `audit = AuditLog(str(tmp_path / "audit.sqlite3"))` |
| test | `tests/test_objection.py:346` | close | direct | `audit.close()  # each worker owns its own AuditLog connection` |
| test | `tests/test_objection.py:352` | verify_chain | possible-FP | `assert log.verify_chain()["rows"] == 60` |
| test | `tests/test_objection.py:353` | verify_chain | possible-FP | `assert log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:354` | verify_chain | direct | `assert audit.verify_chain()["rows"] == 180` |
| test | `tests/test_objection.py:355` | verify_chain | direct | `assert audit.verify_chain()["intact"]` |
| test | `tests/test_objection.py:358` | close | direct | `audit.close()` |
| test | `tests/test_objection.py:365` | verify_chain | possible-FP | `assert log.verify_chain() == {"intact": False, "reason": "row contents altered"}` |
| test | `tests/test_objection.py:380` | verify_chain | possible-FP | `assert not log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:391` | verify_chain | possible-FP | `assert "rollback" in log.verify_chain()["reason"]` |
| test | `tests/test_objection.py:395` | verify_chain | possible-FP | `assert "rollback" in log.verify_chain()["reason"]` |
| test | `tests/test_objection.py:413` | verify_chain | possible-FP | `assert not log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:433` | verify_chain | possible-FP | `assert log.verify_chain()["reason"] == "uncommitted checkpoint"` |
| test | `tests/test_objection.py:437` | verify_chain | possible-FP | `assert log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:441` | _read_checkpoints | possible-FP | `assert len(log._read_checkpoints()) == 6` |
| test | `tests/test_objection.py:447` | _append_checkpoint | possible-FP | `log._append_checkpoint(seq, "f" * 64, log._read_checkpoints())` |
| test | `tests/test_objection.py:447` | _read_checkpoints | possible-FP | `log._append_checkpoint(seq, "f" * 64, log._read_checkpoints())` |
| test | `tests/test_objection.py:448` | verify_chain | possible-FP | `assert "rollback" in log.verify_chain()["reason"]` |
| test | `tests/test_objection.py:450` | _read_checkpoints | possible-FP | `assert len(log._read_checkpoints()) == 3` |
| test | `tests/test_objection.py:490` | verify_chain | possible-FP | `assert log.verify_chain()["intact"]` |
| test | `tests/test_objection.py:491` | verify_chain | possible-FP | `assert log.verify_chain()["rows"] == 24` |
| test | `tests/test_objection.py:505` | verify_chain | possible-FP | `assert log.verify_chain()["intact"]` |
| test | `tests/test_patch.py:12` | import | direct | `from core.audit_log import AuditLog` |
| test | `tests/test_patch.py:76` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, True, T0)` |
| test | `tests/test_patch.py:84` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, True, T0 + i)` |
| test | `tests/test_patch.py:92` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, True, T0 + i)` |
| test | `tests/test_patch.py:93` | record_outcome | possible-FP | `r.record_outcome(ARM_HOLDOUT, True, T0 + i)` |
| test | `tests/test_patch.py:101` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, True, T0 + i)` |
| test | `tests/test_patch.py:102` | record_outcome | possible-FP | `r.record_outcome(ARM_HOLDOUT, i % 5 == 0, T0 + i)` |
| test | `tests/test_patch.py:110` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, i % 6 == 0, T0 + i)` |
| test | `tests/test_patch.py:111` | record_outcome | possible-FP | `r.record_outcome(ARM_HOLDOUT, True, T0 + i)` |
| test | `tests/test_patch.py:132` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, True, T0)` |
| test | `tests/test_patch.py:553` | record_outcome | possible-FP | `r.record_outcome(ARM_APPLIED, True, T0 + i)` |
| test | `tests/test_patch.py:554` | record_outcome | possible-FP | `r.record_outcome(ARM_HOLDOUT, i % 4 == 0, T0 + i)` |
| test | `tests/test_patch.py:1134` | AuditLog() | direct | `log = AuditLog(path)` |
| test | `tests/test_patch.py:1136` | close | direct | `log.close()` |
| test | `tests/test_patch.py:1140` | record_intent | direct | `audit.record_intent("cor_AAAAAAAAAA", actor="a", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1141` | record_authorization | direct | `audit.record_authorization("cor_AAAAAAAAAA", decision="allow", reason="ok")` |
| test | `tests/test_patch.py:1142` | record_outcome | direct | `audit.record_outcome("cor_AAAAAAAAAA", result={"ok": True})` |
| test | `tests/test_patch.py:1144` | reconstruct_step | direct | `step_recon = audit.reconstruct_step("mis_X", "step-0", ["cor_AAAAAAAAAA"])` |
| test | `tests/test_patch.py:1151` | record_intent | direct | `audit.record_intent("cor_AAAAAAAAAA", actor="a", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1152` | record_authorization | direct | `audit.record_authorization("cor_AAAAAAAAAA", decision="allow", reason="ok")` |
| test | `tests/test_patch.py:1153` | record_intent | direct | `audit.record_intent("cor_BBBBBBBBBB", actor="b", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1154` | record_authorization | direct | `audit.record_authorization("cor_BBBBBBBBBB", decision="allow", reason="ok")` |
| test | `tests/test_patch.py:1155` | record_outcome | direct | `audit.record_outcome("cor_AAAAAAAAAA", result={"ok": True})` |
| test | `tests/test_patch.py:1156` | record_outcome | direct | `audit.record_outcome("cor_BBBBBBBBBB", result={"ok": True})` |
| test | `tests/test_patch.py:1158` | reconstruct_step | direct | `step_recon = audit.reconstruct_step("mis_X", "step-0", ["cor_AAAAAAAAAA", "cor_BBBBBBBBBB"])` |
| test | `tests/test_patch.py:1164` | record_intent | direct | `audit.record_intent("cor_AAAAAAAAAA", actor="a", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1165` | record_outcome | direct | `audit.record_outcome("cor_AAAAAAAAAA", result={"ok": True})` |
| test | `tests/test_patch.py:1167` | reconstruct_step | direct | `step_recon = audit.reconstruct_step("mis_X", "step-0", ["cor_AAAAAAAAAA", "cor_NEVERWRITTEN"])` |
| test | `tests/test_review_regressions.py:13` | import | direct | `from core.audit_log import AuditLog` |
| test | `tests/test_review_regressions.py:240` | AuditLog() | direct | `writer = AuditLog(str(tmp_path / "audit.db"))` |
| test | `tests/test_review_regressions.py:255` | record_intent | direct | `writer.record_intent("test", "operator", "probe", {})` |
| test | `tests/test_review_regressions.py:257` | close | direct | `writer.close()` |
| test | `tests/test_review_regressions.py:260` | AuditLog() | direct | `reader = AuditLog(writer.db_path)` |
| test | `tests/test_review_regressions.py:263` | verify_chain | direct | `return reader.verify_chain()` |
| test | `tests/test_review_regressions.py:265` | close | direct | `reader.close()` |
| test | `tests/test_review_regressions.py:282` | close | direct | `writer.close()` |
| test | `tests/test_route_entrypoint.py:41` | import | direct | `from core.audit_log import ActionStatus` |
| test | `tests/test_route_entrypoint.py:253` | reconstruct | direct | `reconstruction = rt.audit.reconstruct(result["correlation_id"])` |
| test | `tests/test_route_entrypoint.py:302` | conn | direct | `approval_actor = rt.audit.conn.execute(` |
| test | `tests/test_route_entrypoint.py:452` | reconstruct | direct | `reconstruction = rt.audit.reconstruct(result["correlation_id"])` |

Counts by area / kind / confidence:

- production/harness / AuditLog() / direct: 2
- production/harness / _append / possible-FP: 1
- production/harness / _append_checkpoint / possible-FP: 1
- production/harness / _checkpoint_orphans / possible-FP: 1
- production/harness / _read_checkpoints / possible-FP: 1
- production/harness / close / direct: 4
- production/harness / conn / direct: 1
- production/harness / import / direct: 2
- production/harness / reconstruct / direct: 1
- production/harness / reconstruct / possible-FP: 4
- production/harness / record_approval / direct: 2
- production/harness / record_authorization / direct: 2
- production/harness / record_intent / direct: 1
- production/harness / record_outcome / direct: 2
- production/harness / record_outcome / possible-FP: 2
- production/harness / verify_chain / direct: 4
- test / AuditLog() / direct: 31
- test / _append / possible-FP: 2
- test / _append_checkpoint / direct: 5
- test / _append_checkpoint / possible-FP: 1
- test / _read_checkpoints / direct: 5
- test / _read_checkpoints / possible-FP: 3
- test / close / direct: 26
- test / conn / direct: 31
- test / import / direct: 9
- test / reconstruct / direct: 23
- test / reconstruct / possible-FP: 34
- test / reconstruct_step / direct: 3
- test / record_authorization / direct: 7
- test / record_authorization / possible-FP: 1
- test / record_intent / direct: 42
- test / record_intent / possible-FP: 1
- test / record_outcome / direct: 8
- test / record_outcome / possible-FP: 12
- test / verify_chain / direct: 41
- test / verify_chain / possible-FP: 17
- distinct files (production/harness, confidence=direct): 6
- distinct files (test, confidence=direct): 13
- distinct files (production/harness, confidence=any): 10
- distinct files (test, confidence=any): 21

## Indirect-driver constructs, production and tests (Runtime / MissionRunner / run_step / preflight / run / supervise / run_one_step / launcher / worker / harness entry points / subprocess module strings)

| Area | Site | Construct | Receiver | Expression |
|---|---|---|---|---|
| production/harness | `capabilities/cross_device_sync_server.py:8` | `__main__ -> int(` | `` | `port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765` |
| production/harness | `capabilities/cross_device_sync_server.py:8` | `__main__ -> len(` | `` | `port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765` |
| production/harness | `capabilities/cross_device_sync_server.py:9` | `__main__ -> get(` | `` | `host = os.environ.get("JARVIS_SYNC_HOST", "127.0.0.1")` |
| production/harness | `capabilities/cross_device_sync_server.py:10` | `__main__ -> print(` | `` | `print(f"serving on {host}:{port}", flush=True)` |
| production/harness | `capabilities/cross_device_sync_server.py:11` | `__main__ -> serve(` | `` | `serve(host, port, {"origin": "windows-host", "counter": 0})` |
| production/harness | `capabilities/cross_device_sync_server.py:11` | `serve(` | `` | `serve(host, port, {"origin": "windows-host", "counter": 0})` |
| production/harness | `capabilities/demo_harness.py:72` | `Runtime(` | `` | `return Runtime()` |
| production/harness | `capabilities/demo_harness.py:143` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| production/harness | `capabilities/demo_harness.py:147` | `.run(` | `runner` | `report = runner.run(steps)` |
| production/harness | `capabilities/demo_harness.py:185` | `run_project(` | `` | `report = run_project(rt, [buggy], approver=_demo_approver)` |
| production/harness | `capabilities/demo_harness.py:200` | `run_project(` | `` | `report2 = run_project(rt, [fixed], approver=_demo_approver)` |
| production/harness | `capabilities/demo_harness.py:223` | `run_project(` | `` | `report = run_project(rt, steps)  # no approver` |
| production/harness | `capabilities/demo_harness.py:277` | `run_project(` | `` | `report = run_project(rt, steps, approver=_demo_approver)` |
| production/harness | `capabilities/demo_harness.py:302` | `run_project(` | `` | `report = run_project(rt, steps)` |
| production/harness | `capabilities/demo_harness.py:354` | `run_project(` | `` | `report = run_project(rt, steps, approver=_demo_approver)` |
| production/harness | `capabilities/demo_harness.py:369` | `run_project(` | `` | `check_report = run_project(rt, check_steps)` |
| production/harness | `capabilities/demo_harness.py:380` | `run_project(` | `` | `run_project(rt, cleanup_steps)` |
| production/harness | `capabilities/demo_harness.py:406` | `run_project(` | `` | `report = run_project(rt, steps)  # no approver` |
| production/harness | `capabilities/demo_harness.py:417` | `run_project(` | `` | `confirm = run_project(` |
| production/harness | `capabilities/demo_harness.py:458` | `run_project(` | `` | `report = run_project(rt, steps)` |
| production/harness | `capabilities/demo_harness.py:495` | `run_project(` | `` | `report = run_project(rt, steps)` |
| production/harness | `capabilities/demo_harness.py:500` | `wrapper demo_delete_is_correctly_gated_as_tier_3() [def :503 -> run_project(]` | `` | `demo_delete_is_correctly_gated_as_tier_3(rt)` |
| production/harness | `capabilities/demo_harness.py:522` | `run_project(` | `` | `report = run_project(rt, steps)` |
| production/harness | `capabilities/demo_harness.py:532` | `run_project(` | `` | `confirm = run_project(` |
| production/harness | `capabilities/demo_harness.py:544` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| production/harness | `capabilities/demo_harness.py:545` | `.preflight(` | `rt` | `preflight = rt.preflight()` |
| production/harness | `capabilities/demo_harness.py:549` | `wrapper demo_code_exec_with_real_bug_then_fix() [def :164 -> run_project(]` | `` | `demo_code_exec_with_real_bug_then_fix(rt)` |
| production/harness | `capabilities/demo_harness.py:550` | `wrapper demo_run_python_unattended_is_correctly_refused_at_tier_3() [def :207 -> run_project(]` | `` | `demo_run_python_unattended_is_correctly_refused_at_tier_3(rt)` |
| production/harness | `capabilities/demo_harness.py:551` | `wrapper demo_autonomous_project() [def :235 -> run_project(]` | `` | `demo_autonomous_project(rt)` |
| production/harness | `capabilities/demo_harness.py:552` | `wrapper demo_terminal_control() [def :464 -> run_project(]` | `` | `demo_terminal_control(rt)` |
| production/harness | `capabilities/demo_harness.py:553` | `wrapper demo_web_research_correctly_refuses_private_network_target() [def :282 -> run_project(]` | `` | `demo_web_research_correctly_refuses_private_network_target(rt)` |
| production/harness | `capabilities/demo_harness.py:554` | `wrapper demo_scheduling_dispatches_and_cleans_up() [def :312 -> run_project(]` | `` | `demo_scheduling_dispatches_and_cleans_up(rt)` |
| production/harness | `capabilities/demo_harness.py:555` | `wrapper demo_schedule_task_unattended_is_correctly_refused_at_tier_3() [def :383 -> run_project(]` | `` | `demo_schedule_task_unattended_is_correctly_refused_at_tier_3(rt)` |
| production/harness | `capabilities/demo_harness.py:556` | `wrapper demo_image_and_video_understanding() [def :428 -> run_project(]` | `` | `demo_image_and_video_understanding(rt)` |
| production/harness | `capabilities/demo_harness.py:590` | `__main__ -> main(` | `` | `raise SystemExit(main())` |
| production/harness | `capabilities/demo_harness.py:590` | `wrapper main() [def :541 -> build_throwaway_runtime(]` | `` | `raise SystemExit(main())` |
| production/harness | `capabilities/memory_documents_integration_harness.py:80` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| production/harness | `capabilities/memory_documents_integration_harness.py:81` | `.preflight(` | `rt` | `preflight = rt.preflight()` |
| production/harness | `capabilities/memory_documents_integration_harness.py:97` | `.run(` | `MissionRunner( rt, mission_id, dispatcher, ledger=ledger, actor="memory-documents-development-harness", )` | `report = MissionRunner(` |
| production/harness | `capabilities/memory_documents_integration_harness.py:97` | `MissionRunner(` | `` | `report = MissionRunner(` |
| production/harness | `capabilities/memory_documents_integration_harness.py:142` | `.run(` | `MissionRunner( rt, mission_id, dispatcher, ledger=ledger, actor="memory-documents-development-harness", )` | `replay = MissionRunner(` |
| production/harness | `capabilities/memory_documents_integration_harness.py:142` | `MissionRunner(` | `` | `replay = MissionRunner(` |
| production/harness | `capabilities/memory_documents_integration_harness.py:178` | `AuditLog-helper call run_development_integration_harness() [def :78]` | `` | `evidence = run_development_integration_harness(root)` |
| production/harness | `capabilities/memory_documents_integration_harness.py:178` | `run_development_integration_harness(` | `` | `evidence = run_development_integration_harness(root)` |
| production/harness | `capabilities/memory_documents_integration_harness.py:188` | `AuditLog-helper call main() [def :174]` | `` | `raise SystemExit(main())` |
| production/harness | `capabilities/memory_documents_integration_harness.py:188` | `__main__ -> main(` | `` | `raise SystemExit(main())` |
| production/harness | `capabilities/memory_documents_integration_harness.py:188` | `wrapper main() [def :174 -> run_development_integration_harness(]` | `` | `raise SystemExit(main())` |
| production/harness | `capabilities/reflection.py:73` | `run_project(` | `` | `report = run_project(rt, steps)` |
| production/harness | `capabilities/reflection.py:94` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| production/harness | `capabilities/reflection.py:97` | `wrapper _run_one_mission() [def :47 -> run_project(]` | `` | `matched = _run_one_mission(rt, apply_verification=True, rng=rng)` |
| production/harness | `capabilities/reflection.py:100` | `wrapper _run_one_mission() [def :47 -> run_project(]` | `` | `matched = _run_one_mission(rt, apply_verification=False, rng=rng)` |
| production/harness | `core/a5_gate.py:240` | `AuditLog-helper call is_objective_claimed() [def :148]` | `` | `if not is_objective_claimed(ledger, objective_id):` |
| production/harness | `core/bootstrap.py:168` | `Runtime(` | `` | `rt = Runtime()` |
| production/harness | `core/bootstrap.py:190` | `.preflight(` | `rt` | `report = rt.preflight()` |
| production/harness | `core/bootstrap.py:208` | `AuditLog-helper call main() [def :163]` | `` | `raise SystemExit(main())` |
| production/harness | `core/bootstrap.py:208` | `__main__ -> main(` | `` | `raise SystemExit(main())` |
| production/harness | `core/bootstrap.py:208` | `wrapper main() [def :163 -> rt.preflight(]` | `` | `raise SystemExit(main())` |
| production/harness | `core/continuous_cycle.py:280` | `.preflight(` | `rt` | `preflight = rt.preflight()` |
| production/harness | `core/continuous_cycle.py:310` | `wrapper _consume_active_handoff() [def :317 -> supervise(]` | `` | `return _consume_active_handoff(` |
| production/harness | `core/continuous_cycle.py:439` | `supervise(` | `` | `result = supervise(payload, rt)` |
| production/harness | `core/continuous_cycle.py:501` | `run_one_continuous_cycle(` | `` | `cycle = run_one_continuous_cycle(` |
| production/harness | `core/f108_launcher.py:141` | `subprocess -m core.f108_worker` | `` | `[sys.executable, "-m", "core.f108_worker", data_dir, attempt_id],` |
| production/harness | `core/f108_launcher.py:193` | `AuditLog-helper call reconcile_terminal() [def :61]` | `` | `if not reconcile_terminal(connection, data_dir, attempt_id, proc, contained):` |
| production/harness | `core/f108_launcher.py:193` | `reconcile_terminal(` | `` | `if not reconcile_terminal(connection, data_dir, attempt_id, proc, contained):` |
| production/harness | `core/f108_launcher.py:207` | `AuditLog-helper call launch_one() [def :120]` | `` | `launch_one(connection, data_dir, attempt_id)` |
| production/harness | `core/f108_launcher.py:207` | `launch_one(` | `` | `launch_one(connection, data_dir, attempt_id)` |
| production/harness | `core/f108_launcher.py:212` | `AuditLog-helper call serve() [def :197]` | `` | `serve(sys.argv[1])` |
| production/harness | `core/f108_launcher.py:212` | `__main__ -> serve(` | `` | `serve(sys.argv[1])` |
| production/harness | `core/f108_launcher.py:212` | `serve(` | `` | `serve(sys.argv[1])` |
| production/harness | `core/f108_supervision.py:206` | `Runtime(` | `` | `rt = Runtime()` |
| production/harness | `core/f108_supervision.py:207` | `.preflight(` | `rt` | `preflight = rt.preflight()` |
| production/harness | `core/f108_worker.py:79` | `run_one_step(` | `` | `route = run_one_step(json.loads(request.decode("utf-8")))` |
| production/harness | `core/f108_worker.py:114` | `_work(` | `` | `return _work(data_dir, attempt_id)` |
| production/harness | `core/f108_worker.py:126` | `__main__ -> work(` | `` | `raise SystemExit(work(sys.argv[1], sys.argv[2]))` |
| production/harness | `core/mission_runner.py:737` | `.run_step(` | `self` | `outcome = self.run_step(step, index)` |
| production/harness | `core/reconciliation_sweep.py:129` | `.preflight(` | `rt` | `preflight = rt.preflight()` |
| production/harness | `core/reconciliation_sweep.py:183` | `Runtime(` | `` | `rt = Runtime()` |
| production/harness | `core/reconciliation_sweep.py:184` | `run_one_sweep(` | `` | `result = run_one_sweep(rt)` |
| production/harness | `core/reconciliation_sweep.py:190` | `__main__ -> main(` | `` | `raise SystemExit(main())` |
| production/harness | `core/reconciliation_sweep.py:190` | `wrapper main() [def :182 -> Runtime(]` | `` | `raise SystemExit(main())` |
| production/harness | `core/route_entrypoint.py:479` | `Runtime(` | `` | `rt = Runtime()` |
| production/harness | `core/route_entrypoint.py:481` | `.preflight(` | `rt` | `preflight = rt.preflight()` |
| production/harness | `core/route_entrypoint.py:530` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| production/harness | `core/route_entrypoint.py:538` | `.run_step(` | `runner` | `outcome: StepOutcome = runner.run_step(step, index)` |
| production/harness | `core/route_entrypoint.py:591` | `supervise(` | `` | `result = supervise(payload)` |
| production/harness | `core/route_entrypoint.py:664` | `__main__ -> main(` | `` | `raise SystemExit(main())` |
| production/harness | `core/route_entrypoint.py:664` | `wrapper main() [def :578 -> supervise(]` | `` | `raise SystemExit(main())` |
| test | `capabilities/tests/test_demo_harness.py:45` | `capabilities.demo_harness.main(` | `` | `rc = main()` |
| test | `capabilities/tests/test_demo_harness.py:80` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| test | `capabilities/tests/test_demo_harness.py:99` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| test | `capabilities/tests/test_demo_harness.py:124` | `run_project(` | `` | `report = run_project(rt, steps, approver=lambda step, reasons: (True, "test-authored action", "test-operator"))` |
| test | `capabilities/tests/test_demo_harness.py:157` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| test | `capabilities/tests/test_demo_harness.py:165` | `run_project(` | `` | `report = run_project(rt, steps)` |
| test | `capabilities/tests/test_demo_harness.py:191` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| test | `capabilities/tests/test_demo_harness.py:199` | `run_project(` | `` | `report = run_project(rt, steps)` |
| test | `capabilities/tests/test_demo_harness.py:238` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| test | `capabilities/tests/test_demo_harness.py:250` | `run_project(` | `` | `report = run_project(rt, steps, approver=lambda step, reasons: (True, "test-authored action", "test-operator"))` |
| test | `capabilities/tests/test_demo_harness.py:281` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(root)` |
| test | `capabilities/tests/test_demo_harness.py:291` | `run_project(` | `` | `report = run_project(rt, steps)` |
| test | `capabilities/tests/test_demo_harness.py:311` | `run_project(` | `` | `video_report = run_project(rt, video_steps)` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:41` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(str(tmp_path))` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:101` | `reference integrated_runtime` | `` | `rt, dispatcher, ledger = integrated_runtime` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:134` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:138` | `.run(` | `runner` | `report = runner.run(plan)` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:183` | `.run(` | `MissionRunner( rt, mission_id, dispatcher, ledger=ledger, actor="capability-integration-test" )` | `replay = MissionRunner(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:183` | `MissionRunner(` | `` | `replay = MissionRunner(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:198` | `reference integrated_runtime` | `` | `rt, _, ledger = integrated_runtime` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:217` | `.run(` | `MissionRunner(rt, mission_a, dispatcher_a, ledger=ledger)` | `a_write = MissionRunner(rt, mission_a, dispatcher_a, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:217` | `MissionRunner(` | `` | `a_write = MissionRunner(rt, mission_a, dispatcher_a, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:227` | `.run(` | `MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger)` | `b_initial_read = MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:227` | `MissionRunner(` | `` | `b_initial_read = MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:237` | `.run(` | `MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger)` | `b_override = MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:237` | `MissionRunner(` | `` | `b_override = MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:247` | `.run(` | `MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger)` | `b_write_read = MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:247` | `MissionRunner(` | `` | `b_write_read = MissionRunner(rt, mission_b, dispatcher_b, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:263` | `.run(` | `MissionRunner(rt, mission_a, dispatcher_a, ledger=ledger)` | `a_final_read = MissionRunner(rt, mission_a, dispatcher_a, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:263` | `MissionRunner(` | `` | `a_final_read = MissionRunner(rt, mission_a, dispatcher_a, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:291` | `reference integrated_runtime` | `` | `rt, dispatcher, ledger = integrated_runtime` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:302` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `outcome = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:302` | `MissionRunner(` | `` | `outcome = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:348` | `reference integrated_runtime` | `` | `rt, dispatcher, ledger = integrated_runtime` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:350` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:354` | `.run(` | `runner` | `outcome = runner.run([step]).outcomes[0]` |
| test | `capabilities/tests/test_reflection.py:8` | `run_reflection_cycle(` | `` | `rule, lessons, fragment = run_reflection_cycle(n_applied=10, n_holdout=8, seed=1)` |
| test | `capabilities/tests/test_reflection.py:25` | `run_reflection_cycle(` | `` | `rule, _, _ = run_reflection_cycle(n_applied=20, n_holdout=15, seed=2)` |
| test | `capabilities/tests/test_reflection_integration_evidence.py:9` | `build_throwaway_runtime(` | `` | `rt = build_throwaway_runtime(str(tmp_path / "execution"))` |
| test | `capabilities/tests/test_reflection_integration_evidence.py:22` | `run_project(` | `` | `control = run_project(rt, steps)` |
| test | `capabilities/tests/test_reflection_integration_evidence.py:24` | `run_reflection_cycle(` | `` | `rule, lessons, fragment = run_reflection_cycle(` |
| test | `capabilities/tests/test_reflection_integration_evidence.py:31` | `run_project(` | `` | `treatment = run_project(rt, steps)` |
| test | `tests/_a1_cycle_worker.py:95` | `AuditLog-helper call main() [def :35]` | `` | `raise SystemExit(main())` |
| test | `tests/_a1_cycle_worker.py:95` | `__main__ -> main(` | `` | `raise SystemExit(main())` |
| test | `tests/test_a0_persistent_state.py:228` | `helper-invocation Thread(target=_race) [unresolved]` | `` | `threads = [threading.Thread(target=_race) for _ in range(8)]` |
| test | `tests/test_a1_objective_selection.py:556` | `helper-invocation Thread(target=_call_a) [unresolved]` | `` | `thread = threading.Thread(target=_call_a)` |
| test | `tests/test_a1_objective_selection.py:651` | `helper-invocation Thread(target=_race) [resolved]` | `` | `threading.Thread(target=_race, args=(cid,))` |
| test | `tests/test_a1_objective_selection.py:739` | `helper-invocation Thread(target=_attempt) [unresolved]` | `` | `threads = [threading.Thread(target=_attempt) for _ in range(thread_count)]` |
| test | `tests/test_a1_objective_selection.py:832` | `helper-invocation Thread(target=_retry) [unresolved]` | `` | `threads = [threading.Thread(target=_retry) for _ in range(thread_count)]` |
| test | `tests/test_a1_objective_selection.py:991` | `helper-invocation Thread(target=_race) [resolved]` | `` | `threads = [threading.Thread(target=_race, args=(index,)) for index in range(thread_count)]` |
| test | `tests/test_a2_bounded_planning.py:814` | `helper-invocation Thread(target=caller) [unresolved]` | `` | `threading.Thread(target=caller, args=("a", {"a": True})),` |
| test | `tests/test_a2_bounded_planning.py:815` | `helper-invocation Thread(target=caller) [unresolved]` | `` | `threading.Thread(target=caller, args=("b", {"b": True})),` |
| test | `tests/test_a4_recovery_integration.py:66` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_a4_recovery_integration.py:73` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_a4_recovery_integration.py:74` | `reference rt` | `` | `assert rt.recovery.authorize("widget-svc").risk_tier == 2, "fixture assumption"` |
| test | `tests/test_a4_recovery_integration.py:75` | `reference rt` | `` | `return rt` |
| test | `tests/test_a4_recovery_integration.py:80` | `reference rt` | `` | `led = IdempotencyLedger(ledger_path(rt))` |
| test | `tests/test_a4_recovery_integration.py:87` | `reference authorized_rt` | `` | `led = IdempotencyLedger(ledger_path(authorized_rt))` |
| test | `tests/test_a4_recovery_integration.py:98` | `reference rt` | `` | `rt.autonomy.set_level(level, by="test-operator", operator=True)` |
| test | `tests/test_a4_recovery_integration.py:180` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:189` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:190` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher,` |
| test | `tests/test_a4_recovery_integration.py:194` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("restart", "widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:206` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:209` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:210` | `reference authorized_rt` | `` | `authorized_rt, mission_id,` |
| test | `tests/test_a4_recovery_integration.py:218` | `.run_step(` | `runner` | `runner.run_step(recovery_step("restart", "widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:231` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:239` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:240` | `reference rt` | `` | `rt, mission_id, lambda step: spying_executor(step.get("action"), step["service"]),` |
| test | `tests/test_a4_recovery_integration.py:246` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("restart", "database", risk_tier=1))` |
| test | `tests/test_a4_recovery_integration.py:260` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:268` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:269` | `reference rt` | `` | `rt, mission_id, lambda step: spying_executor(step.get("action"), step["service"]),` |
| test | `tests/test_a4_recovery_integration.py:275` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("restart", "database:replica", risk_tier=1))` |
| test | `tests/test_a4_recovery_integration.py:287` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:295` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:296` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher, ledger=authorized_ledger,` |
| test | `tests/test_a4_recovery_integration.py:300` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("delete_everything", "widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:320` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:321` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:322` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher, ledger=authorized_ledger,` |
| test | `tests/test_a4_recovery_integration.py:326` | `.run_step(` | `runner` | `runner.run_step(recovery_step("restart", "widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:341` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:342` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher, ledger=authorized_ledger,` |
| test | `tests/test_a4_recovery_integration.py:345` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("restart", "widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:366` | `reference authorized_rt` | `` | `authorized_rt.recovery.pre_authorized.add("unhealthy-widget-svc")` |
| test | `tests/test_a4_recovery_integration.py:367` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:370` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:371` | `reference authorized_rt` | `` | `authorized_rt, mission_id,` |
| test | `tests/test_a4_recovery_integration.py:379` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("restart", "UNHEALTHY-widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:394` | `reference authorized_rt` | `` | `authorized_rt.recovery.pre_authorized.add("fail-widget-svc")` |
| test | `tests/test_a4_recovery_integration.py:395` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:397` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:398` | `reference authorized_rt` | `` | `authorized_rt, mission_id,` |
| test | `tests/test_a4_recovery_integration.py:404` | `reference authorized_rt` | `` | `before = authorized_rt.recovery.state()["recoveries_in_window"]` |
| test | `tests/test_a4_recovery_integration.py:406` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("restart", "FAIL-widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:410` | `reference authorized_rt` | `` | `after = authorized_rt.recovery.state()["recoveries_in_window"]` |
| test | `tests/test_a4_recovery_integration.py:421` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:423` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:424` | `reference authorized_rt` | `` | `authorized_rt, mission_id,` |
| test | `tests/test_a4_recovery_integration.py:430` | `reference authorized_rt` | `` | `before = authorized_rt.recovery.state()["recoveries_in_window"]` |
| test | `tests/test_a4_recovery_integration.py:432` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step("nuke_everything", "widget-svc"))` |
| test | `tests/test_a4_recovery_integration.py:435` | `reference authorized_rt` | `` | `after = authorized_rt.recovery.state()["recoveries_in_window"]` |
| test | `tests/test_a4_recovery_integration.py:445` | `reference authorized_rt` | `` | `authorized_rt.recovery.pre_authorized.add("fail-widget-svc")` |
| test | `tests/test_a4_recovery_integration.py:446` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_a4_recovery_integration.py:448` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_a4_recovery_integration.py:449` | `reference authorized_rt` | `` | `authorized_rt, mission_id,` |
| test | `tests/test_a4_recovery_integration.py:461` | `.run_step(` | `runner` | `last_outcome = runner.run_step(` |
| test | `tests/test_a5_gate.py:354` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `threads = [threading.Thread(target=worker) for _ in range(n_threads)]` |
| test | `tests/test_a5_gate.py:400` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `threads = [threading.Thread(target=worker) for _ in range(6)]` |
| test | `tests/test_bootstrap.py:51` | `Runtime(` | `` | `runtime = Runtime()` |
| test | `tests/test_bootstrap.py:83` | `.preflight(` | `nominal_preflight(env, monkeypatch, halted=False)` | `report = nominal_preflight(env, monkeypatch, halted=False).preflight()` |
| test | `tests/test_bootstrap.py:83` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `report = nominal_preflight(env, monkeypatch, halted=False).preflight()` |
| test | `tests/test_bootstrap.py:93` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False)` |
| test | `tests/test_bootstrap.py:95` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:102` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False)` |
| test | `tests/test_bootstrap.py:105` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:116` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False)` |
| test | `tests/test_bootstrap.py:119` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:127` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False)` |
| test | `tests/test_bootstrap.py:130` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:139` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False)` |
| test | `tests/test_bootstrap.py:146` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:154` | `.preflight(` | `nominal_preflight(env, monkeypatch, halted=True)` | `report = nominal_preflight(env, monkeypatch, halted=True).preflight()` |
| test | `tests/test_bootstrap.py:154` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `report = nominal_preflight(env, monkeypatch, halted=True).preflight()` |
| test | `tests/test_bootstrap.py:163` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=True, data_writable=False)` |
| test | `tests/test_bootstrap.py:178` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:193` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False, data_writable=False)` |
| test | `tests/test_bootstrap.py:195` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:203` | `.preflight(` | `Runtime()` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:203` | `Runtime(` | `` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:213` | `.preflight(` | `Runtime()` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:213` | `Runtime(` | `` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:239` | `Runtime(` | `` | `runtime = Runtime()` |
| test | `tests/test_bootstrap.py:255` | `Runtime(` | `` | `runtime = Runtime()` |
| test | `tests/test_bootstrap.py:279` | `.preflight(` | `Runtime()` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:279` | `Runtime(` | `` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:282` | `Runtime(` | `` | `assert Runtime().kill_switch.status().halted is True` |
| test | `tests/test_bootstrap.py:287` | `.preflight(` | `Runtime()` | `assert Runtime().preflight()["halted"] is False` |
| test | `tests/test_bootstrap.py:287` | `Runtime(` | `` | `assert Runtime().preflight()["halted"] is False` |
| test | `tests/test_bootstrap.py:302` | `.preflight(` | `Runtime()` | `assert Runtime().preflight()["checks"]["running_as_root"] is False` |
| test | `tests/test_bootstrap.py:302` | `Runtime(` | `` | `assert Runtime().preflight()["checks"]["running_as_root"] is False` |
| test | `tests/test_bootstrap.py:317` | `.preflight(` | `Runtime()` | `report = Runtime().preflight()      # must not raise` |
| test | `tests/test_bootstrap.py:317` | `Runtime(` | `` | `report = Runtime().preflight()      # must not raise` |
| test | `tests/test_bootstrap.py:328` | `.preflight(` | `Runtime()` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:328` | `Runtime(` | `` | `report = Runtime().preflight()` |
| test | `tests/test_bootstrap.py:338` | `core.bootstrap.main(` | `` | `assert main(["preflight"]) == 1` |
| test | `tests/test_bootstrap.py:345` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False)` |
| test | `tests/test_bootstrap.py:346` | `.preflight(` | `runtime` | `report = runtime.preflight()` |
| test | `tests/test_bootstrap.py:351` | `core.bootstrap.main(` | `` | `assert main(["preflight"]) == 0` |
| test | `tests/test_bootstrap.py:360` | `wrapper nominal_preflight() [def :49 -> Runtime(]` | `` | `runtime = nominal_preflight(env, monkeypatch, halted=False, data_writable=False)` |
| test | `tests/test_bootstrap.py:363` | `core.bootstrap.main(` | `` | `assert main(["preflight"]) == 1` |
| test | `tests/test_bootstrap.py:372` | `core.bootstrap.main(` | `` | `assert main(["status"]) == 0` |
| test | `tests/test_bootstrap.py:400` | `core.bootstrap.main(` | `` | `assert main(["preflight"]) == 1` |
| test | `tests/test_bootstrap.py:413` | `core.bootstrap.main(` | `` | `assert main(["status"]) == 1` |
| test | `tests/test_bootstrap.py:422` | `Runtime(` | `` | `runtime = Runtime()` |
| test | `tests/test_campaign_registration.py:65` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(tmp_path / "dl.db", "NORMAL-1")` |
| test | `tests/test_campaign_registration.py:90` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:97` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total2, committed2 = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:125` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:186` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:210` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:236` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `threads = [threading.Thread(target=worker) for _ in range(3)]` |
| test | `tests/test_campaign_registration.py:243` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:289` | `helper-invocation Thread(target=actor) [unresolved]` | `` | `t1 = threading.Thread(target=actor, args=("original",))` |
| test | `tests/test_campaign_registration.py:290` | `helper-invocation Thread(target=actor) [unresolved]` | `` | `t2 = threading.Thread(target=actor, args=("recovery",))` |
| test | `tests/test_campaign_registration.py:299` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:343` | `helper-invocation Thread(target=original_worker) [unresolved]` | `` | `threads = [threading.Thread(target=original_worker)]` |
| test | `tests/test_campaign_registration.py:344` | `helper-invocation Thread(target=recovery_worker) [unresolved]` | `` | `threads += [threading.Thread(target=recovery_worker, args=(i,)) for i in range(n_recovery)]` |
| test | `tests/test_campaign_registration.py:351` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_campaign_registration.py:409` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(tmp_path / "dl.db", "DIVERGE-1")` |
| test | `tests/test_campaign_registration.py:437` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `t1 = threading.Thread(target=worker, args=(payload_a,))` |
| test | `tests/test_campaign_registration.py:438` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `t2 = threading.Thread(target=worker, args=(payload_b,))` |
| test | `tests/test_campaign_registration.py:443` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, "DIVERGE-2")` |
| test | `tests/test_campaign_registration.py:470` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(tmp_path / "dl.db", campaign_id)` |
| test | `tests/test_campaign_registration.py:525` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(tmp_path / "dl.db", campaign_id)` |
| test | `tests/test_campaign_registration.py:611` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(tmp_path / "dl.db", campaign_id)` |
| test | `tests/test_campaign_registration.py:649` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(tmp_path / "dl.db", campaign_id)` |
| test | `tests/test_campaign_registration.py:748` | `helper-invocation Thread(target=register_worker) [unresolved]` | `` | `threads = [threading.Thread(target=register_worker) for _ in range(n_register_workers)]` |
| test | `tests/test_campaign_registration.py:749` | `helper-invocation Thread(target=abandoner) [unresolved]` | `` | `threads.append(threading.Thread(target=abandoner))` |
| test | `tests/test_campaign_registration.py:763` | `AuditLog-helper call _decision_ledger_truth() [def :44]` | `` | `total, committed = _decision_ledger_truth(dl_db, campaign_id)` |
| test | `tests/test_codex_cli_dispatcher.py:470` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_codex_cli_dispatcher.py:479` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_codex_cli_dispatcher.py:486` | `.run_step(` | `runner` | `outcome = runner.run_step({` |
| test | `tests/test_continuous_cycle.py:40` | `.run_one_step(` | `cycle` | `lambda payload, rt: cycle.run_one_step(payload, rt))` |
| test | `tests/test_continuous_cycle.py:40` | `reference rt` | `` | `lambda payload, rt: cycle.run_one_step(payload, rt))` |
| test | `tests/test_continuous_cycle.py:111` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_continuous_cycle.py:124` | `.preflight(` | `rt` | `real_report = rt.preflight()` |
| test | `tests/test_continuous_cycle.py:124` | `reference rt` | `` | `real_report = rt.preflight()` |
| test | `tests/test_continuous_cycle.py:131` | `reference rt` | `` | `rt.preflight = lambda: simulated` |
| test | `tests/test_continuous_cycle.py:237` | `.preflight(` | `rt` | `assert rt.preflight()["go"] is False, (` |
| test | `tests/test_continuous_cycle.py:237` | `reference rt` | `` | `assert rt.preflight()["go"] is False, (` |
| test | `tests/test_continuous_cycle.py:246` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:247` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:255` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:255` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:262` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:263` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:271` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:271` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:277` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:278` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:286` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:286` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:292` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:293` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": False},` |
| test | `tests/test_continuous_cycle.py:309` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:309` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:310` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:316` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:317` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:337` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:337` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:338` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:344` | `reference rt` | `` | `first = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:344` | `run_one_continuous_cycle(` | `` | `first = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:346` | `reference rt` | `` | `second = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:346` | `run_one_continuous_cycle(` | `` | `second = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:355` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:355` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:356` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:362` | `reference rt` | `` | `first = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:362` | `run_one_continuous_cycle(` | `` | `first = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:366` | `reference rt` | `` | `second = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:366` | `run_one_continuous_cycle(` | `` | `second = run_one_continuous_cycle(rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True}, high_risk_actions=())` |
| test | `tests/test_continuous_cycle.py:378` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:378` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:383` | `run_continuous_cycle(` | `` | `report = run_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:384` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:395` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:395` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:401` | `run_continuous_cycle(` | `` | `report = run_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:402` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:419` | `run_continuous_cycle(` | `` | `report = run_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:420` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:437` | `reference rt` | `` | `simulate_hardened_preflight(rt)  # static: won't itself reflect the later live trip` |
| test | `tests/test_continuous_cycle.py:437` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)  # static: won't itself reflect the later live trip` |
| test | `tests/test_continuous_cycle.py:438` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:450` | `reference rt` | `` | `rt.kill_switch.trip(reason="mid-mission test halt", by="test")` |
| test | `tests/test_continuous_cycle.py:453` | `run_continuous_cycle(` | `` | `run_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:454` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:472` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:472` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:473` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:490` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:491` | `reference rt` | `` | `rt, thread_ledger, thread_cs, "O1", objectives_path,` |
| test | `tests/test_continuous_cycle.py:500` | `helper-invocation Thread(target=worker) [resolved]` | `` | `threads = [threading.Thread(target=worker) for _ in range(n_threads)]` |
| test | `tests/test_continuous_cycle.py:500` | `reference worker` | `` | `threads = [threading.Thread(target=worker) for _ in range(n_threads)]` |
| test | `tests/test_continuous_cycle.py:542` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:542` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:543` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:556` | `reference rt` | `` | `intent_ledger = IdempotencyLedger(ledger_path(rt))` |
| test | `tests/test_continuous_cycle.py:561` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:562` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:575` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:575` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:576` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:592` | `reference rt` | `` | `intents = IdempotencyLedger(ledger_path(rt))` |
| test | `tests/test_continuous_cycle.py:595` | `run_one_continuous_cycle(` | `` | `return run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:596` | `reference rt` | `` | `rt, ledger, cs, "O1", path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:601` | `reference run` | `` | `run=run, cs=cs, path=path, mission_id=mission_id, steps=steps, intents=intents,` |
| test | `tests/test_continuous_cycle.py:623` | `reference rt` | `` | `return rt.audit.conn.execute(` |
| test | `tests/test_continuous_cycle.py:637` | `reference f041_mission` | `` | `m = f041_mission` |
| test | `tests/test_continuous_cycle.py:665` | `wrapper run() [def :594 -> run_one_continuous_cycle(]` | `m` | `result = m.run()` |
| test | `tests/test_continuous_cycle.py:684` | `reference rt` | `` | `assert rt.audit.reconstruct(step_result["correlation_id"]).status.value == "succeeded"` |
| test | `tests/test_continuous_cycle.py:697` | `reference f041_mission` | `` | `m = f041_mission` |
| test | `tests/test_continuous_cycle.py:714` | `wrapper run() [def :594 -> run_one_continuous_cycle(]` | `m` | `result = m.run()` |
| test | `tests/test_continuous_cycle.py:762` | `reference f041_mission` | `` | `m = f041_mission` |
| test | `tests/test_continuous_cycle.py:781` | `wrapper run() [def :594 -> run_one_continuous_cycle(]` | `m` | `first = m.run()` |
| test | `tests/test_continuous_cycle.py:789` | `reference rt` | `` | `audit_before = rt.audit.conn.execute("SELECT * FROM audit_log ORDER BY seq").fetchall()` |
| test | `tests/test_continuous_cycle.py:790` | `reference rt` | `` | `by_correlation = [_f041_audit_rows(rt, r["correlation_id"]) for r in first.step_results]` |
| test | `tests/test_continuous_cycle.py:793` | `wrapper run() [def :594 -> run_one_continuous_cycle(]` | `m` | `second = m.run()` |
| test | `tests/test_continuous_cycle.py:803` | `reference rt` | `` | `assert _f041_audit_rows(rt, first.step_results[i]["correlation_id"]) == by_correlation[i]` |
| test | `tests/test_continuous_cycle.py:804` | `reference rt` | `` | `assert rt.audit.conn.execute("SELECT * FROM audit_log ORDER BY seq").fetchall() == (` |
| test | `tests/test_continuous_cycle.py:805` | `reference rt` | `` | `audit_before + _f041_audit_rows(rt, second.step_results[2]["correlation_id"])` |
| test | `tests/test_continuous_cycle.py:816` | `reference f041_mission` | `` | `m = f041_mission` |
| test | `tests/test_continuous_cycle.py:836` | `wrapper run() [def :594 -> run_one_continuous_cycle(]` | `m` | `first = m.run()` |
| test | `tests/test_continuous_cycle.py:847` | `wrapper run() [def :594 -> run_one_continuous_cycle(]` | `m` | `second = m.run()` |
| test | `tests/test_continuous_cycle.py:944` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_continuous_cycle.py:954` | `reference rt` | `` | `cs_path = os.path.join(rt.data, RECOVERY_CLAIM_STATE_FILENAME)` |
| test | `tests/test_continuous_cycle.py:970` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:970` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:971` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:979` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:980` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:1038` | `wrapper _authorized_rt_for() [def :936 -> Runtime(]` | `` | `rt = _authorized_rt_for(env, monkeypatch, "widget-svc")` |
| test | `tests/test_continuous_cycle.py:1039` | `reference rt` | `` | `assert rt.recovery.authorize("widget-svc").risk_tier == 2, "fixture assumption"` |
| test | `tests/test_continuous_cycle.py:1040` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:1040` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:1041` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_continuous_cycle.py:1042` | `reference rt` | `` | `_write_fresh_reconciliation_heartbeat(rt)` |
| test | `tests/test_continuous_cycle.py:1066` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:1067` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:1092` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:1092` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:1104` | `run_continuous_cycle(` | `` | `report = run_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:1105` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_continuous_cycle.py:1119` | `reference run_continuous_cycle` | `` | `@pytest.mark.parametrize("driver", [run_one_continuous_cycle, run_continuous_cycle])` |
| test | `tests/test_continuous_cycle.py:1119` | `reference run_one_continuous_cycle` | `` | `@pytest.mark.parametrize("driver", [run_one_continuous_cycle, run_continuous_cycle])` |
| test | `tests/test_continuous_cycle.py:1122` | `reference rt` | `` | `driver(rt, None, None, "O1", "unused.json", _envelope("O1"), {"hostA": True})` |
| test | `tests/test_continuous_cycle.py:1126` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:1126` | `wrapper simulate_hardened_preflight() [def :114 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_continuous_cycle.py:1138` | `run_one_continuous_cycle(` | `` | `result = run_one_continuous_cycle(` |
| test | `tests/test_continuous_cycle.py:1139` | `reference rt` | `` | `rt, ledger, cs, "O1", objectives_path, _envelope("O1"), {"hostA": True},` |
| test | `tests/test_coordinator.py:236` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `threads = [threading.Thread(target=worker) for _ in range(n_threads)]` |
| test | `tests/test_cp13_proposal.py:59` | `.run_one_step(` | `route` | `route.run_one_step({"mission_id": "not-even-validated", "step": {"service": "demo.service"}, **config}, rt)` |
| test | `tests/test_cp13_proposal.py:65` | `.run_one_step(` | `route` | `assert route.run_one_step({"dispatcher": []}, rt) == {"preflight": {"go": False}, "dispatched": False}` |
| test | `tests/test_cp13_proposal.py:72` | `core.route_entrypoint.main(` | `route` | `assert route.main() == 3` |
| test | `tests/test_cp13_proposal.py:97` | `core.route_entrypoint.main(` | `route` | `assert route.main() == 2` |
| test | `tests/test_decision_ledger_concurrency.py:33` | `helper-invocation Thread(target=run) [unresolved]` | `` | `threads = [threading.Thread(target=run, args=(job, future), daemon=True)` |
| test | `tests/test_f108_proposal.py:55` | `.supervise(` | `f108` | `first = f108.supervise(payload(), rt)` |
| test | `tests/test_f108_proposal.py:63` | `.supervise(` | `f108` | `second = f108.supervise(payload(), rt)` |
| test | `tests/test_f108_proposal.py:117` | `.supervise(` | `f108` | `result = f108.supervise(request, rt)` |
| test | `tests/test_f108_proposal.py:130` | `core.route_entrypoint.main(` | `` | `assert main() == 9` |
| test | `tests/test_f108_proposal.py:166` | `core.f108_worker.work(` | `` | `assert work(str(tmp_path),attempt) == 0` |
| test | `tests/test_f108_proposal.py:176` | `core.route_entrypoint.main(` | `` | `assert main() == code` |
| test | `tests/test_f108_proposal.py:274` | `.launch_one(` | `launcher` | `launcher.launch_one(connection, str(tmp_path), attempt)` |
| test | `tests/test_f108_proposal.py:305` | `.reconcile_terminal(` | `launcher` | `assert not launcher.reconcile_terminal(connection, rt.data, attempt, proc, lambda _: True)` |
| test | `tests/test_f108_proposal.py:307` | `.reconcile_terminal(` | `launcher` | `assert not launcher.reconcile_terminal(connection, rt.data, attempt, proc, lambda _: False)` |
| test | `tests/test_f108_proposal.py:308` | `.reconcile_terminal(` | `launcher` | `assert not launcher.reconcile_terminal(connection, rt.data, attempt, proc, lambda _: True)` |
| test | `tests/test_f108_proposal.py:316` | `.reconcile_terminal(` | `launcher` | `assert not launcher.reconcile_terminal(connection, rt.data, attempt, proc, lambda _: True)` |
| test | `tests/test_f108_proposal.py:325` | `.reconcile_terminal(` | `launcher` | `assert launcher.reconcile_terminal(connection, rt.data, attempt, proc, lambda _: True)` |
| test | `tests/test_f108_proposal.py:329` | `.supervise(` | `f108` | `relayed = f108.supervise(payload(), rt)` |
| test | `tests/test_f108_proposal.py:361` | `core.f108_worker.work(` | `` | `assert work(str(tmp_path), attempt) == 0` |
| test | `tests/test_f108_proposal.py:370` | `.reconcile_terminal(` | `launcher` | `assert not launcher.reconcile_terminal(` |
| test | `tests/test_f108_proposal.py:372` | `.reconcile_terminal(` | `launcher` | `assert launcher.reconcile_terminal(` |
| test | `tests/test_f108_proposal.py:378` | `.supervise(` | `f108` | `relayed = f108.supervise(payload(), FakeRuntime(tmp_path))` |
| test | `tests/test_f108_recovery_proposal.py:33` | `helper-invocation map(target=str) [unresolved]` | `` | `return subprocess.run([sys.executable,"-c",script,*map(str,args)],` |
| test | `tests/test_f108_recovery_proposal.py:47` | `.supervise(` | `f108` | `repeat = f108.supervise(request(),rt)` |
| test | `tests/test_f108_recovery_proposal.py:58` | `subprocess -c code core.f108_worker` | `` | `script = ("import os,sys; from core import f108_supervision as f; "` |
| test | `tests/test_f108_recovery_proposal.py:72` | `wrapper assert_blocked() [def :46 -> f108.supervise(]` | `` | `assert_blocked(rt,attempt)` |
| test | `tests/test_f108_recovery_proposal.py:94` | `wrapper assert_blocked() [def :46 -> f108.supervise(]` | `` | `assert_blocked(rt,attempt)` |
| test | `tests/test_f108_recovery_proposal.py:103` | `subprocess -c code core.f108_worker` | `` | `script = ("import os,sys,time; from core import route_entrypoint as r; "` |
| test | `tests/test_f108_recovery_proposal.py:113` | `wrapper assert_blocked() [def :46 -> f108.supervise(]` | `` | `assert_blocked(rt,attempt)` |
| test | `tests/test_f108_recovery_proposal.py:122` | `subprocess -c code core.f108_worker` | `` | `script = ("import os,sys; from core import route_entrypoint as r; "` |
| test | `tests/test_f108_recovery_proposal.py:132` | `wrapper assert_blocked() [def :46 -> f108.supervise(]` | `` | `assert_blocked(rt,attempt)` |
| test | `tests/test_f108_recovery_proposal.py:141` | `subprocess -c code core.f108_worker` | `` | `script = ("import os,sys; from core import route_entrypoint as r; "` |
| test | `tests/test_f108_recovery_proposal.py:153` | `wrapper assert_blocked() [def :46 -> f108.supervise(]` | `` | `assert_blocked(rt,attempt)` |
| test | `tests/test_f108_recovery_proposal.py:159` | `.supervise(` | `f108` | `result = f108.supervise(request(),rt)` |
| test | `tests/test_f108_recovery_proposal.py:169` | `subprocess -m core.f108_worker` | `` | `proc = subprocess.Popen([sys.executable,"-m","core.f108_worker",rt.data,attempt],` |
| test | `tests/test_f108_recovery_proposal.py:179` | `wrapper assert_blocked() [def :46 -> f108.supervise(]` | `` | `assert_blocked(rt,attempt)` |
| test | `tests/test_f108_recovery_proposal.py:191` | `helper-invocation Thread(target=contender) [unresolved]` | `` | `threads = [threading.Thread(target=contender) for _ in range(2)]` |
| test | `tests/test_h0.py:860` | `helper-invocation Thread(target=writer) [resolved]` | `` | `threads = [threading.Thread(target=writer, args=(i,)) for i in range(4)]` |
| test | `tests/test_h0.py:897` | `helper-invocation Thread(target=initializer) [resolved]` | `` | `threads = [threading.Thread(target=initializer) for _ in range(worker_count)]` |
| test | `tests/test_h0.py:1014` | `AuditLog-helper call simulate_crash() [def :1008]` | `` | `simulate_crash()` |
| test | `tests/test_h0.py:1018` | `AuditLog-helper call simulate_crash() [def :1008]` | `` | `simulate_crash()` |
| test | `tests/test_h0.py:1178` | `helper-invocation Process(target=_audit_process_writer) [resolved]` | `` | `ctx.Process(` |
| test | `tests/test_h0.py:1215` | `helper-invocation Process(target=_hold_checkpoint_lock) [resolved]` | `` | `holder = ctx.Process(target=_hold_checkpoint_lock, args=(db_path, ready))` |
| test | `tests/test_mission_runner.py:75` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_mission_runner.py:80` | `reference rt` | `` | `led = IdempotencyLedger(ledger_path(rt))` |
| test | `tests/test_mission_runner.py:97` | `reference rt` | `` | `rt.autonomy.set_level(level, by="test-operator", operator=True)` |
| test | `tests/test_mission_runner.py:140` | `reference rt` | `` | `return rt.audit.conn.execute(` |
| test | `tests/test_mission_runner.py:152` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:153` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:153` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:156` | `.run(` | `runner` | `runner.run([make_step()])` |
| test | `tests/test_mission_runner.py:156` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step()])` |
| test | `tests/test_mission_runner.py:161` | `reference rt` | `` | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:171` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:172` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:172` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:176` | `.run(` | `runner` | `runner.run(plan)` |
| test | `tests/test_mission_runner.py:176` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run(plan)` |
| test | `tests/test_mission_runner.py:188` | `reference rt` | `` | `operator_sets(rt, level)           # OBSERVE is the unset default` |
| test | `tests/test_mission_runner.py:190` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:190` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:192` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=1)])` |
| test | `tests/test_mission_runner.py:192` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=1)])` |
| test | `tests/test_mission_runner.py:197` | `reference rt` | `` | `assert rt.audit.reconstruct(report.outcomes[0].correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:202` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.APPROVE_TO_ACT)      # unlocks Tier <= 1 only` |
| test | `tests/test_mission_runner.py:205` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:205` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:207` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=2, action="write_file")])` |
| test | `tests/test_mission_runner.py:207` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=2, action="write_file")])` |
| test | `tests/test_mission_runner.py:234` | `reference rt` | `` | `operator_sets(rt, level)` |
| test | `tests/test_mission_runner.py:237` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:237` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:239` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:239` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:258` | `reference rt` | `` | `operator_sets(rt, level)` |
| test | `tests/test_mission_runner.py:261` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:261` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:263` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:263` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:270` | `reference rt` | `` | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:276` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:279` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:279` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:281` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:281` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:287` | `reference rt` | `` | `phases = [(r[0], r[1], r[2]) for r in audit_rows(rt, outcome.correlation_id)]` |
| test | `tests/test_mission_runner.py:290` | `reference rt` | `` | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_mission_runner.py:301` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:330` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:331` | `reference rt` | `` | `rt, mission_id, dispatcher, ledger=ledger, approver=mutates_then_approves` |
| test | `tests/test_mission_runner.py:334` | `.run(` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:334` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:340` | `reference rt` | `` | `approvals = [r for r in audit_rows(rt, outcome.correlation_id) if r[0] == "approval"]` |
| test | `tests/test_mission_runner.py:345` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:354` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:355` | `reference rt` | `` | `rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:359` | `.run(` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:359` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:366` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:368` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:369` | `reference rt` | `` | `rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:373` | `.run(` | `runner` | `outcome = runner.run([make_step(risk_tier=3)]).outcomes[0]` |
| test | `tests/test_mission_runner.py:373` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `outcome = runner.run([make_step(risk_tier=3)]).outcomes[0]` |
| test | `tests/test_mission_runner.py:376` | `reference rt` | `` | `row for row in audit_rows(rt, outcome.correlation_id) if row[0] == "approval"` |
| test | `tests/test_mission_runner.py:386` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:388` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:389` | `reference rt` | `` | `rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:393` | `.run(` | `runner` | `outcome = runner.run([step]).outcomes[0]` |
| test | `tests/test_mission_runner.py:393` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `outcome = runner.run([step]).outcomes[0]` |
| test | `tests/test_mission_runner.py:395` | `reference rt` | `` | `row for row in audit_rows(rt, outcome.correlation_id) if row[0] == "approval"` |
| test | `tests/test_mission_runner.py:404` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:405` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:406` | `reference rt` | `` | `rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:410` | `.run(` | `runner` | `outcome = runner.run([make_step(risk_tier=3)]).outcomes[0]` |
| test | `tests/test_mission_runner.py:410` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `outcome = runner.run([make_step(risk_tier=3)]).outcomes[0]` |
| test | `tests/test_mission_runner.py:413` | `reference rt` | `` | `row for row in audit_rows(rt, outcome.correlation_id) if row[0] == "approval"` |
| test | `tests/test_mission_runner.py:424` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:434` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:435` | `reference rt` | `` | `rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:439` | `.run(` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:439` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:446` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:449` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:449` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:451` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="delete", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:451` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="delete", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:457` | `reference rt` | `` | `(r[0], r[1], r[2]) for r in audit_rows(rt, outcome.correlation_id)` |
| test | `tests/test_mission_runner.py:459` | `reference rt` | `` | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:461` | `reference rt` | `` | `assert "intent" not in [r[0] for r in audit_rows(rt, outcome.correlation_id)]` |
| test | `tests/test_mission_runner.py:465` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:467` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)   # approver=None` |
| test | `tests/test_mission_runner.py:467` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)   # approver=None` |
| test | `tests/test_mission_runner.py:469` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:469` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:475` | `reference rt` | `` | `approvals = [r for r in audit_rows(rt, outcome.correlation_id) if r[0] == "approval"]` |
| test | `tests/test_mission_runner.py:495` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:502` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:502` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:506` | `.run(` | `runner` | `runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:506` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:519` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:523` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.OBSERVE)  # operator drops the dial WHILE pending` |
| test | `tests/test_mission_runner.py:526` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:526` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:529` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:529` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:549` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:553` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.APPROVE_TO_ACT)  # still permits Tier <=1` |
| test | `tests/test_mission_runner.py:559` | `MissionRunner(` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:559` | `reference authorized_rt` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:563` | `.run(` | `runner` | `report = runner.run([recovery_step(1)])  # declared tier is irrelevant; authoritative is 2` |
| test | `tests/test_mission_runner.py:563` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(1)])  # declared tier is irrelevant; authoritative is 2` |
| test | `tests/test_mission_runner.py:576` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:578` | `reference authorized_rt` | `` | `authorizer = authorized_rt.recovery` |
| test | `tests/test_mission_runner.py:592` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:593` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:598` | `.run(` | `runner` | `report = runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:598` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:612` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:614` | `reference authorized_rt` | `` | `authorizer = authorized_rt.recovery` |
| test | `tests/test_mission_runner.py:624` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:625` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:630` | `.run(` | `runner` | `report = runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:630` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:640` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:642` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:642` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:649` | `.run(` | `runner` | `report = runner.run(plan)` |
| test | `tests/test_mission_runner.py:649` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run(plan)` |
| test | `tests/test_mission_runner.py:664` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:667` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:667` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:669` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="write_file",` |
| test | `tests/test_mission_runner.py:669` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="write_file",` |
| test | `tests/test_mission_runner.py:681` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:683` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:683` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:685` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=1, action="write_file",` |
| test | `tests/test_mission_runner.py:685` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=1, action="write_file",` |
| test | `tests/test_mission_runner.py:696` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:699` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:699` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:702` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="restart_service",` |
| test | `tests/test_mission_runner.py:702` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="restart_service",` |
| test | `tests/test_mission_runner.py:713` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:714` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:717` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:717` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:720` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:720` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:734` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:735` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:738` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:738` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:741` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:741` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:755` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:756` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:765` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:765` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:768` | `.run_step(` | `runner` | `outcome = runner.run_step(make_step(risk_tier=2, action="not_a_recovery_verb",` |
| test | `tests/test_mission_runner.py:781` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:783` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:783` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:795` | `Runtime(` | `` | `operator_sets_rt = Runtime()` |
| test | `tests/test_mission_runner.py:804` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:809` | `.run_step(` | `runner` | `outcome = runner.run_step(make_step(risk_tier=3, action="not_a_recovery_verb",` |
| test | `tests/test_mission_runner.py:827` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:828` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:831` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:831` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:834` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:834` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:843` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:851` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:852` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:854` | `MissionRunner(` | `` | `holder = MissionRunner(` |
| test | `tests/test_mission_runner.py:855` | `reference rt` | `` | `rt,` |
| test | `tests/test_mission_runner.py:868` | `MissionRunner(` | `` | `loser = MissionRunner(` |
| test | `tests/test_mission_runner.py:869` | `reference rt` | `` | `rt,` |
| test | `tests/test_mission_runner.py:879` | `.run_step(` | `loser` | `outcome = loser.run_step(step)` |
| test | `tests/test_mission_runner.py:887` | `reference rt` | `` | `rows = audit_rows(rt, outcome.correlation_id)` |
| test | `tests/test_mission_runner.py:892` | `reference rt` | `` | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:907` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:908` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:920` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:920` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:924` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:924` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:929` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1, "blast radius was not consumed"` |
| test | `tests/test_mission_runner.py:963` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:964` | `reference rt` | `` | `rt,` |
| test | `tests/test_mission_runner.py:988` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:989` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1001` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:1002` | `reference rt` | `` | `rt,` |
| test | `tests/test_mission_runner.py:1011` | `.run(` | `runner` | `report = runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:1011` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:1032` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:1033` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1046` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1046` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1051` | `.run(` | `runner` | `runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:1051` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(risk_tier=2, action="restart_service",` |
| test | `tests/test_mission_runner.py:1055` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1, "blast radius was not consumed"` |
| test | `tests/test_mission_runner.py:1103` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:1104` | `reference rt` | `` | `assert rt.recovery.authorize("widget").risk_tier == 2, "fixture assumption"` |
| test | `tests/test_mission_runner.py:1105` | `reference rt` | `` | `return rt` |
| test | `tests/test_mission_runner.py:1117` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.APPROVE_TO_ACT)` |
| test | `tests/test_mission_runner.py:1120` | `MissionRunner(` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1120` | `reference authorized_rt` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1124` | `.run(` | `runner` | `report = runner.run([recovery_step(declared_tier)])` |
| test | `tests/test_mission_runner.py:1124` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(declared_tier)])` |
| test | `tests/test_mission_runner.py:1131` | `reference authorized_rt` | `` | `assert authorized_rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:1133` | `reference authorized_rt` | `` | `assert authorized_rt.recovery.state()["recoveries_in_window"] == 0` |
| test | `tests/test_mission_runner.py:1137` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.APPROVE_TO_ACT)` |
| test | `tests/test_mission_runner.py:1138` | `MissionRunner(` | `` | `runner = MissionRunner(authorized_rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:1138` | `reference authorized_rt` | `` | `runner = MissionRunner(authorized_rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:1142` | `.run(` | `runner` | `report = runner.run([recovery_step(1)])` |
| test | `tests/test_mission_runner.py:1142` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(1)])` |
| test | `tests/test_mission_runner.py:1144` | `reference authorized_rt` | `` | `rows = authorized_rt.audit.conn.execute(` |
| test | `tests/test_mission_runner.py:1166` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1169` | `MissionRunner(` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1169` | `reference authorized_rt` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1173` | `.run(` | `runner` | `report = runner.run([recovery_step(3)])` |
| test | `tests/test_mission_runner.py:1173` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(3)])` |
| test | `tests/test_mission_runner.py:1185` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1188` | `MissionRunner(` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1188` | `reference authorized_rt` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1192` | `.run(` | `runner` | `report = runner.run([recovery_step(1)])` |
| test | `tests/test_mission_runner.py:1192` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(1)])` |
| test | `tests/test_mission_runner.py:1198` | `reference authorized_rt` | `` | `assert authorized_rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:1216` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1219` | `MissionRunner(` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1219` | `reference authorized_rt` | `` | `runner = MissionRunner(authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1225` | `.run(` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:1225` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:1260` | `reference authorized_rt` | `` | `operator_sets(authorized_rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1268` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_mission_runner.py:1269` | `reference authorized_rt` | `` | `authorized_rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1276` | `.run(` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:1276` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([step])` |
| test | `tests/test_mission_runner.py:1288` | `reference authorized_rt` | `` | `assert authorized_rt.recovery.state()["recoveries_in_window"] == 0, (` |
| test | `tests/test_mission_runner.py:1295` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.APPROVE_TO_ACT)` |
| test | `tests/test_mission_runner.py:1297` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1297` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1299` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=1, action="read_file")])` |
| test | `tests/test_mission_runner.py:1299` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=1, action="read_file")])` |
| test | `tests/test_mission_runner.py:1312` | `Runtime(` | `` | `rt = Runtime()                                    # JARVIS_AUTORECOVER_SERVICES empty` |
| test | `tests/test_mission_runner.py:1313` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1316` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:1316` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:1320` | `.run(` | `runner` | `report = runner.run([recovery_step(1, service="unlisted")])` |
| test | `tests/test_mission_runner.py:1320` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(1, service="unlisted")])` |
| test | `tests/test_mission_runner.py:1352` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1354` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1354` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1358` | `.run(` | `runner` | `runner.run(divergent_plan())` |
| test | `tests/test_mission_runner.py:1358` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run(divergent_plan())` |
| test | `tests/test_mission_runner.py:1361` | `reference rt` | `` | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:1366` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1368` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1368` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1372` | `.run(` | `runner` | `runner.run([make_step()])` |
| test | `tests/test_mission_runner.py:1372` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step()])` |
| test | `tests/test_mission_runner.py:1378` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1380` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, plan_budget=PlanBudget())` |
| test | `tests/test_mission_runner.py:1380` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, plan_budget=PlanBudget())` |
| test | `tests/test_mission_runner.py:1382` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=1)])` |
| test | `tests/test_mission_runner.py:1382` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=1)])` |
| test | `tests/test_mission_runner.py:1410` | `wrapper run() [def :2129 -> Runtime(]` | `subprocess` | `proc = subprocess.run(` |
| test | `tests/test_mission_runner.py:1423` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1428` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `first = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1428` | `MissionRunner(` | `` | `first = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1428` | `reference rt` | `` | `first = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1428` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `first = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1433` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `second = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1433` | `MissionRunner(` | `` | `second = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1433` | `reference rt` | `` | `second = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1433` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `second = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1442` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1446` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1446` | `MissionRunner(` | `` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1446` | `reference rt` | `` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1446` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1447` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `resumed = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1447` | `MissionRunner(` | `` | `resumed = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1447` | `reference rt` | `` | `resumed = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1447` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `resumed = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run(plan)` |
| test | `tests/test_mission_runner.py:1470` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1472` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1472` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1475` | `.run(` | `runner` | `runner.run([make_step(step_id="same"), make_step(step_id="same")])` |
| test | `tests/test_mission_runner.py:1475` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(step_id="same"), make_step(step_id="same")])` |
| test | `tests/test_mission_runner.py:1478` | `reference rt` | `` | `assert rt.audit.verify_chain()["rows"] == 0, "a rejected plan wrote an audit trail"` |
| test | `tests/test_mission_runner.py:1483` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1485` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1485` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1488` | `.run(` | `runner` | `runner.run([make_step(step_id="step-1"), make_step()])` |
| test | `tests/test_mission_runner.py:1488` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(step_id="step-1"), make_step()])` |
| test | `tests/test_mission_runner.py:1494` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1500` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1500` | `MissionRunner(` | `` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1500` | `reference rt` | `` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1500` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1508` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1514` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1514` | `MissionRunner(` | `` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1514` | `reference rt` | `` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1514` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([step])` |
| test | `tests/test_mission_runner.py:1534` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1544` | `.run(` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([resumed])` |
| test | `tests/test_mission_runner.py:1544` | `MissionRunner(` | `` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([resumed])` |
| test | `tests/test_mission_runner.py:1544` | `reference rt` | `` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([resumed])` |
| test | `tests/test_mission_runner.py:1544` | `wrapper run() [def :2129 -> Runtime(]` | `MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` | `report = MissionRunner(rt, mission_id, dispatcher, ledger=ledger).run([resumed])` |
| test | `tests/test_mission_runner.py:1577` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1580` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:1580` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver)` |
| test | `tests/test_mission_runner.py:1582` | `.run(` | `runner` | `report = runner.run(representative_plan())` |
| test | `tests/test_mission_runner.py:1582` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run(representative_plan())` |
| test | `tests/test_mission_runner.py:1588` | `reference rt` | `` | `chain = rt.audit.verify_chain()` |
| test | `tests/test_mission_runner.py:1591` | `reference rt` | `` | `statuses = [rt.audit.reconstruct(o.correlation_id).status for o in report.outcomes]` |
| test | `tests/test_mission_runner.py:1597` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)   # OBSERVE` |
| test | `tests/test_mission_runner.py:1597` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)   # OBSERVE` |
| test | `tests/test_mission_runner.py:1599` | `.run(` | `runner` | `report = runner.run(representative_plan())` |
| test | `tests/test_mission_runner.py:1599` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run(representative_plan())` |
| test | `tests/test_mission_runner.py:1602` | `reference rt` | `` | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `tests/test_mission_runner.py:1607` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1609` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1609` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1611` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=1, action="write_file", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:1611` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=1, action="write_file", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:1616` | `reference rt` | `` | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `tests/test_mission_runner.py:1617` | `reference rt` | `` | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `tests/test_mission_runner.py:1630` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1632` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1632` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1636` | `reference rt` | `` | `rt.audit, "record_intent",` |
| test | `tests/test_mission_runner.py:1639` | `.run_step(` | `runner` | `outcome = runner.run_step(step, 0)` |
| test | `tests/test_mission_runner.py:1650` | `reference rt` | `` | `status = rt.audit.reconstruct(outcome.correlation_id).status` |
| test | `tests/test_mission_runner.py:1654` | `.run_step(` | `runner` | `retry_outcome = runner.run_step(step, 0)` |
| test | `tests/test_mission_runner.py:1695` | `Runtime(` | `` | `operator_sets(Runtime(), AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1700` | `MissionRunner(` | `` | `runner = MissionRunner(Runtime(), mission_id_value, counting_dispatcher)` |
| test | `tests/test_mission_runner.py:1700` | `Runtime(` | `` | `runner = MissionRunner(Runtime(), mission_id_value, counting_dispatcher)` |
| test | `tests/test_mission_runner.py:1702` | `.run_step(` | `runner` | `outcomes[i] = runner.run_step(step, 0)` |
| test | `tests/test_mission_runner.py:1706` | `helper-invocation Thread(target=worker) [resolved]` | `` | `threads = [threading.Thread(target=worker, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_mission_runner.py:1706` | `reference worker` | `` | `threads = [threading.Thread(target=worker, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_mission_runner.py:1749` | `Runtime(` | `` | `operator_sets(Runtime(), AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1754` | `MissionRunner(` | `` | `runner = MissionRunner(Runtime(), mission_id_value, counting_dispatcher)` |
| test | `tests/test_mission_runner.py:1754` | `Runtime(` | `` | `runner = MissionRunner(Runtime(), mission_id_value, counting_dispatcher)` |
| test | `tests/test_mission_runner.py:1756` | `.run_step(` | `runner` | `outcomes[i] = runner.run_step(step, 0)` |
| test | `tests/test_mission_runner.py:1760` | `helper-invocation Thread(target=worker) [resolved]` | `` | `threads = [threading.Thread(target=worker, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_mission_runner.py:1760` | `reference worker` | `` | `threads = [threading.Thread(target=worker, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_mission_runner.py:1773` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1775` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)   # no approver` |
| test | `tests/test_mission_runner.py:1775` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)   # no approver` |
| test | `tests/test_mission_runner.py:1777` | `.run(` | `runner` | `report = runner.run([{"action": "mystery", "description": "no tier declared"}])` |
| test | `tests/test_mission_runner.py:1777` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([{"action": "mystery", "description": "no tier declared"}])` |
| test | `tests/test_mission_runner.py:1800` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.APPROVE_TO_ACT)` |
| test | `tests/test_mission_runner.py:1802` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1802` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1805` | `.run(` | `runner` | `runner.run([make_step(risk_tier=1, action="write_file", side_effect_free=False,` |
| test | `tests/test_mission_runner.py:1805` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(risk_tier=1, action="write_file", side_effect_free=False,` |
| test | `tests/test_mission_runner.py:1813` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.APPROVE_TO_ACT)` |
| test | `tests/test_mission_runner.py:1815` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1815` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1818` | `.run(` | `runner` | `runner.run([make_step(risk_tier=1, action="restart_service", service="",` |
| test | `tests/test_mission_runner.py:1818` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(risk_tier=1, action="restart_service", service="",` |
| test | `tests/test_mission_runner.py:1844` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1846` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1846` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1851` | `.run(` | `runner` | `runner.run([step])` |
| test | `tests/test_mission_runner.py:1851` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([step])` |
| test | `tests/test_mission_runner.py:1857` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1859` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1859` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1862` | `.run(` | `runner` | `runner.run(["restart the widget"])` |
| test | `tests/test_mission_runner.py:1862` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run(["restart the widget"])` |
| test | `tests/test_mission_runner.py:1869` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1871` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1871` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1874` | `.run(` | `runner` | `runner.run([make_step(risk_tier=1), make_step(risk_tier=1),` |
| test | `tests/test_mission_runner.py:1874` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(risk_tier=1), make_step(risk_tier=1),` |
| test | `tests/test_mission_runner.py:1878` | `reference rt` | `` | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:1891` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1893` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1893` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1898` | `.run_step(` | `runner` | `runner.run_step(step, 0)` |
| test | `tests/test_mission_runner.py:1909` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1914` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1914` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1917` | `.run(` | `runner` | `runner.run(plan)` |
| test | `tests/test_mission_runner.py:1917` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run(plan)` |
| test | `tests/test_mission_runner.py:1930` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1939` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1939` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1943` | `.run(` | `runner` | `runner.run(plan)` |
| test | `tests/test_mission_runner.py:1943` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run(plan)` |
| test | `tests/test_mission_runner.py:1950` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1952` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1952` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:1955` | `.run(` | `runner` | `runner.run([make_step(risk_tier=1, side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:1955` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([make_step(risk_tier=1, side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:1960` | `reference rt` | `` | `assert rt.audit.reconstruct(correlation_id).status is ActionStatus.UNKNOWN` |
| test | `tests/test_mission_runner.py:1968` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:1969` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:1976` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1976` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:1982` | `.run(` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:1982` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:1985` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1, "the halt cost us the record"` |
| test | `tests/test_mission_runner.py:1994` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:1995` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2002` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2002` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2008` | `.run(` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:2008` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:2011` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1, "blast radius was not consumed"` |
| test | `tests/test_mission_runner.py:2015` | `reference rt` | `` | `assert rt.audit.reconstruct(correlation_id).status is ActionStatus.UNKNOWN` |
| test | `tests/test_mission_runner.py:2028` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2029` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2042` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2042` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2047` | `.run(` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:2047` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:2050` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1, (` |
| test | `tests/test_mission_runner.py:2064` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2065` | `reference rt` | `` | `rt.recovery = RecordRecoveryExplodingAuthorizer(pre_authorized={"widget"})` |
| test | `tests/test_mission_runner.py:2066` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2069` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2069` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2072` | `.run_step(` | `runner` | `outcome = runner.run_step(recovery_step(2))` |
| test | `tests/test_mission_runner.py:2077` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:2084` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2085` | `reference rt` | `` | `rt.recovery = RecoveryAuthorizer(pre_authorized={"widget"})` |
| test | `tests/test_mission_runner.py:2086` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2093` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2093` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2097` | `.run_step(` | `runner` | `runner.run_step(recovery_step(2))` |
| test | `tests/test_mission_runner.py:2100` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:2104` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2105` | `reference rt` | `` | `rt.recovery = RecoveryAuthorizer(pre_authorized={"widget"})` |
| test | `tests/test_mission_runner.py:2106` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2108` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:2110` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatch, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2110` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatch, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2113` | `.run_step(` | `runner` | `assert runner.run_step(recovery_step(2)).status is StepStatus.DISPATCHED` |
| test | `tests/test_mission_runner.py:2114` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:2124` | `Runtime(` | `` | `operator_sets(Runtime(), AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2131` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2133` | `reference rt` | `` | `rt.recovery = PersistentRecoveryAuthorizer(` |
| test | `tests/test_mission_runner.py:2137` | `reference rt` | `` | `ledger = IdempotencyLedger(ledger_path(rt))` |
| test | `tests/test_mission_runner.py:2138` | `MissionRunner(` | `` | `runner = MissionRunner(rt, new_id(EntityType.MISSION), lambda step: dispatches.append(service),` |
| test | `tests/test_mission_runner.py:2138` | `reference rt` | `` | `runner = MissionRunner(rt, new_id(EntityType.MISSION), lambda step: dispatches.append(service),` |
| test | `tests/test_mission_runner.py:2143` | `reference rt` | `` | `original = rt.recovery.reserve_recovery` |
| test | `tests/test_mission_runner.py:2147` | `reference rt` | `` | `rt.recovery.reserve_recovery = reserve` |
| test | `tests/test_mission_runner.py:2149` | `.run_step(` | `runner` | `return runner.run_step(recovery_step(2, service=service)).status` |
| test | `tests/test_mission_runner.py:2153` | `reference rt` | `` | `rt.audit.close()` |
| test | `tests/test_mission_runner.py:2156` | `helper-invocation map(target=run) [resolved]` | `` | `results = list(pool.map(run, ["alpha", "beta"]))` |
| test | `tests/test_mission_runner.py:2156` | `reference run` | `` | `results = list(pool.map(run, ["alpha", "beta"]))` |
| test | `tests/test_mission_runner.py:2164` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2165` | `reference rt` | `` | `rt.recovery = RecoveryAuthorizer(pre_authorized={"widget"})` |
| test | `tests/test_mission_runner.py:2166` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2182` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2182` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2187` | `.run_step(` | `runner` | `runner.run_step(recovery_step(2))` |
| test | `tests/test_mission_runner.py:2189` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1` |
| test | `tests/test_mission_runner.py:2207` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_mission_runner.py:2208` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2219` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2219` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2225` | `.run(` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:2225` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([recovery_step(2)])` |
| test | `tests/test_mission_runner.py:2228` | `reference rt` | `` | `assert rt.recovery.state()["recoveries_in_window"] == 1, "blast radius still consumed"` |
| test | `tests/test_mission_runner.py:2235` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2237` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2237` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger,` |
| test | `tests/test_mission_runner.py:2242` | `.run(` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:2242` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([make_step(risk_tier=3, action="deploy", side_effect_free=False)])` |
| test | `tests/test_mission_runner.py:2250` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2251` | `core.mission_runner.MissionRunner(` | `` | `runner = _MR(rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:2251` | `reference rt` | `` | `runner = _MR(rt, mission_id, CountingDispatcher(), ledger=ledger,` |
| test | `tests/test_mission_runner.py:2266` | `Runtime(` | `` | `rt = Runtime()                                  # nothing pre-authorized` |
| test | `tests/test_mission_runner.py:2267` | `reference rt` | `` | `operator_sets(rt, AutonomyLevel.ACT_AND_REPORT)` |
| test | `tests/test_mission_runner.py:2270` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:2270` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger, approver=approver,` |
| test | `tests/test_mission_runner.py:2274` | `.run(` | `runner` | `report = runner.run([recovery_step(3, service="unlisted")])` |
| test | `tests/test_mission_runner.py:2274` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `report = runner.run([recovery_step(3, service="unlisted")])` |
| test | `tests/test_mission_runner.py:2445` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:2445` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, dispatcher, ledger=ledger)` |
| test | `tests/test_mission_runner.py:2449` | `.run(` | `runner` | `runner.run([step])` |
| test | `tests/test_mission_runner.py:2449` | `wrapper run() [def :2129 -> Runtime(]` | `runner` | `runner.run([step])` |
| test | `tests/test_mission_runner.py:2451` | `.run_step(` | `runner` | `runner.run_step(step)` |
| test | `tests/test_mission_runner.py:2499` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, CountingDispatcher(), ledger=ledger, guard_provider=provider)` |
| test | `tests/test_mission_runner.py:2499` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, CountingDispatcher(), ledger=ledger, guard_provider=provider)` |
| test | `tests/test_mission_runner.py:2526` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, CountingDispatcher(), ledger=ledger, guard_provider=provider)` |
| test | `tests/test_mission_runner.py:2526` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, CountingDispatcher(), ledger=ledger, guard_provider=provider)` |
| test | `tests/test_mission_runner.py:2553` | `MissionRunner(` | `` | `runner = MissionRunner(rt, mission_id, CountingDispatcher(), ledger=ledger)` |
| test | `tests/test_mission_runner.py:2553` | `reference rt` | `` | `runner = MissionRunner(rt, mission_id, CountingDispatcher(), ledger=ledger)` |
| test | `tests/test_objection.py:157` | `helper-invocation submit(target=log._publish_current) [unresolved]` | `` | `futures = [pool.submit(log._publish_current, "mis_0123456789", *pointer)` |
| test | `tests/test_objection.py:288` | `AuditLog-helper call _dispatch() [def :275]` | `` | `baseline = _dispatch(audit, "baseline")` |
| test | `tests/test_objection.py:301` | `helper-invocation submit(target=log.raise_objection) [unresolved]` | `` | `dissent = pool.submit(log.raise_objection, objection())` |
| test | `tests/test_objection.py:304` | `helper-invocation submit(target=_dispatch) [resolved]` | `` | `action = pool.submit(_dispatch, audit, "alongside")` |
| test | `tests/test_objection.py:326` | `helper-invocation submit(target=record) [unresolved]` | `` | `assert pool.submit(record, log).result(timeout=5).pointer_current` |
| test | `tests/test_objection.py:344` | `AuditLog-helper call _dispatch() [def :275]` | `` | `_dispatch(audit, f"cor_{index}_{step}")` |
| test | `tests/test_objection.py:349` | `helper-invocation submit(target=writer) [resolved]` | `` | `futures = [pool.submit(writer, index) for index in range(8)]` |
| test | `tests/test_objection.py:474` | `helper-invocation Process(target=_process_writer) [unresolved]` | `` | `workers = [context.Process(target=_process_writer, args=(log.db_path.parent, ready, results))` |
| test | `tests/test_objection.py:494` | `helper-invocation Process(target=_lock_holder) [unresolved]` | `` | `holder = context.Process(target=_lock_holder, args=(log.db_path.parent, ready, release))` |
| test | `tests/test_patch.py:268` | `helper-invocation Process(target=_guard_claim_worker) [unresolved]` | `` | `ctx.Process(` |
| test | `tests/test_patch.py:314` | `helper-invocation Process(target=_abandoned_guard_worker) [unresolved]` | `` | `holder = ctx.Process(` |
| test | `tests/test_patch.py:667` | `helper-invocation Thread(target=contend) [unresolved]` | `` | `threads = [threading.Thread(target=contend, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_patch.py:1001` | `helper-invocation Thread(target=contend) [unresolved]` | `` | `threads = [threading.Thread(target=contend, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_patch.py:1038` | `helper-invocation Thread(target=contend) [unresolved]` | `` | `threads = [threading.Thread(target=contend, args=(i,)) for i in range(worker_count)]` |
| test | `tests/test_reconciliation_scheduler.py:147` | `helper-invocation Thread(target=writer) [unresolved]` | `` | `threads = [threading.Thread(target=writer) for _ in range(6)] + \` |
| test | `tests/test_reconciliation_scheduler.py:148` | `helper-invocation Thread(target=reader) [unresolved]` | `` | `[threading.Thread(target=reader) for _ in range(4)]` |
| test | `tests/test_reconciliation_scheduler.py:200` | `helper-invocation Thread(target=worker) [unresolved]` | `` | `threads = [threading.Thread(target=worker) for _ in range(16)]` |
| test | `tests/test_reconciliation_scheduler.py:229` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_reconciliation_scheduler.py:233` | `wrapper _fake_rt() [def :212 -> Runtime(]` | `` | `rt = _fake_rt(tmp_path)` |
| test | `tests/test_reconciliation_scheduler.py:254` | `run_one_sweep(` | `` | `result = run_one_sweep(rt)` |
| test | `tests/test_reconciliation_scheduler.py:274` | `wrapper _fake_rt() [def :212 -> Runtime(]` | `` | `rt = _fake_rt(tmp_path)` |
| test | `tests/test_reconciliation_scheduler.py:305` | `run_one_sweep(` | `` | `result = run_one_sweep(rt)` |
| test | `tests/test_reconciliation_scheduler.py:322` | `wrapper _fake_rt() [def :212 -> Runtime(]` | `` | `rt = _fake_rt(tmp_path)` |
| test | `tests/test_reconciliation_scheduler.py:336` | `run_one_sweep(` | `` | `result = run_one_sweep(rt)` |
| test | `tests/test_reconciliation_scheduler.py:359` | `wrapper _fake_rt() [def :212 -> Runtime(]` | `` | `rt = _fake_rt(tmp_path)` |
| test | `tests/test_reconciliation_scheduler.py:373` | `run_one_sweep(` | `` | `result = run_one_sweep(rt)` |
| test | `tests/test_reconciliation_scheduler.py:390` | `run_one_sweep(` | `` | `run_one_sweep(rt)` |
| test | `tests/test_reconciliation_scheduler.py:446` | `Runtime(` | `` | `rt = Runtime()` |
| test | `tests/test_reconciliation_scheduler.py:471` | `wrapper _real_rt_and_ledger() [def :429 -> Runtime(]` | `` | `rt, led = _real_rt_and_ledger(tmp_path, pre_authorized)` |
| test | `tests/test_reconciliation_scheduler.py:477` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_reconciliation_scheduler.py:486` | `.run_step(` | `runner` | `outcome = runner.run_step(_recovery_step(service, risk_tier))` |
| test | `tests/test_reconciliation_scheduler.py:500` | `wrapper _real_rt_and_ledger() [def :429 -> Runtime(]` | `` | `rt, led = _real_rt_and_ledger(tmp_path, pre_authorized)` |
| test | `tests/test_reconciliation_scheduler.py:506` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_reconciliation_scheduler.py:515` | `.run_step(` | `runner` | `outcome = runner.run_step(_recovery_step(service, risk_tier))` |
| test | `tests/test_reconciliation_scheduler.py:528` | `wrapper _real_rt_and_ledger() [def :429 -> Runtime(]` | `` | `rt, led = _real_rt_and_ledger(tmp_path, "")` |
| test | `tests/test_reconciliation_scheduler.py:540` | `MissionRunner(` | `` | `runner = MissionRunner(` |
| test | `tests/test_reconciliation_scheduler.py:549` | `.run_step(` | `runner` | `outcome = runner.run_step(_recovery_step("tier3-approved-svc", 3))` |
| test | `tests/test_review_regressions.py:150` | `helper-invocation Thread(target=server.serve_forever) [unresolved]` | `` | `worker = threading.Thread(target=server.serve_forever, daemon=True)` |
| test | `tests/test_review_regressions.py:226` | `helper-invocation map(target=reserve) [unresolved]` | `` | `results = list(pool.map(reserve, ["alpha", "beta"]))` |
| test | `tests/test_review_regressions.py:269` | `helper-invocation submit(target=append) [resolved]` | `` | `writing = pool.submit(append)` |
| test | `tests/test_review_regressions.py:271` | `helper-invocation submit(target=verify) [resolved]` | `` | `checking = pool.submit(verify)` |
| test | `tests/test_review_regressions.py:311` | `helper-invocation Thread(target=server.serve_forever) [unresolved]` | `` | `worker = threading.Thread(target=server.serve_forever, daemon=True)` |
| test | `tests/test_review_regressions.py:366` | `helper-invocation Thread(target=server.serve_forever) [unresolved]` | `` | `worker = threading.Thread(target=server.serve_forever, daemon=True)` |
| test | `tests/test_route_entrypoint.py:36` | `.run_one_step(` | `route_entrypoint` | `lambda payload: route_entrypoint.run_one_step(payload))` |
| test | `tests/test_route_entrypoint.py:100` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_route_entrypoint.py:110` | `.preflight(` | `rt` | `real_report = rt.preflight()` |
| test | `tests/test_route_entrypoint.py:110` | `reference rt` | `` | `real_report = rt.preflight()` |
| test | `tests/test_route_entrypoint.py:117` | `reference rt` | `` | `rt.preflight = lambda: simulated` |
| test | `tests/test_route_entrypoint.py:207` | `.preflight(` | `rt` | `real_report = rt.preflight()` |
| test | `tests/test_route_entrypoint.py:207` | `reference rt` | `` | `real_report = rt.preflight()` |
| test | `tests/test_route_entrypoint.py:215` | `reference rt` | `` | `result = run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:215` | `run_one_step(` | `` | `result = run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:220` | `reference rt` | `` | `assert not os.path.exists(ledger_path(rt)), (` |
| test | `tests/test_route_entrypoint.py:231` | `subprocess -m core.route_entrypoint` | `` | `[sys.executable, "-m", "core.route_entrypoint"],` |
| test | `tests/test_route_entrypoint.py:244` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:244` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:245` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:246` | `reference rt` | `` | `result = run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:246` | `run_one_step(` | `` | `result = run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:253` | `reference rt` | `` | `reconstruction = rt.audit.reconstruct(result["correlation_id"])` |
| test | `tests/test_route_entrypoint.py:258` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:258` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:259` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:265` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:265` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:273` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:273` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:274` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:280` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:280` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:287` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:287` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:288` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:298` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:298` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:302` | `reference rt` | `` | `approval_actor = rt.audit.conn.execute(` |
| test | `tests/test_route_entrypoint.py:313` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:313` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:314` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:324` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:324` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:331` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:331` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:332` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:339` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:339` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:349` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:349` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:350` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:357` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:357` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:378` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:378` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:379` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:385` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:385` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:397` | `Runtime(` | `` | `return Runtime()` |
| test | `tests/test_route_entrypoint.py:409` | `reference rt` | `` | `cs_path = os.path.join(rt.data, RECOVERY_CLAIM_STATE_FILENAME)` |
| test | `tests/test_route_entrypoint.py:427` | `wrapper _authorized_rt_for() [def :391 -> Runtime(]` | `` | `rt = _authorized_rt_for(env, monkeypatch, "widget-svc")` |
| test | `tests/test_route_entrypoint.py:428` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:428` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:429` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:430` | `reference rt` | `` | `_write_fresh_reconciliation_heartbeat(rt)` |
| test | `tests/test_route_entrypoint.py:440` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:440` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:452` | `reference rt` | `` | `reconstruction = rt.audit.reconstruct(result["correlation_id"])` |
| test | `tests/test_route_entrypoint.py:492` | `wrapper _authorized_rt_for() [def :391 -> Runtime(]` | `` | `rt = _authorized_rt_for(env, monkeypatch, "widget-svc")` |
| test | `tests/test_route_entrypoint.py:493` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:493` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:494` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:505` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:505` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:515` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:515` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:516` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:523` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:523` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:531` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:531` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:532` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:536` | `reference rt` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:536` | `run_one_step(` | `` | `result = run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:569` | `reference rt` | `` | `d = build_dispatcher(rt, {"timeout_seconds": 5.0})` |
| test | `tests/test_route_entrypoint.py:570` | `reference rt` | `` | `assert d.workdir == rt.workspace` |
| test | `tests/test_route_entrypoint.py:571` | `reference rt` | `` | `assert d.app_root == rt.app` |
| test | `tests/test_route_entrypoint.py:578` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:578` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:579` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:590` | `reference rt` | `` | `run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:590` | `run_one_step(` | `` | `run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:602` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:602` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:603` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:606` | `reference rt` | `` | `run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:606` | `run_one_step(` | `` | `run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:612` | `subprocess -m core.route_entrypoint` | `` | `[sys.executable, "-m", "core.route_entrypoint"],` |
| test | `tests/test_route_entrypoint.py:627` | `subprocess -m core.route_entrypoint` | `` | `[sys.executable, "-m", "core.route_entrypoint"],` |
| test | `tests/test_route_entrypoint.py:636` | `subprocess -m core.route_entrypoint` | `` | `[sys.executable, "-m", "core.route_entrypoint"],` |
| test | `tests/test_route_entrypoint.py:670` | `reference rt` | `` | `build_recovery_authorizer(rt)` |
| test | `tests/test_route_entrypoint.py:688` | `reference rt` | `` | `build_recovery_authorizer(rt)` |
| test | `tests/test_route_entrypoint.py:707` | `core.route_entrypoint.main(` | `route_entrypoint_module` | `route_entrypoint_module.main()` |
| test | `tests/test_route_entrypoint.py:723` | `core.route_entrypoint.main(` | `route_entrypoint_module` | `exit_code = route_entrypoint_module.main()` |
| test | `tests/test_route_entrypoint.py:745` | `core.route_entrypoint.main(` | `route_entrypoint_module` | `exit_code = route_entrypoint_module.main()` |
| test | `tests/test_route_entrypoint.py:760` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:760` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:761` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:763` | `reference rt` | `` | `run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:763` | `run_one_step(` | `` | `run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:764` | `reference rt` | `` | `assert type(rt.recovery) is RecoveryAuthorizer, (` |
| test | `tests/test_route_entrypoint.py:779` | `wrapper _authorized_rt_for() [def :391 -> Runtime(]` | `` | `rt = _authorized_rt_for(env, monkeypatch, "widget-svc")` |
| test | `tests/test_route_entrypoint.py:780` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:780` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:781` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:782` | `reference rt` | `` | `_write_fresh_reconciliation_heartbeat(rt)` |
| test | `tests/test_route_entrypoint.py:793` | `reference rt` | `` | `run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:793` | `run_one_step(` | `` | `run_one_step(payload, rt=rt)` |
| test | `tests/test_route_entrypoint.py:794` | `reference rt` | `` | `first_recovery = rt.recovery` |
| test | `tests/test_route_entrypoint.py:800` | `reference rt` | `` | `run_one_step(payload2, rt=rt)` |
| test | `tests/test_route_entrypoint.py:800` | `run_one_step(` | `` | `run_one_step(payload2, rt=rt)` |
| test | `tests/test_route_entrypoint.py:801` | `reference rt` | `` | `second_recovery = rt.recovery` |
| test | `tests/test_route_entrypoint.py:817` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:817` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:818` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:823` | `reference MissionRunnerClass` | `` | `original_init = MissionRunnerClass.__init__` |
| test | `tests/test_route_entrypoint.py:832` | `reference MissionRunnerClass` | `` | `monkeypatch.setattr(MissionRunnerClass, "__init__", spying_init)` |
| test | `tests/test_route_entrypoint.py:833` | `reference MissionRunnerClass` | `` | `monkeypatch.setattr(MissionRunnerClass, "close", exploding_close)` |
| test | `tests/test_route_entrypoint.py:836` | `reference rt` | `` | `run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:836` | `run_one_step(` | `` | `run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:861` | `reference rt` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:861` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt)` |
| test | `tests/test_route_entrypoint.py:862` | `reference rt` | `` | `rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="test-operator", operator=True)` |
| test | `tests/test_route_entrypoint.py:868` | `reference MissionRunnerClass` | `` | `original_init = MissionRunnerClass.__init__` |
| test | `tests/test_route_entrypoint.py:883` | `reference MissionRunnerClass` | `` | `monkeypatch.setattr(MissionRunnerClass, "__init__", spying_init)` |
| test | `tests/test_route_entrypoint.py:884` | `reference MissionRunnerClass` | `` | `monkeypatch.setattr(MissionRunnerClass, "run_step", exploding_run_step)` |
| test | `tests/test_route_entrypoint.py:885` | `reference MissionRunnerClass` | `` | `monkeypatch.setattr(MissionRunnerClass, "close", exploding_close)` |
| test | `tests/test_route_entrypoint.py:888` | `reference rt` | `` | `run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:888` | `run_one_step(` | `` | `run_one_step(base_payload(fake_codex_bin), rt=rt)` |
| test | `tests/test_route_entrypoint.py:909` | `wrapper _authorized_rt_for() [def :391 -> Runtime(]` | `` | `rt1 = _authorized_rt_for(env, monkeypatch, "widget-svc")` |
| test | `tests/test_route_entrypoint.py:910` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt1)` |
| test | `tests/test_route_entrypoint.py:922` | `run_one_step(` | `` | `result1 = run_one_step(payload, rt=rt1)` |
| test | `tests/test_route_entrypoint.py:928` | `Runtime(` | `` | `rt2 = Runtime()` |
| test | `tests/test_route_entrypoint.py:929` | `wrapper simulate_hardened_preflight() [def :103 -> rt.preflight(]` | `` | `simulate_hardened_preflight(rt2)` |
| test | `tests/test_spawn_boundary_integration.py:85` | `helper-invocation Thread(target=self._run) [resolved]` | `` | `self.thread = threading.Thread(target=self._run,` |
| test | `tests/test_spawn_boundary_integration.py:89` | `core.f108_worker.work(` | `` | `self.returncode = work(data, attempt)` |
| test | `tests/test_spawn_boundary_integration.py:109` | `.launch_one(` | `launcher` | `launcher.launch_one(conn, rt.data, row[0])` |
| test | `tests/test_spawn_boundary_integration.py:115` | `helper-invocation Thread(target=launch_requested) [resolved]` | `` | `thread = threading.Thread(target=launch_requested, daemon=True)` |
| test | `tests/test_spawn_boundary_integration.py:115` | `reference launch_requested` | `` | `thread = threading.Thread(target=launch_requested, daemon=True)` |
| test | `tests/test_spawn_boundary_integration.py:117` | `core.route_entrypoint.main(` | `route` | `assert route.main() == code` |
| test | `tests/test_spawn_boundary_integration.py:133` | `.supervise(` | `supervision` | `retry = supervision.supervise(request(), rt)` |
| test | `tests/test_spawn_boundary_integration.py:180` | `helper-invocation Thread(target=self._work) [resolved]` | `` | `self.thread = threading.Thread(target=self._work,` |
| test | `tests/test_spawn_boundary_integration.py:184` | `core.f108_worker.work(` | `` | `self.returncode = work(data, attempt)` |
| test | `tests/test_spawn_boundary_integration.py:199` | `.launch_one(` | `launcher` | `launcher.launch_one(conn, rt.data, row[0])` |
| test | `tests/test_spawn_boundary_integration.py:205` | `helper-invocation Thread(target=launch_requested) [resolved]` | `` | `thread = threading.Thread(target=launch_requested, daemon=True)` |
| test | `tests/test_spawn_boundary_integration.py:205` | `reference launch_requested` | `` | `thread = threading.Thread(target=launch_requested, daemon=True)` |
| test | `tests/test_spawn_boundary_integration.py:208` | `run_one_continuous_cycle(` | `` | `return run_one_continuous_cycle(` |
| test | `tests/test_spawn_boundary_integration.py:211` | `wrapper one() [def :207 -> run_one_continuous_cycle(]` | `` | `first = one()` |
| test | `tests/test_spawn_boundary_integration.py:217` | `wrapper one() [def :207 -> run_one_continuous_cycle(]` | `` | `second = one()` |

## AuditLog object uses (r8): every construction and every use of the constructed object

Construction line `-` = a use not tied to one construction (`<expr>.audit.<attr>` on a Runtime, or `AuditLog.<attr>` on the class).

| Area | Site | From construction at | Bound as | Use | Expression |
|---|---|---|---|---|---|
| production/harness | `capabilities/demo_harness.py:580` | - | `rt_ref.audit` | Runtime.audit call .close | `rt_ref.audit.close()` |
| production/harness | `capabilities/memory_documents_integration_harness.py:130` | - | `rt.audit` | Runtime.audit attr .conn | `rows = rt.audit.conn.execute(` |
| production/harness | `capabilities/memory_documents_integration_harness.py:150` | - | `rt.audit` | Runtime.audit call .verify_chain | `chain = rt.audit.verify_chain()` |
| production/harness | `capabilities/memory_documents_integration_harness.py:169` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| production/harness | `capabilities/reflection.py:114` | - | `rt_ref.audit` | Runtime.audit call .close | `rt_ref.audit.close()` |
| production/harness | `core/bootstrap.py:187` | - | `rt.audit` | Runtime.audit call .verify_chain | `print(f"audit:    {rt.audit.verify_chain()}")` |
| production/harness | `core/bootstrap.py:75` | 75 | `self.audit` | construct -> self.audit | `self.audit = AuditLog(db_path=audit_db)` |
| production/harness | `core/bootstrap.py:91` | 75 | `self.audit` | call .verify_chain | `chain = self.audit.verify_chain()` |
| production/harness | `core/f108_launcher.py:99` | 99 | `audit` | construct -> audit | `audit = AuditLog(db_path=str(Path(data_dir) / "jarvis_audit.db"))` |
| production/harness | `core/f108_launcher.py:101` | 99 | `audit` | call .verify_chain() | `if not audit.verify_chain()["intact"]:` |
| production/harness | `core/f108_launcher.py:103` | 99 | `audit` | call .reconstruct() | `reconstruction = audit.reconstruct(route["correlation_id"])` |
| production/harness | `core/f108_launcher.py:108` | 99 | `audit` | call .close() | `audit.close()` |
| production/harness | `core/mission_runner.py:1379` | - | `self.rt.audit` | Runtime.audit call .record_intent | `self.rt.audit.record_intent(` |
| production/harness | `core/mission_runner.py:1382` | - | `self.rt.audit` | Runtime.audit call .record_authorization | `self.rt.audit.record_authorization(` |
| production/harness | `core/mission_runner.py:1461` | - | `self.rt.audit` | Runtime.audit call .record_outcome | `self.rt.audit.record_outcome(correlation_id, result=None, error=dispatch_error)` |
| production/harness | `core/mission_runner.py:1482` | - | `self.rt.audit` | Runtime.audit call .record_outcome | `self.rt.audit.record_outcome(correlation_id, result=result, error=None)` |
| production/harness | `core/mission_runner.py:1713` | - | `self.rt.audit` | Runtime.audit call .record_approval | `self.rt.audit.record_approval(` |
| production/harness | `core/mission_runner.py:1767` | - | `self.rt.audit` | Runtime.audit call .record_approval | `self.rt.audit.record_approval(` |
| production/harness | `core/mission_runner.py:1794` | - | `self.rt.audit` | Runtime.audit call .record_authorization | `self.rt.audit.record_authorization(` |
| test | `capabilities/tests/test_demo_harness.py:90` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:138` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:168` | - | `rt.audit` | Runtime.audit attr .conn | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:177` | - | `rt.audit` | Runtime.audit call .reconstruct | `reconstructed = rt.audit.reconstruct(outcome.correlation_id)` |
| test | `capabilities/tests/test_demo_harness.py:181` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:203` | - | `rt.audit` | Runtime.audit attr .conn | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:213` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:253` | - | `rt.audit` | Runtime.audit attr .conn | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:267` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_demo_harness.py:294` | - | `rt.audit` | Runtime.audit attr .conn | `rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:315` | - | `rt.audit` | Runtime.audit attr .conn | `video_rows = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_demo_harness.py:332` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:58` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:64` | - | `rt.audit` | Runtime.audit attr .conn | `return rt.audit.conn.execute(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:173` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.SUCCEEDED` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:175` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain() == {` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:178` | - | `rt.audit` | Runtime.audit call .verify_chain | `"tip": rt.audit.verify_chain()["tip"],` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:192` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["rows"] == 9` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:314` | - | `rt.audit` | Runtime.audit attr .conn | `audit_outcome = rt.audit.conn.execute(` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:326` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:327` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:368` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `capabilities/tests/test_memory_documents_mission_integration.py:369` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `capabilities/tests/test_reflection_integration_evidence.py:42` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `tests/test_bootstrap.py:428` | - | `runtime.audit` | Runtime.audit attr .conn | `runtime.audit.conn.close()` |
| test | `tests/test_codex_cli_dispatcher.py:493` | - | `rt.audit` | Runtime.audit call .reconstruct | `reconstruction = rt.audit.reconstruct(outcome.correlation_id)` |
| test | `tests/test_continuous_cycle.py:623` | - | `rt.audit` | Runtime.audit attr .conn | `return rt.audit.conn.execute(` |
| test | `tests/test_continuous_cycle.py:684` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(step_result["correlation_id"]).status.value == "succeeded"` |
| test | `tests/test_continuous_cycle.py:789` | - | `rt.audit` | Runtime.audit attr .conn | `audit_before = rt.audit.conn.execute("SELECT * FROM audit_log ORDER BY seq").fetchall()` |
| test | `tests/test_continuous_cycle.py:804` | - | `rt.audit` | Runtime.audit attr .conn | `assert rt.audit.conn.execute("SELECT * FROM audit_log ORDER BY seq").fetchall() == (` |
| test | `tests/test_f108_proposal.py:317` | 317 | `audit` | construct -> audit | `audit = AuditLog(db_path=str(tmp_path / "jarvis_audit.db"))` |
| test | `tests/test_f108_proposal.py:319` | 317 | `audit` | call .record_intent() | `audit.record_intent(route["correlation_id"], actor="test", tool="fake",` |
| test | `tests/test_f108_proposal.py:321` | 317 | `audit` | call .record_authorization() | `audit.record_authorization(route["correlation_id"], "allow", "test")` |
| test | `tests/test_f108_proposal.py:322` | 317 | `audit` | call .record_outcome() | `audit.record_outcome(route["correlation_id"], result={"ok":True})` |
| test | `tests/test_f108_proposal.py:324` | 317 | `audit` | call .close() | `audit.close()` |
| test | `tests/test_h0.py:1107` | - | `AuditLog (class)` | class call ._hash | `"checkpoint_hash": AuditLog._hash("0" * 64, fields),` |
| test | `tests/test_h0.py:25` | 25 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:29` | 25 | `log` | call .record_intent() | `log.record_intent(` |
| test | `tests/test_h0.py:34` | 25 | `log` | call .close() | `log.close()` |
| test | `tests/test_h0.py:39` | 39 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:40` | 39 | `log` | call ._checkpoint_lock() | `with log._checkpoint_lock():` |
| test | `tests/test_h0.py:782` | 782 | `a` | construct -> a | `a = AuditLog(os.path.join(tmp, "a.db"))` |
| test | `tests/test_h0.py:783` | 782 | `a` | returned/yielded | `yield a` |
| test | `tests/test_h0.py:784` | 782 | `a` | call .close() | `a.close()` |
| test | `tests/test_h0.py:788` | 782 | `fixture log -> param in test_durability_ordering_intent_before_execution` | call .record_intent() | `log.record_intent("cor_A", "agent", "shell", {"cmd": "ls"})` |
| test | `tests/test_h0.py:789` | 782 | `fixture log -> param in test_durability_ordering_intent_before_execution` | call .record_authorization() | `log.record_authorization("cor_A", "allow", "tier 0", risk_tier=0)` |
| test | `tests/test_h0.py:790` | 782 | `fixture log -> param in test_durability_ordering_intent_before_execution` | call .record_outcome() | `log.record_outcome("cor_A", result="ok")` |
| test | `tests/test_h0.py:791` | 782 | `fixture log -> param in test_durability_ordering_intent_before_execution` | call .reconstruct() | `r = log.reconstruct("cor_A")` |
| test | `tests/test_h0.py:797` | 782 | `fixture log -> param in test_crash_after_authorization_yields_unknown_not_failed` | call .record_intent() | `log.record_intent("cor_B", "agent", "send_whatsapp", {"to": "x"})` |
| test | `tests/test_h0.py:798` | 782 | `fixture log -> param in test_crash_after_authorization_yields_unknown_not_failed` | call .record_authorization() | `log.record_authorization("cor_B", "allow", "approved", risk_tier=3)` |
| test | `tests/test_h0.py:800` | 782 | `fixture log -> param in test_crash_after_authorization_yields_unknown_not_failed` | call .reconstruct() | `r = log.reconstruct("cor_B")` |
| test | `tests/test_h0.py:807` | 782 | `fixture log -> param in test_denial_is_recorded_as_denied` | call .record_intent() | `log.record_intent("cor_C", "agent", "shell", {"cmd": "rm -rf /"})` |
| test | `tests/test_h0.py:808` | 782 | `fixture log -> param in test_denial_is_recorded_as_denied` | call .record_authorization() | `log.record_authorization("cor_C", "deny", "unrecoverable operation", risk_tier=3)` |
| test | `tests/test_h0.py:809` | 782 | `fixture log -> param in test_denial_is_recorded_as_denied` | call .reconstruct() | `assert log.reconstruct("cor_C").status is ActionStatus.DENIED` |
| test | `tests/test_h0.py:813` | 782 | `fixture log -> param in test_unknown_correlation_is_not_attempted` | call .reconstruct() | `assert log.reconstruct("cor_NOPE").status is ActionStatus.NOT_ATTEMPTED` |
| test | `tests/test_h0.py:823` | 782 | `fixture log -> param in test_chain_verifies_clean` | call .record_intent() | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:824` | 782 | `fixture log -> param in test_chain_verifies_clean` | call .record_outcome() | `log.record_outcome(f"cor_{i}", result=i)` |
| test | `tests/test_h0.py:825` | 782 | `fixture log -> param in test_chain_verifies_clean` | call .verify_chain() | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:829` | 782 | `fixture log -> param in test_tampering_is_detected` | call .record_intent() | `log.record_intent("cor_X", "agent", "shell", {"cmd": "safe"})` |
| test | `tests/test_h0.py:830` | 782 | `fixture log -> param in test_tampering_is_detected` | call .record_outcome() | `log.record_outcome("cor_X", result="ok")` |
| test | `tests/test_h0.py:831` | 782 | `fixture log -> param in test_tampering_is_detected` | attr .conn | `log.conn.execute("UPDATE audit_log SET payload_json = ? WHERE phase = ?",` |
| test | `tests/test_h0.py:833` | 782 | `fixture log -> param in test_tampering_is_detected` | call .verify_chain() | `v = log.verify_chain()` |
| test | `tests/test_h0.py:840` | 782 | `fixture log -> param in test_deletion_is_detected` | call .record_intent() | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:841` | 782 | `fixture log -> param in test_deletion_is_detected` | attr .conn | `log.conn.execute("DELETE FROM audit_log WHERE seq = 2")` |
| test | `tests/test_h0.py:842` | 782 | `fixture log -> param in test_deletion_is_detected` | call .verify_chain() | `assert log.verify_chain()["intact"] is False` |
| test | `tests/test_h0.py:850` | 850 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "t.db"))` |
| test | `tests/test_h0.py:856` | 850 | `log` | call .record_intent() | `log.record_intent(f"cor_{i}_{j}", "agent", "tool", {"j": j})` |
| test | `tests/test_h0.py:864` | 850 | `log` | call .verify_chain() | `v = log.verify_chain()` |
| test | `tests/test_h0.py:891` | 891 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:892` | 891 | `log` | call .record_intent() | `log.record_intent("c1", "agent", "tool", {})` |
| test | `tests/test_h0.py:893` | 891 | `log` | passed to logs.append(...) | `logs.append(log)` |
| test | `tests/test_h0.py:902` | 891 | `log` | container logs[...].verify_chain | `v = logs[0].verify_chain()` |
| test | `tests/test_h0.py:908` | 908 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "w.db"))` |
| test | `tests/test_h0.py:910` | 908 | `log` | call .record_intent() | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:911` | 908 | `log` | call .verify_chain() | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:912` | 908 | `log` | attr .conn | `log.conn.execute("DELETE FROM audit_log")` |
| test | `tests/test_h0.py:913` | 908 | `log` | call .verify_chain() | `v = log.verify_chain()` |
| test | `tests/test_h0.py:919` | 919 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "w2.db"))` |
| test | `tests/test_h0.py:920` | 919 | `log` | call .record_intent() | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:921` | 919 | `log` | attr .conn | `log.conn.execute("DELETE FROM chain_head")` |
| test | `tests/test_h0.py:922` | 919 | `log` | call .verify_chain() | `assert log.verify_chain()["intact"] is False` |
| test | `tests/test_h0.py:926` | 926 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "coordinated.db"))` |
| test | `tests/test_h0.py:928` | 926 | `log` | call .record_intent() | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:929` | 926 | `log` | attr .conn | `log.conn.execute("DELETE FROM audit_log")` |
| test | `tests/test_h0.py:930` | 926 | `log` | attr .conn | `log.conn.execute("DELETE FROM chain_head")` |
| test | `tests/test_h0.py:932` | 926 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:939` | 939 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "missing.db"))` |
| test | `tests/test_h0.py:940` | 939 | `log` | call .record_intent() | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:941` | 939 | `log` | attr .checkpoint_path | `os.remove(log.checkpoint_path)` |
| test | `tests/test_h0.py:943` | 939 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:950` | 950 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "truncated.db"))` |
| test | `tests/test_h0.py:952` | 950 | `log` | call .record_intent() | `log.record_intent(f"cor_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:953` | 950 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:955` | 950 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "w", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:958` | 950 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:964` | 950 | `log` | call .record_intent() | `log.record_intent("after-truncation", "agent", "tool", {})` |
| test | `tests/test_h0.py:965` | 950 | `log` | attr .conn | `assert log.conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 3` |
| test | `tests/test_h0.py:966` | 950 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:968` | 950 | `log` | call .verify_chain() | `after_refusal = log.verify_chain()` |
| test | `tests/test_h0.py:974` | 974 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "checkpoint-first-crash.db"))` |
| test | `tests/test_h0.py:975` | 974 | `log` | attr ._append_checkpoint | `append_checkpoint = log._append_checkpoint` |
| test | `tests/test_h0.py:975` | 974 | `log` | bound method ._append_checkpoint -> append_checkpoint | `append_checkpoint = log._append_checkpoint` |
| test | `tests/test_h0.py:981` | 974 | `log` | call of bound method append_checkpoint() (= ._append_checkpoint) | `append_checkpoint(seq, row_hash, recorded_at)` |
| test | `tests/test_h0.py:984` | 974 | `log` | passed to monkeypatch.setattr(...) | `monkeypatch.setattr(log, "_append_checkpoint", crash_after_checkpoint)` |
| test | `tests/test_h0.py:986` | 974 | `log` | call .record_intent() | `log.record_intent("interrupted", "agent", "tool", {"attempt": 1})` |
| test | `tests/test_h0.py:987` | 974 | `log` | passed to monkeypatch.setattr(...) | `monkeypatch.setattr(log, "_append_checkpoint", append_checkpoint)` |
| test | `tests/test_h0.py:989` | 974 | `log` | attr .conn | `assert log.conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0] == 0` |
| test | `tests/test_h0.py:990` | 974 | `log` | call ._read_checkpoints() | `checkpoints = log._read_checkpoints()` |
| test | `tests/test_h0.py:992` | 974 | `log` | call .verify_chain() | `interrupted = log.verify_chain()` |
| test | `tests/test_h0.py:996` | 974 | `log` | call .record_intent() | `log.record_intent("recovered", "agent", "tool", {"attempt": 2})` |
| test | `tests/test_h0.py:998` | 974 | `log` | attr .conn | `assert log.conn.execute("SELECT seq FROM audit_log").fetchall() == [(2,)]` |
| test | `tests/test_h0.py:999` | 974 | `log` | call ._read_checkpoints() | `assert [entry["seq"] for entry in log._read_checkpoints()] == [1, 2]` |
| test | `tests/test_h0.py:1000` | 974 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1006` | 1006 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "two-separated-crashes.db"))` |
| test | `tests/test_h0.py:1009` | 1006 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1011` | 1006 | `log` | call ._append_checkpoint() | `log._append_checkpoint(next_seq, "f" * 64, 1.0)` |
| test | `tests/test_h0.py:1013` | 1006 | `log` | call .record_intent() | `log.record_intent("a0", "agent", "tool", {})` |
| test | `tests/test_h0.py:1015` | 1006 | `log` | call .record_intent() | `log.record_intent("a1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1017` | 1006 | `log` | call .record_intent() | `log.record_intent(f"clean_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1020` | 1006 | `log` | call .record_intent() | `log.record_intent("after_second_crash", "agent", "tool", {})` |
| test | `tests/test_h0.py:1022` | 1006 | `log` | call .verify_chain() | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:1023` | 1006 | `log` | attr .conn | `assert log.conn.execute("SELECT seq FROM audit_log ORDER BY seq").fetchall() == (` |
| test | `tests/test_h0.py:1029` | 1029 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "three-separated-crashes.db"))` |
| test | `tests/test_h0.py:1030` | 1029 | `log` | call .record_intent() | `log.record_intent("initial", "agent", "tool", {})` |
| test | `tests/test_h0.py:1033` | 1029 | `log` | call ._read_checkpoints() | `next_seq = len(log._read_checkpoints()) + 1` |
| test | `tests/test_h0.py:1034` | 1029 | `log` | call ._append_checkpoint() | `log._append_checkpoint(next_seq, "f" * 64, float(crash_number))` |
| test | `tests/test_h0.py:1035` | 1029 | `log` | call .record_intent() | `log.record_intent(` |
| test | `tests/test_h0.py:1038` | 1029 | `log` | call .verify_chain() | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:1040` | 1029 | `log` | attr .conn | `assert log.conn.execute("SELECT seq FROM audit_log ORDER BY seq").fetchall() == [` |
| test | `tests/test_h0.py:1046` | 1046 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "overlapping-orphans.db"))` |
| test | `tests/test_h0.py:1047` | 1046 | `log` | call .record_intent() | `log.record_intent("initial", "agent", "tool", {})` |
| test | `tests/test_h0.py:1048` | 1046 | `log` | call ._append_checkpoint() | `log._append_checkpoint(2, "e" * 64, 1.0)` |
| test | `tests/test_h0.py:1049` | 1046 | `log` | call ._append_checkpoint() | `log._append_checkpoint(3, "f" * 64, 2.0)` |
| test | `tests/test_h0.py:1051` | 1046 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1056` | 1046 | `log` | call .record_intent() | `log.record_intent("refused", "agent", "tool", {})` |
| test | `tests/test_h0.py:1057` | 1046 | `log` | attr .conn | `assert log.conn.execute("SELECT seq FROM audit_log").fetchall() == [(1,)]` |
| test | `tests/test_h0.py:1058` | 1046 | `log` | call ._read_checkpoints() | `assert len(log._read_checkpoints()) == 3` |
| test | `tests/test_h0.py:1062` | 1062 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "old-committed-truncation.db"))` |
| test | `tests/test_h0.py:1063` | 1062 | `log` | call .record_intent() | `log.record_intent("initial", "agent", "tool", {})` |
| test | `tests/test_h0.py:1064` | 1062 | `log` | call ._append_checkpoint() | `log._append_checkpoint(2, "f" * 64, 1.0)` |
| test | `tests/test_h0.py:1065` | 1062 | `log` | call .record_intent() | `log.record_intent("resolved", "agent", "tool", {})` |
| test | `tests/test_h0.py:1067` | 1062 | `log` | call .record_intent() | `log.record_intent(f"later_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1068` | 1062 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1070` | 1062 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "w", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1073` | 1062 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1078` | 1062 | `log` | call .record_intent() | `log.record_intent("after-truncation", "agent", "tool", {})` |
| test | `tests/test_h0.py:1079` | 1062 | `log` | attr .conn | `assert log.conn.execute("SELECT seq FROM audit_log ORDER BY seq").fetchall() == [` |
| test | `tests/test_h0.py:1082` | 1062 | `log` | call ._read_checkpoints() | `assert len(log._read_checkpoints()) == 2` |
| test | `tests/test_h0.py:1086` | 1086 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "corrupt.db"))` |
| test | `tests/test_h0.py:1087` | 1086 | `log` | call .record_intent() | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1088` | 1086 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1091` | 1086 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "w", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1094` | 1086 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1101` | 1101 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "fabricated.db"))` |
| test | `tests/test_h0.py:1102` | 1101 | `log` | call .record_intent() | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1109` | 1101 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "w", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1112` | 1101 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1121` | 1121 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1123` | 1121 | `log` | call .record_intent() | `log.record_intent(f"old_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1125` | 1121 | `log` | attr .conn | `log.conn.backup(snapshot)` |
| test | `tests/test_h0.py:1128` | 1121 | `log` | call .record_intent() | `log.record_intent(f"new_{i}", "agent", "tool", {"i": i})` |
| test | `tests/test_h0.py:1129` | 1121 | `log` | call .close() | `log.close()` |
| test | `tests/test_h0.py:1132` | 1132 | `restored` | construct -> restored | `restored = AuditLog(db_path)` |
| test | `tests/test_h0.py:1133` | 1132 | `restored` | call .verify_chain() | `verification = restored.verify_chain()` |
| test | `tests/test_h0.py:1134` | 1132 | `restored` | call .close() | `restored.close()` |
| test | `tests/test_h0.py:1143` | 1143 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1145` | 1143 | `log` | call .record_intent() | `log.record_intent(f"cor_{cycle}_{row}", "agent", "tool", {"row": row})` |
| test | `tests/test_h0.py:1146` | 1143 | `log` | call .verify_chain() | `assert log.verify_chain()["intact"] is True` |
| test | `tests/test_h0.py:1147` | 1143 | `log` | call .close() | `log.close()` |
| test | `tests/test_h0.py:1149` | 1149 | `final` | construct -> final | `final = AuditLog(db_path)` |
| test | `tests/test_h0.py:1150` | 1149 | `final` | call .verify_chain() | `verification = final.verify_chain()` |
| test | `tests/test_h0.py:1151` | 1149 | `final` | attr .checkpoint_path | `with open(final.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1153` | 1149 | `final` | call .close() | `final.close()` |
| test | `tests/test_h0.py:1161` | 1161 | `log` | construct -> log | `log = AuditLog(os.path.join(tmp, "write-failure.db"), checkpoint_path=tmp)` |
| test | `tests/test_h0.py:1164` | 1161 | `log` | call .record_intent() | `log.record_intent("cor_1", "agent", "tool", {})` |
| test | `tests/test_h0.py:1165` | 1161 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1196` | 1196 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1197` | 1196 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1198` | 1196 | `log` | attr .conn | `db_rows = log.conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]` |
| test | `tests/test_h0.py:1199` | 1196 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1201` | 1196 | `log` | call .close() | `log.close()` |
| test | `tests/test_h0.py:1223` | 1223 | `log` | construct -> log | `log = AuditLog(db_path)` |
| test | `tests/test_h0.py:1224` | 1223 | `log` | call .record_intent() | `log.record_intent("after-crash", "agent", "tool", {})` |
| test | `tests/test_h0.py:1225` | 1223 | `log` | call .verify_chain() | `verification = log.verify_chain()` |
| test | `tests/test_h0.py:1226` | 1223 | `log` | attr .checkpoint_path | `with open(log.checkpoint_path, "r", encoding="utf-8") as checkpoint:` |
| test | `tests/test_h0.py:1228` | 1223 | `log` | call .close() | `log.close()` |
| test | `tests/test_mission_runner.py:140` | - | `rt.audit` | Runtime.audit attr .conn | `return rt.audit.conn.execute(` |
| test | `tests/test_mission_runner.py:161` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:197` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(report.outcomes[0].correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:270` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:290` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_mission_runner.py:459` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:892` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:1131` | - | `authorized_rt.audit` | Runtime.audit call .reconstruct | `assert authorized_rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.DENIED` |
| test | `tests/test_mission_runner.py:1144` | - | `authorized_rt.audit` | Runtime.audit attr .conn | `rows = authorized_rt.audit.conn.execute(` |
| test | `tests/test_mission_runner.py:1361` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:1478` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["rows"] == 0, "a rejected plan wrote an audit trail"` |
| test | `tests/test_mission_runner.py:1588` | - | `rt.audit` | Runtime.audit call .verify_chain | `chain = rt.audit.verify_chain()` |
| test | `tests/test_mission_runner.py:1591` | - | `rt.audit` | Runtime.audit call .reconstruct | `statuses = [rt.audit.reconstruct(o.correlation_id).status for o in report.outcomes]` |
| test | `tests/test_mission_runner.py:1602` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `tests/test_mission_runner.py:1616` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(outcome.correlation_id).status is ActionStatus.FAILED` |
| test | `tests/test_mission_runner.py:1617` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["intact"] is True` |
| test | `tests/test_mission_runner.py:1650` | - | `rt.audit` | Runtime.audit call .reconstruct | `status = rt.audit.reconstruct(outcome.correlation_id).status` |
| test | `tests/test_mission_runner.py:1878` | - | `rt.audit` | Runtime.audit call .verify_chain | `assert rt.audit.verify_chain()["rows"] == 0` |
| test | `tests/test_mission_runner.py:1960` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(correlation_id).status is ActionStatus.UNKNOWN` |
| test | `tests/test_mission_runner.py:2015` | - | `rt.audit` | Runtime.audit call .reconstruct | `assert rt.audit.reconstruct(correlation_id).status is ActionStatus.UNKNOWN` |
| test | `tests/test_mission_runner.py:2153` | - | `rt.audit` | Runtime.audit call .close | `rt.audit.close()` |
| test | `tests/test_objection.py:277` | 287 | `audit -> param log of _dispatch (via submit)` | call .record_intent() | `log.record_intent(cid, "operator", "direct_read", {"value": 7})` |
| test | `tests/test_objection.py:277` | 287 | `audit -> param log of _dispatch` | call .record_intent() | `log.record_intent(cid, "operator", "direct_read", {"value": 7})` |
| test | `tests/test_objection.py:278` | 287 | `audit -> param log of _dispatch (via submit)` | call .record_authorization() | `log.record_authorization(cid, "allow", "test authorization", risk_tier=0)` |
| test | `tests/test_objection.py:278` | 287 | `audit -> param log of _dispatch` | call .record_authorization() | `log.record_authorization(cid, "allow", "test authorization", risk_tier=0)` |
| test | `tests/test_objection.py:280` | 287 | `audit -> param log of _dispatch` | call .record_outcome() | `log.record_outcome(cid, result=result.decode("utf-8"))` |
| test | `tests/test_objection.py:280` | 287 | `audit -> param log of _dispatch (via submit)` | call .record_outcome() | `log.record_outcome(cid, result=result.decode("utf-8"))` |
| test | `tests/test_objection.py:281` | 287 | `audit -> param log of _dispatch (via submit)` | call .reconstruct() | `assert log.reconstruct(cid).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_objection.py:281` | 287 | `audit -> param log of _dispatch` | call .reconstruct() | `assert log.reconstruct(cid).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_objection.py:287` | 287 | `audit` | construct -> audit | `audit = AuditLog(str(tmp_path / "action.sqlite3"))` |
| test | `tests/test_objection.py:288` | 287 | `audit` | passed to _dispatch(...) | `baseline = _dispatch(audit, "baseline")` |
| test | `tests/test_objection.py:304` | 287 | `audit` | passed to pool.submit(...) | `action = pool.submit(_dispatch, audit, "alongside")` |
| test | `tests/test_objection.py:311` | 287 | `audit` | call .verify_chain() | `assert audit.verify_chain()["intact"]` |
| test | `tests/test_objection.py:312` | 287 | `audit` | call .close() | `audit.close()` |
| test | `tests/test_objection.py:316` | 316 | `audit` | construct -> audit | `audit = AuditLog(str(tmp_path / "audit.sqlite3"))` |
| test | `tests/test_objection.py:317` | 316 | `audit` | attr .db_path | `assert log.db_path.resolve() != Path(audit.db_path).resolve()` |
| test | `tests/test_objection.py:318` | 316 | `audit` | attr .db_path | `assert not os.path.samefile(log.db_path, audit.db_path)` |
| test | `tests/test_objection.py:319` | 316 | `audit` | attr .db_path | `assert not os.path.samefile(log.state_path, audit.db_path)` |
| test | `tests/test_objection.py:320` | 316 | `audit` | attr ._append_lock | `assert log._append_lock is not audit._append_lock` |
| test | `tests/test_objection.py:321` | 316 | `audit` | attr ._checkpoint_lock_path | `assert log._lock_path.resolve() != Path(audit._checkpoint_lock_path).resolve()` |
| test | `tests/test_objection.py:322` | 316 | `audit` | attr ._append_lock | `with audit._append_lock, audit._checkpoint_lock():` |
| test | `tests/test_objection.py:322` | 316 | `audit` | call ._checkpoint_lock() | `with audit._append_lock, audit._checkpoint_lock():` |
| test | `tests/test_objection.py:323` | 316 | `audit` | attr .conn | `audit.conn.execute("BEGIN IMMEDIATE")` |
| test | `tests/test_objection.py:328` | 316 | `audit` | attr .conn | `audit.conn.execute("ROLLBACK")` |
| test | `tests/test_objection.py:330` | 316 | `audit` | call .close() | `audit.close()` |
| test | `tests/test_objection.py:277` | 334 | `audit -> param log of _dispatch` | call .record_intent() | `log.record_intent(cid, "operator", "direct_read", {"value": 7})` |
| test | `tests/test_objection.py:278` | 334 | `audit -> param log of _dispatch` | call .record_authorization() | `log.record_authorization(cid, "allow", "test authorization", risk_tier=0)` |
| test | `tests/test_objection.py:280` | 334 | `audit -> param log of _dispatch` | call .record_outcome() | `log.record_outcome(cid, result=result.decode("utf-8"))` |
| test | `tests/test_objection.py:281` | 334 | `audit -> param log of _dispatch` | call .reconstruct() | `assert log.reconstruct(cid).status is ActionStatus.SUCCEEDED` |
| test | `tests/test_objection.py:334` | 334 | `audit` | construct -> audit | `audit = AuditLog(str(tmp_path / "audit.sqlite3"))` |
| test | `tests/test_objection.py:344` | 334 | `audit` | passed to _dispatch(...) | `_dispatch(audit, f"cor_{index}_{step}")` |
| test | `tests/test_objection.py:346` | 334 | `audit` | call .close() | `audit.close()  # each worker owns its own AuditLog connection` |
| test | `tests/test_objection.py:354` | 334 | `audit` | call .verify_chain() | `assert audit.verify_chain()["rows"] == 180` |
| test | `tests/test_objection.py:355` | 334 | `audit` | call .verify_chain() | `assert audit.verify_chain()["intact"]` |
| test | `tests/test_objection.py:358` | 334 | `audit` | call .close() | `audit.close()` |
| test | `tests/test_patch.py:1134` | 1134 | `log` | construct -> log | `log = AuditLog(path)` |
| test | `tests/test_patch.py:1135` | 1134 | `log` | returned/yielded | `yield log` |
| test | `tests/test_patch.py:1136` | 1134 | `log` | call .close() | `log.close()` |
| test | `tests/test_patch.py:1140` | 1134 | `fixture audit -> param in test_reconstruct_step_single_attempt` | call .record_intent() | `audit.record_intent("cor_AAAAAAAAAA", actor="a", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1141` | 1134 | `fixture audit -> param in test_reconstruct_step_single_attempt` | call .record_authorization() | `audit.record_authorization("cor_AAAAAAAAAA", decision="allow", reason="ok")` |
| test | `tests/test_patch.py:1142` | 1134 | `fixture audit -> param in test_reconstruct_step_single_attempt` | call .record_outcome() | `audit.record_outcome("cor_AAAAAAAAAA", result={"ok": True})` |
| test | `tests/test_patch.py:1144` | 1134 | `fixture audit -> param in test_reconstruct_step_single_attempt` | call .reconstruct_step() | `step_recon = audit.reconstruct_step("mis_X", "step-0", ["cor_AAAAAAAAAA"])` |
| test | `tests/test_patch.py:1151` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .record_intent() | `audit.record_intent("cor_AAAAAAAAAA", actor="a", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1152` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .record_authorization() | `audit.record_authorization("cor_AAAAAAAAAA", decision="allow", reason="ok")` |
| test | `tests/test_patch.py:1153` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .record_intent() | `audit.record_intent("cor_BBBBBBBBBB", actor="b", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1154` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .record_authorization() | `audit.record_authorization("cor_BBBBBBBBBB", decision="allow", reason="ok")` |
| test | `tests/test_patch.py:1155` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .record_outcome() | `audit.record_outcome("cor_AAAAAAAAAA", result={"ok": True})` |
| test | `tests/test_patch.py:1156` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .record_outcome() | `audit.record_outcome("cor_BBBBBBBBBB", result={"ok": True})` |
| test | `tests/test_patch.py:1158` | 1134 | `fixture audit -> param in test_reconstruct_step_detects_concurrent_attempts` | call .reconstruct_step() | `step_recon = audit.reconstruct_step("mis_X", "step-0", ["cor_AAAAAAAAAA", "cor_BBBBBBBBBB"])` |
| test | `tests/test_patch.py:1164` | 1134 | `fixture audit -> param in test_reconstruct_step_ignores_correlation_ids_with_no_rows` | call .record_intent() | `audit.record_intent("cor_AAAAAAAAAA", actor="a", tool="write_file", payload={"x": 1})` |
| test | `tests/test_patch.py:1165` | 1134 | `fixture audit -> param in test_reconstruct_step_ignores_correlation_ids_with_no_rows` | call .record_outcome() | `audit.record_outcome("cor_AAAAAAAAAA", result={"ok": True})` |
| test | `tests/test_patch.py:1167` | 1134 | `fixture audit -> param in test_reconstruct_step_ignores_correlation_ids_with_no_rows` | call .reconstruct_step() | `step_recon = audit.reconstruct_step("mis_X", "step-0", ["cor_AAAAAAAAAA", "cor_NEVERWRITTEN"])` |
| test | `tests/test_review_regressions.py:240` | 240 | `writer` | construct -> writer | `writer = AuditLog(str(tmp_path / "audit.db"))` |
| test | `tests/test_review_regressions.py:244` | 240 | `writer` | attr ._append_checkpoint | `original = writer._append_checkpoint` |
| test | `tests/test_review_regressions.py:244` | 240 | `writer` | bound method ._append_checkpoint -> original | `original = writer._append_checkpoint` |
| test | `tests/test_review_regressions.py:247` | 240 | `writer` | call of bound method original() (= ._append_checkpoint) | `original(*args)` |
| test | `tests/test_review_regressions.py:251` | 240 | `writer` | assigns ._append_checkpoint (instance attribute replaced) | `writer._append_checkpoint = pause` |
| test | `tests/test_review_regressions.py:255` | 240 | `writer` | call .record_intent() | `writer.record_intent("test", "operator", "probe", {})` |
| test | `tests/test_review_regressions.py:257` | 240 | `writer` | call .close() | `writer.close()` |
| test | `tests/test_review_regressions.py:260` | 240 | `writer` | attr .db_path | `reader = AuditLog(writer.db_path)` |
| test | `tests/test_review_regressions.py:282` | 240 | `writer` | call .close() | `writer.close()` |
| test | `tests/test_review_regressions.py:260` | 260 | `reader` | construct -> reader | `reader = AuditLog(writer.db_path)` |
| test | `tests/test_review_regressions.py:263` | 260 | `reader` | call .verify_chain() | `return reader.verify_chain()` |
| test | `tests/test_review_regressions.py:265` | 260 | `reader` | call .close() | `reader.close()` |
| test | `tests/test_route_entrypoint.py:253` | - | `rt.audit` | Runtime.audit call .reconstruct | `reconstruction = rt.audit.reconstruct(result["correlation_id"])` |
| test | `tests/test_route_entrypoint.py:302` | - | `rt.audit` | Runtime.audit attr .conn | `approval_actor = rt.audit.conn.execute(` |
| test | `tests/test_route_entrypoint.py:452` | - | `rt.audit` | Runtime.audit call .reconstruct | `reconstruction = rt.audit.reconstruct(result["correlation_id"])` |

Constructions found: 33

- `core/bootstrap.py:75`: 1 tracked uses
- `core/f108_launcher.py:99`: 3 tracked uses
- `tests/test_f108_proposal.py:317`: 4 tracked uses
- `tests/test_h0.py:25`: 2 tracked uses
- `tests/test_h0.py:39`: 1 tracked uses
- `tests/test_h0.py:782`: 23 tracked uses
- `tests/test_h0.py:850`: 2 tracked uses
- `tests/test_h0.py:891`: 3 tracked uses
- `tests/test_h0.py:908`: 4 tracked uses
- `tests/test_h0.py:919`: 3 tracked uses
- `tests/test_h0.py:926`: 4 tracked uses
- `tests/test_h0.py:939`: 3 tracked uses
- `tests/test_h0.py:950`: 8 tracked uses
- `tests/test_h0.py:974`: 13 tracked uses
- `tests/test_h0.py:1006`: 8 tracked uses
- `tests/test_h0.py:1029`: 6 tracked uses
- `tests/test_h0.py:1046`: 7 tracked uses
- `tests/test_h0.py:1062`: 10 tracked uses
- `tests/test_h0.py:1086`: 4 tracked uses
- `tests/test_h0.py:1101`: 3 tracked uses
- `tests/test_h0.py:1121`: 4 tracked uses
- `tests/test_h0.py:1132`: 2 tracked uses
- `tests/test_h0.py:1143`: 3 tracked uses
- `tests/test_h0.py:1149`: 3 tracked uses
- `tests/test_h0.py:1161`: 2 tracked uses
- `tests/test_h0.py:1196`: 4 tracked uses
- `tests/test_h0.py:1223`: 4 tracked uses
- `tests/test_objection.py:287`: 12 tracked uses
- `tests/test_objection.py:316`: 10 tracked uses
- `tests/test_objection.py:334`: 9 tracked uses
- `tests/test_patch.py:1134`: 16 tracked uses
- `tests/test_review_regressions.py:240`: 8 tracked uses
- `tests/test_review_regressions.py:260`: 2 tracked uses

All *.py files parsed (excluding __pycache__ and core/audit_log.py).
