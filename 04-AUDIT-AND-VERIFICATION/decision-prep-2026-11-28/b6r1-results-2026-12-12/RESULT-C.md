# RESULT-C: WP-C `b6r1/c-client`: DONE on Windows (core + stacked platform/tests parts green, V-1 recorded); Linux/LR NOT RUN

**Tip: `fa0957c`.** Stack, linear (`git log --merges e955839..HEAD` is empty):
- f94f0ac, 68e1747 (client and reader)
- 12f0b24 (= WP-B 70f0740)
- 0986fd1
- 1ff2730 (core wiring)
- a02dbdc (= WP-B dd17309)
- 197a389 (REVIEW-C1 fixes)
- 7265d84 (= c-tests f4e6ac7)
- 7b14287
- e30c7fa (= c-platform afe7be4)
- fa0957c

All cherry-picks applied cleanly.
`git diff e955839 HEAD` is empty for these files, as the PASS line requires: core/audit_log.py, autonomy.py, idempotency.py, safety.py, safety_binding.py, infrastructure/.

## V-1 (lead request): hermetic sets 1-7 at the stacked tree (= fa0957c content) vs the e955839 baseline
Windows, run one set at a time, TMP/TEMP = `D:\jarvis-work\b6r1\pt\c`. Logs: `D:\jarvis-work\b6r1\pt\c\v2-<n>.txt`. Summary: `v2-summary.txt`.

| Set | e955839 before | fa0957c after |
|---|---|---|
| 1 bootstrap/state_paths/h0/halt_parent/registry | 424p/8s | 424p/8s |
| 2 route/continuous_cycle/reconciliation/preflight_roles/codex_disabled/cp13 | **1F**/254p/1s | 257p/1s (P1-T11 fixed per Council Q2; +2 census tests) |
| 3 mission_runner/f108 x2/idempotency | 255p/1s | 255p/1s |
| 4 state_protocol/state_writer/safety_layout_v2 | 209p/28s | 228p/28s (WP-B round-2 tests) |
| 5 platform daemon/report/api | 374p/5s | 374p/5s |
| 6 platform tools1/sim | 547p/12s/1d | 547p/12s/1d |
| 7 review_regressions/a3/optional_deps/b6_binding_scope | 197p | 197p |
| 8 (new) test_r1_runtime/state_client/safety_reader | - | 133p/3s |
| 9 (new) r1_constructor_allowlist/r1_linux/platform r1 wiring | - | 35p/16s (16 = L/LR skips) |

There are no failures and no errors. Failures after stacking ⊆ failures before (the single baseline failure is fixed).

Not all of the work stacked on this branch is mine:
- The platform wiring (e30c7fa) is by the second builder; see `RESULT-C-platform.md`.
- `tests/test_r1_constructor_allowlist.py` and `tests/test_r1_linux.py` (7265d84) are by the third builder; see `RESULT-C-tests.md`.

My commits on top of their work:
- the C-T24 allowlist updates: legacy sweep constructors moved to `_sweep_pass_body`; new `__main__.runner_ledger` entry; `PENDING_WIRING_REMOVALS` emptied and the three former hits pinned absent;
- removal of all four strict xfails;
- `run_one_sweep` now calls `rt.state_client.sweep_pass(report_sha256=...)` literally.

The teardown error in `tests/platform/daemon/test_halt_watcher_wp05.py::test_halt_latch_audit_row_carries_the_kill_count` was caused by my `tests/conftest.py` seam. It requested the shared `monkeypatch` fixture, which changed the teardown order. The seam now uses a private `pytest.MonkeyPatch()`. Set 5 is clean again (0 errors, and 0 at e955839).

Open note for the platform part (not edited by me; jarvis_platform belongs to the platform builder): `jarvis_platform/r1_audit.py` can switch to `RemoteAuditLog.read_recent()` / `read_by_correlation()`. Both now return `AuditRows` carrying `.rows_truncated`, so it no longer needs to call `client.call` directly.

