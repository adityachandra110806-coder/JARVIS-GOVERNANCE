# Wave5 tracker (2026-12-07 onward): Claude-only work while Javed is away (until about 2026-12-21)

Owner decisions 2026-12-07 (Aditya, chat; recorded in JARVIS-OPEN-DECISIONS-2026-11-27.md):
- Claude runs the B6 P1-P4 checklist on a disposable VM.
- Scope: F-109/F-103/F-096 implementations (Council scope first), F-102 design, NTI experiments, and the trace re-triage.
- #53 and #56 APPROVE.
- F-109 implementation APPROVE.

| Item | Location | State |
|---|---|---|
| #53 / #56 Decisions | PR bodies | APPROVE recorded; #56 marked ready |
| CI-env test fixes | PR #57 (stacked on #56) | Open. Short-path bug reproduced and fixed locally; f108 precondition skip; the CI run is the check |
| Protected scope | COUNCIL-protected-scope-f109-f103-f096-1207-r1 | F-109 SCOPE GRANTED WITH CONDITIONS; F-103 and F-096 NOT YET (Javed's answers and other preconditions) |
| F-109 implementation | fix/f109-blank-audit-path (D:\jarvis-work\wave5-2026-12-07\wt-f109) | Worker running; independent review next; then a draft PR |
| F-102 design | W-f102-design-1207-r1 | Worker running; then a Council review |
| Trace HIGH re-triage | R-trace-high-retriage-1207-r1 | DONE: agrees with all 10 verdicts of 10-20; none exploitable; none reachable in production; new Low candidates R1 (LocalDispatcher workdir vs JARVIS_DATA) and R2 (voice '-' args) |
| Register reconciliation | COUNCIL-register-reconciliation-1207-r1 | Council agent running, producing the decision sheet for Aditya |
| Merge-day guide | Downloads\JARVIS-MERGE-GUIDE-FOR-JAVED-2026-12-21.md | Worker running, with a trial merge and suite run |
| B6 P1-P4 proofs | new VM jarvis-b6proof (fresh unattended Ubuntu 24.04.5, 2 GB/2 vCPU, NAT, 127.0.0.1:2222->22, no shares/clipboard/DnD) | Installing. Not a clone, per checklist precondition 1. Official VM jarvis-gateb2 stays off |
| NTI experiments X1-X5 | later, on a separate disposable VM, after the B6 run | Not started |

- CANDIDATE (not registered): test_patch::test_processes_get_exactly_one_shared_recovery_admission can produce ZERO winners under CI contention ('database is locked' escapes, then BrokenBarrierError). Fail-closed, but a robustness gap. CI run 47880292139 on #57. For Council/Aditya.
- #57 CI: both targeted fixes confirmed (test_h0 gone; f108 skips with its reason).
- Register reconciliation sheet DONE (COUNCIL-register-reconciliation-1207-r1); awaiting Aditya's per-row or batch Decision.
- F-102 design written; Council review running.

- CANDIDATE (not registered): JARVIS_AUDIT_DB=':memory:' on Linux can give preflight GO with non-persistent rows (same class as F-109; outside the r7 scope). Found by the F-109 adversarial review (emulated). For Council/Aditya.
- #55 superseded by #59 (rebased on #33). Register reconciliation PR #58. F-109 draft PR (see gh). F-102 r1a final; owner answers recorded.

## Status 2026-12-07 late
- PRs this wave:
  - #57: CI-env test fixes; both targeted fixes confirmed in CI.
  - #58: register reconciliation of 19 rows, stacked on #53; review PASS; batch APPROVE recorded.
  - #59: supersedes #55; rebased on #33; rebase review PASS; APPROVE carried over; force-push was blocked, so a new PR was opened instead.
  - #60 (draft): F-109; two reviews PASS WITH EDITS; Decision APPROVE recorded.
- F-102 design: r1a final (E1-E5 verified). Owner answers: hold ruling accepted; FIDO2 plus password; Windows always denies; TTL 15 min. Still open: Q4, Q6, Q7, and whether to commission r2 plus scope rulings.
- Merge-day guide written: Downloads\JARVIS-MERGE-GUIDE-FOR-JAVED-2026-12-21.md. Trial merge on Windows: 0 failed, 2047 passed. Needs refreshing to include #58-#60 and to swap #55 for #59.
- B6 run: VM jarvis-b6proof ready 23:30. Snapshot pre-b6-manual is its only snapshot. Operator agent running the checklist. Evidence goes to D:\jarvis-work\wave5-2026-12-07\b6-evidence\ (PROGRESS.md).

## PAUSED 2026-12-08 at Aditya's request ('pause all agents until I tell you otherwise')
Paused by message, not killed. Each agent saves partial work marked 'PARTIAL - PAUSED'.
- B6 operator: stops at a safe checklist point. Progress is in D:\jarvis-work\wave5-2026-12-07\b6-evidence\PROGRESS.md. VM jarvis-b6proof is left RUNNING. Its only snapshot is pre-b6-manual.
- Council scope rulings for fixes 9/10/11/13: COUNCIL-scope-four-fixes-1208-r1 (partial).
- NOT_DONE_YET reconciliation: W-notdoneyet-reconciliation-1208-r1 (partial).
- Candidate write-ups CAND-A..D: W-candidates-1208-r1 (partial).
- Merge guide refresh and review briefs: D:\jarvis-work\wave5-2026-12-07\MERGEGUIDE2-PROGRESS.md; throwaway worktree wt-mergetest2 left in place.
- Not started (queued): scanner FP fixes; code fixes 9/10/11/13 (after scope); Linux queue check and NTI experiments (after the B6 run frees the VM).
Resume only on Aditya's word.

## RESUMED 2026-12-08 (Aditya: 'You can continue now')
All 5 paused agents were resumed from their saved points: the B6 operator (Section 3.4), Council scope rulings for fixes 9/10/11/13, NOT_DONE_YET reconciliation, candidate write-ups, and the merge-guide refresh plus briefs.

- Scope rulings done (COUNCIL-scope-four-fixes-1208-r1): 9 granted with conditions (absolute path; addendum first); 10 granted (worker running, built on #36); 11 needs a design first (Aditya lifted the deferral for a clock-only design); 13 granted. QUEUED for free slots: fix-9 addendum, F-115 clock-only design, fix-13 worker, scanner FP fixes; Linux queue check and NTI experiments after the B6 VM.
- NOT_DONE_YET reconciliation DONE (3 resolved / 2 superseded / 8 partial / 8 open of 21); Council review running. B-6 World Model has no deferral, so it needs an owner/Council decision.

- Merge guide refreshed and review briefs written. Trial merge of 24 PRs on Windows: 0 failed / 2098 passed; #49/#50/#60 merge-tree clean onto the tip (#49 vs #60 conflict in bootstrap.py, expected). #61 added as an addendum.
- PR #61: NOT_DONE_YET reconciliation docs (stacked on #54).
- Candidates write-up DONE; Council ruling running.
- Owner rule 12-08: NO CODEX.

- B6 P1-P4 RUN COMPLETE (2026-12-08). VERDICT FAIL: 66 PASS / 8 FAIL of 74, plus 6 NOT_TESTED.
  - Predicted fails: ACL x2, CLEAN-1/2.
  - Unexpected fails: P3-SD-EXIT78, P3-MARKER-RECORD, P3-SD-EXIT1 (the death-check refuses under the runbook sandbox; passes without it); P4-F3 (checker regex vs strace padding).
  - Archive sha256 177ffd5c...ceece, verified by the Director. Scanned clean (no password, no personal data). Copied to followups\wave5-2026-12-07\B6-EVIDENCE-1208.
  - VM jarvis-b6proof powered off.
- PR #62: register F-141..F-143; CAND-A merged into F-109.
- F-109 addendum: Council ACCEPT WITH EDITS (E1-E4); author applying them.

- F-115 clock-only design: Council ACCEPT WITH EDITS at G0; r1a final (5 edits applied, verified). No code is authorized; code needs a later owner Decision plus scope.
- Fix 10 done (stress errors 44 -> 0); two reviews running. Fix 13 = draft PR #63 (review PASS). B6 diagnosis: mount-policy vs sandbox self-binds; Council scope ruling running.

## PAUSED again 2026-12-08 (Aditya: credits low; pause, don't kill)
Paused by message: #49 sandbox-fix scope Council (COUNCIL-b6-sandbox-fix-scope-1208-r1, partial); fix 9 worker (FIX9-WORKER-REPORT.md, partial; worktree wt-fix9); fix 10 reviews A and B (FIX10-REVIEW-A/B-PARTIAL.md). Done before the pause: F-115 r1a final; fix 10 code (uncommitted, wt-fix10); PRs #61, #62, #63. Not started: scanner FP fixes, the #49 fix and checklist r2, the B6 re-run, the Linux queue check, NTI experiments. Resume only on Aditya's word.

- RESUMED 2026-12-08. Done since:
  - #64 (fix 10 / F-141, draft, stacked on #36): reviews PASS and PASS WITH EDITS. Residual: release() untyped.
  - #65 (fix 9, absolute audit path, draft, stacked on #60): review PASS (mutation: 21 tests fail).
  - #49 sandbox-fix Council ruling done. Aditya APPROVED option B plus B+ACL; implementation running in D:\jarvis-work\b6.
  - F-115 r1a final.

- ORDER (Aditya 2026-12-08, strictly in order): 1 #49 fix -> 2 checklist r2 + Council -> 3 clean base VM -> 4 B6 re-run -> 5 scanner FP -> 6 sibling env probe -> 7 Linux queue check -> 8 NTI X1-X5 -> 9 refresh guide/briefs/tracker/memory.

- VM DELETION LOG: jarvis-b6proof (B6 r1 run VM) was deleted 2026-12-08 after its evidence was archived, hash-verified (177ffd5c...ceece) and published (JARVIS-GOVERNANCE 70b08e3). Owner permission recorded 2026-12-08.
- STEP 1 DONE: #49 fix 80c9f5c pushed; #50 merged with it (b4a6a1e) and pushed. NEXT: step 2, checklist r2.

- STEP 2 DONE: checklist r2 (W-b6-manual-checklist-1208-r2, sha256 79830689...292c, 89 required IDs, driver 78ac06ff...8cf4). Council delta review: RUNNABLE, no edits (file verified final). NEXT: step 3, clean base VM.

- STEP 3 ON HOLD (2026-12-08): the jarvis-cleanbase VM install was started and the VM is running. Claude Code killed the host-side wait loop (install watcher plus sudo test) because the system was critically low on memory (about 1.4 GB available). Per the harness rule it is NOT restarted until Aditya says so. To resume: confirm the install finished (SSH key login, record the host key in known_hosts_cleanbase), test sudo via cmd redirect from vm-password-cleanbase.txt, shut down, take the clean-base snapshot, keep it powered off.

- STEP 3 DONE (2026-12-08): jarvis-cleanbase installed. Login and sudo OK. Verified clean (no jarvis user, no /etc/jarvis, empty /srv). Powered off; single snapshot 'clean-base' (never runs JARVIS). NEXT: step 4, a linked clone plus the B6 r2 run.

- STEP 4 IN PROGRESS (2026-12-08): linked clone jarvis-b6r2 made from jarvis-cleanbase snapshot clean-base. Single snapshot pre-b6-manual. Running. Operator agent running checklist r2. Progress: D:\jarvis-work\wave5-2026-12-07\b6r2-evidence\PROGRESS.md.

- B6 r2 run: PARTIAL / FAIL by STOP in 5.1. Checklist fixture defect: mount propagation gave 17 lines vs 13. Not a code fail. 6 setup PASS, 83 NOT EXECUTED. Archive 74d02806...ae00b verified by the Director.
- VM DELETION LOG: jarvis-b6r2 linked clone deleted after its evidence was verified; base jarvis-cleanbase and its clean-base snapshot are intact.
- Checklist r3 (propagation fix) in progress.

- Checklist r3 (sha256 4b9e74f2...fa4a; propagation fix) ruled RUNNABLE by Council (file verified FINAL). Fresh linked clone jarvis-b6r3 made from clean-base, snapshot pre-b6-manual, started. r3 run starting.

- STEP 4 DONE (2026-12-08): B6 checklist r3 on fresh clone jarvis-b6r3: 89/89 PASS (S 6, P1 40, P2 13, P3 20, P4 7, FINAL 3), no STOP. Archive 66c963b4...726c verified by the Director (241 members; scan clean). Published as B6R3-EVIDENCE-1208; the r2 partial record as B6R2-PARTIAL-EVIDENCE-1208.

- Evidence comment posted on #49. VM DELETION LOG: jarvis-b6r3 clone deleted after its evidence was verified; the clean base is intact. NEXT: step 5, scanner FP fixes.

- STEP 5: scanner FP fixes done (precision: content no longer taints delete sinks; label fixes). 15 -> 14 findings (812 os.remove, a re-triaged FP). Review running.
- FOR ADITYA (design/governance question, recorded per away-mode): severity raises for run_python (local_dispatcher.py:788) and schtasks /tr (scheduling.py:128) to CRITICAL were built but HELD. They would make the repo scan exit 1 (runbook Stage 7 STOP) and break test_security_assistant's zero-CRITICAL assertion. Patch: D:\jarvis-work\wave5-2026-12-07\SCANFP-with-severity-raise.patch.

- STEP 5 DONE: scanner FP fixes as a draft PR stacked on #59 (review FAIL -> fixed -> delta PASS). NEXT: step 6, sibling env var probe.

- STEP 6 DONE: sibling env probe (W-env-sibling-probe-1208-r1). A relative or file: JARVIS_SAFETY_DB / AUTONOMY_DB makes halt and autonomy state cwd-dependent: a trip is invisible to another cwd (reports armed) and preflight shows emulated GO (fail-open). Blank and :memory: fail closed. Proposed High; NOT registered (away-mode rule). Council ruling running (COUNCIL-env-sibling-1208-r1) - FOR ADITYA.
- STEP 7 RUNNING: Linux merge-queue check on linked clone jarvis-linuxq (combined tree plus #49 @80c9f5c).

- FOR ADITYA: Council (COUNCIL-env-sibling-1208-r1, FINAL) recommends REGISTER F-144 High (relative/file: SAFETY_DB/AUTONOMY_DB/DATA make halt/autonomy cwd-dependent, fail-open across processes). trip() never writes the HALT file; the pinned cwd is not enforced. A fix needs its own protected scope (bootstrap.py). NOT registered, awaiting a Decision.

- STEP 7 ON HOLD (2026-12-08):
  - Combined merge of 26 non-draft PRs is clean (tip 2573112; only the documented conflicts). Bundles combined.bundle and b6.bundle are on the clone jarvis-linuxq (powered off, kept).
  - Both Linux suites were killed mid-run when Claude Code reaped the ssh launcher for low host memory (~1.4 GB). No results.
  - Per the harness rule, not restarted without Aditya.
  - Resume: free memory, start jarvis-linuxq, run D:\jarvis-work\wave5-2026-12-07\linuxq\run_q.sh detached (nohup) on the VM, copy ~/q/out back, delete the clone.
  - Steps 8 (NTI, also VM) and 9 wait behind step 7 (strict order).

- Owner decisions recorded (2026-12-08 evening): F-144 register High plus prepare fix; severity raises held; B-6 defer; F-102 answers, no implementation; F-115 implement; step 7 resume; #49 evidence accepted conditional on Linux suite plus clean-clone trace.
- EXTENDED ORDER: 7 Linux suites -> 8 NTI -> 9 refresh docs -> 10 F-144 register PR plus B-6 deferral record -> 11 F-144 fix (scope, then code) -> 12 F-115 implementation (scope, then code) -> 13 #49 clean-clone interpreter trace (if not covered in 7).

- FULL QUEUE (Aditya 2026-12-08 late; steady, max 2-3 agents):
  - 7 Linux check (running) -> 8 NTI -> 9 refresh docs -> 10 F-144 register plus B-6 deferral -> 11 F-144 fix -> 12 F-115 impl
  - -> 13 answer sheets plus decision summaries -> 14 keep PRs mergeable -> 15 register hygiene plus HANDOVER gap summary -> 16 scanner audit of PR heads
  - -> 17 fix-10 follow-up -> 18 scanner unlink gap -> 19 HALT-path sibling check -> 20 CI soak for fix 10
  - -> then message Aditya with a menu.

- MASTER PLAN approved 2026-12-08: C:\Users\DELL\.claude\plans\pasted-content-id-563f-jarvis-graceful-gray-of-b10e5d28-c7c3-4f24-b7a8-29adc7c5f8c8.md (steps 7-20 in strict order, then a menu for Aditya). Step 7 running.

- STEP 17: Council scope GRANTED WITH CONDITIONS (COUNCIL-fix10-followup-scope-1208-r1, FINAL): guards.py release/active/may_recover plus persistent_guards begin_attempt claim-failure path; stack on #64. Worker waits for a free slot (max 2 agents).
- STEP 19: Council HAZARD (COUNCIL-halt-path-1208-r1, FINAL). Relative JARVIS_HALT_FILE makes an operator halt invisible to another cwd (reproduced on Windows); a blank value can never trigger (inferred). Proposed High, candidate F-145. FOR ADITYA: registration needs a Decision.
  - Fix (approved conditionally: 'if yes, small fix') needs bootstrap.py (protected), stacked on the F-144 fix branch, which does not exist yet (step 11 not done). Plan: fold the HALT check into the F-144 fix as Council suggests, once step 11 runs.
- STEP 20: CI soak running (background script, scratch/ci-soak-fix10).

- STEP 7 DONE: combined 26-PR tree on Linux: 0 failed / 2042 passed. #49 @80c9f5c on Linux: 2 failed (F-138 fstat fake, fixed by #45; F-122 POSIX XPASS, fixed by #38), 2091 passed. #49 clean-clone trace: exit 0, CRITICAL 0, HIGH 12 (master 10), so 2 new HIGH to triage before Aditya's conditional acceptance applies. Clone deleted. Outputs in linuxq\out.

- STEP 18 DONE: scanner read-back taint, draft PR (stacked on #66). Review PASS (33 probes). Baseline unchanged at 14.

- STEP 20 DONE: CI soak of 20 runs x 2 OSes on scratch/ci-soak-fix10. 0 contention-test failures. Overall failures are known base-master ones only. Summary: D:\jarvis-work\wave5-2026-12-07\soak\SOAK-SUMMARY.md.
- STEP 17: review A PASS; review B interrupted by the usage limit (resuming). STEP 19: review A PASS (plus a missing-attribute test added, 71 pass); review B interrupted by the usage limit (resuming). STEP 18 DONE (#67).

- STEP 19 DONE: F-144 plus HALT fix as a draft PR stacked on #65 (reviews A and B PASS; #49 conflict recipe in the PR body).
- NEW CANDIDATE (record only, FOR ADITYA): a mistyped HALT parent dir or dangling symlink reads 'armed', and os_enforced misreports ENFORCED (core/safety.py:127-139, 202-213). Found by step 19 review B.

- STEP 17 DONE: fix-10 follow-up as a draft PR stacked on #64 (reviews A PASS, B PASS WITH EDITS applied). Soak result commented on #64.
- GOAL STEPS 17-20 COMPLETE.
