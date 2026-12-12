# VM queue progress (2026-12-11)

- 16:06 started. Step 1: #84 trial2-deps run in progress (VM jarvis-lnx-pr84-trial2-deps running; driver launched 16:05:48; tree 2544d9d).
- 16:25 PR-m1-night-shift.md: <OPUS-INTEGRATION-REVIEWS> filled from the two integration reviews. Still waiting on #84 run (driver running) and on RESULT-fix-delta.md (not yet present).
- 16:20 PR-m1-review-fixes.md drafted with placeholders <HEAD-SHA>, <COMMITS>, <DELTA-FIXES>, <DELTA-WINDOWS>, <DELTA-OPEN>, <LINUX-M1-RESULT> (waiting on fixer + Linux run).
- 16:17 Fixer done: RESULT-fix-delta.md commit 451ae27; m1/review-fixes = 451ae275c22f702ee703a98319feab8c74a3ea90. Spec written: D:\jarvis-work\m1\m1-revfix-451ae27.spec.json. Linux M1 run waits until the #84 VM run ends (one VM at a time).
- 16:16 PR-m1-review-fixes.md: commits/delta/Windows/disclosure placeholders filled (head 451ae27); only <LINUX-M1-RESULT> left.
- 16:22 Step 1 DONE: #84 Linux 3619 passed / 0 failed / 131 skipped / 2 xfailed (2544d9d); FINAL section appended to RESULT-pr84-linux-deps.md. Lead already filled PR84 body + pushed (per lead message). Starting step 2 (free RAM 3.11 GB, no VM running).
- 16:20 Step 2 launched: Invoke-CloneTests-Venv2.ps1 -SpecFile D:\jarvis-work\m1\m1-revfix-451ae27.spec.json -Memory 2048 (detached PID 19480); console D:\jarvis-work\linux-runs\m1-revfix-451ae27-console.txt; outputs D:\jarvis-work\linux-runs\m1-revfix-451ae27\.
- 16:42 Step 2 full run done: 3 failed, 4570 passed, 187 skipped, 25 deselected, 2 xfailed (451ae27). Skip reasons not itemized (-rfE overrides -rs). Launching a short targeted -v -rA run (spec m1-revfix-451ae27-t) to prove the S4 / B1 sample-path tests PASSED and to see if the 3 failures reproduce in isolation.
- 16:50 Step 2 DONE: RESULT-m1-linux.md written (full 3 failed/4570 passed/187 skipped; targeted run: S4 9/9 PASSED, B1 sample-path PASSED, 2 p4f2 failures reproduce, reap_s1 failure order-dependent). Step 3 DONE: PR-m1-night-shift.md (integration reviews + stack item 6), PR-m1-review-fixes.md (new, all placeholders filled), PUSH-PLAN.md Step 5b. PR84-update.md left to the lead (already filled/pushed by lead).
