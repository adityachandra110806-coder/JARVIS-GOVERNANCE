# RESULT: interlock v2 contract r3.0 + runbook (contract/runbook fixer)

Status: DONE 2026-12-12. No push, no merge, master untouched, no VM.

Sources: D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r1-RULING.md (governs), DESIGN-interlock-v2.md §6/§10, PORTMAP-interlock-v2.md, OWNER-DECISIONS-2026-12-10.md Decision 59 outcome.

## 1. Contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md -> revision 3.0
- backup: D:\jarvis-work\blockers\CONTRACT-B6-R1.md.bak-r30, sha256 bcfb2a544030d77cb59518f37b71ef99dc0c9eaf2604ba8454db466f0bd7cf11 (the r2.9 original)
- r3.0 sha256 45c2d1fcb62abd57dba558ae9e5002c77070dcee9eccbb0c048abc4fd0a80f74 ; LF, no BOM; 212 insertions / 33 deletions vs r2.9
- Texts were extracted from the ruling by script (never retyped): scratchpad ilk\ruling_texts.py, edit_contract.py, verify_contract.py
- Sections changed:
  - header: revision 3.0; r3.0 authority line (Decisions 58, 59; ruling)
  - r3.0 change log (cites COUNCIL-b6r1-interlock-v2-r1, Decisions 58/59)
  - §0: R-17 (r2) replaced by R-17 (r3.0) [exact]; new rows CQ-4 (r3.0) [exact] and S-8/BF-e (r3.0) [exact]; R-7 pointer
  - §1.2: rows for /var/lib/jarvis-interlock and /var/lib/jarvis-clean-exit
  - §2: W21 (r2) replaced by W21 (r3.0) [exact]
  - §4.4 C8(d): operative check kept through the last *.d/ path; rationale replaced [exact]
  - §6 preamble: overlap table and waves (WP-I owns interlock files/text)
  - §6 WP-D: "Layout v2 incompatibility" README requirement retired; death-check ownership withdrawn; D-T27 replaced (protocol-2 acceptance + protocol-1 refusal, C8 controls retained in D-T9, death-check LF hash pin updated); PASS line
  - §6 WP-I (new): S-8 text [exact]; Conditions 1-4 verbatim (35 ruling lines 16-50, one "> " added); Decision 59 outcome with the Q-12 record text [exact]; test/PASS rules
  - §7.2: A27i-0–2, 3–4, 5–6, 7–8, 9 rows [exact evidence] after A27, before A28; Condition 6 placement paragraph [exact]; Clone A R0 defined; A29 archives A27i; NOT RUN list
  - §7.3: V9-1 (+ exact V9-1 sentence), V9-3 UNVERIFIED wording replaced, new V9-3-interlock row [full exact text], V9-8 (+ exact V9-8 sentence), V9 proof rules paragraph [exact]
  - §8: header; 8.3 Stage 5b note [exact 5b/9i]; 8.6 Restart=no note [exact Q-12 record]; new 8.6a Stage 9i [exact 5b/9i]; 8.8 Stage 12 [exact]; 8.10 Stage 13/15 [exact]
  - §9.1 r3.0 ruled; §9.2 item 5 [exact], item 13 [exact], new items 20 (Condition 2 limit, exact), 21 (DISSENT/RISKS, exact), 22 (systemd 255 / NO_TRANSPORT); §9.3; §9.4 WP-I; footer revision 3.0

