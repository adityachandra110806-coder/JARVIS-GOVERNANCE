# COUNCIL-b6-sandbox-fix-scope-1208-r1 - RESULT (FINAL)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Second-person check: pending (Javed). Read-only. No Codex was used. 2026-12-08 (paused once, then resumed on the owner's authorization).

Owner decision recorded 2026-12-08: option B APPROVED, B+ACL APPROVED (JARVIS-OPEN-DECISIONS-2026-11-27.md)

These rulings by themselves authorize nothing. Implementation follows only Aditya's recorded Decision. Draft PR only. Aditya may overrule.

## Inputs
- W-b6-sandbox-diagnosis-1208-r1/RESULT.md (read in full).
- B6-EVIDENCE-1208/EVIDENCE-TABLE.md: 66 PASS / 8 FAIL, including the PREDICTED FAILs P1-R-ACL-NARROW and P1-R-DIR-ACL.
- Earlier Council rulings: COUNCIL-b6-scope-amendment-1204-r1, COUNCIL-b6-proof-kit-disposition-1205-r1 (draft exit = all 74 rows PASS), COUNCIL-b6-manual-checklist-1206-r1.
- Owner decisions: JARVIS-OPEN-DECISIONS-2026-11-27.md L321, L327-329, L352-361 and L418-425.
- Code at 9a65035:
  - core/safety_binding.py: pin_directory L174-204, Directory.verify/open, load_binding L296-306;
  - core/safety.py L194 (`binding.mount_id(fd) == directory.mount`);
  - the helpers log only `type(exc).__name__`: death-check L159 and L216, restart-block-check L26;
  - jarvis-safety-maintenance L52 writes "same-as-root";
  - HARDWARE_RUNBOOK.md L541-543 (jarvis.service: ProtectSystem=strict; ReadWritePaths=workspace, data, backups).
- Repo grep at 9a65035: "same-as-root" occurs only in safety_binding.py L306, cp0708/README.md L16, jarvis-safety-maintenance L52 and tests/_cp0708_service_worker.py L84.
- Open PRs:
  - #50 is stacked on #49.
  - #60 targets master and touches core/bootstrap.py.
  - #63 (fix 13) extracts the runbook units into deploy/systemd/jarvis.service and adds a runbook-to-file sync test.

## 1. REMEDY: option B APPROVED, with mandatory conditions
Options A and C are rejected:
- A removes the read-only OS view of /etc, /var and /srv.
- C leaves the daemon unable to write to the safety store.

"mountinfo root == mountpoint" is NOT sufficient by itself. A path component on a mount other than the root mount is accepted only if all of the following hold:
- The mount is looked up in /proc/self/mountinfo by the mnt_id taken from the fd's fdinfo, never by path.
- Its major:minor equals that of `/`, and fstat st_dev equals that of `/`.
- The root field of `/` is itself "/". Btrfs subvolume roots are therefore refused; this is an accepted limitation.
- Its root field equals its mountpoint exactly, after normalization.
- It is not idmapped and carries no idmap marker.
- Any parse error, or a mount that cannot be read, leads to BindingError (fail closed).

In addition:
- Each directory pins its OWN observed mnt_id. This pinned value is used for verify(), open(), the file-mount check and the core/safety.py L194 SQLite-fd check. The root's mnt_id is not used for these checks.
- The manifest gets a new exact policy value. "same-as-root" may stay only with its current strict meaning. There is no default and no fallback, and unknown values are refused.
- Residual risk: an attacker who can create mounts (CAP_SYS_ADMIN, effectively root) is outside the threat model, as before. The owner, mode and gid checks still apply to the visible directory.

Negative tests. Each case must be REFUSED, in the Linux tests and on the VM:
- a same-device bind of a different directory;
- a bind of a subdirectory or parent of the same filesystem onto the store path;
- tmpfs or another device at the path;
- overlay at the path;
- a self-bind stacked on a foreign bind;
- an idmapped self-bind;
- a foreign bind nested under a valid self-bind;
- malformed or unreadable mountinfo.

