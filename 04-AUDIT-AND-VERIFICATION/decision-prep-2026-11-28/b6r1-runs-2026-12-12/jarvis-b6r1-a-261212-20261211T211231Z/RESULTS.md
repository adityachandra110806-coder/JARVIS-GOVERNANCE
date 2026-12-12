# CONTRACT-B6-R1 Clone A proof (jarvis-b6r1-a-261212)

Generated 2026-12-12T02:50:25+05:30 by the vmproof driver.
 Commit: 9025f8702aa7cf1590f536c656a9194af8593ab7. Clone: jarvis-b6r1-a-261212.

| Step | Status | Evidence |
|---|---|---|
| CQ-11-host | PASS | 5 wheels match lock 45430f1 before scp |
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
| A2-wheels | PASS | 5 wheels re-verified on the guest vs lock 45430f1, extracted with zipfile to root-owned /srv/jarvis/prooftools/site, import ok |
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
| A6-jarvis-state | PASS | prepare exit 1 listing pid 4732; nothing written |
| A6-jarvis | PASS | prepare exit 1 listing pid 4780; nothing written |
| A6-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A7-versions | RECORDED | commit 9025f8702aa7cf1590f536c656a9194af8593ab7; 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] 3.45.1  |
| A7-skipped | RECORDED | 9 skipped; reasons in A7-skipped.txt (non-root L tests run in A28 as jarvisadmin) |
| A7 | PASS | LR suites: no failure/error, every required LR test PASSED: 207 passed, 10 skipped in 87.98s (0:01:27) |
| A7-D-T17 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-D-T22 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-D-T23 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-D-T28 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-A-T5 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-B-T5 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-B-T11 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-B-T12 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-B-T24 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-B-T26 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-C-T9 | RECORDED | id not printed by pytest; map by test name in A7-pytest.txt |
| A7-sidecars | RECORDED | sidecar facts printed under -s by test_sidecar_facts_after_wal_switch (WP-D e62e78f tests/test_cp0708_enroll_linux.py:239): A7-sidecar-facts.txt; D-T23 kill matrix: A7-pytest.txt |
| A7-no-cache | PASS | both complete app-tree scans succeeded; no .pytest_cache/__pycache__ entry before or after A7 |
| A7-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-prepare | PASS | exit 0; PREPARED=True; out sha256 5e26fa21a713c0ade206e1af3cad9cd3a9e429104e03efca6ce22d889ed471cc |
| A8-facts | RECORDED | manifest_sha256 bde86c9ee8b645d2927da3a595f829eeb2b75a7ce1d303d9725005e9250a45de utc 2026-12-11T21:16:00Z intent_sha256 f822f131917b899149ce4c0b646adcf65cc5f1647b2df4f860bd4b5b9794def7 installation_id 4391331bf816ae7c8309f46c00041293 |
| A8-manifest-sha | PASS | guest sha256 bde86c9ee8b645d2927da3a595f829eeb2b75a7ce1d303d9725005e9250a45de == printed bde86c9ee8b645d2927da3a595f829eeb2b75a7ce1d303d9725005e9250a45de |
| A8-manifest-v2 | PASS | protocol_version 2, reader_uid=jarvis, daemon_uid=jarvis-state, store_gid=jarvis-state, SELF_BIND: 2 True 999 996 987 same-as-root-or-identity-self-bind |
| A8-RESTART_BLOCK | PASS | RESTART_BLOCK root:root 644 1 (prepare step 1) |
| g08-prepared-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-custodian | RECORDED | custodian confirmation recorded before commit; sha256 447a66608a71b3d8323efd7768814e5b75d59a5d7f01c4de01ee1e4e3eb3c2ca |
| A9-exit | PASS | exit 1 (expect 1) |
| A9-no-INSTALLED | PASS | test ! -e /etc/jarvis/INSTALLED |
| g08-no-installed-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A10 | PASS | exit 0; last line: ENROLLED installation_id=4391331bf816ae7c8309f46c00041293 protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT |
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
| A14-block | PASS | Stage 5c block rc=0 |
| A14-verify-clean | PASS | systemd-analyze verify: no warning naming a jarvis unit [ASSUMPTION A-12] |
| A14-rundir | PASS | /run/jarvis-state root:root 755 directory |
| A14-control | PASS | control.sock jarvis-state:jarvis 660 socket |
| A14-state | PASS | state.sock jarvis-state:jarvis 660 socket |
| A14-not-enabled | PASS | socket not enabled (disabled) |
| A14-hashes | RECORDED | ae06751bbd32266cc2be63ce5bdbc22e5b9e2ae2483820ff1d011aff4907c9e9  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;4c5698a45e2dba79bc2c440887d827775723296cc0728b3d457de589c1f7979f  /usr/local/lib/systemd/system/jarvis-state-writer.service;529815b0dd4bd6608bafeeb3d410b0683374e61aef792b3e3f38b3767d26f747  /etc/ssl/openssl.cnf; |
| A15-ping | FAIL | PING ok from jarvis |
| A15-MainPID | RECORDED | MainPID=0 |
| A15-label | FAIL | label  == jarvis-state (enforce) |
| A15-nnp | FAIL | NoNewPrivs 1 |
| A15-CapEff | FAIL | CapEff 0 |
| A15-CapPrm | FAIL | CapPrm 0 |
| A15-CapBnd | FAIL | CapBnd 0 |
| A15-uid | FAIL | Uid all jarvis-state (996) |
| A15-gid | FAIL | Gid all jarvis-state (987) |
| A15-statefiles | FAIL | state entries:  |
| A16-SO_PEERCRED | PASS | SO_PEERCRED [pid,uid]=[1, 0] (expect [1, 0]: review finding 2 reproduced) |
| A16-SCM_CREDENTIALS | FAIL | reply creds=[] == one record uid/gid jarvis-state pid MainPID 0 |
| A16-state-sock | FAIL | state.sock reply creds=[] |
| A16-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A14-A16 | FAIL | step group exit 1 (see steps\20-A14-A16.out/.err) |
| A17 | NOT-RUN | not run: stopped at A14-16 |
| A20bc | NOT-RUN | not run: stopped at A14-16 |
| A18 | NOT-RUN | not run: stopped at A14-16 |
| A19 | NOT-RUN | not run: stopped at A14-16 |
| A20-21 | NOT-RUN | not run: stopped at A14-16 |
| A22 | NOT-RUN | not run: stopped at A14-16 |
| A23 | NOT-RUN | not run: stopped at A14-16 |
| A24 | NOT-RUN | not run: stopped at A14-16 |
| A25-27 | NOT-RUN | not run: stopped at A14-16 |
| A28 | NOT-RUN | not run: stopped at A14-16 |
| NOT-RUN-by-contract | NOT-RUN | HALT-absent refusal (D-T4 only); R1 with protocol-1 manifest (C-T7 only); SWEEP_PASS HALT-during-pass and publication races (B-T13, B-T27 only) |
| A29-guest-tar | PASS | guest log tar sha256 a447faed2bfbba932f032aed1f721c2b5629dbcabfe912cbdcaf20cb4c2ce801 verified on the host |
| A29-deleted | PASS | unregistervm --delete; still registered: False |
| A29-gateb2 | PASS | gateb2 state record byte-identical pre/post |
| A29-cleanbase | RECORDED | cleanbase showvminfo/listing diff (4 lines) in cleanbase-diff.txt: must be linked-clone media churn only (reviewer) |

FAIL count: 12
