# COUNCIL-b6r1-interlock-v2-r1 - question sheet (prepared by Claude, 2026-12-12)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Decision 58 (2026-12-12) authorizes a
full restart-interlock redesign for layout v2 before the Hyper-V reboot and delegates every design question to the
Council under G-3, INCLUDING G5 (which unit the interlock guards); the owner may overrule. The owner wants NO corners
cut. Second-person check: pending (Javed).

Read: the design D:\jarvis-work\blockers\DESIGN-interlock-v2.md (all sections; section 11 has 13 questions), the port
map D:\jarvis-work\blockers\PORTMAP-interlock-v2.md, the code at D:\jarvis-work\b6r1\final (tip f234d72;
01-CORE-ENGINE\deploy\cp0708\*, core\state_writer.py, core\safety_reader.py, core\state_client.py,
core\safety_binding.py, jarvis_platform\__main__.py, repo-root deploy\systemd\jarvis-platform.service), contract
D:\jarvis-work\blockers\CONTRACT-B6-R1.md r2.9 (R-17 ~210, W21 ~321, C8(d) ~731, CQ-4 ~42, 7.2, 7.3, 9.2 items 5 and 13),
prior rulings in D:\jarvis-work\council\ (b6r1-contract-r1 CQ-4; b6-enroll-design-r1 interlock deferral;
b6r1-a14-apparmor-r2), and the proof kit lessons (oneshot units: ExecMainPID and InvocationID are cleared after exit;
never rely on post-exit systemd values; live-test kit shell on a throwaway clone before any HALT-removal run).

Rule on: (A) the design as a whole (APPROVE / AMEND / REJECT); (B) each of the design's section-11 questions, giving
exact text where the contract, runbook, units or code change; (C) G5. (D) Q-12 (Restart=no vs Owner Decision 44
"a crash is still restarted") and Q-6 (post-halt run exits 1, re-records TRIP, needs an HP release to restart) touch an
owner decision: give a RECOMMENDATION with reasons; the owner decides. (E) Any safety gap the design misses (TOCTOU on
the marker, a forged marker by the jarvis uid, the alert unit's own failure modes, the writer socket being stopped,
HALT ordering, ExecStartPre order with the unit's own HALT line, the reader-uid TRIP child's environment and
confinement). (F) The VM proof steps (Clone A A27i-*, Clone B V9-3-interlock): sufficient? exact changes.
(G) Exact contract r3.0 text.
Output: RULING, REASONS, CONDITIONS (exact text, numbered), OWNER-DECISION RECOMMENDATIONS (Q-12, Q-6), DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3, Decision 58). Second-person check: pending (Javed).
