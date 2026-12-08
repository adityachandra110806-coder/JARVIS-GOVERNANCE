# B6 r3 manual checklist run - PROGRESS
Checklist: ...\W-b6-manual-checklist-1208-r3\CHECKLIST.md sha256 4b9e74f2cf7d1d8c43ff0e107ee1cb161bc098227f6eea43f1b2a7486d6cfa4a VERIFIED (host). Diff vs r2: only the 5.1 mount block (3 x mount --make-private) + version line + section 14. Appendix A driver pre-check on host 78ac06ff...cf4 (matches). P1 table row commands identical to r2.
VM: jarvis-b6r3 (linked clone of jarvis-cleanbase snapshot clean-base). Operator: Claude (owner away-mode authorization 2026-12-08). Helpers host\helpers.ps1, run.sh sha256 97fbb555...20e8 (same as r1/r2).

## Status
- 1.1 PASS: cleanbase snapshot clean-base description "CLEAN BASE - NEVER RUNS JARVIS. Fresh unattended Ubuntu 24.04.5 install ..."; cleanbase poweroff. Disk chain 1e46958c (diff, current) -> 6ff05b96 (diff, pre-b6-manual) -> 7db5d00e (base jarvis-cleanbase.vdi, clean-base). Exactly one snapshot pre-b6-manual. 2 vCPU/2048 MB/25600 MB; nic1 NAT only, forward ssh tcp 127.0.0.1:2222->22; no shared folders; clipboard/DnD disabled; usb/uart/lpt/vrde off; audio none.
- Usage-limit pause after 1.1; resume check 12:32 UTC: VM running, same single snapshot, no /srv/jarvis, no jarvis user, no blocks run.

## Deviations
- TRANSPORT (as r2): blocks as files, run.sh bash -v, tee -a /root/b6m/session.log; 3.1 adapted (no sudo -i/script -f); BASH_ENV=env.sh after 3.5; <REPO_URL> substituted; 9.3 `exit` dropped; host member check uses the last field of Windows tar -tzvf.
- 1.2 PASS (14 paths). 2 PASS (cleanbase/oracle/FRESH; ext4; tmpfs; no FORBIDDEN; no nested mounts; root-field /).
- 3.1 adapted; 3.2 PASS (80c9f5cf..., status 0). 3.2a header: cleanbase | oracle | 6.8.0-155-generic | systemd 255 (255.4-1ubuntu8.18) | Python 3.12.3 | sqlite 3.45.1 | 2026-12-08T12:34:30+00:00. 3.3 PASS (policy drop, BLOCKED; host ssh in background, read from session.log, task stopped). 3.4 PASS. 3.5 JU=999 JG=988. 3.6 driver 78ac06ff...cf4 + parse ok. 3.7 FIFOs OK; sysctl 2/1/1/1.
- 4.1-4.6 as expected; 6 fixture hashes match. 4.8 cat/show byte-identical to r2 capture (which matched every expectation). 4.9 manifest policy same-as-root-or-identity-self-bind; enroll [1,ACTIVE,ARMED]; store db 660 root:jarvis + witness 640 jarvis:jarvis. 5.1 first fixture set + 2 binds match.

