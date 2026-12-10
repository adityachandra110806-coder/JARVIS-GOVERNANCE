# Independent review: B6 runbook enrollment steps (owner Decision 18), 2026-12-10

Subject: `git diff 074eaab b01ed87` on `fix/b6-rebase-1210` (worktree `D:\jarvis-work\pr-ready\b6`, HEAD b01ed87).
Reviewer: second agent (Claude), read-only. No edits, commits or pushes. Nothing was run on Linux or a VM.
I formed my view from the diff and the code first, then read B6-RUNBOOK-ENROLLMENT-1210.md to compare (section C).
Code paths are relative to `01-CORE-ENGINE/`. Runbook line numbers are in the b01ed87 HARDWARE_RUNBOOK.md.

## Verdict: PASS-WITH-FIXES

Every concrete claim I checked against the code is correct: owners, modes, the HALT policy, the manifest location,
format and fields, the restart block, the witness, the side files, the env-must-match-manifest rule, the preflight
strings, the fail-closed behaviour and the F-093 explanation. Decisions 20 and 21 are implemented. The added test is
meaningful. Four fixes are needed before merge: F1 (a broken table), F2 (Stage 12 now silently leaves out safety
state), F3 (a merge conflict with #84's runbook-sync test) and F4 (an older Stage 6 paragraph the new text contradicts).
The rest are nits.

## A. Claims verified against code (all correct)

| Claim (runbook line) | Code |
|---|---|
| HALT root:root 0644, single link, regular; anything else fails closed (80, 172-175, 207-213) | `core/safety_binding.py:309-312, 493-501`; `core/safety.py:394-401` (any error -> FAIL_CLOSED "cannot verify protected HALT") |
| A 0640 HALT halts as unverifiable, not as "halt file present" (172-174) | same: `check_file` raises, so it is caught at `safety.py:400` |
| Manifest `/etc/jarvis/safety-manifest.json` root:root 0644, canonical, 8 fields in order (81, 533-537) | `safety_binding.py:18-25, 49-59, 504-523`; helper `manifest_bytes` :48-53 |
| `mount_policy` = `same-as-root-or-identity-self-bind`; anchor always same-as-root (536-537) | helper :52; `safety_binding.py:373, 434-439, 506` |
| daemon_uid/store_gid = jarvis UID and primary GID; real, effective and saved IDs must match; no capabilities (537-539, 719-721) | `safety_binding.py:441-455` |
| RESTART_BLOCK root:root 0644, needed for witness staging (82, 564-566) | helper `stage_armed_witness` :222-226; `verified_flag` |
| Store root:jarvis 1770 exactly (83, 166, 180) | `safety_binding.py:390-392` |
| DB root:jarvis 0660; witness jarvis:jarvis 0640; -wal/-shm jarvis:jarvis 0660; -journal refused (84-86) | `safety_binding.py:462, 475-490`; `safety.py:279-292` |
| Walk: root-owned, no g/o write except the store, not writable by a non-root checker, no POSIX ACL, mount check (88-95) | `safety_binding.py:74-98, 383-400` (see N2 on the mount wording) |
| ACL script matches `refuse_posix_acl`: only ENODATA means "no ACL" (185-202) | `safety_binding.py:91-98` (the code also runs listxattr; getxattr alone is enough to detect an ACL) |
| Env overrides must be string-identical to the manifest; a difference halts (454-460) | `core/safety.py:339-345`, `_latch` at :335; `core/bootstrap.py:211-218` (only a set variable is passed) |
| A DB under jarvis-owned `/srv/jarvis/data` is refused (94-95, 458-460) | `safety_binding.py:386-387` (`st_uid != 0`) |
| Helper refuses a jarvis-writable `core/` (515-517) | helper `_load_installed_core` :16-39 |
| Step 4 must run as jarvis so the sidecars are jarvis:jarvis (577-581) | `db_inventory` needs uid=daemon_uid. SQLite chowns sidecars to the DB owner only when euid is 0 and copies the DB mode, so the umask has no effect |
| Step 4 sequence: WAL, P1 -> (1,PENDING,TRIPPED), stage witness epoch 1, ACTIVE -> (1,ACTIVE,ARMED), read-backs, only HALT_FILE as source with `_defer_status` (583-624) | helper :218-323; `safety.py:210-235, 319-405` (constructor `status()` would latch first, so the comment is right) |
| `restart block: PRESENT (service enforcement unverified)`, `safety binding verified: True` (669-670) | `core/bootstrap.py:433-434`; `safety.py:463-476` |
| Expected blocker `kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT` (671-674) | `bootstrap.py:262` latches at start-up. Then `safety.py:366-367` (latch) and :397 (HALT file) both add the same detail, and `bootstrap.py:356` reports it |
| The restart block is reported but is not a blocker (650-652) | `bootstrap.py:357-358` checks only `verified` |
| Decision 21 / F-093: safety paths go into ScopeGuard's absolute set. Writable DB/witness/sidecars are flagged (`scope_guard.py:300-309`). Every writable ancestor, including `/srv/jarvis/safety` and, through the registered default `/srv/jarvis/data/jarvis_safety.db`, `/srv/jarvis/data`, is flagged as "writable safety parent" (`scope_guard.py:314-332`). This is registered at `bootstrap.py:220-224` (703-717) | correct. `scope_guard_os_enforced` is False by design, and `bootstrap.py:361-362` adds the blocker |
| `[ok] kill_switch_os_enforced = True` when enrolled (713) | `safety.py:478-500` (binding + daemon + HALT readable + `/etc/jarvis` not writable) |
| Step 5: jarvis cannot unlink the root-owned DB in the sticky store, or the flags/manifest in `/etc/jarvis` (628-647) | sticky bit plus root ownership. Running the glob under `sudo sh` is right, because the store is not searchable by others |

Decision 20: implemented. The STOP box (487-493) comes first and says plainly "Do not enroll a real host". The reference
heading (495) and paragraph (497-507) say VM-only, fresh-install-only, not the B0-B3 ceremony, and HP authorization
needed even on a VM. See N1 for an optional mechanical guard.

Decision 21: implemented, and the explanation is correct (table above).

Commands: valid Ubuntu 24.04 syntax. Every mode is set explicitly (`install -m`, `chmod`, `mktemp` 0600 then chmod
0644), so umask is handled. There is no recursive chmod/chown and nothing becomes world-writable. The only
group-writable objects are the ones the design requires: the store, the DB and the sidecars.

Added test (`tests/test_bootstrap_state_paths.py:443-461`): meaningful, not tautological. With the switch bound, it
sets `kill_switch.db_path=None`. It asserts the "not absolute" blocker and no "unavailable" blocker. A mutation that
forces `safety_unbound=True` (`bootstrap.py:327`) turns the blocker into `state path unavailable (safety binding
unavailable)`, so lines 459-460 fail. The comment about delattr is accurate: `safety.py:502` catches only
OSError/TypeError, so a missing attribute raises AttributeError. I re-ran the file on Windows with a scratch
basetemp: 79 passed.

## B. Findings

**F1 - Medium (fix). Stage 2 table broken, lines 87-96.** The new paragraph (88-95) sits between table rows. The
`/usr/local/bin/jarvis-backup` row (96) is cut off from the table and renders as a line of pipes. That row states an
ancestor-protection requirement, so it would be lost from the table.
Fix: move the row up to directly after line 86, and put the paragraph after it.

**F2 - Medium (fix). Stage 12 backup now silently leaves out B6 safety state (contradiction with Stage 12, lines
1289-1294, 1326).** `jarvis-backup` backs up `data.glob("*.db")` and says it captures "all data SQLite databases" and
"targets the Stage 5 paths". Stage 5 now puts the safety DB in `/srv/jarvis/safety`, so the recovery set no longer
holds the safety DB, the witness or the manifest. Nothing in the runbook says so. The drafter's record (4.4) notes this
as a follow-up, but an operator reads the runbook, not the record. Copying B6 state with SQLite `backup()` would also
be wrong: the README requires inventory, hashes and a WAL fold, and makes restore a separate HP decision
(`deploy/cp0708/README.md:91-101`; helper `inventory`/`fold_backup`).
Suggested text after line 1294: "This set does not include the B6 safety store (`/srv/jarvis/safety`: DB, witness,
sidecars) or `/etc/jarvis/safety-manifest.json`. Do not copy or restore them with this script. B6 backup and restore
belong to the reviewed B0-B3 ceremony (`deploy/cp0708/README.md`, "Ceremony gates"), which does not exist yet. The
archived manifest bytes and SHA-256 from Stage 5b are the only B6 record kept here."

