# COUNCIL-f093-remedy-design-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: an independent, READ-ONLY reviewer that issues RULINGS. Change no file.
Owner Aditya delegated rulings to the Council (G-3, 2026-11-28) and is away from the laptop; he can
overrule. Second-person check: pending (Javed).

## Context
- Owner Decision 47 (2026-12-11) approves BUILDING the F-093/F-094 remedy (and a B6 enrollment
  command) on branches only; forbids weakening checks, exempting protected state, removing HALT,
  merging. Decisions file:
  C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md
  (read 7, 11, 19, 21, 22, 24, 32, 42, 47).
- Findings F-093/F-094 (and F-090, F-092, F-105): C:\Users\DELL\Downloads\jarvis-h0\02-DOCUMENTATION\04-reports-and-reviews\FINDINGS.md
- Prior Council work: C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\COUNCIL-f093-nti-design-1210-r1.md and -r2-addendum.md
- The remedy design (Opus, read-only): D:\jarvis-work\blockers\DESIGN-F093-F094.md (read fully).
- The parallel B6 enrollment design: D:\jarvis-work\blockers\DESIGN-B6-ENROLLMENT.md (it assumes
  B6 manifest protocol 1, daemon-only identity).
- Code: worktree D:\jarvis-work\m1\nproc (01-CORE-ENGINE/core/bootstrap.py, security/scope_guard.py,
  core/safety.py, core/safety_binding.py or wherever require_daemon lives, core/reconciliation_sweep.py).

## Rule on each (APPROVE / REJECT / AMEND with text), with reasons
O-1. B6 manifest protocol 2 (reader_uid; modes 01771/0664/0644, safety DB and witness readable by
     every local user) vs fallback K-2 (B6 stays protocol 1; the reader asks the state writer for
     safety state). Which one, given the B6 enrollment design assumes protocol 1?
O-2a (RQ-1). Moving B6's always-registered default `<data>/jarvis_safety.db` under the new state
     folder: is it a relocation (allowed) or an exemption of protected state (forbidden)?
O-2b (RQ-2). Does Decision 47 release P1's implementation hold behind F-090 review/Council/commit
     and F-092 gate B (per FINDINGS F-094 row), or does that hold still stand?
O-3. VM proof step V9: may HALT be removed on ONE disposable linked clone (never the jarvis-kernel
     host) to prove a real preflight GO and a sweep heartbeat, given Decision 47 "NOT authorized:
     removing HALT"?
O-4. JARVIS_CODEX_BIN / JARVIS_SYSTEMCTL_BIN are unset, so preflight reports
     INVALID_EXECUTABLE_CONFIG. Decision 42 put Codex/F-108 off the product path. What should the
     Night Shift host do (point at a real binary, a reviewed "disabled" configuration, or other)?
     No check may be weakened.
O-5. AppArmor on WSL2 (Microsoft kernel, availability UNVERIFIED): require it active before
     arming, or accept it absent with an honest disclosure (F-093 fix rests on file ownership)?
O-6. Removing /srv/jarvis/safety from the daemon and Night Shift write paths changes Decision 24's
     stated reason. Approve?
O-7. Register notes for F-093/F-094 through the Decision 7 candidates process: draft now, or after
     the VM proof?
O-8. Overall: may the remedy proceed to build as designed (first build = P1, jarvis-state account +
     typed state writer, B6 reader role, AppArmor profile/stop check/tripwire, runbook), subject to
     the rulings above and an independent Opus design review running in parallel? If both designs
     must be reconciled first (O-1), say what the reconciliation must contain.

## Output format (final message)
For each item: RULING, REASONS (short), CONDITIONS.
Then: DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