## Row results
| ID | Result | Key output |
|---|---|---|
| S0-DAEMON-DISABLED | PASS | is-enabled=[disabled] is-active=[inactive]; / /usr /usr/local uid 0 755; HALT regular empty root:root 644 |
| S1-COMMIT | PASS | 80c9f5cf...; 10 OK |
| S1-LF | PASS | all LF |
| S2-ARTIFACTS | PASS | 15 OK, no DIFFER |
| S2-UNIT | PASS | UNIT OK; cat/show match |
| S2-ENROLLED | PASS | creds [[999,999,999],[988,988,988],[]]; db [1,ACTIVE,ARMED]; witness epoch 1 ARMED |
- 5.1 r3 mount block: all mounts (incl. 3 --make-private) silent; 3 stats root:jarvis 1770; awk printed EXACTLY the 13 expected lines in order (<R>=8:2, tmpfs 0:47, overlay 0:48). 5.3 coordinator DONE (1), old_ino 1312267 new_ino 1312290, both root:jarvis 1770. 5.4: mount check done, no LEFTOVER.
| P1-POS-PIN | PASS | raised false, detail "28" |
| P1-POS-OPEN | PASS | raised false, [2050,1312247] |
| P1-POS-DBOPEN | PASS | raised false |
| P1-POS-DAEMON | PASS | raised false |
| P1-POS-SQLFD | PASS | raised false, detail 1 |
| P1-MOUNTID | PASS | ["28","28","326"] |
| P1-R-UID | PASS | BindingError unexpected owner, mode or alias: baduid.w |
| P1-R-GID | PASS | BindingError unexpected owner, mode or alias: badgid.w |
| P1-R-MODE | PASS | BindingError ... badmode.w |
| P1-R-ACL-WIDE | PASS | BindingError ... aclwide.w |
| P1-R-ACL-NARROW | PASS | BindingError POSIX ACL present: /srv/b6p1/store/aclnarrow.w |
| P1-R-SYMLINK | PASS | BindingError ... link.w |
| P1-R-HARDLINK | PASS | BindingError ... hl1.w |
| P1-R-FILEMOUNT | PASS | BindingError unexpected file mount: mnt.w |
| P1-R-DIR-UID | PASS | BindingError unexpected directory owner or mount: d-baduid |
| P1-R-DIR-GID | PASS | PermissionError [Errno 13] |
| P1-R-DIR-GID-POLICY | PASS | creds uid 0; BindingError expected root-owned sticky safety store |
| P1-R-DIR-MODE | PASS | BindingError expected root-owned sticky safety store: d-badmode |
| P1-R-DIR-ACL | PASS | BindingError POSIX ACL present: /srv/b6p1/d-acl |
| P1-R-DIR-WANC | PASS | BindingError unverified or replaceable directory: /srv/b6p1/d-wanc |
| P1-R-DIR-SYMLINK | PASS | NotADirectoryError errno 20 |
| P1-R-DIR-MOUNT | PASS | BindingError unexpected directory owner or mount: d-bind |
| P1-R-REPLACED | PASS | BindingError directory replaced: /srv/b6p1/repl; COORDINATOR DONE (1); inodes differ |
| P1-R-DAEMON-UID | PASS | BindingError runtime UID or primary GID differs from the manifest |
| P1-R-DAEMON-GID | PASS | same |
| P1-R-DAEMON-CAPS | PASS | creds uid 0; BindingError daemon has Linux capabilities |
| P1-R-SQLFD-STALE | PASS | BindingError no newly observed matching SQLite file descriptor |
| P1-R-SQLFD-MOUNT | PASS | same |
| P1-MP-POS-SELF | PASS | raised false, ["336","28"] (M != A, A = P1-MOUNTID A) |
| P1-MP-POS-NESTED | PASS | raised false, ["356","28"] |
| P1-MP-R-DIFFDIR | PASS | rejected mount at /srv/b6p1/m-diff: not an identity self-bind |
| P1-MP-R-SUBDIR | PASS | rejected mount at /srv/b6p1/m-sub: not an identity self-bind |
| P1-MP-R-PARENT | PASS | rejected mount at /srv/b6p1/m-par/child: not an identity self-bind |
| P1-MP-R-TMPFS | PASS | rejected mount at /srv/b6p1/m-tmpfs: different device from / |
| P1-MP-R-OVERLAY | PASS | rejected mount at /srv/b6p1/m-ovl: different device from / |
| P1-MP-R-STACKED | PASS | rejected mount at /srv/b6p1/m-stack: not an identity self-bind |
| P1-MP-R-IDMAP | PASS | rejected mount at /srv/b6p1/m-idmap: idmapped mount |
| P1-MP-R-NESTED-FOREIGN | PASS | rejected mount at /srv/b6p1/m-nf/store: not an identity self-bind |
| P1-MP-R-MI-MALFORMED | PASS | BindingError malformed mount table line |
| P1-MP-R-MI-UNREADABLE | PASS | BindingError cannot read mount table |
- P2 done: every R reset halt JSON halt [0,0,0o644], halt_equals_orig true, store exactly db+witness (plus informational systemctl "Failed to reset failed state ... not loaded", as r1).
| P2-STATUS-BASE | PASS | halted true, sources ["halt_file"] |
| P2-WAL-SIDECARS | PASS | wal; during {-wal [999,988,0o660], -shm [999,988,0o660]} |
| P2-WAL-STATUS | PASS | during = after exact; halted true; ["halt_file"] |
| P2-FD-READ | PASS | pid 7064 db [3] wal [5] shm [7]; all_three_opened true |
| P2-SUB-SWAP-READ | PASS | used; orig 1312243 now 1312291; ino_at_connect 1312291; restore 1312243 |
| P2-SUB-STATUS-REFUSED | PASS | halted true; [fail_closed, halt_file]; safety DB unavailable: no newly observed matching SQLite file descriptor |
| P2-SUB-SWAP-TRIP | PASS | receipt OK during trip |
| P2-SUB-TRIP-UNCONFIRMED | PASS | raised true; HALT_PERSIST_DEGRADED; database FAILED/open/BindingError; witness CONFIRMED |
| P2-SUB-REPL-UNCHANGED | PASS | receipt OK; b6repl 1e519f22...abc6 before = after |
| P2-SUB-ORIG-ARMED | PASS | db [1,ACTIVE,ARMED] |
| P2-TRIP-CONFIRMED | PASS | raised false; TRIPPED; both CONFIRMED |
| P2-FD-TRIP | PASS | all_three_opened true (db [3,3], wal [5], shm [6]) |
| P2-STATUS-AFTER-TRIP | PASS | sources [database, witness, halt_file] |
| P3-RB-ABSENT | PASS | rc=0 |
| P3-RB-PRESENT | PASS | rc=1; receipt root:root 644 |
| P3-RB-BADMODE | PASS | rc=1; restart-block check refused: BindingError: unexpected owner, mode or alias: /etc/jarvis/RESTART_BLOCK |
| P3-RB-UNPROTECTED | PASS | -0775 rc=1; -0755 rc=0; final root:root 755 |
| P3-DC-RELEASED | PASS | rc=0; record {A,BOOT}; [0,0,0o600]; dir [0,0,0o700] |
| P3-DC-MARKER | PASS | rc=0; marker_stat null; record {B,BOOT} |
| P3-DC-NOMARKER | PASS | rc=1; reason unknown trip state (FileNotFoundError: [Errno 2] No such file or directory: 'jarvis-clean-exit'); record still B |
| P3-DC-STALE | PASS | rc=1; unknown trip state (BindingError: stale or invalid clean exit marker); marker_stat [999,988,0o640] |
| P3-DC-REUSED | PASS | rc=1; unknown trip state (BindingError: invalid or reused previous invocation) |
| P3-SD-HALTREFUSE | PASS | UNIT OK; START_RC=1; fixture 0; JARVIS-HALT-REFUSAL 3 |
| P3-SD-EXIT78 | PASS | ExecMainStatus=78; NRestarts=0; failed; fixture 1; Scheduled restart 0; marker_stat null |
| P3-MARKER-RECORD | PASS | record.invocation_id aaa542468bd948638e08df484805f3f3 = InvocationID; [0,0,0o600]; dir [0,0,0o700] |
| P3-SD-EXIT1 | PASS | predicate_ok true: 1 launch I1 2b09e91a...; exit status 1; scheduled restart idx [7,14,21]; ExecStartPre refusals I2 4810b585... status 3; journal order confirmed |
| P3-SD-CLEAN-1 | PASS | runbook sandbox; START_RC=0; Result=success; ExecMainStatus=0; marker [999,988,0o640] + record both 09a9a34e... = fixture journal invocation (props InvocationID blank after inactive) |
| P3-SD-CLEAN-2 | PASS | ExecMainStatus=0; new invocation 83f01621...; record+marker name it; fixture count 2 |
| P3-SD-CLEAN-NS-1 | PASS | NS variant verified; success; marker+record b6ec7fae... |
| P3-SD-CLEAN-NS-2 | PASS | new 9ba004d6...; fixture count 2; NS removed -> plain UNIT OK |
| P3-SD-MOUNTINFO | PASS | MI variant verified; START_RC=0; Result=success; predicate_ok true; root.root "/"; identity_self_bind true for data/safety/interlock (ids 363/364/366, device 8:2); MI removed -> plain UNIT OK |
| P3-SD-DAEMON-TRIP | PASS | predicate_ok true: 1 launch mode=trip uid=999 gid=988, I1 8ef3f3af...; main_exits_I1 [[exited,137]]; readstate db [1,ACTIVE,TRIPPED], witness TRIPPED |
| P3-SD-FOREIGN-BIND | PASS | FB variant verified; START_RC=1; fixture 0; reason count 1 (rejected mount at /srv/jarvis/data: not an identity self-bind); record "RELEASED"; halt_stat [0,0,0o644]; FB removed -> plain UNIT OK |
- P3 complete: no STOP, no UNIT ALLOWLIST FAILED; every HALT removal followed by R reset halt with halt_equals_orig true.
| P4-HALT-PRESENT | PASS | trace_ok; rc 1; reason unknown trip state (FileNotFoundError ... 'jarvis-clean-exit'); HALT/HALT_CONFIRMED/CONFIRMED; unconfirmed []; opened_witness false, opened_db false |
| P4-HALT-ABSENT | PASS | trace_ok; rc 1; refusal HALT; halt_stat [0,0,0o644]; halt_has_invocation true; unconfirmed [] |
| P4-F2 | PASS | trace_ok; rc 1; [HALT, F1]; refusal F2; HALT_NOT_ASSERTED; witness TRIPPED; opened_db false |
| P4-F3 | PASS | trace_ok; rc 1; [HALT, F1]; refusal F3; setuid_jarvis true; readstate db [1,ACTIVE,TRIPPED] |
| P4-F4 | PASS | trace_ok; rc 1; [HALT, F1]; refusal F4; witness_stat null; quarantine_stat [999,988,0o640] |
| P4-ORDER | PASS | [530, 571, 608, 643] |
| P4-F4-NOSYNC | PASS | one INJECTED fsync(4</srv/jarvis/safety>) = -1 EIO; [HALT, F1, F4 unconfirmed: OSError: [Errno 5] Input/output error]; NO_REFUSAL_CONFIRMED; HALT_NOT_ASSERTED; rc 1 |
| FINAL-HALT | PASS | SAME-BYTES; /etc/jarvis/HALT root:root 644 regular empty file |
| FINAL-DAEMON | PASS | is-enabled=[disabled] is-active=[inactive] |
| FINAL-MOUNTS | PASS | root_mount_rows=1; no LEFTOVER |
- 9.2 clean (no driver/fixture process; 0 jarvis units loaded; egress count 1). 9.3 session.log 1b305c52...052c; archive 66c963b42046e91bfdc1506ef1095b10213ad1d74a2007c4816f5310f67f726c VM = host; 241 members OK (host check: last field of Windows tar -tzvf). 9.4 VMState=poweroff 12:44:33Z. RUN COMPLETE.
