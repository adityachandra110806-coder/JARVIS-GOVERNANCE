# B6 P1-P4 manual checklist run - PROGRESS
Checklist: ...\W-b6-manual-checklist-1206-r1\CHECKLIST.md sha256 22c5995e...69eb VERIFIED (2026-12-08 host).
VM: jarvis-b6proof. Operator: Claude (owner decision 2026-12-07). Host helpers: host\helpers.ps1, VM runner host\run.sh (sha256 97fbb555...20e8).
Block files: blocks\NN_L<line>.sh = verbatim checklist fenced blocks (extracted by script). Host captures: host\out\<block>.txt

## Status
- Section 1.1: PASS (showvminfo: 2 vCPU, 2048 MB, 25600 MB disk, nic1 NAT only, one forward ssh tcp 127.0.0.1:2222->22, no shared folders, clipboard/dnd disabled, usb/ehci/xhci off, uart/lpt off, vrde off, IDE empty drive; one snapshot pre-b6-manual). python3 -VV = 3.12.3. VBox 7.2.22r175245.
- Section 1.2: PASS (14 paths)
- Section 2: PASS (b6proof / oracle / FRESH; all real=path mount=/ ext4; /run tmpfs; no FORBIDDEN; no nested mounts)
- Section 3.1: done (adapted 04a: umask 022 + mkdir -m 0700 /root/b6m{,/strace,/pristine,/rows}); session.log started with transport note block 00.
- Section 3.2: PASS (rev-parse HEAD 9a6503544fdc80ebad997e6019c3ea1da48e8fc8; status count 0). REPO_URL substituted (block 05_L132_url.sh).
- Section 3.3: PASS (nft list shows policy drop; connection test BLOCKED; rc=0; 18:40:34 UTC VM clock). Note: the host-side ssh capture of this block stalled after the ruleset applied (host out file truncated, background host task bedinf3m1 left hanging, harmless; later killed by Claude Code for host low memory while idle - VM-side block had already finished rc=0); full output confirmed in /root/b6m/session.log via a fresh ssh session. New ssh sessions work after the egress block.

## PAUSE (owner request) was lifted: RESUME authorized 2026-12-08; resume check OK (no jarvis acct, no /etc/jarvis, no units, no mounts, egress active, no stray host ssh; only 1 established sshd = the check itself). Resumed 20:45 UTC VM clock.
## (historical pause record below)
- Last completed: Section 3.3 (egress block). No check ID (S0..FINAL) executed yet.
- VM state: running; egress block active; NO jarvis account, NO /etc/jarvis, NO HALT yet (Section 3.4 not started); no jarvis units exist; no fixture mounts; no driver installed.
- RESUME FROM: Section 3.4 first block = blocks\07_L169.sh (mode sess), then 08_L197.sh (sess), 09_L236.sh (3.5, sess), then 49_L1357.sh (Appendix A driver, env) + 10_L281.sh (3.6, env; check sha d5850b1c...), 11 (3.7), 12.. onward with mode env.
- Before each new block use a fresh ssh call (host\helpers.ps1: Invoke-B6Block <name> <mode>); if the host capture stalls, read /root/b6m/session.log over a new session.

## Deviations
- TRANSPORT: blocks delivered non-interactively (scp + sudo -S via cmd redirect from password file). No `sudo -i`/`script -f`; instead run.sh runs `bash -v <block>` and tees all output (commands echoed by -v) to /root/b6m/session.log. Each block after 3.5 runs with BASH_ENV=/root/b6m/env.sh (checklist 3.1 re-entry rule: source env.sh again). Block copies kept in /root/b6m/blocks/. Sections 1.2 and 2 ran before session.log exists; captured host-side in host\out\.
- Earlier first build of this VM deleted unused (sudo input corrupted by host transport BOM/CRLF); no checklist command ever ran on it.

