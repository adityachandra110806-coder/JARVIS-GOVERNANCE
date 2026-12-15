# REVIEW r6 code: COUNCIL-b6r1-interlock-v2-r6 implementation

Reviewer: independent Opus reviewer, read-only. Date 2026-12-15.
Scope: `git -C D:\jarvis-work\b6r1\final diff aa265c2..0539fc0` (a17defe runbook, eba4271 code, 0539fc0 tests) on `b6r1/integration-final`.
Inputs: COUNCIL-b6r1-interlock-v2-r6-RULING.md (binding), COUNCIL-b6r1-interlock-v2-r7-RULING.md (arrived mid-review), DIAG2-1215.md, CONTRACT-B6-R1.md r3.4, RESULT-r6-code.md, RESULT-r6-runbook.md.

## Verdict: PASS-WITH-FIXES

There are no blocking defects in the production code, the drop-in, the base unit or the runbook blocks. Two test or evidence fixes (F1, F2) must land before the reviewed pins and the new enrollment pin are issued. They do not change production bytes. The other findings are non-blocking.

## Results (Windows, from 01-CORE-ENGINE, basetemp D:\jarvis-work\b6r1\r6rev\pt)

`python -m pytest -q` on the 10 changed test files returned **582 passed, 34 skipped, 4 errors**. The files were test_cp0708_interlock_v2, _linux, _integration, test_cp0708_enroll, platform/daemon/test_interlock_clean_exit, test_deploy_runbook_sync, platform/deploy/test_wsl_deploy_w8_w9, deploy_nightshift/test_nightshift_host_scripts, platform/deploy/test_enforcement_check_fix and platform/ambient/test_ambient_p3.

- All 4 errors are `fixture 'b6_binding' not found` in test_enforcement_check_fix.py. Run alone, that file gives **11 passed**.
- `tests/platform/conftest.py` (which defines `b6_binding`) is unchanged in the diff, so the errors are not caused by r6.
- **Record correction:** RESULT-r6-code.md blames these errors on running `platform/test_b6_test_binding_scope.py` in the same invocation. That file was not in my run and the errors still appeared. The cause is the multi-directory invocation, not that file.
- The Linux, LR and r6-root cases skip on Windows and were not run.

## Checks

### (1) jarvis-death-check: OK

- `pinned_interlock` pins `/var/lib/jarvis-interlock-v2` through `binding.pin_directory(ILROOT, mount_policy=policy)`, which is the manifest policy.
  - The walk checks every component for uid 0, no 022 bits and no POSIX ACL.
  - It then requires an exact `root:root 0755` directory whose `listdir` is exactly `{clean-exit, records}` (jarvis-death-check:490-500).
- `open_child` opens each child with `parent.open`, relative to the pinned fd with O_NOFOLLOW (jarvis-death-check:503-519).
  - `Directory.open` already refuses `mount_id(fd) != parent.mount` with "unexpected file mount: <name>".
  - `open_child` repeats that mount check, then checks the exact uid, gid and 0700 and calls `refuse_posix_acl`.
  - The record pin is `Directory(RECORD_DIR, fd, parent.mount)`. A child self-bind therefore refuses even under SELF_BIND, where the generic walker would admit it.
- `open_marker_dir` refuses a record directory that has no `.interlock` parent. It opens `clean-exit` relative to the same pinned parent and re-checks the mount against the record directory.
- Unchanged:
  - The claim rename between dirfds (`MarkerDirectory.claim`) and both `fsync`s.
  - `validate_claim`, the manager-evidence path, and `RECORD/MARKER/INCIDENT_VERSION = 2, 2, 1`.
- No path reads `/var/lib/jarvis-interlock` or `/var/lib/jarvis-clean-exit`, so no legacy record or marker can be accepted.
- `core/safety_binding.py` is byte-identical (`git diff --quiet` exit 0).
- Marker setting (jarvis-death-check:300-325):
  - An alias (`JARVIS_CLEAN_EXIT*` other than the exact name) refuses in every mode that calls `check_process_environment`.
  - Where the marker is required, the value must be exactly `/var/lib/jarvis-interlock-v2/clean-exit`.
  - With live `os.environ` (always the case in production, `main()` at :1523), the count of `JARVIS_CLEAN_EXIT_DIR=` entries in `/proc/self/environ` must be exactly 1. The read is bounded by ENV_LIMIT and counts by exact prefix.
