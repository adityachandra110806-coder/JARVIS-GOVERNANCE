# COUNCIL-b6-enroll-design-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: an independent, READ-ONLY reviewer that issues RULINGS. Change no file.
Owner Aditya delegated rulings to the Council (G-3, 2026-11-28) and is away from the laptop now;
he can overrule. Second-person check: pending (Javed).

## Context
- Owner Decision 47 (2026-12-11) approves BUILDING a reviewed B6 safety-enrollment command on
  branches only; it forbids weakening checks, exempting protected state, removing HALT, merging.
  Read Decisions 18, 20, 21, 22 and 47 in
  C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md
- The design (Opus, read-only): D:\jarvis-work\blockers\DESIGN-B6-ENROLLMENT.md. Read it fully.
- Code: worktree D:\jarvis-work\m1\nproc (01-CORE-ENGINE/core/safety.py, core/bootstrap.py,
  01-CORE-ENGINE/deploy/cp0708/*), runbook 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md Stage 5b.

## Rule on each (APPROVE / REJECT / AMEND with text), with reasons
Q1. Is an operator-attested acknowledgement (operator re-types a hash) acceptable for first-time
    P1 enrollment in this build, or must a signed off-host receipt exist first?
Q2. Should a local copy of the enrollment evidence be kept on the host (new protected state), or
    off-host only?
Q3. VM proof step 7 briefly moves HALT aside on the disposable VM to prove the "HALT absent ->
    refuse" path. Decision 47 says "NOT authorized: removing HALT". Allow this on a disposable VM
    clone only, or rely on hermetic test T4 only?
Q4. Who runs the VM proof: an Opus agent under Decision 47 (disposable linked clone of
    jarvis-cleanbase), or Javed per Decision 22?
Q5. Should real-host use of the command stay VM-only until the WSL2 jarvis-kernel host proof passes?
Q6. (Optional, design §7.3) Add the deploy/cp0708 helpers to ScopeGuard's protected list now
    (protected-file change), or defer as a separate item?
Q7. Overall: may the design proceed to build as written (subject to Q1-Q6 and an independent Opus
    design review running in parallel)?

## Output format (final message)
For each Qn: RULING, REASONS (short), CONDITIONS.
Then: DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
