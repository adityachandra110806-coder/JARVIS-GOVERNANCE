# CHANGES: final PR bodies #80-#87 (2026-12-10)

Files only. Nothing on GitHub was edited; nothing was pushed or committed.
Start point: the drafts in `..\PR-80.md` .. `..\PR-87.md` and `..\PR-BODIES-NOTES.md`.
Sources added: OWNER-DECISIONS-2026-12-10.md (Decisions 1-35), PROGRESS-LOG-2026-12-10.md (later part), PR-EVIDENCE-1210.md, TRIAL2-1210.md, B6-LINUX-1210.md, B6-RUNBOOK-ENROLLMENT-1210.md, REVIEW-B6-RUNBOOK-1210.md, P4-DEPLOY-SYNC-1210.md, FIX-P4-REVIEW2/3-1210.md, REVIEW-FIX-P4-38f7479.md, OS-SANDBOX-DESIGN-1210.md, WSL2-KERNEL-DESIGN-1210.md (via Decision 34), the posted evidence comments on #80 and #83, `gh pr view <n> --json headRefOid`, local `git for-each-ref`, and a read of `tools/interpreter_trace.py` at `origin/bundle/scanner`.

## Heads (gh pr view, 2026-12-10)
| PR | Branch | Head |
|---|---|---|
| #80 | bundle/docs | 2cbb2ff781c5504c443fd38835bfd1b82acaa8c2 |
| #81 | bundle/path-safety | 7bada3ffb3ffaa3f4e319c92a6eba5c3361bb652 |
| #82 | bundle/recovery-lock | 1d5df913e872faf70f32a22545f73eca7948329c |
| #83 | bundle/killswitch-b6 | 9174a462375dfcdd9c3e79a7eb3ae2d29cee86ae |
| #84 | bundle/platform | 3b2c20664cd84ffb2af9fa2d56e3ddcadbfabfbb (local feat/p4-integrate at 3c9dc1f, fix/p4-containment3 at 24f7048, fix/p4-b6-test-fixture and fix/p4-wsl-deploy in progress) |
| #85 | bundle/scanner | 6087fc1c20b6cb572b059d1f7a24fb72bef3891c |
| #86 | bundle/tests-ci | ed3db74ab702e04ad5e12c921750e22a5347abb7 |
| #87 | bundle/kernel-safety | 10de2ceb1ba9474fc52cfe36e569b94829e1da85 |

