# COUNCIL-b6r1-interlock-v2-r4 - question sheet (prepared by Claude, 2026-12-14)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decision 58 delegates every interlock design
question to you under G-3 (owner may overrule). No corners cut. Second-person check: pending (Javed).

ONE question - the four Stage 9i hash placeholders.

Facts (verify): worktree D:\jarvis-work\b6r1\final, tip b4a6f08 (runbook-only commits ec4c62f, b4a6f08 on top of the
reviewed code 1573d9c). 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md Stage 9i (~L1547-1552) has
`SHA_MAINT=c44a39ce...` (a literal value, "the helper pin is Stage 5b's") and four lines
`SHA_RBC= / SHA_DC= / SHA_ALERT= / SHA_DROPIN=REPLACE_WITH_REVIEWED_SHA256`, with the comment
"interlock review record <REVIEW-ID>". Stages 3/9 also keep `COMMIT=REPLACE_WITH_REVIEWED_COMMIT` for the operator.
The independent kit review produced the review record D:\jarvis-work\b6r1\REVIEW-interlock-kit.md and
D:\jarvis-work\b6r1\REVIEWED-INTERLOCK-SUMS.txt (5 full sha256s, computed from 1573d9c blobs; unchanged at b4a6f08).
The proof kit (D:\jarvis-work\b6r1\vmproof\guest\il-lib.sh ~L282-301, il_install) extracts the commit's Stage 9i block
VERBATIM and REQUIRES each `VAR=REPLACE_WITH_REVIEWED_SHA256` line to be present exactly once, then fills it on the
guest from the review record (the only edit), so a runbook with literal values would make the kit refuse.
The carried-over plan (written 2026-12-12 by Claude) said "fill the 4 placeholders in the runbook (Stage 9i)" - that
conflicts with the kit design; neither the contract r3.2 nor your r1-r3 rulings appear to say which (check).

Rule: should the committed runbook (a) keep the four placeholders, filled by the operator / kit from the named review
record at use (as now), or (b) carry the four reviewed literal values in git (like SHA_MAINT), with the kit changed to
verify the literals equal the review record instead of filling them? If (b), say whether `<REVIEW-ID>` must also be
filled and with what id, and whether it must land before the final full suites. Give exact replacement texts for any
runbook/contract/kit wording that must change.

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r4", end with the line "END OF RULING".
