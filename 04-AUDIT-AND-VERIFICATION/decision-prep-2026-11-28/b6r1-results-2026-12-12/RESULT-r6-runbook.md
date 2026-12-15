# RESULT-r6-runbook: HARDWARE_RUNBOOK.md for COUNCIL-b6r1-interlock-v2-r6

Date: 2026-12-15. Worktree `D:\jarvis-work\b6r1\final`, branch `b6r1/integration-final`.
Commit **a17defe** "runbook: interlock r6 shared-parent layout (Council r6)" (runbook only, no push).
Parent aa265c2. File is LF and has no BOM, and the committed blob equals the working file.
Diff: +522/-144.

## Changes by stage

- **Stage 2 table**: the old record and marker rows are replaced by the r6 layout: parent `0755`, `records` root `0700`, `clean-exit` jarvis `0700`. Two legacy rows are added. `/var/lib/jarvis-interlock` may stay as an empty W8 directory. `/var/lib/jarvis-clean-exit` must be absent.
- **Stage 9 unit mirror**: two edits, matching the product agent's `deploy/systemd/jarvis-platform.service` byte for byte:
  - the `# /var/lib/jarvis-interlock (cp0708 record dir, Decision 34/W8) must exist.` line is removed;
  - the write-path line is now `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis-repos`.
- **Stage 9, new note**: a Decision 44 unit-change note quotes the ruled `ReadWritePaths` line.
- **Stage 9 F-A18 block**: the prerequisite to create or check the legacy directory is removed. The HALT-asserted check and the `/srv/jarvis-repos` `jarvis:jarvis 0750` custody check stay. The HALT-refusal prose stays.
- **Stage 9i prose**:
  - The intro now names the sole write path and the `JARVIS_CLEAN_EXIT_DIR` setting, and quotes the ruled drop-in lines.
  - New: the r6 layout table (§1, verbatim rows) and the legacy residue rule.
  - The r2 Condition 2 inventory paragraph is replaced by the ruled §§6/8.9 text (exact).
  - New: the ruled §§8.6–8.6a text (exact), with a mapping to the block steps.
  - The prerequisites no longer require the legacy directory.
- **Stage 9i inventory tool** (`/root/jarvis-il/inventory.py`) is rewritten:
  - It does a no-follow, descriptor-based census of the parent and both children: identity, owner, group, mode, ACL, and the actual mount ID from `/proc/self/fdinfo`.
  - It requires exactly the two reviewed children, each with the parent's mount ID and the host `/` mount.
  - It takes the `.lock`/`.handler.lock` census in `records/`. A newly created lock must also be on the record mount ID.
  - At both captures it accepts only legacy absence or an empty W8 directory, and the legacy state must be unchanged between them.
  - Size and timestamps are excluded from the comparison.
- **Stage 9i install block**:
  - It uses the exact `ILROOT`/`RECDIR`/`MARKDIR` assignments, plus `LEGREC`, `LEGMARK`, `RWP_WANT` and `ENV_WANT`.
  - Step 3 rejects legacy residue: both `last-invocation` paths, `/var/lib/jarvis-clean-exit` present, or a non-empty or wrongly owned legacy directory. It also verifies any existing parent and children before reuse.
  - Step 6 creates only the missing directories, then requires exact custody, exactly two children and empty children.
  - Step 8 adds the parent and children to the `/` mount and ACL check, and requires their mount ID to equal the host `/` mount ID. The legacy directory, if present, is ACL-checked.
  - Step 9 replaces the old marker write-path check with three checks:
    - exactly the five effective `ReadWritePaths` (sorted compare);
    - exactly one `JARVIS_CLEAN_EXIT_*` assignment, equal to `JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-interlock-v2/clean-exit`;
    - no mount-override properties, `ProtectSystem=strict`, `PrivateTmp=yes`.
  - The existing environment, command-order, alert, flag and activation checks are kept.
  - The marker-directory creation after `put 2` is moved to step 6.
- **Stage 12 prose**:
  - The r1 Condition 5 Stage 12 quote is replaced by the ruled §8.8 text (exact), and the ruled C8(d) text (exact) is added.
  - DIAG-S12-1215 item 3 is fixed: the text now says `verify` **exits 4 (`STOP: B0 finding at the final inventory: present: <path>`)**. It no longer says "refuses".
  - The `IN_STAGE12=no` exceptions are kept, and a note now says A27i-9's post-A27 `verify` still exits 4.
- **Stage 12 block**:
  - It uses the exact assignments.
  - The parent must be absent, or `root:root 0755` with only its two children.
  - A fresh `root:root 0700` archive gets the source-labelled directories `v2-records`, `v2-clean-exit`, `legacy-interlock` and `legacy-clean-exit`.
  - A Python mover checks source and destination custody and ACLs through no-follow descriptors. It requires the same filesystem and moves each entry with `renameat`, so it never falls back to copying. It refuses to overwrite and fsyncs both directories.
  - The inventory and hashes cover top-level entries only and never descend into a directory.
  - The emptied legacy marker directory is removed with `rmdir`.
  - The C8(d) proof is expanded:
    - both `last-invocation` paths and `/var/lib/jarvis-clean-exit` must be absent;
    - the legacy record directory and the new children must be empty, with exact custody, mount ID and ACL checked by no-follow descriptors;
    - the parent may hold only its two children;
    - any observation error refuses.
- **Stage 13 test 1**: the comments and fail message now name the r6 inventory, and the prose now covers the shared parent, both children, the `records/` lock census and the legacy state. The ruled Stage 13 test 1 paragraph is added verbatim. The R2-F1 300 s handler wait is unchanged. The test-1 block itself has no interlock paths; it goes through `inventory.py`.
- **Stage 15**: the release record path is now `/var/lib/jarvis-interlock-v2/records/last-invocation`. Legacy records are never carried over, and the stage supplies no release command.

