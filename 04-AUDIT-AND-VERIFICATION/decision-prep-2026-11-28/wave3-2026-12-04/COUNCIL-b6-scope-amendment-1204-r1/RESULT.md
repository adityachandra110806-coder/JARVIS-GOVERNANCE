RULING: (b)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).

Approve the six requested paths and one additional test file, `tests/test_cp13_proposal.py`. The Director’s Windows log shows **27 failures and all 164 setup errors from safety/autonomy database overlap, one B6-induced CP-13 test-double failure, and two unrelated F-122 strict XPASS results**. The overlap check stays. Restore the affected callers by separating their stores and explicitly enrolling the disposable runtimes intended to admit work. [Windows suite log:8858](D:/jarvis-work/b6-r2-windows-suite.txt:8858) · [bootstrap.py:68](D:/jarvis-work/b6/01-CORE-ENGINE/core/bootstrap.py:68) · [Windows suite log:7440](D:/jarvis-work/b6-r2-windows-suite.txt:7440)

## Exact amended allowlist

All paths are relative to `01-CORE-ENGINE/`. The existing 21 paths retain the limits in the re-pin. The seven additions are limited by function below. This amendment authorizes no new file. [Re-pin RESULT.md:9](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave2-2026-12-03/COUNCIL-B6-repin-1203-r1/RESULT.md:9) · [Round 2 PROMPT.md:8](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave3-2026-12-04/W-b6-killswitch-impl-1204-r2/PROMPT.md:8)

```text
core/bootstrap.py
core/safety.py
core/safety_binding.py
security/protected_state_registry.py
security/scope_guard.py
deploy/cp0708/10-cp0708-interlock.conf
deploy/cp0708/README.md
deploy/cp0708/jarvis-death-check
deploy/cp0708/jarvis-halt-alert@.service
deploy/cp0708/jarvis-restart-block-check
deploy/cp0708/jarvis-safety-maintenance
tests/_cp0708_service_worker.py
tests/_killswitch_restart_worker.py
tests/test_bootstrap.py
tests/test_continuous_cycle.py
tests/test_cp0708_interlock.py
tests/test_cp0708_maintenance.py
tests/test_h0.py
tests/test_path_containment.py
tests/test_protected_state_registry.py
tests/test_steps_2_5.py
capabilities/demo_harness.py
tests/test_a4_recovery_integration.py
tests/test_codex_cli_dispatcher.py
tests/test_cp13_proposal.py
tests/test_mission_runner.py
tests/test_reconciliation_scheduler.py
tests/test_route_entrypoint.py
```

| Added path | Authorized change |
|---|---|
| `capabilities/demo_harness.py` | `build_throwaway_runtime()` only, plus imports it needs. Confine explicit enrollment and separate storage to the disposable root. Preserve the standalone invocation, dispatcher opt-in, and real `MissionRunner` checks. [demo_harness.py:47](D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/demo_harness.py:47) · [demo_harness.py:78](D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/demo_harness.py:78) · [demo_harness.py:143](D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/demo_harness.py:143) |
| `tests/test_a4_recovery_integration.py` | `env()` only. Enroll the disposable store used by `rt()` and `authorized_rt()` before either constructs `Runtime()`. Preserve the explicit HALT and recovery assertions. [test_a4_recovery_integration.py:38](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_a4_recovery_integration.py:38) · [test_a4_recovery_integration.py:309](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_a4_recovery_integration.py:309) |
| `tests/test_codex_cli_dispatcher.py` | `route_env()` only. Enroll the disposable store and separate autonomy storage. [test_codex_cli_dispatcher.py:437](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_codex_cli_dispatcher.py:437) |
| `tests/test_cp13_proposal.py` | `test_no_go_descriptor_preflight_cli_exit_two_no_child()` only. Give its KillSwitch double the healthy `binding_report()` interface. Preserve the real preflight call and the assertions for exit 2, `FD_EXEC_UNAVAILABLE`, and zero child launches. [test_cp13_proposal.py:76](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp13_proposal.py:76) · [test_cp13_proposal.py:97](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp13_proposal.py:97) · [safety.py:437](D:/jarvis-work/b6/01-CORE-ENGINE/core/safety.py:437) |
| `tests/test_mission_runner.py` | `env()` only. Enroll once before constructing runtimes, including the tests that construct several concurrently. [test_mission_runner.py:47](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_mission_runner.py:47) · [test_mission_runner.py:1661](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_mission_runner.py:1661) |
| `tests/test_reconciliation_scheduler.py` | `_fake_rt()` and `_real_rt_and_ledger()` only, plus their immediate call sites if needed to pass a fixture-scoped `monkeypatch`. Preserve the sweep, heartbeat, and dispatch assertions. [test_reconciliation_scheduler.py:212](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_reconciliation_scheduler.py:212) · [test_reconciliation_scheduler.py:429](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_reconciliation_scheduler.py:429) |
| `tests/test_route_entrypoint.py` | `env()` only. Separate the stores and enroll for the in-process runtime tests. Preserve real preflight refusal and exit 2 in the subprocess cases. [test_route_entrypoint.py:68](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_route_entrypoint.py:68) · [test_route_entrypoint.py:226](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_route_entrypoint.py:226) · [test_route_entrypoint.py:609](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_route_entrypoint.py:609) |

