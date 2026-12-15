RULING: COUNCIL-b6r1-interlock-v2-r6

**AMEND. Adopt option (a).** Use one root-owned parent with two child directories and one platform write exception. Preserve the atomic marker claim, the existing flag checks, and the manifest mount policy. Service enforcement remains **UNVERIFIED**. This is a read-only ruling under G-3 and Decisions 58 and 65. Second-person check is pending with Javed.

The collected rehearsal tar contains 85 refusal lines and 60 incident lines carrying `class=ADMISSION_ERROR` and `detail=BindingError: unexpected file mount: jarvis-clean-exit`, with zero `JARVIS-INTERLOCK-ADMITTED` lines. The 145 lines include repeated captures and represent 25 distinct invocation IDs in the refusal lines. At `aa265c2`, the marker open rejects the child’s separate mount before `PENDING` can be published. Relaxing that check would still leave the claim rename across two mounts, where Linux returns `EXDEV`. A shared write exception addresses both failures. [Diagnostic report](D:/jarvis-work/b6r1/DIAG2-1215.md) · [systemd 255 execution settings](https://www.freedesktop.org/software/systemd/man/255/systemd.exec.html) · [Linux rename semantics](https://man7.org/linux/man-pages/man2/rename.2.html)

## 1. Layout and unit of record

| Path | Custody | Purpose |
|---|---|---|
| `/var/lib/jarvis-interlock-v2` | `root:root 0755` | Shared parent with exactly the two children below |
| `/var/lib/jarvis-interlock-v2/records` | `root:root 0700` | `last-invocation`, incident records, locks, and claimed evidence |
| `/var/lib/jarvis-interlock-v2/clean-exit` | `jarvis:jarvis 0700` | Daemon marker directory. `marker` remains reader-owned `0600` |
| `/var/lib/jarvis-interlock-archive` | `root:root 0700` | Stage 12 evidence archive |

In `jarvis-death-check`, pin the shared parent under the existing manifest policy and verify exact `root:root 0755` custody. Open **both** children relative to that pinned descriptor. Require each child’s mount ID to equal the parent’s, verify exact child ownership and mode, and refuse symlinks and extended POSIX ACLs. In particular, the record pin must reject a separate child self-bind even if the generic path walker would accept it. Keep descriptor-relative rename, both directory syncs, and the existing marker and manager-evidence validation. Keep `core/safety_binding.py` byte-identical. Keep the protocol and record schemas at their current versions.

**Decision 44’s unit of record may change for this path correction.** Remove the comment `# /var/lib/jarvis-interlock (cp0708 record dir, Decision 34/W8) must exist.` Replace the base unit’s write-path line with the following and mirror the resulting base unit byte for byte in Stage 9.

```ini
ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis-repos
```

In `10-cp0708-interlock.conf`, replace the marker environment and write-path lines with:

```ini
Environment=JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit
ReadWritePaths=/var/lib/jarvis-interlock-v2
```

The effective guarded unit has exactly those five write paths. Reject either child, either legacy interlock directory, or an additional mount override affecting the shared tree in the effective platform configuration. Keep `ProtectSystem=strict`, `PrivateTmp=true`, the base HALT precheck, the privileged command order, the writer ordering edge, and Decision 59’s `Restart=no` in the drop-in. The alert service retains its r2 sandbox with an empty effective `ReadWritePaths`.

`JARVIS_CLEAN_EXIT_DIR` is the sole marker setting. Update `core/interlock_marker.py` and the privileged helper to require the exact new value wherever the setting is required. An unset value still means no interlock to the daemon when the drop-in is absent. Refuse the legacy value, aliases, and competing assignments. The daemon may write inside `clean-exit/`. Its UID must be unable to create entries in the shared parent or traverse `records/`.

`/var/lib/jarvis-interlock` may remain as an empty, verified `root:root 0700` W8 directory for its existing consumers. `/var/lib/jarvis-clean-exit` must be absent at fresh install or reinstall. Treat every legacy record, marker, lock, claim, incident, or unexpected entry as residue. Refuse installation until it has been resolved under the Stage 12 custody procedure. Never carry a legacy `RELEASED`, `CLEAN`, or `PENDING` record into the new live tree.

## 2. Protected files and the enrollment boundary

- **`01-CORE-ENGINE/core/interlock_marker.py` is `[P-DIR]`** under contract §6. Include the Decision 47 record, Decision 58 delegation, Decision 65 direction, this ruling, and the Decision section in the branch-only draft PR. Carry the contract’s applicable deviation disclosures.
- **`01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` is a separately reviewed enrollment executable.** Authorize a narrow C8(d) inventory extension. This supersedes the r1 instruction to keep the enrollment executable byte-identical for that extension only. The current executable checks the old `last-invocation` pathname. A Stage 12 shell check alone would leave direct enrollment callers blind to a stranded record at the new path. Re-review enrollment and issue a new enrollment executable pin. Keep the embedded maintenance `HELPER_SHA256` and kernel pin unchanged.
- **`deploy/systemd/jarvis-platform.service` is governed by Decision 44** and its Stage 9 synchronization requirement. **`jarvis-death-check` and `10-cp0708-interlock.conf`** are reviewed, privileged install artifacts. The runbook, contract, README, tests, and proof-kit changes are review inputs outside the §6 `[P-LIST]` and `[P-DIR]` classes.
- No `[P-LIST]` edit is authorized. The writer, safety binding, protected-state registry, ScopeGuard, and maintenance helper require no change for this correction. The Night Shift and WSL W8 provisions can continue to use the verified empty legacy directory.

## 3. Required proof

Add a separately gated Linux-root case in `tests/test_cp0708_interlock_v2_integration.py`. Run it before formal proof on the authorized enrolled diagnostic clone with systemd 255, unified cgroup v2, and real H0/R0 held and verified. Use `systemd-run` with the **full effective platform namespace settings**, including `PrivateTmp=yes`, `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateDevices=yes`, and the exact five merged write paths. Compare captured effective settings to the reviewed platform unit. Preserve `User=jarvis` and `Group=jarvis` for the inert main, and exercise admission and post-stop as actual `+` commands. Verify their effective privilege flags and observed credentials. The pre- and post-commands may have separate mount namespaces. Compare mount IDs **within each process**.

Use the r2-reviewed admission fixture for the two flag observations, including its real-flag and clone-custody checks. The transient cgroup has its own unit identity. If a differently named transient unit needs a unit-name adaptation, use a separately reviewed and pinned test derivative with only the literal test unit identity adapted. Preserve manager-supplied invocation and boot identity. Exercise stock installed post-stop and literal callback semantics under the real guarded unit in the existing A27i proof. Never add a production override for fixture flags or unit identity.

Require all of the following:

1. A known `RELEASED` record, empty marker directory, and verified custody at entry. Capture the parent and both child mount IDs and demonstrate that the actual `jarvis` main can publish the marker and cannot write at the parent or traverse the record directory.
2. A successful, correlated `ADMITTED` line and an independently read, durable `PENDING` record for that invocation and boot before allowing the inert main to exit.
3. A matching marker and manager result `success/exited/0`. Observe the actual descriptor-relative claim under root custody before CLEAN publication, with evidence of the marker’s inode moving to the claim name. Require the correlated durable `CLEAN` record and terminal, matching marker digest, consumed marker and claim, and no incident, writer TRIP, or H0/R0 change.
4. A separate negative mount control that introduces a child bind on the same filesystem and proves refusal before the record transition. Capture mount IDs so equal `st_dev` cannot make this control pass. Keep this control isolated from the untripped first-transition fixture.

Keep the r3 inventory at **10 named `test_l_` functions and 19 nodes** and the A7 inventory at **three `test_lr_` tests**. Adapt the existing L marker and unit assertions and LR-1 custody fixture to the new layout. Keep LR-2’s `aa265c2` environment fix and LR-3’s flag-custody checks. Put the new live case outside those selectors. Any later change to the named inventories or parameter counts requires a reviewed node manifest and matching contract and kit amendment. A skip, missing node, failed capture, or failed result fails a required gate. Retain the existing alert integration and stop-order gates.

## 4. Exact r3.4 contract and runbook replacements

Change the contract header and footer to **revision 3.4**, identify this ruling under Decisions 58 and 65, and add the layout table above to §1.2. Replace the live marker pathname in §6 WP-I Condition 2 with `/var/lib/jarvis-interlock-v2/clean-exit`. Apply the following text to the named sections and their executable blocks. Use the full paths in checks and evidence.

**Contract §4.4 C8(d)**

> (d) The cp0708 interlock is absent. Require no-follow absence of `/usr/local/libexec/jarvis-death-check`, `/usr/local/libexec/jarvis-restart-block-check`, `/etc/systemd/system/jarvis-halt-alert@.service`, and `10-cp0708-interlock.conf` under `/etc/systemd/system/*.d/`, `/usr/local/lib/systemd/system/*.d/`, and `/run/systemd/system/*.d/`. Check both `/var/lib/jarvis-interlock/last-invocation` and `/var/lib/jarvis-interlock-v2/records/last-invocation` for absence. Require `/var/lib/jarvis-clean-exit` absent. Where present, require the legacy record directory empty and the new record and marker directories empty. The new shared parent may be absent or contain only its verified children. Check present directories by no-follow descriptor inspection with exact custody, mount and ACL checks. Refuse an unsafe path, unexpected entry, or failed observation. Apply these checks at every existing C8(d) call site. Stage 9i installs after enrollment. Stage 12 establishes uninstall and full B0 quiescence before offline `verify`.

**Contract §§8.6–8.6a and runbook Stages 9 and 9i**

> Install the revised platform unit of record at Stage 9. Its base configuration needs no interlock write exception. Stage 9i provisions `/var/lib/jarvis-interlock-v2` as `root:root 0755`, `records` as `root:root 0700`, and `clean-exit` as `jarvis:jarvis 0700`, under verified HALT and `RESTART_BLOCK` with the platform and callbacks quiescent. Verify existing objects before reuse and create only missing directories. Require both children empty, exact custody, no symlinks, no extended POSIX ACLs, and the expected host mount IDs. Reject legacy residue under C8(d). Verify the base fragment against its independent review pin and verify exact reviewed source and installed interlock bytes. After reload, require the full reviewed platform write-path list, the sole interlock write exception `/var/lib/jarvis-interlock-v2`, and the exact drop-in assignment `JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit`. Preserve the existing environment, command-order, alert-property, flag, and activation checks. On any mismatch, STOP with both flags held and preserve the evidence.

Use these live directory assignments in the Stage 9i and Stage 12 blocks:

```bash
ILROOT=/var/lib/jarvis-interlock-v2
RECDIR=$ILROOT/records
MARKDIR=$ILROOT/clean-exit
```

In A18 and the Stage 9 F-A18 block, remove the legacy directory as a prerequisite of the **platform** unit and retain the repository custody and HALT-refusal checks. Update A17 and any platform-equivalent transient checks to reflect their reviewed installation phase. Keep the Night Shift confinement control on its own reviewed settings.

**Contract §8.8 and runbook Stage 12**

> Keep verified HALT and the maintenance inhibit in force. Drain platform, alert and transport work, preserve the writer stop order and cgroup checks, and establish full B0 quiescence. Archive the top-level entries of `/var/lib/jarvis-interlock-v2/records`, `/var/lib/jarvis-interlock-v2/clean-exit`, `/var/lib/jarvis-interlock`, and `/var/lib/jarvis-clean-exit` into distinct source-labelled directories under a fresh collision-safe `root:root 0700` archive in `/var/lib/jarvis-interlock-archive`. Verify source and destination custody before moving entries. Move entries as objects without following links or falling back to copying across mounts. Inventory and hash eligible top-level artifacts, preserve unexpected directories without descending into them, and stop on any failed move or scan. Remove the emptied legacy marker directory. A verified empty legacy W8 record directory may remain. Remove the interlock install artifacts, reload, and prove the expanded C8(d) absence and empty-directory checks before offline `verify`. Require the restored enrollment’s exact `RESTART_BLOCK`, exit 0 with `VERIFIED`, and Stage 5b Step 5. Reinstall the same reviewed bytes through Stage 9i with empty live children and no release record. Keep the maintenance inhibit in force.

Retain the r2 `IN_STAGE12=no` exceptions for partial Stage 9i rollback and reviewed disposable A27i-9 teardown. Keep A27i-9’s **post-A27 `verify` exit 4** expectation. Apply both new-layout and legacy residual-file controls in D-IL-S12. Include direct C8 regression controls for residue with the drop-in and installed helpers already absent.

**Contract §§6 WP-I and 8.9, runbook Stage 9i inventory and Stage 13 test 1, A27i refusal rows, V9-3-interlock and V9-8**

> Capture `/var/lib/jarvis-interlock-v2` and both children by no-follow inventory. Record directory identity, owner, group, mode, ACL and actual mount ID. Verify the shared parent has exactly its reviewed children and exclude directory size and timestamps from comparison. Compare every record and marker entry by identity, custody and regular-file content. Census `.lock` and `.handler.lock` separately in `records/`. An absent lock may become a root:root `0600`, single-link regular file on the verified record mount with no extended ACL. An existing lock must retain its identity and verified custody. Any other lock change fails. Verify legacy absence or permitted empty W8 custody at both boundaries. A failed scan, stat, mount, ACL or hash check invalidates the observation. Preserve both captures and the lock census.

For Stage 13 test 1, capture the revised inventory before the HALT-held start attempt and after its correlated handler terminal. Require HALT precedence, no admission or main execution, no new incident or writer TRIP, and a stopped unit with no queued job. The existing Stage 15 HP-only release writes `/var/lib/jarvis-interlock-v2/records/last-invocation`. This ruling supplies no release command.

**Contract §§7.2 and 9.1**

> Council r6 resolves the platform admission mount defect with a single shared interlock write path and an expanded offline residue inventory. The r3 L and LR inventories remain in force. Before formal proof, pass the r6 Linux-root platform admission and clean-exit integration gate, the existing r2 live gates, and the amended Stage 12 residual-file and reinstall rehearsal. Service enforcement remains UNVERIFIED until formal A27i and V9-3-interlock pass on the independently reviewed candidate. Target deployment and arming require their existing separate authorization and evidence.

## 5. Review, pins, and PR #94 credit

Independently review the exact final candidate, revised contract and runbook, enrollment inventory delta, and proof kit together. Reissue the complete four-entry reviewed LF SHA-256 set in `REVIEWED-INTERLOCK-SUMS.txt` for the final candidate. `SHA_DC` and `SHA_DROPIN` necessarily change. Recompute `SHA_RBC` and `SHA_ALERT`; they retain their values if the reviewed bytes are identical. Keep r4’s committed placeholders and fill them only in the execution copy from the independent record. Pin the revised base unit and enrollment executable, regenerate and pin the admission fixture and any transient derivative, and update `kit.sha256` for every changed packaged artifact. Record candidate and installed byte checks, the exact commit, the reviewed kit identity, and the review reference with evidence from the rerun.

**PR #94 at `3dd8b5b` retains its historical evidence.** The interlock lifecycle added afterward has no inherited proof credit. The r6 platform unit and C8(d) edits do affect two surfaces present at that baseline, so the old evidence cannot establish the **revised** platform namespace or the **expanded** enrollment inventory. Re-run the affected platform, confinement and enrollment gates on the revised tip, including C8 refusal and the approved enrollment and offline-verify paths. Reuse prior evidence for byte-identical components within its original scope. Require the Windows and non-root Linux suites, the Linux-root gates, the HALT-held rehearsal, formal A27i, and V9-3-interlock on the independently reviewed tip before claiming service enforcement.

The review was read-only. No files were changed and no VM or test was run.

END OF RULING