# COUNCIL-b6r1-interlock-v2-r7 - question sheet (prepared by Claude, 2026-12-15)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decisions 58, 65, 66 (owner asleep; the
Council decides owner-level questions tonight, owner may overrule; anything irreversible is parked). Second-person
check: pending (Javed).

Your r6 ruling (D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r6-RULING.md) has been implemented, not yet reviewed:
worktree D:\jarvis-work\b6r1\final at 0539fc0 (a17defe runbook, eba4271 code, 0539fc0 tests); builder record
D:\jarvis-work\b6r1\RESULT-r6-code.md (read its "Decisions and open items"); contract r3.4
D:\jarvis-work\blockers\CONTRACT-B6-R1.md; kit record D:\jarvis-work\b6r1\RESULT-interlock-kit.md section r18.

Rule on these implementation questions (exact text where something must change):
1. Negative mount control (r6 §3 item 4): the builder's test introduces a child bind and calls the candidate's own pin
   functions that admission runs before PENDING publication, rather than a full admission, to avoid leaving an incident
   in the live tree. Does that satisfy "proves refusal before the record transition"? If not, specify the required form.
2. Alias refusal scope: jarvis-death-check now refuses any other JARVIS_CLEAN_EXIT* name in EVERY helper mode, so an
   operator shell with such a variable set gets a check error on --status and --replay. Acceptable, or must operator
   read-only modes behave differently?
3. Transient derivatives (r6 §3 "separately reviewed and pinned test derivative with only the literal test unit
   identity adapted"): the candidate binds its identity to the cgroup name jarvis-platform.service; the derivatives
   must still write UNIT=jarvis-platform.service into the record and marker so the RELEASED record and the daemon's
   marker match. Confirm that is the required adaptation (identity check adapted, recorded unit name unchanged), who
   builds them (kit), and how they are pinned/reviewed (REVIEWED-INTERLOCK-SUMS.txt lines?).
4. C8(d) now also requires /etc/systemd/system/jarvis-halt-alert@.service absent (your r6 text lists it; the old code
   did not check it). Confirm.
5. The runbook adds a fifth Stage 9i pin placeholder SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256 for the base unit
   (implementing "verify the base fragment against its independent review pin"); the kit fills it from a new review-
   record line `<sha>  deploy/systemd/jarvis-platform.service`. Confirm this is consistent with r4 and r6 §5.

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r7", end with the line "END OF RULING".