## Deviation for review: one new pin placeholder

The ruled §8.6 text says "Verify the base fragment against its independent review pin". To implement it, I added `SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256` to Stage 9i, checked in step 1 with a `root:root 644 1` custody check and a sha256 check of `/etc/systemd/system/jarvis-platform.service`.

- Its placeholder token is different on purpose, so the count of `=REPLACE_WITH_REVIEWED_SHA256` stays exactly **4**, as Council r4 requires.
- **The kit must fill `SHA_UNIT` in the execution copy, or Stage 9i will STOP.** Revert this if it is unwanted.

## Verification

- `D:\jarvis-work\b6r1\r6rb\check_r6.py` checks the ruled texts byte for byte against the runbook. All of these are present:
  - the C8(d), §§8.6–8.6a, §8.8, §§6/8.9 inventory and Stage 13 test 1 paragraphs;
  - the base `ReadWritePaths` line;
  - the drop-in `Environment`/`ReadWritePaths` lines;
  - the `ILROOT`/`RECDIR`/`MARKDIR` block;
  - the 4 layout table rows.

  One text is reported MISS on purpose: the §§7.2/9.1 paragraph, which is contract-only and out of the runbook's scope. The script also counts 4 SHA placeholders.
- Git Bash `bash -n` passes on all 17 bash blocks of Stages 9, 9i, 12, 13 and 15 (`D:\jarvis-work\b6r1\r6rb\block01..17.sh`), and every embedded `<<'PY'` heredoc parses with `ast.parse`.
- HALT lint: `test_e_t8_runbook_text_gates` passes. No `HALT`/`RESTART_BLOCK` removal was added; the only new removal is `rmdir` of the legacy marker directory.
- pytest from `01-CORE-ENGINE` (basetemp `D:\jarvis-work\b6r1\r6rb\pt*`), on the runbook-related files:
  - `test_runbook_stage9_block_equals_the_unit_of_record_byte_for_byte` **passes** against the product agent's revised unit. It failed only in a first run made before the unit change landed.
  - **6 tests still fail. Every failure is an assertion that hard-codes the OLD ReadWritePaths line**, which is test scope for the product agent:
    - `tests/test_deploy_runbook_sync.py::test_unit_of_record_keeps_the_retired_units_confinement_and_does_not_loop`
    - `tests/test_deploy_runbook_sync.py::test_e_t2_unit_of_record_is_r1_narrowed_and_ordered_after_the_writer_socket`
    - `tests/platform/deploy/test_wsl_deploy_w8_w9.py::test_platform_unit_read_write_paths_match_the_runbook_stage9_block` (L252-253)
    - `tests/deploy_nightshift/test_nightshift_host_scripts.py::test_clone_root_is_writable_for_the_daemon_only` (L440-441)
    - `tests/platform/deploy/test_enforcement_check_fix.py::test_unit_serves_api_in_daemon_and_loads_platform_env_after_kernel_env` (L152-153)
    - `tests/platform/ambient/test_ambient_p3.py::test_systemd_unit_hardening_keys` (L105-106)

## Not done (outside this brief)

Contract r3.4, the kit/proof rows (D-IL-S12, A27i, V9), the enrollment executable, the new pins and `kit.sha256` were not touched. The Night Shift unit keeps `/var/lib/jarvis-interlock` (W8), as the ruling allows. Nothing was run on a host: all runbook blocks remain **UNVERIFIED**.

## r7 addendum (COUNCIL-b6r1-interlock-v2-r7), 2026-12-15

Commit **bb9f02b** "runbook: Council r7 operator guidance (replay alias handling)" (runbook only, no push; parent 0539fc0 line; +25/-1).

- r7 item 2 quoted operator guidance added byte for byte in 4 places (verified count = 4):
  Stage 9i after the drop-in ini lines (JARVIS_CLEAN_EXIT_DIR / alias handling); Stage 9i "After an incident"
  (--status / --replay, plus a short note: --status is a read-only census, --replay takes the handler lock and
  can update incident state or TRIP, so run it from an environment without inherited JARVIS_CLEAN_EXIT* aliases);
  Stage 12 after the Q-6 incident paragraph; Stage 15 at the HP recovery-decision line.
- r7 item 1: the runbook states no r6 negative mount control (grep: no self-bind/child-bind control text), so nothing to align.
- Item 5 confirmed: SHA_UNIT=REPLACE_WITH_REVIEWED_UNIT_SHA256 present once; 4 SHA_* placeholders unchanged.
- No bash block changed (prose only). LF, no BOM.
- Runbook tests from 01-CORE-ENGINE (basetemp D:\jarvis-work\b6r1\r6rb\pt2): 207 passed, 10 skipped, 0 failed
  (the 6 earlier stale-ReadWritePaths failures are fixed by the product agent's test updates).
## Review N3 addendum, 2026-12-15

Stage 9i step 9 now greps `^JARVIS_CLEAN_EXIT` (was `^JARVIS_CLEAN_EXIT_`), matching jarvis-death-check check_process_environment (alias = any name starting JARVIS_CLEAN_EXIT other than JARVIS_CLEAN_EXIT_DIR); step 4's env-file reserved pattern widened to `JARVIS_CLEAN_EXIT[A-Za-z0-9_]*` for the same rule. bash -n on all 17 blocks OK, heredocs parse, 4 SHA placeholders kept; runbook tests 207 passed, 10 skipped. Commit: see git log (runbook: Stage 9i alias check matches the helper prefix (review N3)).