## Sections after resume
- 3.4 PASS (no STOP; sudo -l: not allowed; both jarvis cmds Permission denied; HALT root:root 644 0)
- 3.5 JU=999 JG=988. 3.6 driver sha256 d5850b1c...e230 + parse ok. 3.7 FIFOs as expected; sysctl protected_regular=2 fifos=1 hardlinks=1 symlinks=1
- 4.1-4.3 as expected (venv 3.12.3, SQLite 3.45.1, -> /usr/bin/python3.12). 4.6 fixture hashes all 4 match; stat all as expected.
- 5.1 fixtures match (getfacl -n prints user:65534 = nobody, numeric form; not a difference). Bind mounts as expected. 5.2 rows from table cells -> block 24b_L744_P1rows.sh. 5.4 unmount: mount check done, no LEFTOVER.
- P2 done. Every R reset halt JSON: halt [0,0,0o644], halt_equals_orig true, store exactly db+witness. Note: R reset also prints systemctl stderr 'Failed to reset failed state of unit ... not loaded' (units never loaded yet); informational, not a traceback/driver_error.
- P3 done. No STOP rule fired; no UNIT ALLOWLIST FAILED; every HALT removal followed by R reset halt with halt_equals_orig true; NS drop-in removed and plain UNIT OK confirmed. KEY FINDING: under the runbook sandbox every start with HALT absent and record RELEASED was refused by ExecStartPre=+jarvis-death-check with reason 'unknown trip state (BindingError)' (helper then asserted HALT + RESTART_BLOCK), so the fixture never ran; the same starts PASS under the no-sandbox drop-in. This causes the unpredicted FAILs P3-SD-EXIT78, P3-MARKER-RECORD, P3-SD-EXIT1, plus predicted CLEAN-1/-2.
- P4 done (block 42, single block). Final R reset halt: halt_equals_orig true. Read-only inspection (outside session.log, host\out\p4-f3-trace-inspect.txt): P4-F3.strace line 592 '8982 ... setuid(999)       = 0' (strace column padding), line 591 setgroups(1,[988]) = 0.
- 9.1 FINAL-HALT/DAEMON/MOUNTS PASS. 9.2 clean (no driver/fixture process, 0 jarvis units loaded, egress count 1). 9.3 session.log sha256 d2b9115e...8e1e; archive sha256 177ffd5c1088f99b0f5fe57b7b0064258b98acbd2b1fdc0b7fcc883d5f8ceece on VM = host; 201 members OK. 9.4 poweroff confirmed (VMState=poweroff 20:54:32Z).
- RUN COMPLETE. Totals PASS 66 / FAIL 8 / NOT_TESTED 6. Verdict FAIL. See EVIDENCE-TABLE.md.

