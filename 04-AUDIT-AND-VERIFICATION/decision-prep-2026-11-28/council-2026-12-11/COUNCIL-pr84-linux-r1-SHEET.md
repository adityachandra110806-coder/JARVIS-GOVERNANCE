# COUNCIL-pr84-linux-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated rulings
(G-3). Second-person check: pending (Javed).

Your ruling 8a (D:\jarvis-work\council\COUNCIL-open-items-pr-decisions-r1-RULING.md) requires "green
Windows and clean-Linux evidence for the exact #84 candidate" before PR #84 is updated.

Evidence:
- Windows full suite at merge-trial tip f5a4f93 (master + #82,#86,#81,#87,#85,#80,#83 + candidate):
  3697 passed / 0 failed (D:\jarvis-work\m1\logs\trial-final; D:\jarvis-work\m1\RESULT-pr84-candidate.md).
- Linux full suite at f5a4f93 on a clean disposable clone (offline; no Pillow/OpenCV/Playwright):
  D:\jarvis-work\linux-runs\pr84-trial-f5a4f93\out\ (trial-full.txt): 3382 passed, 7 failed, 9 errors.
  All 16 are ModuleNotFoundError for PIL / cv2 / playwright (7 collection errors in capabilities
  tests and test_fable_periph_capabilities_validation.py; sim F02/F03/F04 + report test; three
  capabilities tests). No containment denial, no EAGAIN.
- The optional-dependency skip handling (WP-00b, m0/test-parity) is in the stacked M1 PR, not #84.
  HARDWARE_RUNBOOK Stage 4 makes capabilities/requirements.txt installation mandatory on a host.
- Candidate review: D:\jarvis-work\m1\REVIEW-pr84-candidate.md (PASS-WITH-FIXES, no code blocker;
  its only BLOCKING item was this Linux result).

Rule: (A) the evidence satisfies 8a with the 16 failures disclosed as missing-optional-package
failures fixed by the stacked M1 PR; or (B) a Linux run with Pillow/OpenCV/Playwright installed in
the clone is required first; or (C) other (say exactly what). Then: may PR #84 be updated now
(fast-forward bundle/platform to cand/pr84-1211 c3ad34b = reviewed 21532d6 + conftest docstring close)?

Output: RULING, REASONS, CONDITIONS; DISSENT/RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
