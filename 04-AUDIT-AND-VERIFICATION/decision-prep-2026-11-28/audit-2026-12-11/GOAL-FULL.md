# GOAL (full text): Finish the read-only JARVIS audit + Vision v5.0 gap analysis and deliver an actionable ROADMAP

Approved plan: C:\Users\DELL\.claude\plans\pasted-content-id-bafa-comple-unified-breeze-of-a3e3d62f-5bbc-4806-b4a2-e5f7d3e018a2.md. Main deliverable: ROADMAP-TO-VISION-2026-12-11.md; everything else is evidence for it.

Reports: C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\audit-2026-12-11\
Scratch: D:\jarvis-work\audit-1211\ (logs\, data\, pt\, worktrees merge8, merge12)

## State so far (do not redo)
- Phase 0 baseline done: logs\phase0-*.txt. Real repo status = `?? rel.db` only.
- Detached throwaway merges: merge8 = master + PRs #82,#86,#81,#87,#85,#80,#83,#84 (HEAD a1b85e5); merge12 = merge8 + feat/p4-integrate 3c9dc1f, fix/p4-containment3 2f12eeb, fix/p4-b6-test-fixture ed1e487, fix/p4-wsl-deploy d795003 (HEAD b74ce9a).
- Phase 1: agent-1-kernel, agent-2-platform, agent-3-capabilities-deploy, agent-4-security, agent-5-docs, agent-6-vision-map .md + VISION-ITEMS.md in reports folder.
- Phase 2 (Windows): master 2022 passed / 3 failed (2 known F-122 strict-XPASS, 1 drive-dependent env); merge8 3252 passed / 80 failed / 29 errors (PR #83 B6 KillSwitch fail-closes on non-Linux; + 3 deploy-runbook sync); merge12 log logs\p2-merge12-pytest.txt; interpreter_trace master 0 CRITICAL / 10 HIGH.
- Phase 3-4 (COMMAND-LOG.md): R1 PASS; R2 daemon refused on Windows (exit 3, 7 blockers); R3 API 401/503/404/409, p50 2.2 ms, bugs: 500 on autonomy POST, 500 TripPersistenceError on /api/halt; R4 [TEST-WAIVER] can't start on Windows; WSL2 can't start (virtualization off).

## Remaining steps
1. merge12: record counts vs claimed 3595/0. If green, run R4/R5/R6 (agent-2 report §8) in merge12 with fresh data dirs [TEST-WAIVER], R7 sim+eval [SIMULATED], interpreter_trace on merge12.
2. Linux (after Windows suites): D:\jarvis-work\scripts\Invoke-CloneTests-UserSite.ps1 -SpecFile D:\jarvis-work\audit-1211\linux-spec.json -Memory 3072 (background). Never touch jarvis-gateb2 / jarvis-cleanbase directly.
3. Phase 5: score AC1-AC8; AC3 via scratch fixture repo; container = NOT TESTED (no Docker); 7-night = NOT TESTED.
4. Phase 6: scratch-only failure injection (corrupted DB copy, missing config, 10 concurrent API calls, malformed plan to plan_safety) + applicable agent-4 safe checks; spot-check ≥3 claims per agent.
5. VISION-SCORECARD.md: agent-6 tables corrected by runtime evidence; SHIPPED and PENDING % with method: (a) AC1-8 scored 0/0.5/1, (b) L1-L6, (c) PH1.1-1.10, (d) each S1-S5, (e) Tiers 1-3 (Tier 4 excluded). Never code-volume based.
6. FEATURE-MATRIX.md: every major feature PASS/PARTIAL/FAIL/NOT TESTED/NOT IMPLEMENTED/UNVERIFIED + procedure + evidence.
7. FINDINGS-AUD-1211.md: AUD-1211-NNN, categories A-G, all 10 fields, confirmed vs suspected vs unverified. Do not register in FINDINGS.md.
8. AUDIT-REPORT-2026-12-11.md: 18 required sections + Vision Gap Analysis; §17 points to roadmap.
9. ROADMAP-TO-VISION-2026-12-11.md: (1) where we are + %; (2) milestones M0 land 8 PRs + #84 fixes + fix Windows/B6 test failure, M1 Night Shift L1-L6 (exit = AC1-AC8), M2 Phase 1 commercial, M3 Stages 2-3, M4 Stage 4, M5 Stage 5; (3) work packages WP-xx: goal, vision IDs, reuse paths, new work, dependencies (owner/Javed/Council), acceptance test, size S/M/L, risk, writer+reviewer; (4) critical path + day-by-day next 2 weeks incl. what Aditya must provide/decide; (5) stop/defer/drop list; (6) decisions for Aditya with recommendations; (7) risks. Must address host decision: kernel needs Linux, WSL2 needs virtualization, Docker needed for L3. Traceability: every WP → ≥1 vision ID + ≥1 evidence; every non-COMPLETE vision item covered by a WP or the defer list.
10. Cleanup: git worktree remove --force merge8 and merge12, git worktree prune (leave b6fix-probe3); verify 15 refs, git status, rel.db hash match Phase 0; record in report; one-line memory pointer.
11. Short summary to Aditya: headline %, top 5 next actions, file paths.

## Rules
- Read-only: no edits/commits/pushes/branch changes in the real repo; no pip, network or keys (those tests = NOT TESTED); write only to scratch + reports folders.
- PowerShell only; never pipe strings into git/ssh/python. Max 6 Opus agents, no Codex. No sandbox-escape crafting.
- Label [SIMULATED] / [TEST-WAIVER]. Prior records = E0. Every number from command output.
- ~3 GB free RAM: heavy jobs one at a time.
- If context runs low: stop at a phase boundary after writing a resume note in the reports folder.
- DONE = 5 report files written, scratch cleaned, integrity check passed.
