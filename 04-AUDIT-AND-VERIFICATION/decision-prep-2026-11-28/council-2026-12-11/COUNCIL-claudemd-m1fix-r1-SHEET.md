# COUNCIL-claudemd-m1fix-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya requires that
CLAUDE.md changes be verified and put to the Council first (2026-12-11). He can overrule.
Second-person check: pending (Javed).

The M1 fix stack (branch m1/review-fixes, worktree D:\jarvis-work\m1\revfix, tip 4c1ad15) changed
behaviour after your COUNCIL-m1-hostfix-r1 CLAUDE.md text was applied: S2 made the rootless-engine
check a CONTROL for sandbox_test_run; `report` now exits 0 / 1 MISMATCH / 2 no mission / 64 usage and
refuses --out with --verify (64); POSIX repo approvals come from root-owned /etc/jarvis/approved_repos.json
or JARVIS_APPROVED_REPOS, `approved_repos add` refuses on POSIX, `approved_repos check <path>` exists;
S3 keeps the worktree after a HALT; budgets above the ceiling are clamped with a note; S1 only the
daemon reaps its own containers.

The independent review D:\jarvis-work\m1\REVIEW-M1-fixes.md section "Stale docs" lists every now-stale
CLAUDE.md line (154/155, 148, 72/74/149, 150, 151/152/157 and any others) with proposed replacement
text. Verify each claim against the code at 4c1ad15 (jarvis_platform/tools/sandbox_test.py,
jarvis_platform/report/*, jarvis_platform/workspace/approved_repos.py, isolation.py, budget,
daemon/__main__) and your earlier ruling D:\jarvis-work\council\COUNCIL-m1-hostfix-r1-RULING.md.

Rule per line: APPROVE the review's text / AMEND (give the exact replacement text) / REJECT (keep).
Give the final exact text for every CLAUDE.md line to change, so it can be applied verbatim.
Output: per line RULING + exact text; then DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
