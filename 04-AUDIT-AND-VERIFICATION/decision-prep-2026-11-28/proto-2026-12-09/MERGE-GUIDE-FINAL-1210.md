# JARVIS merge guide for Javed (FINAL, 2026-12-10)

For Javed, back 2026-12-21. Written by Claude for Aditya to check first. It replaces `MERGE-GUIDE-DRAFT-1210.md` (same folder) and the older `Downloads\JARVIS-MERGE-GUIDE-2026-12-10.md`. The older guide has the wrong PR numbers and the wrong first step. Do not use it.

Aditya (owner) decides. Javed does the second-person check and the merge. Every decision listed here says "Second-person check: pending (Javed)". Nothing has been merged. Master was not touched.

## 1. Status at a glance

- Master: `aec1c87`. It fails only the known F-122 pair: two strict-xfail tests that now pass. #86 fixes that.
- 8 combined PRs, **all draft**, all against master. Heads as GitHub reported them on 2026-12-10 (`gh pr view <n> --json headRefOid,isDraft`):

| Order | PR | Branch | Head | What | Status |
|---|---|---|---|---|---|
| 1 | #82 | bundle/recovery-lock | 1d5df91 | recovery lock F-126/F-141 | Merge FIRST |
| 2 | #86 | bundle/tests-ci | ed3db74 | tests + CI workflow, F-122 | After #82. Its own CI shows ubuntu red, see section 2 |
| 3 | #81 | bundle/path-safety | 7bada3f | path safety F-109/F-144/F-145 + F-115 clock | Mergeable |
| 4 | #87 | bundle/kernel-safety | 10de2ce | F-146 HALT parent + F-002 Track 2A / F-015 | After #81 |
| 5 | #85 | bundle/scanner | 6087fc1 | interpreter_trace scanner | Mergeable |
| 6 | #80 | bundle/docs | **2cbb2ff (pushed)** | docs, records, register | After #86 (it contains #86) |
| 7 | #83 | bundle/killswitch-b6 | **9174a46 (pushed)** | B6 kill switch | **DRAFT. DO NOT MERGE until the P1-P4 VM proofs exist** |
| 8 | #84 | bundle/platform | 3b2c206 (push PENDING) | platform build P0-P7 + Part 4 | **DRAFT. DO NOT MERGE** |

**#84 head: [lead fills]** (the head after the push. Today GitHub still shows 3b2c206, which does not have the Part 4 work, the deploy sync or the template fix `10a7838`.)

Pushed state, checked with git on 2026-12-10:
- #80 is pushed at `2cbb2ff`. It contains `a805c41` (the FINDINGS.md conflict fix, which merges #86 into #80) and #86's head `ed3db74`. It does **not** contain #82. #80's own CI is green on both jobs (run 48497483094).
- #83 is pushed at `9174a46`. It contains #81 (`7bada3f`) and #87 (`10de2ce`) merged in, plus the review fixes and the runbook enrollment steps. Evidence comment 7578592638 is posted. #83 has no CI checks, because it does not contain #86's workflow.
- #84 is NOT pushed. Its local work is spread over these branches:
  - `feat/p4-integrate` at `3c9dc1f`: Part 4, containment rounds 1-2, `10a7838`, and the deploy sync.
  - `fix/p4-containment3` at `24f7048`: containment round 3. Its review was not on record when this guide was written.
  - `fix/p4-b6-test-fixture` at `0839afd`: the test-only fixture from Decision 33.
  - `fix/p4-wsl-deploy`: the W8/W9 fixer, with no commits yet.
  All of these must be combined, tested and reviewed before the push (Decision 17).

## 2. Merge order and reasons

**#82 -> #86 -> #81 -> #87 -> #85 -> #80 -> #83 -> #84**