- **r7 item 2 verified exactly:** `check_process_environment` is called by admit (:1218, marker=True), post_stop (:1297, marker=True), alert (:1388, marker=False) and replay (:1468, marker=False). `census`/`--status` (:1482) does not call it. RESULT-r6-code.md item 3 wrongly includes `--status`, as r7 says.

### (2) Drop-in and base unit: OK

- `10-cp0708-interlock.conf` has exactly `Environment=JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit` and `ReadWritePaths=/var/lib/jarvis-interlock-v2`. It also has 3 added comment lines.
  - `Restart=no`, `OnFailure`, `After=` and the command order are kept.
- `deploy/systemd/jarvis-platform.service`: the ruled comment is removed and the `ReadWritePaths` line is byte-exact to the ruling. Nothing else changed.
- The effective merge is exactly five paths.
- The base unit has no `ReadOnlyPaths`, `BindPaths`, `InaccessiblePaths` or similar key, so Stage 9i's empty-override check is satisfiable.
- The Stage 9 mirror passes `test_deploy_runbook_sync`.

### (3) core/interlock_marker.py [P-DIR]: OK, minimal

- The change sets the new `MARKER_DIR`, adds `LEGACY_MARKER_DIR` and `_raw_assignments`, and makes `marker_required` refuse aliases, the legacy value and competing assignments.
- `_raw_assignments` returns None without /proc, so Windows and tests are unaffected.
- `write_clean_exit_marker` now passes the caller's `environ` (not the resolved `env`), so the /proc check applies only to the live environment.
- An unset value with no alias still means no interlock. The daemon (`jarvis_platform/__main__.py:294-299`) maps MarkerError to EXIT_CONFIG before start, which is fail-closed.
- No changed file is in `security/scope_guard.py` FORBIDDEN_RELATIVE or `protected_state_registry.SOURCE_ARTIFACTS`, so there is no [P-LIST] change.

### (4) jarvis-safety-enroll (C8(d) only): code OK, coverage insufficient (F1)

- The diff touches only an `errno` import, `INTERLOCK_FILES` (+alert unit, +v2 `records/last-invocation`, +`/var/lib/jarvis-clean-exit`), `INTERLOCK_DIRS`, `_fd_mount_id`, `_acl_finding`, `_interlock_dir_findings` and the loop in `_writer_inventory`.
- `HELPER_SHA256` and the kernel pins are untouched.
- `_interlock_dir_findings` behaviour:
  - It walks with O_NOFOLLOW|O_DIRECTORY from `/`.
  - It checks the exact owner, group and mode, and the mount against the immediate parent fd.
  - `_acl_finding` is correct: ENODATA continues, any other error is a finding, and a successful getxattr is a finding.
  - Entries must be inside the permitted set. Any exception is a finding.
  - Absent directories are skipped. An lstat error that is not ENOENT is a finding.
  - It runs through `_b0` at every existing C8 call site.
- This matches the ruled C8(d) text: both last-invocation paths, legacy marker directory absent, legacy record directory empty, new children empty, parent holding only its children, and no-follow descriptor inspection with custody, mount and ACL checks.
- **r7 item 4:** absence of the alert unit is confirmed (`INTERLOCK_FILES`).

### (5) Tests: inventory OK; F1, F2, N1-N3

- The r3 inventory is unchanged: 10 `def test_l_` functions with the same names and parametrize lines as aa265c2, and 3 `test_lr_`.
- LR-2 and LR-3 are unchanged. The LR-1 custody fixture uses the candidate's `pinned_records` and asserts the record mount equals the interlock mount.
- The six unit-of-record assertions keep their intent: exact line plus no legacy path. test_enforcement_check_fix also asserts exactly one `ReadWritePaths` line.
- r6 cases inside the gate use `assert`/KeyError, so a missing input fails rather than skips.
  - The `R6` and module `skipif` still skip when the gate env is absent. Per ruling §3, the kit must treat any skip of a required `test_r6_` node as a failure.
