# RESULT-fix-C2: REVIEW-C2 fixes on `b6r1/integration`: DONE (Windows), commit 89799f6

Worktree: `D:\jarvis-work\b6r1\integ`. Branch: `b6r1/integration`. Base: 3767061. New tip: **89799f6** (one commit). Not pushed, not merged. master not touched. CLAUDE.md not edited.
Commit trailer: "Decided by: Aditya (owner) 2026-12-11, Decision 47. Second-person check: pending (Javed)." plus Co-Authored-By.

## Items

| Item | Status | What changed |
|---|---|---|
| M-1 (BLOCKING) | FIXED | The F-5 seam moved by `git mv` from `tests/conftest.py` to `01-CORE-ENGINE/conftest.py`, with the code unchanged: the private `pytest.MonkeyPatch()`, the `real_manifest_probe` marker and the session `_absent_manifest_probe`. It now covers both pytest.ini testpaths. Behaviour for `tests/` is the same, because the seam is still the outermost conftest autouse fixture. New `capabilities/tests/test_r1_seam_capabilities.py` has two tests. (1) In-process: the probe is redirected and absent, `JARVIS_STATE` is not set, `r1_required()` is False, and `refuse_in_r1` does not raise. (2) Subprocess: pytest runs test (1) with `JARVIS_STATE` set in the environment and passes. The same run with `--noconftest` fails, which shows the check is not vacuous. Comment and docstring references were updated in `core/state_client.py`, `tests/test_r1_linux.py` and `tests/platform/test_r1_platform_wiring.py`. |
| L-1 | FIXED | `tests/test_r1_constructor_allowlist.py`: the bootstrap entries are now exact. `Runtime.__init__` covers KillSwitch, AutonomyDial and AuditLog. `Runtime._legacy_ledger` covers IdempotencyLedger; it is the real method, at bootstrap.py:402-404. There is no `prefix` anywhere. Every entry has `stable=True`, including route `run_one_step`, server `_Handler._audit` and morning `_audit_rows`. `test_c_t24_allowlist_entries_are_documented` now asserts that every entry is stable and has no prefix. |
| L-2 | FIXED | `core/mission_runner.py` `MissionRunner.__init__` (try/except attribute access, no `getattr`) and `core/route_entrypoint.py` `run_one_step` (`r1_mode(rt)`): with no callable `ledger_factory` and `rt.state` a non-empty str, they raise `StateWriterRefused("R1_LEDGER_FACTORY_MISSING", ...)`. The legacy fallback is unchanged. New tests in `tests/test_r1_runtime.py`: `test_l2_mission_runner_refuses_local_ledger_without_factory_in_r1` uses `SimpleNamespace(state="/s", data="/d")` with `IdempotencyLedger.__init__` forbidden. `test_l2_mission_runner_legacy_fallback_unchanged` covers no state, `state=None` and `state=""`. `test_l2_route_refuses_local_ledger_without_factory_in_r1` checks that no dispatcher or runner is built. |
| L-3 | FIXED | C-T30 now asserts `report["blockers"] == [f"kill switch halted: {halt_detail}; {halt_detail}"]`. The built SafetyReader gives the **doubled** form (the test passes), so the contract 3.6 / A17 / A20 text stays as it is. |
| L-4 | FIXED | `jarvis_platform/report/morning.py`: `_audit_rows(..., unreadable=)` collects the R1 ids whose read raised. The record key is `audit_rows_unreadable`. Evidence shows `- **NOT RECORDED** <step>: the audit rows for correlation id X could not be read from the state writer; they are not shown`, never the VERIFIED "no row" line. Unresolved shows "...could not be read from the state writer; they were not cross-checked against mission_steps". `cross_checks` skips these ids. The legacy SQL path is unchanged. Test: `tests/platform/test_r1_platform_wiring.py::test_morning_report_in_r1_failed_read_is_not_recorded_never_no_row`. |
| L-6 | FIXED | `core/state_client.py` `sweep_pass`: `heartbeat_at` must be float or None, and `refused` must be str or None. `swept is True` requires `refused is None` and a float heartbeat. `swept is False` requires `heartbeat_at is None`. Anything else raises `StateWriterUncertain(MALFORMED)`. This matches the writer's `_sweep_result` and `_publish` (state_writer.py:862-990). Tests in `tests/test_state_client.py`: 3 accepted shapes and 8 malformed shapes (str, int or bool heartbeat; swept without a heartbeat; swept with a refusal; non-str refused; heartbeat without credit). |
| I-4 | RECORDED | D-C7 (`jarvis_platform/r1_audit.py`) and D-C8 (`approved_repos.py` JARVIS_STATE protection) were added to `D:\jarvis-work\b6r1\RESULT-C.md` under Deviations. The D-C1 text there was updated for the seam move. |
| I-1 | RECORDED | `RESULT-C.md` has a new section, "Disclosure for the PR body (REVIEW-C2 I-1)". In R1, `/route` (`python -m core.route_entrypoint`) refuses every step, because `main()` → `supervise()` returns F108_NOT_AVAILABLE_IN_R1 (W17). I checked this at route_entrypoint.py:682. The WP-E runbook must say it too. |
| L-5 | NOT DONE | Non-blocking, and it was not in the fix brief. It is noted in D-C7. |

No check was weakened. Each change adds a refusal or makes a test stricter. The protected core files (audit_log, autonomy, idempotency, safety, safety_binding, infrastructure/) were not touched.

## Tests (Windows; from `01-CORE-ENGINE`; TMP/TEMP = `D:\jarvis-work\b6r1\pt\integ2`)
- Final, after the commit at 89799f6:
  - Command: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\integ2\bt-final tests/test_r1_constructor_allowlist.py tests/test_r1_runtime.py tests/test_state_client.py tests/test_mission_runner.py tests/test_route_entrypoint.py tests/platform/report tests/test_preflight_roles.py tests/platform/test_r1_platform_wiring.py capabilities/tests`
  - Result: **878 passed, 9 skipped, 22 deselected (live)**.
  - `tests/test_state_client*.py` and `tests/test_mission_runner*.py` each match only one file.
- `tests/platform/brain` was run on its own after the conftest move: **95 passed**. This checks that the root conftest does not disturb the `from conftest import FakePlanner` imports.
- Pre-existing artifact, not a regression: one invocation listed `tests/platform/test_r1_platform_wiring.py` before `tests/platform/brain`. In that run, the brain tests error with `fixture 'b6_binding' not found` (18 errors). The same command on an untouched 3767061 worktree gives the same 18 errors. That worktree was temporary and has been removed. Brain alone, or brain in normal directory order, passes.
- Linux / LR: NOT RUN (no host).

## SHAs
- Base: 3767061
- Fix commit: **89799f6** "WP-C: REVIEW-C2 fixes (M-1, L-1, L-2, L-3, L-4, L-6)"
