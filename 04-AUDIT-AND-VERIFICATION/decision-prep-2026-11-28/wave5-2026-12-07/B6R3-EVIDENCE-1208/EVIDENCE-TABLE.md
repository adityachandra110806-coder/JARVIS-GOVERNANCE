# B6 r3 manual checklist - EVIDENCE TABLE

Checklist: W-b6-manual-checklist-1208-r3\CHECKLIST.md sha256 4b9e74f2cf7d1d8c43ff0e107ee1cb161bc098227f6eea43f1b2a7486d6cfa4a (Council: RUNNABLE). Operator: Claude (owner away-mode authorization 2026-12-08).

Run header: VM hostname: cleanbase (VM jarvis-b6r3; hostname inherited from the base, unchanged) | hypervisor and version: VirtualBox 7.2.22r175245 | fresh install or linked clone (base snapshot description checked): linked clone of base VM jarvis-cleanbase, snapshot clean-base (description checked: clean Ubuntu 24.04.5, never runs JARVIS; disk chain 1e46958c -> 6ff05b96 (pre-b6-manual) -> 7db5d00e jarvis-cleanbase.vdi) | uname -r: 6.8.0-155-generic | systemctl --version: systemd 255 (255.4-1ubuntu8.18) |
python3 -VV: Python 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] | SQLite version: 3.45.1 | commit 80c9f5cffd5081e3c153b892594c08546220d861 confirmed: [x] |
driver SHA-256 confirmed: [x] (78ac06ff8718e25f79e3660ca02699608673f117c13be91b0947c796a65a8cf4) | session.log SHA-256: 1b305c52f29e2adaee35adc6e0bd16d95526597641f08bab50a13ec12c30052c | archive SHA-256: 66c963b42046e91bfdc1506ef1095b10213ad1d74a2007c4816f5310f67f726c (VM = host; 241 members, archive members OK) | start/end time: 2026-12-08T12:34:30Z / 12:44:33Z (poweroff) | operator typos re-run (IDs): none

STOP rules: none fired. No UNIT ALLOWLIST FAILED. NS/MI/FB variants each verified, then removed with plain UNIT OK. Every HALT removal was followed by R reset halt with halt_equals_orig true. 5.1 r3 mount-policy awk printed exactly the 13 expected lines.
Deviations (logged): transport adaptation (blocks delivered as files, run with bash -v, output tee -a session.log; no sudo -i/script -f, 3.1 adapted to umask+mkdir; BASH_ENV=env.sh after 3.5; <REPO_URL> substituted; 9.3 `exit` line dropped). The host archive-member check used the last field of Windows tar -tzvf instead of awk $6. Usage-limit pause after 1.1 (VM untouched; resume check at 12:32Z). P3-SD-CLEAN-*/NS: the props InvocationID is blank once the unit is inactive, so the InvocationID match used the fixture journal's invocation= value (same as r1).