- Ruling §3 items 1-3 are met by `test_r6_platform_namespace_admission_and_clean_exit`:
  - Entry custody, RELEASED bytes, empty marker directory and same mount IDs.
  - ADMITTED and TERMINAL lines, the two fixture observations and independently read PENDING bytes while the main is held.
  - A fanotify FAN_OPEN_PERM hold on the claim: event inode equals the marker inode, marker gone, record inode still PENDING.
  - The CLEAN line with digest, CLEAN bytes, `success/exited/0`, consumed marker and claim, no incident or TRIP, and unchanged flags.
- Item 4: under r7 item 1, the in-test negative probe is supporting evidence only and the gate criterion moves to the kit. As supporting evidence it is sound: it compares mount IDs and equal `st_dev`, and checks the exact refusal detail and unchanged record bytes, inode and listings.

### (6) Runbook a17defe: OK

- The ruled texts are reproduced exactly: the §1 layout table, the §4 C8(d) text, §8.6 Stage 9/9i, §8.8 Stage 12, WP-I/8.9 inventory, Stage 13 test 1, and the Stage 15 path note.
- The ILROOT, RECDIR and MARKDIR assignments match the ruling.
- The bash blocks fail closed:
  - `set -euo pipefail` is used throughout.
  - `find ... || printf 'FIND-FAILED\0'` feeds the `case` refusal.
  - The `SHA_UNIT` placeholder is validated as 64-hex and compared with the installed fragment (r7 item 5 form: `SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256`).
  - Exact sorted `ReadWritePaths` (five), the `JARVIS_CLEAN_EXIT_*` assignment and empty mount-override properties are all required.
  - The Stage 12 archive moves by renameat between O_NOFOLLOW dirfds after custody checks (EXDEV raises, so there is no copy fallback). It removes the emptied legacy marker directory and runs a C8(d) proof with custody, mount and ACL checks.
- HALT and RESTART_BLOCK are never removed or modified: only interlock artifacts are listed for `rm`, and the flags are snapshotted before and after Stage 9i.
- The F-A18 block keeps the HALT and `/srv/jarvis-repos` checks and no longer creates the legacy directory.

## Findings

### F1 (fix before the enrollment pin; not a production-code defect)

tests/test_cp0708_enroll.py:638-655 and :696. The six new C8(d) B0 cases only assert `REFUSED:`. They never show that the refusal comes from the intended branch.

- On Windows, `_interlock_dir_findings` returns "unsafe path or failed observation (PermissionError)" for every present directory. I confirmed this with a direct probe, because `os.open` of a directory fails there.
- On non-root Linux, the test directories are not root-owned, so the owner check fires first.
- As a result, the unexpected-entry, legacy-residue, mount, ACL and symlink branches are never exercised, and there is no positive control (a verified empty layout gives no finding).
- This is a separately reviewed enrollment executable, so its new branches need direct tests.

Fix: add a Linux test (root-gated, `JARVIS_ENROLL_LINUX`-style like test_cp0708_enroll_linux.py, or monkeypatched) that calls `E._interlock_dir_findings(root, rel, owner, mode, permitted)` directly. Assert:

- (a) An empty, correctly owned layout gives `[]` (positive control).
- (b) A stray entry in the parent gives `"unexpected entries 'stray'"`.
- (c) A file in `records/` gives `"unexpected entries"`.
- (d) A symlinked child gives `"unsafe path or failed observation"`.
- (e) Wrong mode gives `"unexpected owner, group or mode"`.
- (f) With `_fd_mount_id` monkeypatched to differ for the leaf, `"not on its parent directory's mount"`.
- (g) With `os.listxattr` monkeypatched to return `system.posix_acl_access`, `"POSIX ACL present"`.

