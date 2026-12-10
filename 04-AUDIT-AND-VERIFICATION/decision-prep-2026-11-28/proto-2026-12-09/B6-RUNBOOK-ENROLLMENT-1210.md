# B6 runbook enrollment steps (owner Decision 18), 2026-12-10

Worktree `D:\jarvis-work\pr-ready\b6`, branch `fix/b6-rebase-1210`, base `074eaab`.
Commit: see the end of this file. Local only, not pushed. No production code changed.
Nothing was run on Linux or on a VM. Every Linux behaviour below is from reading the code.

## 1. What was added (line numbers in the new HARDWARE_RUNBOOK.md)

| Lines | Stage | Change |
|---|---|---|
| 80-95 | Stage 2 table | Rows for HALT (root:root 0644, one link), `safety-manifest.json`, `RESTART_BLOCK`, `/srv/jarvis/safety` (root:jarvis 1770), safety DB (root:jarvis 0660), witness (jarvis:jarvis 0640), `-wal`/`-shm` (jarvis:jarvis 0660). A paragraph on the B6 directory walk (root-owned, not g/o-writable, no ACL, same mount as `/`) and why the safety DB cannot sit in the jarvis-owned data dir. |
| 164-167 | Stage 2 block | `sudo install -d -o root -g jarvis -m 1770 /srv/jarvis/safety` |
| 172-202 | Stage 2 block | `chmod 0644` on HALT; exact `stat` checks of `/etc/jarvis`, HALT, the store; `findmnt` same-mount check; a python3 POSIX-ACL check that mirrors `refuse_posix_acl` |
| 207-213 | Stage 2 note | Decision 13 note kept, reworded per review F-2 (see section 5) |
| 425 | Stage 5 env | `JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db` (was `/srv/jarvis/data/...`) |
| 454-461 | Stage 5 | The manifest is the source of the safety DB/HALT paths; env overrides must be string-identical |
| 485-645 | new Stage 5b | Fresh-VM P1 enrollment: preconditions; manifest prepublication via `deploy/cp0708/jarvis-safety-maintenance prepublication`, atomic root publish, archive SHA-256; `RESTART_BLOCK` and empty DB; enrollment as `jarvis` (WAL, `_transition P1`, `stage_armed_witness`, `_transition ACTIVE`, read-backs, KillSwitch shows only HALT); jarvis-cannot-subvert checks |
| 659-664 | Stage 6 PASS | Adds `safety binding verified: True`, `restart block: PRESENT`; corrects the expected blocker text (it repeats, see 4.3) |
| 692-708 | Stage 6 STOP | B6 adds new F-093 instances to ScopeGuard (see 4.1); how to read `safety binding verified: False` |

## 2. Claim-to-code citations (paths relative to `01-CORE-ENGINE/`)