## Linux / root: NOT RUN (no Linux host available)
These were NOT RUN:
- `tests/test_r1_runtime.py::test_c_t22_dac_truth_non_root_proxy` and `::test_c_t12_linux_real_socketpair`;
- every L/LR test in `tests/test_r1_linux.py`, including the two C-T31 L tests whose xfail markers I removed. Their behaviour is implemented, but they are unproven on Linux;
- C-T9 LR impostor, the B-T* Linux tests, and VM steps A14-A20c/A27.

Writer authentication (CQ-2) stays UNVERIFIED on every target.

---
(Earlier progress record follows.)

# RESULT-C (core part, earlier): core R1 wiring GREEN

Contract: `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r2.2/r2.4 (WP-C), plus Council `COUNCIL-b6r1-trip-sweeprole-r1` (Q1 AMEND, Q2 APPROVE (a)) and REVIEW-C1 (PASS-WITH-FIXES, all fixes applied).
Split (lead, 2026-12-11):
- This branch covers core/ wiring, P1-T11, `tests/test_r1_runtime.py`, the client and the reader.
- jarvis_platform/* and capabilities/* go on `b6r1/c-platform`.
- C-T24 and the L/LR tests go on `b6r1/c-tests`.

Worktree: `D:\jarvis-work\b6r1\c`. Branch `b6r1/c-client`. Base `e955839`. Linear history, no merges.
Nothing pushed or merged. Master untouched. The scratch worktree `pt\c\base` was removed.

## Commits (newest last)
| SHA | What |
|---|---|
| f94f0ac | ScopeGuard FORBIDDEN_RELATIVE +5 / registry +5 SourceArtifacts (state_protocol, state_writer, state_client, safety_reader, exec_verify) + CQ-9 rationale |
| 68e1747 | `core/state_client.py`, `core/safety_reader.py`, `tests/conftest.py` (F-5 seam), `tests/_r1_support.py`, `tests/test_state_client.py`, `tests/test_safety_reader.py` |
| 12f0b24 | cherry-pick WP-B `70f0740` (round 2; clean) |
| 0986fd1 | client TRIP normalization via `state_protocol.normalize_trip_args`; `read_recent` takes `rows_truncated` |
| **1ff2730** | **core R1 wiring** (bootstrap, mission_runner, route_entrypoint, reconciliation_sweep incl. REVIEW-P1 F3 refactor, f108_supervision), P1-T11 per Council Q2, `tests/test_r1_runtime.py` |
| a02dbdc | cherry-pick WP-B `dd17309` (REVIEW-B2 N1, N2, L3; clean) |
| **197a389** | REVIEW-C1 F-1..F-8 (current tip) |

## Files
Protected [P-LIST]:
- `security/scope_guard.py` (+5 lines only)
- `security/protected_state_registry.py` (+5 entries + rationale/docstring)
- `core/bootstrap.py`
- `core/mission_runner.py`
- new `core/state_client.py`
- new `core/safety_reader.py`

[P-DIR]: `core/route_entrypoint.py`, `core/reconciliation_sweep.py`, `core/f108_supervision.py`.

Tests:
- `tests/conftest.py` (new)
- `tests/_r1_support.py` (new)
- `tests/test_state_client.py`
- `tests/test_safety_reader.py`
- `tests/test_r1_runtime.py`
- `tests/test_preflight_roles.py` (P1-T11 per Council Q2 only)

These are byte-identical to the base, as the PASS line requires: core/audit_log.py, autonomy.py, idempotency.py, safety.py, safety_binding.py, infrastructure/*.

## Built vs contract (core part)
- **r1_required / R1_STATE_MISSING (S-6, F-5):** `Runtime()` refuses before any resource, with typed `StateConfigurationError` codes `R1_STATE_MISSING` and `R1_UNDETERMINED`. No `data/jarvis_audit.db` is created (C-T31).
- **Runtime in R1:**
  - `JARVIS_STATE` is validated (`STATE_*` codes, C-T4).
  - Layout guard (C-T5): `STATE_OVERLAPS_DATA`, `STATE_OVERLAPS_WORKSPACE`, `STATE_OVERLAPS_APP`, `STATE_STORE_OUTSIDE`. Stricter than the text: the audit/autonomy DB parent must equal state, matching writer D9.
  - R1 defaults for the audit/autonomy DBs.
  - `state_client`, the SafetyReader, RemoteAuditLog/RemoteAutonomyDial, `ledger_factory` (C-T30).
  - Default safety name relocated to state; registry resolved under state (C-T2/C-T3).
  - Startup blockers: `state writer unavailable: <CODE>` (C-T6), `R1 mode requires safety manifest protocol 2` (C-T7).
  - Preflight blockers: `ptrace restriction missing: kernel.yama.ptrace_scope=<value>` (C-T35), `legacy safety artifact present: <path>` (C-T21).
  - Legacy mode adds only `state=None`, `state_client=None`, `ledger_factory` (= `IdempotencyLedger(ledger_path(rt))`). Legacy suites are unchanged and green (C-T1).
- **mission_runner:** `ledger_path` and the reservation store sit under `rt.state` when it is set (C-T25). The default ledger comes from `rt.ledger_factory`. No `getattr` in this module, so the dispatch-boundary test stays green.
- **route_entrypoint:**
  - Order: preflight → F-105 → `validate(mission_id)` → `RECOVERY_NOT_AVAILABLE_IN_R1` → `CODEX_DISABLED` (C-T14).
  - Ledger from `rt.ledger_factory`; recovery store paths under state.
- **f108_supervision, final order (F-ALIGN-7, contract 5.2 specifies it):** preflight → F-105 → `F108_NOT_AVAILABLE_IN_R1` → `F108_CODEX_DISABLED`. Pinned by `test_c_t15_f108_refusal_order_pinned`. Disabled-mode behaviour in legacy mode is exactly as WP-X tested.
- **reconciliation_sweep:**
  - REVIEW-P1 F3: `_sweep_pass_body(rt, preflight)` has no preflight call.
  - R1 branch in `run_one_sweep`: SWEEP_PASS is sent only after the literal-role preflight GO, and `run_one_sweep` is its sole production caller (C-T20; Council Q2 census test).
- **P1-T11 (Council Q2):**
  - Exactly one exempt module-level `SWEEP_ROLE = "reconciliation_sweep"` declaration in state_protocol.
  - `PREFLIGHT_ROLE*` names stay in bootstrap only.
  - `SWEEP_ROLE` may be used only in the declaration, in `_role` and in `StateClient.sweep_pass`.
  - `sweep_pass` has no role parameter, and its sole caller is `run_one_sweep`.
- **TRIP (Council Q1):** the local latch is set, then the reason/by are normalized via `sp.normalize_trip_args` (C-T10 with real surrogate pairs).

## Tests (Windows, from `01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\b6r1\pt\c`, one set at a time)
Before (e955839):

| Set | Result |
|---|---|
| 1 | 424p/8s |
| 2 | **1 failed (P1-T11)**/254p/1s |
| 3 | 255p/1s |
| 4 | 209p/28s |
| 5 | 374p/5s |
| 6 | 547p/12s/1d |
| 7 | 197p |

After 1ff2730 (core sets):
- R1 set: 259p/4s
- set 1: 424p/8s
- set 2: **257p**/1s (T11 fixed + 2 new census tests)
- set 3: 255p/1s

After 197a389: test_state_client + test_safety_reader + test_r1_runtime + test_state_writer + test_state_protocol = 272p/4s.

V-1 (sets 1-7 + R1 set at the tip): running; counts are recorded below when done.

## Test-ID coverage (core part)
- **Passing (W):** C-T2, C-T3, C-T4, C-T5, C-T6, C-T7, C-T8, C-T9 (seams), C-T10, C-T11, C-T12 (hermetic in-process writer), C-T13, C-T14, C-T15, C-T20, C-T21, C-T25, C-T26, C-T27, C-T28, C-T29, C-T30, C-T31 (runtime/client), C-T32, C-T33, C-T34 (client-writer and MissionRunner), C-T35, C-T36, C-T38.
- **NOT RUN (no Linux):** `test_c_t22_dac_truth_non_root_proxy` and `test_c_t12_linux_real_socketpair` (both in `tests/test_r1_runtime.py`). C-T9 LR impostor (real listener under another uid) is with `b6r1/c-tests`.
- **Owned elsewhere:** C-T16/17/18/19/37 (platform wiring) on `b6r1/c-platform`; C-T24 on `b6r1/c-tests`.

## Deviations
- **D-C1:** the F-5 seam conftest also deletes `JARVIS_STATE` from the test environment (hygiene). R1 tests set it explicitly. (REVIEW-C2 M-1: the seam moved from `tests/conftest.py` to `01-CORE-ENGINE/conftest.py` so it also covers `capabilities/tests`.)
- **D-C2:** CONNECT/SOCKET_PATH (nothing delivered) raise `StateWriterUnavailable` even for writes. TRIP reports them as FAILED (REVIEW-C1 F-8).
- **D-C3:** If the writer returns TRIPPED but the follow-up status does not confirm it, sinks become `UNCERTAIN/confirmation` and the code becomes `NO_DURABLE_HALT_CONFIRMED`.
- **D-C4:** `read_recent` and `read_by_correlation` return an `AuditRows` list subclass carrying `.rows_truncated` (REVIEW-C1 F-4). Platform consumers can read the flag.
- **D-C5:** The Runtime treats a client without a manifest writer identity (unreadable manifest) as "every reply unauthenticated". The binding failure itself is already a store blocker.
- **D-C6:** `python -m tools.interpreter_trace .` reports a HIGH filesystem-sink finding at `core/state_client.py` `_OsOps.open_dir` (a parameter path reaches `os.open`). It is the same class as the existing `core/safety_binding.py:pin_directory` findings. The path is the constant `/run/jarvis-state` (or `/run`) from the constructor default; no model-chosen value reaches it. Disclosed, not suppressed.
- **D-C7 (REVIEW-C2 I-4):** new file `jarvis_platform/r1_audit.py`, outside the WP-C file list. It holds the R1 read helpers for the platform audit consumers (morning report AUDIT_READ_BY_CORRELATION, api `/api/audit` AUDIT_READ_RECENT). It calls `audit.client.call` directly with read-only verbs, the same reply shape checks (stricter: every row must be a dict) and no retry. Reviewer: ACCEPT on substance (L-5, non-blocking: switch to `RemoteAuditLog.read_recent`/`read_by_correlation` now that `AuditRows` exists; not done in this fix round).
- **D-C8 (REVIEW-C2 I-4):** `jarvis_platform/workspace/approved_repos.py` (outside the WP-C file list) also treats `JARVIS_STATE` as a protected location for task repositories (`approved_repos.py:110-112`). It only adds a refusal and never relaxes one. Reviewer: ACCEPT on substance.

## Disclosure for the PR body (REVIEW-C2 I-1)
- In R1 mode, `python -m core.route_entrypoint` (the `/route` path) refuses **every** step: `main()` always goes through `f108_supervision.supervise()`, which returns `F108_NOT_AVAILABLE_IN_R1` (contract W17) before anything else. The R1 recovery refusal in `run_one_step` (`RECOVERY_NOT_AVAILABLE_IN_R1`) is reached only by in-process callers such as `core/continuous_cycle.py`. Consequence: the `/route` skill does not work on an R1 host. This is consistent with W17 and must also be stated in the WP-E runbook.

## Notes for WP-E
- New R1 preflight blockers:
  - `ptrace restriction missing: kernel.yama.ptrace_scope=<value>` (value is the file text, or `missing`/`unreadable`/`empty`);
  - `legacy safety artifact present: <path>`;
  - startup: `state writer unavailable: <CODE>`, `R1 mode requires safety manifest protocol 2`.
- Runtime refusals: `STARTUP BLOCKED [R1_STATE_MISSING]` / `[R1_UNDETERMINED]` / `[STATE_*]` via the existing F-109 print path.
- The sweep in R1 prints its result JSON with `refused` (writer codes, or `STATE_WRITER:<CODE>`). The exit is 2 unless `swept` is true.
