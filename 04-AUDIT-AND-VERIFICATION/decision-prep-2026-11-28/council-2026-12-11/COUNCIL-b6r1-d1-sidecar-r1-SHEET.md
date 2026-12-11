# COUNCIL-b6r1-d1-sidecar-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated rulings
(G-3). Second-person check: pending (Javed).

Context: contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md revision 2.1, section 4 (enrollment steps
10 and 12) and 4.7 ("if a SQLite sidecar/interruption check cannot pass as specified, the build stops;
the contract is revised and re-reviewed; no weaker fallback"); your CQ-10 condition in
D:\jarvis-work\council\COUNCIL-b6r1-contract-r1-RULING.md ("Resolve the SQLite sidecar and
interruption checks on the reviewed clone without a weaker verification fallback").

WP-D builder finding D-1 (D:\jarvis-work\b6r1\RESULT-D.md; code: worktree D:\jarvis-work\b6r1\d,
branch b6r1/d-enroll e62e78f, file deploy/cp0708/jarvis-safety-enroll): on a new store SQLite does not
create -wal/-shm when `PRAGMA journal_mode=WAL` runs; it creates them at the first read afterwards
(probe on Windows SQLite 3.49.1; VFS-independent logic, Linux expected the same). The specified step-10
pre-transaction check `_trip_sidecars(current, directory, {})` stats both files, so as written it fails
on every fresh enrollment. Built: after the WAL switch, exactly one read `SELECT count(*) FROM
sqlite_master` (must be 0 for P1), then the specified live checks UNCHANGED against the real, newly
opened sidecars; step 12 the same. No check skipped or relaxed; no post-close fallback. The Linux root
test test_sidecar_facts_after_wal_switch records the clone's real behaviour.

Rule: APPROVE D-1 as a contract revision (give exact replacement text for steps 10 and 12 and any 4.7
note), AMEND (exact text), or REJECT (say what must be built instead). Conditions for proof on clone A.
Output: RULING, REASONS, CONDITIONS (exact text); DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
