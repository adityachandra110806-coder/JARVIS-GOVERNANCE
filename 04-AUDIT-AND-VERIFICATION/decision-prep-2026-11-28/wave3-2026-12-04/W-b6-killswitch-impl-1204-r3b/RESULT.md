Round 3 verification is complete on `fix/b6-killswitch-cp0708` at `27ad960`. The affected tests and all three CP-07/08 runs passed. The full hermetic Windows suite reproduced only the two F-122 strict XPASS failures that the Director had already reproduced on untouched `b42e31e`. The eight files remain uncommitted.

## Changes and scope

All 28 candidate paths are on the original or amended allowlist. Every edit in the seven amended files is inside an authorized function or an immediate scheduler call site that passes fixture-scoped `monkeypatch`. The eighth file is the originally approved CP-07/08 service worker. CRLF and `git diff --check` passed.

| File and function | Change |
|---|---|
| `build_throwaway_runtime()` | Builds an explicitly enrolled demo under the disposable root. Its private binding and environment keep ordinary runtimes isolated. It still uses the real `Runtime` constructor, MissionRunner checks, and dispatcher opt-in. [demo_harness.py](/D:/jarvis-work/b6/01-CORE-ENGINE/capabilities/demo_harness.py:47) |
| `enroll_disposable()`, `disposable_pin()`, `enroll_runtime()` | Generate the manifest and run the draft `P1 → witness staging → ACTIVE` primitives under synthetic HALT and `RESTART_BLOCK`. I added a fresh witness read-back alongside the DB read-back before removing those flags. Platform emulation is confined to the disposable safety paths. [\_cp0708_service_worker.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/_cp0708_service_worker.py:100) |
| A4 recovery `env()` | Enrolls before either runtime fixture constructs a `Runtime`, with separate safety and autonomy stores. [test_a4_recovery_integration.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_a4_recovery_integration.py:38) |
| Codex dispatcher `route_env()` | Enrolls the disposable safety store and gives autonomy its own database. [test_codex_cli_dispatcher.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_codex_cli_dispatcher.py:437) |
| CP-13 descriptor preflight test | Gives the KillSwitch double a healthy `binding_report()`. The test still exercises real preflight and asserts exit 2, `FD_EXEC_UNAVAILABLE`, and zero child launches. [test_cp13_proposal.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp13_proposal.py:76) |
| MissionRunner `env()` | Enrolls once before runtime construction, including concurrent construction. The fixture keeps safety emulation active during the audit retry’s patch cleanup. [test_mission_runner.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_mission_runner.py:47) |
| Scheduler `_fake_rt()` and `_real_rt_and_ledger()` | Share enrolled runtime setup with separate stores and fixture-scoped environment changes. The immediate callers pass `monkeypatch`. [test_reconciliation_scheduler.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_reconciliation_scheduler.py:212) |
| Route entrypoint `env()` | Enrolls in-process fixtures and separates the stores. The subprocess cases still exercise real preflight refusal and assert exit 2. [test_route_entrypoint.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_route_entrypoint.py:68) |

The migrated runtimes use distinct `jarvis_safety.db`, `jarvis_autonomy.db`, and `jarvis_audit.db` files. Admission still depends on the real manifest, SQLite row, witness, HALT, and latch checks. The quoted bare-install expectation and completed-trip subprocess regression are present. The standalone smoke test blocked pytest imports and verified three real MissionRunner dispatches, demo isolation, HALT, latch persistence, and missing-witness refusal. [test_h0.py](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_h0.py:58) · [Standalone smoke log](/D:/jarvis-work/b6/.pt-r3/continuation-standalone-smoke.log)

## Verification

| Run | Verbatim pytest summary |
|---|---|
| Affected files, including demo, memory/documents, and reflection | `343 passed, 3 deselected in 147.13s (0:02:27)` |
| CP-07/08 run 1 | `249 passed, 1 skipped in 77.40s (0:01:17)` |
| CP-07/08 run 2 | `249 passed, 1 skipped in 94.40s (0:01:34)` |
| CP-07/08 run 3 | `249 passed, 1 skipped in 80.99s (0:01:20)` |
| Full hermetic Windows suite | `2 failed, 2073 passed, 16 skipped, 21 deselected, 26 xfailed in 381.87s (0:06:21)` |

The initial CP-07/08 attempts selected the nested pytest configuration and failed during collection. Their summaries were `8 errors in 1.44s`, `8 errors in 0.82s`, and `8 errors in 0.71s`. Selecting root `pytest.ini` with `-c` corrected the imports. The three completed CP runs preceded the full run. Logs and pytest temporary directories are under `.pt-r3`. [Affected log](/D:/jarvis-work/b6/.pt-r3/continuation-affected.log) · [Full log](/D:/jarvis-work/b6/.pt-r3/continuation-verified-full.log)

The two full-suite failures were `test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`. The dispatcher meets the tests’ `LocalDispatchError` expectation, so their strict xfail markers turn the passes into failures. F-122 stays on its separate cleanup route. [F-122 tests](/D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_fable_periph_capabilities_validation.py:218) · [Director’s Windows log](/D:/jarvis-work/b6-r3-windows-suite.txt)

## Items needing Council

G5 still holds the real daemon entry point, shutdown hook, and the `jarvis.service` versus `jarvis-daemon.service` decision. The PR remains draft pending Linux functional evidence, the clean-clone interpreter trace, disposable Linux systemd enforcement proofs, independent review, and exact-artifact approval for live maintenance and alerting. F-098 and F-099 remain open. The round-3 fixture migration requires no additional scope amendment. [Draft deployment README](/D:/jarvis-work/b6/01-CORE-ENGINE/deploy/cp0708/README.md:3)

## Git

`git diff --stat`

```text
 01-CORE-ENGINE/capabilities/demo_harness.py        | 95 ++++++++++++++++------
 01-CORE-ENGINE/tests/_cp0708_service_worker.py     | 55 ++++++++++++-
 .../tests/test_a4_recovery_integration.py          |  8 +-
 01-CORE-ENGINE/tests/test_codex_cli_dispatcher.py  |  6 +-
 01-CORE-ENGINE/tests/test_cp13_proposal.py         |  2 +
 01-CORE-ENGINE/tests/test_mission_runner.py        | 11 ++-
 .../tests/test_reconciliation_scheduler.py         | 70 +++++++---------
 01-CORE-ENGINE/tests/test_route_entrypoint.py      |  8 +-
 8 files changed, 182 insertions(+), 73 deletions(-)
```

`git status --short`

```text
 M 01-CORE-ENGINE/capabilities/demo_harness.py
 M 01-CORE-ENGINE/tests/_cp0708_service_worker.py
 M 01-CORE-ENGINE/tests/test_a4_recovery_integration.py
 M 01-CORE-ENGINE/tests/test_codex_cli_dispatcher.py
 M 01-CORE-ENGINE/tests/test_cp13_proposal.py
 M 01-CORE-ENGINE/tests/test_mission_runner.py
 M 01-CORE-ENGINE/tests/test_reconciliation_scheduler.py
 M 01-CORE-ENGINE/tests/test_route_entrypoint.py
```