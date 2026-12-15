# COUNCIL-b6r1-interlock-v2-r3 - question sheet (prepared by Claude, 2026-12-14)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decision 58 delegates every interlock design
question to you under G-3 (owner may overrule). The owner wants NO corners cut. Second-person check: pending (Javed).

Your r2 ruling: D:\jarvis-work\council\COUNCIL-b6r1-interlock-v2-r2-RULING.md. Contract r3.1:
D:\jarvis-work\blockers\CONTRACT-B6-R1.md (L1651 carries your r2 Linux-gate text). Worktree D:\jarvis-work\b6r1\final
at 1573d9c. Kit record: D:\jarvis-work\b6r1\RESULT-interlock-kit.md (r13 section, last bullet).

ONE question - the Linux interlock test count.

Your r2 ruling (and contract r3.1 L1651) says: "Require all 12 named Linux interlock cases and their collected parameter
variants to pass." Verify yourself: 01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py has 10 `test_l_` functions
(+3 `test_lr_`) at every interlock commit (f2060f0, 07282b1, 1573d9c). The figure 12 came from the code review
(D:\jarvis-work\b6r1\REVIEW-interlock-code.md L86, "T2L Linux tests (12)"), was copied into the r2 question sheet
(item 8) by Claude, and from there into your ruling. No commit ever held 12 `test_l_` functions. Check whether the
reviewer's 12 counted something else (for example other Linux-only, skip-on-Windows tests in the T2L set) and say so.

Rule: (a) restate the gate with the correct cases (e.g. every `test_l_` function in that file at the final reviewed
tip, named, with parametrized variants, none skipped), or (b) name the missing cases that must be written first, with
what each must prove. Give exact replacement text for contract r3.1 L1651's sentence and state what the kit's
g07i-interlock-linux.sh `l` gate must require (count/names). Note any other place your r2 text depends on "12".

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r3", then the ruling, then exact texts, and end with the
line "END OF RULING".