In the existing B0 cases, also assert the specific finding text in `out` for `interlock_v2_unexpected_entry`, `legacy_record_dir_residue` and `interlock_v2_marker_residue`, where the platform allows it.

### F2 (fix; test evidence)

tests/test_cp0708_interlock_v2_integration.py:772-773. On the success path, `watch.close()` is followed by `watch = None` without checking `watch.errors`. The `finally` check at :813-815 only runs when an exception happened first. A callback or watch-loop error, such as an unhandled event or a failed readlink, would be silently discarded, and the ruling treats a failed capture as a gate failure.

Fix: replace lines 772-773 with:

```python
        watch.close()
        errors, watch = watch.errors, None
        assert not errors, errors
```

### N1 (non-blocking)

tests/test_cp0708_interlock_v2_integration.py:730. `view["parent"]["mnt_id"] != entry_mounts["parent"]` compares mount IDs across two mount namespaces. They always differ in a cloned namespace, so this proves nothing about the write-exception mount.

Suggest instead: in the main's view, assert that the parent is a separate mount from `/var/lib` (compare with the mnt_id of `/proc/<pid>/root/var/lib`). Or drop the assertion.

### N2 (non-blocking; note for Council or the kit)

`MAIN_PROBE` (:342-377) is a root process that joins the main's mount namespace and takes its uid, gid and groups. It is not the actual main process. The EACCES assertions are real DAC results and are correctly distinguished from EROFS. The marker publication is by the actual main. Ruling §3(1) says "the actual `jarvis` main"; record that the cannot-write and cannot-traverse leg uses credential emulation.

### N3 (non-blocking)

Runbook Stage 9i step 9 uses `grep '^JARVIS_CLEAN_EXIT_'`, which is narrower than the helper's `JARVIS_CLEAN_EXIT` prefix. There is no gap in practice: the preceding exact `Environment` equality with the drop-in covers `Environment=`, and the helper refuses any alias at admission.

Suggest `grep '^JARVIS_CLEAN_EXIT'` so the runbook check matches the code.

### N4 (non-blocking, README)

deploy/cp0708/README.md says the `+` helpers share the unit's namespace. Ruling §3 says the pre and post commands may have separate mount namespaces. Suggest "may share (DIAG2 observed this on systemd 255)".

### N5 (records)

RESULT-r6-code.md has two inaccuracies:

- The 4 `b6_binding` errors are not specific to `test_b6_test_binding_scope.py` (see Results).
- "--status gets CHECK_ERROR" is wrong (see check 1 and r7 item 2).

## Open r7 items (my view; r7 has since ruled)

1. **Negative-control form:** I agree with r7. The probe shows the pin functions refuse but not that admission refuses before PENDING. The kit's full-admission case per r7 item 1 is the right gate.
2. **Alias refusal scope:** the code matches r7 exactly (status exempt; replay, admission, post-stop and alert refuse).
3. **Transient derivatives:** the test interface (`JARVIS_INTERLOCK_R6_*`, custody, SHA and unit-name checks) is compatible with r7 item 3. `r6_derivative` uses the raw-bytes SHA-256, while r7 requires LF SHA-256 entries in `REVIEWED-INTERLOCK-SUMS.txt`. Make sure the packaged derivative is LF-only, so the two match, or compare the LF SHA (`lf_sha256`) in `r6_derivative` (:544).
4. **C8(d) alert unit:** implemented.
5. **SHA_UNIT:** the committed placeholder and check are in place. The pin should be computed from the repository-root blob `deploy/systemd/jarvis-platform.service` (builder candidate `7845cad0...d1d5`, not a reviewed pin).

Service enforcement remains UNVERIFIED. No VM or Linux test was run by this review.

## r2 - re-check of 0539fc0..59e9863

Reviewer: the same independent Opus reviewer, read-only, 2026-12-15. Commits checked: bb9f02b (runbook, Council r7 operator guidance), 7ceaa89 (runbook N3) and 59e9863 (F1, F2, N1, N4, LF pin). The builder record RESULT-r6-code.md now carries the N5 corrections.

