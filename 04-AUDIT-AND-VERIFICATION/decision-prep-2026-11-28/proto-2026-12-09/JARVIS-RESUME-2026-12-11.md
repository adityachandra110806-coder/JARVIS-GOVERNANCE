# JARVIS resume block for 2026-12-11 (paste this into the new session)

Repo: C:\Users\DELL\Downloads\jarvis-h0 (master aec1c87; never touch master).
Records: C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\ (and audit-2026-12-10\).

## Read in this order
1. C:\Users\DELL\Downloads\JARVIS-SESSION-RECORD-2026-12-10-B.md (later session; items marked "[lead updates at close]" may have been updated)
2. ...\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md (decisions 1-34)
3. ...\proto-2026-12-09\audit-2026-12-10\PROGRESS-LOG-2026-12-10.md (tail, from "Resumed session (later 2026-12-10)")
4. ...\proto-2026-12-09\MERGE-GUIDE-FINAL-1210.md (if missing, MERGE-GUIDE-DRAFT-1210.md)

## Branch heads to check first (git -C <repo> rev-parse; compare local vs origin)
Origin at last check:
- #80 bundle/docs 2cbb2ff
- #81 bundle/path-safety 7bada3f
- #82 bundle/recovery-lock 1d5df91
- #83 bundle/killswitch-b6 9174a46
- #84 bundle/platform 3b2c206 (push pending)
- #85 bundle/scanner 6087fc1
- #86 bundle/tests-ci ed3db74
- #87 bundle/kernel-safety 10de2ce
Local only:
- feat/f102-approval-broker 0700fc2 (F-102 S1+S2, no PR)
- feat/p4-integrate 3c9dc1f
- fix/p4-containment3 (seen 24f7048), fix/p4-b6-test-fixture (seen 0839afd), fix/p4-wsl-deploy: check whether reviewed and merged into the #84 line.

## What is left
- Close-out items if not done: containment round 3 review, B6 TEST-ONLY fixture, WSL W8/W9 fixes + review, final 8-PR trial, #84 push, final PR bodies, final merge guide, records sync.
- Owner items (Aditya): hypervisor second boot entry (W2) so W3/W7 can run; approve register candidates (REGISTER-CANDIDATES-OPEN-HIGHS.md, REGISTER-CANDIDATE-F093-F094-1210.md); OK for takeown/icacls on leftover .b6-pytest dirs; owner OK before #83 merge; 32-scope review after 2026-12-21.
- Javed items (back 2026-12-21): second-person checks on decisions 1-34; merges in guide order; #83 P1-P4 VM proofs (Decision 22); F-093 account-split R1 proposal; deferred W6/W10/W12/W13.
- F-102 S3-S6 (S4-S6 need Linux, disposable clone only; two reviews per step + final whole-branch review).
- F-093 design (NTI evidence from 3 runs; signal rule, audit deny, account split); F-093/F-094 stay OPEN.
- F-006 and F-002 Track 2B scopes.
- Remaining open Highs from the register.

## Standing rules
- Branches only; never push or merge to master; PRs stay DRAFT; Javed merges.
- Max 12 agents at once; new agents use Opus; no Codex at all.
- PowerShell only (no Bash); UTF-8 without BOM; never pipe strings into ssh/git/python.
- Simulation results always labelled SIMULATED.
- Ask Aditya before registering any finding or taking any irreversible action; record decisions as "Decided by: Aditya (owner) <date>. Second-person check: pending (Javed)".
- Offline Linux runner: install pytest in the user site (Invoke-CloneTests-UserSite.ps1). Never touch jarvis-gateb2; disposable cleanbase clones only.
- After any outage, check each agent's commits/worktree before resuming.
- No personal details in records.

## FINAL STATUS AT CLOSE (2026-12-10, lead) - replaces every '[lead updates at close]' marker above
Owner instruction: stop after the running work finished. All running agents finished; nothing new was started.

### PRs (all DRAFT; nothing merged; master aec1c87)
- Pushed today: #80 bundle/docs -> 7d966cb (FINDINGS conflict fix, runbook 'fake', F-093/F-094 evidence note); #83 bundle/killswitch-b6 -> 9174a46.
- Final bodies posted: #80 #81 #82 #83 #85 #86 #87 (#80 body head line still says 2cbb2ff -> update to 7d966cb). Evidence comments on all 7.
- #84 NOT pushed yet. Its ready, reviewed parts (all local):
  - fix/p4-containment3 @ 2f12eeb (rounds 3-5; round 5 = explicit stdlib-extension allowlist; needs a DEFENSIVE re-check - adversarial probing was stopped by Opus safeguards [cyber]);
  - fix/p4-b6-test-fixture @ ed1e487 (review PASS-WITH-NITS, fixes applied; full suite with all 8 PRs merged = 3595 passed / 0 failed; standalone sim on that merge not finished - low memory; run 'python -m jarvis_platform.sim run-all' in D:\jarvis-work\scratch\b6fix-probe3\01-CORE-ENGINE, then remove that worktree);
  - fix/p4-wsl-deploy @ d795003 (review PASS-WITH-NITS, all F1-F12 fixed; G4 open);
  - feat/p4-integrate @ 3c9dc1f (deploy sync, Decision 24).
- NEXT for #84: defensive re-check of 2f12eeb -> merge the three fix branches into feat/p4-integrate -> platform/sim/kernel -> final 8-PR trial -> push bundle/platform -> post body (pr-bodies-1210\final\PR-84.md, fill PENDING) + evidence -> finish MERGE-GUIDE-FINAL-1210.md placeholders and replace Downloads\JARVIS-MERGE-GUIDE-2026-12-10.md.

### Kernel work (local branches; Decision 35/37: draft PRs once green + 2 reviews + Linux)
- F-102: S1+S2 complete (0700fc2, Linux PASS). S3 committed 4b7f57f (237 tests, 30/30 mutations) - needs reviews A/B + Linux.
- F-006: 7973769 - reviews A (PASS-WITH-NITS) and B (PASS-WITH-FINDINGS) done; Linux PASS (2 real-FS tests ran). Next: fix round (tests for vanished-ancestor / access-error / depth-limit branches; verdict wording), rebase onto ccb1f40 per scope, Council follow-up + register candidates for 2 pre-existing Medium gaps (symlinked path walk; daemon-owned dir chmod).
- F-002 Track 2B: d088095 - reviews A (PASS-WITH-NITS) and B (PASS-WITH-FINDINGS; 2 Medium: --verify/--history recreate store; recording needs full Runtime) done. Next: fix round, then Linux run.

### Owner items
- Hypervisor second boot entry (WSL2-KERNEL-DESIGN-1210.md s4) -> then jarvis-kernel distro + W7 probe.
- Leftover folders need an ADMIN PowerShell (owned by CodexSandboxOffline): D:\jarvis-work\b6 and 6 'UsersDELL*' dirs in the repo root.
- Small decisions: register candidates C-1..C-9 + Windows timeout candidate; PWA outbox rejected-change policy; #83 runbook N7/N9.
- Owner decisions today: 11-38 in OWNER-DECISIONS-2026-12-10.md.