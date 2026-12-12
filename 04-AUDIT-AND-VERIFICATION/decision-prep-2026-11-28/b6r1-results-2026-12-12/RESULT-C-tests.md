# RESULT-C-tests: WP-C test builder (C-T24 + L/LR), branch `b6r1/c-tests`

- Contract: `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r2.3 (sections 2 grep gate, 3.2, 3.6, 3.7, 6 WP-C, 7.2 A12/A17/A19), Council `COUNCIL-b6r1-trip-sweeprole-r1` Q2.
- Worktree: `D:\jarvis-work\b6r1\c3`. Base `0986fd1` (tip of `b6r1/c-client`). **Commit `f4e6ac7`**. Nothing pushed or merged. Master untouched.
- Only two new files. No other file was changed: `tests/test_r1_constructor_allowlist.py` and `tests/test_r1_linux.py`.

## Test map
### tests/test_r1_constructor_allowlist.py (W, OS-independent)
| Test | C-T / rule |
|---|---|
| test_c_t24_scanner_detects_every_pattern | C-T24: proves the scan is not vacuous. It finds every watched form and ignores comments and docstrings. |
| test_c_t24_allowlist_entries_are_documented | C-T24: every entry has a file, a function, a reason and an R1 reach value (no/writer/definition). |
| test_c_t24_every_store_constructor_hit_is_allowlisted | C-T24: `AuditLog(`, `AutonomyDial(`, `IdempotencyLedger(`, `KillSwitch(`, `RecoveryReservationStore(`, `_open_campaign_state_with_retry(`, `PersistentRecoveryGuard(`, `ReadOnlyAuditLog(`, and audit `.conn`. Any new hit fails. |
| test_c_t24_stable_allowlist_entries_still_match | C-T24: a stale allowlist entry fails. Entries the wiring may remove are flagged `stable=False`: bootstrap ledger_factory, route_entrypoint run_one_step, server `_audit`, morning `_audit_rows`. |
| test_c_t24_pending_wiring_constructors_are_gone | **xfail strict (pending WP-C core wiring)**: intake `halt_state` KillSwitch, computer `_kill_switch` KillSwitch, `__main__` `build_daemon` IdempotencyLedger |
| test_c_t24_remote_objects_constructed_only_in_allowed_modules | C-T24 / task: StateClient(, `from_environment`/`from_binding`, SafetyReader(, Remote*(, and SocketTransport( may appear only in core/state_client.py, core/safety_reader.py and core/bootstrap.py. |
| test_c_t24_no_aliased_import_of_a_watched_constructor | C-T24: no import may rename a watched constructor, so a renamed call cannot escape the scan. |
| test_q2_sweep_role_appears_only_in_the_three_allowed_places | Q2: SWEEP_ROLE appears only in its declaration (the literal), in `_role`, and in `StateClient.sweep_pass` |
| test_q2_sweep_pass_exposes_no_role_parameter | Q2 |
| test_q2_sweep_pass_sends_the_fixed_wire_role | Q2 (wire args exact; role kwarg/positional -> TypeError) |
| test_q2_no_production_sweep_pass_caller_outside_run_one_sweep | Q2 |
| test_q2_preflight_role_is_a_fixed_literal_everywhere | Q2: no computed role in any production preflight call. run_one_sweep takes only rt, reads no environ/argv, and makes exactly one preflight call. |
| test_q2_run_one_sweep_is_the_sole_sweep_pass_caller_after_go | **xfail strict (pending WP-C core wiring)**: exactly one `rt.state_client.sweep_pass(report_sha256=...)`, placed after the preflight call and after its `if not ...go` check |

### tests/test_r1_linux.py (L / LR, skip elsewhere with reasons)
| Test | C-T | OS |
|---|---|---|
| test_c_t9_l_real_kernel_reply_credentials_accepted_for_the_writer_identity | C-T9 (L) | L |
| test_c_t9_l_real_kernel_reply_from_another_identity_refused [uid, gid] | C-T9 (L) | L |
| test_c_t9_l_reply_without_kernel_credentials_refused | C-T9 (L) | L |
| test_c_t12_mission_runner_over_real_writer_on_socketpair | C-T12 | L non-root (the writer refuses uid 0) |
| test_c_t31_l_protocol2_manifest_requires_r1_and_refuses_without_state | C-T31 (L): r1_required True; require_r1_state and open_audit raise R1StateMissing; switch_for_environment is halted with `state writer unavailable: R1_STATE_MISSING`; no `jarvis_*` file appears in data | L |
| test_c_t31_l_protocol1_manifest_is_legacy | C-T31 (L) | L |
| test_c_t31_l_unreadable_manifest_is_undetermined_and_halted | C-T31 (L) | L |
| test_c_t31_l_runtime_refuses_r1_state_missing_before_any_resource | C-T31: **xfail strict (pending WP-C core wiring)** | L |
| test_c_t31_l_intake_refuses_and_never_creates_data_audit_db | C-T31: **xfail strict (pending WP-C core wiring)**; covers intake halt_state and `_open_audit` | L |
| test_c_t9_lr_real_transport_reply_authentication [writer-accepted, impostor-uid-refused, wrong-gid-refused, root-refused] | C-T9 (LR impostor). Runs the real SocketTransport through a root-owned scratch run dir, with setresuid responders. | LR |
| test_c_t9_lr_real_run_directory_and_socket_entry_refusals | C-T9 (LR): run dir mode/group, run dir symlink, socket entry mode/owner/symlink -> SOCKET_PATH | LR |
| test_cq1_reader_can_stat_but_not_list_or_read_the_01771_store | CQ-1 / A12. A reader uid outside the store group can stat the DB, witness and -wal/-shm, but cannot list the store or read any file, and a sqlite ro open fails. `SafetyReader.enforcement_report` reports the DB as not writable. | LR |

Scratch trees only. These tests never touch `/etc/jarvis` or `/run/jarvis-state`. The child in the CQ-1 test patches `load_binding` so it never reads the host anchor.

Not in these files: the L parts of C-T21, C-T22 and C-T36. They need the wired R1 Runtime and the registry tests, so they are left to `test_r1_runtime.py`, `test_protected_state_registry.py` and the integrated run.

## Results (Windows, `01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\b6r1\pt\c3`)
- Both files: **11 passed, 16 skipped (all Linux / Linux-root skips, with reasons), 2 xfailed**.
- Checked with `--runxfail` that both xfails fail only because the wiring is missing: the 3 pending constructors are still present, and no `sweep_pass` caller exists yet.
- No Linux host was available. WSL2 cannot start here because virtualization is off (`HCS_E_HYPERV_NOT_INSTALLED`). So the L/LR tests have **not been executed on Linux (UNVERIFIED)**. Two partial checks were done instead:
  - The C-T12 scenario logic (`build_c_t12` / `run_c_t12`) ran and passed on Windows with an in-process transport in place of the socketpair.
  - The C-T31 L cases ran on Windows with `state_client._is_linux` patched to True: the 3 non-xfail cases passed, and the 2 xfail cases failed for the expected reason (Runtime did not raise; intake built a local AuditLog).
  - Both checks used a temporary file that was deleted and never committed.
  - The real socket and credential paths run first in the integrated Linux run and in clone A step A7.

## Notes for the core builder / integrator
- When the wiring lands, remove the two xfail markers in `test_r1_constructor_allowlist.py` and the two in `test_r1_linux.py`. They are strict, so they will XPASS and fail until removed.
- Remove the matching entries from `PENDING_WIRING_REMOVALS`. Add any new store constructor that the wiring introduces to `ALLOWLIST` under review.
- The bootstrap entries match any `Runtime` method (prefix), so moving the legacy branch into a Runtime helper still passes.
- The run_one_sweep xfail expects the receiver `rt.state_client`, a single `report_sha256=` keyword, and placement after the `if not preflight["go"]` check (contract 6 WP-C text).
