**B6 remains draft. The Windows suite is not green.** I continued the `e451a91` implementation on base `b42e31e` and kept all 21 candidate paths within the approved list. The sandbox denied pytest directory creation under `D:\pytest-tmp`, and several callers outside the approved list still rely on implicit enrollment.

## Implementation

- **Admission and binding.** KillSwitch requires a verified fixed manifest, an `ACTIVE/ARMED` SQLite row, and a matching `ARMED` witness. It checks protected HALT independently, latches on refusal, and leaves enrollment to maintenance. I strengthened descriptor read-back and SQLite sidecar checks and corrected a Windows timestamp comparison exposed by the full run. [safety.py](D:/jarvis-work/b6/01-CORE-ENGINE/core/safety.py:331) · [safety_binding.py](D:/jarvis-work/b6/01-CORE-ENGINE/core/safety_binding.py:112)
- **Trip durability.** `trip()` latches before I/O and attempts both sinks independently of AuditLog. Two confirmed writes return `TripResult`. One or zero confirmations raise `TripPersistenceError` with the corresponding durability outcome. [safety.py](D:/jarvis-work/b6/01-CORE-ENGINE/core/safety.py:397)
- **Bootstrap and path protection.** Bootstrap rejects divergent overrides and overlapping SQLite paths, preserves the existing preflight gates, and adds a blocker for unverifiable binding or restart-block state. ScopeGuard covers bound state and denies ancestor replacement through filesystem tools. Its report distinguishes writable safety parents from a proven ability to replace a file. [bootstrap.py](D:/jarvis-work/b6/01-CORE-ENGINE/core/bootstrap.py:62) · [protected_state_registry.py](D:/jarvis-work/b6/01-CORE-ENGINE/security/protected_state_registry.py:242) · [scope_guard.py](D:/jarvis-work/b6/01-CORE-ENGINE/security/scope_guard.py:297)
- **Draft maintenance and interlock.** The artifacts implement inventory and WAL folding on a working copy, classification using archived bytes, INTENT and tombstone primitives, and guarded transactions that preserve a legacy trip. The interlock includes invocation-bound marker consumption, exit 78 policy, ordered HALT and F1–F4 fallbacks, and bounded alert retries. F4 confirmation requires parent fsync and a fresh absence check. [jarvis-safety-maintenance](D:/jarvis-work/b6/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance:107) · [jarvis-death-check](D:/jarvis-work/b6/01-CORE-ENGINE/deploy/cp0708/jarvis-death-check:70) · [README.md](D:/jarvis-work/b6/01-CORE-ENGINE/deploy/cp0708/README.md:3)

## Verification

The last exact full-suite invocation, before the Windows timestamp correction, reported:

```text
16 failed, 971 passed, 14 skipped, 21 deselected, 28 xfailed, 1088 errors in 90.46s
```

The three CP-07/08 runs after that correction each reported **41 setup errors** with `PermissionError: [WinError 5]` under `D:\pytest-tmp`. I stopped the supplemental full-suite retries after pinning Python’s temporary directory there and getting no summary. Two registry checks and two API checks passed. The Windows descriptor read-back and ScopeGuard parent smoke checks also passed. The worktree interpreter trace flagged two parameter-derived, read-only directory opens in `pin_directory()` for review. Clean-clone trace evidence remains pending.

I retained the quoted bare-install expectation and the completed-trip hard-exit regression. The CP-07/08 tests cover D1–D8, witness damage, independent sink failures, WAL-only legacy trips, enrollment and clear boundaries, marker handling, F4 fsync failure, and alert outage. Round 2 also added bootstrap coverage for unreadable restart-block state and SQLite sidecar overlap. [test_h0.py](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_h0.py:58) · [test_cp0708_maintenance.py](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp0708_maintenance.py:41) · [test_cp0708_interlock.py](D:/jarvis-work/b6/01-CORE-ENGINE/tests/test_cp0708_interlock.py:85)

## Outstanding r5 work and scope amendments

- **Live ceremony.** The maintenance CLI exposes offline manifest prepublication only. B0–B3 inventory and quiescence, continuous-custody corroboration, the live HP authorization and off-host acknowledgment adapters, post-failure archival and restore orchestration, and P4/C4 release remain unimplemented as end-to-end procedures. They need the reviewed host-specific inputs and exact-artifact approval described in the draft. [README.md](D:/jarvis-work/b6/01-CORE-ENGINE/deploy/cp0708/README.md:41)
- **Runtime and interlock deviations.** Runtime refuses WAL without SHM; offline maintenance can fold that combination. Linux `/proc/self/fd` corroborates SQLite file identity, while connection-specific descriptor proof remains open. F3 drops to the daemon UID and GID to preserve sidecar ownership. `trip()` emits local structured failure diagnostics; off-host delivery of that per-sink event and normal-success telemetry remain unwired. The draft’s alert transport still needs approval. The static manifest shares r5’s coordinated-rollback limit, and all-fallback failure can still leave a manual launch possible.
- **Needs scope amendment.** The real daemon entry point and shutdown hook require G5 approval. The `jarvis.service` versus `jarvis-daemon.service` decision remains unresolved. The demo harness and fixtures in `test_a4_recovery_integration.py`, `test_codex_cli_dispatcher.py`, `test_mission_runner.py`, `test_reconciliation_scheduler.py`, and `test_route_entrypoint.py` still need explicit enrollment and separate autonomy storage. The demo harness also feeds the memory/documents and reflection integration tests.

**Disposable Linux systemd proof** remains required for service UID, ACLs, capabilities, mount and alias replacement resistance, SQLite opens and sidecars, helper privileges, custody and quiescence, migration and rollback, crash durability, exit 78 restart suppression, marker consumption, ordered F1–F4 fallback, alert receipt and outage, and HP-only release. F-098 and F-099 remain open.

## Git

`git diff --stat` against `e451a91` showed **11 files changed, 207 insertions(+), 56 deletions(-)**. Against `b42e31e`, the candidate contains **21 files changed, 2241 insertions(+), 278 deletions(-)**. `git status --short` showed only these modified paths, relative to `01-CORE-ENGINE/`:

```text
 M core/bootstrap.py
 M core/safety.py
 M core/safety_binding.py
 M deploy/cp0708/README.md
 M deploy/cp0708/jarvis-death-check
 M deploy/cp0708/jarvis-safety-maintenance
 M security/scope_guard.py
 M tests/_cp0708_service_worker.py
 M tests/test_bootstrap.py
 M tests/test_cp0708_maintenance.py
 M tests/test_steps_2_5.py
```

The allowlist, CRLF, and `git diff --check` checks passed. HEAD remains `e451a91`.