| ID | Command | Exit code | Key output | PASS/FAIL |
|---|---|---|---|---|
| S0-DAEMON-DISABLED | 4.4 | 0 | is-enabled=[disabled] is-active=[inactive]; / /usr /usr/local uid 0 755; HALT regular empty root:root 644 | PASS |
| S1-COMMIT | 4.5 | 0 | 80c9f5cf...; 10 OK | PASS |
| S1-LF | 4.5 | 0 | all LF | PASS |
| S2-ARTIFACTS | 4.7 | 0 | 15 OK, no DIFFER | PASS |
| S2-UNIT | 4.8 | 0 | UNIT OK; cat/show match | PASS |
| S2-ENROLLED | 4.10 | 0 | creds [[999,999,999],[988,988,988],[]]; db [1,ACTIVE,ARMED]; witness epoch 1 ARMED | PASS |
| P1-POS-PIN | 5.2 | 0 | raised false, detail "28" | PASS |
| P1-POS-OPEN | 5.2 | 0 | raised false, [2050,1312247] | PASS |
| P1-POS-DBOPEN | 5.2 | 0 | raised false | PASS |
| P1-POS-DAEMON | 5.2 | 0 | raised false | PASS |
| P1-POS-SQLFD | 5.2 | 0 | raised false, detail 1 | PASS |
| P1-MOUNTID | 5.2 | 0 | ["28","28","326"] | PASS |
| P1-R-UID | 5.2 | 0 | BindingError unexpected owner, mode or alias: baduid.w | PASS |
| P1-R-GID | 5.2 | 0 | BindingError unexpected owner, mode or alias: badgid.w | PASS |
| P1-R-MODE | 5.2 | 0 | BindingError ... badmode.w | PASS |
| P1-R-ACL-WIDE | 5.2 | 0 | BindingError ... aclwide.w | PASS |
| P1-R-ACL-NARROW | 5.2 | 0 | BindingError POSIX ACL present: /srv/b6p1/store/aclnarrow.w | PASS |
| P1-R-SYMLINK | 5.2 | 0 | BindingError ... link.w | PASS |
| P1-R-HARDLINK | 5.2 | 0 | BindingError ... hl1.w | PASS |
| P1-R-FILEMOUNT | 5.2 | 0 | BindingError unexpected file mount: mnt.w | PASS |
| P1-R-DIR-UID | 5.2 | 0 | BindingError unexpected directory owner or mount: d-baduid | PASS |
| P1-R-DIR-GID | 5.2 | 0 | PermissionError [Errno 13] | PASS |
| P1-R-DIR-GID-POLICY | 5.2 | 0 | creds uid 0; BindingError expected root-owned sticky safety store | PASS |
| P1-R-DIR-MODE | 5.2 | 0 | BindingError expected root-owned sticky safety store: d-badmode | PASS |
| P1-R-DIR-ACL | 5.2 | 0 | BindingError POSIX ACL present: /srv/b6p1/d-acl | PASS |
| P1-R-DIR-WANC | 5.2 | 0 | BindingError unverified or replaceable directory: /srv/b6p1/d-wanc | PASS |
| P1-R-DIR-SYMLINK | 5.2 | 0 | NotADirectoryError errno 20 | PASS |
| P1-R-DIR-MOUNT | 5.2 | 0 | BindingError unexpected directory owner or mount: d-bind | PASS |
| P1-R-REPLACED | 5.3 | 0 | BindingError directory replaced: /srv/b6p1/repl; COORDINATOR DONE (1); inodes differ | PASS |
| P1-R-DAEMON-UID | 5.2 | 0 | BindingError runtime UID or primary GID differs from the manifest | PASS |
| P1-R-DAEMON-GID | 5.2 | 0 | same | PASS |
| P1-R-DAEMON-CAPS | 5.2 | 0 | creds uid 0; BindingError daemon has Linux capabilities | PASS |
| P1-R-SQLFD-STALE | 5.2 | 0 | BindingError no newly observed matching SQLite file descriptor | PASS |
| P1-R-SQLFD-MOUNT | 5.2 | 0 | same | PASS |
| P1-MP-POS-SELF | 5.2 | 0 | raised false, ["336","28"] (M != A, A = P1-MOUNTID A) | PASS |
| P1-MP-POS-NESTED | 5.2 | 0 | raised false, ["356","28"] | PASS |
| P1-MP-R-DIFFDIR | 5.2 | 0 | rejected mount at /srv/b6p1/m-diff: not an identity self-bind | PASS |
| P1-MP-R-SUBDIR | 5.2 | 0 | rejected mount at /srv/b6p1/m-sub: not an identity self-bind | PASS |
| P1-MP-R-PARENT | 5.2 | 0 | rejected mount at /srv/b6p1/m-par/child: not an identity self-bind | PASS |
| P1-MP-R-TMPFS | 5.2 | 0 | rejected mount at /srv/b6p1/m-tmpfs: different device from / | PASS |
| P1-MP-R-OVERLAY | 5.2 | 0 | rejected mount at /srv/b6p1/m-ovl: different device from / | PASS |
| P1-MP-R-STACKED | 5.2 | 0 | rejected mount at /srv/b6p1/m-stack: not an identity self-bind | PASS |
| P1-MP-R-IDMAP | 5.2 | 0 | rejected mount at /srv/b6p1/m-idmap: idmapped mount | PASS |
| P1-MP-R-NESTED-FOREIGN | 5.2 | 0 | rejected mount at /srv/b6p1/m-nf/store: not an identity self-bind | PASS |
| P1-MP-R-MI-MALFORMED | 5.2 | 0 | BindingError malformed mount table line | PASS |
| P1-MP-R-MI-UNREADABLE | 5.2 | 0 | BindingError cannot read mount table | PASS |
| P2-STATUS-BASE | 6.1 | - | halted true, sources ["halt_file"] | PASS |
| P2-WAL-SIDECARS | 6.2 | - | wal; during {-wal [999,988,0o660], -shm [999,988,0o660]} | PASS |
| P2-WAL-STATUS | 6.2 | - | during = after exact; halted true; ["halt_file"] | PASS |
| P2-FD-READ | 6.2 | - | pid 7064 db [3] wal [5] shm [7]; all_three_opened true | PASS |
| P2-SUB-SWAP-READ | 6.3 | - | used; orig 1312243 now 1312291; ino_at_connect 1312291; restore 1312243 | PASS |
| P2-SUB-STATUS-REFUSED | 6.3 | - | halted true; [fail_closed, halt_file]; safety DB unavailable: no newly observed matching SQLite file descriptor | PASS |
| P2-SUB-SWAP-TRIP | 6.4 | - | receipt OK during trip | PASS |
| P2-SUB-TRIP-UNCONFIRMED | 6.4 | - | raised true; HALT_PERSIST_DEGRADED; database FAILED/open/BindingError; witness CONFIRMED | PASS |
| P2-SUB-REPL-UNCHANGED | 6.4 | - | receipt OK; b6repl 1e519f22...abc6 before = after | PASS |
| P2-SUB-ORIG-ARMED | 6.4 | - | db [1,ACTIVE,ARMED] | PASS |
| P2-TRIP-CONFIRMED | 6.5 | - | raised false; TRIPPED; both CONFIRMED | PASS |
| P2-FD-TRIP | 6.5 | - | all_three_opened true (db [3,3], wal [5], shm [6]) | PASS |
| P2-STATUS-AFTER-TRIP | 6.5 | - | sources [database, witness, halt_file] | PASS |
| P3-RB-ABSENT | 7.1 | 0 | rc=0 | PASS |
| P3-RB-PRESENT | 7.1 | 1 | rc=1; receipt root:root 644 | PASS |
| P3-RB-BADMODE | 7.1 | 1 | rc=1; restart-block check refused: BindingError: unexpected owner, mode or alias: /etc/jarvis/RESTART_BLOCK | PASS |
| P3-RB-UNPROTECTED | 7.1 | 1 / 0 | -0775 rc=1; -0755 rc=0; final root:root 755 | PASS |
| P3-DC-RELEASED | 7.2 | 0 | rc=0; record {A,BOOT}; [0,0,0o600]; dir [0,0,0o700] | PASS |
| P3-DC-MARKER | 7.2 | 0 | rc=0; marker_stat null; record {B,BOOT} | PASS |
| P3-DC-NOMARKER | 7.2 | 1 | rc=1; reason unknown trip state (FileNotFoundError: [Errno 2] No such file or directory: 'jarvis-clean-exit'); record still B | PASS |
| P3-DC-STALE | 7.2 | 1 | rc=1; unknown trip state (BindingError: stale or invalid clean exit marker); marker_stat [999,988,0o640] | PASS |
| P3-DC-REUSED | 7.2 | 1 | rc=1; unknown trip state (BindingError: invalid or reused previous invocation) | PASS |
| P3-SD-HALTREFUSE | 7.3 | START_RC=1 | UNIT OK; START_RC=1; fixture 0; JARVIS-HALT-REFUSAL 3 | PASS |
| P3-SD-EXIT78 | 7.4 | START_RC=0 | ExecMainStatus=78; NRestarts=0; failed; fixture 1; Scheduled restart 0; marker_stat null | PASS |
| P3-MARKER-RECORD | 7.4 | - | record.invocation_id aaa542468bd948638e08df484805f3f3 = InvocationID; [0,0,0o600]; dir [0,0,0o700] | PASS |
| P3-SD-EXIT1 | 7.4 | START_RC=0 | predicate_ok true: 1 launch I1 2b09e91a...; exit status 1; scheduled restart idx [7,14,21]; ExecStartPre refusals I2 4810b585... status 3; journal order confirmed | PASS |
| P3-SD-CLEAN-1 | 7.5 | START_RC=0 | runbook sandbox; START_RC=0; Result=success; ExecMainStatus=0; marker [999,988,0o640] + record both 09a9a34e... = fixture journal invocation (props InvocationID blank after inactive) | PASS |
| P3-SD-CLEAN-2 | 7.5 | START_RC=0 | ExecMainStatus=0; new invocation 83f01621...; record+marker name it; fixture count 2 | PASS |
| P3-SD-CLEAN-NS-1 | 7.5 | START_RC=0 | NS variant verified; success; marker+record b6ec7fae... | PASS |
| P3-SD-CLEAN-NS-2 | 7.5 | START_RC=0 | new 9ba004d6...; fixture count 2; NS removed -> plain UNIT OK | PASS |
| P3-SD-MOUNTINFO | 7.6 | START_RC=0 | MI variant verified; START_RC=0; Result=success; predicate_ok true; root.root "/"; identity_self_bind true for data/safety/interlock (ids 363/364/366, device 8:2); MI removed -> plain UNIT OK | PASS |
| P3-SD-DAEMON-TRIP | 7.7 | START_RC=0 | predicate_ok true: 1 launch mode=trip uid=999 gid=988, I1 8ef3f3af...; main_exits_I1 [[exited,137]]; readstate db [1,ACTIVE,TRIPPED], witness TRIPPED | PASS |
| P3-SD-FOREIGN-BIND | 7.8 | START_RC=1 | FB variant verified; START_RC=1; fixture 0; reason count 1 (rejected mount at /srv/jarvis/data: not an identity self-bind); record "RELEASED"; halt_stat [0,0,0o644]; FB removed -> plain UNIT OK | PASS |
| P4-HALT-PRESENT | 8.1 | 1 | trace_ok; rc 1; reason unknown trip state (FileNotFoundError ... 'jarvis-clean-exit'); HALT/HALT_CONFIRMED/CONFIRMED; unconfirmed []; opened_witness false, opened_db false | PASS |
| P4-HALT-ABSENT | 8.1 | 1 | trace_ok; rc 1; refusal HALT; halt_stat [0,0,0o644]; halt_has_invocation true; unconfirmed [] | PASS |
| P4-F2 | 8.1 | 1 | trace_ok; rc 1; [HALT, F1]; refusal F2; HALT_NOT_ASSERTED; witness TRIPPED; opened_db false | PASS |
| P4-F3 | 8.1 | 1 | trace_ok; rc 1; [HALT, F1]; refusal F3; setuid_jarvis true; readstate db [1,ACTIVE,TRIPPED] | PASS |
| P4-F4 | 8.1 | 1 | trace_ok; rc 1; [HALT, F1]; refusal F4; witness_stat null; quarantine_stat [999,988,0o640] | PASS |
| P4-ORDER | 8.1 | 1 | [530, 571, 608, 643] | PASS |
| P4-F4-NOSYNC | 8.1 | 1 | one INJECTED fsync(4</srv/jarvis/safety>) = -1 EIO; [HALT, F1, F4 unconfirmed: OSError: [Errno 5] Input/output error]; NO_REFUSAL_CONFIRMED; HALT_NOT_ASSERTED; rc 1 | PASS |
| FINAL-HALT | 9.1 | 0 | SAME-BYTES; /etc/jarvis/HALT root:root 644 regular empty file | PASS |
| FINAL-DAEMON | 9.1 | 0 | is-enabled=[disabled] is-active=[inactive] | PASS |
| FINAL-MOUNTS | 9.1 | 0 | root_mount_rows=1; no LEFTOVER | PASS |
| NT-B0B3 | - | - | - | NOT_TESTED |
| NT-OFFHOST | - | - | - | NOT_TESTED |
| NT-RELEASE | - | - | - | NOT_TESTED |
| NT-G5 | - | - | - | NOT_TESTED |
| NT-B4 | - | - | - | NOT_TESTED |
| NT-MIGRATION | - | - | - | NOT_TESTED |

Totals: PASS 89 / 89, FAIL 0, NOT EXECUTED 0, NOT_TESTED 6. Run verdict: PASS (89/89).
