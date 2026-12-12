# RESULT-C-platform: WP-C jarvis_platform + capabilities part, branch `b6r1/c-platform`: DONE (round 1)

Contract: `CONTRACT-B6-R1.md` r2.3 (WP-C files list for jarvis_platform/capabilities; section 2 rows W2, W3, W5, W6, W9, W10, W16, W22; 3.4 read verbs; F-4).
Worktree `D:\jarvis-work\b6r1\c2`, base `0986fd1` (tip of `b6r1/c-client`). Nothing pushed or merged. Master untouched. No file under `core/`, `security/` touched; `tests/test_r1_constructor_allowlist.py` and `tests/test_r1_linux.py` not touched.

## Commit
| SHA | What |
|---|---|
| afe7be4 | platform + capability harness R1 wiring, `jarvis_platform/r1_audit.py`, `tests/platform/test_r1_platform_wiring.py` |

## Files and what changed
- `jarvis_platform/daemon/intake.py`: `halt_state()` uses `core.safety_reader.switch_for_environment(db, halt)` (explicit env overrides only). `_open_audit()` returns `state_client.open_audit()` when `r1_required()`. R1 without JARVIS_STATE raises R1StateMissing; undetermined raises R1Undetermined; CLI prints "failed: audit log not available (...)", changes nothing and creates no DB. Legacy: unchanged `AuditLog`.
- `jarvis_platform/report/morning.py`: `_open_audit` in R1 = `open_audit()` (no `ReadOnlyAuditLog`, no file, no lock); `paths["audit_db"]` = remote `db_path`. `_audit_rows` on a RemoteAuditLog uses AUDIT_READ_BY_CORRELATION one id per call (failed id skipped as before). Read-side truncation objects are kept as `payload_truncated`/`reason_truncated` and rendered as VERIFIED lines (bytes + sha256, "stored row is unchanged"). Ids with `rows_truncated` get a NOT RECORDED evidence line and an Unresolved line, and are skipped by `cross_checks` (no guessed pairing). `_chain`: "state writer unavailable" maps to UNAVAILABLE, not BROKEN. CLI: R1 refusal gives exit 78 ("refused: ...").
- `jarvis_platform/api/server.py`: `/api/audit` -> `_audit_get`. In R1: AUDIT_READ_RECENT with limit clamped to 200, response `{"rows", "rows_truncated", "limit"}`, 503 `audit log unavailable: <CODE>` on writer error, never `.conn`. Legacy response unchanged (`_audit` SQL path kept).
- `jarvis_platform/tools/computer.py`: `_kill_switch()` default = `switch_for_environment(JARVIS_SAFETY_DB or None, JARVIS_HALT_FILE or None)`. The old `<data>/jarvis_safety.db` default is gone in both modes, per W16.
- `jarvis_platform/__main__.py`: `r1_refusal()` (R1_STATE_MISSING / R1_UNDETERMINED). `main()` checks it before daemon/once/api (exit 78, prints "refused: ..."). `build_daemon()` raises `R1Refused` before importing/constructing Runtime. New `runner_ledger(rt)`: `rt.ledger_factory()` when present; raises for an R1 runtime (state_client or state set) without it; legacy local `IdempotencyLedger(ledger_path(rt))`.
- `jarvis_platform/sim/harness.py`: `refuse_in_r1()` / `SimRefusedInR1` (`SIM_LEGACY_ONLY`), called first in `Sim._boot`.
- `capabilities/demo_harness.py`: `refuse_in_r1(label, rt=None)` / `HarnessRefusedInR1` (`HARNESS_LEGACY_ONLY`), called in `build_throwaway_runtime` before any file and in `run_project`. It also refuses an R1 runtime object. `capabilities/memory_documents_integration_harness.py` calls it before and after building the runtime.
- `jarvis_platform/workspace/approved_repos.py`: `JARVIS_STATE` added to `protected_locations` (strengthening: a task repo can never be the state dir).
- New `jarvis_platform/r1_audit.py`: `is_r1_audit`, `read_recent(audit, limit) -> (rows, rows_truncated)`, `read_by_correlation(audit, cid) -> (rows, rows_truncated)`. It uses `audit.client.call(...)` with the same shape checks as core, because `RemoteAuditLog.read_recent/read_by_correlation` drop `rows_truncated`.

## Tests (Windows, from `01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\b6r1\pt\c2`)
- `python -m pytest -q -p no:cacheprovider --basetemp ...\bt-n2 tests\platform\test_r1_platform_wiring.py tests\platform\report` gave **85 passed** (new file: 23 tests).
- `... tests\platform\api tests\platform\daemon tests\platform\workspace tests\platform\tools1 tests\platform\test_b6_test_binding_scope.py capabilities\tests\test_demo_harness.py capabilities\tests\test_memory_documents_mission_integration.py capabilities\tests\test_reflection_integration_evidence.py` gave **891 passed, 19 skipped, 1 error**.
  - The error is `tests/platform/daemon/test_halt_watcher_wp05.py::test_halt_latch_audit_row_carries_the_kill_count`, a teardown error. **It also fails at base 0986fd1** (checked in a scratch worktree, since removed), so this change did not cause it. Likely cause: `tests/conftest.py`'s autouse seam requests `monkeypatch` first, so the test's `procs.kill_all` patch is still active when `_clean_registry` tears down. For the core/conftest owner.
- `tests\platform\sim\test_sim_preflight_p7.py` gave 5 passed. The full sim runall and the full suite were not run (memory limit).
- Contract IDs covered (platform parts): C-T16, C-T17, C-T18, C-T19, C-T31 (intake halt/cancel, morning render and CLI, `__main__` once/daemon/api, `build_daemon`, computer, sim and harnesses, for both missing-state and undetermined), C-T37, W9/W10 refusals, ledger factory.

## Needed from core / sibling builders
1. **C-T24 allowlist (c-tests builder):** `IdempotencyLedger(` moved from `jarvis_platform/__main__.py::build_daemon` to `jarvis_platform/__main__.py::runner_ledger` (legacy only; R1 raises). `KillSwitch(` is gone from `intake.py::halt_state` and `computer.py::_kill_switch`. Unchanged and still present, all legacy-only: `intake.py::_open_audit` `AuditLog(`; `morning.py::_readonly_audit` `ReadOnlyAuditLog`/`AuditLog`; `morning.py::_audit_rows` `.conn` (legacy branch); `server.py::_Handler._audit` `.conn`; `sim/harness.py::Sim._boot` `IdempotencyLedger(`; `sim/scenarios.py` `.conn`; `demo_harness.py::run_project` and `memory_documents_integration_harness.py` `IdempotencyLedger(` / `.conn`.
2. **Optional core API:** `RemoteAuditLog.read_recent/read_by_correlation` drop `rows_truncated`. If core adds a variant that returns it, `jarvis_platform/r1_audit.py` can call that instead of `client.call`.
3. Runtime must expose `ledger_factory`, and `state`/`state_client` (None or absent in legacy) for `runner_ledger` and the harness refusal to behave as designed. Per contract.
4. The pre-existing teardown error above (conftest seam fixture order).
