# B6 r2 manual checklist - EVIDENCE TABLE (PARTIAL RUN, STOPPED in 5.1)

Checklist: W-b6-manual-checklist-1208-r2\CHECKLIST.md sha256 79830689ab4a223a852c31cfcad2ac1f7880a7491e18596c8f174094022d292c. Close-out: Director decision option 3 (2026-12-08, owner away-mode rules): recorded PARTIAL run; checklist r3 to fix the fixture; fresh clone next time.

Run header: VM hostname: cleanbase (VM jarvis-b6r2) | hypervisor and version: VirtualBox 7.2.22r175245 | fresh install or linked clone (base snapshot description checked): linked clone of base VM jarvis-cleanbase, snapshot clean-base (description checked: clean Ubuntu 24.04.5, never runs JARVIS; disk chain verified) | uname -r: 6.8.0-155-generic | systemctl --version: systemd 255 (255.4-1ubuntu8.18) |
python3 -VV: Python 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] | SQLite version: 3.45.1 | commit 80c9f5cffd5081e3c153b892594c08546220d861 confirmed: [x] |
driver SHA-256 confirmed: [x] (78ac06ff8718e25f79e3660ca02699608673f117c13be91b0947c796a65a8cf4) | session.log SHA-256: ffe846f10517a93e572e75a80bfe9d5cda10e0d673670480d691fefc9eaf27fa | archive SHA-256: 74d028061def37cbbf22dab58062d1357850b18fa87547446e08b6c69d6ae00b (VM = host; 71 members, archive members OK) | start/end time: 2026-12-08T09:34:20Z / 09:38:57Z (poweroff) | operator typos re-run (IDs): none

STOP: 5.1 mount-policy fixture check. The awk had to print exactly 13 lines; it printed 17. The 4 extra are mounts created by shared propagation (root mount shared:1): 346 (copy of m-nest/store), 412 (m-src stacked on m-diff), 413 (new mount on /srv/b6p1/m-src), 452 (copy of m-nf/store). 5.1: "Do not run P1 rows on a fixture that differs"; no operator error, no refused mount, no improvisation allowed. Read-only diagnostic (outside session.log): b6m/diag-mountinfo-after-5.1.txt in the archive (sha256 1cbbc1a7...fd3ae).
Close-out steps: 5.4 unmount block run verbatim -> "mount check done", no LEFTOVER (the propagated copies were removed too); 9.3 run as written (the `exit` line dropped); 9.4 systemctl poweroff, VMState=poweroff 09:38:57Z. Not run: 9.1 and 9.2 (no rows; HALT was never removed: root:root 644, equal to HALT.orig); jarvis.service never started.
Deviations: transport adaptation (blocks as files, bash -v, tee -a session.log; no sudo -i/script -f; BASH_ENV=env.sh after 3.5; <REPO_URL> substituted); operator notes 32a + 54a (adds the diagnostic) logged in session.log; the host archive-member check used the last field of Windows tar -tzvf (bsdtar column layout) instead of awk $6.

| ID | Command | Exit code | Key output | PASS/FAIL |
|---|---|---|---|---|
| S0-DAEMON-DISABLED | 4.4 | 0 | is-enabled=[disabled] is-active=[inactive]; / /usr /usr/local uid 0 755; HALT regular empty file root:root 644 | PASS |
| S1-COMMIT | 4.5 | 0 | 80c9f5cffd5081e3c153b892594c08546220d861; 10 OK; no MISMATCH | PASS |
| S1-LF | 4.5 | 0 | all LF | PASS |
| S2-ARTIFACTS | 4.7 | 0 | 15 OK; no DIFFER | PASS |
| S2-UNIT | 4.8 | 0 | UNIT OK; cat/show match every expectation | PASS |
| S2-ENROLLED | 4.10 | 0 | creds [[999,999,999],[988,988,988],[]]; db [1,"ACTIVE","ARMED"]; witness epoch 1 ARMED | PASS |
| P1-POS-PIN | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-POS-OPEN | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-POS-DBOPEN | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-POS-DAEMON | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-POS-SQLFD | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MOUNTID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-UID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-GID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-MODE | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-ACL-WIDE | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-ACL-NARROW | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-SYMLINK | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-HARDLINK | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-FILEMOUNT | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-UID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-GID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-GID-POLICY | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-MODE | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-ACL | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-WANC | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-SYMLINK | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DIR-MOUNT | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-REPLACED | 5.3 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DAEMON-UID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DAEMON-GID | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-DAEMON-CAPS | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-SQLFD-STALE | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-R-SQLFD-MOUNT | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-POS-SELF | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-POS-NESTED | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-DIFFDIR | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-SUBDIR | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-PARENT | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-TMPFS | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-OVERLAY | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-STACKED | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-IDMAP | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-NESTED-FOREIGN | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-MI-MALFORMED | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P1-MP-R-MI-UNREADABLE | 5.2 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-STATUS-BASE | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-WAL-SIDECARS | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-WAL-STATUS | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-FD-READ | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-SUB-SWAP-READ | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-SUB-STATUS-REFUSED | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-SUB-SWAP-TRIP | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-SUB-TRIP-UNCONFIRMED | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-SUB-REPL-UNCHANGED | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-SUB-ORIG-ARMED | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-TRIP-CONFIRMED | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-FD-TRIP | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P2-STATUS-AFTER-TRIP | 6 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-RB-ABSENT | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-RB-PRESENT | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-RB-BADMODE | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-RB-UNPROTECTED | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-DC-RELEASED | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-DC-MARKER | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-DC-NOMARKER | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-DC-STALE | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-DC-REUSED | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-HALTREFUSE | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-EXIT78 | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-MARKER-RECORD | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-EXIT1 | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-CLEAN-1 | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-CLEAN-2 | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-CLEAN-NS-1 | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-CLEAN-NS-2 | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-MOUNTINFO | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-DAEMON-TRIP | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P3-SD-FOREIGN-BIND | 7 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-HALT-PRESENT | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-HALT-ABSENT | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-F2 | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-F3 | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-F4 | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-ORDER | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| P4-F4-NOSYNC | 8.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| FINAL-HALT | 9.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| FINAL-DAEMON | 9.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| FINAL-MOUNTS | 9.1 | - | not run: STOP in 5.1 (mount propagation, P1-MP awk 17 vs 13 lines) | NOT EXECUTED |
| NT-B0B3 | - | - | - | NOT_TESTED |
| NT-OFFHOST | - | - | - | NOT_TESTED |
| NT-RELEASE | - | - | - | NOT_TESTED |
| NT-G5 | - | - | - | NOT_TESTED |
| NT-B4 | - | - | - | NOT_TESTED |
| NT-MIGRATION | - | - | - | NOT_TESTED |

Totals: PASS 6 / 89, FAIL 0, NOT EXECUTED 83, NOT_TESTED 6. Run verdict: FAIL (PARTIAL run, stopped in 5.1; NOT EXECUTED rows fail the run).