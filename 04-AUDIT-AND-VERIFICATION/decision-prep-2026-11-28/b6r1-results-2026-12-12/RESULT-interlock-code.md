# RESULT: interlock v2 code (COUNCIL-b6r1-interlock-v2-r1)

Status: CODE COMPLETE and committed (681814b, f2060f0, 07282b1); hermetic suite run on Windows (see Tests). Worktree D:\jarvis-work\b6r1\final,
branch b6r1/integration-final (base f234d72; the contract/runbook commits 8de21fb, 8853ff1 were already
on top). Not pushed. No VM, no WSL. Linux (L) and Linux-root (LR) tests written but NOT executed here
(Windows host; Decision 58 allows WSL read-only probes only).

Paths below: `DC` = 01-CORE-ENGINE/deploy/cp0708/jarvis-death-check, `RBC` = .../jarvis-restart-block-check,
`DROPIN` = .../10-cp0708-interlock.conf, `ALERT` = .../jarvis-halt-alert@.service, `T2` =
tests/test_cp0708_interlock_v2.py, `T2L` = tests/test_cp0708_interlock_v2_linux.py, `TM` =
tests/platform/daemon/test_interlock_clean_exit.py, `TE` = tests/test_cp0708_enroll.py.
Line numbers are at the final commit.

## Ruling condition -> code -> test