### Verdict: PASS

**Product bytes are unchanged.** I computed the LF SHA-256 of every product file from the 0539fc0 and 59e9863 blobs, and they are identical. None of these blobs contains CR.
- The jarvis-safety-maintenance LF SHA equals HELPER_SHA256 (c44a39ce...4552).
- core/safety_binding.py is still c6b29214...e874.
- core/interlock_marker.py is still 2a45f863...1461.

**r7 item 2 text.** The ruled quote (400 characters) appears 4 times in the runbook at 59e9863, and each occurrence is byte-identical to COUNCIL-b6r1-interlock-v2-r7-RULING.md item 2:
- Stage 9i, after the drop-in lines.
- "After an incident".
- Stage 12 Q-6.
- The Stage 15 release note.

The additional prose ("--status is a read-only census ...", `env -u NAME`, the `env | grep '^JARVIS_CLEAN_EXIT'` check) agrees with the code: status makes no `check_process_environment` call, and replay refuses aliases.

**N3 and the step 4 widening.** Step 9 now uses `grep '^JARVIS_CLEAN_EXIT'`, which matches the helper's alias prefix.

Step 4 now uses `reserved` = `JARVIS_CLEAN_EXIT[A-Za-z0-9_]*`, applied with `fullmatch` to `NAME=value` keys in the EnvironmentFile sources. That rejects every name that starts with `JARVIS_CLEAN_EXIT`, the exact `JARVIS_CLEAN_EXIT_DIR` included. **Acceptable, and it matches the product rule:**
- At runtime the helper refuses any alias whose name starts with `JARVIS_CLEAN_EXIT` (case-sensitive prefix, any suffix).
- A `JARVIS_CLEAN_EXIT_DIR` in an env file is either a competing assignment or overrides the drop-in, and both are refused.
- The widening therefore moves to install time a refusal the helper would make at admission anyway. It never admits anything the helper refuses.

Non-blocking, no gap, for information: the helper's own `check_environment_files` still uses the narrower `RESERVED_PREFIXES` entry `JARVIS_CLEAN_EXIT_`. A name such as `JARVIS_CLEAN_EXITX` in an env file passes that file check, but `check_process_environment` refuses it at admission and post-stop, so the outcome is fail-closed. No product change is needed or authorized here.

**F1 is resolved.**
- The six B0 cases now assert that the refusal names the intended path, and on Linux as root they also assert the specific entry text.
- The new wiring test proves each present directory is inspected once, with its reviewed owner, mode and permitted set, and that absent directories are skipped. It ran and passed on Windows, which also shows that `load_enroll()` returns a module whose globals monkeypatch reaches, so the test (f) patch is effective.
- Direct tests (a) to (g) of `_interlock_dir_findings` cover the positive control, a stray parent entry, a file in records, a symlinked child, wrong mode (child, and parent at 0700), a separate leaf mount (only the leaf moved, and the parent still clean) and ACL listed, present or error.
- I read them statically and found them correct.
- **They are Linux-only and have not been run by anyone** (the builder has no WSL, and this review ran on Windows). They must pass on the VM before the enrollment pin is used in evidence.

**F2 is resolved.** `watch.errors` is asserted on the success path.

**N1 is resolved.** The probe captures `/var/lib` and compares parent against varlib within the main's own namespace. The negative-control assertions are unaffected by the extra key.

**N4 is resolved.** The README now says the helpers "may share" the namespace and that mount IDs are compared only within one process.

**LF pin is resolved.** `r6_derivative` compares `lf_sha256(path)`, per r7 item 3.

**N5 is resolved.** The RESULT record is corrected.

**Tests (Windows, from 01-CORE-ENGINE, HEAD 59e9863, basetemp D:\jarvis-work\b6r1\r6rev\pt2).** The run covered test_cp0708_enroll.py, test_cp0708_interlock_v2_integration.py, test_deploy_runbook_sync.py and test_cp0708_interlock_v2.py: **423 passed, 18 skipped, 0 failed.**
- 9 of the skips are the Linux-only C8(d) tests (a) to (g).
- 1 skip is a symlink-unavailable case.
- 8 skips are the integration and r6 root gates.