## Changes in every body
- Head hash line added.
- Full merge order stated with the PR's position: #82 → #86 → #81 → #87 → #85 → #80 → #83 (DRAFT, DO NOT MERGE until Javed's P1-P4 VM proofs, Decision 22) → #84 (DRAFT, DO NOT MERGE; after #83, Decision 24; Windows needs the kernel in WSL2, Decision 33).
- The "Evidence: see PR-EVIDENCE-1210.md comment" placeholder replaced with the real counts (PR-EVIDENCE-1210.md for #81/#82/#85/#86/#87; posted comments for #80/#83; TRIAL2 step results).
- Trial-merge citations moved from the earlier 7-of-8 trial to TRIAL2-1210.md (all 8, no textual conflicts) where applicable.
- Footer now ends with the Claude Code line plus the session link.
- Each Decision section ends with an explicit "pending" statement.

## Per PR
### #80
- Pushed state recorded (`2cbb2ff`, fast-forward from `6285d57`, Decision 17); commits moved from "local, not yet pushed" to "added and pushed".
- "Together with #84" removed: Decision 30 (normal order after #82/#86; #84 carries its own template fix).
- #48 register change: pending → Decided by Aditya 2026-12-10, Decision 26.
- #39-#44: "work round authorized 2026-12-03" now cited as the owner's content decision, Decision 29 (dated 2026-12-10).
- Test evidence: TRIAL2 step 6 (2522 passed, 0 failed).
- Decision 30 entry added. No pending items.

### #81
- Evidence: real Windows counts at head (2 failed F-122 / 2371 passed). Linux note via #83 (B6-LINUX-1210.md). TRIAL2 step 3 (2394 passed).
- Merge-order text updated (#83 already contains this PR at `324fe5f`). No pending items.

### #82
- #36: Decision 29 cited. Evidence: Windows head counts (2041 passed + F-122 pair). TRIAL2 step 1.
- Zero-winner CI candidate moved into Known gaps (was only in NOTES item 19). No pending items.

### #83
- Pushed state recorded (`9174a46`, fast-forward from `b4a6a1e`). Placeholder "runbook enrollment commit" replaced with `bb75ac1`, `b01ed87`, `9174a46` and what each contains.
- Runbook enrollment approval and `074eaab` bootstrap wording: pending → Decided, Decision 25 (a)+(b), conditions met (9174a46; B6-LINUX-1210.md).
- Added Decisions 20, 21, 22, 24, 33 entries.
- Reviews: REVIEW-B6-RUNBOOK-1210.md (PASS-WITH-FIXES) and what fixed each finding; 074eaab nits F-1/F-2 confirmed fixed in `bb75ac1`.
- Test evidence: Windows kernel at `b01ed87` (2551 passed + F-122 pair); TRIAL2 step 7 (2663 passed, 0 failed); Linux B6-LINUX-1210.md (0 failed at every commit with user-site runner; focus run 411 passed with 2 runner-only failures; the 32 earlier failures explained).
- Known gaps rewritten: preflight cannot reach GO (Decision 21, F-093), Stage 5b STOP (Decision 20), Stage 12 backup excludes the safety store, N7/N9 follow-ups, Windows cannot verify the binding (Decisions 33/34). "Linux run not yet on record" gap removed (now on record).
- Semantic conflict with #84 on Windows stated (TRIAL2), with the fix on #84's side.

### #84
- Header: DO NOT MERGE, must merge AFTER #83 (Decision 24), Windows needs WSL2 kernel (Decision 33); Decision 14 label kept (defence-in-depth, NOT a security boundary); SIMULATED labels kept.
- Part 4 list extended: `38f7479` (round 2 + Decisions 14/15), `3c9dc1f` (deploy sync, Decision 24), round 3 `24f7048`, B6 test fixture, WSL deploy fixes.
- Placeholders inserted exactly as "[PENDING: containment round 3 / B6 test fixture / WSL deploy — lead fills]" for: round-3 review and merge; fixture commit/review/counts; WSL deploy commit/review; trial result with #83 + #84 + fixture; round-3/fixture/WSL counts.
- "Together with #80" removed (Decision 30).
- `10a7838` vs Decision 1: pending → Decided, Decision 24 (amends Decision 1 for deploy files; keep `10a7838`).
- Phone LAN: delegated → Decided, Decision 28 (off until HTTPS).
- Added Decisions 31, 33, 34 entries; owner item 9 (`jarvis-platform.service` ReadWritePaths) answered by Decision 34 W8.
- Reviews: REVIEW-FIX-P4-38f7479 (PASS-WITH-FIXES) and FIX-P4-REVIEW3 added.
- Test evidence: `38f7479` and `3c9dc1f` counts; sync-test standalone/merged/negative-control; TRIAL2 failure with #83 (80-91 failed, sim 0/41) and its cause.
- Known gaps: sandbox residuals per rounds 2/3; WSL2 plan (W1-W5, W9; deferred W6/W10/W12/W13); PWA outbox deferral; `/var/lib/jarvis-interlock` must exist; stale CLAUDE.md sentence.
- F-102 (Decision 16) and F-006/Track 2B (Decision 35) stated as not in this PR.

### #85
- #31/#32/#33: pending → Decided, Decision 27.
- NOTES item 10 resolved: at `6087fc1`, `tools/interpreter_trace.py` implements option (c) exit codes 0/1/2/3 and the runbook line says any non-zero exit = stop. The "lead should confirm" gap removed.
- Evidence: Windows head counts (2112 passed + F-122 pair; xfail 26→5); scanner HIGH 10→9, CRITICAL 0. No pending items.

### #86
- #37: Decision 29 cited. Evidence: Windows head counts (2024 passed, 0 failed). TRIAL2 step 2. No pending items (#57 owner record is optional).

### #87
- Decision 13 spelled out (exact superseded tests named) and listed; Decision 35 (F-006 / Track 2B local only, push needs fresh owner OK) added to follow-ups and Decision section.
- Evidence: Windows head counts (2062 passed + F-122 pair). TRIAL2 step 4. No pending items (optional confirmation of the slot scope).

## Remaining pending decisions (Aditya)
1. **Register candidates C-1..C-9** (audit open Highs, REGISTER-CANDIDATES-OPEN-HIGHS.md): approve the list before registration (Decision 7). Also CANDIDATE-WINDOWS-SUBPROCESS-TIMEOUT-1210.md (not registered).
2. **PWA outbox: permanently rejected changes** (drop or quarantine), deferred in FIX-P4-REVIEW2 (#84).
3. **#83 runbook follow-ups N7 and N9**: when/whether to do them (N9 before any interlock install).
4. **Pushes of local-only work**: F-102 S1/S2 (branch feat/f102-approval-broker, review gates complete, no PR) and F-006 / F-002 Track 2B (Decision 35 says push needs a fresh owner OK).
5. **Deferred items awaiting Javed's return** (no action until then): Decision 19 items 10 and 12; Decision 32 items 3, 12, 13; Decision 34 W6, W10, W12, W13; scope review of the 32 daemon scopes (Decision 3, after 2026-12-21); F-086 campaign banner edits.
6. **Leftover test dirs with deny ACLs** (orphan .b6-pytest dirs): owner OK needed for takeown/icacls.
7. **Optional confirmations** (not required by any rule): #57's added skip (#86); the slot scopes of #81 (F-115 added) and #87 (Track 2A added); whether the 2026-12-08 89/89 run counts toward any of P1-P4 (Javed's call under Decision 22).
8. **Posting these bodies**: Decision 17 names pushes to #80/#83/#84 only. Editing the bodies of #81, #82, #85, #86, #87 is a GitHub change no recorded decision names explicitly (NOTES item 22); the lead should confirm before posting.

Owner actions (not decisions): enable Hyper-V/WSL2 via a second boot entry (Decisions 33/34 W2; W2/W3/W7 wait on it).

## Still to fill (lead) in #84
Every "[PENDING: containment round 3 / B6 test fixture / WSL deploy — lead fills]" marker: round-3 review verdict and final hash on feat/p4-integrate; B6 test-fixture commit, review and counts with #83 merged; WSL deploy (W8/W9) commit and review verdict; the 8-PR trial result with the fixture.

## NOTES items now resolved
1 (merge guide order: bodies use the current order), 3 (Decision 30), 4 (Decision 24), 5 (Decision 22), 7 (#83 hashes filled; #84 placeholders kept for in-progress work), 8 (nits fixed in bb75ac1), 9 (Decision 29), 10 (verified in code), 13 (Decision 28), 15 (stated as a known gap in #84), 24 (Part 4 list extended).