Use the existing CP-07/08 test support for reuse where appropriate. For explicit enrollment, use the draft maintenance primitives for manifest generation and the `P1` → witness staging → `ACTIVE` sequence under synthetic HALT and restart block. Confine any platform emulation to disposable state. It may model ownership and descriptor enforcement, while the real manifest, row, witness, HALT, and latch checks must still decide admission. The standalone demo must stay pytest-free and must leave ordinary runtimes and their bindings unaffected. If that isolation requires a core bypass or another file, return the exact need to Council. [CP-07/08 test worker:66](D:/jarvis-work/b6/01-CORE-ENGINE/tests/_cp0708_service_worker.py:66) · [Maintenance manifest primitive:48](D:/jarvis-work/b6/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance:48) · [Maintenance boundary test:190](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp0708_maintenance.py:190) · [KillSwitch admission:331](D:/jarvis-work/b6/01-CORE-ENGINE/core/safety.py:331)

## CONFIRMED

- **Database overlap explains 191 outcomes.** Counting traceback blocks gives 164 setup errors and 25 direct failures at `bootstrap.py:77`, plus two route subprocess failures that return exit 1 with the same `ValueError` instead of reaching preflight and returning 2. The A4 fixture and demo builder both point safety and autonomy at `jarvis_safety.db`. The memory/documents fixture and reflection run reach the same demo builder. These failures demonstrate the storage prerequisite. The separate enrollment prerequisite follows from `KillSwitch.status()`, which refuses missing or unverified binding and requires matching active state. [A4 traceback:77](D:/jarvis-work/b6-r2-windows-suite.txt:77) · [Memory/documents traceback:7140](D:/jarvis-work/b6-r2-windows-suite.txt:7140) · [Reflection traceback:8719](D:/jarvis-work/b6-r2-windows-suite.txt:8719) · [Route subprocess failures:8145](D:/jarvis-work/b6-r2-windows-suite.txt:8145) · [Route subprocess failures:8314](D:/jarvis-work/b6-r2-windows-suite.txt:8314) · [A4 fixture:53](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_a4_recovery_integration.py:53) · [Demo storage:67](D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/demo_harness.py:67) · [KillSwitch admission:341](D:/jarvis-work/b6/01-CORE-ENGINE/core/safety.py:341)
- **CP-13 is a B6 integration regression in test setup.** The new `Runtime.preflight()` call to `binding_report()` raises `AttributeError` on the existing double before the test can exercise descriptor refusal. Fix the double and preserve the mandatory production preflight call. The two F-122 failures are strict XPASS results because the dispatcher now meets the test’s `LocalDispatchError` expectation while the old xfail marker remains. Keep F-122 on its separate cleanup route. [Windows suite log:7399](D:/jarvis-work/b6-r2-windows-suite.txt:7399) · [bootstrap.py:109](D:/jarvis-work/b6/01-CORE-ENGINE/core/bootstrap.py:109) · [CP-13 double:79](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp13_proposal.py:79) · [Windows suite log:7447](D:/jarvis-work/b6-r2-windows-suite.txt:7447) · [F-122 tests:218](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_fable_periph_capabilities_validation.py:218) · [Dispatcher error handling:905](D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/local_dispatcher.py:905)
- **The demo builder is dev/integration scope for this amendment and remains Class S for review.** It creates a throwaway runtime but reaches real H0 gates and real dispatch. Apply B11 independent cross-review, Windows and Linux evidence, and a written PR Decision section. A compatibility path that admits bare or unverifiable state would weaken fail-closed behavior and is denied. Preserve bare-install refusal, the one-way latch, and the completed-trip subprocess regression. [Demo harness:8](D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/demo_harness.py:8) · [Product lifecycle:19](D:/jarvis-work/b6/02-DOCUMENTATION/03-governance/PRODUCT-SCOPE-AND-LIFECYCLE-2026-11-28.md:19) · [B6 completion criteria:30](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave1-2026-11-28/B6-KILLSWITCH-REOPEN-SCOPE-DRAFT.md:30) · [Completed-trip regression:108](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_h0.py:108)