**F3 - Medium (fix, cross-PR). Conflicts with #84's runbook-sync test.** On the merge trial
(`D:\jarvis-work\pr-ready\trial`, `scratch/merge-trial-1210`, which does not contain b01ed87):
- `01-CORE-ENGINE/deploy/env/jarvis.env.template:17` still has `JARVIS_SAFETY_DB=/srv/jarvis/data/jarvis_safety.db`.
- `deploy/systemd/jarvis.service:35` has no `/srv/jarvis/safety` in `ReadWritePaths`.
- `tests/test_deploy_runbook_sync.py` requires these files to match the runbook's DEPLOY-SYNC blocks byte for byte.

Whichever of #83 and #84 merges second will fail that test, or hit a textual conflict in Stage 5/9. There is a worse
case if the template is installed as-is: an env file that names `/srv/jarvis/data/...` differs from the manifest, so
the switch latches. That fails closed, but it is wrong. Owner Decision 1 also says the template must match the runbook
byte for byte.
Fix: record this in the #83 PR body and the merge guide as a merge-order item. The second PR to merge updates the
template, the service mirror and the DEPLOY-SYNC blocks together.

**F4 - Low/Medium (fix). Stage 6 contradicts itself about ScopeGuard (lines 688-692 vs 706-708).** The older paragraph
says ScopeGuard "checks each protected file and its immediate parent only ... It does not check the ancestor chain".
For safety paths the code walks every ancestor up to `/` (`security/scope_guard.py:314-332`), and the new B6 note
correctly says "each writable parent directory".
Suggested text: "For runtime-protected files it checks each file and its immediate parent. For the B6 safety paths
(manifest, HALT, RESTART_BLOCK, INSTALLED, safety DB, witness, sidecars) it checks every ancestor directory up to `/`.
It does not check the ancestor chain of other files."

