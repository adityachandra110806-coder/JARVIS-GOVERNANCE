# RESULT-A: WP-A `b6r1/a-layout-v2`: DONE (Windows green; Linux L/LR tests NOT RUN)

Status on 2026-12-11: the work is built against contract **r2** and committed.
- **Commit:** `f2a18966c024b570c1cad49d2e2c3e44b9e9192e`, branch `b6r1/a-layout-v2`.
- **Base:** `m1/host-pins` at `45430f1`, as r2 specifies.
- **Worktree:** `D:\jarvis-work\b6r1\a`.
- Nothing was pushed, nothing was merged, and master was not touched.
- History: paused earlier for CQ-10, then resumed after the r2 delta review allowed building.

## Built vs contract (6 WP-A)
| Item | Status |
|---|---|
| `MANIFEST_FIELDS` unchanged; `MANIFEST_FIELDS_V2` (9 fields, exact order); `MANIFEST_FIELDS_BY_PROTOCOL`; `STORE_MODE = {1: 0o1770, 2: 0o1771}` | done. Both tables are `MappingProxyType` (read-only). |
| CQ-1 single constant | `STORE_MODE_V2 = 0o1771` in `core/safety_binding.py`. `STORE_MODE[2]` and `store()` both use it. |
| `load_binding` reads `protocol_version` first, then `read_record` with that protocol's exact fields; protocol-2 `reader_uid` is an int, > 0 and ≠ `daemon_uid`; the other rules are unchanged | done (`_manifest_fields`, `_manifest_binding`) |
| `SafetyBinding` gains trailing `protocol: int = 1`, `reader_uid: int \| None = None` | done. Existing positional constructions still work (A-T1). |
| `store()`: protocol 1 keeps the exact old call; protocol 2 adds `store_mode=STORE_MODE[2]` | done (A-T14) |
| `pin_directory(..., store_mode=0o1770)`: a mode outside `STORE_MODE.values()` raises `BindingError`; the store branch compares `mode != store_mode` | done. The default is unchanged, so the `jarvis-death-check` marker pin behaves as before. |
| `require_reader()`: Linux only; protocol 2; resuid == reader_uid×3; store_gid not in resgid or getgroups; CapEff/CapPrm/CapAmb are 0 | done. It uses the same parser as `require_daemon` (reimplemented so that `require_daemon` stays byte-identical). |
| `manifest_bytes(*, protocol, db, daemon_uid, store_gid, reader_uid)`: protocol 2 only, fresh `token_hex(16)`, witness/halt/SELF_BIND, validated by the `load_binding` rules | done. It builds bytes and writes nothing. |
| `core/safety.py`: `process_latch`, `process_latch_reason` (under `_LATCH_LOCK`, set-once, same global); `KillSwitch._latch` delegates | done. The diff touches only these two functions and the `_latch` body. `status/trip/binding_report/enforcement_report` are byte-identical. |
| `tests/_cp0708_service_worker.py`: `setup_enrollment(..., protocol=1, reader_uid=None)` plus a protocol-2 reader fixture | done. Adds `setup_enrollment(protocol=, reader_uid=)`, `emulate_reader(monkeypatch, store, deny_store=True)` and `setup_reader(db, halt, monkeypatch, reader_uid=None, create=True, deny_store=True)`. |
| `tests/test_safety_layout_v2.py` (new) | A-T1..A-T12, A-T14 and the CQ-1 conditions |
| Helper `deploy/cp0708/jarvis-safety-maintenance` | unchanged. `git show HEAD:...` at f2a1896 hashes to sha256 `c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552` (A-T11 also checks this). |

## Deviations and extra helpers (accepted by the lead on 2026-12-11; all fail closed)
1. **Protocol-1 `store()`** keeps its exact `pin_directory` call with no `store_mode` argument. This was BF-f, and r2 adopted it as A-T14.
2. **A-T10** lives in the new test file. It re-runs `test_maintenance_boundaries_keep_fresh_process_halted` with `setup_enrollment` patched to protocol 2. `test_cp0708_maintenance.py` is not edited.
3. **Protocol fallback:** a `protocol_version` that is not exactly int 1 or int 2 (absent, bool, str, float, any other int) selects the protocol-1 field list. The existing field and policy checks then refuse it. This preserves the protocol-1 error messages, and there is no path to admission.
4. **Extra helpers:**
   - `store_mode_for(protocol)` raises `BindingError("unknown safety layout protocol")`. `store()` calls it for every protocol, so a binding with an unknown protocol refuses.
   - `_proc_self_status()` is a capability-file seam for tests; the production path is fixed at `/proc/self/status`.
   - `_manifest_fields` and `_manifest_binding` are the shared parser and validator used by both `load_binding` and `manifest_bytes`.
5. **`pin_directory` validates `store_mode` before the platform check.** The refusal is therefore testable on Windows, and it has no effect on callers that use the default.
6. **`process_latch` given a missing or empty reason (or a non-str) still latches,** using a fixed reason. This is stricter than before. KillSwitch always passes non-empty strings.
7. **`manifest_bytes` accepts an os.PathLike `db`** (via `os.fspath`), as the helper's `str(db)` does. bytes and None are refused.
8. **`require_reader` also refuses `reader_uid <= 0` or a non-int `reader_uid`,** with the "requires protocol 2" error. This is defensive, for bindings built in code.

## Files (protected marked)
- `01-CORE-ENGINE/core/safety_binding.py` **[P-LIST]**
- `01-CORE-ENGINE/core/safety.py` **[P-LIST]**
- `01-CORE-ENGINE/tests/_cp0708_service_worker.py`
- `01-CORE-ENGINE/tests/test_safety_layout_v2.py` (new)

