# JARVIS real-build tracker (from 2026-12-09)

Plan: C:\Users\DELL\.claude\plans\pasted-content-id-563f-jarvis-graceful-gray-of-b10e5d28-c7c3-4f24-b7a8-29adc7c5f8c8.md. Checklist: Downloads\JARVIS-PROTOTYPE-MASTER-CHECKLIST-2026-12-09.md (78 items).
Rules:
- at most 2 Claude agents;
- no Codex until the refill is confirmed;
- never master; draft PRs only.
The target is working software, not a demo.
Rulings and worker results stay in followups\wave5-2026-12-07\ for continuity.

## Phase 0
- 12-09: owner decisions recorded (F-145 register High; HALT-parent register High + fix; F-102 implement now).
- 12-09: started Council scope rulings COUNCIL-halt-parent-fix-scope-1209-r1 and COUNCIL-f102-impl-scope-1209-r1.
- 12-09: started the #49 trace triage W-pr49-trace-triage-1209-r1.
- 12-09: #49 trace triage FINAL. Both new HIGH findings (core/safety_binding.py:379, :397 in pin_directory) are FALSE POSITIVES; no fix needed. An optional '..' guard is noted. Awaiting Aditya's acceptance of the triage.
- 12-09: F-115 scope ruling FINAL (stack on #60 at 2130c76). Worktree wt-f115-clock, branch fix/f115-clock-boot-deadline (upstream unset). Worker W-f115-impl-1209-r1 started. The ruling names the 'Gate B VM' for Linux evidence; the director will use a cleanbase linked clone instead (jarvis-gateb2 is never touched).
- 12-09: HALT-parent scope FINAL; finding ID F-146; base master. Worktree wt-halt-parent, branch fix/halt-parent-fail-closed. Worker W-f146-impl-1209-r1 started.
- 12-09: F-102 implementation scope FINAL. Base master, branch feat/f102-approval-broker, 6 steps S1-S6 (two reviews each plus a final whole-branch review). Linux needed for S4-S6 (disposable clone only). Queued: S1 starts when an agent slot frees.
- 12-09: F-146 implemented: e0ca96b (local only). Worker FINAL; Windows suite 2 failed (known F-122 pair) / 2038 passed; scan identical to base. Review A R-f146-reviewA-1209-r1 started.
- 12-09: ADITYA STOP: 'stop all the tasks after your agents are finished'. Running agents (F-115 worker, F-146 review A) finish; nothing new starts. Next on resume: F-146 review B + Linux run on a cleanbase clone, F-115 reviews + Linux, F-102 S1, registration PR (F-144/F-145/F-146), Aditya's answer on the #49 triage.
- 12-09: F-146 review A FINAL: PASS-WITH-NITS, no blockers. N1 to fix on resume: add a report test for a parent that exists but is not a directory (kills surviving mutation RA1). N2: the PR body notes the dependency on #68. Still needed: review B, Linux run.
- 12-09: F-115 worker PARTIAL. Commit 58f2f60 (local only), 29/29 mutations killed, scan identical. Windows: 2 new failures in test_bootstrap.py (f109 blank-audit orderings): the worker runs on the real clock, and Windows by design never releases. Council must choose (a) a seam-only edit, (b) a Windows skip with Linux as the gate, or (c) named known failures. Then the Linux run, two reviews.
- 12-09: ALL AGENTS FINISHED; STOPPED per Aditya. Nothing running.
- 12-09 FAST BUILD: P0 done. build/p0 f81f8d6 = p0-a adbef0e (docs/specs) + p0-b fa296b9 (F-102 broker modules, 73 pass / 3 skip). Draft PR #70. P1 started.
- 12-09 FAST BUILD: P1 done. build/p1 701f096 (p1-a 0ffab5e + p1-b ef04fea + LF attributes); tests/platform 107 pass / 4 skip. P2 started.
- 12-09 FAST BUILD: P2 done. build/p2 d29aaa2 (p2-a 9895ac7 + p2-b ea428dc); tests/platform 151 pass / 5 skip. P3 started.
- 12-09 FAST BUILD: P3 done. build/p3 87ede92 (p3-a e710f37 + p3-b 16f9984); 179 pass / 5 skip. Verify flag: daemon --no-strict bypasses preflight. P4 started.
- 12-09 FAST BUILD: P4 done. build/p4 30e18d6 (p4-a 9c64503 + p4-b 0ad95ef, requirements merged); 212 pass / 6 skip; 40 tools. P5 started (P5-B also wires the dispatcher and scheduling into the daemon).
- 12-09 FAST BUILD: P5 done. build/p5 40e738f (p5-a 5ef7304 + p5-b f45ace7); 245 pass / 6 skip. Draft PR #75. P6 started.
- 12-09 FAST BUILD COMPLETE: P6 build/p6 0467e03 (p6-a f6eefd4 + p6-b 15ce894); tests/platform 256 pass / 6 skip. Draft PRs #70-#76 (stacked). NEXT = VERIFY STAGE (separate plan): Council for kernel items, reviews, Linux, end-to-end, bug fixing.
- 12-09 P7 (simulate and verify with what we have) PLAN APPROVED; it also covers Stage 2 (kernel: F-146, F-115, F-102 wiring, F-093/F-094 via NTI, findings batches, P0 chores) and Stage 3. P7-A (simulators plus E2E, build/p7-sim) and P7-B (verify-flag fixes, build/p7-fix) started. Then: merge into build/p7, a Linux pass on a cleanbase clone.
- 12-09 decisions: #49 triage ACCEPTED; --no-strict REMOVE; app_write_files tier 2 + one folder.
- 12-09 P7:
  - p7-sim 97916cf: 41/41 SIMULATED scenarios PASS (14 safety); fixed 3 platform bugs (shared ledger connection, DONE/done, queue keys); 299 pass.
  - p7-fix 05c29e1 (items 1-6) + 96593f3 (Opus: all path tools contained to one root; security_scan roots config-only); 323 pass / 12 skip.
  - build/p7 worktree created from p7-fix; Opus integrator merging p7-sim, running E2E + kernel suite + trace + npm build.
- 12-09 P7 MERGED: build/p7 5bebc60 (Opus integrator). Windows: platform 406 pass / 12 skip; sim 41/41 SIMULATED (safety 14/14); kernel 2 fail (known F-122) / 2429 pass; npm OK; trace +1 HIGH site (false positive). Draft PR #77.
- 12-09 Linux pass STARTED 07:36 UTC on linked clone jarvis-p7linux (cleanbase@clean-base); bundle D:\jarvis-work\build\p7-linux\p7.bundle (p7 5bebc60, f146 e0ca96b, f115 58f2f60, master aec1c87).
- 12-09 Stage 2 step 1: F-146 N1 test worker started. NEW DECISION ITEM for Aditya: JARVIS_API_BIND_LAN serves plain HTTP with the token on the LAN.
- 12-09 Linux pass restarted 07:39 UTC: the clean clone lacked python3.12-venv, installed it in the disposable clone.
- 12-09 F-146: N1 test ccb1f40 (kills RA1); review B PASS-WITH-NITS (14/14 mutations); both reviews done. Needs Linux evidence, then push and draft PR.
- 12-09 Stage 2 item 5: Council scope F-002+F-006 started.
- 12-09 LINUX PASS DONE (D:\jarvis-work\build\p7-linux\LINUX-REPORT-P7.md). Every tree fails only the same 2 base tests (no regression).
  - p7: platform 415 pass; sim 41/41 SIMULATED.
  - F-146 ccb1f40: 132 pass, 0 skip (symlink tests ran).
  - F-115: test_bootstrap passes on Linux.
  - The clone was deleted.
  - Agents hit the 5-hour limit (resets 16:20 IST): F-015 2A worker and register worker to resume.
- 12-09 F-146 PR #79 (draft): both reviews done, Linux evidence. Stage 2 item 1 DONE.
- 12-09 F-115 decision: skip the 2 test_bootstrap cases on Windows; Linux is the gate (they pass there). Next: Council amendment, worker, host clock evidence, 2 reviews.
- 12-09 23:56 limit reset. Register PR #78 (draft, Decision section) was completed before the limit. Track 2A worker resumed. F-115 Windows-skip worker started.
- 12-10 F-115 Windows skip c0a143e (full suite: only the F-122 pair fails); review A running.
- 12-10 F-002 Track 2A 4ce0adb (18 tests, 8/8 mutations); a judgment call on caught commit failures is for review/Council; review A running.
- 12-10 PR CONSOLIDATION DONE: 47 -> 9 open (#79 F-146, #80 docs, #81 path safety (+F-115 being added), #82 recovery lock, #83 B6, #84 platform, #85 scanner, #86 tests-ci). Originals closed as superseded, with links.
- 12-10 F-115: reviews A+B PASS-WITH-NITS; Linux host evidence phase1 18/19 PASS (1 FAIL = harness: unshare could not parse '-5'), phase2 10/10 PASS after a real reboot (boot_id changed); suspend (d) not run (GAP). Clone deleted.
- 12-10 F-002 Track 2A 828cb75: Council amendment applied; review B PASS-WITH-NITS. Owed: Linux run, then PR.
- 12-10: #81 now includes F-115 (bundle suite clean). Scanner audit of the 8 PRs: 0 CRITICAL, no new true-positive HIGH. Merge guide JARVIS-MERGE-GUIDE-2026-12-10.md written (order #86, #81, #79, #82, #85, #80; then #83 draft, #84 unverified).
- 12-10: LAN-bind decision (delegated by Aditya): OFF unless TLS.
- 12-10: F-102 S1 fb3c3ef (32 tests, 15/15 mutations); review A running. NTI X1-X5 prep agent running. Track 2A Linux run in progress on clone jarvis-f015linux.
- 12-10: Track 2A Linux PASS (full suite: the 2 base failures only; focused 70 pass; no CRITICAL). Clone deleted. #87 COMBINED kernel safety = F-146 + Track 2A (#79 closed as superseded). Open PRs: #80-#87 (8).
- 12-10: F-102 S1 review A PASS-WITH-NITS; N1-N4, O2 and NIT-S1 batch fix in progress.
- 12-10: LAN follow-up DONE: c888993 on bundle/platform (#84). _bind refuses JARVIS_API_BIND_LAN (LanBindRefused); tests; phone README updated; platform 411 pass.
- 12-10 ADITYA STOP: 'After all the current active jobs are finished, stop. Don't start anything new.' Running: F-102 S1 fix worker, NTI prep agent. Nothing new starts. Resume point: F-102 S1 review B, then S2-S6; NTI VM run; Council design for F-093/F-094; F-006 + Track 2B scopes; Highs.
- 12-10: F-102 S1 review-A fixes 45946fb (local only; 33/33 mutations; full Windows suite only the F-122 pair; test_real_subprocess_timeout hung once and the child was killed by the worker, flag for re-run). Next on resume: S1 review B.
- 12-10: NTI kit READY at D:\jarvis-work\build\nti\ (X0-X5b, run-all phase1/reboot/phase2, plan NTI-EXPERIMENT-PLAN.md). Source: wave4 W-f093-notoolimage-proposal-1206-r2a. Some criteria are PROPOSED. Not run. Before running: record Aditya's 12-08 step-8 order as the answer to Council decision 6. 3 design questions are in plan section 3. Note: the agent used Bash briefly (rule breach, read-only).
- 12-10 STOPPED per Aditya: all active jobs finished. Resume: F-102 S1 re-run of the hung test + review B, then S2-S6; NTI VM run (after recording authorization); Council design F-093/F-094; F-006 + Track 2B scopes; Highs.
- 12-10 PLATFORM AUDIT + FIXES DONE:
  - What ran: an 8-area read-only audit (113 candidate issues, none registered), 5 Fable fix branches integrated plus the sim rewired, an Opus review (PASS-WITH-FIXES) and an Opus fix of its 6 problems.
  - Result: bundle/platform c888993 -> 3b2c206 PUSHED (PR #84 still draft; summary comment posted).
  - Verification: platform 687/15; kernel 2034 + the 2 known F-122 failures, no regressions; sim [SIMULATED] 41/41 (14/14 safety); kernel diff empty.
  - Records: followups\proto-2026-12-09\audit-2026-12-10\ (FIXES-SUMMARY.md, ISSUES-BY-SEVERITY.md, OWNER-DECISIONS-2026-12-10.md).
  - NEXT: make all 8 PRs good to go (fix #86 ubuntu CI, trial-merge in order, per-PR evidence, merge guide).
- 12-10 03:05 NEW GOAL (resource-free plan):
  - Owner decisions 7-10 recorded.
  - #86 ubuntu CI fails deterministically (re-run also failed) in test_patch recovery admission (F-126/F-141 contention, which #82 fixes).
  - Trial merge of all 8 started.
  - F-102 test_real_subprocess_timeout... re-run: 3/3 pass, file 35/35, but each run takes about 30 s despite timeout 1 s (flag for S1 review B).
  - Records synced to JARVIS-GOVERNANCE 00c232e (46 files incl. audit-2026-12-10).
  - Register candidates drafted (REGISTER-CANDIDATES-OPEN-HIGHS.md, awaiting Aditya).

## 2026-12-10 later session (record: Downloads\JARVIS-SESSION-RECORD-2026-12-10-B.md)
- 12-10 **F-102 S2 COMPLETE** (feat/f102-approval-broker, LOCAL ONLY, no PR): impl 89156a4 -> review A PASS-WITH-NITS -> fixes 07f2139 (Decision 16: empty decision id = DENY) -> review B PASS-WITH-FIXES -> fixes 0700fc2 (99 S2 tests; kernel 2257 + F-122 pair); Linux final PASS (f102s2-final-1210: focus 346 passed, full = master failure set). NEXT = S3.
- 12-10 #86 CI root cause found (WAL setup lock; #82 fixes it); scratch PR #88 proof (ubuntu 1989/0, windows 2055/0), opened and closed. Merge order puts #82 before #86.
- 12-10 #83 B6: reviews A+B PASS-WITH-FIXES; fixes 074eaab; runbook bb75ac1/b01ed87/9174a46 (review PASS-WITH-FIXES); Linux failures = offline runner (pytest not in user site), 0 failed after fix; PUSHED b4a6a1e..9174a46 (draft).
- 12-10 #80 PUSHED 6285d57..2cbb2ff (draft).
- 12-10 Evidence comments posted on #80 #81 #82 #83 #85 #86 #87 (PR-EVIDENCE-1210.md).
- 12-10 Containment (#84 line): a4763ac review FAIL -> 38f7479 review PASS-WITH-FIXES (2 HIGH) -> round 3 on fix/p4-containment3 in progress.
- 12-10 #84 deploy sync 3c9dc1f (Decision 24). TRIAL2: 8 PRs no textual conflicts; #84 fails on Windows with #83 -> Decision 33 (WSL2 kernel + TEST-ONLY fixture, in progress).
- 12-10 NTI runs 1/2/3 done (evidence only; F-093/F-094 OPEN); Council r1 + r2 addendum accepted (Decisions 19, 32); register candidate note REGISTER-CANDIDATE-F093-F094-1210.md (CANDIDATE).
- 12-10 WSL2 kernel design accepted (Decision 34); W8/W9 fixes on fix/p4-wsl-deploy in progress.
- 12-10 OS-SANDBOX-DESIGN-1210.md = design note only (Decision 31).
- 12-10 Cleanup: 50 worktrees + 32 audit tmp items removed (~902 MB).
- 12-10 Owner decisions 11-34 recorded (OWNER-DECISIONS-2026-12-10.md). Records sync c05ed1c pushed.
- 12-10 Network outage killed 4 agents; all resumed and finished.