| Condition (ruling text) | Code (file:line) | Tests |
|---|---|---|
| C1 one root-owned record for jarvis-platform.service; helper and alert instance bound to the literal unit | DC:48 `UNIT`, DC:49 `ALERT_UNIT`; DC:348 `manager_identity` (cgroup leaf == literal unit + INVOCATION_ID == manager's `trusted.invocation_id` cgroup xattr, DC:325); record fields DC:505 `parse_record` (unit must be UNIT) | T2 `test_manager_identity_binds_the_literal_unit`, `test_i2_t8_...[released-wrong-unit]`, `test_every_check_error_is_logged_with_one_terminal_line` |
| C1 README sentence; retire jarvis-daemon.service | README.md lines 6-12 (exact sentence) | T2 `test_readme_names_the_guarded_unit_only`, TE `test_d_t27_readme_documents_interlock_v2` |
| C1 exit 4 / 0 / 1; log every return 1 incl. execution identity and helper custody; exact refusal line | RBC:19 `REFUSAL`, RBC:61 `main` (4/0/1, `refuse()` logs every 1: euid, injection env, custody, any exception) | T2 `test_i2_t1_restart_block_check_absent_present_and_errors`, `test_restart_block_check_logs_helper_custody` |
| C1 HALT command first; precommand order; ExecStopPost --post-stop | DROPIN (appended lines; unit of record untouched) | T2 `test_i2_t18_dropin_exact_lines_and_order`, `test_unit_of_record_is_unchanged_and_keeps_halt_first`; T2L `test_l_i2_t19_units_parse` (L, not run) |
| C1 keep OnFailure=jarvis-halt-alert@%n.service and marker write path; Restart=no on Q-12 approval | DROPIN (`OnFailure=...%n`, `Restart=no` per Decision 59 outcome, `Environment=JARVIS_CLEAN_EXIT_DIR=...`, `ReadWritePaths=/var/lib/jarvis-clean-exit`) | T2 `test_i2_t18_...` |
| C1 reserve marker setting and manager identity/result variables; refuse competing assignments and loader/interpreter injection | DC:266 `check_process_environment`, DC:278 `check_environment_files` (both env files, same reserved/injection set as runbook Stage 9i), RBC:46 `injected` | T2 `test_injection_or_marker_setting_refuses_admission`, `test_environment_file_scan` (repo templates pass) |
| C1 `+` commands: executable/import/environment custody | DC:220 `load_maintenance` (own path + maintenance helper chain), RBC:51 `load_binding_module`; DC:872 `check_import_custody` + TRIP child loader | T2 `test_restart_block_check_logs_helper_custody`, `test_trip_child_imports_are_the_declared_closure` |
| C2 marker dir jarvis:jarvis 0700, reader-owned 0600 marker, non-safety | core/interlock_marker.py (whole), DC:570 `open_marker_dir` (owner == manifest reader uid/gid, 0700, no ACL, same mount as record dir) | T2L `test_l_marker_*`, LR `test_lr_1_marker_dir_policy_and_symlink_swap` (not run) |
| C2 serialize admission, post-stop, incident updates in pinned root-private dir | DC:468 `records` (pin_directory private + flock `.lock`, DC:455), DC:475 `handler_lock` | all T2 flows (flock emulated on Windows) |
| C2 admission: verified absence of both flags, valid RELEASED/CLEAN, empty marker dir; durable PENDING (unit, invocation, boot) immediately before ExecStart | DC:1036 `admit` | T2 `test_i2_t2_released_start_writes_pending`, `test_admission_flag_refusal_is_journal_only`, `test_i2_t8_admission_refusals_open_an_incident[*]` |
| C2 only same invocation's root post-stop publishes CLEAN; requires success/exited/0 and canonical matching marker | DC:1115 `post_stop`, DC:1159 `resolve_admitted`, DC:383 `manager_clean`, DC:591 `validate_claim` (canonical bytes compare) | T2 `test_i2_t3_clean_cycles_...`, `test_only_the_same_invocation_publishes_clean`, `test_i2_t4_abnormal_outcomes_open_an_incident[*]` (incl. SIGTERM-as-success), `test_marker_numeric_lookalike_is_refused` |
| C2 missing/invalid/unresolved record refuses; previous-boot CLEAN admissible; previous-boot PENDING -> incident | DC:1036 `admit` (RECORD_MISSING/INVALID/UNRESOLVED_INVOCATION) | T2 `test_i2_t8_...`, `test_i2_t3_...` (OLD_BOOT CLEAN admitted), `test_power_loss_pending_is_found_at_the_next_start` |
| C2 pin marker parent and record dir; mount and ACL policy on dirs and files | DC:570, DC:468; files via `Directory.read/checked_open` (ACL, owner, mode, nlink) | T2L `test_l_hostile_marker_entries_*`, LR-1 (not run) |
| C2 atomic claim into unique root-private staging name on same verified mount; validate type/owner/mode/nlink/ACL/size before reading; bounded read; canonical bytes; root receipt only | DC:1174 claim (rename(2) by dir fds into `claim-<inv>-<uuid>`), DC:591 `validate_claim` | T2 `test_i2_t5_stale_or_invalid_marker_is_refused_and_preserved[*]`, `test_claimed_marker_changed_during_validation_is_refused`; T2L symlink/FIFO/hardlink/dir/oversized (not run) |
| C2 claimed inode untrusted; reject detectable changes; preserve refused artifacts without following/traversing | DC:591 (Directory.read compares fstat before/after and path stat); refused claims stay in record dir | T2 `..._changed_during_validation_...`; T2L `test_l_hostile_marker_entries_are_refused_never_followed` |
| C2 crash before receipt leaves PENDING; fresh empty marker dir before next admission | DC:1159 (CLEAN published before unlinking the claim; residue refuses admission DC:488) | T2 `test_i2_t22_crash_before_the_receipt_leaves_pending`, `test_i2_t6_marker_directory_residue_and_claim_failure` |
| C2 daemon marker only after orderly stop, completed shutdown incl. API, final fail-closed safety check | jarvis_platform/__main__.py:329 hook, :337 `interlock_clean_exit`; daemon.py:147 `final_safety_check` | TM all |
| C2 track halt observation separately from `_latched` | daemon.py:82 `_halt_seen`, :137/:153 set, :141 `halt_observed` (also HaltWatcher.halts) | TM `test_halt_observation_survives_resume`, `test_unreadable_kill_switch_counts_as_observed`, `test_halt_watcher_observation_counts` |
| C2 publish marker atomically without replacing; write/verify error -> unresolved, failure | core/interlock_marker.py:75 (O_EXCL temp + link(2), read-back) | TM `test_write_error_exits_1`; T2L `test_l_marker_never_replaces_an_entry` (not run) |
| C3 synchronous post-stop handles abnormal/unknown/markerless incl. explicit stop and shutdown; start-gate-discovered unresolved prior also | DC:1115, DC:1036 | T2 `test_i2_t4_...`, `test_markerless_clean_exit_is_an_incident`, `test_i2_t8_...[pending-*]` |
| C3 HALT first, RESTART_BLOCK second, record each, preserve root-owned incident before optional work; continue after each failure | DC:775 `open_incident` | T2 `test_halt_first_then_restart_block_each_persisted`, `test_incident_persistence_failure_still_asserts_both_flags`, `test_i2_t14_flag_failure_continues_to_every_later_step` |
| C3 then writer TRIP as manifest reader, then alert; persist each leg | DC:997 `run_handler_legs` (ATTEMPTING persisted before TRIP/alert) | T2 `test_i2_t10_...`, `test_alert_completes_with_delivery` |
| C3 admission blocked while incident unresolved, incl. failed assertion/event write/helper/alert | DC:488 `record_residue` (any incident-* / claim-* / tmp refuses) | T2 `test_unresolved_incident_blocks_every_later_admission` |
| C3 no path removes/replaces a flag or writes protected DB/witness | DC: flags only via maintenance `assert_flag` (create-if-absent/verify); no store access | T2 `test_i2_t15_no_direct_safety_writes_or_flag_removal` (AST), `test_q6_halt_observed_run_gets_one_correlated_trip` (HALT bytes unchanged); LR-3 (not run) |
| C3 REFUSED_START journal only; distinct outcomes for launch/setup failures and check errors | DC:618 `refusal_evidence`, DC:387 `abnormal_class` (LAUNCH_FAILURE, ABNORMAL_*, MALFORMED_MANAGER_METADATA), CHECK_ERROR terminal class DC:1336 | T2 `test_i2_t9_...[*]`, `test_insufficient_refusal_evidence_is_not_benign[*]` |
| C3 record absence/mismatch, malformed metadata, uncorrelated callback insufficient for benign | DC:618, DC:1203 `alert` (UNCORRELATED_CALLBACK keyed by handler's own invocation) | T2 `test_uncorrelated_callback_fails_closed[*]`, `test_insufficient_refusal_evidence_is_not_benign[*]` |
| C3 correlate by unit/invocation/boot; retain original event; duplicate/delayed callbacks cannot clear/misattribute/repeat | incident key = invocation (`incident-<id>`), DC:775 keeps stored incident, DC:1256 duplicate callback | T2 `test_duplicate_or_delayed_callback_never_repeats`, `test_status_detects_..._and_replay_runs_unfinished_legs` |
| C3 recheck both flags at final admission boundary after record preparation | DC:1088 (late flag restores the previous record, returns 3/4) | T2 `test_final_boundary_flag_restores_the_record`, `test_final_boundary_restore_failure_leaves_pending_for_post_stop` |
| C3 retain daemon preflight/live halt; state the limit | unchanged daemon code; README "Limits" | not code: contract/kit text |
| C4 alert unit no Wants=/Requires= on writer; stopped/masked writer -> TRIP UNCONFIRMED, incident blocked | ALERT (no Wants/Requires/After) | T2 `test_alert_unit_confinement_and_no_writer_dependency`, `test_i2_t12_trip_child_failures_are_unconfirmed[*]` |
| C4 alert unit NoNewPrivileges, AF_UNIX, ProtectSystem=strict, ProtectHome, PrivateTmp, PrivateDevices, RWP /etc/jarvis /var/lib/jarvis-interlock | ALERT | T2 `test_alert_unit_confinement_...` |
| C4 TRIP child: /usr/bin/python3 -I -B -S, fixed cwd, closed FDs, reader r/e/s UID+GID, no supplementary groups, zero caps; verify in actual unit | DC:919 `trip_via_writer`, DC:117 `TRIP_CHILD` (reports resuid/resgid/groups/caps/fds), DC:886 `parse_trip_result` (CONFIRMED only with exact creds) | T2 `test_i2_t10_...` (argv/kwargs exact), `test_i2_t12_...[wrong-uid,supplementary-group,capability]`; LR-2 (not run); A27i-7-8 kit |
| C4 fixed minimal env, trusted import paths incl. transitive imports and usable bytecode | TRIP_CHILD loads root-owned source of the 7-module closure by fd and compile() (no .pyc, no package __init__); DC:872 root pre-check | T2 `test_trip_child_imports_are_the_declared_closure`; T2L `test_l_trip_child_emits_one_bounded_json_line` |
| C4 StateClient.from_environment() + SafetyReader directly; TRIP confirmed only after authenticated fresh status | TRIP_CHILD (`SafetyReader.trip` returns only after its fresh SAFETY_STATUS check) | T2 `test_i2_t12_...[unconfirmed]` |
| C4 durable incident and per-leg results; missing executable/refused start/timeout/killed/rate limit/invalid output leave visible failure or unresolved incident | incident file + leg states; alert exit 1 unless COMPLETE; `--status` DC:1297 | T2 `test_status_detects_incidents_without_handler_...`, `test_handler_unavailable_still_asserts_both_flags` |
| C4 bounded detection of incident without handler terminal record; replay only unfinished legs by incident ID | DC:1297 `census` (`unhandled=`), DC:1281 `replay` | T2 `test_status_...`, `test_replay_refuses_unknown_or_malformed_ids` |
| C4 NO_TRANSPORT failed delivery leg; bound retries and descendant lifetime; delivery never gates flags | DC:963 `run_alert_leg`, DC:820 `run_bounded` (own session, output cap, deadline, group SIGKILL), MAX_LEG_ATTEMPTS | T2 `test_i2_t13_failing_transport_is_bounded`, `test_leg_attempts_are_bounded`; T2L `test_l_run_bounded_*` (not run) |
| C5 enroll, C8(d), HELPER/KERNEL pins unchanged | no change to jarvis-safety-enroll / maintenance / kernel (hashes below) | TE D-T9 (unchanged), `test_i2_t21_enroll_refuses_the_installed_v2_interlock`, D-T19 pins pass |
| C5 runbook stage texts | not code: runbook (other agent) | - |
| C6 A27i rows, V9-3-interlock proof | not code: contract/kit | - |
| C7 contract r3.0; D-T27 replaced by protocol-2 acceptance + protocol-1 refusal; updated death-check LF hash | TE `DEATH_CHECK_LF_SHA256` | TE `test_d_t27_interlock_v2_accepts_protocol_2`, `test_d_t27_interlock_v2_refuses_protocol_1` |
| Q-12 (Decision 59) Restart=no | DROPIN | T2 `test_i2_t18_...` |
| Q-6 (Decision 59) exit 1 + one correlated TRIP after a halt-observing run | __main__.py:337; incident TRIP leg once | TM `test_no_marker_and_exit_1[...halt]`; T2 `test_q6_halt_observed_run_gets_one_correlated_trip` |

## Commits (b6r1/integration-final, on top of 8853ff1; not pushed)

| Commit | Content |
|---|---|
| 681814b | interlock v2: daemon clean-exit marker and halt observation (core/interlock_marker.py new, jarvis_platform/__main__.py hook, daemon.py halt_observed/final_safety_check, TM) |
| f2060f0 | deploy/cp0708: restart interlock v2 (restart-block-check, death-check rewrite, drop-in, alert unit, README; T2, T2L, enroll D-T27 rewrite + Option U case + DEATH_CHECK pin; protocol-1 interlock tests and worker actions retired) |
| 07282b1 | tests: keep the caller's PYTHONPATH in child-process launches (Director request, A28 sim): test_cp0708_enroll.py fresh_worker, test_bootstrap_state_paths.py and test_bootstrap.py _child_env, test_f108_recovery_proposal.py x2. test_cp0708_interlock.py::test_exit_78_has_no_clean_marker no longer exists (retired with v2). No assertion changed |

All three carry the Council/Decision trailer and the Co-Authored-By/Claude-Session lines.

## Final hashes of the interlock files (LF bytes, for the runbook placeholders)

| File | git blob | LF sha256 |
|---|---|---|
| jarvis-restart-block-check (SHA_RBC) | e5debfb7d341d32d5611b125b524fc3abd83d70c | b868408fa8b584bb1574a1a4dc0c5f04518d5333ff7ba4c526eb3c63ab39a6ff |
| jarvis-death-check (SHA_DC) | 7db20491b502888e7406bd7a482ae61ed2e8027a | 71bd52c23906c0c32634bcc77a303185a12454d300f329434dd5485fab2082b0 |
| jarvis-halt-alert@.service (SHA_ALERT) | d769995d8f43b77d35645a843e182bcf4dd9175c | 9b62f1796be44db21edc293dddc88c30764e9a5950a18da4966b64871c734358 |
| 10-cp0708-interlock.conf (SHA_DROPIN) | b86fa96acd5560ef8276f9579f6ee189ba7dc06d | ffa8be8812d171fe30e74a1dac45b98a138d94f72ee3c069b1c96bd78d6649d2 |

tests/test_cp0708_enroll.py DEATH_CHECK_LF_SHA256 = 71bd52c2...82b0 (matches).

## Protected files: byte-identical (git blob before == after)

jarvis-safety-enroll 616fd53b, jarvis-safety-maintenance f2cf6249, core/safety.py 167f6771,
core/safety_binding.py 62014b6f, core/state_writer.py af7798dc, core/state_protocol.py 6a4e6dba,
core/state_client.py 7e11ff11, core/safety_reader.py d2b38bd9, deploy/apparmor/jarvis-state 2b619c37,
deploy/state/* (writer .service e41bb101, .socket a298a69e, tripwire .service f1bec330, .timer 3522c2b8,
tripwire b50c2c00, verify-stopped 3d6e1666), deploy/systemd/jarvis-platform.service af711170.
Full table (with file sha256): D:\jarvis-work\b6r1\pt\ilk\protected-before.txt. HELPER/KERNEL pins unchanged.

## Tests (Windows, Python 3.12, --basetemp under D:\jarvis-work\b6r1\pt\ilk)

- Final required suite at 07282b1 (all cp0708/interlock/enroll/maintenance/state_writer/state_client/
  safety_reader/deploy-runbook-sync/r1 files, every test file importing jarvis_platform.__main__,
  tests/platform/daemon, test_bootstrap*, test_f108): **1744 passed, 69 skipped, 1 failed**. The
  failure, test_halt_watcher_wp05.py::test_controller_death_windows_daemon_killed_mid_task[tripped],
  is a Windows file-lock flake (PermissionError on the test's own pids.txt); that file re-run alone:
  38 passed, 5 skipped. Untouched by this work. Log: pt\ilk\suite-run2.log.
- New: T2 135 tests pass; TM 15 pass; enroll file 202 passed + 1 skipped (incl. rewritten D-T27, I2-T21).
- PYTHONPATH check (PYTHONPATH=<dummy dir>): test_cp0708_enroll, test_bootstrap_state_paths,
  test_bootstrap, test_f108_recovery_proposal, test_cp0708_maintenance: 558 passed, 4 skipped.
- NOT RUN: T2L (12 L + 3 LR tests, skip on Windows). They need a Linux run (L) and a disposable root VM
  with JARVIS_INTERLOCK_LR=1 (LR). Also not runnable here: systemd-analyze (I2-T19).

## Changes the runbook/kit should know about (item 2 of the Director note)

Unchanged from the runbook's assumptions: maintenance helper in /usr/local/libexec; restart-block-check
exits 4/0/1; JARVIS_CLEAN_EXIT_DIR + ReadWritePaths; ExecStopPost `--post-stop`; Restart=no; alert unit
path; injection names. Changes and additions:
1. Drop-in adds `After=jarvis-state-writer.service` (ordering only, no Wants=). Not listed in Condition 1:
   without it, at shutdown the writer can stop before the platform's final fail-closed safety check,
   so every orderly reboot would become an incident. **Reviewer decision needed**; remove the line if
   rejected (then orderly reboot is expected to open an incident). Runbook Stage 9i checks are not
   affected (it reads Restart, OnFailure, ExecStartPre/StopPost, Environment, ReadWritePaths).
2. The helper's env-file reserved set now equals the runbook Stage 9i regex (adds MAINPID, MANAGERPID,
   JOURNAL_STREAM, NOTIFY_SOCKET, LISTEN_*, TRIGGER_*, JARVIS_CLEAN_EXIT_*); env-file mode rule =
   runbook's (root:root, regular, nlink 1, not group/other-writable). Re-checked at every admission and
   post-stop, not only at install.
3. The record directory gains `.lock` and `.handler.lock` (root 0600) on first use, plus `incident-<id>`
   and refused `claim-*` entries. Admission refuses any entry other than last-invocation, the two lock
   files and an `archive` directory, so the Stage 12 archive (move everything) and Stage 9i "empty
   RECDIR" rules are consistent.
4. Record format (for the HP release in Stage 15; no command is supplied): RELEASED exact bytes
   `{"record_version":2,"state":"RELEASED","unit":"jarvis-platform.service","invocation_id":null,"boot_id":null}` + LF,
   root:root 0600. The old `RELEASED\n` literal is refused (RECORD_INVALID).
5. New operator modes: `jarvis-death-check --status` (read-only, rc 0/2/1; lists incidents without a
   handler terminal record) and `--replay <incident-id>` (only unfinished legs; bounded, 10 attempts per leg).
6. Journal vocabulary for the kit: JARVIS-INTERLOCK-ADMITTED / -REFUSAL / -REFUSED-START / -CALLBACK /
   -CLEAN / -INCIDENT / -HALT / -RESTART-BLOCK / -TRIP (with correlation_id, peer_pid, peer_uid) / -ALERT /
   -HANDLED / -CHECK-ERROR, and exactly one `JARVIS-INTERLOCK-TERMINAL mode= unit= invocation= class= rc=`
   per helper run (the "unique handler terminal record" of V9-3). Admission refuses a flag with the same
   lines as the unit (`JARVIS-HALT-REFUSAL: ...` exit 3, `JARVIS-RESTART-BLOCK-REFUSAL: ...` exit 4).
7. Probe proofs (A27i): the production helpers refuse any unit other than jarvis-platform.service (cgroup
   + invocation xattr), and the alert helper any instance other than
   jarvis-halt-alert@jarvis-platform.service.service. A probe needs a hashed death-check variant that changes
   only line 48 (`UNIT = ...`). restart-block-check is not unit-bound (works unchanged in the probe).
8. Restart-block-check run by hand from a root shell (runbook Stage 9i step) refuses if the shell
   environment carries LD_*/PYTHON* (except PYTHONDONTWRITEBYTECODE/PYTHONUNBUFFERED)/MALLOC_*/GLIBC_TUNABLES etc.

No DEPLOY-SYNC test needed runbook text; D:\jarvis-work\blockers\RUNBOOK-TEXT-interlock-v2.md was not written.

## Unverified assumptions (VM proof must settle)

- systemd 255 runs ExecStopPost after an ExecStartPre failure and does not set EXIT_CODE/EXIT_STATUS
  when no main process ran (the classifier also accepts exited/3 and exited/4).
- A failed ExecStopPost leaves the unit `failed` so OnFailure fires (for "exit 0 without marker").
- `trusted.invocation_id` (or `user.invocation_id`) xattr on the unit cgroup holds the 32-hex invocation
  ID and is readable by the `+` helpers and the alert unit. If not, every helper run is a CHECK_ERROR
  (fails closed: nothing is admitted, but incident handling also stops).
- RestrictAddressFamilies=AF_UNIX + NoNewPrivileges allow the root-to-reader drop and the writer socket.

## r2: COUNCIL-b6r1-interlock-v2-r2 (code side), commit 1573d9c

Commit 1573d9c sits on top of 3aef123 (the contract/runbook commit). Only my own files were staged, by explicit path. Nothing was pushed. Line numbers are at 1573d9c. DC = jarvis-death-check, RBC = jarvis-restart-block-check, T2 = tests/test_cp0708_interlock_v2.py, TI = tests/test_cp0708_interlock_v2_integration.py (new file).

| r2 condition | Code (file:line) | Tests |
|---|---|---|
| C1 alert [Service] = the ruled text (no ProtectSystem, no ReadWritePaths) | jarvis-halt-alert@.service:17-32 | T2 `test_alert_unit_confinement_and_no_writer_dependency` (exact directive list; also rejects ProtectSystem, ReadWritePaths and any other mount-boundary setting) |
| C1 Linux-root integration under systemd-run with the exact alert properties: `--status` checked against the fixture census, both flag pins, the record pin and its mount IDs, the real TRIP child (r/e/s IDs, groups, caps, fds, NoNewPrivs, writer peer PID and correlation ID in the writer journal), the literal OnFailure instance (correlated journal-only refusal) | TI (whole file). Gated by JARVIS_INTERLOCK_INTEGRATION=1 and root; TRIP and START each need their own opt-in. Kept out of the `_linux.py` file so that Condition 8's `-k test_lr_` still selects exactly 3 tests | TI: `installed_bytes_and_effective_alert_properties`, `status_under_the_alert_sandbox`, `flag_and_record_pins_under_the_alert_sandbox`, `real_trip_child_from_the_alert_sandbox`, `literal_onfailure_instance_journal_only_refusal` (NOT RUN: Windows) |
| C1 the TRIP child records its NoNewPrivs and descriptor census | DC:138 (child reads NoNewPrivs), DC:149 (`delivered`, `fds`), DC:977 `parse_trip_result` (detail carries peer UID/GID, groups, caps, fds, nonewprivs, delivered) | T2 `test_trip_detail_records_the_child_credential_census` |
| C2 lazy locks kept | unchanged (`.lock` and `.handler.lock` are created on first use) | TI refusal test compares record entries excluding the two lock files |
| C3 ruled production [Unit] section and stop-ordering text | 10-cp0708-interlock.conf:10-18 | T2 `test_dropin_stop_ordering_section_is_the_ruled_text`, `test_i2_t18_dropin_exact_lines_and_order` |
| C5 F-3 order: journal header, HALT first, RESTART_BLOCK second, each persisted | DC:866 `open_incident` (unchanged; the ruling confirms it) | T2 `test_halt_first_then_restart_block_each_persisted`, `test_incident_persistence_failure_still_asserts_both_flags` |
| C6 A27i-6c fault harness | not code here: kit (a separately reviewed Linux-root harness). I2-T22 is kept as the publication-exception regression | T2 `test_i2_t22_crash_before_the_receipt_leaves_pending` |
| C7 restart-block check needs real and effective UID 0 before any flag inspection; logs a mismatch and exits 1 | RBC:65 | T2 `test_i2_t1_*` (uid/euid combinations with RESTART_BLOCK present: exit 1, no refusal line) |
| C7 admission flag refusals use their own wording; the exact refusal lines stay with their own precommands | DC:1137 `refused_by_flag` (`JARVIS-INTERLOCK-ADMISSION-FLAG phase=<initial\|final> unit= invocation= flag=`), DC:1164 initial, DC:1209 final | T2 `test_admission_flag_refusal_is_journal_only[*]`, `test_final_boundary_flag_restores_the_record` |
| C7 REFUSED_START needs positive evidence of the refusing precommand and its matching flag; a precommand check error gets a distinct outcome; a present flag with missing main-exit metadata is not enough; the check-error control is exercised while a flag is present | DC:105-111 `PRECOMMANDS` and `EXEC_STATUS`; DC:652 `precommand_evidence` (`systemctl show --property=InvocationID --property=ExecStartPreEx`; must name the same invocation and the exact reviewed command list); DC:682 `classify_precommands`; DC:705 `refusal_evidence`; DC:1247 post-stop, DC:1362 alert | T2 `test_i2_t9_*` (24 variants, all with manager attribution), `test_insufficient_refusal_evidence_is_not_benign[*]` (incl. `flag-without-precommand-evidence`, `rbc-check-error-with-flag` giving PRECOMMAND_CHECK_ERROR, `admission-refused`, `halt-line-launch-failure`), `test_precommand_evidence_parses_the_manager_record[*]` |
| C7 shared alert instance: a confirmed TRIP is never replayed; an indeterminate one is reconciled before any retry; overlapping failures | DC:79 (TRIP leg state INDETERMINATE), DC:977 (UNCONFIRMED only when the child shows delivered=NO), DC:1107 (ATTEMPTING and INDETERMINATE are never retried; a TRIP-INDETERMINATE line is journalled) | T2 `test_replay_never_repeats_a_confirmed_or_ambiguous_trip[*]`, `test_i2_t12_trip_child_failures_are_never_confirmed[*]`, `test_overlapping_failures_keep_distinct_incidents` |
| C8 Linux gates | the tests exist: T2L has 3 `test_lr_` tests plus the L tests, TI has the integration tests | NOT RUN here (Windows host). They must pass on the clones the ruling names |

### Final interlock LF sha256 (for SHA_RBC / SHA_DC / SHA_ALERT / SHA_DROPIN after independent review)

| File | LF sha256 |
|---|---|
| jarvis-restart-block-check | 0f81cfce98b24f10d9c6fb209b1b28cde362b169b3e829b07c4a7f0f0943c711 |
| jarvis-death-check | f2a3429ab789b4c1760d964737a44a50729678792c84f2c255ab0abf50ac4fed |
| jarvis-halt-alert@.service | df03f6b1fc25a91185dfab1aec32086109464417a83d0e5a64f9e14ced734782 |
| 10-cp0708-interlock.conf | 067519508dcc6e1aab20843c8b1108f268235255981da5ab2934de3d2c545066 |

The DEATH_CHECK_LF_SHA256 pin in tests/test_cp0708_enroll.py is set to f2a3429a...4fed. The HELPER and KERNEL pins are unchanged.

### Protected files

All protected files have the same git blobs at 1573d9c as before this work: enroll, maintenance, safety.py, safety_binding.py, state_writer.py, state_protocol.py, state_client.py, safety_reader.py, the AppArmor jarvis-state profile, deploy/state/*, and jarvis-platform.service (blob ids as listed above).

### Tests (Windows, before the commit)

Full required suite: **1777 passed, 74 skipped, 0 failed** (log pt\ilk\suite-run3.log). T2 alone: 167 passed.

### Left for the runbook or kit (r2)

1. **New journal vocabulary for the judges:**
   - `JARVIS-INTERLOCK-ADMISSION-FLAG phase= unit= invocation= flag=` (admission flag refusals).
   - `JARVIS-INTERLOCK-REFUSED-START ... flag= precommand=<unit-halt-line|restart-block-check|admission> status=` (post-stop).
   - `JARVIS-INTERLOCK-CALLBACK ... class=REFUSED_START flag= precommand= status=` (alert).
   - `JARVIS-INTERLOCK-TRIP-INDETERMINATE` (replay or alert left a TRIP for reconciliation).
   - New incident classes: PRECOMMAND_CHECK_ERROR, PRECOMMAND_FAILURE, ADMISSION_REFUSED.
2. **REFUSED_START now depends on the manager.** Post-stop and alert run `/usr/bin/systemctl show --property=InvocationID --property=ExecStartPreEx -- jarvis-platform.service`, bounded to 15 s. The Stage 9i effective-unit check already pins the 3-command list. **The VM must confirm three things:**
   - The ExecStartPreEx line format on systemd 255. The parser expects `{ path= ; argv[]= ; flags= ; start_time=[..] ; stop_time=[..] ; pid= ; code= ; status=N[/NAME] }`.
   - A command that never ran shows `pid=0 ; code=(null)`.
   - The platform's InvocationID is still readable when the alert handler runs.

   **Effect if any of these fails:** every refused start becomes an incident. This fails closed, but V9-3-interlock and A27i-0..2 would then fail.
3. **TRIP leg states:** UNCONFIRMED (the request certainly had no effect; replay retries it) and INDETERMINATE (it may have committed; it is never retried automatically). Recovering an INDETERMINATE leg is an authorized-recovery action, done by reconciling against writer evidence and archiving the incident. No command is provided.
4. **Integration test environment:**
   - Required: JARVIS_INTERLOCK_INTEGRATION=1, plus the fixture's known census as JARVIS_INTERLOCK_EXPECT_STATUS_RC, JARVIS_INTERLOCK_EXPECT_INCIDENTS and JARVIS_INTERLOCK_EXPECT_FLAGS.
   - Opt-ins: JARVIS_INTERLOCK_INTEGRATION_TRIP=1 (requests a real TRIP) and JARVIS_INTERLOCK_INTEGRATION_START=1 (starts the platform unit once, with HALT asserted).
   - Gap: the correlated incident whose TRIP reaches the real writer through the literal OnFailure instance needs an admitted run, so it belongs to the kit's admission-fixture rows.
5. **C6 A27i-6c** (kill post-stop after the claim and before CLEAN) needs the separately reviewed Linux-root fault harness from the kit. The production helper has no proof mode.