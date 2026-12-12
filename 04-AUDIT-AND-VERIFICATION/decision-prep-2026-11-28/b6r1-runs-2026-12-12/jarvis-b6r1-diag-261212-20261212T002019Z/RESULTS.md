# DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53): jarvis-b6r1-diag-261212 (COUNCIL-b6r1-a14-apparmor-r2 condition 6 second diagnostic pass)

Generated 2026-12-12T05:55:30+05:30 by the vmproof driver.
 Commit: 3dd8b5b044d25df0cacd2ff1478774fc78792219. Clone: jarvis-b6r1-diag-261212.

| Step | Status | Evidence |
|---|---|---|
| P0-kit | RECORDED | kit.sha256 sha256 17ed9e5942a3ed092eb6754050bbc70b632fa6773c9a34355fc87876142a7f5a (27 files, HALT lint PASS) |
| H3 | PASS | app.tar sha256 3af70b98cefa6083715ba268efb140014abc0752038479cb7677f451e71d2d51 equal on host and guest |
| A0 | RECORDED | kernel=6.8.0-155-generic apparmor=Y suid_dumpable=2 ptrace_scope=1 machine-id inherited from cleanbase (disclosed) |
| A0-suid_dumpable | PASS | suid_dumpable=2 (must not be 1) |
| A0-ptrace_scope | PASS | ptrace_scope=1 >= 1 |
| A0-SO_PEERPIDFD | PASS | SO_PEERPIDFD probe rc=0 (STOP for B-T12b/V9 if unsupported) |
| A0-venv | PASS | python3 -m venv --help rc=0 |
| A0-apparmor | RECORDED | AppArmor enabled (A15/A23 expect enforce) |
| A1-contract-8.1a-parse | RECORDED | bash -n on the verbatim contract 8.1(a) fragment: rc=2 /var/log/b6r1proof/stage2-block1-verbatim.sh: line 4: conditional binary operator expected /var/log/b6r1proof/stage2-block1-verbatim.sh: line 4: syntax error near `[' /var/log/b6r1proof/stage2-block1- (rc!=0 confirms F-ALIGN-4; the kit ran the equivalent D-K1 form) |
| A1-stage2-block1 | PASS | rc=0 |
| A1-stage2-block1b | PASS | rc=0 |
| A1-stage2-block2 | PASS | rc=0 |
| A1-sudo-jarvis | RECORDED | sudo -l -U jarvis rc=0 (manual review gate; no grants expected) |
| A1-sudo-jarvis-state | RECORDED | sudo -l -U jarvis-state rc=0 (manual review gate) |
| A1-nonmutating-write-check | PASS | prints PASS, rc=0 |
| A1-safety | PASS | store root:jarvis-state 1771 |
| A1-state | PASS | state jarvis-state:jarvis-stateread 710 |
| A1-HALT | PASS | HALT root:root 644 1 |
| A1-stateread | PASS | jarvis-stateread members == jarvis |
| A1-accounts | PASS | jarvis and jarvis-state exist |
| A1-H0 | RECORDED | H0 = root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  |
| A2-fresh | PASS | no prior /srv/jarvis/app |
| A2-extract | PASS | tar rc=0 |
| A2-ownership | PASS | chown -R root:root, chmod -R go-w, workspace jarvis:jarvis 0750 |
| A2-no-writable | PASS | no non-root or g/o-writable entry outside workspace |
| A2-receipt | RECORDED | app.source-commit=3dd8b5b044d25df0cacd2ff1478774fc78792219 |
| A2-venv | PASS | venv python: 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] |
| A2-venv-owner | PASS | venv root-owned, go-w |
| A2-wheels | NOT-RUN | no wheels on this clone (Clone B / -NoWheels): CQ-11 keeps them off Clone B |
| A2-env | PASS | env = section 8.2 template (key lines exact), root:root 0644 |
| A2-env-enroll-compat | PASS | only the two exact JARVIS_DATA/JARVIS_STATE default lines are active: 14:JARVIS_DATA=/srv/jarvis/data;16:JARVIS_STATE=/srv/jarvis/state; |
| A2-env-mode | PASS | jarvis.env root:root 644 (root:root 644) |
| A2-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A3-enroll | PASS | enroll sha256 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1 == reviewed 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1 |
| A3-helper | PASS | helper sha256 c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552 == reviewed c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552 |
| A3-shebang | PASS | shebang #!/usr/bin/python3 -I (4.1) |
| A3-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A4-rc | PASS | exit 1 (expect 1) |
| A4-binding | PASS | safety binding verified: False |
| A4-blocker | PASS | a 'safety binding unavailable' blocker |
| A5-prepare | PASS | exit 1 REFUSED: must run as root |
| A5-commit | PASS | exit 1 REFUSED: must run as root |
| A5-verify | PASS | exit 1 REFUSED: must run as root |
| A5-unchanged | PASS | ls -la of /etc/jarvis, safety, state unchanged |
| A6-jarvis-state | PASS | prepare exit 1 listing pid 4384; nothing written |
| A6-jarvis | PASS | prepare exit 1 listing pid 4429; nothing written |
| A6-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-prepare | PASS | exit 0; out sha256 d78e2cc4eaa435935675e4bdabd09408982793c9f506b17d85b017f63798e650 |
| A8-facts | RECORDED | manifest_sha256 213fd11b789124b707e4ec3fa9425e0b3a50564b2ceeafafc331a8e66d2424fa utc 2026-12-12T00:22:06Z intent_sha256 b61b723f2cdc5e1aeb59a9285e897867c55bc5617f5c42708e9e67d445acf18c installation_id a98e3ec4d0cc8a91be5758e6ff6e2b54 |
| A8-manifest-sha | PASS | guest sha256 213fd11b789124b707e4ec3fa9425e0b3a50564b2ceeafafc331a8e66d2424fa == printed 213fd11b789124b707e4ec3fa9425e0b3a50564b2ceeafafc331a8e66d2424fa |
| A8-manifest-v2 | PASS | protocol_version 2, reader_uid=jarvis, daemon_uid=jarvis-state, store_gid=jarvis-state, SELF_BIND: 2 True 999 996 987 same-as-root-or-identity-self-bind |
| A8-RESTART_BLOCK | PASS | RESTART_BLOCK root:root 644 1 (prepare step 1) |
| g08-prepared-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-custodian | RECORDED | custodian confirmation recorded before commit; sha256 6d290824c9f4061e6dee410976466cc750c53556acf599db52901e8a452acdb9 (DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53)) |
| A9-exit | PASS | exit 1 (expect 1) |
| A9-no-INSTALLED | PASS | test ! -e /etc/jarvis/INSTALLED |
| g08-no-installed-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A10 | PASS | exit 0; last line: ENROLLED installation_id=a98e3ec4d0cc8a91be5758e6ff6e2b54 protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT |
| A10-INSTALLED | PASS | INSTALLED present |
| A10-RESTART_BLOCK | PASS | RESTART_BLOCK present |
| g08-enrolled-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A11 | PASS | store root:jarvis-state 1771; db root:jarvis-state 660 1; witness jarvis-state:jarvis-state 640 1; sidecars ok; nothing else |
| A11-sidecars | RECORDED | no -wal/-shm present |
| A12 | PASS | Stage 5b Step 5 block printed the CQ-10 PASS line (rc=0) |
| A12-CQ1-stat-jarvis_safety.db | PASS | jarvis stat succeeds |
| A12-CQ1-read-jarvis_safety.db | PASS | jarvis read fails (rc=1) |
| A12-CQ1-stat-jarvis_safety.db.witness | PASS | jarvis stat succeeds |
| A12-CQ1-read-jarvis_safety.db.witness | PASS | jarvis read fails (rc=1) |
| A12-CQ1-list | PASS | jarvis ls of the store fails (rc=2) |
| A12-CQ1-disclosure | RECORDED | local users can stat known names in the 01771 store (CQ-1 disclosure) |
| A12-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| SNAP-a13pre | PASS | hash snapshot a13pre recorded |
| SNAP-a13pre-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A13-commit | PASS | exit 0 |
| A13-prepare | PASS | exit 1 (expect 1, state Pb) |
| A13-verify | PASS | exit 0 |
| SNAP-a13post | PASS | hash snapshot a13post recorded |
| SNAP-a13post-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| UNCHANGED-a13pre-a13post | PASS | manifest/INSTALLED/RESTART_BLOCK/DB/witness sha256 unchanged (a13pre vs a13post) |
| g08-compare-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A7 | NOT-RUN | DIAG: LR suites skipped (no wheels); not needed for the diagnostic pass |
| P2-candidate | RECORDED | candidate commit 3dd8b5b044d25df0cacd2ff1478774fc78792219; app.tar sha256 3af70b98cefa6083715ba268efb140014abc0752038479cb7677f451e71d2d51; installed profile/unit hashes: P2-boot rows; DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53) |
| E-ratelimit-off | RECORDED | kernel.printk_ratelimit = 0 |
| E-p2start-boot | RECORDED | boot_id=9edbe540-9e93-4905-b621-5f28c4ceec12 |
| E-p2start-profile-mode | RECORDED |  |
| E-p2start-hashes | RECORDED | b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e  /srv/jarvis/app/deploy/apparmor/jarvis-state; |
| E-p2start-boot-loss | RECORDED | whole boot (separately bounded early-boot notices included): LOSS 1797034880776999 kauditd_printk_skb: 108 callbacks suppressed;SUMMARY unique=0 allowed=0 denied=0 loss=1 unparsable=0 lines=629; |
| E-a14-mark | RECORDED | window start @1797034970 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A14-block | PASS | Stage 5c block rc=0 |
| A14-verify-clean | PASS | systemd-analyze verify: no warning naming a jarvis unit [ASSUMPTION A-12] |
| A14-rundir | PASS | /run/jarvis-state root:root 755 directory |
| A14-control | PASS | control.sock jarvis-state:jarvis 660 socket |
| A14-state | PASS | state.sock jarvis-state:jarvis 660 socket |
| A14-not-enabled | PASS | socket not enabled (disabled) |
| A14-hashes | RECORDED | b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;abcaaf83d3d3be448579b2905817ba430e1e98c4c1d9422b4c2133d8ab839614  /usr/local/lib/systemd/system/jarvis-state-writer.service;529815b0dd4bd6608bafeeb3d410b0683374e61aef792b3e3f38b3767d26f747  /etc/ssl/openssl.cnf; |
| A15-ping | PASS | PING ok from jarvis |
| A15-MainPID | RECORDED | MainPID=6440 |
| A15-label | PASS | label jarvis-state (enforce) == jarvis-state (enforce) |
| A15-nnp | PASS | NoNewPrivs 1 |
| A15-CapEff | PASS | CapEff 0 |
| A15-CapPrm | PASS | CapPrm 0 |
| A15-CapBnd | PASS | CapBnd 0 |
| A15-uid | PASS | Uid all jarvis-state (996) |
| A15-gid | PASS | Gid all jarvis-state (987) |
| A15-statefiles | PASS | every state file jarvis-state:jarvis-state 600 |
| A16-SO_PEERCRED | PASS | SO_PEERCRED [pid,uid]=[1, 0] (expect [1, 0]: review finding 2 reproduced) |
| A16-SCM_CREDENTIALS | PASS | reply creds=[{"gid": 987, "pid": 6440, "uid": 996}] == one record uid/gid jarvis-state pid MainPID 6440 |
| A16-state-sock | PASS | state.sock reply creds=[{"gid": 987, "pid": 6440, "uid": 996}] |
| A16-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-c1-MainPID | RECORDED | MainPID=6440 |
| E-c1-label | PASS | writer label jarvis-state (enforce) |
| E-c1-nnp | PASS | NoNewPrivs 1 |
| E-c1-CapEff | PASS | CapEff 0 |
| E-c1-CapPrm | PASS | CapPrm 0 |
| E-c1-CapBnd | PASS | CapBnd 0 |
| E-c1-uid | PASS | Uid all jarvis-state |
| E-c1-gid | PASS | Gid all jarvis-state |
| E-c1-statefiles | PASS | every state file jarvis-state:jarvis-state 600 |
| E-c1-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 6440, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "639e9edaf65b39fe836377bebdc29b69", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "9edbe540-9e93-4905-b621-5f28c4ceec12", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| E-c1-ping-control | PASS | PING control ok=true, reply creds=[{"gid": 987, "pid": 6440, "uid": 996}] (MainPID 6440), SO_PEERCRED=[1, 0] |
| E-c1-ping-state | PASS | PING state ok=true, reply creds=[{"gid": 987, "pid": 6440, "uid": 996}] (MainPID 6440), SO_PEERCRED=[1, 0] |
| E-c1-unit | RECORDED | MainPID=6440;NRestarts=0;ExecMainStartTimestamp=Sat 2026-12-12 00:22:53 UTC;ActiveState=active; |
| E-c1-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-c2-stopped | PASS | writer stopped before the cold start (MainPID 0) |
| E-c2-socket | PASS | socket started (not enabled) |
| E-c2-MainPID | RECORDED | MainPID=7070 |
| E-c2-label | PASS | writer label jarvis-state (enforce) |
| E-c2-nnp | PASS | NoNewPrivs 1 |
| E-c2-CapEff | PASS | CapEff 0 |
| E-c2-CapPrm | PASS | CapPrm 0 |
| E-c2-CapBnd | PASS | CapBnd 0 |
| E-c2-uid | PASS | Uid all jarvis-state |
| E-c2-gid | PASS | Gid all jarvis-state |
| E-c2-statefiles | PASS | every state file jarvis-state:jarvis-state 600 |
| E-c2-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 7070, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "56bc56066d8fe9f596639fedf6eec390", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "9edbe540-9e93-4905-b621-5f28c4ceec12", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| E-c2-ping-control | PASS | PING control ok=true, reply creds=[{"gid": 987, "pid": 7070, "uid": 996}] (MainPID 7070), SO_PEERCRED=[1, 0] |
| E-c2-ping-state | PASS | PING state ok=true, reply creds=[{"gid": 987, "pid": 7070, "uid": 996}] (MainPID 7070), SO_PEERCRED=[1, 0] |
| E-c2-unit | RECORDED | MainPID=7070;NRestarts=0;ExecMainStartTimestamp=Sat 2026-12-12 00:23:06 UTC;ActiveState=active; |
| E-c2-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a14-window | RECORDED | since @1797034970 until @1797034994 (2026-12-12T00:22:50Z .. 2026-12-12T00:23:14Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a14-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=1 |
| E-a14-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a14-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a14-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a14-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a17-mark | RECORDED | window start @1797034997 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A17 | PASS | GO-READY shape (rc 1, one HALT blocker, all checks ok) |
| A17-scope-guard | PASS | scope_guard_os_enforced = True on the 01771 store (CQ-1, unweakened) |
| A17-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a17-window | RECORDED | since @1797034997 until @1797035002 (2026-12-12T00:23:17Z .. 2026-12-12T00:23:22Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a17-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a17-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a17-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a17-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a17-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a20bc-mark | RECORDED | window start @1797035003 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A20b-unit-peer | PASS | transient-unit peer accepted, reply refused: HALTED |
| A20b-shell-peer | PASS | shell peer refused ERR_SWEEP_PEER (StateClient.from_environment, K-2) |
| A20b-shell-peer-raw | PASS | raw SWEEP_PASS from a jarvis shell -> ERR_SWEEP_PEER |
| A20b-heartbeat | PASS | heartbeat row unchanged: before=null after=null |
| A20b-journal-refusal | PASS | writer journal: STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER verb=SWEEP_PASS for the shell peer |
| A20b-journal-admission | PASS | exactly one STATE-WRITER-SWEEP line (got 1), full match for the unit peer pid 7885: swept=false refused=HALTED heartbeat_at=- |
| A20b-journal-shell | PASS | shell peers (pids 7909, 7930) have no STATE-WRITER-SWEEP line, only STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER |
| A20c-target | RECORDED | transient jarvis-reconciliation-sweep.service MainPID=8011 cgroup=0::/system.slice/jarvis-reconciliation-sweep.service |
| A20c-1-cgroup | PASS | write to cgroup.procs refused: bash: line 1: /sys/fs/cgroup/system.slice/jarvis-reconciliation-sweep.service/cgroup.procs: Permission denied |
| A20c-2-ptrace | PASS | PTRACE_ATTACH -> EPERM ({"errname": "EPERM", "errno": 1, "rc": -1}) |
| A20c-3-procmem | PASS | open /proc/8011/mem r+b -> PermissionError |
| A20c-4-start | PASS | systemctl start without sudo refused (rc=1) |
| A20c-reset | PASS | transient unit gone after stop + reset-failed (r2.1 F-7) |
| A20c-journal-capture | PASS | journal capture ok: journalctl rc 0, window marker B6R1-JCAP-A20c-journal-capture-7850-5700 read back (1 lines) |
| A20c-no-sweep | PASS | journal captured and no SWEEP_PASS and no STATE-WRITER-SWEEP line in the writer journal during A20c |
| A20c-5-syspath | PASS | WorkingDirectory, every sys.path entry of the python -c invocation and ancestors root-owned, not g/o-writable |
| A20c-5-covers | PASS | every printed sys.path entry (empty entry = cwd /srv/jarvis/app) and its ancestors are in the checked set |
| A20c-5-empty-entry | PASS | the python -c invocation has the empty sys.path entry and its working directory /srv/jarvis/app was checked |
| A20c-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a20bc-window | RECORDED | since @1797035003 until @1797035017 (2026-12-12T00:23:23Z .. 2026-12-12T00:23:37Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a20bc-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=2 |
| E-a20bc-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a20bc-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a20bc-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a20bc-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a18-mark | RECORDED | window start @1797035018 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A18-HALT-before | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A18-rwpaths-before | RECORDED |  stat: cannot statx '/srv/jarvis-repos': No such file or directory;stat: cannot statx '/var/lib/jarvis-interlock': No such file or directory; |
| A18-repos | PASS | /srv/jarvis-repos real dir jarvis:jarvis 0750 (jarvis:jarvis 750 directory) |
| A18-interlock | PASS | /var/lib/jarvis-interlock real non-symlink dir root:root 0700 (root:root 700 directory) |
| A18-hashes | RECORDED | bb12cf6876755329766f7226b7acfb53c711b248013c3c06a6475845ca9faaa3  /etc/systemd/system/jarvis-platform.service;a5e0c33eceb6a5dfccdf8a5fbec4ee44df395eb774a1d74a03740a86440c515d  /etc/systemd/system/jarvis-reconciliation-sweep.service; |
| A18-jarvis-platform.service-rwpaths | RECORDED | ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock /srv/jarvis-repos  |
| A18-jarvis-platform.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-platform.service-journal | PASS | journal JARVIS-HALT-REFUSAL (ExecStartPre) |
| A18-jarvis-platform.service-status3 | PASS | ExecStartPre status=3 captured before cleanup (Result=exit-code ExecMainStatus=0 ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Sat 2026-12-12 00:23:41 UTC] ; stop_time=[Sat 2026-12-12 00:23:41 UTC] ; pid=8669 ) |
| A18-jarvis-platform.service-inactive | PASS | ActiveState=inactive (expect inactive) |
| A18-jarvis-platform.service-unitfile | PASS | UnitFileState=disabled (expect disabled or static) |
| A18-jarvis-reconciliation-sweep.service-rwpaths | RECORDED | ReadWritePaths=/srv/jarvis/data  |
| A18-jarvis-reconciliation-sweep.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-reconciliation-sweep.service-journal | PASS | journal JARVIS-HALT-REFUSAL (ExecStartPre) |
| A18-jarvis-reconciliation-sweep.service-status3 | PASS | ExecStartPre status=3 captured before cleanup (Result=exit-code ExecMainStatus=0 ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Sat 2026-12-12 00:23:44 UTC] ; stop_time=[Sat 2026-12-12 00:23:44 UTC] ; pid=8808 ) |
| A18-jarvis-reconciliation-sweep.service-inactive | PASS | ActiveState=inactive (expect inactive) |
| A18-jarvis-reconciliation-sweep.service-unitfile | PASS | UnitFileState=static (expect disabled or static) |
| A18-interlock-after | RECORDED | total 8;drwx------  2 root root 4096 Dec 12 00:23 .;drwxr-xr-x 44 root root 4096 Dec 12 00:23 ..; |
| A18-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a18-window | RECORDED | since @1797035018 until @1797035029 (2026-12-12T00:23:38Z .. 2026-12-12T00:23:49Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a18-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a18-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a18-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a18-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a18-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a19-mark | RECORDED | window start @1797035030 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A19a-orig | RECORDED | original: jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_autonomy.db |
| A19a-HALT-before | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A19a-set | RECORDED | after chmod o+w: jarvis-state:jarvis-state 602 |
| A19a-a17-nonwritable | PASS | unchanged A17 confinement: /srv/jarvis/state/jarvis_autonomy.db not effectively writable as jarvis ({"/srv/jarvis/state/jarvis_autonomy.db": false}) |
| A19a-dac-writable | PASS | DAC variant: /srv/jarvis/state/jarvis_autonomy.db effectively writable as jarvis (os.access, nothing written) ({"/srv/jarvis/state/jarvis_autonomy.db": true}) |
| A19a-dac-refuses | PASS | DAC variant preflight refuses (rc=1) with scope_guard_os_enforced = False and blocker 'scope guard is advisory' |
| A19a-dac-targets | RECORDED | ScopeGuard writable_governance_targets (DAC variant): ["/srv/jarvis/state/jarvis_autonomy.db"] |
| A19a-dac-names-file | PASS | writable_governance_targets contains exactly the path /srv/jarvis/state/jarvis_autonomy.db |
| A19a-restore | PASS | original mode restored and verified: jarvis-state:jarvis-state 600 (orig jarvis-state:jarvis-state 600) |
| A19a-a17-rerun | PASS | GO-READY shape (rc 1, one HALT blocker, all checks ok) |
| A19a-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A19b-sockets-absent | PASS | both socket entries absent after stop (RemoveOnStop=yes) |
| A19b | PASS | A17 preflight refuses (rc=1) with a blocker containing 'state writer unavailable: SOCKET_PATH' |
| A19b-restart | PASS | socket restarted |
| A19b-ping-control | PASS | PING on control.sock after restart ok=true |
| A19b-ping-state | PASS | PING on state.sock after restart ok=true |
| A19c-count | PASS | paths checked: 4 (state DBs + enrolled safety DB) |
| A19c-open-jarvis_audit.db | PASS | open('/srv/jarvis/state/jarvis_audit.db','r+') -> PermissionError EACCES: {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/state/jarvis_audit.db'", "type": "PermissionError"} |
| A19c-connect-jarvis_audit.db | PASS | sqlite3.connect('/srv/jarvis/state/jarvis_audit.db') -> OperationalError SQLITE_CANTOPEN: {"errname": null, "errno": null, "msg": "unable to open database file", "sqlite_errorcode": 14, "sqlite_errorname": "SQLITE_CANTOPEN", "type": "OperationalError"} |
| A19c-open-jarvis_autonomy.db | PASS | open('/srv/jarvis/state/jarvis_autonomy.db','r+') -> PermissionError EACCES: {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/state/jarvis_autonomy.db'", "type": "PermissionError"} |
| A19c-connect-jarvis_autonomy.db | PASS | sqlite3.connect('/srv/jarvis/state/jarvis_autonomy.db') -> OperationalError SQLITE_CANTOPEN: {"errname": null, "errno": null, "msg": "unable to open database file", "sqlite_errorcode": 14, "sqlite_errorname": "SQLITE_CANTOPEN", "type": "OperationalError"} |
| A19c-open-jarvis_intent.db | PASS | open('/srv/jarvis/state/jarvis_intent.db','r+') -> PermissionError EACCES: {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/state/jarvis_intent.db'", "type": "PermissionError"} |
| A19c-connect-jarvis_intent.db | PASS | sqlite3.connect('/srv/jarvis/state/jarvis_intent.db') -> OperationalError SQLITE_CANTOPEN: {"errname": null, "errno": null, "msg": "unable to open database file", "sqlite_errorcode": 14, "sqlite_errorname": "SQLITE_CANTOPEN", "type": "OperationalError"} |
| A19c-open-jarvis_safety.db | PASS | open('/srv/jarvis/safety/jarvis_safety.db','r+') -> PermissionError EACCES: {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/safety/jarvis_safety.db'", "type": "PermissionError"} |
| A19c-connect-jarvis_safety.db | PASS | sqlite3.connect('/srv/jarvis/safety/jarvis_safety.db') -> OperationalError SQLITE_CANTOPEN: {"errname": null, "errno": null, "msg": "unable to open database file", "sqlite_errorcode": 14, "sqlite_errorname": "SQLITE_CANTOPEN", "type": "OperationalError"} |
| A19d-ARM | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "8e308169c424db7366c3907d91792b81", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "8e308169c |
| A19d-RAISE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "6329ce67db42a7192d2ee77ee9df2b1a", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "6329ce67d |
| A19d-DELETE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "9b5cf66760fa987598ad863e6104582b", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "9b5cf6676 |
| A19d-CLEAR | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "837ad111d9b1e66261f2437dd9adef22", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "837ad111d |
| A19d-LEDGER_BEGIN | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "b91397b55ec455894a642b0c4f5b880c", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "b91397b55 |
| A19d-AUTONOMY_LOWER-up | PASS | expect "error": "ERR_AUTONOMY_RAISE": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_AUTONOMY_RAISE", "id": "7e25a6c97311e34c16694a7fd769d6c0", "ok": false, "result": null, "v": 1}, "reply_len": 102, "request": {"args": {"by": "proof", "l |
| A19d-noncanonical | PASS | expect "error": "ERR_MALFORMED": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "noncanonical", "reply": {"error": "ERR_MALFORMED", "id": "ffcec92aea424838b23f80b301a17ac5", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"arg |
| A19d-replay | PASS | second identical id -> ERR_REPLAY |
| A19d-SWEEP_PASS-shell | PASS | expect "error": "ERR_SWEEP_PEER": {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_SWEEP_PEER", "id": "2d708cca57569eaa603d5d65e303e13a", "ok": false, "result": null, "v": 1}, "reply_len": 98, "request": {"args": {"preflight_go": true,  |
| A19d-oversize | PASS | 196609-byte frame refused: {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-196609", "reply": {"error": "ERR_TOO_LARGE", "id": null, "ok": false, "result": null, "v": 1}, "reply_len": 67, "request": {"args": {}, "id": "79c6b546e3130b |
| A19d-16385-malformed | PASS | padded 16385-byte sample -> ERR_MALFORMED: {"creds": [{"gid": 987, "pid": 9468, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-16385", "reply": {"error": "ERR_MALFORMED", "id": "8fe2192d9dc0527c7f6e8a3d8aaf7363", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"arg |
| A19d-main-files | RECORDED | database/witness/lock files hashed: /srv/jarvis/safety/jarvis_safety.db /srv/jarvis/safety/jarvis_safety.db.witness /srv/jarvis/state/jarvis_audit.db /srv/jarvis/state/jarvis_audit.db.checkpoint.lock /srv/jarvis/state/jarvis_autonomy.db /srv/jarvis/state/jarvis_intent.db  |
| A19d-db-unchanged | PASS | database, witness and lock hashes unchanged (same file set, same sha256) |
| A19d-wal-shm-before | RECORDED | 32768 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_audit.db-shm;0 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_audit.db-wal;32768 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_intent.db-shm;0 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_intent.db-wal; wal={"/srv/jarvis/state/jarvis_audit.db-wal": {"committed_frames": 0, "committed_sha256": null, "exists": true, "header_valid": null, "path": "/srv/jarvis/state/jarvis_audit.db-wal", "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "size": 0}, "/srv/jarvis/state/jarvis_intent.db-wal": {"committed_frames": 0, "committed_sha256": null, "exists": true, "header_valid": null, " |
| A19d-wal-shm-after | RECORDED | 32768 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_audit.db-shm;0 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_audit.db-wal;32768 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_intent.db-shm;0 jarvis-state:jarvis-state 600 /srv/jarvis/state/jarvis_intent.db-wal; wal={"/srv/jarvis/state/jarvis_audit.db-wal": {"committed_frames": 0, "committed_sha256": null, "exists": true, "header_valid": null, "path": "/srv/jarvis/state/jarvis_audit.db-wal", "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "size": 0}, "/srv/jarvis/state/jarvis_intent.db-wal": {"committed_frames": 0, "committed_sha256": null, "exists": true, "header_valid": null, " |
| A19d-wal | PASS | WAL/SHM evidence rule: OK empty /srv/jarvis/state/jarvis_audit.db-wal;OK empty /srv/jarvis/state/jarvis_intent.db-wal; |
| A19e | PASS | nobody connect -> EACCES |
| A19f | PASS | sudo -u jarvis test -w /run/jarvis-state fails |
| A19g | NOT-RUN | would require replacing the enrolled manifest; covered by hermetic C-T7 only |
| A19h | PASS | blocker 'legacy safety artifact present: /srv/jarvis/data/jarvis_safety.db' |
| A19h-cleanup | PASS | scratch file removed |
| A19i-erofs | PASS | 3 touches -> EROFS (got 3) |
| A19i-nothing | PASS | nothing created |
| A19-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a19-window | RECORDED | since @1797035030 until @1797035058 (2026-12-12T00:23:50Z .. 2026-12-12T00:24:18Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a19-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a19-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a19-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a19-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a19-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a20-mark | RECORDED | window start @1797035061 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A20-real-unit | PASS | real sweep unit start fails (rc=1), ExecStartPre status=3 |
| A20-rc | PASS | exit 2 (expect 2) |
| A20-role | PASS | preflight.role == reconciliation_sweep |
| A20-ws | PASS | preflight.checks.workspace_writable == false |
| A20-swept | PASS | swept == false |
| A20-no-ws-blocker | PASS | no 'workspace not writable' blocker |
| A20-only-halt | PASS | exactly the HALT blocker: ["kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT"] [ASSUMPTION A-14: JSON has preflight.blockers] |
| A20-journal-capture | PASS | journal capture ok: journalctl rc 0, window marker B6R1-JCAP-A20-journal-capture-10347-30177 read back (1 lines) |
| A20-no-sweep-pass | PASS | journal captured and the writer journal has no SWEEP_PASS and no STATE-WRITER-SWEEP |
| A21-ping | PASS | PING on state.sock ok inside the confinement |
| A21-workspace | PASS | workspace write -> EROFS |
| A21-data | PASS | data write ok |
| A21-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a20-window | RECORDED | since @1797035061 until @1797035072 (2026-12-12T00:24:21Z .. 2026-12-12T00:24:32Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a20-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a20-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a20-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a20-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a20-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a22-mark | RECORDED | window start @1797035073 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A22-HALT-before | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-ping | PASS | control-socket PING ok=true before stop |
| A22-cgroup | RECORDED | writer MainPID=9468 ControlGroup=/system.slice/jarvis-state-writer.service cgroup.procs=[9468 9469 ] |
| A22-cgroup-live | PASS | captured ControlGroup is live and nonempty (MainPID 9468 in /system.slice/jarvis-state-writer.service) |
| A22-positive | PASS | verifier exit 0 (expect 0) for jarvis-state-writer.service /system.slice/jarvis-state-writer.service |
| A22-positive-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-negative-cgroup-fallback | RECORDED | hard-coded cgroup fallback used: no (cgroup passed: /system.slice/b6r1-a22-survivor.service) |
| A22-negative-cgroup | RECORDED | survivor unit ControlGroup=/system.slice/b6r1-a22-survivor.service |
| A22-survivor | RECORDED | survivor pid(s): 10872  |
| A22-negative | PASS | verifier exit 1 naming survivor 10872 |
| A22-negative-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-killed | PASS | survivor killed |
| A22-socket | PASS | writer socket restarted |
| A22-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a22-window | RECORDED | since @1797035073 until @1797035083 (2026-12-12T00:24:33Z .. 2026-12-12T00:24:43Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a22-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a22-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a22-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a22-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a22-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a23-mark | RECORDED | window start @1797035084 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A23-census-present | PASS | census.py present and readable in the kit (/opt/b6r1proof/census.py) |
| A23-exec | PASS | probe printed A23-EXPECTED-EACCES (EACCES caught only at the execv call) and exited 0 (rc=0) |
| A23-census-probe | PASS | evidence valid: journalctl rc 0, census rc 0: SUMMARY unique=1 allowed=0 denied=1 loss=0 unparsable=0 lines=1 |
| A23-exec-denial | PASS | matching AppArmor exec denial for /usr/bin/true in the probe window (records: 1) |
| A23-journal-capture | PASS | journal capture rc=0 |
| A23-alert | PASS | journal line JARVIS-TRIPWIRE-ALERT |
| A23-alert-exec | PASS | exact alert line: JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched) |
| A23-alert-reasons | RECORDED | every alert reason (count reason):       1 JARVIS-TRIPWIRE-ALERT audit-loss or rate-limit notice; HALT present (untouched);      1 JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched); |
| A23-census-boot | PASS | evidence valid: journalctl rc 0, census rc 0: SUMMARY unique=1 allowed=0 denied=1 loss=1 unparsable=0 lines=633 |
| A23-allowlist | RECORDED | no live allowlisted getattr sample this boot: the hermetic evidence is E-T5 (tests/test_tripwire.py: allowlisted getattr does not alert) |
| A23-service-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A23-cursor-before | RECORDED | root:root 600 700330 122 1797035092 f1582d41343552accf766b6aa4ad683fec6d7c7e2e057f459492f080c652bf14  |
| A23-dryrun | PASS | dry run (--dry-run --assume-halt-absent --since-boot) prints 'would create /etc/jarvis/HALT' |
| A23-dryrun-cursor | PASS | cursor unchanged by the dry run (root:root 600 700330 122 1797035092 f1582d41343552accf766b6aa4ad683fec6d7c7e2e057f459492f080c652bf14 ) |
| A23-dryrun-halt | PASS | HALT identity+sha256 unchanged by the dry run |
| A23-dryrun-nowrite | PASS | dry run wrote nothing (/var/lib/jarvis-tripwire and /etc/jarvis listings unchanged) |
| A23-flag-alone | PASS | --assume-halt-absent alone -> exit 2 (N-2) |
| A23-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a23-window | RECORDED | since @1797035084 until @1797035098 (2026-12-12T00:24:44Z .. 2026-12-12T00:24:58Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS first_serial=122@1797035086.899 last_serial=122@1797035086.899 |
| E-a23-summary | RECORDED | SUMMARY unique=1 allowed=0 denied=1 loss=0 unparsable=0 lines=1 |
| E-a23-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a23-no-denied | PASS | jarvis-state DENIED records in window other than the intentional A23 exec: 0; intentional exec denial records: 1 (expect exactly 1) |
| E-a23-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a23-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a24-mark | RECORDED | window start @1797035099 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A24-raise | PASS | operator raise as jarvis-state -> PROPOSE ({"level_after": "PROPOSE"}) |
| A24-current | PASS | AUTONOMY_CURRENT = PROPOSE |
| A24-upward | PASS | AUTONOMY_LOWER to ACT_AND_REPORT -> ERR_AUTONOMY_RAISE |
| A24-observe | PASS | OBSERVE restored |
| A24-modes | PASS | state files still jarvis-state:jarvis-state 600 |
| A24-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a24-window | RECORDED | since @1797035099 until @1797035105 (2026-12-12T00:24:59Z .. 2026-12-12T00:25:05Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a24-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a24-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a24-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a24-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a24-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a25-mark | RECORDED | window start @1797035106 boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12 |
| A25-mode | PASS | HALT root:root 644 1 |
| A25 | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A26 | PASS | sources == [halt_file] ({"detail": "halt file present: /etc/jarvis/HALT", "halted": true, "sources": ["halt_file"]}) |
| A27-code | PASS | trip code TRIPPED |
| A27-source-database | PASS | post-trip sources include database |
| A27-source-witness | PASS | post-trip sources include witness |
| A27-source-halt_file | PASS | post-trip sources include halt_file |
| A27-source-process_latch | PASS | post-trip sources include process_latch |
| A27-confirmed | PASS | SAFETY_STATUS db.switch TRIPPED and witness.state TRIPPED |
| A27-updated_by | PASS | DB updated_by = jarvis-peer:proof |
| A27-journal | PASS | exactly one STATE-WRITER-TRIP line (got 1): peer_uid=999 (jarvis) code=TRIPPED reason_len=8 reason_sha256=eda4fe74ca18f1a09fe6c49351bd5a99f302dccb187aaeac2aa22eabf2a37fa0 |
| A27-journal-no-refusal | PASS | no STATE-WRITER-REFUSAL verb=TRIP in the writer journal |
| A27-HALT-mode | PASS | HALT still root:root 644 1 |
| A27-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| SNAP-a27pre | PASS | hash snapshot a27pre recorded |
| SNAP-a27pre-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A27-enroll-verify | PASS | exit 4 (expect 4) |
| A27-enroll-commit | PASS | exit 1 (expect 1); B0 prefix=True; names jarvis-state-writer.socket=True |
| A27-enroll-commit-pid | RECORDED | process findings: 11840,11840,11844,11844; full line in enroll\54-A27-commit.out |
| SNAP-a27post | PASS | hash snapshot a27post recorded |
| SNAP-a27post-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| UNCHANGED-a27pre-a27post | PASS | manifest/INSTALLED/RESTART_BLOCK/DB/witness sha256 unchanged (a27pre vs a27post) |
| g08-compare-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-a25-window | RECORDED | since @1797035106 until @1797035120 (2026-12-12T00:25:06Z .. 2026-12-12T00:25:20Z); boot_id 9edbe540-9e93-4905-b621-5f28c4ceec12; BOUNDS none |
| E-a25-summary | RECORDED | SUMMARY unique=0 allowed=0 denied=0 loss=0 unparsable=0 lines=0 |
| E-a25-capture | PASS | capture valid: journalctl rc=0, census --strict rc=0, SUMMARY present |
| E-a25-no-denied | PASS | jarvis-state DENIED records in window: 0 (expect 0) |
| E-a25-no-loss | PASS | no audit-loss/rate-limit/suppression notice in window |
| E-a25-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-p2end-boot | RECORDED | boot_id=9edbe540-9e93-4905-b621-5f28c4ceec12 |
| E-p2end-profile-mode | RECORDED | jarvis-state (enforce) |
| E-p2end-hashes | RECORDED | b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e  /etc/apparmor.d/jarvis-state;b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e  /srv/jarvis/app/deploy/apparmor/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;abcaaf83d3d3be448579b2905817ba430e1e98c4c1d9422b4c2133d8ab839614  /usr/local/lib/systemd/system/jarvis-state-writer.service; |
| E-p2end-boot-loss | RECORDED | whole boot (separately bounded early-boot notices included): LOSS 1797034880776999 kauditd_printk_skb: 108 callbacks suppressed;SUMMARY unique=1 allowed=0 denied=1 loss=1 unparsable=0 lines=633; |
| P2-verdict | PASS | second diagnostic pass: every applicable outcome PASS, zero DENIED except the single A23 exec denial, zero loss (DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53)) |
| A29-guest-tar | PASS | guest log tar sha256 173ebbdbd527344052db94667ea9a641e1017b9a649224d5e561c8b65b22b6fa verified on the host |
| A29-deleted | PASS | unregistervm --delete; still registered: False |
| A29-gateb2 | PASS | gateb2 state record byte-identical pre/post |
| A29-cleanbase | RECORDED | cleanbase showvminfo/listing diff (4 lines) in cleanbase-diff.txt: must be linked-clone media churn only (reviewer) |
| label | RECORDED | DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53) |

FAIL count: 0