`git diff --stat 45430f1 f2a1896` shows these 4 files only: 1011 insertions, 14 deletions.

## Tests
Every run was from `D:\jarvis-work\b6r1\a\01-CORE-ENGINE` with `TMP`/`TEMP` set to `D:\jarvis-work\b6r1\pt\a`, on Windows 11 with Python 3.12.

**Before** (base 45430f1, unmodified):
`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\a\bt-before tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_h0.py tests/test_halt_parent.py tests/test_bootstrap.py tests/test_bootstrap_state_paths.py tests/platform/test_b6_test_binding_scope.py tests/platform/api/test_api_halt_autonomy_aud1211.py tests/test_protected_state_registry.py tests/test_steps_2_5.py tests/test_route_entrypoint.py tests/test_a4_recovery_integration.py tests/test_mission_runner.py tests/test_continuous_cycle.py tests/test_reconciliation_scheduler.py`
Result: **907 passed, 11 skipped** in 192.63s. Log: `D:\jarvis-work\b6r1\pt\a\before.txt`.

**After** (the committed content):
the same command with `--basetemp ...\bt-after` and `tests/test_safety_layout_v2.py` added.
Result: **996 passed, 38 skipped** in 137.78s. Log: `D:\jarvis-work\b6r1\pt\a\after.txt`.
- That is 907 existing passes (all unchanged, so A-T13 holds on Windows) plus 89 new passes.
- The 27 extra skips are the new file's L/LR tests on Windows.
- Failures: none before, none after.

New file alone: 89 passed, 27 skipped.

**Linux NOT RUN.** WSL2 cannot start on this host ("virtualization is not enabled", HCS_E_HYPERV_NOT_INSTALLED), and no Linux machine was available. The following must be run on clean Linux (non-root and root, e.g. a VM clone or CI-root) before the WP review counts them:
- **L (non-root):**
  - `test_a_t5_real_walk_store_mode_emulated_owner` (10 cases)
  - `test_a_t6_require_reader_real_process`
  - `test_a_t12_protocol_2_killswitch_outside_daemon_uid_fails_closed`
  - `test_cq1_writer_store_pin_real_walk_emulated_owner` (2 cases)
- **LR (root):**
  - `test_a_t5_real_pin_directory_on_root_tree` (10 cases; uses a temporary directory directly under `/`, removed afterwards)
  - `test_cq1_reader_stat_succeeds_while_listing_and_reads_fail`
  - `test_cq1_writer_pin_succeeds_on_v2_store`
  - `test_cq1_scope_guard_passes_unweakened_on_v2_store`
- **Suite:** A-T13 on Linux, and the full suite on Windows and Linux. I ran only the affected files, because of the memory limit.

Suggested Linux command: `python3 -m pytest -q -p no:cacheprovider tests/test_safety_layout_v2.py tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_h0.py tests/test_halt_parent.py`, run once as a normal user and once as root.

A-T6 note: the contract marks A-T6 as L. Its seam tests patch `binding.sys`, `os.getresuid`/`getresgid`/`getgroups` and the status file, so they also run (and pass) on Windows. A real-process variant is L-only.

## CQ-1 approval conditions (Council: APPROVED 0o1771 with conditions)
- **The reader path never opens the store.** This is a W spy test: across `load_binding`, `require_reader`, `halt_present`, `anchor` + `verified_flag`, `os.stat` and `writable`, it records no `pin_directory` and no `os.open` of the store. It passes. Nothing in WP-A would require the reader to open the store, so there is no blocker.
- **Reader stat succeeds on DB, witness, `-wal` and `-shm`, while listing the store, opening it O_RDONLY, and reading the files all fail:** LR test, written, NOT RUN.
- **Writer pin succeeds** (`SafetyBinding.store()` as uid 4243 with group G on a real 0o1771 store), and a protocol-1 pin of the same store is refused: LR test, written, NOT RUN. There is also an L emulated-owner variant.
- **ScopeGuard passes unweakened** for a non-member on a 0o1771 store: no store entries in `writable_governance_targets`, and `check_path` refuses every safety path. LR test, written, NOT RUN.

## Open items for WP B/C/D/E builders
- **Start point:** build from `f2a1896` (or the integration tip once WP-A is stacked). Use `tests/_cp0708_service_worker.py` read-only:
  - `setup_reader()` / `emulate_reader()` give a protocol-2 store as seen by the reader. `require_reader` passes only for protocol 2, `require_daemon` refuses, and pinning the store raises PermissionError, as an O_RDONLY open does on 0o1771.
  - `setup_enrollment(protocol=2)` gives the writer/daemon view.
- **WP-B and WP-C:** `safety.process_latch(reason)` and `safety.process_latch_reason()` are the shared latch for SafetyReader and the writer's `SAFETY_STATUS` `writer_latched` field.
- **WP-C:** SafetyReader must never call `SafetyBinding.store()`, `pin_directory` on the store path, `read_witness`, `db_inventory`, `_read_db`, or the KillSwitch admission methods (contract 1.4 normative, C-T29). The emulated reader pin raises on any store pin, which helps that test.
- **WP-D:**
  - Use `binding.manifest_bytes(protocol=2, db=..., daemon_uid=..., store_gid=..., reader_uid=...)`.
  - Pin the store with `pin_directory(..., writable_group=G, mount_policy=SELF_BIND, store_mode=binding.STORE_MODE_V2)` (do not use a literal 0o1771).
  - Run `require_reader()` in reader children.
  - Per R-17, `jarvis-death-check` still pins `/srv/jarvis/data` with the default 0o1770 and so refuses on protocol-2 hosts. Its code is unchanged; D-T27 and the README note belong to WP-D.
- **Linux runs:** the L/LR tests and A-T13 on Linux are outstanding (see Tests).
