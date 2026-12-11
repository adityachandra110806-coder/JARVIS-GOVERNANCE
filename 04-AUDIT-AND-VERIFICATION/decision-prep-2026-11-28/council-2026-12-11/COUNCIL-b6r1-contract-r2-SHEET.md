# COUNCIL-b6r1-contract-r2 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated rulings
(G-3). Second-person check: pending (Javed).

Inputs: contract revision 2 D:\jarvis-work\blockers\CONTRACT-B6-R1.md (read the "r2 change log",
section 3.4a, section 7, section 9.1 CQ-11/CQ-12); your prior ruling
D:\jarvis-work\council\COUNCIL-b6r1-contract-r1-RULING.md; Decision 11 download limits and Decisions
47-50 in C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md;
deploy/wsl/requirements-jarvis-kernel.txt (hash-locked) in D:\jarvis-work\m1\nproc (branch m1/host-pins).

CQ-11 May the Windows host (not the clone) fetch exactly the five pure-Python wheels pytest 9.2.0,
      iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0, each verified against the
      sha256 hashes in deploy/wsl/requirements-jarvis-kernel.txt, copied by scp into the disposable
      clone and used only via PYTHONPATH for the proof runs (A7, A28)? If not, A7/A28 are NOT RUN
      and the SQLite sidecar/interruption items stay UNVERIFIED. (Note: the separate PR #84 Linux
      test lane is also installing Stage 4 capabilities wheels offline into a disposable clone under
      your COUNCIL-pr84-linux-r1 ruling.)
CQ-12 In R1 mode only, may an OUTCOME or LEDGER_COMPLETE result over 131072 bytes be recorded as
      {"oversize_result": true, "bytes": n, "sha256": payload_hash(result)}, with an over-long error
      truncated with a visible suffix — versus refusing the write (action left UNKNOWN, escalates on
      resume)? Consider F-093's "do not prevent required database writes" and audit-evidence integrity.

Output: per item RULING (APPROVE/REJECT/AMEND with exact text), REASONS, CONDITIONS; DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
