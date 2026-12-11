# COUNCIL-b6r1-contract-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated
rulings to the Council (G-3) and asked that open questions go to the Council; he can overrule.
Second-person check: pending (Javed).

## Inputs (read)
- The reconciled build contract: D:\jarvis-work\blockers\CONTRACT-B6-R1.md (section 0 lists the
  reconciliation choices; section 9.1 lists CQ-1..CQ-9).
- Earlier rulings: D:\jarvis-work\council\COUNCIL-b6-enroll-design-r1-RULING.md,
  COUNCIL-f093-remedy-design-r1-RULING.md; reviews D:\jarvis-work\blockers\REVIEW-DESIGN-*.md.
- Owner Decisions 47-50 (end of C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md).
- Code: D:\jarvis-work\m1\nproc (01-CORE-ENGINE/core/safety_binding.py, core/safety.py, core/bootstrap.py, security/scope_guard.py, security/exec_verify.py).

## Rule on each (APPROVE / REJECT / AMEND with exact text), with reasons and conditions
CQ-1 Store mode root:jarvis-state 01771 (traverse-only; jarvis only stats, never opens the store)
     vs 01775 (every local user can list the store). Note the review's point that pin_directory /
     Directory.verify open directories read-only: does the contract avoid that call for the jarvis
     reader?
CQ-2 Per-reply SCM_CREDENTIALS (client sets SO_PASSCRED) plus socket directory/file ownership
     checks: does this satisfy O-8 "authentication identifies the responding writer under actual
     socket activation"?
CQ-3 SWEEP_PASS binding: accepted only from the sweep unit's own cgroup via SO_PEERPIDFD, one per
     process, >=150 s apart, HALT checked before and after in a short-lived child, heartbeat last.
     Is "no SO_PEERPIDFD (kernel < 6.5, possibly WSL2) -> never a heartbeat" the right fail-closed
     behaviour?
CQ-4 V9 (Decision 50 clone only): keep RESTART_BLOCK present, with a writer restart in the release
     procedure?
CQ-5 Literal JARVIS_CODEX_BIN=disabled sentinel acceptable? Protect security/exec_verify.py now or
     in a separate change?
CQ-6 'jarvis-peer:' prefix on audit actor and trip 'by' fields acceptable?
CQ-7 Deviations from NTI within Decision 47: typed writer, store kept at /srv/jarvis/safety,
     SWEEP_PASS instead of observe/publish split, R2/R3 deferred, recovery/F-108 refused in R1 mode.
CQ-8 A local b6r1/integration stacking branch (never pushed to master, never merged into master)
     consistent with "draft PRs only, no merging"?
CQ-9 May the production-wired objection log (jarvis_platform/__main__.py:81) stay outside the
     writer and unprotected for this build (registry text says "constructed nowhere")?
CQ-10 Overall: may building proceed per the contract's work packages and merge order
     (A -> P1 -> X -> D -> B -> C -> E), subject to these rulings and the parallel Opus contract
     review?

## Output format (final message)
For each: RULING, REASONS (short), CONDITIONS. Then DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