Positive tests. Each case must be ACCEPTED: an identity self-bind, both standalone and nested.

ACL open point, now resolved because the owner approved B+ACL: the two P1 ACL rows would still FAIL the 74/74 condition after the mount fix alone. The same fix therefore adds an ACL refusal: the presence of a system.posix_acl_access or system.posix_acl_default xattr on a checked file or directory leads to BindingError.

## 2. SCOPE
Protected files:
- core/safety_binding.py: mount policy, per-directory mnt_id pin, mountinfo parser, ACL refusal.
- core/safety.py: the L194 mount comparison only.

Files on #49:
- deploy/cp0708/jarvis-death-check and deploy/cp0708/jarvis-restart-block-check: log str(exc).
- deploy/cp0708/jarvis-safety-maintenance: the new policy value.
- deploy/cp0708/README.md.
- deploy/cp0708/10-cp0708-interlock.conf: only if needed.

Tests:
- tests/test_cp0708_interlock.py
- tests/test_cp0708_maintenance.py
- tests/_cp0708_service_worker.py

Runbook: HARDWARE_RUNBOOK.md L543 only. The Stage 9 jarvis.service ReadWritePaths gains /srv/jarvis/safety and /var/lib/jarvis-interlock. Whichever of #49 and #63 merges second must carry the same line into deploy/systemd/jarvis.service and keep #63's sync test green. #49 must not edit #63's files before #63 merges.

Forbidden files:
- core/bootstrap.py (this keeps #60 conflict-free);
- autonomy and audit_log;
- scope_guard and protected_state_registry;
- the other runbook units;
- #50's files.

## 3. DELIVERY: new commits on #49's branch
Rejected alternatives: a stacked PR, and any force-push.
- 9a65035 stays in the history, so Javed reviews the delta 9a65035..new.
- The proof and the merge must be the same commit.
- Before committing, check that no review job is pinned to 9a65035.
- Update the PR body with the new head pin and the review delta, and notify Javed.
- #50 takes the change with a merge (not a rebase) from #49's branch and is re-tested.

## 4. CHECKLIST r2
Required changes:
- Fix the three strace regexes to `\)\s+= ...` (the P4-F3 setuid regex, the drv.py L623 return-value regex, and the L689 execve regex).
- Add `systemctl --version` to the run header.
- Re-pin the commit, blob, driver and artifact hashes.
- Update the S2-UNIT ReadWritePaths expectations.
- P3-SD-CLEAN-1/2 are now expected to PASS. The no-sandbox (NS) rows stay as controls.
- The P1 ACL rows are now expected to PASS (B+ACL).

New rows:
- the section 1 negative and positive mount tests (P1);
- P3-SD-FOREIGN-BIND: a BindPaths= drop-in points a different directory onto /srv/jarvis/data, and the death-check refuses with the message logged;
- P3-SD-MOUNTINFO: mountinfo captured inside the `+` helper's namespace, to confirm the diagnosed cause;
- a sandboxed daemon-identity trip row: witness and DB writes CONFIRMED under the unit;
- refusal predicates that check the logged str(exc).

r2 needs a fresh Council delta review before the re-run: YES. That review covers the changed regions, a re-hash of the driver, and an offline test of the new regexes against the r1 strace files. Padded and unpadded success lines must match; failure lines must not.

P4-F3 is NOT re-scored for the gate. An annotation in the r1 record is allowed. The r1 verdict stays FAIL.

## 5. RE-RUN and draft exit
Run the FULL P1-P4 set plus the new rows on a fresh disposable clone of the new #49 head. The official VM stays powered off.

#49 leaves draft only when all of the following hold:
- every required row PASSES (the NT rows stay NOT_TESTED);
- the archive is verified and the header complete;
- Windows and Linux full suites pass on that exact commit;
- the clean-clone interpreter trace is done;
- an independent security review of the fix delta passes;
- Javed has reviewed;
- Aditya accepts the evidence.

Any failure keeps #49 in draft and needs a new ruling or an owner decision.