1. **#82 recovery lock, first.** #86 on its own can fail the ubuntu CI test `test_processes_get_exactly_one_shared_recovery_admission` with `database is locked`. The cause: 4 processes run first-time setup together, and `PRAGMA journal_mode=WAL` has no busy handler. #82 adds a bounded setup retry that fixes it. Proof: scratch PR #88 (master + #82 + #86) was green, ubuntu 1989 passed / 0 failed, windows 2055 passed / 0 failed, run 48483409115. #88 is closed, and its evidence is posted on #86.
2. **#86 tests and CI.** Master goes green (the F-122 pair is converted). It also adds the CI workflow, so later PRs get CI runs. **#86's own GitHub check still shows ubuntu red** (run 48379715858), because it ran without #82. After #82 is merged, re-run #86's checks and expect green. Note: #80, which also has #86 without #82, passed ubuntu, so the failure is intermittent. #82 still goes first.
3. **#81 path safety, before #87.** F-146 relies on #81's absolute-path rule for the HALT file. #81 includes the F-115 commits.
4. **#87 kernel safety, after #81** for the same reason.
5. **#85 scanner.** Self-contained. It does not matter where it goes; this is the order the trial used.
6. **#80 docs.** #80 contains #86 (`a805c41`), so it must come after #86. Otherwise, merging #80 would pull #86 in with it. #80 is **no longer tied to #84** (Decision 30): it merges in normal order, and #84 carries its own template fix.
7. **#83 B6 kill switch.** It already contains #81 and #87, so it merges cleanly after them. TRIAL2 step 7 was green with 2663 passed and 0 failed (Windows). **But see section 4: it stays draft until the P1-P4 proofs exist (Decision 22).**
8. **#84 platform, last.** It must merge after #83 (Decision 24). #84's deploy-template sync test (`tests/test_deploy_runbook_sync.py`) needs #83's runbook. Before #83 lands, the test marks the two B6 mirror checks as conditional strict xfail. After #83 lands, they become hard checks again.

Text conflicts: none expected if this order is followed. TRIAL2 merged all 8 with no textual conflict. On 2026-12-10, `git merge-tree` (read-only) also found no conflict for these pairs:
- #80 + #83 at 9174a46
- #83 + #84 at 3b2c206
- #83 + `feat/p4-integrate`
- #80 + `feat/p4-integrate`
- #83 + `fix/p4-containment3`
- #83 + `fix/p4-b6-test-fixture`

Do not hand-resolve code files in the GitHub web editor. If GitHub shows a conflict, stop and ask Aditya.

## 3. Trial results

TRIAL2 (`TRIAL2-1210.md`, Windows, local scratch branch `scratch/merge-trial2-1210`, base aec1c87):

| Step | Added | Result |
|---|---|---|
| 1 | #82 1d5df91 | 2 failed (F-122 pair, expected), 2045 passed |
| 2 | #86 ed3db74 | 2046 passed, 0 failed |
| 3 | #81 7bada3f | 2394 passed, 0 failed |
| 4 | #87 10de2ce | 2433 passed, 0 failed |
| 5 | #85 6087fc1 | 2522 passed, 0 failed |
| 6 | #80 2cbb2ff | 2522 passed, 0 failed |
| 7 | #83 **b01ed87** | **2663 passed, 0 failed** |
| 8a | #84 3b2c206 | 80 failed + 29 errors |
| 8b | feat/p4-integrate 3c9dc1f | 91 failed + 31 errors; sim [SIMULATED] 0/41 |

