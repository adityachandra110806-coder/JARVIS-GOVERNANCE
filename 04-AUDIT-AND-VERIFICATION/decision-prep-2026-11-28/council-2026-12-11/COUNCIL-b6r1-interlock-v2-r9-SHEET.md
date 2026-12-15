# COUNCIL-b6r1-interlock-v2-r9 - question sheet (prepared by Claude, 2026-12-15)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decisions 58, 65 and 66: the owner is asleep;
the Council decides owner-level questions tonight; the owner may overrule; anything irreversible is parked.
Second-person check: pending (Javed).

Diag rehearsal 3 (clone jarvis-b6r1-diag-261215c, commit 59e9863, reviewed kit r22) evidence and diagnosis:
D:\jarvis-work\b6r1\DIAG3-1215.md (read fully; run dir D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-diag-261215c-*).
Real admission now works (A27i-4 two clean cycles PASS, D-IL-ARMED PASS). Your rulings r1-r8 in D:\jarvis-work\council\.

Rule on (exact text where something changes):
1. r8 refusal detail (DIAG3 item 2): r8 requires `BindingError: <child> directory is not on the interlock directory
   mount`, but at 59e9863 open_child() goes through Directory.open (jarvis-death-check:508), which raises
   `BindingError: unexpected file mount: <child>` (safety_binding.py:297, byte-identical by r6) before the named check
   (jarvis-death-check:515-516) can run. The refusal is correct and every other r7/r8 check passed. Choose: (C) amend r8 to
   the detail the code emits (state the exact expected detail per child), kit-only change; or (P) move the mount check
   earlier in open_child() (changes the pinned death-check -> re-pin everything, new code review). Say which and why.
2. A27i-7-refusing (DIAG3 item 6): with the writer socket still active, the TRIP child's request may be queued, so it
   reports delivered=UNKNOWN and the product records INDETERMINATE (jarvis-death-check:1051-1089); r1 text expects
   UNCONFIRMED. Is INDETERMINATE the correct expected outcome for that control (r2 Condition 7 text)? Exact row text.
3. A27i-3d scope (DIAG3 item 3): the fixture probe for the late-flag test has one start precommand, so the product's
   exact-list check yields UNCORRELATED_STOP + one TRIP - the same fail-closed behaviour your r5 option (b) ruled for
   A27i-2/3h/V9-rb. Does r5 cover A27i-3d (expect the common probe incident evidence in addition to the late-flag final
   refusal, exit 3 and record restored to RELEASED)? Exact row text for contract r3.7.
4. A27i-8b (DIAG3 item 7): writer frozen, handler killed, after thaw the writer served the queued TRIP ("may have
   committed"). Confirm expected: at most one TRIP, from the recorded child PID, never zero-required.
5. Confirm the remaining DIAG3 items (A27i-5f/5g marker expectation, lock-holder fix, replay judged by incident id,
   8c-ok exit 0 on delivered alert, 8d-second per-source judge) are kit corrections needing no ruling.

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r9", end with the line "END OF RULING".
