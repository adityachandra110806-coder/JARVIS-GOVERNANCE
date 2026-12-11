# COUNCIL-m1-safety-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated rulings
(G-3); he can overrule. Second-person check: pending (Javed).

Inputs: review D:\jarvis-work\m1\REVIEW-M1-integration-safety.md (PASS-WITH-FIXES, no BLOCKING);
code at D:\jarvis-work\m1\integ (integrate/m1-night-shift ec1c093): jarvis_platform/sandbox/*,
jarvis_platform/tools/* (sandbox_test_run), jarvis_platform/workspace/isolation.py:689-743,
approved_repos module, __main__.py:160-161, api/server.py:873-875. Owner Decisions 40, 41, 43 (sandbox,
rootless default, sandboxed test class): C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md.

Rule APPROVE / REJECT / AMEND (exact behaviour) on each:
S2. A rootful or unverifiable container engine is only reported ADVISORY, yet tier-1
    `sandbox_test_run` (Decisions 41/43: unattended only inside the no-network sandbox) still runs.
    Options: (a) require a ROOTLESS engine for tier-1 sandbox runs (advisory engine -> refuse);
    (b) get_runner() returns None when the engine is advisory (all sandbox routing refuses);
    (c) accept rootful and record it in the PR Decision section. Which?
S3. After a HALT, task-scope close (_close_scope) still starts untracked host git (diff capture,
    worktree removal) that the halt watcher cannot kill. Proposal: when halted, skip diff capture
    and worktree removal, record "not captured: system halted" in the evidence, leave the worktree
    for the next non-halted cleanup. Approve or amend.
S4. <JARVIS_DATA>/approved_repos.json is writable by the daemon account, so JARVIS could approve a
    repo for itself. Proposal: on POSIX accept the file only if root-owned and not writable by the
    daemon uid/group (else refuse all repos, fail closed); the root-set JARVIS_APPROVED_REPOS env
    stays valid; Windows dev behaviour unchanged but labelled ADVISORY. Approve or amend (and say
    where the file should live given the F-093 contract's jarvis-state split,
    D:\jarvis-work\blockers\CONTRACT-B6-R1.md).
S1. (engineering, for the record) container cleanup moves from build_daemon() into
    JarvisDaemon.start(); the standalone `api` verb gets no process ledger. Any objection?

Output: per item RULING, REASONS, CONDITIONS; then DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
