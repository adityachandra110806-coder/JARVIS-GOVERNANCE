# REVIEW: interlock v2 code (681814b, f2060f0, 07282b1; runbook 8de21fb, 8853ff1)

Reviewer: independent read-only reviewer (Claude agent), 2026-12-12. Worktree
`D:\jarvis-work\b6r1\final`, branch `b6r1/integration-final`, HEAD 07282b1. Base for the
protected-file comparison is 3dd8b5b. Nothing in the repository was changed. Governing text:
`D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r1-RULING.md` (the "ruling"), Decision 59
(Q-12 Restart=no, Q-6), the contract r3.0 (WP-I, §7.2 A27i, §7.3 V9-3-interlock, §9.2), the
design, and the fixer record `D:\jarvis-work\b6r1\RESULT-interlock-code.md`.

Paths: `DC` = `01-CORE-ENGINE/deploy/cp0708/jarvis-death-check`, `RBC` = `.../jarvis-restart-block-check`,
`DROPIN` = `.../10-cp0708-interlock.conf`, `ALERT` = `.../jarvis-halt-alert@.service`, `MK` =
`01-CORE-ENGINE/core/interlock_marker.py`, `PM` = `01-CORE-ENGINE/jarvis_platform/__main__.py`,
`DM` = `01-CORE-ENGINE/jarvis_platform/daemon/daemon.py`, `SB` = `core/safety_binding.py` (protected),
`T2` = `tests/test_cp0708_interlock_v2.py`, `RB` = `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`.
Line numbers are at HEAD.

## VERDICT: PASS-WITH-FIXES

The candidate is not ready for A27i until B1 and B2 below are fixed. B1 cannot be fixed inside the
current ruling: Condition 4 itself requires the settings that break it, so it needs a Council
amendment first. The state machine, marker handling, receipt logic, fail-closed paths, protected-file
custody and owner decisions are otherwise faithfully implemented.

## BLOCKING

**B1. The alert unit's required sandbox breaks every B6 pin in the OnFailure handler.** The alert
unit is `ALERT` lines 20-26: `ProtectSystem=strict` plus `ReadWritePaths=/etc/jarvis /var/lib/jarvis-interlock`.
systemd makes each `ReadWritePaths=` entry that is not already a mount point into a separate
identity self-bind mount in the unit's namespace. cp0708 README lines 26-29 state this as the
project's own understanding.
`SB` pins the fixed anchor `/etc/jarvis` with `same-as-root` unconditionally (`load_binding`,
`SB:579`; `MountWalk.admit`, `SB:221-225` refuses a component on a different mnt_id). The
maintenance helper's `assert_flag` (`pin_directory(binding.ANCHOR)`) does the same, as do DC
`flag_states` (DC:605) and `deliver_once`/`transport_present` (DC:943, DC:955). So inside
`jarvis-halt-alert@jarvis-platform.service.service`:
- `load_current()` fails, so the policy falls back to `SAME_AS_ROOT`. `pinned_records` on the
  self-bound `/var/lib/jarvis-interlock` then fails, `handler_lock` fails, and every callback ends
  in `HANDLER_UNAVAILABLE` (DC:1217-1228). No incident is written, no TRIP leg runs, and no alert
  is delivered.
- Its flag-leg fallback `assert_flag` fails for the same reason, so HALT and RESTART_BLOCK are
  `UNCONFIRMED`.
- `refusal_evidence` cannot read the flags, so even a benign HALT or RESTART_BLOCK refusal is never
  classified `REFUSED_START` by the handler. The TRIP child shares the namespace:
  `StateClient.from_environment()` gets no binding, so TRIP cannot be confirmed either.

This is still fail-closed for the restart barrier, because the root post-stop runs in the host
namespace (`+`) and asserts both flags first. But the Condition 3/4 TRIP and alert legs never run
automatically. The V9-3-interlock requirement fails: a "unique handler terminal record" with a
journal-only refusal becomes `HANDLER_UNAVAILABLE rc=1`. So do Stage 13 test 1 (with the
interlock: "exactly one journal-only refusal record (`REFUSED_START`) of the failure handler") and
A27i-5..8. The W tests cannot see this: T2 stubs `manager_identity`, `open_marker_dir`,
`reader_identity`, `run_bounded` and `_flock`, and the Linux and LR tests were not run.
(Contrast: `jarvis-state-tripwire.service` also uses `ReadWritePaths=/etc/jarvis`, but its script
writes HALT with plain `os.open` and never pins through `safety_binding`, so it is unaffected.)
*Exact fix:*
1. Council amendment of Condition 4. Remove `ProtectSystem=strict` and `ReadWritePaths=` from the
   alert unit, because B6's same-as-root anchor forbids a mount at `/etc/jarvis`. Keep
   `NoNewPrivileges=yes`, `RestrictAddressFamilies=AF_UNIX`, `PrivateTmp=yes`, `PrivateDevices=yes`,
   `ProtectHome=yes`, `ProtectKernelTunables/Modules/ControlGroups`, `LockPersonality`,
   `RestrictSUIDSGID` and `UMask=0077`. None of those mounts anything on the walked paths
   `/`, `/etc`, `/etc/jarvis`, `/var`, `/var/lib`, `/srv/jarvis/app/core` or `/run/...`.
   Changing the anchor policy is not an option: `safety_binding.py` is protected.
2. Edit `ALERT` to match, and update `test_alert_unit_confinement_and_no_writer_dependency` (T2:1020)
   to assert that `ProtectSystem` and `ReadWritePaths` are absent, with the reason.
3. Add an LR test or A27i-7 step that runs `jarvis-death-check --status`, `flag_states` and the TRIP
   child under `systemd-run` with the alert unit's exact properties. Re-pin `SHA_ALERT`.

Confidence: high on static grounds (systemd 255 `namespace.c` self-binds non-mount-point
`ReadWritePaths=`; SB refuses any mnt_id change under `same-as-root`). The A27i-7 VM step will
confirm it either way; it must not be waived.

