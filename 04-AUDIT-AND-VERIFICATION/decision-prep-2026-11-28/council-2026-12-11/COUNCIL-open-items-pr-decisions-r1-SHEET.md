# COUNCIL-open-items-pr-decisions-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: an independent, READ-ONLY reviewer that issues RULINGS. Change no file.
Owner Aditya delegated these items to the Council explicitly on 2026-12-11 ("Use ChatGPT Council")
under G-3 (2026-11-28); he can overrule. Second-person check: pending (Javed).

Records to read:
- Owner decisions (1-50): C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md
- Audit + roadmap (decisions D-A..D-J, AUD findings): C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\audit-2026-12-11\ROADMAP-TO-VISION-2026-12-11.md, FINDINGS-AUD-1211.md, AUDIT-REPORT-2026-12-11.md
- Findings register: C:\Users\DELL\Downloads\jarvis-h0\02-DOCUMENTATION\04-reports-and-reviews\FINDINGS.md
- M1 logbook (all phases, candidate findings): D:\jarvis-work\m1\LOGBOOK-M1.md; RESULT-wp00c.md (section 5), REVIEW-*.md, SPOTCHECK-fixes.md, FINDING-CANDIDATES-p4.md in D:\jarvis-work\m1\
- Code: D:\jarvis-work\m1\nproc (branch m1/nproc-linux-fix, includes integrate/m1-night-shift)
- Rule on PR records: every PR touching protected files or findings carries a Decision section
  (what / who / why), format "Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed)."

## Items (rule APPROVE / REJECT / AMEND with exact text, plus reasons and conditions)
1. jarvis.timer: Decision 46's kernel rule cuts unit names at '.', so `jarvis.timer` (and any
   `jarvis.<suffix>`) is also permanently denied auto-recovery. Keep that, or narrow it?
2. D-G: register the audit findings AUD-1211 items 001-008, 011, 013, 015 and 027 (after checking
   overlap with F-093/F-094) through the Decision 7 candidates process? Give the list to register.
3. Three candidate findings: (a) core/f108_clock.py two-step latch race (spurious fail-closed, no
   production caller); (b) /usr readable inside the Linux containment; (c) the Decision 44 unit's
   NoNewPrivileges/RestrictNamespaces/ProtectHome may block the rootless engine (WP-04 default).
   Also (d) the 2026-12-11 Linux RLIMIT_NPROC per-uid finding fixed on m1/nproc-linux-fix
   (COUNCIL-nproc-linux-r1). Register each as a candidate, or not, with severity.
4. WP-00c FINDINGS register updates (RESULT-wp00c.md section 5): approve, reject or amend each.
5. D-H: first nightly target repo (roadmap recommends a disposable copy of jarvis-h0 itself, then a
   small external fixture repo).
6. D-I: when to fix S-1 (governance DBs writable by the daemon) — note the F-093 remedy design
   (D:\jarvis-work\blockers\DESIGN-F093-F094.md) now proposes a jarvis-state account split.
7. D-J: investor wording until M1 exits (roadmap proposes "Governed safety kernel + platform, Night
   Shift in build; live demo on Linux host", simulated results labelled [SIMULATED]). Give exact text.
8. PR Decision sections. Draft the exact Decision section text for each draft PR below (what is
   decided, who, why, conditions). Keep each under 12 lines:
   a. PR #84 update: the 4 local #84 fix branches (WSL/Linux containment fixes) pushed to PR #84.
   b. Stacked draft PR "M1 Night Shift" = integrate/m1-night-shift (ec1c093): task intake, repo
      isolation, sandbox runner, halt watcher, BudgetGuard, evidence/Morning Report, sandboxed test
      runs, host scripts, wiring, approved-repo registry + git hardening, Decision 46 kernel deny.
      Decisions 39-46. Windows suite 4615 passed / 0 failed; Linux 4 failed (fixed in d).
   c. m1/pin-sandbox-base (4e2e808): digest-pin python:3.12-slim in deploy/sandbox/Dockerfile.
   d. m1/nproc-linux-fix: Linux RLIMIT_NPROC real-uid ceiling + tests (COUNCIL-nproc-linux-r1).
   e. Host requirement lock: deploy/wsl/requirements-jarvis-kernel.txt hash-locked (anthropic
      2.19.0, pytest 9.2.0 and dependencies) and sandbox pytest hashes.
   f. (later) B6 enrollment + F-093/F-094 remedy + Codex-disabled mode (Decisions 47-50) — give a
      template only.

## Output format (final message)
For each item: RULING, REASONS (short), CONDITIONS; for item 8 the exact Decision text per PR.
Then DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed).