**N1 - Low (nit). Stage 5b reference steps have no mechanical VM guard.** The wording is unmistakable, but the blocks
are copy-paste runnable. Optionally add to Step 1:
`systemd-detect-virt -q --vm || { echo 'STOP: not a VM; Stage 5b reference steps are VM-only (Decision 20)' >&2; exit 1; }`.

**N2 - Low (nit). Mount wording, lines 92-93.** "on the same mount as /" is exact for the anchor. Under the manifest
policy the store may also sit on a systemd `ReadWritePaths=` identity self-bind (`safety_binding.py:209-248`).
Add: "(at run time the store may also be an identity self-bind created by `ReadWritePaths=`; see Stage 5b)". The
install-time `findmnt` check (181-184) is still right.

**N3 - Low (nit). Stage 6 example contradicts the new expectation (678-681 vs 713).** The example shows
`[FAIL] kill_switch_os_enforced = False`, but with B6 enrolled the expected result is `[ok] ... True`. Label the example
"without an enrolled B6 store (for example on a real host while Stage 5b is a STOP)".

**N4 - Low (nit). The real-host outcome of Stage 6 is not stated.** The PASS text cites Stage 5b, which is a STOP on a
real host. Add one line: "On a real host, until Stage 5b's STOP is lifted, expect `safety binding verified: False`,
`restart block: UNKNOWN`, and blockers including `safety binding unavailable at startup: ...`." This follows from
`bootstrap.py:228-231, 357-358`.

**N5 - Low (nit). Re-halt commands elsewhere set no mode.** Lines 1467, 1481 and 1740 use bare
`sudo touch /etc/jarvis/HALT`. If sudo's effective umask is 027, the file comes out 0640. That is still halted
(FAIL_CLOSED), so it is not a safety gap, but it contradicts the Stage 2 rule. Append `&& sudo chmod 0644 /etc/jarvis/HALT`.
Do not use `install` to re-halt an existing HALT, because it unlinks and recreates the file.

**N6 - Low (nit). The "regular empty file" checks (179, 527) refuse a non-empty HALT.** `jarvis-death-check`
(`assert_flag("HALT", event)`, :152) writes a non-empty HALT, and the code does not require HALT to be empty. In Step 1
this is acceptable, because a fresh host never has one. If Stage 2 is re-run on a redeploy, it STOPs for no real
reason. Accept either `regular file` or `regular empty file` in Stage 2.

**N7 - Info. Stage 9b sweep unit (`ReadWritePaths=/srv/jarvis/data`, line 891).** The sweep's Runtime reads the store
read-only. A trip from the sweep could not be made durable (writes would fail with EROFS). A read while the daemon has
`-wal`/`-shm` open depends on SQLite's read-only-shm support. The drafter's record (4.5) notes this; one runbook
sentence or a VM-proof item would close it. F-094 already blocks the sweep.

**N8 - Info. `mv -T -n` (551).** If the destination appeared between the check and the move, coreutils 9.4 may skip
silently, leaving `.safety-manifest.XXXX` in `/etc/jarvis`. Only root can cause this, so it is harmless. Optionally add
`sudo rm -f -- "$PENDING"` at the end.

**N9 - Info (outside this diff).** README:76-80 and `jarvis-death-check` expect the marker parent `/srv/jarvis/data`
to be root:jarvis 1770, but the runbook keeps it jarvis:jarvis 0750. The drafter's record (3.2) notes this. It matters
only if the draft interlock is ever installed.

## C. Comparison with the drafter's record (B6-RUNBOOK-ENROLLMENT-1210.md)

- Agree: all claim-to-code citations in its section 2, findings 4.1-4.3, the F-1 test reasoning, and the Decision 20/21
  application.
- The record noted these but the runbook does not carry them: Stage 12 (4.4 -> my F2) and the sweep (4.5 -> my N7).
- New in this review: F1 (broken table), F3 (#84 template/service/sync-test conflict), F4 (Stage 6 ancestor-chain
  contradiction), and N1-N6, N8.
- The record's VM-proof list (section 6) is correct and complete for the runbook's commands.