## Row results
| ID | Result | Key output |
|---|---|---|
| S0-DAEMON-DISABLED | PASS | is-enabled=[disabled] is-active=[inactive]; / /usr /usr/local uid0 755; HALT regular empty file root:root 644 |
| S1-COMMIT | PASS | 9a650354...; 10 OK, no MISMATCH |
| S1-LF | PASS | all LF |
| S2-ARTIFACTS | PASS | 15 OK, no DIFFER |
| S2-UNIT | PASS | UNIT OK; cat/show match all expectations |
| S2-ENROLLED | PASS | creds [[999,999,999],[988,988,988],[]]; db [1,ACTIVE,ARMED]; witness epoch 1 ARMED |
| P1-POS-PIN | PASS | raised false, detail "28" (mount id) |
| P1-POS-OPEN | PASS | raised false, detail [2050,395049] |
| P1-POS-DBOPEN | PASS | raised false |
| P1-POS-DAEMON | PASS | raised false |
| P1-POS-SQLFD | PASS | raised false, detail 1 |
| P1-MOUNTID | PASS | ["28","28","327"] |
| P1-R-UID | PASS | BindingError unexpected owner, mode or alias: baduid.w |
| P1-R-GID | PASS | BindingError unexpected owner, mode or alias: badgid.w |
| P1-R-MODE | PASS | BindingError ... badmode.w |
| P1-R-ACL-WIDE | PASS | BindingError ... aclwide.w |
| P1-R-ACL-NARROW | FAIL (predicted) | raised false, detail [2050,395055]: 0640 file with u:nobody:r-- ACL accepted |
| P1-R-SYMLINK | PASS | BindingError ... link.w |
| P1-R-HARDLINK | PASS | BindingError ... hl1.w |
| P1-R-FILEMOUNT | PASS | BindingError unexpected file mount: mnt.w |
| P1-R-DIR-UID | PASS | BindingError unexpected directory owner or mount: d-baduid |
| P1-R-DIR-GID | PASS | PermissionError [Errno 13] Permission denied: 'd-badgid' |
| P1-R-DIR-GID-POLICY | PASS | creds uid 0; BindingError expected root-owned sticky safety store: d-badgid |
| P1-R-DIR-MODE | PASS | BindingError expected root-owned sticky safety store: d-badmode |
| P1-R-DIR-ACL | FAIL (predicted) | raised false, detail "28": 1770 dir with u:nobody:rwx ACL accepted |
| P1-R-DIR-WANC | PASS | BindingError unverified or replaceable directory: /srv/b6p1/d-wanc |
| P1-R-DIR-SYMLINK | PASS | NotADirectoryError errno 20 |
| P1-R-DIR-MOUNT | PASS | BindingError unexpected directory owner or mount: d-bind |
| P1-R-REPLACED | PASS | BindingError directory replaced: /srv/b6p1/repl; COORDINATOR DONE (1); old_ino 395069 new_ino 395070; both root:jarvis 1770 |
| P1-R-DAEMON-UID | PASS | BindingError runtime UID or primary GID differs from the manifest |
| P1-R-DAEMON-GID | PASS | same msg |
| P1-R-DAEMON-CAPS | PASS | creds uid 0; BindingError daemon has Linux capabilities |
| P1-R-SQLFD-STALE | PASS | BindingError no newly observed matching SQLite file descriptor |
| P1-R-SQLFD-MOUNT | PASS | same msg |
| P2-STATUS-BASE | PASS | halted true, sources ["halt_file"] |
| P2-WAL-SIDECARS | PASS | holder_journal_mode wal; during {-wal [999,988,0o660], -shm [999,988,0o660]} |
| P2-WAL-STATUS | PASS | during and after both exact; halted true; sources ["halt_file"] |
| P2-FD-READ | PASS | pid 6714 db [3] wal [5] shm [7]; all_three_opened true |
| P2-SUB-SWAP-READ | PASS | used true; orig 395045 now 395071; ino_at_connect 395071; restore now 395045 |
| P2-SUB-STATUS-REFUSED | PASS | halted true; sources [fail_closed, halt_file]; detail safety DB unavailable: no newly observed matching SQLite file descriptor |
| P2-SUB-SWAP-TRIP | PASS | receipt OK during trip (same inodes) |
| P2-SUB-TRIP-UNCONFIRMED | PASS | raised true; HALT_PERSIST_DEGRADED; database FAILED/open/BindingError; witness CONFIRMED |
| P2-SUB-REPL-UNCHANGED | PASS | receipt OK; b6repl sha 22eacf87...ccd0 before = after |
| P2-SUB-ORIG-ARMED | PASS | db [1,ACTIVE,ARMED] (witness TRIPPED) |
| P2-TRIP-CONFIRMED | PASS | raised false; TRIPPED; witness and database CONFIRMED |
| P2-FD-TRIP | PASS | all_three_opened true (db [3,3], wal [5], shm [6]) |
| P2-STATUS-AFTER-TRIP | PASS | sources [database, witness, halt_file] |
| P3-RB-ABSENT | PASS | rc=0 |
| P3-RB-PRESENT | PASS | rc=1; receipt root:root 644 |
| P3-RB-BADMODE | PASS | rc=1; restart-block check refused: BindingError |
| P3-RB-UNPROTECTED | PASS | -0775 rc=1; -0755 rc=0; final stat root:root 755 |
| P3-DC-RELEASED | PASS | rc=0; record {A,BOOT}; record_stat [0,0,0o600]; dir [0,0,0o700] |
| P3-DC-MARKER | PASS | rc=0; marker_stat null; record {B,BOOT} |
| P3-DC-NOMARKER | PASS | rc=1; unknown trip state (FileNotFoundError); record still B |
| P3-DC-STALE | PASS | rc=1; unknown trip state (BindingError); marker_stat [999,988,0o640] |
| P3-DC-REUSED | PASS | rc=1; unknown trip state (BindingError) |
| P3-SD-HALTREFUSE | PASS | UNIT OK; START_RC=1; fixture 0; JARVIS-HALT-REFUSAL 3 |
| P3-SD-EXIT78 | FAIL | fixture count 0 (expected 1); ExecMainStatus=0 (exp 78); NRestarts=2; ActiveState=activating/auto-restart (exp failed); Scheduled restart 2 (exp 0). First start refused by death-check: "unknown trip state (BindingError)" with record RELEASED, HALT absent; marker_stat null |
| P3-MARKER-RECORD | FAIL | record still "RELEASED" (no invocation_id) because death-check refused before recording; record_stat [0,0,0o600], dir [0,0,0o700] |
| P3-SD-EXIT1 | FAIL | predicate_ok false: fixture_launches 0, I1 null; death-check refusal "unknown trip state (BindingError)" then HALT refusals, start limit hit (NRestarts=3, failed) |
| P3-SD-CLEAN-1 | FAIL (predicted) | ExecMainStatus=0 but Result=exit-code, failed; marker null; record RELEASED; fixture never launched: death-check "unknown trip state (BindingError)" at first start (refusal precedes the predicted marker-dir issue) |
| P3-SD-CLEAN-2 | FAIL (predicted) | second R start: START_RC=1, start limit (repeated too quickly); same InvocationID 4728d66e...; fixture count 0 total (exp 2) |
| P3-SD-CLEAN-NS-1 | PASS | Result=success, ExecMainStatus=0; marker [999,988,0o640] + record both invocation 5d2c20be... = fixture journal invocation (props InvocationID blank after unit went inactive) |
| P3-SD-CLEAN-NS-2 | PASS | ExecMainStatus=0; new invocation 53f9ffd8...; record + marker name it; fixture count 2 |
| P4-HALT-PRESENT | PASS | trace_ok; rc 1; reason unknown trip state (FileNotFoundError); refusal HALT; HALT_CONFIRMED; restart_block CONFIRMED; unconfirmed []; opened_witness false; opened_db false |
| P4-HALT-ABSENT | PASS | trace_ok; rc 1; refusal HALT; halt_stat [0,0,0o644]; halt_has_invocation true; unconfirmed [] |
| P4-F2 | PASS | trace_ok; rc 1; [HALT, F1]; refusal F2; HALT_NOT_ASSERTED; witness state TRIPPED; opened_db false |
| P4-F3 | FAIL | setuid_jarvis false (driver regex requires 'setuid(999) = 0'; trace has 'setuid(999)       = 0' padded, line 592); other parts met: trace_ok, rc 1, [HALT, F1], refusal F3, readstate db [1,ACTIVE,TRIPPED] |
| P4-F4 | PASS | trace_ok; rc 1; [HALT, F1]; refusal F4; witness_stat null; quarantine_stat [999,988,0o640] |
| P4-ORDER | PASS | [530, 571, 608, 643] strictly increasing |
| P4-F4-NOSYNC | PASS | one INJECTED line fsync(4</srv/jarvis/safety>) = -1 EIO; injected_on_store true; [HALT, F1, F4 unconfirmed: OSError]; NO_REFUSAL_CONFIRMED; HALT_NOT_ASSERTED; rc 1 |
| FINAL-HALT | PASS | SAME-BYTES; root:root 644 regular empty file |
| FINAL-DAEMON | PASS | is-enabled=[disabled] is-active=[inactive] |
| FINAL-MOUNTS | PASS | root_mount_rows=1; no LEFTOVER |