### Contract byte-compare (ruling exact text vs contract, "> " stripped)
```
PASS  CQ-4 (r3.0)                  occurrences=1  (§0 row)
PASS  R-17 (r3.0)                  occurrences=1  (§0 row)
PASS  S-8/BF-e (r3.0)              occurrences=2  (§0 row + §6 WP-I)
PASS  W21 (r3.0)                   occurrences=1  (§2)
PASS  C8(d) rationale              occurrences=1  (§4.4)
PASS  §9.2 item 5                  occurrences=1  (§9.2)
PASS  §9.2 item 13                 occurrences=1  (§9.2)
PASS  README sentence              occurrences=2  (§6 WP-D, WP-I)
PASS  refusal line                 occurrences=1  (§6 WP-I)
PASS  ini precommands              occurrences=1  (§6 WP-I (quoted))
PASS  Stage 5b/9i text             occurrences=2  (§8.3, §8.6a)
PASS  Stage 12 text                occurrences=1  (§8.8)
PASS  Stage 13/15 text             occurrences=1  (§8.10)
PASS  Cond 6 placement             occurrences=1  (§7.2)
PASS  V9-3-interlock text          occurrences=1  (§7.3 row)
PASS  V9-1 sentence                occurrences=2  (§7.3 V9-1)
PASS  V9-8 sentence                occurrences=2  (§7.3 V9-8)
PASS  V9 proof rules               occurrences=1  (§7.3)
PASS  Q-12 record text             occurrences=2  (§6 WP-I, §8.6)
PASS  Cond 2 tail                  occurrences=2  (§9.2 item 20)
PASS  Dissent                      occurrences=1  (§9.2 item 21)
PASS  A27i‑0–2 evidence            occurrences=1  (§7.2 row)
PASS  A27i‑3–4 evidence            occurrences=1  (§7.2 row)
PASS  A27i‑5–6 evidence            occurrences=1  (§7.2 row)
PASS  A27i‑7–8 evidence            occurrences=1  (§7.2 row)
PASS  A27i‑9 evidence              occurrences=1  (§7.2 row)
PASS  Conditions 1-4 block        35 lines, at contract line [1457]
PASS  Conditions 1-4 stripped == ruling lines 16-50
revision: ['Status: CONTRACT **revision 3.0** (design only; r2.1-r3.0 change logs follow the r2 log). r1 written 2026-12-11; r2 written 2026-12-11 by the same read-only Opus'] | footer: END OF CONTRACT revision 3.0 (complete; not PARTIAL).
ALL PASS
```

