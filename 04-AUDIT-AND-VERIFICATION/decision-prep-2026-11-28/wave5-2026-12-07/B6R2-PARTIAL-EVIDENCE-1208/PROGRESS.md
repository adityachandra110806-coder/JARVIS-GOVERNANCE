# B6 r2 manual checklist run - PROGRESS
Checklist: ...\W-b6-manual-checklist-1208-r2\CHECKLIST.md sha256 79830689ab4a223a852c31cfcad2ac1f7880a7491e18596c8f174094022d292c VERIFIED (host, 2026-12-08). Driver in Appendix A pre-checked on host: 78ac06ff...cf4 (matches).
VM: jarvis-b6r2 (linked clone of jarvis-cleanbase snapshot clean-base). Operator: Claude (owner approval 2026-12-08). Helpers: host\helpers.ps1, VM runner host\run.sh (sha256 97fbb555...20e8, same as r1).
Blocks: blocks\NN_L<line>.sh = verbatim checklist fenced blocks (raw_L*.sh = extraction). Host captures host\out\.

## Status
- Section 1.1: PASS. VBox 7.2.22r175245. jarvis-cleanbase snapshot clean-base description: "CLEAN BASE - NEVER RUNS JARVIS. Fresh unattended Ubuntu 24.04.5 install (2026-12-08) ... Verified: no jarvis user, no /etc/jarvis, empty /srv ..."; cleanbase poweroff. Clone disk chain: 588da0bd (diff, current) -> f533d45e (diff, snapshot pre-b6-manual) -> 7db5d00e (base, jarvis-cleanbase.vdi, attached to cleanbase snapshot clean-base). Exactly one snapshot pre-b6-manual. 2 vCPU, 2048 MB, 25600 MB disk; nic1 NAT only, one forward ssh tcp 127.0.0.1:2222->22; no shared folders; clipboard/DnD disabled; usb/ehci/xhci off; uart/lpt off; vrde off; audio none. (host\showvminfo-pre.txt, snapshots-*.txt, diskchain.txt)
- Note: guest hostname is `cleanbase` (inherited from base; not changed, settings untouched).

## Deviations
- TRANSPORT (as r1): blocks delivered as files (scp + sudo -S from password file via cmd redirect), run by run.sh as `bash -v`, output tee -a to /root/b6m/session.log (sess/env modes); no `sudo -i`/`script -f` (3.1 adapted to umask+mkdir); after 3.5 BASH_ENV=/root/b6m/env.sh (3.1 re-entry rule). 9.3 `exit` line dropped (no script shell). <REPO_URL> substituted. Sections 1.2/2 run before session.log exists (captured host\out).
- 1.2 PASS (14 paths). 2 PASS (cleanbase / oracle / FRESH; all real=path, mount=/ ext4; /run tmpfs; no FORBIDDEN; no nested mounts; root-field /).
- 3.1 adapted (04a); session.log begins with transport note 00. 3.2 PASS (HEAD 80c9f5cffd5081e3c153b892594c08546220d861, status 0). 3.2a header: cleanbase | oracle | 6.8.0-155-generic | systemd 255 (255.4-1ubuntu8.18) | Python 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] | sqlite 3.45.1 | 2026-12-08T09:34:20+00:00.
- 3.3 PASS (policy drop; BLOCKED) - host ssh run in background as r1 precaution; result read from session.log via fresh session.
- 3.4 PASS (no STOP; jarvis not allowed sudo; both Permission denied; HALT root:root 644 0). 3.5 JU=999 JG=988. 3.6 driver sha256 78ac06ff...cf4 + parse ok. 3.7 FIFOs as expected; sysctl protected_regular=2 fifos=1 hardlinks=1 symlinks=1.
- 4.1-4.3 as expected (venv 3.12.3/SQLite 3.45.1 -> /usr/bin/python3.12). 4.6 all 6 fixture hashes match; stats as expected. 4.8 cat/show match. 4.9 manifest mount_policy same-as-root-or-identity-self-bind; enroll db [1,ACTIVE,ARMED] witness epoch 1 ARMED; store = db root:jarvis 660 + witness jarvis:jarvis 640.