Caveats:
- Step 7 used #83 at `b01ed87`, not the pushed head `9174a46`. `b01ed87..9174a46` is a single commit that changes only `HARDWARE_RUNBOOK.md` prose (52+/13-), and none of it is inside a DEPLOY-SYNC block. Merging 3c9dc1f + 9174a46 was clean, and the sync test passed 12/12 (P4-DEPLOY-SYNC-1210.md).
- Steps 8a/8b are the Windows clash described in section 4 (#84). It is a behaviour conflict, not a text conflict.

Per-PR real runs, Windows (PR-EVIDENCE-1210.md; evidence comments are posted on #81 #82 #85 #86 #87):
- master: 2F/2023P
- #81: 2F/2371P
- #82: 2F/2041P
- #85: 2F/2112P (scanner HIGH 10 -> 9, CRITICAL 0)
- #86: 0F/2024P
- #87: 2F/2062P

In every run, the 2 failures are the F-122 pair.

**FINAL TRIAL RESULT: [lead fills]** (the 8-PR trial with #83 at 9174a46 and #84 at its pushed head, plus the sim result).

## 4. Per PR

Every decision below: Second-person check pending (Javed).

### #82 recovery lock (F-126, F-141)
- What: closes every guard-store SQLite connection. The reservation store setup and claim survive lock contention. Release/active errors are typed. It refuses its own claim row.
- Check: behaviour under contention; the setup retry is bounded; the error types are what callers expect.
- Evidence: PR comment; #88 run 48483409115.
- Decisions: Aditya 2026-12-03 (F-126), 2026-12-08 (F-141).

### #86 tests and CI
- What: F-122 regression tests, F-138, F-139, a cross-drive containment test, and the CI workflow (ubuntu-24.04 + windows, Python 3.12).
- Check: no test is weakened, only converted or skipped for a named reason. CI stays informational.
- Evidence: PR comment. Re-run checks after #82 is merged.
- Decisions: F-122 (Council + Aditya 12-03/04), F-138/F-139 (12-04), CI informational (12-07).

### #81 path safety (F-109, F-144, F-145, F-115)
- What: bootstrap refuses a blank or relative JARVIS_AUDIT_DB, DATA, SAFETY_DB, AUTONOMY_DB or HALT_FILE before opening any resource. Adds a preflight blocker and the F-115 boot deadline clock. Protected file: `core/bootstrap.py`.
- Check: whitespace and drive letters; the derived default is also checked; nothing is opened before a refusal.
- Decisions: Aditya 12-07, 12-08, 12-09. F-145 registration pending Aditya.

### #87 kernel safety (F-146 + F-002 Track 2A / F-015)
- What: a missing or mistyped HALT parent, or a dangling HALT symlink, now halts and reports not-enforced. Adds a durable pending objection payload with replay. Protected files: `core/safety.py`, `core/objection.py`.
- Check: every doubtful case halts; objection replay cannot record twice.
- Decisions: Aditya 12-09. **Decision 13**: in the merged B6 tree, a symlinked HALT or anchor halts with FAIL_CLOSED. This supersedes two F-146 control expectations, and it only matters once #83 lands.

### #85 scanner
- What: interpreter_trace coverage, BOM handling, non-zero exit on incomplete scans, fewer false positives, runbook Stage 7 line.
- Check: no false-positive reduction can hide a true positive.
- Decisions: Aditya 12-06, 12-08; **Decision 27** (#31 F-127, #32 Stage 7 line, #33 F-110).

### #80 docs, records, register
- What: register updates, runbook notes, records, CLAUDE.md fixes, and the F-144-F-146 registration. Also `a805c41` (the conflict fix) and `2cbb2ff` (runbook planner line `deterministic` -> `fake`, Decision 1).
- Check: wording only, no code. The pytest pin needs F-138 (#86) first.
- Decisions: 1, 26 (Gate B credit on F-092; F-017 partly closed), 29, 30.

### #83 B6 kill switch: DRAFT, DO NOT MERGE
- **Blocker:** Javed's P1-P4 VM systemd proofs, run from the reviewed checklist posted on #49 (Decision 22). Nothing merges #83 until they exist.
- What: a KillSwitch rewrite (fail-closed admission, independent trip sinks, process-wide latch), rebased onto #81 and #87. Also the runbook enrollment steps (Stage 2/5/6, with Stage 5b as a STOP, Decision 20), and a wording-only preflight change in `core/bootstrap.py` (074eaab, Decision 25b).
- Check: security review; the rebase resolution (B6-REBASE-1210.md); the stricter symlink rule (Decision 13); the runbook.
- **Linux evidence (B6-LINUX-1210.md):**
  - Windows kernel suite at b01ed87: 2551 passed + only the F-122 pair.
  - Linux, the child-process test files (cp0708_maintenance, cp0708_interlock, bootstrap_state_paths), 0 failed at every commit: b4a6a1e 114 passed, 324fe5f 185, 0bf5eda 185, 074eaab 192, b01ed87 193.
- **Runner caveat:** the first Linux run showed 32 "new" failures. They came from the offline runner, not the code. That runner made pytest visible only through PYTHONPATH, and the tests replace PYTHONPATH for their child process, so the child failed with `No module named pytest`. The same failures appear at the original #83 commit b4a6a1e. With pytest in the guest's user site (`Invoke-CloneTests-UserSite.ps1`), all pass. No code was changed.
  - Not done: a full Linux suite with the fixed runner. The only Linux full-suite run (074eaab, old runner) showed 35F/2234P/9E: 3 failures also seen on master (missing offline dependencies) plus the 32 runner failures.
  - Not done: any Linux run at 9174a46. It changes runbook prose only.
- Known gap: preflight cannot reach GO with B6, because ScopeGuard flags the daemon-writable safety DB, witness and store. This is recorded as F-093 evidence (Decision 21). It waits for the F-093 account-split design, which waits for Javed.
- Decisions: Aditya 12-06 (approve for review, keep draft), 13, 17, 18, 20, 21, 22, 24, 25.

### #84 platform build: DRAFT, DO NOT MERGE
- Unverified build. Simulation results are SIMULATED, not real.
- **Windows clash with #83 (TRIAL2 steps 8a/8b):**
  - With #83 merged, `Runtime()` cannot verify the B6 binding on Windows (`core/safety_binding.py:375`, "Linux descriptor and mount checks unavailable").
  - It therefore latches halt and leaves `rt.autonomy` and `rt.audit` as None.
  - #84's tests, the sim and the daemon then fail: 80-91 failed + 29-31 errors, and the sim drops to 0/41.
- **Decision 33:** #83 stays strictly fail-closed. On the laptop, the JARVIS daemon and safety kernel run inside WSL2 Ubuntu, where B6 can be verified, and the Windows apps talk to it. Meanwhile, #84's tests and sim get a **TEST-ONLY** verified-binding fixture, like the one #83's own tests use, so that they run on Windows. There is **no production bypass**. The fixture is local branch `fix/p4-b6-test-fixture` (0839afd). Its test result and review were not on record when this guide was written.
  - Decision 34 accepts the WSL2 plan (W1-W5, W7-W9, W11). W2/W3/W7 need Aditya to switch the hypervisor boot entry first.
- **Containment = defence-in-depth, NOT a security boundary (Decision 14).** The Python audit hook is relabelled everywhere (code, docs, PR, pitch). Review rounds so far:
  - Round 2 (38f7479) was PASS-WITH-FIXES.
  - Round 3 (24f7048) closed the network escape. For the marshal/bytecode escape, it is HARDER-NOT-CLOSED. Its review was not on record.
  - The real boundary is OS level (AppContainer + Job Object). It is design-only and gets built after the merges (Decision 31).
- Check if reviewed: voice.turn is refused from plan steps (Decision 15); the objection log is ON, and OFF is visible (Decision 6); deploy files match #83 (Decision 24); `10a7838` is kept (Decision 24).
- Decisions: 1-10, 14, 15, 17, 24, 28, 31, 33, 34.

## 5. Javed-only list

1. **Second-person check on owner decisions 1-34** (OWNER-DECISIONS-2026-12-10.md): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34. Record each one in the PR Decision section, or in the records branch for those not tied to a PR (11, 12, 16, 19, 23, 32).
2. **#83 P1-P4 VM systemd proofs** (Decision 22; checklist on #49).
3. **F-103 and F-096**: verify the final corrections against the real entry paths (questions in COUNCIL-f096-f103-design-disposition-1204-r1/RESULT.md).
4. **Whether to make CI a required check.** CI was approved 2026-12-07 as informational only.
5. **Deferred until you are back:**
   - NTI X1 source downloads (Decision 19 item 10; Decision 32 item 12).
   - The R1 account-split / protected-code proposal (Decision 19 item 12; Decision 32 item 13). The F-093 preflight-GO fix depends on it (Decision 21).
   - The narrower signal set (Decision 32 item 3).
   - WSL W6 (throwaway-distro enrollment proof), W10 (start-at-logon), W12 (Windows "hands" agent), W13 (governed WSL runbook stage) (Decision 34).
   - Also deferred past 12-21: the review of which daemon scopes are needed (Decision 3, now 32 scopes).

## 6. First 30 minutes

1. Check the top of this file: "#84 head" and "FINAL TRIAL RESULT" are filled. If FINAL TRIAL is not green through #83, ask Aditya before merging anything after #85.
2. Run `gh pr view <n> --json headRefOid,isDraft` for #80-#87 and compare with section 1. If a head changed, ask why.
3. Read #82 and merge it. Re-run #86's checks; expect both jobs green.
4. Read #86 and merge it. Master turns green.
5. Read #81 (protected `bootstrap.py`) and merge it. Then #87 (protected `safety.py`, `objection.py`).
6. If time remains: #85, then #80.
7. Do not touch #83 or #84. Plan the P1-P4 proofs for #83.

Record your second-person check in each PR's Decision section as you go.

## 7. What this guide did not verify

- I did not run any tests or trials. All counts are copied from TRIAL2-1210.md, PR-EVIDENCE-1210.md, B6-LINUX-1210.md, P4-DEPLOY-SYNC-1210.md and the progress log.
- No full 8-PR trial has used #83 at 9174a46 or any final #84 head. That is the FINAL TRIAL placeholder.
- I did not check whether the #84 local branches (`feat/p4-integrate`, `fix/p4-containment3`, `fix/p4-b6-test-fixture`, `fix/p4-wsl-deploy`) combine cleanly with each other. I also did not check their test results, or the round 3 / fixture reviews.
- I did not read PR bodies or PR comments. I did not check which decision numbers each PR body cites.
- I did not check whether GitHub will start CI on #83 once #86 is on master (#83 has no checks today; its mergeable state read UNKNOWN on 2026-12-10).
- I did verify (git/gh, 2026-12-10):
  - all 8 PR heads, and that all 8 are draft; master is aec1c87;
  - #80 contains a805c41 and ed3db74 but not #82;
  - #83 contains 7bada3f, 10de2ce and b01ed87;
  - b01ed87..9174a46 touches only HARDWARE_RUNBOOK.md;
  - #84 on GitHub lacks 10a7838;
  - the merge-tree pairs in section 2 have no text conflicts;
  - #86 checks: ubuntu fail / windows pass; #80 checks: both pass.
