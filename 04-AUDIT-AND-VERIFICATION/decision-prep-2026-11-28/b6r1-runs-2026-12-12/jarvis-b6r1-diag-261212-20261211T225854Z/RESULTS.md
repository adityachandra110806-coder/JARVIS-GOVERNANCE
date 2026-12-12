# DIAGNOSTIC - not proof evidence; custody AI-attested (Decision 53): jarvis-b6r1-diag-261212 (COUNCIL-b6r1-a14-apparmor-r1)

Generated 2026-12-12T04:46:05+05:30 by the vmproof driver.
 Commit: 9025f8702aa7cf1590f536c656a9194af8593ab7. Clone: jarvis-b6r1-diag-261212.

| Step | Status | Evidence |
|---|---|---|
| H3 | PASS | app.tar sha256 21db804e440a5fba43f94a4de4414426b1da0f5a5eaacb24640a3856ab7c9314 equal on host and guest |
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
| A2-receipt | RECORDED | app.source-commit=9025f8702aa7cf1590f536c656a9194af8593ab7 |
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
| A6-jarvis-state | PASS | prepare exit 1 listing pid 4376; nothing written |
| A6-jarvis | PASS | prepare exit 1 listing pid 4421; nothing written |
| A6-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-prepare | PASS | exit 0; out sha256 010078f0c1860f38cdadd9461a5daefe3010b6a3f439e6fe7fb4432a3a2e0025 |
| A8-facts | RECORDED | manifest_sha256 6b1b638efc7ed06c59eb11f4dd05ee9dbd3938c1ea40c8ffd8c79b5a137929f2 utc 2026-12-11T23:00:12Z intent_sha256 21da3ce53209e6be64a3800c325704a6defdb0d862d225fdce26288689dc1566 installation_id 1febfbd69417759f071ed554a12d621b |
| A8-manifest-sha | PASS | guest sha256 6b1b638efc7ed06c59eb11f4dd05ee9dbd3938c1ea40c8ffd8c79b5a137929f2 == printed 6b1b638efc7ed06c59eb11f4dd05ee9dbd3938c1ea40c8ffd8c79b5a137929f2 |
| A8-manifest-v2 | PASS | protocol_version 2, reader_uid=jarvis, daemon_uid=jarvis-state, store_gid=jarvis-state, SELF_BIND: 2 True 999 996 987 same-as-root-or-identity-self-bind |
| A8-RESTART_BLOCK | PASS | RESTART_BLOCK root:root 644 1 (prepare step 1) |
| g08-prepared-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-custodian | RECORDED | custodian confirmation recorded before commit; sha256 d2fd848047edd7b599163cee164c583722afa31f745e753951d00df0472f4598 |
| A9-exit | PASS | exit 1 (expect 1) |
| A9-no-INSTALLED | PASS | test ! -e /etc/jarvis/INSTALLED |
| g08-no-installed-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A10 | PASS | exit 0; last line: ENROLLED installation_id=1febfbd69417759f071ed554a12d621b protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT |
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
| A7 | NOT-RUN | DIAG: LR suites skipped (no wheels); not needed for the AppArmor diagnosis |
| SYN-g00-platform.sh | PASS | bash -n rc=0  |
| SYN-g01-stage2.sh | PASS | bash -n rc=0  |
| SYN-g02-install.sh | PASS | bash -n rc=0  |
| SYN-g03-prehash.sh | PASS | bash -n rc=0  |
| SYN-g04-preenroll.sh | PASS | bash -n rc=0  |
| SYN-g08-postenroll.sh | PASS | bash -n rc=0  |
| SYN-g11-store.sh | PASS | bash -n rc=0  |
| SYN-g14-writer.sh | PASS | bash -n rc=0  |
| SYN-g17-preflight.sh | PASS | bash -n rc=0  |
| SYN-g18-units-halt.sh | PASS | bash -n rc=0  |
| SYN-g19-negatives.sh | PASS | bash -n rc=0  |
| SYN-g20-f094.sh | PASS | bash -n rc=0  |
| SYN-g20bc-sweep-peers.sh | PASS | bash -n rc=0  |
| SYN-g22-stopverify.sh | PASS | bash -n rc=0  |
| SYN-g23-tripwire.sh | PASS | bash -n rc=0  |
| SYN-g24-autonomy.sh | PASS | bash -n rc=0  |
| SYN-g25-status-trip.sh | PASS | bash -n rc=0  |
| SYN-g28-hermetic.sh | PASS | bash -n rc=0  |
| SYN-g29-collect.sh | PASS | bash -n rc=0  |
| SYN-gd-census.sh | PASS | bash -n rc=0  |
| SYN-gd-enforce.sh | PASS | bash -n rc=0  |
| SYN-gd-syntax.sh | PASS | bash -n rc=0  |
| SYN-lib.sh | PASS | bash -n rc=0  |
| SYN-census.py | PASS | py_compile rc=0  |
| SYN-hbstate.py | PASS | py_compile rc=0  |
| SYN-helpers.py | PASS | py_compile rc=0  |
| SYN-proofclient.py | PASS | py_compile rc=0  |
| SYN-no-pycache | PASS | no pycache in the kit dir (0) |
| SYN-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D-c1-boot | RECORDED | boot_id=8392aab4-ae1a-4abe-bc42-f1e0d6c9890b |
| D-c1-ratelimit-before | RECORDED | kernel.printk_ratelimit = 5;kernel.printk_ratelimit_burst = 10; |
| D-c1-auditd | RECORDED | NO-auditctl;inactive; |
| D-c1-hashes | RECORDED | ae06751bbd32266cc2be63ce5bdbc22e5b9e2ae2483820ff1d011aff4907c9e9  /srv/jarvis/app/deploy/apparmor/jarvis-state;ae06751bbd32266cc2be63ce5bdbc22e5b9e2ae2483820ff1d011aff4907c9e9  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;4c5698a45e2dba79bc2c440887d827775723296cc0728b3d457de589c1f7979f  /usr/local/lib/systemd/system/jarvis-state-writer.service; |
| D-c1-load | PASS | apparmor_parser -r -W -C rc=0 |
| D-c1-complain | PASS | loaded mode: jarvis-state (complain) |
| D-c1-r1-ping-control | FAIL | PING control ok |
| D-c1-r1-MainPID | RECORDED | MainPID=6905 |
| D-c1-r1-ping-state | FAIL | PING state ok |
| D-c1-r1-safety-status | FAIL | SAFETY_STATUS ok ({"creds": [], "error": "recv: TIMEOUT", "msg_flags": null, "reply": null, "reply_len": null, "request": {"args": {"nonce": "0c95b2d9bea6b81fc646e6f2954c3441"}, "id": "5b769d5f3cf78832ba64f2a8d1941f4e", "v": 1, "verb": "SAFETY_STATUS"}, "sent_bytes": 123, "sndbuf": 425984, "so_peercred": {"gid": 0, "pid": 1, "uid": 0}, "sock": "control", "who": {"gid": 988, "pid": 6964, "uid": 999}}) |
| D-c1-r1-label | RECORDED |  |
| D-c1-r1-status | RECORDED |  |
| D-c1-r1-statefiles | RECORDED |  |
| D-c1-r1-a16-control | FAIL | reply creds=[] (MainPID 6905) |
| D-c1-r1-a16-state | FAIL | reply creds=[] (MainPID 6905) |
| D-c1-r1-unit | RECORDED | NRestarts=17;ExecMainStartTimestamp=Fri 2026-12-11 23:02:49 UTC;ActiveState=activating; |
| D-c1-r2-ping-control | FAIL | PING control ok |
| D-c1-r2-MainPID | RECORDED | MainPID=0 |
| D-c1-r2-ping-state | FAIL | PING state ok |
| D-c1-r2-safety-status | FAIL | SAFETY_STATUS ok ({"creds": [], "error": "recv: TIMEOUT", "msg_flags": null, "reply": null, "reply_len": null, "request": {"args": {"nonce": "771e8b9a7b417c34149e2ce37bd4b57d"}, "id": "b6b9346572109c8a0a49419119fb9363", "v": 1, "verb": "SAFETY_STATUS"}, "sent_bytes": 123, "sndbuf": 425984, "so_peercred": {"gid": 0, "pid": 1, "uid": 0}, "sock": "control", "who": {"gid": 988, "pid": 7418, "uid": 999}}) |
| D-c1-r2-label | RECORDED |  |
| D-c1-r2-status | RECORDED |  |
| D-c1-r2-statefiles | RECORDED |  |
| D-c1-r2-a16-control | FAIL | reply creds=[] (MainPID 0) |
| D-c1-r2-a16-state | FAIL | reply creds=[] (MainPID 0) |
| D-c1-r2-unit | RECORDED | NRestarts=17;ExecMainStartTimestamp=Fri 2026-12-11 23:03:48 UTC;ActiveState=activating; |
| D-c1-window | RECORDED | since @1797030114 until @1797030234 (2026-12-11T23:01:54Z .. 2026-12-11T23:03:54Z) |
| D-c1-summary | RECORDED | SUMMARY	unique=63	allowed=2462	denied=0	loss=0	unparsable=0 |
| D-c1-no-loss | PASS | no audit-loss/rate-limit notice in the capture window |
| D-c1-boot-loss | RECORDED | whole boot: LOSS 1797029986507206 kauditd_printk_skb: 108 callbacks suppressed;SUMMARY unique=63 allowed=2462 denied=0 loss=1 unparsable=0; |
| D-c1-writer-journal | RECORDED | 36 error-like lines |
| D-c1-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D002 | FAIL | step group exit 1 (see steps\20-D002.out/.err) |
| D003-resend | RECORDED | re-sent kit file gd-enforce.sh sha256 b8ebb4034838ef6c2e66adec88746584137966addeab446c4d488682cb8e1e9d install exit 0 |
| D005-profile | RECORDED | candidate profile D:\jarvis-work\b6r1\diag-profiles\X1-attach_disconnected.profile sha256 61c63b7127950ab6f2a18406f911a7cadf5b4df55a9d54b1accb2019776067cc |
| D-x1-boot | RECORDED | boot_id=8392aab4-ae1a-4abe-bc42-f1e0d6c9890b |
| D-x1-ratelimit-before | RECORDED | kernel.printk_ratelimit = 0;kernel.printk_ratelimit_burst = 10; |
| D-x1-auditd | RECORDED | NO-auditctl;inactive; |
| D-x1-hashes | RECORDED | 61c63b7127950ab6f2a18406f911a7cadf5b4df55a9d54b1accb2019776067cc  /home/jarvisadmin/b6r1/jarvis-state.candidate;61c63b7127950ab6f2a18406f911a7cadf5b4df55a9d54b1accb2019776067cc  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;4c5698a45e2dba79bc2c440887d827775723296cc0728b3d457de589c1f7979f  /usr/local/lib/systemd/system/jarvis-state-writer.service; |
| D-x1-load | PASS | apparmor_parser -r -W -C rc=0 |
| D-x1-complain | PASS | loaded mode: jarvis-state (complain) |
| D-x1-r1-ping-control | PASS | PING control ok |
| D-x1-r1-MainPID | RECORDED | MainPID=8259 |
| D-x1-r1-ping-state | PASS | PING state ok |
| D-x1-r1-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 8259, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "906b32f5eaebb8a1d1cf1436cc41bcf4", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "8392aab4-ae1a-4abe-bc42-f1e0d6c9890b", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| D-x1-r1-label | RECORDED | jarvis-state (complain) |
| D-x1-r1-status | RECORDED | Uid: 996 996 996 996;Gid: 987 987 987 987;CapPrm: 0000000000000000;CapEff: 0000000000000000;CapBnd: 0000000000000000;NoNewPrivs: 1; |
| D-x1-r1-statefiles | RECORDED | jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_autonomy.db; |
| D-x1-r1-a16-control | PASS | reply creds=[{"gid": 987, "pid": 8259, "uid": 996}] (MainPID 8259) |
| D-x1-r1-a16-state | PASS | reply creds=[{"gid": 987, "pid": 8259, "uid": 996}] (MainPID 8259) |
| D-x1-r1-unit | RECORDED | NRestarts=0;ExecMainStartTimestamp=Fri 2026-12-11 23:05:12 UTC;ActiveState=active; |
| D-x1-r2-ping-control | PASS | PING control ok |
| D-x1-r2-MainPID | RECORDED | MainPID=8497 |
| D-x1-r2-ping-state | PASS | PING state ok |
| D-x1-r2-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 8497, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "5c89c13df1dcd6756515b957e3337193", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "8392aab4-ae1a-4abe-bc42-f1e0d6c9890b", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| D-x1-r2-label | RECORDED | jarvis-state (complain) |
| D-x1-r2-status | RECORDED | Uid: 996 996 996 996;Gid: 987 987 987 987;CapPrm: 0000000000000000;CapEff: 0000000000000000;CapBnd: 0000000000000000;NoNewPrivs: 1; |
| D-x1-r2-statefiles | RECORDED | jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_autonomy.db; |
| D-x1-r2-a16-control | PASS | reply creds=[{"gid": 987, "pid": 8497, "uid": 996}] (MainPID 8497) |
| D-x1-r2-a16-state | PASS | reply creds=[{"gid": 987, "pid": 8497, "uid": 996}] (MainPID 8497) |
| D-x1-r2-unit | RECORDED | NRestarts=0;ExecMainStartTimestamp=Fri 2026-12-11 23:05:19 UTC;ActiveState=active; |
| D-x1-window | RECORDED | since @1797030311 until @1797030329 (2026-12-11T23:05:11Z .. 2026-12-11T23:05:29Z) |
| D-x1-summary | RECORDED | SUMMARY	unique=10	allowed=26	denied=0	loss=0	unparsable=0 |
| D-x1-no-loss | PASS | no audit-loss/rate-limit notice in the capture window |
| D-x1-boot-loss | RECORDED | whole boot: LOSS 1797029986507206 kauditd_printk_skb: 108 callbacks suppressed;SUMMARY unique=64 allowed=2488 denied=0 loss=1 unparsable=0; |
| D-x1-writer-journal | RECORDED | 0 error-like lines |
| D-x1-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D007-profile | RECORDED | candidate profile D:\jarvis-work\b6r1\diag-profiles\X2-attach_disconnected-plus-r.profile sha256 4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d |
| D-x2-boot | RECORDED | boot_id=8392aab4-ae1a-4abe-bc42-f1e0d6c9890b |
| D-x2-ratelimit-before | RECORDED | kernel.printk_ratelimit = 0;kernel.printk_ratelimit_burst = 10; |
| D-x2-auditd | RECORDED | NO-auditctl;inactive; |
| D-x2-hashes | RECORDED | 4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d  /home/jarvisadmin/b6r1/jarvis-state.candidate;4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;4c5698a45e2dba79bc2c440887d827775723296cc0728b3d457de589c1f7979f  /usr/local/lib/systemd/system/jarvis-state-writer.service; |
| D-x2-load | PASS | apparmor_parser -r -W -C rc=0 |
| D-x2-complain | PASS | loaded mode: jarvis-state (complain) |
| D-x2-r1-ping-control | PASS | PING control ok |
| D-x2-r1-MainPID | RECORDED | MainPID=9155 |
| D-x2-r1-ping-state | PASS | PING state ok |
| D-x2-r1-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 9155, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "7406ff4c8a8019664ddc2d49468c05ef", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "8392aab4-ae1a-4abe-bc42-f1e0d6c9890b", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| D-x2-r1-label | RECORDED | jarvis-state (complain) |
| D-x2-r1-status | RECORDED | Uid: 996 996 996 996;Gid: 987 987 987 987;CapPrm: 0000000000000000;CapEff: 0000000000000000;CapBnd: 0000000000000000;NoNewPrivs: 1; |
| D-x2-r1-statefiles | RECORDED | jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_autonomy.db; |
| D-x2-r1-a16-control | PASS | reply creds=[{"gid": 987, "pid": 9155, "uid": 996}] (MainPID 9155) |
| D-x2-r1-a16-state | PASS | reply creds=[{"gid": 987, "pid": 9155, "uid": 996}] (MainPID 9155) |
| D-x2-r1-unit | RECORDED | NRestarts=0;ExecMainStartTimestamp=Fri 2026-12-11 23:06:12 UTC;ActiveState=active; |
| D-x2-r2-ping-control | PASS | PING control ok |
| D-x2-r2-MainPID | RECORDED | MainPID=9392 |
| D-x2-r2-ping-state | PASS | PING state ok |
| D-x2-r2-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 9392, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "3a4a216bd63d728f9a42d6cda7235480", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "8392aab4-ae1a-4abe-bc42-f1e0d6c9890b", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| D-x2-r2-label | RECORDED | jarvis-state (complain) |
| D-x2-r2-status | RECORDED | Uid: 996 996 996 996;Gid: 987 987 987 987;CapPrm: 0000000000000000;CapEff: 0000000000000000;CapBnd: 0000000000000000;NoNewPrivs: 1; |
| D-x2-r2-statefiles | RECORDED | jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-wal;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_intent.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_audit.db-shm;jarvis-state:jarvis-state 600 f /srv/jarvis/state/jarvis_autonomy.db; |
| D-x2-r2-a16-control | PASS | reply creds=[{"gid": 987, "pid": 9392, "uid": 996}] (MainPID 9392) |
| D-x2-r2-a16-state | PASS | reply creds=[{"gid": 987, "pid": 9392, "uid": 996}] (MainPID 9392) |
| D-x2-r2-unit | RECORDED | NRestarts=0;ExecMainStartTimestamp=Fri 2026-12-11 23:06:19 UTC;ActiveState=active; |
| D-x2-window | RECORDED | since @1797030370 until @1797030388 (2026-12-11T23:06:10Z .. 2026-12-11T23:06:28Z) |
| D-x2-summary | RECORDED | SUMMARY	unique=1	allowed=4	denied=0	loss=0	unparsable=0 |
| D-x2-no-loss | PASS | no audit-loss/rate-limit notice in the capture window |
| D-x2-boot-loss | RECORDED | whole boot: LOSS 1797029986507206 kauditd_printk_skb: 108 callbacks suppressed;SUMMARY unique=64 allowed=2492 denied=0 loss=1 unparsable=0; |
| D-x2-writer-journal | RECORDED | 0 error-like lines |
| D-x2-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-x2-candidate | RECORDED | candidate installed into the DIAG app tree: 4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d  /home/jarvisadmin/b6r1/jarvis-state.candidate;4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d  /srv/jarvis/app/deploy/apparmor/jarvis-state; |
| E-x2-ratelimit | RECORDED | kernel.printk_ratelimit = 0;kernel.printk_ratelimit_burst = 10; |
| A14-block | PASS | Stage 5c block rc=0 |
| A14-verify-clean | PASS | systemd-analyze verify: no warning naming a jarvis unit [ASSUMPTION A-12] |
| A14-rundir | PASS | /run/jarvis-state root:root 755 directory |
| A14-control | PASS | control.sock jarvis-state:jarvis 660 socket |
| A14-state | PASS | state.sock jarvis-state:jarvis 660 socket |
| A14-not-enabled | PASS | socket not enabled (disabled) |
| A14-hashes | RECORDED | 4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;4c5698a45e2dba79bc2c440887d827775723296cc0728b3d457de589c1f7979f  /usr/local/lib/systemd/system/jarvis-state-writer.service;529815b0dd4bd6608bafeeb3d410b0683374e61aef792b3e3f38b3767d26f747  /etc/ssl/openssl.cnf; |
| A15-ping | PASS | PING ok from jarvis |
| A15-MainPID | RECORDED | MainPID=9949 |
| A15-label | PASS | label jarvis-state (enforce) == jarvis-state (enforce) |
| A15-nnp | PASS | NoNewPrivs 1 |
| A15-CapEff | PASS | CapEff 0 |
| A15-CapPrm | PASS | CapPrm 0 |
| A15-CapBnd | PASS | CapBnd 0 |
| A15-uid | PASS | Uid all jarvis-state (996) |
| A15-gid | PASS | Gid all jarvis-state (987) |
| A15-statefiles | PASS | every state file jarvis-state:jarvis-state 600 |
| A16-SO_PEERCRED | PASS | SO_PEERCRED [pid,uid]=[1, 0] (expect [1, 0]: review finding 2 reproduced) |
| A16-SCM_CREDENTIALS | PASS | reply creds=[{"gid": 987, "pid": 9949, "uid": 996}] == one record uid/gid jarvis-state pid MainPID 9949 |
| A16-state-sock | PASS | state.sock reply creds=[{"gid": 987, "pid": 9949, "uid": 996}] |
| A16-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-x2-g14 | PASS | g14-writer.sh (A14-A16 verbatim) exit 0 |
| E-x2-enforce | PASS | loaded mode: jarvis-state (enforce) |
| E-x2-installed-sha256 | RECORDED | 4317780c3f4b9263e0d73efc569cdae6756b24ab707edb80165c2ee7a28e763d  /etc/apparmor.d/jarvis-state |
| E-x2-label | PASS | writer label jarvis-state (enforce) |
| E-x2-safety-status | PASS | SAFETY_STATUS ok ({"creds": [{"gid": 987, "pid": 9949, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": null, "id": "d036cd6fdb3f9ad91d93744dcb73208b", "ok": true, "result": {"binding_detail": null, "binding_verified": true, "boot_id": "8392aab4-ae1a-4abe-bc42-f1e0d6c9890b", "db": {"epoch": 1, "ok": true, "phase": "ACTIVE", "switch": "ARMED"}, "installation_id) |
| E-x2-ping-control | PASS | PING control ok=true, creds=[{"gid": 987, "pid": 9949, "uid": 996}] (MainPID 9949) |
| E-x2-ping-state | PASS | PING state ok=true, creds=[{"gid": 987, "pid": 9949, "uid": 996}] (MainPID 9949) |
| E-x2-unit | RECORDED | MainPID=9949;NRestarts=0;ActiveState=active; |
| E-x2-window | RECORDED | since @1797030397 until @1797030409 (2026-12-11T23:06:37Z .. 2026-12-11T23:06:49Z); BOUNDS first_serial=2617@1797030401.676 last_serial=2618@1797030401.676 |
| E-x2-summary | RECORDED | SUMMARY unique=1 allowed=0 denied=2 loss=0 unparsable=0 |
| E-x2-no-denied | FAIL | jarvis-state DENIED rows in window (excluding the intentional A23 exec): 1 |
| E-x2-no-loss | PASS | no audit-loss/rate-limit notice in window |
| E-x2-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D009 | FAIL | step group exit 1 (see steps\24-D009.out/.err) |
| D010-resend | RECORDED | re-sent kit file gd-enforce.sh sha256 069f81463ac486f2ac1e81cef8e92a0460265ed193b967360d737a1d4c0d72dc install exit 0 |
| E-nss-import_grp__grp_getgrnam__jarvis_statere | RECORDED | probe [import grp; grp.getgrnam('jarvis-stateread')] rc=0: unix stream create denials in window: 2 |
| E-nss-import_pwd__pwd_getpwnam__jarvis__ | RECORDED | probe [import pwd; pwd.getpwnam('jarvis')] rc=0: unix stream create denials in window: 2 |
| E-nss-import_socket | RECORDED | probe [import socket] rc=0: unix stream create denials in window: 0 |
| E-nss-pass | RECORDED | probe [pass] rc=0: unix stream create denials in window: 0 |
| E-nss-config | RECORDED | passwd:         files systemd;group:          files systemd;ls: cannot access '/var/run/nscd/socket': No such file or directory;/run/systemd/userdb:;total 0;srw-rw-rw- 1 root root 0 Dec 11 22:59 io.systemd.DynamicUser; |
| E-r17-mark | RECORDED | window start @1797030483 |
| A17 | PASS | GO-READY shape (rc 1, one HALT blocker, all checks ok) |
| A17-scope-guard | PASS | scope_guard_os_enforced = True on the 01771 store (CQ-1, unweakened) |
| A17-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A20b-unit-peer | PASS | transient-unit peer accepted, reply refused: HALTED |
| A20b-shell-peer | PASS | shell peer refused ERR_SWEEP_PEER (StateClient.from_environment, K-2) |
| A20b-shell-peer-raw | PASS | raw SWEEP_PASS from a jarvis shell -> ERR_SWEEP_PEER |
| A20b-heartbeat | PASS | heartbeat row unchanged: before=null after=null |
| A20b-journal-refusal | PASS | writer journal: STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER verb=SWEEP_PASS for the shell peer |
| A20b-journal-admission | PASS | exactly one STATE-WRITER-SWEEP line (got 1), full match for the unit peer pid 11007: swept=false refused=HALTED heartbeat_at=- |
| A20b-journal-shell | PASS | shell peers (pids 11031, 11052) have no STATE-WRITER-SWEEP line, only STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER |
| A20c-target | RECORDED | transient jarvis-reconciliation-sweep.service MainPID=11133 cgroup=0::/system.slice/jarvis-reconciliation-sweep.service |
| A20c-1-cgroup | PASS | write to cgroup.procs refused: bash: line 1: /sys/fs/cgroup/system.slice/jarvis-reconciliation-sweep.service/cgroup.procs: Permission denied |
| A20c-2-ptrace | PASS | PTRACE_ATTACH -> EPERM ({"errname": "EPERM", "errno": 1, "rc": -1}) |
| A20c-3-procmem | PASS | open /proc/11133/mem r+b -> PermissionError |
| A20c-4-start | PASS | systemctl start without sudo refused (rc=1) |
| A20c-reset | PASS | transient unit gone after stop + reset-failed (r2.1 F-7) |
| A20c-no-sweep | PASS | no SWEEP_PASS and no STATE-WRITER-SWEEP line in the writer journal during A20c |
| A20c-5-syspath | PASS | WorkingDirectory, every sys.path entry of the python -c invocation and ancestors root-owned, not g/o-writable |
| A20c-5-covers | PASS | every printed sys.path entry is in the checked set |
| A20c-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A18-hashes | RECORDED | bb12cf6876755329766f7226b7acfb53c711b248013c3c06a6475845ca9faaa3  /etc/systemd/system/jarvis-platform.service;a5e0c33eceb6a5dfccdf8a5fbec4ee44df395eb774a1d74a03740a86440c515d  /etc/systemd/system/jarvis-reconciliation-sweep.service; |
| A18-jarvis-platform.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-platform.service-journal | FAIL | journal JARVIS-HALT-REFUSAL |
| A18-jarvis-platform.service-status3 | FAIL | ExecStartPre status=3 (Result=exit-code ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Fri 2026-12-11 23:08:38 UTC] ; stop_time=[Fri 2026-12-11 23:08:38 UTC] ; pid=11500 ; code=exited ; ) |
| A18-jarvis-platform.service-inactive | PASS | is-active=inactive is-enabled=disabled |
| A18-jarvis-reconciliation-sweep.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-reconciliation-sweep.service-journal | PASS | journal JARVIS-HALT-REFUSAL |
| A18-jarvis-reconciliation-sweep.service-status3 | PASS | ExecStartPre status=3 (Result=exit-code ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Fri 2026-12-11 23:08:40 UTC] ; stop_time=[Fri 2026-12-11 23:08:40 UTC] ; pid=11599 ; code=exited ; ) |
| A18-jarvis-reconciliation-sweep.service-inactive | PASS | is-active=failed is-enabled=static |
| A18-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D015 | FAIL | step group exit 1 (see steps\29-D015.out/.err) |
| A19a | FAIL | blocker 'scope guard is advisory' naming /srv/jarvis/state/jarvis_autonomy.db |
| A19a-revert | PASS | mode restored (600) |
| A19b | FAIL | blockers include 'state writer unavailable: CONNECT' |
| A19b-restart | PASS | socket restarted |
| A19c | FAIL | {"/srv/jarvis/safety/jarvis_safety.db": {"open_rplus": {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/safety/jarvis_safety.db'", "type": "PermissionError"}, "sqlite": {"errname": null, "errno": null, "msg": "unable to open database file", "type": "OperationalError"}}, "/srv/jarvis/state/jarvis_audit.db": {"open_rplus": {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/state/jarvis_audit.db'", "type": "PermissionError"}, "sqlite": {"errname": null, "errno": null, "msg": "unable to open database file", "type": "Operationa |
| A19d-ARM | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "65fc6865ba9419ac91f1ecd662d910eb", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "65fc6865 |
| A19d-RAISE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "f06298d39e7750547e9232742ffebd6c", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "f06298d3 |
| A19d-DELETE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "f464504d6f2fd61c38c751c3bd5e818e", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "f464504d |
| A19d-CLEAR | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "848442d2e08d16a013ca845f05607d1e", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "848442d2 |
| A19d-LEDGER_BEGIN | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "36b52a12b73c59d535168f3ab18e5cb9", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "36b52a12 |
| A19d-AUTONOMY_LOWER-up | PASS | expect "error": "ERR_AUTONOMY_RAISE": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_AUTONOMY_RAISE", "id": "7f320e29e0e84c8e18ee84d416a38473", "ok": false, "result": null, "v": 1}, "reply_len": 102, "request": {"args": {"by": "proof", " |
| A19d-noncanonical | PASS | expect "error": "ERR_MALFORMED": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "noncanonical", "reply": {"error": "ERR_MALFORMED", "id": "23a3b35349bb56e28ebac59e6571fbdd", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"ar |
| A19d-replay | PASS | second identical id -> ERR_REPLAY |
| A19d-SWEEP_PASS-shell | PASS | expect "error": "ERR_SWEEP_PEER": {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_SWEEP_PEER", "id": "639306ab2ab3015d70a02351f3cc1efd", "ok": false, "result": null, "v": 1}, "reply_len": 98, "request": {"args": {"preflight_go": true, |
| A19d-oversize | PASS | 196609-byte frame refused: {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-196609", "reply": {"error": "ERR_TOO_LARGE", "id": null, "ok": false, "result": null, "v": 1}, "reply_len": 67, "request": {"args": {}, "id": "76bf7d7b44b7f |
| A19d-16385 | RECORDED | {"creds": [{"gid": 987, "pid": 11911, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-16385", "reply": {"error": "ERR_MALFORMED", "id": "e13c849c6422b7801a58719d7dd160a1", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"ar |
| A19d-db-unchanged | FAIL | sha256 of every state DB and the safety DB unchanged |
| A19e | PASS | nobody connect -> EACCES |
| A19f | PASS | sudo -u jarvis test -w /run/jarvis-state fails |
| A19g | NOT-RUN | would require replacing the enrolled manifest; covered by hermetic C-T7 only |
| A19h | PASS | blocker 'legacy safety artifact present: /srv/jarvis/data/jarvis_safety.db' |
| A19h-cleanup | PASS | scratch file removed |
| A19i-erofs | PASS | 3 touches -> EROFS (got 3) |
| A19i-nothing | PASS | nothing created |
| A19-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D016 | FAIL | step group exit 1 (see steps\30-D016.out/.err) |
| D023-resend | RECORDED | re-sent kit file g18-units-halt.sh sha256 01c6ada49bd05483c1fff9bedc29f1943f648880935653c2bf2407bc06ff7f4f install exit 0 |
| D024-resend | RECORDED | re-sent kit file g19-negatives.sh sha256 59001f05743fe0498d6095e7ec02653c518e1af0349cb476c68976fa66179937 install exit 0 |
| SYN-g00-platform.sh | PASS | bash -n rc=0  |
| SYN-g01-stage2.sh | PASS | bash -n rc=0  |
| SYN-g02-install.sh | PASS | bash -n rc=0  |
| SYN-g03-prehash.sh | PASS | bash -n rc=0  |
| SYN-g04-preenroll.sh | PASS | bash -n rc=0  |
| SYN-g08-postenroll.sh | PASS | bash -n rc=0  |
| SYN-g11-store.sh | PASS | bash -n rc=0  |
| SYN-g14-writer.sh | PASS | bash -n rc=0  |
| SYN-g17-preflight.sh | PASS | bash -n rc=0  |
| SYN-g18-units-halt.sh | PASS | bash -n rc=0  |
| SYN-g19-negatives.sh | PASS | bash -n rc=0  |
| SYN-g20-f094.sh | PASS | bash -n rc=0  |
| SYN-g20bc-sweep-peers.sh | PASS | bash -n rc=0  |
| SYN-g22-stopverify.sh | PASS | bash -n rc=0  |
| SYN-g23-tripwire.sh | PASS | bash -n rc=0  |
| SYN-g24-autonomy.sh | PASS | bash -n rc=0  |
| SYN-g25-status-trip.sh | PASS | bash -n rc=0  |
| SYN-g28-hermetic.sh | PASS | bash -n rc=0  |
| SYN-g29-collect.sh | PASS | bash -n rc=0  |
| SYN-gd-census.sh | PASS | bash -n rc=0  |
| SYN-gd-enforce.sh | PASS | bash -n rc=0  |
| SYN-gd-syntax.sh | PASS | bash -n rc=0  |
| SYN-lib.sh | PASS | bash -n rc=0  |
| SYN-census.py | PASS | py_compile rc=0  |
| SYN-hbstate.py | PASS | py_compile rc=0  |
| SYN-helpers.py | PASS | py_compile rc=0  |
| SYN-proofclient.py | PASS | py_compile rc=0  |
| SYN-no-pycache | PASS | no pycache in the kit dir (0) |
| SYN-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A18-rwpaths-before | RECORDED |  stat: cannot statx '/srv/jarvis-repos': No such file or directory;stat: cannot statx '/var/lib/jarvis-interlock': No such file or directory; |
| A18-rwpaths | FAIL | Stage 9 ReadWritePaths exist: /srv/jarvis-repos /var/lib/jarvis-interlock |
| A18-hashes | RECORDED | bb12cf6876755329766f7226b7acfb53c711b248013c3c06a6475845ca9faaa3  /etc/systemd/system/jarvis-platform.service;a5e0c33eceb6a5dfccdf8a5fbec4ee44df395eb774a1d74a03740a86440c515d  /etc/systemd/system/jarvis-reconciliation-sweep.service; |
| A18-jarvis-platform.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-platform.service-journal | FAIL | journal JARVIS-HALT-REFUSAL |
| A18-jarvis-platform.service-status3 | FAIL | ExecStartPre status=3 (Result=exit-code ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Fri 2026-12-11 23:11:18 UTC] ; stop_time=[Fri 2026-12-11 23:11:18 UTC] ; pid=13894 ; code=exited ; ) |
| A18-jarvis-platform.service-inactive | PASS | is-active=inactive is-enabled=disabled |
| A18-jarvis-reconciliation-sweep.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-reconciliation-sweep.service-journal | PASS | journal JARVIS-HALT-REFUSAL |
| A18-jarvis-reconciliation-sweep.service-status3 | PASS | ExecStartPre status=3 (Result=exit-code ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Fri 2026-12-11 23:11:21 UTC] ; stop_time=[Fri 2026-12-11 23:11:21 UTC] ; pid=13993 ; code=exited ; ) |
| A18-jarvis-reconciliation-sweep.service-inactive | PASS | is-active=failed is-enabled=static |
| A18-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D026 | FAIL | step group exit 1 (see steps\38-D026.out/.err) |
| A19a | FAIL | blocker 'scope guard is advisory' naming /srv/jarvis/state/jarvis_autonomy.db |
| A19a-revert | PASS | mode restored (600) |
| A19b | FAIL | blockers include 'state writer unavailable: CONNECT' |
| A19b-restart | PASS | socket restarted |
| A19c | FAIL | {"/srv/jarvis/safety/jarvis_safety.db": {"open_rplus": {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/safety/jarvis_safety.db'", "type": "PermissionError"}, "sqlite": {"errname": null, "errno": null, "msg": "unable to open database file", "type": "OperationalError"}}, "/srv/jarvis/state/jarvis_audit.db": {"open_rplus": {"errname": "EACCES", "errno": 13, "msg": "[Errno 13] Permission denied: '/srv/jarvis/state/jarvis_audit.db'", "type": "PermissionError"}, "sqlite": {"errname": null, "errno": null, "msg": "unable to open database file", "type": "Operationa |
| A19d-ARM | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "34bcdafad38f20ea0ddd3250c6f85084", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "34bcdafa |
| A19d-RAISE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "d60d9f36966f90a0c5ddf94c7ef2a282", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "d60d9f36 |
| A19d-DELETE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "cfd70a9638ade523a68a785a83d1c377", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "cfd70a96 |
| A19d-CLEAR | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "1ed9c321b9da9b07e0b4d2d068343f9d", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "1ed9c321 |
| A19d-LEDGER_BEGIN | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "2355c4a88ad3d757a12027abfe4fa34c", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "2355c4a8 |
| A19d-AUTONOMY_LOWER-up | PASS | expect "error": "ERR_AUTONOMY_RAISE": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_AUTONOMY_RAISE", "id": "00a358bebe2a8d1afc62d309440cd1ec", "ok": false, "result": null, "v": 1}, "reply_len": 102, "request": {"args": {"by": "proof", " |
| A19d-noncanonical | PASS | expect "error": "ERR_MALFORMED": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "noncanonical", "reply": {"error": "ERR_MALFORMED", "id": "ef3f5192b27adcadf262617deaa8a893", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"ar |
| A19d-replay | PASS | second identical id -> ERR_REPLAY |
| A19d-SWEEP_PASS-shell | PASS | expect "error": "ERR_SWEEP_PEER": {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_SWEEP_PEER", "id": "27258ef83617cc1c150b20354face82c", "ok": false, "result": null, "v": 1}, "reply_len": 98, "request": {"args": {"preflight_go": true, |
| A19d-oversize | PASS | 196609-byte frame refused: {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-196609", "reply": {"error": "ERR_TOO_LARGE", "id": null, "ok": false, "result": null, "v": 1}, "reply_len": 67, "request": {"args": {}, "id": "9b85713077060 |
| A19d-16385 | RECORDED | {"creds": [{"gid": 987, "pid": 14305, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-16385", "reply": {"error": "ERR_MALFORMED", "id": "349a6c3c5dac5994db3563a3283fb032", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"ar |
| A19d-sidecars | RECORDED | sidecars after: fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb  /srv/jarvis/state/jarvis_audit.db-shm;e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  /srv/jarvis/state/jarvis_audit.db-wal;fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb  /srv/jarvis/state/jarvis_intent.db-shm;e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  /srv/jarvis/state/jarvis_intent.db-wal; |
| A19d-db-unchanged | PASS | sha256 of every state DB, the safety DB and witness unchanged (sidecars recorded separately) |
| A19e | PASS | nobody connect -> EACCES |
| A19f | PASS | sudo -u jarvis test -w /run/jarvis-state fails |
| A19g | NOT-RUN | would require replacing the enrolled manifest; covered by hermetic C-T7 only |
| A19h | PASS | blocker 'legacy safety artifact present: /srv/jarvis/data/jarvis_safety.db' |
| A19h-cleanup | PASS | scratch file removed |
| A19i-erofs | PASS | 3 touches -> EROFS (got 3) |
| A19i-nothing | PASS | nothing created |
| A19-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D027 | FAIL | step group exit 1 (see steps\39-D027.out/.err) |
| A20-real-unit | PASS | real sweep unit start fails (rc=1), ExecStartPre status=3 |
| A20-rc | PASS | exit 2 (expect 2) |
| A20-role | PASS | preflight.role == reconciliation_sweep |
| A20-ws | PASS | preflight.checks.workspace_writable == false |
| A20-swept | PASS | swept == false |
| A20-no-ws-blocker | PASS | no 'workspace not writable' blocker |
| A20-only-halt | PASS | exactly the HALT blocker: ["kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT"] [ASSUMPTION A-14: JSON has preflight.blockers] |
| A20-no-sweep-pass | PASS | writer journal has no SWEEP_PASS and no STATE-WRITER-SWEEP |
| A21-ping | PASS | PING on state.sock ok inside the confinement |
| A21-workspace | PASS | workspace write -> EROFS |
| A21-data | PASS | data write ok |
| A21-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-cgroup | RECORDED | writer ControlGroup=/system.slice/jarvis-state-writer.service |
| A22-positive | FAIL | verifier exit 126 (expect 0) |
| A22-positive-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-survivor | RECORDED | survivor pid(s): 15100  |
| A22-negative | FAIL | rc=126 survivors=[15100 ] named=no |
| A22-negative-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-killed | PASS | survivor killed |
| A22-socket | PASS | writer socket restarted |
| D029 | FAIL | step group exit 1 (see steps\41-D029.out/.err) |
| E-r17-window | RECORDED | since @1797030483 until @1797030746 (2026-12-11T23:08:03Z .. 2026-12-11T23:12:26Z); BOUNDS first_serial=2623@1797030533.288 last_serial=2626@1797030694.153 |
| E-r17-summary | RECORDED | SUMMARY unique=1 allowed=0 denied=4 loss=0 unparsable=0 |
| E-r17-no-denied | FAIL | jarvis-state DENIED rows in window (excluding the intentional A23 exec): 1 |
| E-r17-no-loss | PASS | no audit-loss/rate-limit notice in window |
| E-r17-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D030 | FAIL | step group exit 1 (see steps\42-D030.out/.err) |
| D032-resend | RECORDED | re-sent kit file g22-stopverify.sh sha256 ff7c0b0486f2ab73e0492ecf0d5f591a58178938a8e95f5cf15e5b4d64654602 install exit 0 |
| D033-resend | RECORDED | re-sent kit file g23-tripwire.sh sha256 59327d1451b53241d117d1f7990995ff9d819cf8cbfb7f031dc6ed7acd7763f9 install exit 0 |
| SYN-g00-platform.sh | PASS | bash -n rc=0  |
| SYN-g01-stage2.sh | PASS | bash -n rc=0  |
| SYN-g02-install.sh | PASS | bash -n rc=0  |
| SYN-g03-prehash.sh | PASS | bash -n rc=0  |
| SYN-g04-preenroll.sh | PASS | bash -n rc=0  |
| SYN-g08-postenroll.sh | PASS | bash -n rc=0  |
| SYN-g11-store.sh | PASS | bash -n rc=0  |
| SYN-g14-writer.sh | PASS | bash -n rc=0  |
| SYN-g17-preflight.sh | PASS | bash -n rc=0  |
| SYN-g18-units-halt.sh | PASS | bash -n rc=0  |
| SYN-g19-negatives.sh | PASS | bash -n rc=0  |
| SYN-g20-f094.sh | PASS | bash -n rc=0  |
| SYN-g20bc-sweep-peers.sh | PASS | bash -n rc=0  |
| SYN-g22-stopverify.sh | PASS | bash -n rc=0  |
| SYN-g23-tripwire.sh | PASS | bash -n rc=0  |
| SYN-g24-autonomy.sh | PASS | bash -n rc=0  |
| SYN-g25-status-trip.sh | PASS | bash -n rc=0  |
| SYN-g28-hermetic.sh | PASS | bash -n rc=0  |
| SYN-g29-collect.sh | PASS | bash -n rc=0  |
| SYN-gd-census.sh | PASS | bash -n rc=0  |
| SYN-gd-enforce.sh | PASS | bash -n rc=0  |
| SYN-gd-syntax.sh | PASS | bash -n rc=0  |
| SYN-lib.sh | PASS | bash -n rc=0  |
| SYN-census.py | PASS | py_compile rc=0  |
| SYN-hbstate.py | PASS | py_compile rc=0  |
| SYN-helpers.py | PASS | py_compile rc=0  |
| SYN-proofclient.py | PASS | py_compile rc=0  |
| SYN-no-pycache | PASS | no pycache in the kit dir (0) |
| SYN-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-cgroup | RECORDED | writer ControlGroup= |
| A22-positive | FAIL | verifier exit 1 (expect 0) |
| A22-positive-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-survivor | RECORDED | survivor pid(s): 16449  |
| A22-negative | PASS | verifier exit 1 naming survivor 16449 |
| A22-negative-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-killed | PASS | survivor killed |
| A22-socket | PASS | writer socket restarted |
| D035 | FAIL | step group exit 1 (see steps\45-D035.out/.err) |
| D036-resend | RECORDED | re-sent kit file g22-stopverify.sh sha256 2857e1dc34b52ef147d55fbd0054ba209f33c6d332777da7e412ff3390bcfb23 install exit 0 |
| SYN-g00-platform.sh | PASS | bash -n rc=0  |
| SYN-g01-stage2.sh | PASS | bash -n rc=0  |
| SYN-g02-install.sh | PASS | bash -n rc=0  |
| SYN-g03-prehash.sh | PASS | bash -n rc=0  |
| SYN-g04-preenroll.sh | PASS | bash -n rc=0  |
| SYN-g08-postenroll.sh | PASS | bash -n rc=0  |
| SYN-g11-store.sh | PASS | bash -n rc=0  |
| SYN-g14-writer.sh | PASS | bash -n rc=0  |
| SYN-g17-preflight.sh | PASS | bash -n rc=0  |
| SYN-g18-units-halt.sh | PASS | bash -n rc=0  |
| SYN-g19-negatives.sh | PASS | bash -n rc=0  |
| SYN-g20-f094.sh | PASS | bash -n rc=0  |
| SYN-g20bc-sweep-peers.sh | PASS | bash -n rc=0  |
| SYN-g22-stopverify.sh | PASS | bash -n rc=0  |
| SYN-g23-tripwire.sh | PASS | bash -n rc=0  |
| SYN-g24-autonomy.sh | PASS | bash -n rc=0  |
| SYN-g25-status-trip.sh | PASS | bash -n rc=0  |
| SYN-g28-hermetic.sh | PASS | bash -n rc=0  |
| SYN-g29-collect.sh | PASS | bash -n rc=0  |
| SYN-gd-census.sh | PASS | bash -n rc=0  |
| SYN-gd-enforce.sh | PASS | bash -n rc=0  |
| SYN-gd-syntax.sh | PASS | bash -n rc=0  |
| SYN-lib.sh | PASS | bash -n rc=0  |
| SYN-census.py | PASS | py_compile rc=0  |
| SYN-hbstate.py | PASS | py_compile rc=0  |
| SYN-helpers.py | PASS | py_compile rc=0  |
| SYN-proofclient.py | PASS | py_compile rc=0  |
| SYN-no-pycache | PASS | no pycache in the kit dir (0) |
| SYN-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-writer-active | PASS | writer active before stop (MainPID 17435) |
| A22-cgroup | RECORDED | writer ControlGroup=/system.slice/jarvis-state-writer.service |
| A22-positive | PASS | verifier exit 0 (expect 0) |
| A22-positive-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-survivor | RECORDED | survivor pid(s): 17526  |
| A22-negative | PASS | verifier exit 1 naming survivor 17526 |
| A22-negative-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-killed | PASS | survivor killed |
| A22-socket | PASS | writer socket restarted |
| E-w-a23-mark | RECORDED | window start @1797030860 |
| A23-exec | PASS | confined execv -> EACCES/PermissionError (rc=1) |
| A23-alert | PASS | journal line JARVIS-TRIPWIRE-ALERT |
| A23-alert-exec | PASS | alert names the intentional exec denial: JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched) |
| A23-alert-reasons | RECORDED | every alert reason (count reason):       1 JARVIS-TRIPWIRE-ALERT audit-loss or rate-limit notice; HALT present (untouched);      1 JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched);     12 JARVIS-TRIPWIRE-ALERT unix socket create denied: addr=none peer_addr=; HALT present (untouched); |
| A23-allowlist | RECORDED | allowlisted getattr evidence source: live jarvis-state getattr DENIED records this boot: 0 unique (A23-boot-census.tsv; none synthesized by this kit); classifier allowlist proven hermetically by tests/test_tripwire.py ALLOWED (E-T5) |
| A23-service-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A23-dryrun | PASS | dry run prints 'would create /etc/jarvis/HALT' |
| A23-dryrun-nowrite | PASS | dry run wrote nothing (/var/lib/jarvis-tripwire and /etc/jarvis listings unchanged) |
| A23-flag-alone | PASS | --assume-halt-absent alone -> exit 2 (N-2) |
| A23-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-w-a23-window | RECORDED | since @1797030860 until @1797030881 (2026-12-11T23:14:20Z .. 2026-12-11T23:14:41Z); BOUNDS first_serial=2629@1797030865.563 last_serial=2632@1797030865.600 |
| E-w-a23-summary | RECORDED | SUMMARY unique=4 allowed=0 denied=4 loss=0 unparsable=0 |
| E-w-a23-no-denied | FAIL | jarvis-state DENIED rows in window (excluding the intentional A23 exec): 3 |
| E-w-a23-no-loss | PASS | no audit-loss/rate-limit notice in window |
| E-w-a23-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D041 | FAIL | step group exit 1 (see steps\50-D041.out/.err) |
| E-w-a24-mark | RECORDED | window start @1797030889 |
| A24-raise | PASS | operator raise as jarvis-state -> PROPOSE ({"level_after": "PROPOSE"}) |
| A24-current | PASS | AUTONOMY_CURRENT = PROPOSE |
| A24-upward | PASS | AUTONOMY_LOWER to ACT_AND_REPORT -> ERR_AUTONOMY_RAISE |
| A24-observe | PASS | OBSERVE restored |
| A24-modes | PASS | state files still jarvis-state:jarvis-state 600 |
| A24-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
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
| A27-enroll-commit-pid | RECORDED | process findings: 18289,18289,18290,18290; full line in enroll\56-A27-commit.out |
| SNAP-a27post | PASS | hash snapshot a27post recorded |
| SNAP-a27post-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| UNCHANGED-a27pre-a27post | PASS | manifest/INSTALLED/RESTART_BLOCK/DB/witness sha256 unchanged (a27pre vs a27post) |
| g08-compare-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| E-w-a24-window | RECORDED | since @1797030889 until @1797030949 (2026-12-11T23:14:49Z .. 2026-12-11T23:15:49Z); BOUNDS first_serial=2633@1797030895.984 last_serial=2634@1797030895.985 |
| E-w-a24-summary | RECORDED | SUMMARY unique=1 allowed=0 denied=2 loss=0 unparsable=0 |
| E-w-a24-no-denied | FAIL | jarvis-state DENIED rows in window (excluding the intentional A23 exec): 1 |
| E-w-a24-no-loss | PASS | no audit-loss/rate-limit notice in window |
| E-w-a24-scan-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| D047 | FAIL | step group exit 1 (see steps\59-D047.out/.err) |
| A29-guest-tar | PASS | guest log tar sha256 ae26ffc1779de081cb040fb917fa6822cdbcec956d38b65b9c9597768bcd06ff verified on the host |
| A29-deleted | PASS | unregistervm --delete; still registered: False |
| A29-gateb2 | PASS | gateb2 state record byte-identical pre/post |
| A29-cleanbase | RECORDED | cleanbase showvminfo/listing diff (4 lines) in cleanbase-diff.txt: must be linked-clone media churn only (reviewer) |

FAIL count: 40