| Runbook claim | Code |
|---|---|
| Anchor is `/etc/jarvis`, manifest `safety-manifest.json`, HALT `HALT` | `core/safety_binding.py:18-20` |
| Manifest is root:root 0644, max 4096 bytes, canonical JSON, exact fields in order | `core/safety_binding.py:24-25, 49-59, 504-508` |
| `protocol_version` 1, 32-hex `installation_id`, uid>0, gid>0, policy one of two values | `core/safety_binding.py:22, 35-37, 509-516` |
| witness = db + `.witness`; halt = `/etc/jarvis/HALT`; db not in/under anchor and not in `/` | `core/safety_binding.py:517-520` |
| Prepublication writes `/etc/jarvis/HALT`, `db.witness`, `same-as-root-or-identity-self-bind`, random ID | `deploy/cp0708/jarvis-safety-maintenance:48-53, 326-333` |
| Helper loads only root-owned app `core/` source (Stage 3 must precede) | `deploy/cp0708/jarvis-safety-maintenance:16-39` |
| Every walked dir root-owned; not g/o-writable; not writable by a non-root checker | `core/safety_binding.py:386-395` |
| Store dir exactly `gid == store_gid` and mode `01770` | `core/safety_binding.py:390-392, 437-439` |
| Anchor always pinned `same-as-root`; store uses manifest policy | `core/safety_binding.py:373, 434-439, 506` |
| Different mount refused unless identity self-bind under the self-bind policy | `core/safety_binding.py:209-248` |
| POSIX ACL on any walked dir or opened file refuses; only ENODATA is "none" | `core/safety_binding.py:74-98, 389, 301` |
| HALT (and any flag) = regular, nlink 1, root:root 0644 | `core/safety_binding.py:309-312, 493-501` |
| HALT absent only on FileNotFoundError; any other error fails closed | `core/safety_binding.py:494-497`; `core/safety.py:394-401` |
| DB root:store_gid 0660; sidecars daemon_uid:store_gid 0660; `-journal`, or `-shm` without `-wal`, refused | `core/safety_binding.py:475-490` |
| Witness daemon_uid:store_gid 0640, max 256 bytes | `core/safety_binding.py:461-463`; `core/safety.py:310-312` |
| Daemon real/effective/saved UID and GID must equal manifest; no capabilities | `core/safety_binding.py:441-455` |
| Running requires DB enrollment ACTIVE, switch ARMED, witness ARMED, equal epochs, no HALT | `core/safety.py:370-405` |
| Witness staging needs DB (epoch, PENDING, TRIPPED), HALT and RESTART_BLOCK present | `deploy/cp0708/jarvis-safety-maintenance:218-243` |
| P1 needs WAL mode, a new empty store, epoch 1; result (1, PENDING, TRIPPED) | `deploy/cp0708/jarvis-safety-maintenance:251-284` |
| ACTIVE needs staged ARMED witness at the same epoch; result (1, ACTIVE, ARMED) | `deploy/cp0708/jarvis-safety-maintenance:299-309` |
| Helper CLI offers only prepublication (no live enrollment command) | `deploy/cp0708/jarvis-safety-maintenance:326-335`; README:103-112 |
| `JARVIS_SAFETY_DB` / `JARVIS_HALT_FILE` overrides must equal manifest values | `core/safety.py:339-345`; `core/bootstrap.py:211-218` |
| `kill_switch_os_enforced` = binding ok + daemon ok + `/etc/jarvis` not writable + absolute halt | `core/safety.py:478-500` |
| Preflight reports binding and restart block; block presence is not a blocker | `core/safety.py:463-476`; `core/bootstrap.py:357-358, 433-434` |
| Safety DB, witness, sidecars and default data-dir name are ScopeGuard safety paths | `security/protected_state_registry.py:243-251`; `core/bootstrap.py:220-224` |
| ScopeGuard flags writable safety paths and every writable ancestor | `security/scope_guard.py:139-142, 300-332` |
| Repeated HALT detail: Runtime start latches, second status() adds the latch | `core/bootstrap.py:262`; `core/safety.py:366-367, 402-411` |
| Stage 9 unit already lists `/srv/jarvis/safety` in `ReadWritePaths=` | HARDWARE_RUNBOOK Stage 9 (unchanged, from #83) |

## 3. README vs code disagreements and gaps

1. **No enrollment command.** README:103-112 says this outright, and the code agrees (`main()` offers prepublication only). Following the
   README alone, an operator cannot get from "manifest published" to "enrolled". Stage 5b therefore calls the reviewed primitives
   (`_transition`, `stage_armed_witness`) directly. It is labelled fresh-disposable-VM-only, HP-gated, and explicitly NOT the
   B0-B3 ceremony (it records no off-host INTENT through `record_intent`, has no custody record and no writer inventory). Reviewers
   should decide whether that is acceptable or whether the owner prefers to leave a STOP here until a reviewed adapter exists.
2. **Marker directory.** README:76-80 and `deploy/cp0708/jarvis-death-check:16, 58, 77` pin `/srv/jarvis/data` with
   `writable_group`, so it must be root:jarvis 1770 if the interlock is installed. The runbook keeps it jarvis:jarvis 0750. The
   interlock is a DRAFT that is not approved for installation (README:3-7), so I did not change the data dir. Installing the
   interlock later needs that change, plus `/var/lib/jarvis-interlock` root:root 0700 with `last-invocation` root:root 0600
   (initially `RELEASED\n`), plus `/etc/jarvis/alert-transport` root:root 0700.
3. **Helper location.** README:81 expects the helpers under `/usr/local/libexec`. Prepublication works from the root-owned app copy
   (`/srv/jarvis/app/deploy/cp0708/`), because `_load_installed_core` validates only `/srv/jarvis/app`. Stage 5b uses that path, so it
   does not install anything into `/usr/local/libexec`.
4. README:55 "Manifest, HALT, restart block and installation tombstone use root:root mode 0644" matches the code (`verified_flag`, `load_binding`).
   No disagreement on owners or modes was found.

## 4. Findings to bring to the owner

1. **Preflight GO is not reachable under the B6 layout, by code.** The B6 design needs the daemon to be able to write the safety DB
   (0660 group), the witness (0640 owner) and the store (1770). ScopeGuard registers all three as safety paths and reports each one
   the daemon can write, plus each writable parent (`security/scope_guard.py:300-332`). The default name
   `/srv/jarvis/data/jarvis_safety.db` is also registered (`core/bootstrap.py:221-224`), and its parent, the data dir, is writable.
   So `scope_guard_os_enforced` is False even after the steps here. This is the F-093 conflict in a new place. The runbook says so in
   the Stage 6 STOP box. The best reachable state is: binding verified, kill switch OS-enforced, halted only by HALT, with ScopeGuard
   still advisory. The Stage 6 PASS condition stays unreachable, as the runbook already said before this change.
2. **HALT mode was not enforced before.** `touch` under umask 027 gives 0640. B6 then reads HALT as unverifiable
   (`FAIL_CLOSED: cannot verify protected HALT`) instead of `halt file present`. That is still halted, but it fails the Stage 6
   check. Stage 2 now runs `chmod 0644` and checks with `stat`.
3. **The Stage 6 expected blocker text was wrong.** On a real run it reads `halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT`
   (see the latch row in section 2). Corrected.
4. Stage 12 backup and restore does not cover `/srv/jarvis/safety`. It needs a follow-up; not changed here.
5. The Stage 9b sweep unit has `ReadWritePaths=/srv/jarvis/data` only. Its Runtime reads the safety store read-only. With no
   sidecars it opens `immutable=1`; if `-wal`/`-shm` are present it opens `mode=ro`, which may need write access to `-shm`. That
   needs VM proof; the unit was not changed.

## 5. Review items from REVIEW-B6-FIX-074eaab.md (in the same commit)

- **F-2 (done):** the Decision 13 note no longer says "halt permanently". It now says the latch lasts for the process lifetime and
  a restarted process halts again while the symlink is still present. It also says HALT must be a single-link root:root 0644
  regular file. The Decision 13 citation is kept.
- **F-1 (done, changed form):** the requested parametrize entry `("kill_switch.db_path", "JARVIS_SAFETY_DB")` with `delattr` fails.
  It fails not on the assertion but with an `AttributeError` inside preflight: `KillSwitch.enforcement_report` reads
  `self.db_path` directly, at `core/safety.py:502`, outside a try. A deleted attribute crashes preflight. I added a dedicated test
  instead, `test_preflight_bound_switch_with_none_db_path_reads_not_absolute`. It sets `kill_switch.db_path = None` on a bound
  switch and asserts `state path not absolute: JARVIS_SAFETY_DB` and no `state path unavailable` blocker. Mutation check:
  temporarily forcing `safety_unbound = True` in `core/bootstrap.py` makes the new test FAIL. Reverted afterwards, and
  `git status` shows bootstrap.py unchanged. Side note for the owner: preflight raising on a missing `kill_switch.db_path` is a
  small robustness gap, not a safety one (it raises, so nothing proceeds).
- `tests/test_bootstrap_state_paths.py`: 79 passed (Windows).

## 6. Only a real Ubuntu 24.04 VM run can prove these (not run here)

- Every Stage 2 and Stage 5b command runs as written (bash, `stat` formats, `findmnt`, `mv -T -n`, sudo heredoc stdin).
- The prepublication output is accepted by `load_binding` as root and as jarvis.
- SQLite creates `-wal`/`-shm` as `jarvis:jarvis 0660` (mode copied from the 0660 DB) and removes them on last close, on the
  deployed SQLite build.
- `PRAGMA journal_mode=WAL` on a zero-length file, followed by P1, gives the exact three-entry schema that `_snapshot` requires.
- The witness publish as jarvis in the sticky store; the step 5 removal attempts are denied.
- The preflight output matches the Stage 6 text: binding verified, `kill_switch_os_enforced` True, HALT-only halt sources, and
  ScopeGuard advisory with exactly the expected entries.
- Under systemd (`ProtectSystem=strict`, `ReadWritePaths=/srv/jarvis/safety`), the identity self-bind is admitted and `/etc/jarvis`
  stays on the `/` mount. The sweep unit's read-only access to the store (4.5).
- All of the README's own VM proofs (README:131-148) remain open.

## 7. Test run and commits

- Full kernel suite, from `01-CORE-ENGINE`, Windows: `python -m pytest -q --ignore=tests/platform`, run before `bb75ac1`.
  Result: 2551 passed, 28 skipped, 21 deselected, 26 xfailed, 2 failed. The two failures are only the allowed F-122 pair,
  `test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`.
- Commit `bb75ac1` (parent `074eaab`): runbook enrollment steps, review F-1 test, review F-2 wording.
- Commit `b01ed87` (parent `bb75ac1`), docs only: owner decisions 20 and 21 (section 8). `tests/test_bootstrap_state_paths.py`:
  79 passed.
- Both commits are local on `fix/b6-rebase-1210`, not pushed. Owner OK is needed before merge. Second-person check: pending (Javed).

## 8. Owner decisions 20 and 21 (2026-12-10), applied in b01ed87

- **Decision 20.** Stage 5b now opens with a STOP box: "STOP: needs a reviewed enrollment command (no reviewed live enrollment
  CLI exists; the B0-B3 ceremony is not implemented)". The working steps stay below it under "Reference for a fresh disposable VM
  only — not for any real host". This settles item 3.1.
