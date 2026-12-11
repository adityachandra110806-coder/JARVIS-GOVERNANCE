# COUNCIL-m1-hostfix-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Owner Aditya delegated
rulings (G-3) and asked that CLAUDE.md changes be verified and put to the Council first. He can
overrule. Second-person check: pending (Javed).

Inputs: review D:\jarvis-work\m1\REVIEW-M1-integration-features.md (B1, S2); code in worktree
D:\jarvis-work\m1\nproc (branch m1/host-pins 45430f1, contains integrate/m1-night-shift):
01-CORE-ENGINE/jarvis_platform (approved_repos module, intake), deploy/systemd/jarvis-platform.service
(ReadWritePaths ~line 50), deploy/nightshift/* (OWNER-CHECKLIST step 7, nightshift.conf.example:12,
lib-nightshift.sh), 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md (DEPLOY-SYNC/UNIT-OF-RECORD
blocks must stay byte-synced with the unit), CLAUDE.md. Owner Decisions 44 (unit of record) and
39-50: C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md.
Note the parallel F-093 contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md changes accounts/paths
(jarvis-state, /srv/jarvis/state); keep the repo location compatible with it.

## B1 — Night Shift approved-repo location (rule APPROVE/REJECT/AMEND with exact values)
Facts: docs put the clone at /srv/jarvis/data/repos/<name>; the approved_repos check refuses any
repo inside JARVIS_HOME or JARVIS_DATA (by design: JARVIS must not work on its own state); the
platform unit's ReadWritePaths leave no allowed writable location; no file documents how a repo is
approved (JARVIS_APPROVED_REPOS / `approved_repos add`).
Proposal to rule on (amend as needed): repos live under a NEW root `/srv/jarvis-repos/<name>`
(owner jarvis:jarvis 0750, outside JARVIS_HOME/JARVIS_DATA), added to jarvis-platform.service
ReadWritePaths (a Decision 44 unit change; runbook block re-synced byte-for-byte; the nightly unit
and sandbox mount only the task worktree as before); OWNER-CHECKLIST step 7 + nightshift.conf.example
use it and add an explicit approval step (exact command); tests: the old path is still denied,
the new path accepted only after approval, deny list unchanged.

## S2 — CLAUDE.md (repository instruction file) stale lines
Proposal: on a branch, (a) remove the four `<!-- LEAD: adjust -->` comments (lines ~150, 155, 158,
159) and correct the text they flag: line 150 repo path -> the B1 ruling's path + approval step;
lines 158/159 false claims -> correct per the review; (b) line 74: `--verify` exit codes as the code
really returns; (c) line 157: POSIX paths ran in the Linux clone (not on a host); (d) line 146
(and deploy/nightshift/README.md:96): "the suite ran on a Linux clone; nothing ran on a real host";
(e) line 148: say which API operations are audited (refused cancels and halted submits are not);
(f) keep line 155's true statement (bootstrap preflight does not call the engine check; a deployment
gate). Rule APPROVE/REJECT/AMEND; give exact replacement text for each line you amend, or rule that
the exact text be drafted by the fixer and re-submitted.

## Output format (final message)
Per item: RULING, REASONS, CONDITIONS (exact values/text). Then DISSENT / RISKS.
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
