# COUNCIL-b6r1-interlock-v2-r5 - question sheet (prepared by Claude, 2026-12-15)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decision 58 delegates every interlock design
question to you under G-3 (owner may overrule). No corners cut. Second-person check: pending (Javed).

Context: diag interlock rehearsal on clone jarvis-b6r1-diag-261215 at b4a6f08 (code = 1573d9c). Evidence
D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-diag-261215-20261214T185740Z\out\steps\ . Diagnosis:
D:\jarvis-work\b6r1\DIAG-A27i-5-1215.md (read the section on A27i-2, A27i-3h, D-IL-V9-rb). Contract
D:\jarvis-work\blockers\CONTRACT-B6-R1.md r3.2 (§7.2 A27i-2, A27i-3h; V9 rows); your rulings r1-r4 in D:\jarvis-work\council\.

ONE question - expected outcome of the probe-drop-in rows.
The product (01-CORE-ENGINE/deploy/cp0708/jarvis-death-check at 1573d9c, ~L104-105 and ~L673-675) credits a refused
start (REFUSED_START) only when the unit's start commands are exactly the reviewed three. The kit's probe drop-ins
(inert probe 'identical' variant and 'norb') remove the unit HALT line (and 'norb' also the restart-block check), so on
A27i-2, A27i-3h and D-IL-V9-rb the product fails closed with UNCORRELATED_STOP, an incident and a writer TRIP, and the
rows (which expect a credited refusal) FAIL. The production-config control D-IL-V9-halt passes. This fail-closed
behaviour is correct per the code; the rows' expectation and the probe design disagree.
Verify the above, then rule: (a) change the kit probe so the 'identical' variant keeps the reviewed start-command
shape (e.g. a non-refusing first command in place of the HALT line), and say what 'norb' (A27i-3h) must then prove and
how; or (b) re-rule these rows' expected outcome under probe drop-ins (e.g. expect UNCORRELATED_STOP + incident + one
correlated TRIP, fail-closed), with exact replacement row text for the contract and what the kit must check; or (c)
another design. Say whether any product change is required (we believe none). State the consequence for D-IL-ARMED
'armed-before' (writer already tripped by the D-IL-V9-rb incident: fresh untripped fixture before D-IL-ARMED, per your
r2 text?). Give exact texts.

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r5", end with the line "END OF RULING".
