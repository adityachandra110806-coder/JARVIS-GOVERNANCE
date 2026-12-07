# B6 KillSwitch (CP-07/08) manual proof checklist r1: EVIDENCE TABLE (Section 11)

Checklist: W-b6-manual-checklist-1206-r1\CHECKLIST.md, sha256 22c5995e3f8e1b075122b5ab81a5168227932f343dbe66a16800f6ceb99e69eb (verified before the run).
Operator: Claude (owner decision by Aditya, 2026-12-07). Second-person evidence review: pending (Javed).

**Run header.** VM hostname: b6proof (VirtualBox VM jarvis-b6proof) | hypervisor and version: Oracle VirtualBox 7.2.22r175245 | `uname -r`: 6.8.0-155-generic | `systemctl --version` (first line): NOT CAPTURED (not in any checklist block; VM now powered off and must not be reused) | `python3 -VV`: Python 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] | SQLite version: 3.45.1 | commit `9a6503544fdc80ebad997e6019c3ea1da48e8fc8` confirmed: [x] (3.2 rev-parse + S1-COMMIT) | driver SHA-256 confirmed: [x] d5850b1c2b0d1988841ea648b3e76de867319ece52fccbfa1efc0ba17d78e230 | session.log SHA-256: d2b9115e291f6c1f15d95a8837ae56d7fa135aa4929bf8c74597d19d06d38e1e | archive SHA-256: 177ffd5c1088f99b0f5fe57b7b0064258b98acbd2b1fdc0b7fcc883d5f8ceece (VM and host identical; 201 members; archive members OK) | start/end time (VM clock, UTC, 2026-12-07): Section 1.2 18:39, session 18:40:14; PAUSED after 3.3 at 18:40:34 (owner request); resumed 20:45:29; 9.3 done 20:54:07; poweroff 20:54:32 | operator typos re-run (IDs): none

