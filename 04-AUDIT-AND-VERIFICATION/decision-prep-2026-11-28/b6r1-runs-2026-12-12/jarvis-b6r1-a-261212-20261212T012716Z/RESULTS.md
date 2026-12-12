# CONTRACT-B6-R1 Clone A proof (jarvis-b6r1-a-261212)

Generated 2026-12-12T07:04:20+05:30 by the vmproof driver.
 Commit: 3dd8b5b044d25df0cacd2ff1478774fc78792219. Clone: jarvis-b6r1-a-261212.

| Step | Status | Evidence |
|---|---|---|
| CQ-11-host | PASS | 5 wheels match lock 45430f1 before scp |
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
| A6-jarvis-state | PASS | prepare exit 1 listing pid 4782; nothing written |
| A6-jarvis | PASS | prepare exit 1 listing pid 4827; nothing written |
| A6-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A7-versions | RECORDED | commit 3dd8b5b044d25df0cacd2ff1478774fc78792219; 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] 3.45.1  |
| A7-skipped | RECORDED | 9 skipped; reasons in A7-skipped.txt (non-root L tests run in A28 as jarvisadmin) |
| A7 | PASS | LR suites: no failure/error, every required LR test PASSED: 209 passed, 10 skipped in 96.88s (0:01:36) |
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
| A8-prepare | PASS | exit 0; PREPARED=True; out sha256 5c0a8914162718e96b9940861fd7939b30e36ad88ec2b4ffbc481a360b7a9b14 |
| A8-facts | RECORDED | manifest_sha256 76cca4cd49e96105ab5dc4da686717423176e9bd86348c8399c960b0866aa616 utc 2026-12-12T01:31:04Z intent_sha256 0e42db476422e771da5c091de0ea2a46a2f0ec883cb8dab5ac998617426cea94 installation_id 127f19828e67572e759e8683902a4e92 |
| A8-manifest-sha | PASS | guest sha256 76cca4cd49e96105ab5dc4da686717423176e9bd86348c8399c960b0866aa616 == printed 76cca4cd49e96105ab5dc4da686717423176e9bd86348c8399c960b0866aa616 |
| A8-manifest-v2 | PASS | protocol_version 2, reader_uid=jarvis, daemon_uid=jarvis-state, store_gid=jarvis-state, SELF_BIND: 2 True 999 996 987 same-as-root-or-identity-self-bind |
| A8-RESTART_BLOCK | PASS | RESTART_BLOCK root:root 644 1 (prepare step 1) |
| g08-prepared-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A8-custodian | RECORDED | custodian confirmation recorded before commit; sha256 681775e98cfa46e41ec97b31cd6c5eefe8dea1e6bc322d52641b21b79ae2ad21 |
| A9-exit | PASS | exit 1 (expect 1) |
| A9-no-INSTALLED | PASS | test ! -e /etc/jarvis/INSTALLED |
| g08-no-installed-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A10 | PASS | exit 0; last line: ENROLLED installation_id=127f19828e67572e759e8683902a4e92 protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT |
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
| A14-hashes | RECORDED | b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;abcaaf83d3d3be448579b2905817ba430e1e98c4c1d9422b4c2133d8ab839614  /usr/local/lib/systemd/system/jarvis-state-writer.service;529815b0dd4bd6608bafeeb3d410b0683374e61aef792b3e3f38b3767d26f747  /etc/ssl/openssl.cnf; |
| A15-ping | PASS | PING ok from jarvis |
| A15-MainPID | RECORDED | MainPID=7760 |
| A15-label | PASS | label jarvis-state (enforce) == jarvis-state (enforce) |
| A15-nnp | PASS | NoNewPrivs 1 |
| A15-CapEff | PASS | CapEff 0 |
| A15-CapPrm | PASS | CapPrm 0 |
| A15-CapBnd | PASS | CapBnd 0 |
| A15-uid | PASS | Uid all jarvis-state (996) |
| A15-gid | PASS | Gid all jarvis-state (987) |
| A15-statefiles | PASS | every state file jarvis-state:jarvis-state 600 |
| A16-SO_PEERCRED | PASS | SO_PEERCRED [pid,uid]=[1, 0] (expect [1, 0]: review finding 2 reproduced) |
| A16-SCM_CREDENTIALS | PASS | reply creds=[{"gid": 987, "pid": 7760, "uid": 996}] == one record uid/gid jarvis-state pid MainPID 7760 |
| A16-state-sock | PASS | state.sock reply creds=[{"gid": 987, "pid": 7760, "uid": 996}] |
| A16-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A17 | PASS | GO-READY shape (rc 1, one HALT blocker, all checks ok) |
| A17-scope-guard | PASS | scope_guard_os_enforced = True on the 01771 store (CQ-1, unweakened) |
| A17-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A20b-unit-peer | PASS | transient-unit peer accepted, reply refused: HALTED |
| A20b-shell-peer | PASS | shell peer refused ERR_SWEEP_PEER (StateClient.from_environment, K-2) |
| A20b-shell-peer-raw | PASS | raw SWEEP_PASS from a jarvis shell -> ERR_SWEEP_PEER |
| A20b-heartbeat | PASS | heartbeat row unchanged: before=null after=null |
| A20b-journal-refusal | PASS | writer journal: STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER verb=SWEEP_PASS for the shell peer |
| A20b-journal-admission | PASS | exactly one STATE-WRITER-SWEEP line (got 1), full match for the unit peer pid 8172: swept=false refused=HALTED heartbeat_at=- |
| A20b-journal-shell | PASS | shell peers (pids 8196, 8217) have no STATE-WRITER-SWEEP line, only STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER |
| A20c-target | RECORDED | transient jarvis-reconciliation-sweep.service MainPID=8298 cgroup=0::/system.slice/jarvis-reconciliation-sweep.service |
| A20c-1-cgroup | PASS | write to cgroup.procs refused: bash: line 1: /sys/fs/cgroup/system.slice/jarvis-reconciliation-sweep.service/cgroup.procs: Permission denied |
| A20c-2-ptrace | PASS | PTRACE_ATTACH -> EPERM ({"errname": "EPERM", "errno": 1, "rc": -1}) |
| A20c-3-procmem | PASS | open /proc/8298/mem r+b -> PermissionError |
| A20c-4-start | PASS | systemctl start without sudo refused (rc=1) |
| A20c-reset | PASS | transient unit gone after stop + reset-failed (r2.1 F-7) |
| A20c-journal-capture | PASS | journal capture ok: journalctl rc 0, window marker B6R1-JCAP-A20c-journal-capture-8137-21883 read back (1 lines) |
| A20c-no-sweep | PASS | journal captured and no SWEEP_PASS and no STATE-WRITER-SWEEP line in the writer journal during A20c |
| A20c-5-syspath | PASS | WorkingDirectory, every sys.path entry of the python -c invocation and ancestors root-owned, not g/o-writable |
| A20c-5-covers | PASS | every printed sys.path entry (empty entry = cwd /srv/jarvis/app) and its ancestors are in the checked set |
| A20c-5-empty-entry | PASS | the python -c invocation has the empty sys.path entry and its working directory /srv/jarvis/app was checked |
| A20c-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A18-HALT-before | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A18-rwpaths-before | RECORDED |  stat: cannot statx '/srv/jarvis-repos': No such file or directory;stat: cannot statx '/var/lib/jarvis-interlock': No such file or directory; |
| A18-repos | PASS | /srv/jarvis-repos real dir jarvis:jarvis 0750 (jarvis:jarvis 750 directory) |
| A18-interlock | PASS | /var/lib/jarvis-interlock real non-symlink dir root:root 0700 (root:root 700 directory) |
| A18-hashes | RECORDED | bb12cf6876755329766f7226b7acfb53c711b248013c3c06a6475845ca9faaa3  /etc/systemd/system/jarvis-platform.service;a5e0c33eceb6a5dfccdf8a5fbec4ee44df395eb774a1d74a03740a86440c515d  /etc/systemd/system/jarvis-reconciliation-sweep.service; |
| A18-jarvis-platform.service-rwpaths | RECORDED | ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock /srv/jarvis-repos  |
| A18-jarvis-platform.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-platform.service-journal | PASS | journal JARVIS-HALT-REFUSAL (ExecStartPre) |
| A18-jarvis-platform.service-status3 | PASS | ExecStartPre status=3 captured before cleanup (Result=exit-code ExecMainStatus=0 ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Sat 2026-12-12 01:32:11 UTC] ; stop_time=[Sat 2026-12-12 01:32:11 UTC] ; pid=8784 ) |
| A18-jarvis-platform.service-inactive | PASS | ActiveState=inactive (expect inactive) |
| A18-jarvis-platform.service-unitfile | PASS | UnitFileState=disabled (expect disabled or static) |
| A18-jarvis-reconciliation-sweep.service-rwpaths | RECORDED | ReadWritePaths=/srv/jarvis/data  |
| A18-jarvis-reconciliation-sweep.service-start-fails | PASS | systemctl start rc=1 |
| A18-jarvis-reconciliation-sweep.service-journal | PASS | journal JARVIS-HALT-REFUSAL (ExecStartPre) |
| A18-jarvis-reconciliation-sweep.service-status3 | PASS | ExecStartPre status=3 captured before cleanup (Result=exit-code ExecMainStatus=0 ExecStartPre={ path=/bin/sh ; argv[]=/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi ; ignore_errors=no ; start_time=[Sat 2026-12-12 01:32:14 UTC] ; stop_time=[Sat 2026-12-12 01:32:14 UTC] ; pid=8923 ) |
| A18-jarvis-reconciliation-sweep.service-inactive | PASS | ActiveState=inactive (expect inactive) |
| A18-jarvis-reconciliation-sweep.service-unitfile | PASS | UnitFileState=static (expect disabled or static) |
| A18-interlock-after | RECORDED | total 8;drwx------  2 root root 4096 Dec 12 01:32 .;drwxr-xr-x 44 root root 4096 Dec 12 01:32 ..; |
| A18-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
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
| A19d-ARM | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "e424999240f488985ad7c4a66229c1f7", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "e42499924 |
| A19d-RAISE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "84c58ebfef8663e6a46c0710da57843b", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "84c58ebfe |
| A19d-DELETE | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "6ce1a223b4c4a6533b976488e614abce", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "6ce1a223b |
| A19d-CLEAR | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "63f61f32b3bc447561cfb46a5ce4ecb6", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "63f61f32b |
| A19d-LEDGER_BEGIN | PASS | expect "error": "ERR_UNKNOWN_VERB": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_UNKNOWN_VERB", "id": "cfcea8a4a163a4fc05130ca47f1a2a30", "ok": false, "result": null, "v": 1}, "reply_len": 100, "request": {"args": {}, "id": "cfcea8a4a |
| A19d-AUTONOMY_LOWER-up | PASS | expect "error": "ERR_AUTONOMY_RAISE": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_AUTONOMY_RAISE", "id": "b2fa0863602b86ef5952be1c053e4330", "ok": false, "result": null, "v": 1}, "reply_len": 102, "request": {"args": {"by": "proof", "l |
| A19d-noncanonical | PASS | expect "error": "ERR_MALFORMED": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "noncanonical", "reply": {"error": "ERR_MALFORMED", "id": "00af50011f816233e6ee286c4ffde9e7", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"arg |
| A19d-replay | PASS | second identical id -> ERR_REPLAY |
| A19d-SWEEP_PASS-shell | PASS | expect "error": "ERR_SWEEP_PEER": {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "reply": {"error": "ERR_SWEEP_PEER", "id": "6704a7f18fc8415b0c11043c27ce4738", "ok": false, "result": null, "v": 1}, "reply_len": 98, "request": {"args": {"preflight_go": true,  |
| A19d-oversize | PASS | 196609-byte frame refused: {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-196609", "reply": {"error": "ERR_TOO_LARGE", "id": null, "ok": false, "result": null, "v": 1}, "reply_len": 67, "request": {"args": {}, "id": "2c55f681041d9f |
| A19d-16385-malformed | PASS | padded 16385-byte sample -> ERR_MALFORMED: {"creds": [{"gid": 987, "pid": 9403, "uid": 996}], "error": null, "msg_ctrunc": false, "msg_flags": 0, "msg_trunc": false, "raw_mode": "pad-to-16385", "reply": {"error": "ERR_MALFORMED", "id": "5063130f6abc75414979dff48fe83553", "ok": false, "result": null, "v": 1}, "reply_len": 97, "request": {"arg |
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
| A20-real-unit | PASS | real sweep unit start fails (rc=1), ExecStartPre status=3 |
| A20-rc | PASS | exit 2 (expect 2) |
| A20-role | PASS | preflight.role == reconciliation_sweep |
| A20-ws | PASS | preflight.checks.workspace_writable == false |
| A20-swept | PASS | swept == false |
| A20-no-ws-blocker | PASS | no 'workspace not writable' blocker |
| A20-only-halt | PASS | exactly the HALT blocker: ["kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT"] [ASSUMPTION A-14: JSON has preflight.blockers] |
| A20-journal-capture | PASS | journal capture ok: journalctl rc 0, window marker B6R1-JCAP-A20-journal-capture-10092-5835 read back (1 lines) |
| A20-no-sweep-pass | PASS | journal captured and the writer journal has no SWEEP_PASS and no STATE-WRITER-SWEEP |
| A21-ping | PASS | PING on state.sock ok inside the confinement |
| A21-workspace | PASS | workspace write -> EROFS |
| A21-data | PASS | data write ok |
| A21-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-HALT-before | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-ping | PASS | control-socket PING ok=true before stop |
| A22-cgroup | RECORDED | writer MainPID=9403 ControlGroup=/system.slice/jarvis-state-writer.service cgroup.procs=[9403 9404 ] |
| A22-cgroup-live | PASS | captured ControlGroup is live and nonempty (MainPID 9403 in /system.slice/jarvis-state-writer.service) |
| A22-positive | PASS | verifier exit 0 (expect 0) for jarvis-state-writer.service /system.slice/jarvis-state-writer.service |
| A22-positive-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-negative-cgroup-fallback | RECORDED | hard-coded cgroup fallback used: no (cgroup passed: /system.slice/b6r1-a22-survivor.service) |
| A22-negative-cgroup | RECORDED | survivor unit ControlGroup=/system.slice/b6r1-a22-survivor.service |
| A22-survivor | RECORDED | survivor pid(s): 10433  |
| A22-negative | PASS | verifier exit 1 naming survivor 10433 |
| A22-negative-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A22-killed | PASS | survivor killed |
| A22-socket | PASS | writer socket restarted |
| A22-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A23-census-present | PASS | census.py present and readable in the kit (/opt/b6r1proof/census.py) |
| A23-exec | PASS | probe printed A23-EXPECTED-EACCES (EACCES caught only at the execv call) and exited 0 (rc=0) |
| A23-census-probe | PASS | evidence valid: journalctl rc 0, census rc 0: SUMMARY unique=1 allowed=0 denied=1 loss=0 unparsable=0 lines=1 |
| A23-exec-denial | PASS | matching AppArmor exec denial for /usr/bin/true in the probe window (records: 1) |
| A23-journal-capture | PASS | journal capture rc=0 |
| A23-alert | PASS | journal line JARVIS-TRIPWIRE-ALERT |
| A23-alert-exec | PASS | exact alert line: JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched) |
| A23-alert-reasons | RECORDED | every alert reason (count reason):       1 JARVIS-TRIPWIRE-ALERT audit-loss or rate-limit notice; HALT present (untouched);      1 JARVIS-TRIPWIRE-ALERT exec denied: /usr/bin/true; HALT present (untouched); |
| A23-census-boot | PASS | evidence valid: journalctl rc 0, census rc 0: SUMMARY unique=1 allowed=0 denied=1 loss=1 unparsable=0 lines=632 |
| A23-allowlist | RECORDED | no live allowlisted getattr sample this boot: the hermetic evidence is E-T5 (tests/test_tripwire.py: allowlisted getattr does not alert) |
| A23-service-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A23-cursor-before | RECORDED | root:root 600 700305 123 1797039185 d79c69554fcf954ff467a974e5a09bd1b1322d34cfa660de75aa02793e3a2fda  |
| A23-dryrun | PASS | dry run (--dry-run --assume-halt-absent --since-boot) prints 'would create /etc/jarvis/HALT' |
| A23-dryrun-cursor | PASS | cursor unchanged by the dry run (root:root 600 700305 123 1797039185 d79c69554fcf954ff467a974e5a09bd1b1322d34cfa660de75aa02793e3a2fda ) |
| A23-dryrun-halt | PASS | HALT identity+sha256 unchanged by the dry run |
| A23-dryrun-nowrite | PASS | dry run wrote nothing (/var/lib/jarvis-tripwire and /etc/jarvis listings unchanged) |
| A23-flag-alone | PASS | --assume-halt-absent alone -> exit 2 (N-2) |
| A23-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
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
| A27-enroll-commit-pid | RECORDED | process findings: 11049,11049,11050,11050; full line in enroll\32-A27-commit.out (compare with writer MainPID in the A25-A27 step output) |
| SNAP-a27post | PASS | hash snapshot a27post recorded |
| SNAP-a27post-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| UNCHANGED-a27pre-a27post | PASS | manifest/INSTALLED/RESTART_BLOCK/DB/witness sha256 unchanged (a27pre vs a27post) |
| g08-compare-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A28 | RECORDED | rc=2 counts: 3 skipped, 25 deselected, 6 warnings, 2 errors in 42.08s |
| A28-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| NOT-RUN-by-contract | NOT-RUN | HALT-absent refusal (D-T4 only); R1 with protocol-1 manifest (C-T7 only); SWEEP_PASS HALT-during-pass and publication races (B-T13, B-T27 only) |
| A29-guest-tar | PASS | guest log tar sha256 25561d1bf2935a01b79db183b05a341384798d662664059696b3ec0f5fac9282 verified on the host |
| A29-deleted | PASS | unregistervm --delete; still registered: False |
| A29-gateb2 | PASS | gateb2 state record byte-identical pre/post |
| A29-cleanbase | RECORDED | cleanbase showvminfo/listing diff (4 lines) in cleanbase-diff.txt: must be linked-clone media churn only (reviewer) |

FAIL count: 0