## INSUFFICIENT EVIDENCE

The supplied log establishes the immediate causes above. It does **not** establish a green suite after the fixture migration, rule out defects behind the constructor failures, or prove production enforcement. The worker’s Windows pytest-temp `PermissionError` blocked that runner’s verification. It is **not** a blocker to the scope amendment or local checkpoint. The Director’s completed run provides diagnostic evidence. The Windows gate still requires a completed run on the next exact candidate with a writable temp directory. This ruling used read-only source, diff, and log inspection. [Round 2 RESULT.md:10](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave3-2026-12-04/W-b6-killswitch-impl-1204-r2/RESULT.md:10) · [Windows suite log:8889](D:/jarvis-work/b6-r2-windows-suite.txt:8889) · [B6 evidence requirements:34](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave1-2026-11-28/B6-KILLSWITCH-REOPEN-SCOPE-DRAFT.md:34)

## Checkpoint, gates, and next job

**Checkpoint approved.** The Director may make one local commit named `wip(b6) r2, UNREVIEWED` on `fix/b6-killswitch-cp0708`, with parent `e451a91`, after checking that the staged diff contains exactly the 11 round-2 paths and that `git diff --check` passes. This is separate checkpoint authority. The round-2 worker’s no-commit instruction still applies to that worker. Keep the checkpoint local and master untouched. [Round 2 RESULT.md:30](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave3-2026-12-04/W-b6-killswitch-impl-1204-r2/RESULT.md:30) · [Round 2 PROMPT.md:2](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave3-2026-12-04/W-b6-killswitch-impl-1204-r2/PROMPT.md:2) · [Owner decision G-3:157](C:/Users/DELL/Downloads/JARVIS-OPEN-DECISIONS-2026-11-27.md:157)

**Next job — `W-b6-killswitch-impl-1204-r3`.** Record this ruling, pin the checkpoint on base `b42e31e`, and apply the bounded migration. Run the affected suites first, then the CP-07/08 tests three times and the full hermetic Windows suite on a runner with a fresh writable `D:\pytest-tmp` base. Reproduce the F-122 results against untouched `b42e31e` in the same environment before crediting them as baseline exceptions. Record the exact tree and raw logs. Keep the PR draft pending Linux functional evidence, clean-clone interpreter trace, and the disposable Linux systemd proofs. [Round 2 PROMPT.md:1](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave3-2026-12-04/W-b6-killswitch-impl-1204-r2/PROMPT.md:1) · [Round 2 PROMPT.md:20](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave3-2026-12-04/W-b6-killswitch-impl-1204-r2/PROMPT.md:20) · [Re-pin RESULT.md:24](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave2-2026-12-03/COUNCIL-B6-repin-1203-r1/RESULT.md:24)

Aditya retains the exact-artifact and privileged-execution decisions, production activation, irreversible actions, and separate F-098/F-099 closure. G5 continues to hold daemon-entry work and full integration merge. Javed performs the second-person check and retains PR review and merge after the evidence, independent security review, and approval gates are satisfied. [Owner decision G-3:157](C:/Users/DELL/Downloads/JARVIS-OPEN-DECISIONS-2026-11-27.md:157) · [Owner B6 decision:276](C:/Users/DELL/Downloads/JARVIS-OPEN-DECISIONS-2026-11-27.md:276) · [Re-pin RESULT.md:24](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave2-2026-12-03/COUNCIL-B6-repin-1203-r1/RESULT.md:24) · [B6 review gates:46](C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/wave1-2026-11-28/B6-KILLSWITCH-REOPEN-SCOPE-DRAFT.md:46)