- **Decision 21.** Finding 4.1 is recorded as F-093 evidence. The Stage 6 STOP box now cites F-093 and says the fix belongs to the
  F-093/NTI account-split design (pending, waits for Javed). No code change.
- Findings 4.2-4.5 and item 3.2 are kept as documented.

## Evidence for F-093 (Decision 21)

Under the B6 layout, `scope_guard_os_enforced` is False by code. This is so even if F-093's data-directory entries are resolved.
Paths are relative to `01-CORE-ENGINE/`, at `074eaab`/`bb75ac1`.

- The daemon must be able to write the safety state to record a trip:
  - DB is `root:store_gid 0660` (`core/safety_binding.py:476`), updated by the daemon (`core/safety.py:243-273`).
  - Witness is `daemon_uid:store_gid 0640`, republished by the daemon on a trip (`core/safety.py:295-316`, `core/safety_binding.py:462`).
  - The store must be exactly `root:store_gid 01770` (`core/safety_binding.py:390-392`).
  - Sidecars are daemon-owned 0660 (`core/safety_binding.py:479-481`, `core/safety.py:284`).
- The bound DB, witness and sidecars are registered as protected safety paths: `security/protected_state_registry.py:243-251`, used
  at `core/bootstrap.py:220`. The default data-dir name `jarvis_safety.db` and its sidecars are added as well: `core/bootstrap.py:221-224`.
