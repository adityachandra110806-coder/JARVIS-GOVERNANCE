# COUNCIL-claudemd-b6r1-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya requires CLAUDE.md
changes to be verified and put to the Council first. He can overrule. Second-person check: pending (Javed).

The blocker work (contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md revision 2.5) changes behaviour
that CLAUDE.md describes. Builders proposed CLAUDE.md text but did NOT edit CLAUDE.md:
- P1 (role-scoped preflight, F-094): proposed line in D:\jarvis-work\b1\RESULT-p1.md (search "CLAUDE.md").
- WP-X (Codex-disabled mode, Decision 49): proposed text in D:\jarvis-work\b1\RESULT-codex-disabled.md section 6.
- WP-E (R1 runbook/ops): proposed text in D:\jarvis-work\b6r1\RESULT-E.md (JARVIS_STATE, JARVIS_CODEX_BIN,
  JARVIS_SYSTEMCTL_BIN in Environment; R1 / Stage 5b / Stage 5c status; runbook section count 17 -> 18).
Current CLAUDE.md: worktree D:\jarvis-work\b6r1\e (branch b6r1/e-ops-runbook, based on m1/review-fixes,
which already carries your earlier CLAUDE.md rulings). Code to verify claims: worktrees D:\jarvis-work\b6r1\e
(runbook/deploy), D:\jarvis-work\b6r1\integ-dry (A, P1, X, D, B stacked), D:\jarvis-work\b6r1\c (WP-C, in progress:
state client, SafetyReader, R1 wiring).

Rule on each proposed change: APPROVE / AMEND (exact replacement text, naming the CLAUDE.md line or section) /
REJECT / DEFER (e.g. "re-submit after WP-C lands" for anything depending on WP-C's final behaviour). Keep claims
within evidence (nothing ran on Linux/host yet; F-093/F-094 stay OPEN; R1 is built, not deployed).
Output: per item RULING + exact text; then DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