| ID | Command | Exit code | Key output | PASS/FAIL |
|---|---|---|---|---|
| S0-DAEMON-DISABLED | 4.4 | 0 (row) | is-enabled=[disabled] is-active=[inactive]; / /usr /usr/local uid0 755; HALT regular empty file root:root 644 | PASS |
| S1-COMMIT | 4.5 | 0 (row) | 9a650354...; 10 OK, no MISMATCH | PASS |
| S1-LF | 4.5 | 0 (row) | all LF | PASS |
| S2-ARTIFACTS | 4.7 | 0 (row) | 15 OK, no DIFFER | PASS |
| S2-UNIT | 4.8 | 0 (row) | UNIT OK; cat/show match all expectations | PASS |
| S2-ENROLLED | 4.10 | 0 (row) | creds [[999,999,999],[988,988,988],[]]; db [1,ACTIVE,ARMED]; witness epoch 1 ARMED | PASS |
| P1-POS-PIN | 5.2 | 0 (row) | raised false, detail "28" (mount id) | PASS |
| P1-POS-OPEN | 5.2 | 0 (row) | raised false, detail [2050,395049] | PASS |
| P1-POS-DBOPEN | 5.2 | 0 (row) | raised false | PASS |
| P1-POS-DAEMON | 5.2 | 0 (row) | raised false | PASS |
| P1-POS-SQLFD | 5.2 | 0 (row) | raised false, detail 1 | PASS |
| P1-MOUNTID | 5.2 | 0 (row) | ["28","28","327"] | PASS |
| P1-R-UID | 5.2 | 0 (row) | BindingError unexpected owner, mode or alias: baduid.w | PASS |
| P1-R-GID | 5.2 | 0 (row) | BindingError unexpected owner, mode or alias: badgid.w | PASS |
| P1-R-MODE | 5.2 | 0 (row) | BindingError ... badmode.w | PASS |
| P1-R-ACL-WIDE | 5.2 | 0 (row) | BindingError ... aclwide.w | PASS |
| P1-R-ACL-NARROW (predicted FAIL) | 5.2 | 0 (row) | raised false, detail [2050,395055]: 0640 file with u:nobody:r-- ACL accepted | FAIL |
| P1-R-SYMLINK | 5.2 | 0 (row) | BindingError ... link.w | PASS |
| P1-R-HARDLINK | 5.2 | 0 (row) | BindingError ... hl1.w | PASS |
| P1-R-FILEMOUNT | 5.2 | 0 (row) | BindingError unexpected file mount: mnt.w | PASS |
| P1-R-DIR-UID | 5.2 | 0 (row) | BindingError unexpected directory owner or mount: d-baduid | PASS |
| P1-R-DIR-GID | 5.2 | 0 (row) | PermissionError [Errno 13] Permission denied: 'd-badgid' | PASS |
| P1-R-DIR-GID-POLICY | 5.2 | 0 (row) | creds uid 0; BindingError expected root-owned sticky safety store: d-badgid | PASS |
| P1-R-DIR-MODE | 5.2 | 0 (row) | BindingError expected root-owned sticky safety store: d-badmode | PASS |
| P1-R-DIR-ACL (predicted FAIL) | 5.2 | 0 (row) | raised false, detail "28": 1770 dir with u:nobody:rwx ACL accepted | FAIL |
| P1-R-DIR-WANC | 5.2 | 0 (row) | BindingError unverified or replaceable directory: /srv/b6p1/d-wanc | PASS |
| P1-R-DIR-SYMLINK | 5.2 | 0 (row) | NotADirectoryError errno 20 | PASS |
| P1-R-DIR-MOUNT | 5.2 | 0 (row) | BindingError unexpected directory owner or mount: d-bind | PASS |
| P1-R-REPLACED | 5.3 | 0 (row) | BindingError directory replaced: /srv/b6p1/repl; COORDINATOR DONE (1); old_ino 395069 new_ino 395070; both root:jarvis 1770 | PASS |
| P1-R-DAEMON-UID | 5.2 | 0 (row) | BindingError runtime UID or primary GID differs from the manifest | PASS |
| P1-R-DAEMON-GID | 5.2 | 0 (row) | same msg | PASS |
| P1-R-DAEMON-CAPS | 5.2 | 0 (row) | creds uid 0; BindingError daemon has Linux capabilities | PASS |
| P1-R-SQLFD-STALE | 5.2 | 0 (row) | BindingError no newly observed matching SQLite file descriptor | PASS |
| P1-R-SQLFD-MOUNT | 5.2 | 0 (row) | same msg | PASS |
| P2-STATUS-BASE | 6.1 | - | halted true, sources ["halt_file"] | PASS |
| P2-WAL-SIDECARS | 6.2 | - | holder_journal_mode wal; during {-wal [999,988,0o660], -shm [999,988,0o660]} | PASS |
| P2-WAL-STATUS | 6.2 | - | during and after both exact; halted true; sources ["halt_file"] | PASS |
| P2-FD-READ | 6.2 | - | pid 6714 db [3] wal [5] shm [7]; all_three_opened true | PASS |
| P2-SUB-SWAP-READ | 6.3 | - | used true; orig 395045 now 395071; ino_at_connect 395071; restore now 395045 | PASS |
| P2-SUB-STATUS-REFUSED | 6.3 | - | halted true; sources [fail_closed, halt_file]; detail safety DB unavailable: no newly observed matching SQLite file descriptor | PASS |
| P2-SUB-SWAP-TRIP | 6.4 | - | receipt OK during trip (same inodes) | PASS |
| P2-SUB-TRIP-UNCONFIRMED | 6.4 | - | raised true; HALT_PERSIST_DEGRADED; database FAILED/open/BindingError; witness CONFIRMED | PASS |
| P2-SUB-REPL-UNCHANGED | 6.4 | - | receipt OK; b6repl sha 22eacf87...ccd0 before = after | PASS |
| P2-SUB-ORIG-ARMED | 6.4 | - | db [1,ACTIVE,ARMED] (witness TRIPPED) | PASS |
| P2-TRIP-CONFIRMED | 6.5 | - | raised false; TRIPPED; witness and database CONFIRMED | PASS |
| P2-FD-TRIP | 6.5 | - | all_three_opened true (db [3,3], wal [5], shm [6]) | PASS |
| P2-STATUS-AFTER-TRIP | 6.5 | - | sources [database, witness, halt_file] | PASS |
| P3-RB-ABSENT | 7.1 | 0 | rc=0 | PASS |
| P3-RB-PRESENT | 7.1 | 1 | rc=1; receipt root:root 644 | PASS |
| P3-RB-BADMODE | 7.1 | 1 | rc=1; restart-block check refused: BindingError | PASS |
| P3-RB-UNPROTECTED | 7.1 | 1 (-0775) / 0 (-0755) | -0775 rc=1; -0755 rc=0; final stat root:root 755 | PASS |
| P3-DC-RELEASED | 7.2 | 0 | rc=0; record {A,BOOT}; record_stat [0,0,0o600]; dir [0,0,0o700] | PASS |
| P3-DC-MARKER | 7.2 | 0 | rc=0; marker_stat null; record {B,BOOT} | PASS |
| P3-DC-NOMARKER | 7.2 | 1 | rc=1; unknown trip state (FileNotFoundError); record still B | PASS |
| P3-DC-STALE | 7.2 | 1 | rc=1; unknown trip state (BindingError); marker_stat [999,988,0o640] | PASS |
| P3-DC-REUSED | 7.2 | 1 | rc=1; unknown trip state (BindingError) | PASS |
| P3-SD-HALTREFUSE | 7.3 | START_RC=1 | UNIT OK; START_RC=1; fixture 0; JARVIS-HALT-REFUSAL 3 | PASS |
| P3-SD-EXIT78 | 7.4 | START_RC=1 | fixture count 0 (expected 1); ExecMainStatus=0 (exp 78); NRestarts=2; ActiveState=activating/auto-restart (exp failed); Scheduled restart 2 (exp 0). First start refused by death-check: "unknown trip state (BindingError)" with record RELEASED, HALT absent; marker_stat null | FAIL |
| P3-MARKER-RECORD | 7.4 | - | record still "RELEASED" (no invocation_id) because death-check refused before recording; record_stat [0,0,0o600], dir [0,0,0o700] | FAIL |
| P3-SD-EXIT1 | 7.4 | START_RC=1 | predicate_ok false: fixture_launches 0, I1 null; death-check refusal "unknown trip state (BindingError)" then HALT refusals, start limit hit (NRestarts=3, failed) | FAIL |
| P3-SD-CLEAN-1 (predicted FAIL) | 7.5 | START_RC=1 | ExecMainStatus=0 but Result=exit-code, failed; marker null; record RELEASED; fixture never launched: death-check "unknown trip state (BindingError)" at first start (refusal precedes the predicted marker-dir issue) | FAIL |
| P3-SD-CLEAN-2 (predicted FAIL) | 7.5 | START_RC=1 | second R start: START_RC=1, start limit (repeated too quickly); same InvocationID 4728d66e...; fixture count 0 total (exp 2) | FAIL |
| P3-SD-CLEAN-NS-1 | 7.5 | START_RC=0 | Result=success, ExecMainStatus=0; marker [999,988,0o640] + record both invocation 5d2c20be... = fixture journal invocation (props InvocationID blank after unit went inactive) | PASS |
| P3-SD-CLEAN-NS-2 | 7.5 | START_RC=0 | ExecMainStatus=0; new invocation 53f9ffd8...; record + marker name it; fixture count 2 | PASS |
| P4-HALT-PRESENT | 8.1 | 1 (helper) | trace_ok; rc 1; reason unknown trip state (FileNotFoundError); refusal HALT; HALT_CONFIRMED; restart_block CONFIRMED; unconfirmed []; opened_witness false; opened_db false | PASS |
| P4-HALT-ABSENT | 8.1 | 1 (helper) | trace_ok; rc 1; refusal HALT; halt_stat [0,0,0o644]; halt_has_invocation true; unconfirmed [] | PASS |
| P4-F2 | 8.1 | 1 (helper) | trace_ok; rc 1; [HALT, F1]; refusal F2; HALT_NOT_ASSERTED; witness state TRIPPED; opened_db false | PASS |
| P4-F3 | 8.1 | 1 (helper) | setuid_jarvis false (driver regex requires 'setuid(999) = 0'; trace has 'setuid(999)       = 0' padded, line 592); other parts met: trace_ok, rc 1, [HALT, F1], refusal F3, readstate db [1,ACTIVE,TRIPPED] | FAIL |
| P4-F4 | 8.1 | 1 (helper) | trace_ok; rc 1; [HALT, F1]; refusal F4; witness_stat null; quarantine_stat [999,988,0o640] | PASS |
| P4-ORDER | 8.1 | 1 (helper) | [530, 571, 608, 643] strictly increasing | PASS |
| P4-F4-NOSYNC | 8.1 | 1 (helper) | one INJECTED line fsync(4</srv/jarvis/safety>) = -1 EIO; injected_on_store true; [HALT, F1, F4 unconfirmed: OSError]; NO_REFUSAL_CONFIRMED; HALT_NOT_ASSERTED; rc 1 | PASS |
| FINAL-HALT | 9.1 | 0 | SAME-BYTES; /etc/jarvis/HALT root:root 644 regular empty file | PASS |
| FINAL-DAEMON | 9.1 | 0 | is-enabled=[disabled] is-active=[inactive] | PASS |
| FINAL-MOUNTS | 9.1 | 0 | root_mount_rows=1; no LEFTOVER | PASS |
| NT-B0B3 | - | - | - | NOT_TESTED |
| NT-OFFHOST | - | - | - | NOT_TESTED |
| NT-RELEASE | - | - | - | NOT_TESTED |
| NT-G5 | - | - | - | NOT_TESTED |
| NT-B4 | - | - | - | NOT_TESTED |
| NT-MIGRATION | - | - | - | NOT_TESTED |

