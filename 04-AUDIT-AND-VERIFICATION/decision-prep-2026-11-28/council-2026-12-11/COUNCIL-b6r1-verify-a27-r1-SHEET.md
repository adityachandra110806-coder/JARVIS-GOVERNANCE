# COUNCIL-b6r1-verify-a27-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated rulings
(G-3). Second-person check: pending (Javed).

Inputs: review D:\jarvis-work\b6r1\REVIEW-D2.md (N-1, N-2; also REVIEW-D F-3); contract
D:\jarvis-work\blockers\CONTRACT-B6-R1.md revision 2.3 (§4.8 verify, §7.2 A27, Stage 12 restore text
~line 1851, §8 Stage 5b/5c); code: worktree D:\jarvis-work\b6r1\d (b6r1/d-enroll 15cabe0,
deploy/cp0708/jarvis-safety-enroll: C8 writer check, B0 inventory, verify).

N-1. Proof step A27 expects a re-run of `enroll commit` on an enrolled host with the writer running
to exit 4. The code refuses earlier with exit 1 at the C8 writer check (nothing written). Rule: amend
A27's expected result to exit 1 with the C8 refusal text (code unchanged, C8 stays first), or other?
N-2. `verify` re-runs the writer/unit inventory and requires HALT as the only halt source, so it works
only before Stage 5c with HALT asserted; after 5c (writer enabled) it exits 4, and Stage 12 restore
re-runs `verify`. Options: (a) document verify as pre-5c only and change Stage 12 to stop the writer
units (and keep HALT) before running verify; (b) add a separate read-only `verify --post-activation`
mode that skips the inventory but keeps every other check (needs a contract change + tests); (c) other.
Which, with exact contract text?

Output: per item RULING, REASONS, CONDITIONS (exact text); DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