**B2. Lock files contradict the "unchanged root record inventory" proof gates.** On first use,
`locked()` (DC:454-464) creates `.lock` in `/var/lib/jarvis-interlock`, and the alert creates
`.handler.lock`. That happens even for a benign refusal: the post-stop takes `records()` before
classifying, and the alert takes `handler_lock`. Stage 9i requires an empty RECDIR (`RB` Stage 9i
step 3). The first refused start on that host therefore adds two entries. V9-3-interlock requires
"unchanged root record and marker inventory", and RB Stage 13 says "the root record directory and
both flags unchanged". Both would fail or be ambiguous on the very first correlated refusal.
*Exact fix (text only, no code change):* in RB Stage 13 test 1, the A27i-1 and V9-3 kit checks and
contract §7.3, define the record inventory as "every entry except `.lock` and `.handler.lock`
(root:root 0600 regular files, created by the helper on first use), whose presence and policy are
checked but whose creation is not a change". Alternatively, have Stage 9i create both files
root:root 0600 after installation, and adjust the Stage 9i empty-RECDIR re-run rule and the Stage 12
reinstall text to match. Pick one and apply it to the runbook, contract and kit together.

**Acceptance precondition (not a code fix):** none of the T2L Linux tests (12) or LR tests (3) has
run. They cover real cgroup/xattr identity, the marker directory policy, hostile marker entries,
`run_bounded` group kill and the TRIP child. They must pass on Linux and on a disposable root VM
(as authorized) before A27i. The W suite only exercises the state machine.

## 1. Ruling conditions