## Row results
| ID | Result | Key output |
|---|---|---|
| S0-DAEMON-DISABLED | PASS | is-enabled=[disabled] is-active=[inactive]; / /usr /usr/local uid0 755; HALT regular empty file root:root 644 |
| S1-COMMIT | PASS | 80c9f5cf...; 10 OK, no MISMATCH |
| S1-LF | PASS | all LF |
| S2-ARTIFACTS | PASS | 15 OK, no DIFFER |
| S2-UNIT | PASS | UNIT OK; cat/show match every expectation |
| S2-ENROLLED | PASS | creds [[999,999,999],[988,988,988],[]]; db [1,ACTIVE,ARMED]; witness epoch 1 ARMED |
## STOP (2026-12-08 09:36 UTC VM clock) - Section 5.1, mount-policy fixture verification
- Last completed: 5.1 mount-policy mount block (blocks\30_L808.sh, rc=0, every mount silent, the three stats root:jarvis 1770). No P1/P2/P3/P4/FINAL row executed. The 6 setup IDs are PASS (above).
- The checklist expects the P1-MP awk to print EXACTLY 13 lines in a set order. It printed 17. The 4 extra lines come from systemd's shared mount propagation (root mount `shared:1`; every bind inherits shared:1). Read-only diagnostic, outside session.log: host\out\diag-mountinfo-after-5.1.txt:
  - 346 (parent 28): /srv/b6p1/m-nest/store self-bind propagated to the root mount, hidden under m-nest (shown as a duplicate m-nest/store line)
  - 412 (parent 361): /srv/b6p1/m-src stacked on m-diff (duplicate m-diff line)
  - 413 (parent 28): NEW mount AT /srv/b6p1/m-src (root /srv/b6p1/m-src), i.e. the foreign source itself became a self-bind
  - 452 (parent 28): /srv/b6p1/m-nf/store foreign bind propagated, hidden under m-nf (duplicate m-nf/store line)
- Why STOP: 5.1 says "Do not run P1 rows on a fixture that differs"; the mount-policy STOP RULE allows only fixing an operator error (none: the commands are verbatim) or recording a refused mount as NOT EXECUTED (no mount was refused); "do not improvise another fixture" (a fix such as making the mounts private would be improvised). Not covered by the checklist, so the run halts for an owner/Council decision.
- VM state at stop: jarvis-b6r2 RUNNING (not powered off, so the run is not void and can continue if a decision allows it); egress block active; HALT present (root:root 644, equal to HALT.orig); jarvis.service never started (disabled/inactive); store enrolled ARMED; all 5.1 fixture mounts still mounted (2 + 13 commanded, plus 4 propagated); /run/b6m FIFOs present; no evidence archive built yet. Host background ssh task from 3.3 stopped.
- Options for the decision maker: (a) treat the propagation as a checklist defect: revise the expected output (or add an explicit propagation step) under Council delta review, then re-run on a fresh clone; (b) let this run continue from 5.2 with the deviation recorded; (c) close out: run 9.0/9.3 evidence packaging and 9.4 power-off as a partial, failed run.
## CLOSE-OUT (Director option 3)
- 5.4 verbatim: mount check done, no LEFTOVER. Diagnostic added to /root/b6m (54a). 9.3: session.log sha ffe846f1...27fa; archive 74d028061def37cbbf22dab58062d1357850b18fa87547446e08b6c69d6ae00b VM = host; 71 members OK. 9.4 poweroff: VMState=poweroff 09:38:57Z. EVIDENCE-TABLE.md filled: 6 PASS, 83 NOT EXECUTED, 6 NOT_TESTED. RUN CLOSED (PARTIAL).
