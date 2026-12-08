# COUNCIL-b6-sandbox-fix-scope-1208-r1 - RESULT

**PARTIAL — PAUSED** (owner pause, low credits, 2026-12-08). These are draft rulings. They are not final until this run is resumed and completed.

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Second-person check: pending (Javed). Read-only. No Codex was used.
This authorizes nothing until Aditya records a Decision. Draft PR only. Aditya may overrule.

## Inputs read so far
- W-b6-sandbox-diagnosis-1208-r1/RESULT.md (read in full).
- B6-EVIDENCE-1208/EVIDENCE-TABLE.md (66 PASS / 8 FAIL; this includes the PREDICTED FAILs P1-R-ACL-NARROW and P1-R-DIR-ACL).
- COUNCIL-b6-scope-amendment-1204-r1, COUNCIL-b6-proof-kit-disposition-1205-r1 (draft exit = all 74 rows PASS), COUNCIL-b6-manual-checklist-1206-r1.
- Owner decisions in JARVIS-OPEN-DECISIONS-2026-11-27.md: lines 321, 327-329, 352-361 and 418-425.
- Code at 9a65035: core/safety_binding.py (pin_directory L174-204, Directory.verify/open, load_binding L296-306); core/safety.py L194 (`binding.mount_id(fd) == directory.mount`); the helpers log only `type(exc).__name__` (death-check L159 and L216, restart-block-check L26); jarvis-safety-maintenance L52 writes "same-as-root"; tests/_cp0708_service_worker.py L84; runbook HARDWARE_RUNBOOK.md L541-543 (jarvis.service: ProtectSystem=strict, ReadWritePaths=workspace, data, backups).
- PR #50: base fix/b6-killswitch-cp0708, draft. PR #60: base master; touches core/bootstrap.py, f108_supervision.py, reconciliation_sweep.py and test_bootstrap.py.

## 1. Remedy (draft): option B is APPROVED, with conditions
A is rejected because it removes the read-only OS view. C is rejected because the daemon-side writes stay broken. Option B is acceptable only if all of the following hold:
- Look up the mount by the mnt_id taken from the fd's fdinfo, never by path. Parse /proc/self/mountinfo. Accept a component that is on a different mount only if all of these are true:
  - its major:minor equals that of `/`;
  - the `/` mount's own root field is "/";
  - its root field equals its mountpoint exactly (both normalized);
  - fstat st_dev equals that of `/`;
  - it is not idmapped, or carries any idmap marker.
- Anything else, and any parse error, fails closed. Btrfs subvolume roots are refused (an accepted limitation).
- Pin each directory's OWN observed mnt_id for verify(), open(), the file-mount check and the safety.py L194 SQLite-fd check. Do not use the root's mnt_id.
- Manifest: add a new exact policy value. "same-as-root" may stay only with its current strict meaning. There is no default and no fallback.
- Residual risk: an attacker who can mount (CAP_SYS_ADMIN, effectively root) is outside the threat model, as it already is. Owner, mode and gid checks still apply to the visible directory.
- Required negative tests (each must refuse; on Linux and on the VM):
  - a same-device bind of a different directory;
  - a bind of a subdirectory or parent of the same filesystem onto the store path;
  - tmpfs or another device at the path;
  - overlay at the path;
  - a self-bind stacked on a foreign bind;
  - an idmapped self-bind;
  - a foreign bind nested under a valid self-bind;
  - a malformed or unreadable mountinfo.
- Required positive tests: an identity self-bind is accepted, both standalone and nested.
- Open point for Aditya: the P1 ACL rows still FAIL under 74/74. Recommend adding an ACL refusal (any system.posix_acl_access or system.posix_acl_default xattr leads to BindingError) to the same fix. Without it, #49 cannot leave draft unless Aditya overrules.

## 2. Scope (draft)
Protected files:
- core/safety_binding.py;
- core/safety.py, only the L194 mount comparison.

Files on #49:
- deploy/cp0708/jarvis-death-check (str(exc));
- deploy/cp0708/jarvis-restart-block-check (str(exc));
- deploy/cp0708/jarvis-safety-maintenance (policy value);
- deploy/cp0708/README.md;
- deploy/cp0708/10-cp0708-interlock.conf, only if needed;
- tests/test_cp0708_interlock.py, tests/test_cp0708_maintenance.py and tests/_cp0708_service_worker.py.

Runbook: HARDWARE_RUNBOOK.md L543 (Stage 9 jarvis.service ReadWritePaths) gains /srv/jarvis/safety and /var/lib/jarvis-interlock. That is the only change to it.

Forbidden files: core/bootstrap.py (to avoid the #60 conflict), autonomy, audit_log, scope_guard, protected_state_registry, the other runbook units, and the #50 files.

## 3. Delivery (draft)
Add new commits on top of #49's branch. Do not use a stacked PR, and do not force-push. 9a65035 stays in the history, so Javed can review the delta 9a65035..new. The proof gate and the merge unit must be the same candidate. #50 picks up the change with a merge (not a rebase). #60 is unaffected because bootstrap.py is not touched. Update the PR body with the new head pin and the review delta, and notify Javed.

## 4. Checklist r2 (draft)
Changes:
- Fix the three regexes to use `\)\s+= ...`.
- Record systemctl --version in the header.
- Re-pin the commit, the blobs, the driver hash and the artifact hashes.
- Update the S2-UNIT ReadWritePaths expectations.
- P3-SD-CLEAN-1/2 are now expected to PASS. Keep the NS rows as controls.

New rows:
- the section 1 negative and positive P1 rows;
- P3-SD-FOREIGN-BIND (BindPaths= drop-in pointing a different directory onto /srv/jarvis/data; death-check refuses, with the message logged);
- P3-SD-MOUNTINFO (mountinfo captured inside the `+` helper's namespace, to confirm the mechanism);
- a sandboxed daemon-identity trip row (witness and DB CONFIRMED);
- refusal predicates that check the logged str(exc).

r2 needs a fresh Council delta review: yes. That review covers the changed regions, a re-hash, and an offline test of the new regexes against the r1 strace files (padded and unpadded success lines must match, failure lines must not).

P4-F3 re-scoring: annotation only. The r1 verdict stays FAIL and does not count. It must be re-scored on the new candidate.

## 5. Re-run (draft)
Run the FULL P1-P4 set, plus the new rows, on a fresh disposable clone of the new head.

Pass condition for #49 to leave draft:
- every required row PASSES (NT rows stay NOT_TESTED);
- the archive is verified;
- plus the existing gates: Windows and Linux full suites on the exact candidate, the clean-clone interpreter trace, an independent security review of the fix delta, Javed's review, and Aditya's acceptance of the evidence.

## Resume notes
- Still to do:
  - confirm whether tests/test_h0.py or test_bootstrap.py assert "same-as-root" (a grep found only the 4 files listed above);
  - check that no HEAD-pinned job is in flight on #49;
  - check for a conflict between fix 13 (deploy files extracted from the runbook) and the runbook L543 edit;
  - finalize the verdicts and return the summary of under 400 words.