| Condition | Met? | Evidence (file:line, test) | Gap |
|---|---|---|---|
| C1 one root record for `jarvis-platform.service`; helper and alert bound to the literal unit | Yes | DC:48-49; `manager_identity` DC:348-360 (cgroup leaf == unit, INVOCATION_ID == `trusted.invocation_id`/`user.invocation_id`, both must agree, DC:325-338); `parse_record` DC:511-513; T2 `test_manager_identity_binds_the_literal_unit` | RBC is deliberately not unit-bound (read-only check; usable by the probe). Acceptable. |
| C1 README sentence; `jarvis-daemon.service` retired | Yes | README lines 6-11; T2 `test_readme_names_the_guarded_unit_only` | - |
| C1 exit 4/0/1, log every 1, exact refusal line | Yes | RBC:19, RBC:61-82 (`refuse()` logs euid, injection, custody, any exception); T2 `test_i2_t1_*`, `test_restart_block_check_logs_helper_custody` | RBC checks only the effective UID, not the real UID (minor, N11). |
| C1 HALT command first, three lines in order | Yes | DROPIN:19-21; unit of record unchanged (blob af711170); T2 `test_i2_t18_*`, `test_unit_of_record_is_unchanged_and_keeps_halt_first`; RB Stage 9i step 9 checks `ExecStartPreEx` order and `flags=privileged` | - |
| C1 OnFailure, marker write path, Restart=no (Q-12) | Yes | DROPIN:13, 17-19 | `After=` extra line, see §5 |
| C1 reserve marker setting and manager variables; refuse competing/injection assignments | Yes (env files and runtime environment) | DC:102-108, DC:266-310 (both env files, root:root, nlink 1, no g/o-write, no continuation); MK `marker_required`; T2 `test_environment_file_scan`, `test_injection_or_marker_setting_refuses_admission` | Competing `Environment=` lines in other drop-ins are checked only at install (RB Stage 9i step 9 compares the effective `Environment`). Runtime `LD_*` detection happens after the dynamic loader has run, so the install-time check is the barrier (N3). |
| C1 `+` custody: executable, import, environment | Yes | DC:211-227 (`protect(SELF)`, `protect(HELPER)`, argv[0] == SELF); RBC:36-58; DC:872-883 + TRIP_CHILD:147-169 | - |
| C2 marker directory `jarvis:jarvis 0700` with a 0600 reader marker; non-safety | Yes | MK:83-123; DC:569-583 (owner == manifest reader, 0700, no ACL, same mount as the record directory) | - |
| C2 serialized in a pinned root-private directory | Yes | DC:435-479 (`private=True` pin + flock `.lock`; separate `.handler.lock`) | - |
| C2 admission: both flags absent, RELEASED/CLEAN, empty marker dir, durable PENDING immediately before ExecStart | Yes | DC:1036-1112 (DC:1052 flags, 1066 residue, 1071-1082 record, 1083-1086 marker dir, 1087 PENDING via `publish` with fsync and read-back) | - |
| C2 only the same invocation's post-stop publishes CLEAN; success/exited/0 plus canonical marker | Yes | DC:1133-1135, DC:1159-1200, DC:383-384, DC:586-600; T2 `test_only_the_same_invocation_publishes_clean`, `test_i2_t4_*` (including SIGTERM-as-success, forged-matching marker) | - |
| C2 missing/invalid/unresolved record refuses; previous-boot CLEAN admissible; previous-boot PENDING is an incident | Yes | DC:1070-1082; T2 `test_i2_t8_*`, `test_power_loss_pending_is_found_at_the_next_start` | - |
| C2 atomic claim into a unique root-private name on the verified mount; validate before reading; bounded read; canonical bytes | Yes | DC:561-566 (`rename` by directory fds: the entry is moved, never followed); DC:591-600 (lstat, `check_file` regular/nlink 1/owner/mode, size, then `Directory.read` = `checked_open` with ACL check plus before/after fstat and path stat, SB:312-360) | - |
| C2 claimed inode untrusted; refused artifacts preserved, not traversed | Yes | Refusals leave `claim-*` in the record directory; `record_residue` lists the top level only (DC:488-497) | The record directory may then hold a jarvis-owned directory (a claimed `marker` directory). Root never traverses it, and Stage 12 `find` inventories it without following links. Acceptable. |
| C2 crash before the receipt leaves PENDING; fresh empty marker dir required | Yes | CLEAN published before unlinking the claim (DC:1192-1195); residue refuses; T2 `test_i2_t22_*`, `test_i2_t6_*` | - |
| C2 daemon marker only after orderly stop, completed shutdown including the API, final fail-closed check; halt tracked apart from `_latched`; atomic without replacing; error means exit 1 | Yes | PM:292-331, PM:337-366; DM:82, 130-150, 153 (`_halt_seen` never cleared, plus `HaltWatcher.halts`); MK:72-131 (O_EXCL temp + `link(2)`, read-back, directory must hold exactly `marker`) | - |
| C3 synchronous post-stop handles abnormal/unknown/markerless, including stop and shutdown | Yes | DC:1115-1200; markerless DC:1183-1184 | - |
| C3 HALT first, RESTART_BLOCK second, each persisted, incident before optional work, continue after failure | Yes | DC:775-802 (each flag asserted, then persisted; persistence failure journalled and the run continues); T2 `test_halt_first_then_restart_block_each_persisted`, `test_incident_persistence_failure_still_asserts_both_flags`, `test_i2_t14_*` | - |
| C3 then TRIP as manifest reader, then alert, each persisted | Yes in code; broken in the deployed alert unit (B1) | DC:997-1027 (ATTEMPTING persisted before TRIP and alert) | B1 |
| C3 admission blocked while any incident is unresolved | Yes | Any `incident-*`, `claim-*` or tmp entry refuses (DC:488-497, 1066-1069); T2 `test_unresolved_incident_blocks_every_later_admission` | - |
| C3 no path removes or replaces a flag or writes DB/witness | Yes | Flags only through maintenance `assert_flag` (create-or-verify); the only unlink is the accepted claim; T2 `test_i2_t15_*` (AST) | - |
| C3 REFUSED_START journal-only; distinct outcomes for launch failures and check errors | Mostly | DC:618-641, DC:387-399, DC:1336-1363 | N2: with no `EXIT_*`, "flag present now" plus "record never admitted" is the evidence. A RBC exit 1 while RESTART_BLOCK is present is classified REFUSED_START, not CHECK_ERROR. Fail-safe (no main ran, flag present), but not a distinct outcome. |
| C3 insufficient evidence is never benign; correlation; duplicates and delays cannot clear or repeat | Yes | DC:1209-1215 (UNCORRELATED_CALLBACK keyed by the handler's own invocation), DC:1256-1261 (duplicate callback), `persist_incident` keeps the stored event (DC:735-744); T2 `test_uncorrelated_callback_fails_closed`, `test_duplicate_or_delayed_callback_never_repeats` | - |
| C3 final-boundary recheck after record preparation | Yes | DC:1088-1102 (restores the previous record; if the restore fails, PENDING stays for post-stop); T2 `test_final_boundary_*` | - |
| C4 alert unit: no Wants/Requires on the writer | Yes | ALERT; T2 `test_alert_unit_confinement_and_no_writer_dependency` | - |
| C4 alert unit confinement as worded | Implemented as worded | ALERT:18-31 | **B1: the wording is incompatible with B6's anchor pin.** |
| C4 TRIP child: `/usr/bin/python3 -I -B -S`, cwd `/`, closed fds, reader r/e/s UID and GID, no groups, zero caps, fixed environment, trusted imports | Yes (statically) | DC:919-937 (`user=`, `group=`, `extra_groups=[]`, `umask`, `env={"PATH":...}`, `close_fds`); TRIP_CHILD DC:117-192 (fd census, import custody, source-only `compile` of the 7-module closure, no `__init__`, no bytecode); DC:886-916 (CONFIRMED only with exact credentials, rc 0, `TRIPPED`, 32-hex correlation) | Not run on Linux (precondition). Python's `_posixsubprocess` runs setgroups, then setregid, then setreuid, so the saved IDs become the reader's. |
| C4 durable incident and per-leg state; bounded detection; replay by ID; NO_TRANSPORT is a failed leg; bounded retries and descendants | Yes | DC:1297-1329 `--status`, DC:1281-1294 `--replay`; DC:963-984; DC:820-867 (own session, output cap, deadline, killpg); MAX_LEG_ATTEMPTS | N4, N5 |
| C5 enroll, maintenance and kernel pins unchanged; runbook stage texts | Yes | §6; RB Stage 5b, 9i, 12, 13/15 carry the Council text verbatim | B2 |
| C7 D-T27 replaced; death-check LF hash updated | Yes | `test_cp0708_enroll.py:40` = 71bd52c2... (matches HEAD bytes); `test_d_t27_interlock_v2_accepts_protocol_2` / `_refuses_protocol_1` | - |

## 2. Security of the root helpers

- **The marker directory is jarvis-writable.** The parent `/var/lib` is root-owned and pinned, so
  jarvis cannot replace the `jarvis-clean-exit` entry. The directory is opened `O_NOFOLLOW|O_DIRECTORY`
  (SB:292-301), and its owner, mode, ACL and mount are checked on the fd (DC:571-581). The claim is a
  single `rename(2)` between directory fds, which moves the entry without following it, so swapping
  a symlink, FIFO, directory or hardlink into place only moves that entry into root custody. After
  the claim, `lstat` plus `check_file` refuses anything that is not a regular file with nlink 1,
  the reader's ownership and mode 0600. A `/proc/self/fd` link-back by a fd holder raises nlink,
  which is refused (fail closed). An in-place write through a held fd is caught by the
  before/after fstat and the canonical-bytes compare. Bytes changed after the read are never used.
  Hardlinks to root files are blocked by `protected_hardlinks`, and would be refused anyway.
  Cross-mount claims are refused by the mount check (EXDEV is also caught).
- **Can jarvis forge a clean receipt?** Only by a matching marker plus a manager `success/exited/0`
  for the same invocation and boot. That is the ruling's accepted same-UID limit. A stale marker
  (other invocation or boot) or a marker with `halt_observed` true is refused (T2 `test_i2_t5_*`).
  A forged marker cannot turn killed, timeout or nonzero into CLEAN (T2 `test_i2_t4_*[forged-matching]`).
- **Suppression or replay.** jarvis cannot write `/var/lib/jarvis-interlock` (root 0700, pinned
  `private=True`). The CLEAN record names the invocation, and admission refuses a record that
  already names the current invocation (DC:1081). Pre-placed marker entries refuse admission. Disk
  fill on the shared mount makes publication fail, which leaves PENDING or refuses (fail closed,
  denial of service only).
- **Environment and loader injection.** `#!/usr/bin/python3 -I` ignores `PYTHON*`, and
  `LD_*`/`GLIBC_TUNABLES` are refused at runtime (DC:266-271, RBC:46-48). As noted under N3, the
  loader has already consumed `LD_*` by then, so the install-time effective-environment check is
  the barrier. `EnvironmentFile=` can override manager variables such as `SERVICE_RESULT`; the
  helper re-scans both env files on every admission and post-stop (DC:1040, 1119), which closes
  that runtime vector.
- **Unit binding.** The cgroup v2 leaf must equal the literal unit. `INVOCATION_ID` must equal the
  manager-set `trusted.invocation_id` xattr, which needs CAP_SYS_ADMIN to write; if
  `user.invocation_id` is also present the two must agree. A forged `INVOCATION_ID` from an env file
  or drop-in is refused (T2 `test_manager_identity_binds_the_literal_unit`). The platform unit has
  no `Delegate=`, so control processes run in the unit's own cgroup. UNVERIFIED on systemd 255
  (precondition).
- **The TRIP child** drops privileges in the order setgroups, setregid, setreuid, and runs with
  `NoNewPrivileges`, no ambient capabilities, `-I -B -S`, `env={"PATH"}`, cwd `/`, `close_fds`, its
  own session and a 30 s deadline with a process-group SIGKILL. It reports its credentials, and the
  parent refuses anything other than the exact reader triple, empty groups and zero CapEff/CapPrm/CapAmb.
  Imports are root-owned source compiled by fd with `O_NOFOLLOW`, and the import closure is
  checked statically (T2 `test_trip_child_imports_are_the_declared_closure`). The child's fd census
  depends on the `listdir` fd being closed before `fstat` (N12, verify on Linux).
- **Exception paths.** `main()` catches everything and logs `CHECK-ERROR`, and every run ends with
  exactly one `TERMINAL` line (DC:1336-1363). A CheckError at admission writes no PENDING, so
  ExecStart never runs. A CheckError at post-stop leaves PENDING, so the next admission refuses
  and opens the incident.
- **Journal vocabulary.** Every interlock line carries the `JARVIS-INTERLOCK-` prefix, except the
  late-flag refusal. There DC:1030-1033 re-emits the unit's exact `JARVIS-HALT-REFUSAL` and RBC's
  exact `JARVIS-RESTART-BLOCK-REFUSAL` lines (N1).
- **Privileged `+` commands.** `+` drops the unit's `CapabilityBoundingSet=` and namespacing for
  those commands only, which is intended. Custody of SELF and the maintenance helper is checked
  before `runpy`.

## 3. Fail-closed behaviour on error paths

| Path | Behaviour | OK |
|---|---|---|
| Writer socket down, masked or stopped | TRIP child error, then `UNCONFIRMED`; incident INCOMPLETE; alert rc 1 | Yes (once B1 is fixed) |
| `NO_TRANSPORT` | Leg `NO_TRANSPORT`, which is not DELIVERED, so INCOMPLETE and rc 1, unit visibly failed | Yes |
| xattr unreadable or inconsistent | CheckError. Admission: no PENDING, no start. Post-stop: PENDING kept, next start refused. Alert: rc 1, incident left for `--status`/`--replay` | Yes |
| Unexpected record-directory entries | `RECORD_RESIDUE` incident; refuses | Yes |
| Concurrent handlers | `.lock` serializes record updates; `.handler.lock` serializes alert and replay; locks are released before `open_incident` re-locks (no self-deadlock); busy lock gives a CheckError or a journalled PERSIST UNCONFIRMED | Yes |
| Late flag after PENDING | Previous record restored and 3/4 returned; if the restore fails, PENDING is left and the post-stop opens an incident | Yes |
| Marker write fails in the daemon | Exit 1, so an incident | Yes |
| Alert handler killed or timed out | Incident has `handler=None`; `--status` counts it as unhandled; `--replay` runs unfinished legs (bounded) | Yes |

## 4. Owner and Council decisions

- **G5**: only `jarvis-platform.service` is guarded (DC:48, README, RB Stage 9i). Met.
- **Q-12 / Decision 59**: `Restart=no` is set in DROPIN:17 and checked in RB Stage 9i step 9; the
  unit of record is untouched. Met.
- **Q-6**: a run that observed a halt gets no marker and exit 1 (PM:347-352). The post-stop
  classifies `ABNORMAL_EXIT`, asserts or verifies both flags, and the handler makes exactly one
  correlated TRIP attempt. The incident needs an HP release. The API-held daemon stays visibly
  halted (`hold_on_halt`). Met in code (T2 `test_q6_*`, TM). The TRIP happens only once B1 is fixed.

## 5. Fixer's extra `After=jarvis-state-writer.service`: ACCEPT

It only orders units. It adds no `Wants=`/`Requires=`/`BindsTo=`, so stopping, masking or
inhibiting the writer stays effective, as Condition 4 intends. It changes nothing in the writer
unit, so the writer gets no platform interlock. There is no ordering cycle: the writer service is
ordered only after its socket, and the platform unit is already `After=jarvis-state-writer.socket`.
At shutdown it makes the platform stop before the writer, so the daemon's final fail-closed safety
check can reach the writer. Without it, every orderly reboot would become an incident.
Condition 1 lists what the drop-in must keep, not an exhaustive list. Record the acceptance in
the review record. Optionally, mention the line in RB Stage 9i's "What it is" paragraph.

## 6. Protected files: byte-identical (verified by the reviewer)

`git rev-parse` of 3dd8b5b against HEAD gives SAME for: jarvis-safety-enroll 616fd53b
(LF sha256 **1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1**),
jarvis-safety-maintenance f2cf6249 (LF sha256
**c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552**), core/safety.py 167f6771,
safety_binding.py 62014b6f, state_writer.py af7798dc, state_protocol.py 6a4e6dba,
state_client.py 7e11ff11, safety_reader.py d2b38bd9, deploy/apparmor/jarvis-state 2b619c37,
deploy/state/* (writer .service e41bb101, .socket a298a69e, tripwire b50c2c00, .service f1bec330,
.timer 3522c2b8, verify-stopped 3d6e1666, .gitattributes b5013ce4),
deploy/systemd/jarvis-platform.service af711170. The full `git diff --name-status` touches none
of them.

New interlock LF sha256 (HEAD blob and working tree agree; no CR): RBC
b868408fa8b584bb1574a1a4dc0c5f04518d5333ff7ba4c526eb3c63ab39a6ff, DC
71bd52c23906c0c32634bcc77a303185a12454d300f329434dd5485fab2082b0, ALERT
9b62f1796be44db21edc293dddc88c30764e9a5950a18da4966b64871c734358, DROPIN
ffa8be8812d171fe30e74a1dac45b98a138d94f72ee3c069b1c96bd78d6649d2. These match the fixer record.
ALERT will change with B1.

## 7. Tests

- Run here (Windows, Python 3.12): T2 + T2L + TM + `test_cp0708_interlock.py`: **206 passed,
  25 skipped**. T2L skips on Windows.
- The T2 W tests are meaningful for the state machine: real record and incident files, real
  `Directory.read`/`publish`, real classification, real marker bytes. They are not tautological.
  They do stub every OS-security primitive (`manager_identity`, `open_marker_dir`, `_flock`,
  `run_bounded`, `check_import_custody`, `reader_identity`, `check_environment_files` in flows),
  which is why B1 escaped. The weak assertion at T2:993
  (`"bytecode" in TRIP_CHILD or "compile(" in ...`) is harmless.
- Hash pins were updated honestly: only `DEATH_CHECK_LF_SHA256` changed (old 538425ce..., the 3dd8b5b
  bytes; new 71bd52c2..., the HEAD bytes). `HELPER_LF_SHA256` and the kernel pins are unchanged and
  pass.
- The PYTHONPATH fix in 07282b1 is correct. The engine root stays first, so modules resolve exactly
  as before and only the caller's path is appended. No assertion changed (diff read line by line).
- Retired protocol-1 tests in `test_cp0708_interlock.py`, covering F2/F3/F4, marker consumption
  and `exit_78`, tested behaviour the ruling removed. Their v2 equivalents exist in T2.
- `test_halt_watcher_wp05.py::test_controller_death_windows_daemon_killed_mid_task`
  (`tests/platform/daemon/`): 3 runs alone gave 2 passed each time (both parametrizations,
  including `[tripped]`). The whole file gave 38 passed, 5 skipped. The whole `tests/platform/daemon`
  directory gave 188 passed, 5 skipped. Verdict: a **flake** under full-suite load (a Windows file
  lock on the test's own `pids.txt`). The test file is untouched by these commits, and the only
  related change (`_halted` sets `_halt_seen`) does not affect file handling. I did not run it at
  3dd8b5b, so I cannot say whether it is pre-existing; the evidence points to environmental load.

## 8. Runbook consistency (Stage 9i / 12 / 13 / 15)

| Item | Consistent? |
|---|---|
| Helper paths `/usr/local/libexec/{jarvis-restart-block-check,jarvis-death-check,jarvis-safety-maintenance}`, alert unit path, drop-in path | Yes |
| Exit codes (RBC 4/0/1; HALT 3) and Stage 9i step 7 expecting 4 under RESTART_BLOCK (argv[0] equals SELF when invoked by full path) | Yes |
| Env names (`JARVIS_CLEAN_EXIT_DIR`) and the reserved/injection set (the Stage 9i regex equals DC `RESERVED`/`INJECTION_*`; the runbook is stricter on syntax) | Yes |
| Command order and `flags=privileged`, `Restart=no`, `OnFailure` instance name | Yes |
| RELEASED bytes `{"record_version":2,"state":"RELEASED","unit":"jarvis-platform.service","invocation_id":null,"boot_id":null}` + LF, root:root 0600 (pinned by T2 `test_released_record_exact_bytes`) | Code and fixer record agree. The runbook gives no bytes, which is correct (no release command), but put them in the review record for the HP procedure (N7) |
| Record-directory entries: Stage 9i requires empty; the helper adds `.lock`/`.handler.lock`; Stage 12 archives every top-level entry | Install and uninstall are consistent; the proof checks are not (**B2**) |
| Stage 12 archive in a separate `/var/lib/jarvis-interlock-archive`, while the helper tolerates an in-directory `archive` directory | Harmless, but the allowance is unused (N6) |
| Stage 12 drain before the writer stops, so a TRIP can reach the writer | Yes |
| Stage 13 test 1 expects the handler's REFUSED_START | Correct intent; fails until B1 is fixed |

## Non-blocking (recommended)

- **N1** On a late flag (DC:1030-1033), use a distinct line such as
  `JARVIS-INTERLOCK-LATE-FLAG flag=...`, or have the kit attribute refusal lines by
  `_CMDLINE`/`_PID`. The exact refusal lines currently do not uniquely identify RBC or the unit's
  HALT command.
- **N2** Document that, without `EXIT_*` metadata, a pre-main refusal is evidenced by "record never
  admitted + flag present now". An RBC check error while RESTART_BLOCK is present is therefore
  journalled as REFUSED_START.
- **N3** State in README "Limits" that runtime `LD_*` refusal is detection, not prevention, and
  that Stage 9i's effective-environment check is the barrier. Consider a runtime scan of
  `jarvis-platform.service.d/*.conf` for `Environment=`/`EnvironmentFile=`/`PassEnvironment=`.
- **N4** `/etc/jarvis/alert-transport` runs as root inside the alert unit. Acceptable only until
  Stage 15, which needs separate confinement (ruling C4).
- **N5** Every incident uses the same alert instance name. A callback arriving while an earlier
  handler runs merges into the running job. Its incident stays `handler=None`, and `--status`
  shows it as unhandled. Add "run `--status` and `--replay` after any interlock event" to the
  runbook.
- **N6** Remove the unused `archive` allowance (DC:58, 494) or document it.
- **N7** Record the RELEASED canonical bytes in the review record.
- **N8** Stage 12 asserts HALT and then stops the platform. Per Q-6, a daemon that observed the
  HALT exits 1, which gives an incident and one writer TRIP on every Stage 12. That is expected;
  say so in RB Stage 12 so operators archive it rather than treat it as a fault.
- **N9** The test-budget formula (T2:1037) uses `LOCK_TIMEOUT*2`, but `handler_lock` waits up to
  `TRIP_TIMEOUT`. 240 s still covers the worst case, roughly 30+30+60+60 plus lock waits.
- **N10** The fixer record's journal vocabulary omits `-PERSIST`, `-RESTORE`, `-HANDLER`,
  `-LEG-EXHAUSTED` and `-STATUS*`. List them in the kit.
- **N11** RBC should also require real UID 0 (`os.getuid()`).
- **N12** Confirm on Linux that the TRIP child's fd census returns no false `DESCRIPTORS`.

Path: D:\jarvis-work\b6r1\REVIEW-interlock-code.md. VERDICT: **PASS-WITH-FIXES**. BLOCKING: B1
(alert-unit sandbox versus B6 anchor; needs a Council amendment of C4, then a unit, test and hash
change) and B2 (lock-file inventory versus the V9-3 and Stage 13 "unchanged record" gates; text
fix). Acceptance precondition: run T2L and LR on Linux.

---

## r2 re-review (COUNCIL-b6r1-interlock-v2-r2; code 1573d9c, runbook 3aef123), 2026-12-12

Scope: `git diff 07282b1..1573d9c` (code, tests, README) and 3aef123 (runbook, for consistency),
checked against every r2 condition. Read-only. HEAD is 1573d9c and the worktree is clean.
Line references are at 1573d9c.

### r2 VERDICT: PASS-WITH-FIXES

The code side is now acceptable for the Linux gates and for formal proof preparation. B1 and B2
are closed. One runbook text fix is required before Stage 13/15 use (R2-F1). It does not block
A27i, which uses the kit.

**R2-F1 (required, runbook text only): Stage 13 test 1 does not wait for the failure handler.**
The block runs `systemctl start`, captures evidence, then runs `systemctl stop`, the "after"
inventory snapshot and `reset-failed`. It never waits for `jarvis-halt-alert@jarvis-platform.service.service`
to finish. The handler's correct `REFUSED_START` now depends on its own `systemctl show` still
returning the failed invocation's `InvocationID` and `ExecStartPreEx` statuses.

`reset-failed` (or GC after it) can make the unit inactive and unloaded before the handler queries
it. The handler would then see an empty or mismatched InvocationID and all `pid=0` commands. That
gives InsufficientEvidence, which opens an `UNCORRELATED_CALLBACK` incident and asserts flags
(already present). It also makes a **real writer TRIP**. This fails closed, but it would fail test 1
and force an HP recovery at Stage 15.

The handler requirements (REFUSED_START, no incident, no STATE-WRITER-TRIP) are prose only and
are not checked by the block.

*Exact fix:* in the `il=yes` path, immediately after `systemctl start` and before `systemctl stop`:
1. Read `inv=$(systemctl show -p InvocationID --value jarvis-platform.service)`.
2. Poll with a bound of 300 s at 1 s intervals until both of these hold:
   - `journalctl -u jarvis-halt-alert@jarvis-platform.service.service --after-cursor="$cursor" -o cat`
     contains exactly one `JARVIS-INTERLOCK-TERMINAL mode=alert unit=jarvis-platform.service invocation=$inv class=REFUSED_START rc=0` line.
   - The instance's `ActiveState` is `inactive` or `failed`.

   FAIL if the bound expires.
3. Also FAIL on any `JARVIS-INTERLOCK-INCIDENT` after the cursor, or any new `STATE-WRITER-TRIP`
   line in `jarvis-state-writer.service`'s journal.
4. Only then run stop, snapshot, compare and `reset-failed`.

`tests/test_cp0708_interlock_v2_integration.py` already does this wait. The V9-3 kit must too
(ruling r1 C6: "unique handler terminal record").

### Conditions

| r2 condition | Met? | Evidence | Note |
|---|---|---|---|
| C1 alert `[Service]` exactly as ruled; no ProtectSystem or ReadWritePaths | **Yes** | `jarvis-halt-alert@.service` `[Service]` is byte-for-byte the ruled list, in the same order (verified by diff and by reading it). T2 `test_alert_unit_confinement_and_no_writer_dependency` asserts the exact directive list and rejects mount-boundary settings. Runbook Stage 9i quotes the section and checks the effective properties (`ProtectSystem=no`, an empty value for every path/mount property, no drop-ins, no writer in Wants/Requires/Requisite/BindsTo/Upholds) | The remaining settings create mounts only at `/tmp`, `/var/tmp`, `/dev`, `/home`, `/root`, `/run/user`, `/proc/sys...` and `/sys/fs/cgroup`. None of these is a component of the walked paths (`/etc/jarvis`, `/var/lib/jarvis-interlock`, `/var/lib`, `/srv/jarvis/app/core`). B1 is closed statically; TI confirms it live |
| C1 Linux-root integration (systemd-run with exact properties; `--status` against the census; flag and record pins with mount IDs; real TRIP child credentials, fds, NoNewPrivs, writer peer and correlation; the literal OnFailure instance) | **Yes, with one documented deferral** | New file `tests/test_cp0708_interlock_v2_integration.py` | See "Integration test" below |
| C2 lazy locks kept; inventory definition | **Yes** | Code unchanged. Runbook Stage 9i quotes the C2 text and adds `inventory.py`. In that tool, lock rules apply: absent → root:root 0600, nlink 1, same dev, no ACL; present → identity and custody kept. Other entries are compared by no-follow identity, custody and SHA-256. Parent size and timestamps are excluded. Any error exits 2. Stage 13 uses it | Minor: the tool checks "on the record mount" by `st_dev` equality, not mnt_id. Acceptable for an operator tool; the kit should use mnt_id |
| C3 ruled `[Unit]` and stop-ordering text | **Yes** | Drop-in `[Unit]` matches exactly; comment replaced. T2 `test_dropin_stop_ordering_section_is_the_ruled_text`. Runbook Stage 9i/12 quote the text; Stage 12 now stops one unit per blocking call | Probe 5a/5b re-stimulus is kit scope |
| C4 Kit B-1 / C6 A27i-6c / C5 F-3 | Kit and contract scope | Production helper has no proof mode or environment switch (no `JARVIS_INTERLOCK_*` read in DC). F-3 order unchanged in code, as the ruling confirms | - |
| C7 restart-block check requires real and effective UID 0 before flag inspection; logs and exits 1 | **Yes** | RBC:65-67. Checked before the injection check and before `load_binding_module`/`verified_flag`. The message logs uid and euid. T2 `test_i2_t1_*` covers the uid/euid combinations with RESTART_BLOCK present (exit 1, no refusal line) | - |
| C7 admission wording; exact refusal lines exclusive to their precommands | **Yes** | `refused_by_flag` emits `JARVIS-INTERLOCK-ADMISSION-FLAG phase=<initial\|final> unit= invocation= flag=`. `REFUSAL_LINES` was removed from DC, so DC no longer emits `JARVIS-HALT-REFUSAL` or `JARVIS-RESTART-BLOCK-REFUSAL` | Closes my N1 |
| C7 REFUSED_START needs positive attribution to the refusing precommand plus the matching flag; check errors are distinct; a flag plus missing metadata is not enough | **Yes** | `precommand_evidence`, `classify_precommands` and `refusal_evidence` (DC:652-733) | See "Parser" below. Closes my N2 |
| C7 shared instance; never replay a confirmed TRIP; reconcile INDETERMINATE | **Yes** | TRIP leg gains `INDETERMINATE`. `run_handler_legs` never retries ATTEMPTING or INDETERMINATE (journals `JARVIS-INTERLOCK-TRIP-INDETERMINATE`), never retries CONFIRMED, and retries UNCONFIRMED within MAX_LEG_ATTEMPTS. Runbook quotes the "After an incident" text. T2 `test_replay_never_repeats_a_confirmed_or_ambiguous_trip[*]`, `test_overlapping_failures_keep_distinct_incidents` | No command records a reconciliation, so an INDETERMINATE incident stays unresolved until an HP recovery archives it. That matches the ruling ("ambiguous commit remains unresolved") |
| C7 Stage 12 Q-6 text; `IN_STAGE12=no` text; top-level archive | **Yes** | Runbook 3aef123: exact texts. Archive `find` is now `-mindepth 1 -maxdepth 1`, so it never descends into a refused directory claim | Closes my N8 |
| C8 Linux gates | Pending, not run here | T2L still has exactly 3 `test_lr_` tests. TI is in a separate file, so `-k test_lr_` is unaffected | The precondition stands |

### Parser (REFUSED_START attribution via `systemctl show`)

- **Robustness.** I compiled DC's `EXEC_STATUS` from the committed blob and ran it against the real
  systemd 255 lines in `pt\iltest\live-out.tar`. All three real `ExecStartPreEx` lines match:
  - the `/bin/sh` HALT line, whose argv contains `;`, `"` and `>&2`;
  - both `flags=privileged` lines;
  - every line in the `pid=0 ; code=(null) ; status=0/0` form.

  Synthetic run forms also match, such as `pid=1234 ; code=exited ; status=3/NOTIMPLEMENTED` and
  `code=killed ; status=9/KILL`. Bare `status=4` matches as well. A multi-flag form (`flags=privileged ignore-failure`) does not
  match. That mismatch becomes a count mismatch, then InsufficientEvidence, i.e. fail-closed.
- **"Did not run" handling.** `ran = pid > 0 and code != "(null)"`, so a `pid=0 ; code=(null) ;
  status=0/0` command is correctly treated as not run.
- **Exact-shape checks.** `output.count("ExecStartPreEx=") == matches`, and the exact `(path, flags)`
  list must equal `PRECOMMANDS`: `/bin/sh` unprivileged, RBC privileged, DC privileged. Stage 9i
  pins the same order.
- **Invocation binding.** There must be exactly one `InvocationID=` line, equal to this invocation.
  That is the post-stop's own manager identity, or the alert's `MONITOR_INVOCATION_ID`.
- **Fail-closed.** Every one of these leads to "no refusal" and therefore to an incident, never to
  a benign result:
  - timeout (15 s), oversize (64 KiB), nonzero exit, non-ASCII output;
  - wrong or missing InvocationID, wrong command list;
  - any exception;
  - an unverifiable or absent matching flag;
  - main-exit metadata that disagrees with the attributed status.

  Benign results are only these three: HALT line exit 3 with RBC and admission not run; HALT exit 0
  with RBC exit 4 and admission not run; or admission exit 3/4. Each also requires the matching flag
  verified present now. A precommand check error gets its own class: `PRECOMMAND_FAILURE`,
  `PRECOMMAND_CHECK_ERROR` or `ADMISSION_REFUSED`.
- **Process custody.** `/usr/bin/systemctl` is absolute, the environment is `PATH` only, there is no
  pager (stdout is not a tty), and output is bounded.
- **Lock-hold risk.** Post-stop runs the query while holding the record lock. The alert starts only
  after post-stop has finished, so there is no contention.
- **Residual false-positive (fail-closed) risks, to confirm on the VM:**
  - (a) A `daemon-reload` or re-exec between the failure and the handler's query. I could not
    confirm that systemd 255 serializes per-command `ExecStartPre` statuses. If it does not,
    every command reads `pid=0` and the result is a spurious incident plus TRIP.
  - (b) R2-F1.

### InvocationID while the alert handler runs for a failed unit

For a **failed** service, systemd keeps the unit loaded and keeps its invocation ID and per-command
exec statuses until the next start. The default `CollectMode=inactive` never collects a failed unit,
and the ID is replaced only when the next start acquires a new one. So the alert can read it while
the platform stays `failed`. That differs from the earlier kit observation about a finished
**oneshot**, which becomes **inactive** and can be garbage-collected and reloaded without runtime
state.

The value can be lost once the unit leaves `failed` (`reset-failed`, then possible GC) or is started
again. That is R2-F1. Every loss is fail-closed.

**UNVERIFIED on a host.** TI `test_integration_literal_onfailure_instance_journal_only_refusal`
directly proves it: it reads InvocationID after the failed start, then requires the handler's
`TERMINAL ... invocation=<same> class=REFUSED_START rc=0`. That test must pass before formal proof.

### TRIP UNCONFIRMED vs INDETERMINATE

The TRIP child sets `delivered`:
- `NO` until the reader is built, and again for `TripPersistenceError` with a FAILED sink at stage
  `binding` or `writer`. In `safety_reader.trip`, that is a local binding failure, an unavailable
  client, or `StateWriterRefused`/`StateWriterUnavailable`, which `safety_reader` documents as
  "refused with no effect, or never delivered" (REVIEW-C1 F-8).
- `UNKNOWN` immediately before `reader.trip()`.
- `YES` only on a confirmed return.

The parent returns:
- CONFIRMED only with `delivered=YES`, rc 0, `TRIPPED`, the exact credentials and `fds == []`;
- UNCONFIRMED only for a valid result with `delivered=NO`;
- INDETERMINATE for everything else: timeout, oversize, invalid output, a crash after `UNKNOWN`,
  an UNCERTAIN sink, or an unconfirmed status.

This split is conservative and correct. A credential mismatch with `delivered=NO` is UNCONFIRMED.
That is correct, because no request was sent.

`nonewprivs` is reported, not enforced, by the parser. TI asserts `nonewprivs=1`, which matches the
ruling's "record" wording. Replay rules are as in the C7 row above.

### Integration test (`tests/test_cp0708_interlock_v2_integration.py`) and its gating

- **Gating.** Module-level skip unless Linux, euid 0 and `JARVIS_INTERLOCK_INTEGRATION=1`. The TRIP
  and START rows each need their own opt-in. The fixture expectations (`..._EXPECT_STATUS_RC`,
  `_INCIDENTS`, `_FLAGS`) come from the environment, and a missing variable is a KeyError (an
  error, not a silent pass). On Windows and non-root Linux, all rows skip.
- **Separate file.** Keeping it out of `_linux.py` preserves Condition 8's `-k test_lr_` selection
  of exactly three tests. Correct.
- **Content.**
  - Installed LF hashes equal the source, and the effective alert properties are checked.
  - `--status` runs under a transient unit with the exact `[Service]` properties (all except
    `ExecStart`), judged against the census and rc, with no CHECK-ERROR allowed.
  - Anchor, record and `/var/lib` pins run in the sandbox, and their mount IDs are printed.
  - The real TRIP child runs from the sandbox. It must be CONFIRMED with `groups=[]`, `fds=[]`,
    `nonewprivs=1`, `delivered=YES` and zero caps, and the writer journal must contain exactly one
    `STATE-WRITER-TRIP` with the child's `peer_pid` and `correlation_id`.
  - The literal OnFailure instance, started under HALT, must produce exactly one `JARVIS-HALT-REFUSAL`,
    a post-stop REFUSED-START attributed to `unit-halt-line status=3` for the same invocation, and
    exactly one alert TERMINAL `REFUSED_START rc=0`. There must be no incident, and record entries
    other than the locks must be unchanged.
- **Gaps (documented, acceptable):**
  - (i) The ruled "correlated incident whose TRIP reaches the real writer through the literal
    OnFailure instance" needs an admitted run. With both flags held, that requires the Condition 4
    admission fixture, so it is deferred to kit D-IL-ARMED/A27i-5..8. It must be tracked there and
    not dropped.
  - (ii) TI's own inventory check compares names only. The full C2 comparison is the runbook tool's
    and the kit's job.
  - (iii) The TRIP probe loads the helper by `runpy` with a non-main name, which skips DC's
    `protect(SELF)` custody check. It is test-only; the installed-bytes test covers custody of the bytes.

### Protected files and pins (verified by the reviewer at 1573d9c)

- **Unchanged against both 3dd8b5b and 07282b1** (same git blobs):
  - jarvis-safety-enroll 616fd53b, LF sha256 1e9bc3c1...97b1
  - jarvis-safety-maintenance f2cf6249, LF sha256 c44a39ce...4552
  - core/safety.py 167f6771, safety_binding.py 62014b6f
  - state_writer.py af7798dc, state_protocol.py 6a4e6dba, state_client.py 7e11ff11, safety_reader.py d2b38bd9
  - deploy/apparmor/jarvis-state 2b619c37
  - deploy/state/*: b5013ce4, b50c2c00, f1bec330, 3522c2b8, e41bb101, a298a69e, 3d6e1666
  - deploy/systemd/jarvis-platform.service af711170
- **Files changed in 07282b1..1573d9c:** only the drop-in, README, death-check, alert unit,
  restart-block-check, the enroll test pin, T2, the new TI, and the runbook.
- **Interlock LF sha256** of the committed blobs (no CR) **match RESULT r2 exactly**:
  - RBC 0f81cfce98b24f10d9c6fb209b1b28cde362b169b3e829b07c4a7f0f0943c711
  - DC f2a3429ab789b4c1760d964737a44a50729678792c84f2c255ab0abf50ac4fed
  - ALERT df03f6b1fc25a91185dfab1aec32086109464417a83d0e5a64f9e14ced734782
  - DROPIN 067519508dcc6e1aab20843c8b1108f268235255981da5ab2934de3d2c545066
- **Enroll test pin.** `DEATH_CHECK_LF_SHA256` was updated to f2a3429a...4fed, the only pin change.
  HELPER and KERNEL pins are unchanged.

### Tests run (Windows, at 1573d9c)

T2 + T2L + TI + TM + `test_cp0708_interlock.py` + `test_cp0708_enroll.py`: **440 passed, 31 skipped**.
T2L and TI skip on Windows.

### Status of r1 items

- **Closed:** B1 (alert sandbox), B2 (lazy-lock inventory), N1 (refusal wording), N2 (positive
  attribution), N5 (overlap), N8 (Stage 12 Q-6 text), N10 (vocabulary, now listed in RESULT r2),
  N11 (real UID).
- **Still open, non-blocking:**
  - N3: runtime `LD_*` check is detection only.
  - N4: transport runs as root until Stage 15. The r2 dissent also notes broader root filesystem
    access for the alert unit.
  - N6: unused `archive` allowance.
  - N7: RELEASED bytes go into the review record.
  - N12: TRIP child fd census on Linux. TI's `fds=[]` assertion now covers this.
- **Precondition:** the Linux and root gates of C8, plus TI on the diagnostic clone, must pass
  before formal Clone A.

Path: D:\jarvis-work\b6r1\REVIEW-interlock-code.md. **r2 VERDICT: PASS-WITH-FIXES.** Code PASS.
One required runbook text fix is R2-F1: Stage 13 test 1 must wait for the alert handler's correlated
terminal record before stop and `reset-failed`. It does not block A27i. Before formal proof:
C8 Linux and LR gates plus TI on the diagnostic clone, including the failed-unit InvocationID
attribution row.
