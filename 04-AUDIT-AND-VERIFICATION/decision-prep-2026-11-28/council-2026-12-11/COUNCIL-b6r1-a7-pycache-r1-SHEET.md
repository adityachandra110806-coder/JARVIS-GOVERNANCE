# COUNCIL-b6r1-a7-pycache-r1 — question sheet (prepared by Claude, 2026-12-11 ~22:15)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner is away and asked that
questions go to the Council (G-3). Second-person check: pending (Javed).

Clone A proof run 3 (D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-a-261211-20261211T163240Z\out\steps\06-A7.out),
code b6r1/integration-final 35b4241 (tests since fixed in d9d8215, test-only). A7 ran the LR suites as real
root with `cd /srv/jarvis/app && PYTHONPATH=/srv/jarvis/prooftools/site /srv/jarvis/venv/bin/python -B -m pytest
-s -p no:cacheprovider ...` (Council CQ-11 command-scoped PYTHONPATH). The kit's own hygiene check
A7-no-cache then found `/srv/jarvis/app/core/__pycache__` and `/srv/jarvis/app/infrastructure/__pycache__`.
Cause: `-B` covers only the pytest process; child processes, in particular the enrollment command which the
contract and runbook require to run as `sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll`
(the script enforces -I), ignore PYTHONDONTWRITEBYTECODE under -I and, as root, write root-owned bytecode into the
root-owned app tree. Same would happen at real enrollment (runbook Stage 5b). The caches are root-owned, not
writable by jarvis/jarvis-state; Stage 3 tree checks (root-owned, go-w) still pass.
Code: worktree D:\jarvis-work\b6r1\final (deploy/cp0708/jarvis-safety-enroll: how it checks -I / sys.flags);
contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md r2.7 §4.1, §7.2 A7, §8.3 Stage 5b; kit D:\jarvis-work\b6r1\vmproof\guest\g07-lr-suites.sh.

Options: (a) add `-B` to the enrollment invocation everywhere (contract §4/§8.3, runbook, README, kit, tests;
verify the script's -I check accepts -I -B) so enrollment never writes bytecode; (b) keep the invocation; make the
A7 hygiene check FAIL on any .pytest_cache or any non-root-owned / group- or other-writable __pycache__, and RECORD
root-owned __pycache__ as a disclosed finding; (c) both; (d) other.
Also: may the clone A proof be re-run immediately with the test-only fixes (d9d8215) plus your chosen handling?
Output: RULING, REASONS, CONDITIONS (exact text where contract/runbook change); DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