Totals: PASS 66 / 74, FAIL 8, NOT EXECUTED 0, NOT_TESTED 6. Run verdict (PASS only if 74/74 PASS): **FAIL**

Per set: S 6/0 | P1 26 PASS / 2 FAIL | P2 13/0 | P3 12 PASS / 5 FAIL | P4 6 PASS / 1 FAIL | FINAL 3/0.

## Notes on FAIL rows
- P1-R-ACL-NARROW, P1-R-DIR-ACL: predicted; observed raised:false (no ACL check in check_file / pin_directory).
- P3-SD-EXIT78, P3-MARKER-RECORD, P3-SD-EXIT1 (NOT predicted) and P3-SD-CLEAN-1/-2 (predicted, but by a different mechanism): under the installed runbook sandbox (ProtectSystem=strict + ReadWritePaths), the first start with HALT absent and record RELEASED was refused by ExecStartPre=+/usr/local/libexec/jarvis-death-check with reason "unknown trip state (BindingError)"; the helper then asserted HALT and RESTART_BLOCK, later restarts were refused by the HALT shell gate and the start limit, and the fixture never ran (fixture count 0 in all five cases). The same helper returned 0 for the same state when run directly (P3-DC-RELEASED) and the same clean starts PASSED with the no-sandbox drop-in (P3-SD-CLEAN-NS-1/-2). Interpretation for the reviewer (not a verdict): the sandbox's mount namespace appears to reach the '+' ExecStartPre helper so the same-as-root mount policy refuses; to be confirmed by code review.
- P4-F3: driver predicate setuid_jarvis false. The trace (P4-F3.strace line 592) does contain `8982 ... setuid(999)       = 0` (strace column padding) after `setgroups(1, [988]) = 0`; drv.py's regex `\bsetuid\({juid}\) = 0` requires exactly one space. Recorded FAIL per the verdict rule (decisive printed value differs; ambiguous). Likely a checker defect, not a helper defect. Found by a read-only grep outside session.log (host\out\p4-f3-trace-inspect.txt).