### Reviewed LF SHA-256 at 59e9863 (computed by this reviewer from the committed blobs)

```text
f36d94bc602bdfdc81b17a323250b5bbc9bacb1bf804e26d5d226866cce40bc2  01-CORE-ENGINE/deploy/cp0708/jarvis-death-check
0f81cfce98b24f10d9c6fb209b1b28cde362b169b3e829b07c4a7f0f0943c711  01-CORE-ENGINE/deploy/cp0708/jarvis-restart-block-check
df03f6b1fc25a91185dfab1aec32086109464417a83d0e5a64f9e14ced734782  01-CORE-ENGINE/deploy/cp0708/jarvis-halt-alert@.service
6346f3daa43a44b53d1298048f755ef50639e2df58fefecad921366d486b747e  01-CORE-ENGINE/deploy/cp0708/10-cp0708-interlock.conf
7845cad01c6197d4b12491c4b9a50a25d0004bd2f6a33da9cc521514e4dad1d5  deploy/systemd/jarvis-platform.service
e4023016a1cb49c024203ee226cd3bf8fb1be095997a7798ec4d8242cb1cbfbf  01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll
```

- SHA_RBC and SHA_ALERT are unchanged from aa265c2. SHA_DC, SHA_DROPIN, SHA_UNIT and the enrollment pin are new.
- These values certify byte review only. Service enforcement remains UNVERIFIED.
- Still required before any enforcement claim: the Linux non-root and root suites (including the C8(d) tests (a) to (g)), the r6 Linux-root gate, the r7 kit negative control with reviewed and pinned derivatives, the HALT-held rehearsal, formal A27i and V9-3-interlock.
## r3 - review of 5eaf45d

Reviewer: the same independent Opus reviewer, read-only, 2026-12-15. Commit 5eaf45d (parent 59e9863) is the DIAG3-1215 item 1 test fix.

### Verdict: PASS

**Scope.** Only `01-CORE-ENGINE/tests/test_cp0708_interlock_v2_integration.py` changed (+13/-3). No product file is touched, so the reviewed LF SHA-256 values in r2 stand unchanged.

**The fix.**
- `show()` now collects each key into a list.
- Repeated keys are allowed only for `ExecStartPre`, `ExecStartPreEx`, `ExecStopPost` and `ExecStopPostEx`. Their entries are joined in order by one space.
- Any other key that appears more than once fails with an assert.
- `exec_entries()` (unchanged) splits the joined `{ ... }` groups with the non-greedy `\{ (.*?) \}`. It returns the same entries it would extract from the separate lines.

**No weakening of any r6 §3 requirement.**
- The privileged-flags check (`pre`/`post` list equality) is still exact in count, order, path and `flags=privileged`.
  - Before the fix, the lost first entry made this check fail. That was a false fail, never a false pass.
  - It now sees both commands, so a missing, extra or reordered command still fails.

**Every caller is unchanged or stricter.**
- `FragmentPath`/`DropInPaths` (:652), `NAMESPACE_PROPS` + `Environment` (:656, :697), `InvocationID`/`MainPID`/the Ex properties (:690) and `ActiveState` (:783) are each printed once by `systemctl show`. Their values are unchanged.
- Previously, a repeated non-list property was silently reduced to its last line. Now it fails. This is stricter and removes a possible false pass.
- The `ReadWritePaths` exact five-path comparison, the mount-override emptiness checks and the transient-vs-platform property equality are all unchanged.

**No new false pass.** The only new acceptance is multiple lines for the four command-list properties. Every consumer of those properties is the exact `exec_entries` list comparison.

**Windows.** The file collects and its 8 nodes skip (root-gated). Its Linux behaviour is not yet run: DIAG3 notes that every assertion after the flag check (ADMITTED/PENDING, main view, claim, CLEAN) remains UNPROVEN until the next VM run.

Service enforcement remains UNVERIFIED.