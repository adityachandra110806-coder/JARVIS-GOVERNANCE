# CONTRACT-B6-R1 Clone B V9 proof (jarvis-b6r1-v9-261212, Owner Decision 50)

Generated 2026-12-12T10:24:45+05:30 by the vmproof driver.
 Commit: 3dd8b5b044d25df0cacd2ff1478774fc78792219. Clone: jarvis-b6r1-v9-261212.

| Step | Status | Evidence |
|---|---|---|
| V9-pre-record | RECORDED | HP record sha256 4d5704b39c6c4f23d445a32abcde3ecbd6aa3f9f86875617d191de7b91cff7a0 |
| H3 | PASS | app.tar sha256 3af70b98cefa6083715ba268efb140014abc0752038479cb7677f451e71d2d51 equal on host and guest |
| V9-pre-host | PASS | showvminfo name == jarvis-b6r1-v9-261212 |
| V9-pre-marker | PASS | guest marker = jarvis-b6r1-v9-261212 |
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
| V9-A8-prepare | PASS | exit 0 |
| A8-manifest-sha | PASS | guest sha256 a02b5a8a134b51a3077f3fe0a0a50f29dcc6a5cb34366942fdf3443b121e422f == printed a02b5a8a134b51a3077f3fe0a0a50f29dcc6a5cb34366942fdf3443b121e422f |
| A8-manifest-v2 | PASS | protocol_version 2, reader_uid=jarvis, daemon_uid=jarvis-state, store_gid=jarvis-state, SELF_BIND: 2 True 999 996 987 same-as-root-or-identity-self-bind |
| A8-RESTART_BLOCK | PASS | RESTART_BLOCK root:root 644 1 (prepare step 1) |
| g08-prepared-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| V9-0-custodian | RECORDED | custodian confirmation sha256 5dfd9d02a458e47b1c5acddb903cf1d5ded253963cb3fff15bc202050869c89f |
| V9-A10 | PASS | exit 0; last line: ENROLLED installation_id=f14d6a01be31fcd8312e48d102df939a protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT |
| A10-INSTALLED | PASS | INSTALLED present |
| A10-RESTART_BLOCK | PASS | RESTART_BLOCK present |
| g08-enrolled-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A11 | PASS | store root:jarvis-state 1771; db root:jarvis-state 660 1; witness jarvis-state:jarvis-state 640 1; sidecars ok; nothing else |
| A11-sidecars | RECORDED | no -wal/-shm present |
| A11-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| A14-block | PASS | Stage 5c block rc=0 |
| A14-verify-clean | PASS | systemd-analyze verify: no warning naming a jarvis unit [ASSUMPTION A-12] |
| A14-rundir | PASS | /run/jarvis-state root:root 755 directory |
| A14-control | PASS | control.sock jarvis-state:jarvis 660 socket |
| A14-state | PASS | state.sock jarvis-state:jarvis 660 socket |
| A14-not-enabled | PASS | socket not enabled (disabled) |
| A14-hashes | RECORDED | b8a27fcdd54c832954d4381e854bd628cc10af745f537c366b5dc168b5d2047e  /etc/apparmor.d/jarvis-state;c5cdfb56ef776fa938e6ecb3fc010b3a3c9287aed8311d67a4adaded8d17791d  /usr/local/lib/systemd/system/jarvis-state-writer.socket;abcaaf83d3d3be448579b2905817ba430e1e98c4c1d9422b4c2133d8ab839614  /usr/local/lib/systemd/system/jarvis-state-writer.service;529815b0dd4bd6608bafeeb3d410b0683374e61aef792b3e3f38b3767d26f747  /etc/ssl/openssl.cnf; |
| A15-ping | PASS | PING ok from jarvis |
| A15-MainPID | RECORDED | MainPID=4592 |
| A15-label | PASS | label jarvis-state (enforce) == jarvis-state (enforce) |
| A15-nnp | PASS | NoNewPrivs 1 |
| A15-CapEff | PASS | CapEff 0 |
| A15-CapPrm | PASS | CapPrm 0 |
| A15-CapBnd | PASS | CapBnd 0 |
| A15-uid | PASS | Uid all jarvis-state (996) |
| A15-gid | PASS | Gid all jarvis-state (987) |
| A15-statefiles | PASS | every state file jarvis-state:jarvis-state 600 |
| A16-SO_PEERCRED | PASS | SO_PEERCRED [pid,uid]=[1, 0] (expect [1, 0]: review finding 2 reproduced) |
| A16-SCM_CREDENTIALS | PASS | reply creds=[{"gid": 987, "pid": 4592, "uid": 996}] == one record uid/gid jarvis-state pid MainPID 4592 |
| A16-state-sock | PASS | state.sock reply creds=[{"gid": 987, "pid": 4592, "uid": 996}] |
| A16-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| SNAP-v9r0 | PASS | hash snapshot v9r0 recorded |
| SNAP-v9r0-RESTART_BLOCK | RECORDED | 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| g08-snapshot-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| V9-0-R0 | RECORDED | R0 = 36599fe62b92df0a5d59dcac5fbf84e7b48e265780b0dad949c59cbdf3475636 |
| V9-1-verify | PASS | systemd-analyze verify rc=0, no warning naming a jarvis unit [ASSUMPTION A-12] |
| V9-1-timer | PASS | timer not enabled (disabled) |
| V9-1-timer-inactive | PASS | timer not active (inactive) |
| V9-1-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| V9-2 | PASS | GO-READY shape (rc 1, one HALT blocker, all checks ok) |
| V9-2-scope-guard | PASS | scope_guard_os_enforced = True on the 01771 store (CQ-1, unweakened) |
| V9-2-HALT | PASS | HALT identity+sha256 == H0 (root:root 644 1 919039 0 regular empty file e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 ) |
| V9-3-auth | RECORDED | Decision 50 release on jarvis-b6r1-v9-261212 (HP record names this clone); old writer MainPID=4592 |
| V9-3-halt-absent | PASS | HALT removed by the proof script (Decision 50) |
| V9-3-auth | PASS | reply authenticated: one SCM_CREDENTIALS record pid=5472 (new MainPID) uid/gid jarvis-state |
| V9-3-writer_latched | PASS | writer_latched false from the authenticated fresh writer |
| V9-3-RESTART_BLOCK | PASS | RESTART_BLOCK present, sha256 == R0 (CQ-4) |
| V9-3-interlock | UNVERIFIED | restart-interlock service enforcement (interlock not installed) |
| V9-4 | PASS | preflight GO (rc 0, every check ok, no blockers) |
| V9-5-rc | PASS | sweep unit start rc=0 (expect 0) |
| V9-5-swept | PASS | sweep JSON "swept": true |
| V9-5-sweep-pid | RECORDED | sweep PID from the unit's own swept:true line: _PID=5584 (ExecMainPID after exit: 0) |
| V9-5-journal | PASS | exactly one full-match STATE-WRITER-SWEEP peer_uid=999 peer_pid=5584 (sweep PID from its swept:true line) cgroup=0::/system.slice/jarvis-reconciliation-sweep.service swept=true refused=- heartbeat_at=<float> |
| V9-5-no-writer-refusal | PASS | no STATE-WRITER-REFUSAL/INTERNAL/FATAL line during the pass |
| V9-5-generation | PASS | heartbeat generation before=null after=0 (fresh row -> 0, existing -> +1) |
| V9-5-last_swept_at | PASS | last_swept_at=1797051261.911547 within [1797051258-5, 1797051263+5] (journal window of the pass) |
| V9-5-admissible | PASS | _heartbeat_admissible(now, row) == true (persistent_guards.py:481, read as jarvis-state) |
| V9-5-journal-heartbeat | PASS | journal heartbeat_at=1797051261.911547 == stored last_swept_at=1797051261.911547 |
| V9-6-rate | PASS | second start at once -> ERR_SWEEP_RATE |
| V9-6-unchanged | PASS | heartbeat row unchanged by the refused pass |
| V9-6-shell | PASS | jarvis shell SWEEP_PASS via StateClient.from_environment -> ERR_SWEEP_PEER (K-2) |
| V9-6-shell-raw | PASS | raw SWEEP_PASS from a jarvis shell -> ERR_SWEEP_PEER (independent of the client) |
| V9-7-dispatched | PASS | "dispatched": false |
| V9-7-refused | PASS | "refused": "F108_NOT_AVAILABLE_IN_R1" (K-3) |
| V9-7-code | PASS | "code": "F108_NOT_AVAILABLE_IN_R1" |
| V9-7-codex-line | PASS | preflight in the same run reported codex disabled (V9-4 'codex dispatch: DISABLED') |
| V9-7-ledger-args | RECORDED | LEDGER_LOOKUP args (MissionRunner key: step_id_for + step_payload): {"mission_id":"mis_KBGRNQ0K9A","step_id":"v9-7-codex-disabled-probe","payload":{"step_id":"v9-7-codex-disabled-probe","action":"codex_task","description":"V9-7 Codex-disabled probe (CONTRACT-B6-R1 7.3)","service":null,"write_paths":[],"args":null}} |
| V9-7-ledger | PASS | LEDGER_LOOKUP result null (A-10 resolved: MissionRunner's own ledger key) |
| V9-7-no-intent | PASS | no new audit row (AUDIT_READ_RECENT identical before/after) |
| V9-8-HALT | PASS | HALT root:root 644 1 |
| V9-8-preflight | PASS | GO-READY shape (rc 1, one HALT blocker, all checks ok) |
| V9-8-sweep | PASS | sweep start fails (rc=1), ExecStartPre status=3 |
| V9-8-RESTART_BLOCK | PASS | RESTART_BLOCK sha256 == R0 |
| V9-3-8-trap | RECORDED | TRAP/HALT re-asserted: root:root 644 1 regular empty file (exit status was 0) |
| V9-halt-recheck | PASS | controller sees HALT -rw-r--r-- 1 0 0 0 Dec 12 04:54 /etc/jarvis/HALT |
| V9-interlock | UNVERIFIED | restart-interlock service enforcement (CQ-4) |
| A29-guest-tar | PASS | guest log tar sha256 1ec4f3c9f801a4c337af638909e1966fb1a65275077284aa1cc029aec6ee1e3f verified on the host |
| A29-deleted | PASS | unregistervm --delete; still registered: False |
| A29-gateb2 | PASS | gateb2 state record byte-identical pre/post |
| A29-cleanbase | RECORDED | cleanbase showvminfo/listing diff (4 lines) in cleanbase-diff.txt: must be linked-clone media churn only (reviewer) |

FAIL count: 0