## Deviations
1. TRANSPORT (the only permitted deviation): no interactive SSH, `sudo -i` or `script -f`. Each checklist fenced block was extracted verbatim by script into blocks\NN_L<line>.sh (LF, no BOM), scp'd to the VM and run as root by run.sh (sha256 97fbb55590ad4db83d4f1eb9a7f17ba4ec3a017819c9495c6671a451aa1e20e8) via `sudo -S` fed from the password file by cmd redirection. run.sh runs `bash -v <block>` and `tee -a`s commands plus output to /root/b6m/session.log, with a header per block (block name, time, block sha256). From 3.6 on each block ran with BASH_ENV=/root/b6m/env.sh (the checklist 3.1 re-entry rule: source env.sh again). Copies of every executed block are in /root/b6m/blocks/ (inside the archive). Substitutions: <REPO_URL> = https://github.com/adityachandra110806-coder/JARVIS.git (05_L132_url.sh). Adapted blocks: 3.1 (04a: only `umask 022` + mkdir; run.sh sets umask 022 for every block); 9.3 (46a: the leading `exit` dropped, run outside the session.log tee so session.log was final before hashing; its output is in host\out\46a_L1208_noexit.sh.txt only). 5.2 rows were built from the table's Command cells in table order (24b_L744_P1rows.sh); P1-R-REPLACED ran in 5.3. 1.2 ran as root (its inner sudo is a no-op); Section 2 ran as jarvisadmin. Sections 1.2/2 predate session.log: output in host\out\. Archive-member check done on Windows with `tar -tzvf` parsed in PowerShell (perms field matches ^[d-][rwx-]{9}$, name under b6m/, no '..', no links) instead of the awk / pipeline (bsdtar column layout differs).
2. One operator transport note block (00_transport_note.sh, an echo) is at the top of session.log.
3. Host-side capture of block 3.3 stalled after the nft ruleset applied (VM-side completed rc=0, verified in session.log over a new session); the stuck host task was later killed by Claude Code for low host memory. Run PAUSED by owner after 3.3 and RESUMED (state re-verified: no jarvis account, no /etc/jarvis, no units, no mounts, egress active, no stray host ssh).
4. Read-only diagnostics outside the checklist, not in session.log: VM state checks (check1/check2) during the pause and resume, and the P4-F3 trace grep (check3). They changed nothing.
5. Observations, not deviations: getfacl -n prints `user:65534` (numeric nobody); R reset prints systemctl stderr "Failed to reset failed state ... not loaded" when a unit is not loaded (informational; every reset JSON met halt [0,0,0o644], halt_equals_orig true, store = db+witness); props InvocationID was blank after NS units went inactive, so invocation identity was matched to the fixture's journal line.
6. Earlier first build of this VM was deleted unused because the operator's sudo input had been corrupted by the host transport (UTF-8 BOM + CRLF from PowerShell pipes). No checklist command ever ran on it. This VM: fresh unattended Ubuntu 24.04.5 install, one snapshot pre-b6-manual taken before any step; no snapshots taken and no settings changed during the run; powered off via 9.4 (VMState=poweroff 2026-12-07T20:54:32Z).