- ScopeGuard puts every safety path into the absolute-forbidden set (`security/scope_guard.py:139-142`). It reports:
  - any target the process can write (`security/scope_guard.py:300-309`);
  - every writable ancestor of a safety path, as "writable safety parent" (`security/scope_guard.py:314-332`).

  The DB (group-writable), the witness (owner-writable), `/srv/jarvis/safety` (group rwx) and `/srv/jarvis/data` (jarvis-owned)
  all match.
- Preflight turns `scope_guard_os_enforced = False` into the blocker "scope guard is advisory" (`core/bootstrap.py:304, 361-362`),
  so `go` is False.

## Review fixes (2026-12-10)

Applied from REVIEW-B6-RUNBOOK-1210.md (PASS-WITH-FIXES) as local commit `9174a46` on `fix/b6-rebase-1210`
(worktree `D:\jarvis-work\pr-ready\b6`, parent b01ed87). Not pushed. Docs only: HARDWARE_RUNBOOK.md is the only file changed.
Line numbers are in the 9174a46 runbook.

| Item | Runbook lines (9174a46) | Status |
|---|---|---|
| F1 broken Stage 2 table | 87 (row moved into the table, above the paragraph at 89-98) | FIXED. A table check of the whole file found 2 tables, 0 bad rows and no open code fence |
| F2 Stage 12 leaves out B6 state | 1320-1330 (note after the recovery-set paragraph) | FIXED. Says the safety store and manifest are not covered, not to use SQLite `backup()`, and that B6 backup/restore belongs to the B0-B3 ceremony (README "Ceremony gates and current implementation", not implemented). No procedure was invented |
| F3 #83/#84 deploy-file conflict | 468-470 (Stage 5 note) | PARTLY DONE IN RUNBOOK. Adds the Decision 24 line: #84's template uses the same `JARVIS_SAFETY_DB`, and #83 merges before #84. The #84 template, service and sync-test update, plus the PR-body and merge-guide entries, are still open (see follow-ups) |
| F4 Stage 6 ScopeGuard contradiction | 708-714 | FIXED. Runtime-protected files: file plus immediate parent. B6 safety paths (manifest, HALT, RESTART_BLOCK, INSTALLED, safety DB, witness, sidecars, default data-dir name): every ancestor up to `/`. Matches `scope_guard.py:314-332` and `protected_state_registry.py:243-251` |
| N1 VM guard | 529 (Stage 5b Step 1) | FIXED. `systemd-detect-virt --vm -q` guard added |
| N2 mount wording | 93-97 | FIXED. Adds the identity self-bind on the root device (`safety_binding.py:209-248`) |
| N3 FAIL example | 688-695 | FIXED. Labelled as the state without an enrolled B6 store; with B6 enrolled the expected value is `[ok] kill_switch_os_enforced = True` |
| N4 real-host outcome | 697-701 | FIXED. `safety binding verified: False`, `restart block: UNKNOWN (service enforcement unverified)`, blockers including `kill switch halted: safety binding unavailable: ...` and `safety binding or restart block unverified: ...`. Checked against `safety.py:333-335, 366-367, 407-411, 471-473` and `bootstrap.py:356-358, 433-434` |
| N5 re-halt commands set no mode | 1503-1507, 1520, 1779 | FIXED. `touch && chown root:root && chmod 0644`, plus a sentence saying never to use `install` or `ln -s` (Decision 13) |
| N6 non-empty HALT refused | 180-185 (Stage 2) | FIXED. Stage 2 accepts `regular file` or `regular empty file` (`verified_flag`/`check_file` set no emptiness rule). Stage 5b Step 1 still requires empty, which the review accepts for a fresh install |
| N7 sweep unit reads the store read-only | not changed | FOLLOW-UP. Needs a check of the sweep's Runtime and SQLite read-only-shm behaviour, or a VM proof item. F-094 already blocks the sweep |
| N8 `mv -T -n` leftover | 563 | FIXED. `sudo rm -f -- "$PENDING"` added after the move |
| N9 marker parent ownership (README vs runbook) | not changed | FOLLOW-UP. Outside this diff. Matters only if the draft interlock is installed |

Verification: `tests/test_bootstrap_state_paths.py`, run from `01-CORE-ENGINE` with basetemp `D:\jarvis-work\scratch\b6rb-tmp`: 79 passed.
Nothing was run on Linux or a VM.

Remaining follow-ups:
1. F3 / Decision 24: #84 updates `deploy/env/jarvis.env.template`, `deploy/systemd/jarvis.service` (`ReadWritePaths` gains `/srv/jarvis/safety`) and the DEPLOY-SYNC blocks together. Record the merge order (#83 before #84) in the #83 PR body and the merge guide.
2. N7: add a runbook sentence or a VM-proof item for the sweep's read-only access to the safety store.
3. N9: reconcile the `/srv/jarvis/data` marker-parent ownership between `deploy/cp0708/README.md` and the runbook before any interlock install.
4. The Decision 25 approval for #83 also needs the Linux test issue resolved before push. These docs fixes do not address it.
5. The Stage 5b reference commands still need a run on a disposable VM (section 6 VM-proof list; P1-P4 belong to Javed, Decision 22).