## 2. Runbook 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md (worktree D:\jarvis-work\b6r1\final, branch b6r1/integration-final)
- Commits (only this file staged, by explicit path): 8de21fb (main change, 459+/3-), 8853ff1 (env-check alignment with the code agent's restart-block-check injection list, 2+/1-)
- Diff summary:
  - Stage 2 table: rows for /var/lib/jarvis-interlock, /var/lib/jarvis-clean-exit, /usr/local/libexec helpers, /var/lib/jarvis-interlock-archive
  - Stage 5b: interlock sentence now cites C8(d) and Stage 9i (README "Layout v2 incompatibility" pointer removed); Council 5b/9i text [exact]
  - Stage 9: blockquote note "Restart=no while the restart interlock is installed" (Decision 59; Q-12 record text exact); unit of record byte-identical
  - NEW Stage 9i (between Stage 9 and 9b): STOP box (UNVERIFIED until A27i/V9-3-interlock), what it is (README sentence, ini precommands, refusal line exact), limits, Council install rule [exact], one root bash block: flags + enrollment + unit present; quiescence (no jobs, no alert instances); no residue (C8(d) paths + drop-in search dirs, empty record dir, empty marker dir); env files (reserved/manager/injection names); source hashes vs review record (placeholders REPLACE_WITH_REVIEWED_SHA256 for 4 files; maintenance helper pinned c44a39ce...); custody of ancestors; install maintenance helper first, B6 verified_flag for HALT+RESTART_BLOCK, restart-block-check must exit 4; mount/ACL policy; daemon-reload, systemd-analyze verify, DropInPaths, Restart=no, OnFailure, ExecStartPreEx order + privileged flags, ExecStopPostEx --post-stop, Environment == drop-in, ReadWritePaths has marker dir; activation unchanged; flags unchanged (stat+sha256 before/after). Marked UNVERIFIED (never run on a host).
  - Stage 12: interlock failure-handler drain loop inserted after the platform stop (before sweep/writer stop); new "Restart interlock during a restore" section: Council Stage 12 text [exact], uninstall block (HALT + inhibit, drained jobs/alert/transport, archive with mktemp names into /var/lib/jarvis-interlock-archive, top-level moves only, inventory + sha256, remove files, reload, no-follow absence check of C8(d) paths and drop-in dirs), then exact RESTART_BLOCK, verify VERIFIED, Step 5, reinstall via Stage 9i.
  - Stage 13 test 1: with the interlock installed, require no JARVIS-RESTART-BLOCK-REFUSAL, then reset-failed (Restart=no leaves the unit failed); prose: correlated REFUSED_START, no admission, no TRIP, records/flags unchanged
  - Stage 15: Council 13/15 text [exact] + placement in the numbered list; no HP release command
- Runbook byte-compare:
```
PASS  Stage 5b/9i text     occurrences=2
PASS  Stage 12 text        occurrences=1
PASS  Stage 13/15 text     occurrences=1
PASS  README sentence      occurrences=1
PASS  refusal line         occurrences=1
PASS  ini precommands      occurrences=1
PASS  Q-12 record text     occurrences=1
bash blocks extracted: 11
ALL PASS
```
- Checks: all 11 bash blocks of Stages 9i/12/13 pass bash -n; all 10 embedded Python heredocs compile; LF, no BOM.
- Tests (from 01-CORE-ENGINE): tests\test_deploy_runbook_sync.py + tests\test_dev_requirements_parity.py: 34 passed (after each commit). Also tests\platform\deploy\test_wsl_deploy_w8_w9.py + tests\platform\tools1\test_containment_linux_p4.py: 54 passed, 4 skipped.

## 3. Coordination
- D:\jarvis-work\blockers\RUNBOOK-TEXT-interlock-v2.md: absent at finish (checked: False) - no DEPLOY-SYNC text requested.
- cp0708 README NOT touched: the code agent is editing deploy/cp0708 (drop-in, alert unit, restart-block-check modified in the worktree) and the README's "Layout v2 incompatibility" paragraph is pinned by the D-T27 README test it is rewriting. Required README sentence (Condition 1, exact): "The cp0708 layout-v2 restart interlock guards `jarvis-platform.service` only." plus retire jarvis-daemon.service.
- Runbook assumptions checked against the code agent's working-tree files: maintenance helper at /usr/local/libexec/jarvis-safety-maintenance (loaded by restart-block-check), exit 4/0/1, marker Environment=JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-clean-exit + ReadWritePaths, ExecStopPost --post-stop, Restart=no, alert unit path. If the reviewed candidate changes any of these, Stage 9i/12 must be re-aligned.
---

## r2 section: COUNCIL-b6r1-interlock-v2-r2 (contract r3.1 + runbook), 2026-12-12

### Contract -> revision 3.1
- backup: D:\jarvis-work\blockers\CONTRACT-B6-R1.md.bak-r31 sha256 45c2d1fcb62abd57dba558ae9e5002c77070dcee9eccbb0c048abc4fd0a80f74 (== r3.0)
- r3.1 sha256 5991e6d8ee1529cf5d512954720c307ec5569c57bd9b7df659b0a6e09a449b1b ; LF, no BOM. Scripts: scratchpad ilk\ruling2_texts.py, edit_contract_r31.py, verify_r2.py
- Changed: header/footer 3.1 + r3.1 authority; r3.1 change log; §6 WP-I (note marking the superseded r1 Condition 4 sandbox paragraph (TRIP-child/writer/recovery/transport requirements kept) and r1 Condition 3 action-order sentences; new "r3.1 amendments" block: C1 sandbox + [Service] ini + Linux-root test + pin policy, C2 inventory, C3 [Unit] ini + stop ordering, C5 action order, C7 restart-block UID / admission wording / shared alert instance); §7.2 (Linux gates C8 after proof prerequisites and in A7; the five r3.0 A27i rows replaced by one pointer row; A27i block replaced by C4 scope + 4-row location table, C6 A27i-6c, C7 A27i-8 overlap, C2 inventory rule, C3 stop-order probe target + requirement, C1 alert evidence, Clone A R0 kept; NOT RUN wording); §7.3 V9-3-interlock and V9-8 (C2 inventory, C4 no fixture in V9); §8.6 C3 stop text; §8.6a C1 sandbox + effective-property/no-writer-dependency check, C2 inventory, C7 status; §8.8 C4 IN_STAGE12 text + C7 Stage 12 text; §8.9 note for test 1; §9.1 r3.1 ruled; §9.2 items 23-25 (DISSENT/RISKS exact).
- Expected r3.0 byte-compare changes: the r1 Condition 6 placement paragraph and the five r3.0 A27i rows are no longer present (replaced as ruled by r2 Condition 4); every other r1 exact text is still present.

```
PASS  C1 sandbox                         occurrences=2
PASS  C1 [Service] ini                   occurrences=1
PASS  C1 Linux-root test                 occurrences=1
PASS  C1 pin policy                      occurrences=1
PASS  C2 inventory                       occurrences=2
PASS  C3 [Unit] ini                      occurrences=1
PASS  C3 stop ordering                   occurrences=2
PASS  C3 probe intro                     occurrences=1
PASS  C3 probe ini                       occurrences=1
PASS  C3 probe text                      occurrences=1
PASS  C4 scope                           occurrences=1
PASS  C4 table                           occurrences=1
PASS  C4 Stage 12                        occurrences=1
PASS  C5 action order                    occurrences=1
PASS  C6 A27i-6c                         occurrences=1
PASS  C7 Stage 12                        occurrences=1
PASS  C7 restart-block                   occurrences=1
PASS  C7 admission                       occurrences=1
PASS  C7 status                          occurrences=3
PASS  C7 shared/overlap                  occurrences=2
PASS  C8 Linux gates                     occurrences=1
PASS  dissent 1                          occurrences=1
PASS  dissent 2                          occurrences=1
PASS  dissent 3                          occurrences=1
PASS  C4 row **Formal Clone A**          occurrences=1
PASS  C4 row **Authorized HALT-held diagnostic clone** occurrences=1
PASS  C4 row **Clone B / authorized V9D** occurrences=1
PASS  C4 row **A27i-9 and A29**          occurrences=1
ALL PASS
```

### Runbook (commit 3aef123 on b6r1/integration-final; only HARDWARE_RUNBOOK.md staged; 195+/8-)
- Stage 9i: C1 sandbox text + exact alert [Service] section; block step 9 now checks the alert instance (no drop-ins; Type, ProtectSystem=no, NoNewPrivileges, RestrictAddressFamilies=AF_UNIX, ProtectHome, PrivateTmp, PrivateDevices, ProtectKernel*, ProtectControlGroups, LockPersonality, RestrictSUIDSGID, UMask 0077, WorkingDirectory /, TimeoutStartUSec 4min; empty ReadWritePaths/ReadOnlyPaths/InaccessiblePaths/Exec*/Bind*/TemporaryFileSystem/Root*/MountImages/ExtensionImages; Wants/Requires/Requisite/BindsTo/Upholds name no jarvis-state-writer unit); C3 stop-ordering text; C7 --status text; C2 inventory text + root tool /root/jarvis-il/inventory.py (snap / compare with the lazy-lock rules; exit 2 = invalid observation).
- Stage 12: one-unit blocking stops per C3; C7 Q-6 Stage 12 text; C4 IN_STAGE12=no text; archive inventory/hashes now top-level only (no descent into a refused directory claim).
- Stage 13 test 1: inventory snap before the start and compare after (C2), captures kept.
- The four REPLACE_WITH_REVIEWED_SHA256 placeholders untouched (count 4).
- Checks: 12 bash blocks pass bash -n; 11 Python heredocs compile; LF, no BOM.
- Tests: test_deploy_runbook_sync.py + test_dev_requirements_parity.py 34 passed; test_wsl_deploy_w8_w9.py + test_containment_linux_p4.py 54 passed, 4 skipped.

```
PASS  C1 sandbox (Stage 9i)              occurrences=1
PASS  C1 [Service] ini (Stage 9i)        occurrences=1
PASS  C2 inventory                       occurrences=1
PASS  C3 stop ordering                   occurrences=1
PASS  C4 Stage 12                        occurrences=1
PASS  C7 Stage 12                        occurrences=1
PASS  C7 status                          occurrences=1
ALL PASS
```

### Not mine (code/kit agents): drop-in ordering comment (C3), alert unit [Service] bytes (C1), restart-block UID rule and admission wording (C7), kit rows, cp0708 README.