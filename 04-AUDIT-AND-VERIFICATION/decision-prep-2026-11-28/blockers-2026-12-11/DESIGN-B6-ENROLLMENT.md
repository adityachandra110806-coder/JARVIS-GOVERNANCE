# DESIGN: B6 safety-enrollment command (P1, fresh host) - `jarvis-safety-enroll`

Status: DESIGN ONLY. Nothing in this file has been built, run, or reviewed. Written 2026-12-11 by a
read-only Opus design agent under Owner Decision 47 (2026-12-11). Decided by: Aditya (owner) 2026-12-11.
Second-person check: pending (Javed).

Code base read: worktree `D:\jarvis-work\m1\nproc`, branch `m1/nproc-linux-fix`, HEAD `5eeaab0`.
Unless noted, paths are relative to `01-CORE-ENGINE/` in that worktree. The draft helper
`deploy/cp0708/jarvis-safety-maintenance` is byte-identical on this HEAD, on `fix/b6-killswitch-cp0708`
(`80c9f5c`) and on `fix/b6-rebase-1210` (`9174a46`). All three copies have the same SHA-256,
`90A47BE6...FF479B42`, checked with `git show` + `Get-FileHash`.

Things I could not check from code are marked **UNVERIFIED**. Nothing was run on Linux or on a VM.
No tests were run: running them writes caches, and this was a read-only pass.

---

## 0. Inventory (done first)

### 0.1 Files on the enrollment path and files that read the enrolled state

| File | Role | Protected kernel? |
|---|---|---|
| `core/safety_binding.py` | Fixed anchor `/etc/jarvis` (:18), manifest name (:19), HALT (:20), `SIDECARS` (:21), `ID_PATTERN` (:22), `MAX_EPOCH` (:23), `MANIFEST_FIELDS` (:24-25), `WITNESS_FIELDS` (:26), mount policies (:35-37), `canonical`/`read_record` (:49-59), `refuse_posix_acl` (:74-98), `Directory` (:257-369), `pin_directory` (:372-409), `SafetyBinding` (:422-490), `verified_flag` (:493-501), `load_binding` (:504-523) | YES (`security/scope_guard.py:73`) |
| `core/safety.py` | Schemas (:30-49), `_snapshot` (:112-141), `_open_db` (:144-167), `_verify_open` (:170-182), `_sqlite_descriptor_identities` (:185-192), `verify_sqlite_descriptor` (:195-207), `_read_db` (:210-235), `_trip_database` (:238-276), `_trip_sidecars` (:279-292), `_trip_witness` (:295-316), `KillSwitch` (:319-536) | YES (`security/scope_guard.py:72`) |
| `core/bootstrap.py` | `Runtime.__init__` builds `KillSwitch(_defer_status=True)` (:214-218) and calls `binding_report()` (:228-231, :261-267). `preflight()` (:283-394) blocks on `not binding["verified"]` (:357-358). `main` prints `safety binding verified:` (:433) and `restart block:` (:434) | YES (`security/scope_guard.py:76`) |
| `security/protected_state_registry.py` | `safety_protected_paths` registers manifest, HALT, RESTART_BLOCK, INSTALLED, DB, witness and sidecars (:243-251) | YES (:84 of scope_guard) |
| `security/scope_guard.py` | `FORBIDDEN_RELATIVE` (:67-103). **`deploy/cp0708/*` is not listed** | YES |
| `deploy/cp0708/jarvis-safety-maintenance` | Draft root helper. `_load_installed_core` (:16-39), `manifest_bytes` (:48-53), `assert_flag` (:56-77), `inventory` (:84-104), `fold_backup` (:107-137), `_legacy_rows` (:140-159), `classify` (:162-201), `record_intent` (:204-215), `stage_armed_witness` (:218-243), `_transition` (:251-323), `main` = prepublication only (:326-335) | no (deploy/), but root-executed and safety-critical |
| `deploy/cp0708/jarvis-restart-block-check` | Loads the helper from `/usr/local/libexec` with `run_name="_cp0708_installed"` and returns `verified_flag(RESTART_BLOCK)` (:11-27) | no |
| `deploy/cp0708/jarvis-death-check` | Loads the helper the same way (:24-40). `consume_marker` needs `/var/lib/jarvis-interlock/last-invocation` (:71-109). `trip_database_as_daemon` forks and drops to the daemon uid/gid (:112-124), the pattern reused below. `assert_refusal` (:147-163) | no |
| `deploy/cp0708/10-cp0708-interlock.conf`, `jarvis-halt-alert@.service` | Draft unit drop-ins (ExecStartPre checks, exit 78). Not installed | no |
| `deploy/cp0708/README.md` | "Ceremony gates and current implementation" (:90-116) | no |
| `tests/_cp0708_service_worker.py` | `TestDirectory` emulation (:18-58), `test_pin` (:61-70), `emulate` (:73-79), `setup_enrollment` (:82-105), `enroll_disposable` (:108-137, calls the helper's P1, witness and ACTIVE primitives), `enroll_runtime` (:152-157), fresh-process `emulated-refusal` worker (:165-181) | test |
| `tests/test_cp0708_maintenance.py` | 14 tests. Key one: `test_maintenance_boundaries_keep_fresh_process_halted[P1]` (:230-284), which already proves the P1, witness and ACTIVE sequence in emulation | test |
| `tests/test_cp0708_interlock.py` | Mount, ACL and interlock tests, including Linux-only real `pin_directory`/ACL tests (:370-489) | test |
| Users of `enroll_runtime` (must keep working) | `tests/test_a4_recovery_integration.py:39,51`, `test_codex_cli_dispatcher.py:438,451`, `test_mission_runner.py:49,74`, `test_reconciliation_scheduler.py:213,222`, `test_route_entrypoint.py:71,84`, `tests/platform/_b6_test_binding.py:71-73` | test |
| `tests/platform/test_b6_test_binding_scope.py` | Checks that production code does not reference test emulation (:86-111) | test |
| `tests/test_deploy_runbook_sync.py` | Mirrors only `deploy/env`, `deploy/systemd` (:44-49). A new file in `deploy/cp0708/` is not affected | test |
| `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` | Stage 2 table (:83-99), HALT creation (:184-191), Stage 5b (:540-709) with the STOP box (:542-548), Stage 6 (:713-791) | doc |

### 0.2 On-host state that enrollment creates or reads (owner:group, mode)

| Path | Owner:group mode | Who writes | Code that enforces it |
|---|---|---|---|
| `/`, `/etc`, `/etc/jarvis`, `/srv`, `/srv/jarvis` | root, no g/o write, no ACL, not writable by a non-root checker | operator (Stage 2) | `safety_binding.py:385-395, 389` |
| `/etc/jarvis/HALT` | root:root 0644, nlink 1 | operator only. **The command never writes or removes it** | `verified_flag` :493-501, `check_file` :309-312 |
| `/etc/jarvis/safety-manifest.json` | root:root 0644, <=4096 B, canonical, 8 fields in order | command `prepare` | `load_binding` :504-523 |
| `/etc/jarvis/RESTART_BLOCK` | root:root 0644 | command (`assert_flag`) | `verified_flag`; `binding_report` :469-470 |
| `/etc/jarvis/INSTALLED` | root:root 0644, content = canonical INTENT | command (`record_intent`) | helper :204-215; `classify` :170-172 |
| `/srv/jarvis/safety` | root:store_gid **1770** | operator (Stage 2) | `pin_directory` :390-392 |
| `/srv/jarvis/safety/jarvis_safety.db` | **root**:store_gid 0660, nlink 1 | created empty by root, content by the jarvis-uid child | `db_inventory` :476 |
| `...db-wal`, `...db-shm` | daemon_uid:store_gid 0660 | SQLite in the jarvis-uid child | `db_inventory` :479-481; `_trip_sidecars` :284 |
| `...db-journal` | must not exist | - | `db_inventory` :487-488 |
| `...db.witness` | daemon_uid:store_gid 0640, <=256 B | jarvis-uid child (`stage_armed_witness`) | `read_witness` :461-463 |
| `/srv/jarvis/data/jarvis_safety.db` (legacy default) | must not exist on a P1 host | - | registered by `bootstrap.py:221-224` |
| `/var/lib/jarvis-interlock/last-invocation` | root:root 0600 in root 0700 | NOT this command (interlock install, deferred) | death-check :74-76 |

### 0.3 Manifest fields (`safety_binding.py:24-25`, validated at :509-520)

`protocol_version`=1 (int); `installation_id` = 32 lowercase hex; `db` absolute canonical, parent not
`/etc/jarvis`, not under it, not `/`; `witness` = `db + ".witness"`; `halt` = `/etc/jarvis/HALT`;
`daemon_uid` int > 0; `store_gid` int > 0; `mount_policy` exactly `same-as-root` or
`same-as-root-or-identity-self-bind`. `manifest_bytes` always emits the latter (`helper:48-53`).

### 0.4 What "safety binding verified: True" actually requires

`KillSwitch.binding_report()` (`safety.py:463-476`) returns `verified: True` only if all of these hold:
`_current_binding()` reloads the manifest and it equals the construction-time binding (:347-354);
`require_daemon()` passes, meaning resuid == resgid == manifest values and CapEff, CapPrm and CapAmb are 0
(`safety_binding.py:441-455`); the store pins (:437-439); and the anchor pins (:469). **It does not read the
DB or the witness.** Even so, the Runtime constructor (`bootstrap.py:261-267`) and `preflight()` (:285-286)
call `status()`, which needs DB `ACTIVE`, switch `ARMED`, witness `ARMED` and equal epochs, or it adds
`FAIL_CLOSED` sources (`safety.py:375-391`). A real `trip()` needs phase `ACTIVE` (`safety.py:251-252`).
So the command must finish at **epoch 1, ACTIVE/ARMED, witness ARMED, with HALT still present**, so that
HALT is the only halt source. This is the "halted only by HALT" state that the existing reference steps
already target (runbook :677-680).

### 0.5 Existing refusals the command must keep (none may be weakened)

R1 the anchor and every ancestor are root-owned, not g/o-writable, ACL-free, and on the `/` mount (`safety_binding.py:385-395`).
R2 the store is exactly root:gid 1770 (:390-392).
R3 every flag is root:root 0644 nlink 1 (:493-501).
R4 the manifest is canonical, has the exact fields, and passes the layout rules (:504-523).
R5 the daemon identity is exact and has no capabilities (:441-455).
R6 the DB is root:gid 0660 and the sidecars uid:gid 0660; no `-journal`; no `-shm` without `-wal` (:475-490).
R7 the witness is uid:gid 0640, canonical, carries this installation's ID, and has epoch 1..MAX (:461-473).
R8 the schema is exact, `user_version`=1, single rows (`safety.py:112-141`).
R9 SQLite opens are identity-verified with descriptor corroboration (`safety.py:170-207`).
R10 P1 runs only on an empty `sqlite_master` and only at epoch 1 (helper :257-258, :264-266).
R11 witness staging needs DB `(epoch, PENDING, TRIPPED)` plus HALT plus RESTART_BLOCK (helper :218-226).
R12 ACTIVE needs a staged ARMED witness at the same epoch (helper :299-309).
R13 `classify` returns N only when custody is confirmed, there is no prior install, INSTALLED is absent and the inventory is empty. Otherwise it returns X (helper :162-177).
R14 `record_intent` writes INSTALLED only after the acknowledgement returns `True`, and refuses a different existing INTENT (helper :204-215).
R15 the helper imports `core` only from a root-owned, non-g/o-writable `/srv/jarvis/app` (helper :16-39).
R16 preflight blocks on `running_as_root` (`bootstrap.py:365-369`), so the daemon-side check must run as jarvis.
R17 HALT is checked independently of the manifest (`safety.py:392-401`).

### 0.6 Facts that shape the design

- F1. **Sidecar ownership forces a jarvis-uid writer.** R6 requires `-wal`/`-shm` to be daemon-owned. If root
  opens the DB, the sidecars come out root-owned, and every later read is refused. The runbook already
  says this (:635-638). The existing reference therefore runs P1 *as jarvis* (`sudo -u jarvis`, runbook
  :643). That is a daemon-identity enrollment path, which this design must replace. The fix: **root forks a child that drops to
  exactly the manifest uid/gid**, the reviewed pattern of `jarvis-death-check:112-124`. The child then
  proves its identity with `current.require_daemon()`. **UNVERIFIED**: from memory, SQLite's unix VFS
  chowns new sidecars to the DB owner when euid==0. The DB owner is root, so that would not help either.
- F2. `_open_db(write=True)` cannot be used for P1. It refuses unless the file is already in WAL mode
  (`safety.py:158-159`), and it runs its own `BEGIN IMMEDIATE` (:163), which clashes with
  `_transition`'s `BEGIN IMMEDIATE` (helper :260). The command needs a small composition of the
  kernel's own verification primitives (see 3.2) instead.
- F3. There is no off-host acknowledgement adapter. `record_intent` takes a caller-supplied
  `acknowledge` callable (helper :210).
- F4. `deploy/cp0708/*` is not in ScopeGuard's `FORBIDDEN_RELATIVE` (`scope_guard.py:67-103`). Its
  protection rests on Stage 2/3 root ownership of `/srv/jarvis/app` (runbook :86).
- F5. The emulation (`TestDirectory.check_file`, `_cp0708_service_worker.py:37-40`) ignores
  owner and mode. On Windows, owner/mode refusals can only be tested on real Linux and on the VM.
- F6. Existing documented residual: the daemon can write the DB (0660) and the witness (0640), so a
  compromised daemon can roll back both stores together. The README says this is outside what the
  static manifest can detect (README :127-130). The command neither adds to nor removes from this
  residual.

---

## 1. Scope

### 1.1 In this build

- **P1 first-time enrollment** of a brand-new store on a host with no earlier JARVIS safety state. Result:
  manifest published, RESTART_BLOCK asserted, INSTALLED (INTENT) recorded, DB `(1, ACTIVE, ARMED)`,
  witness `(1, ARMED)`, HALT untouched and still asserted.
- **The B0-B3 pieces a fresh host needs**, done in-command where the code can do them honestly:
  - **B0 writer inventory (fresh-host form)**: no process whose real, effective or saved UID equals
    `daemon_uid`, and no process whose GID or supplementary groups include `store_gid` (scanned from
    `/proc/*/status`); no account other than the daemon whose primary GID is `store_gid`, and no
    supplementary members of that group (`pwd`/`grp`); the named units
    (`jarvis-platform.service`, legacy `jarvis.service`, `jarvis-reconciliation-sweep.service`,
    `jarvis-reconciliation-sweep.timer`) are `ActiveState=inactive` and `UnitFileState` is one of
    `""`/`disabled`/`masked`/not-found (`systemctl show`, read-only). Any match: refuse. **The command
    never stops or disables anything.** It only refuses.
  - **B1 restart route**: RESTART_BLOCK asserted before the manifest. On a fresh host no unit
    is installed yet, so the block has no service effect until the interlock is installed. Preflight
    already labels this "service enforcement unverified" (`bootstrap.py:434`).
  - **B2 protected HALT**: verified present (R3, R17) before any write. **Not created by the command**
    (Stage 2 creates it). Absent or unverifiable means refuse.
  - **B3 manifest publication**: atomic publish, read-back, and SHA-256 printed for off-host archive.
  - **INTENT record**: `record_intent(current, "P1", host_key, utc, acknowledge)` with an
    **operator-attested acknowledgement**. The operator must type back the SHA-256 of the exact
    canonical INTENT after archiving it off the host (see 2.4). The INSTALLED tombstone follows.
  - **Custody record**: the command takes `--custody-sha256` (the SHA-256 of the HP custody sheet/ceremony
    log, filled from `W-hp-docs-cp0708-r2/01-HP-CEREMONY-LOG-TEMPLATE.md`) and `--no-prior-install`.
    Only with both does it pass `custody_confirmed=True, prior_install=False` to `classify` (R13). It
    records the hash in its evidence output. It **cannot verify custody**; it binds the attestation.
- A read-only `verify` subcommand (root, which forks a jarvis-uid reader).
- The runbook Stage 5b rewrite (section 6) and a README paragraph update.

### 1.2 Deferred (not in this build), with reasons

| Deferred | Reason |
|---|---|
| M1 legacy migration (class L0), V1 classification of an existing store, backup/fold/restore | Touches existing state. HP-1/2 need offline backup, off-host hashes and a separate HP decision (ceremony template, "Offline backup"). The command refuses on any existing state instead. |
| C1 clear / re-enrollment at epoch n+1 | Needs a confirmed trip cause and an HP decision per clear. Out of the Stage 5b need. |
| P4/C4 release (HALT removal, `RELEASED` record, RESTART_BLOCK removal) | README :111-115: HP-only and a distinct decision. Owner Decision 47 forbids removing HALT. |
| Cryptographic off-host acknowledgement adapter (signed receipt) | No reviewed transport or trust root exists (CP-11 draft is "proposal only"). This build uses operator attestation and labels it so. |
| Continuous-custody corroboration (OS install through B0) | Not machine-checkable on the host. Recorded by hash only. |
| Systemd stop/disable adapter for running units | Refusing is safer and enough for a fresh host. |
| Interlock install (`/usr/local/libexec/*`, `/var/lib/jarvis-interlock`, alert transport, marker dir 1770) | Separate approval (README :3-5); its marker-dir ownership conflicts with runbook Stage 2 (B6-RUNBOOK record, item 3.2). |
| F-093/F-094 (ScopeGuard advisory under the B6 layout) | Owner Decision 21: belongs to the NTI/account-split work. Stage 6 "go" stays unreachable after enrollment. |
| Adding `deploy/cp0708/*` to ScopeGuard `FORBIDDEN_RELATIVE` | Protected-file change; separate owner decision (see 7.3). |

---

## 2. Command shape

### 2.1 Location and invocation

New root-only executable **`deploy/cp0708/jarvis-safety-enroll`** (no `.py` suffix, shebang
`#!/usr/bin/python3 -I`, LF line endings, mode 0755 in the root-owned app tree).

It loads the reviewed helper as a library, the same way `jarvis-death-check:24-40` does:
`runpy.run_path(<sibling jarvis-safety-maintenance>, run_name="_cp0708_installed")`. Before loading, it runs the same
ancestor/file protection check as death-check :28-33, applied to `Path(__file__)` **and** to the sibling
helper. This keeps the reviewed helper byte-identical (SHA-256 `90A47BE6...`), and the
restart-block-check and death-check, which load it, are unaffected. `-I` implies `-P` on 3.11+, so the script
directory is not put on `sys.path`.

```
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare \
     --daemon-user jarvis [--db /srv/jarvis/safety/jarvis_safety.db]

sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll commit \
     --daemon-user jarvis --manifest-sha256 <64hex> --intent-utc <UTC from prepare> \
     --intent-sha256 <64hex> --custody-sha256 <64hex> --no-prior-install \
     --authorization <free text, e.g. "Decision 47 + HP OK 2026-12-xx">

sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll verify --daemon-user jarvis
```

No other subcommands. No environment variables are read (`-I` ignores `PYTHON*`, and the command reads no
`JARVIS_*`). `--db` defaults to the runbook path, and any value must pass `binding._absolute`
(`safety_binding.py:412-419`) and the R4 layout rules before anything is written.

### 2.2 Who runs it

Root only: `os.getuid() == os.geteuid() == 0` and `os.getgid() == os.getegid() == 0`. A setuid or `sudo -g`
style invocation is refused. No sudoers rule, polkit rule, systemd unit, or daemon code path invokes it
(test T14 enforces this for code; sudoers/polkit absence is Stage 2's manual gate, runbook :153-157).
The jarvis-uid work happens only in children forked by this root process. They cannot be reached any other way,
and they refuse unless `require_daemon()` passes after the privilege drop.

### 2.3 Exit codes

| Code | Meaning | Guarantee |
|---|---|---|
| 0 | `PREPARED`, `ENROLLED`, `ALREADY ENROLLED (verified)` or `VERIFIED` | - |
| 1 | `REFUSED: <reason>` | **Nothing was written by this invocation** (all checks run before the first write) |
| 2 | usage error | nothing written |
| 3 | `INTERRUPTED at <step>; state <Sx>` | partial state from the list in 2.6; HALT intact; re-running the same subcommand with the same arguments resumes |
| 4 | `STOP: unrecognized state` | state not in the table; HALT intact; needs an HP recovery decision (not this command) |

### 2.4 `prepare`: steps in order

Checks first (any failure leads to exit 1, nothing written):

1. Root identity (2.2). Take an exclusive `fcntl.flock(LOCK_EX|LOCK_NB)` on a pinned `/etc/jarvis`
   directory descriptor for the whole run (concurrent operator runs mean refuse). No new lock file.
2. Load the helper (protection check on the script, the helper, and the `/srv/jarvis/app` ancestors). The helper then runs
   `_load_installed_core` (R15). Add `binding.refuse_posix_acl` on the descriptors of `/srv/jarvis/app`,
   `app/core`, `app/deploy`, `app/deploy/cp0708`, the two `core/*.py` files, the helper and the script (new in
   the enroll file; the helper's own load path is unchanged).
3. Resolve `--daemon-user` with `pwd.getpwnam`: uid > 0, gid > 0; `grp.getgrgid(gid).gr_mem == []`; no
   other passwd entry with primary gid == gid.
4. Linux only (`sys.platform == "linux"`, implied by `pin_directory` :374-375).
5. Pin `/etc/jarvis` (`binding.pin_directory(binding.ANCHOR)`, R1). HALT: `binding.verified_flag(dir, "HALT")`
   must be True. Absent or raising means refuse `HALT absent or unverifiable`.
6. Absence checks, via `directory.stat` (no-follow, :270-271), and any entry type counts as present:
   `safety-manifest.json`, `INSTALLED`, any `.safety-manifest.json.*.tmp`. Pin the store
   (`pin_directory(db.parent, writable_group=gid, mount_policy=SELF_BIND)`, R1/R2) and require it to
   contain **no entries at all** (`os.listdir` on the pinned fd). Also require absence of
   `/srv/jarvis/data/jarvis_safety.db` and its `-wal/-shm/-journal/.witness` (legacy or prior-install
   evidence, which is the M1 case and deferred).
7. RESTART_BLOCK: if absent, OK. If present, it must be a verified flag whose bytes equal exactly
   `canonical({"event":"RESTART_BLOCK","reason":"B6-P1-enrollment","host_key":<machine-id>})`.
   That content is deterministic per host, so only an interrupted `prepare` on this host produces it.
   Any other content means refuse `foreign RESTART_BLOCK: prior ceremony evidence`.
8. B0 writer inventory (1.1). Any finding means refuse, and the offending PIDs/units are listed.
9. `host_key` = `/etc/machine-id`, which must match `[0-9a-f]{32}`. `utc` = now, ISO-8601 Z, seconds precision.

Writes:

10. `helper.assert_flag("RESTART_BLOCK", <deterministic fields>)` (helper :56-77: O_EXCL create or
    durable reassert, then read-back).
11. `raw = helper.manifest_bytes(db, uid, gid)` (fresh random ID, SELF_BIND). Print to stdout, **before**
    publishing: the manifest bytes, `manifest_sha256`, `installation_id`, `host_key`, `utc`, and the exact
    canonical INTENT `{"event":"INTENT","operation":"P1","installation_id":...,"host_key":...,"utc":...,"manifest_sha256":...}`
    with `intent_sha256`. The key order is the dict order used at helper :208-209.
12. Publish the manifest with `Directory.publish("safety-manifest.json", raw, uid=0, gid=0, mode=0o644,
    before_replace=<stat proves target still absent>)` (`safety_binding.py:350-369`: temp, fsync,
    verify, replace, dir fsync, read-back).
13. `binding.load_binding()` must succeed and equal the intended values (db, uid, gid, SELF_BIND), and
    `digest == manifest_sha256`.
14. Print `PREPARED`. Instruct the operator: archive the printed block off the host; obtain the
    off-host acknowledgement (HP/custodian); then run `commit` with the printed hashes. Exit 0.

### 2.5 `commit`: steps in order

Checks (exit 1, nothing written), in this order:

1. Steps 1-4 and 8 of `prepare`, plus HALT verified (step 5).
2. Manifest present; `load_binding()` OK; `current.digest == --manifest-sha256`; manifest uid/gid equal the
   `--daemon-user` account; `mount_policy == SELF_BIND`; `current.db` equals `--db`.
3. RESTART_BLOCK present with exactly the deterministic bytes (step 7 of prepare).
4. Rebuild the INTENT from (`installation_id`, `/etc/machine-id`, `--intent-utc`, digest). Require
   `sha256(canonical(entry)) == --intent-sha256` (the operator's acknowledgement attestation).
5. `--custody-sha256` (64 hex) and `--no-prior-install` both present. `--authorization` is non-empty and at most 200 ASCII chars.
6. Legacy data-dir DB absent (prepare step 6).
7. **State detection** (2.6) decides between a fresh commit and a resume. For a fresh commit (state S0):
   `classify(current, helper.inventory(current), custody_confirmed=True, prior_install=False)` must
   return `("N", None)` (R13).

Writes (each step is only entered from the state it expects):

8. **INTENT + tombstone**: `helper.record_intent(current, "P1", host_key, utc, acknowledge=lambda e:
   hashlib.sha256(binding.canonical(e)).hexdigest() == intent_sha256)` (R14). Leads to S1.
9. **Empty DB (root)**: in the pinned store, `fd = directory.open(db.name, O_WRONLY|O_CREAT|O_EXCL, 0o600)`;
   `Directory.set_policy(fd, 0, gid, 0o660)`; `os.fsync(fd)`; `directory.sync()`; then
   `directory.regular(db.name, uid=0, gid=gid, mode=0o660)` and size 0. Same pattern as `assert_flag`.
   Leads to S2.
10. **P1 (child as daemon)**: `_as_daemon(current, _child_p1)`. The child: `require_daemon()`; pin the store;
    `conn = _connect_verified(current, directory)` (3.2); `PRAGMA journal_mode=WAL` must return `wal`;
    `helper._transition(conn, current, "P1", epoch=1)` must return `(1,"PENDING","TRIPPED")`; then
    `safety._trip_sidecars(...)` and `safety._verify_open(...)` with the connection still open (sidecar
    owner/mode, no journal); close; `safety._read_db(current) == (1,"PENDING","TRIPPED")`. Leads to S3.
11. **Witness (child as daemon)**: `helper.stage_armed_witness(current, 1)` (R11), then
    `current.read_witness(dir)` gives `epoch 1, ARMED`. Leads to S4.
12. **ACTIVE (child as daemon)**: `_connect_verified`, then `helper._transition(conn, current, "ACTIVE", epoch=1)`
    must return `(1,"ACTIVE","ARMED")` (R12); sidecar verify; close; `_read_db` gives `(1,"ACTIVE","ARMED")`. Leads to S5.
13. **Independent verify (a separate, freshly forked daemon child, so there is no shared latch)**:
    `ks = safety.KillSwitch(_defer_status=True)`; `ks.status().sources == [HaltSource.HALT_FILE]`;
    `ks.binding_report()` gives `verified True, restart_block "PRESENT"`; `ks.enforcement_report()["os_enforced"]
    is True`. The child returns these as canonical JSON over a pipe.
14. **Root final inventory**: store listing is exactly `{db, witness}` plus optional `{-wal,-shm}` (no
    temp files); `helper.inventory(current)` hashes; the HALT identity, mode and SHA-256 are unchanged from
    check 1; INSTALLED bytes == canonical INTENT.
15. Print one canonical JSON evidence record (all inputs, hashes, B0 inventory, step UTC times, Python
    and `sqlite3.sqlite_version`, SHA-256 of the script, the helper, `core/safety.py` and `core/safety_binding.py`, the
    child results) and the final line
    `ENROLLED installation_id=<id> epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT`.
    Exit 0. **There is no on-host log file.** The evidence's authority is its off-host copy, and no
    new protected state is added.

### 2.6 States, crash behaviour and idempotency

The command's child runner `_as_daemon(current, fn)` works like this: `os.fork()`. In the child: `os.setgroups([gid])`,
`os.setresgid(gid,gid,gid)`, `os.setresuid(uid,uid,uid)`, `os.chdir("/")`, `current.require_daemon()`, run
`fn`, write canonical JSON to the pipe, `os._exit(0)`. Any exception means write `{"error": type, "stage": s}` and
`os._exit(1)`. The parent reads the pipe and `waitpid`s; a non-zero exit, a signal, or bad JSON maps to exit 3 or 4
per the table. After the setuid, Linux clears the capability sets, and `require_daemon` checks this
(`safety_binding.py:446-455`).

`commit` decides the state at check 7 from real on-disk state only, never from a log. The
common preconditions are HALT verified, the manifest digest matching, and the deterministic RESTART_BLOCK. The state reads run in a
jarvis-uid child, through `_read_db` and `read_witness`, because a root SQLite open would create root-owned sidecars.

| State | Detection | Next step | Crash point that leaves it |
|---|---|---|---|
| S0 | INSTALLED absent, store empty | step 7 classify, then 8 | prepare done; or crash inside step 8 before `assert_flag` creates INSTALLED |
| S1 | INSTALLED == canonical INTENT, store empty | 9 | crash after step 8 |
| S2 | S1 + DB only, root:gid 0660, `sqlite_master` empty and `user_version` 0 (read in the child, `mode=ro`), no witness | 10 | crash after 9; or crash inside 10 before COMMIT (P1 is one transaction, R10) |
| S3 | DB `(1,PENDING,TRIPPED)`, witness absent | 11 | crash after the P1 commit |
| S4 | DB `(1,PENDING,TRIPPED)`, witness `(1,ARMED)` | 12 | crash after the witness replace |
| S5 | DB `(1,ACTIVE,ARMED)`, witness `(1,ARMED)` | 13-15 only, then print `ALREADY ENROLLED (verified)` if S5 held at entry | crash after ACTIVE, or a re-run after success |
| any other | e.g. INSTALLED with other content; witness TRIPPED; epoch != 1; ACTIVE with witness absent; `-journal`; `-wal` without `-shm`; a store entry not named in the table (including `.jarvis_safety.db.witness.*.tmp` left by a killed publish); DB owner/mode wrong; manifest uid/gid differing from the account | **exit 4 STOP**. The command does not delete, rename or repair anything | killed publish, external tampering, a trip after enrollment, a prior install |

Every state S0 through S4 keeps the daemon halted on several independent grounds: HALT present, plus
PENDING, TRIPPED or missing witness. `test_maintenance_boundaries_keep_fresh_process_halted[P1]`
(`tests/test_cp0708_maintenance.py:230-284`) already proves this for each boundary.

`prepare` states: P0 = nothing present. Pa = deterministic RESTART_BLOCK only (crash after step 10),
and re-running `prepare` continues. Pb = manifest present (crash after the step 12 replace), and re-running `prepare`
**refuses** (exit 1: "manifest exists; run commit with the printed manifest_sha256 or escalate"). The
operator has the hashes because step 11 printed them before publication. If the printout was lost, there is
no way forward in this command (exit 1, then an HP decision). A killed publish can leave a hidden temp file in
`/etc/jarvis`; re-running `prepare` refuses, and its removal is a logged manual operator step (runbook text,
section 6).

---

## 3. Exact files

### 3.1 Protected kernel files (`core/`, `security/`, `infrastructure/`)

**None modified.** The design uses only existing kernel functions. Private names used (an existing
precedent: the helper already calls `safety._snapshot` and `safety._read_db`, helper :189, :220, :286):
`safety._verify_open`, `safety._sqlite_descriptor_identities`, `safety._trip_sidecars`, `safety._read_db`,
`safety._snapshot`. Test T19 pins their signatures so that a kernel change breaks the build loudly.
An optional protected change is 7.3 (owner decision); it is not part of this build.

### 3.2 Files to create or modify

| File | Action | Content |
|---|---|---|
| `deploy/cp0708/jarvis-safety-enroll` | **CREATE** (root-executed; review as safety-critical) | `main(argv)` with `argparse` (exit 2 on usage); `_require_root()`; `_load_helper()` (death-check :24-34 pattern plus a check of its own path); `_require_app_acl_free()`; `_account(name)`; `_writer_inventory(proc_root="/proc", systemctl="/usr/bin/systemctl")`; `_machine_id()`; `_restart_block_fields(host_key)`; `_intent(current, host_key, utc)`; `_detect_state(current)`; `_create_empty_db(current)`; `_connect_verified(current, directory)`; `_as_daemon(current, fn)`; `_child_p1`, `_child_witness`, `_child_active`, `_child_verify`, `_child_state`; `cmd_prepare`, `cmd_commit`, `cmd_verify`. No crypto, hash-chain, flag, publish, transition or classification code of its own: all of that comes from the helper or the kernel. |
| `deploy/cp0708/jarvis-safety-maintenance` | **unchanged** | - |
| `deploy/cp0708/README.md` | MODIFY "Ceremony gates" (:104-116) | "The enroll CLI `jarvis-safety-enroll` implements P1 on a fresh host (prepare, commit, verify) with operator-attested INTENT, custody hash binding and fresh-host writer inventory; M1, C1, release, backup/restore and the off-host signed adapter remain unimplemented." Plus an exact-bytes note for the new file. |
| `tests/test_cp0708_enroll.py` | **CREATE** | Tests T1-T22 (section 4). Reuses `tests/_cp0708_service_worker.py` (`emulate`, `setup_enrollment(create=False)`, the fresh-process worker). |
| `tests/_cp0708_service_worker.py` | unchanged (preferred). If an emulated `_as_daemon` seam is needed, inject it via monkeypatch in the new test file | - |
| `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` | MODIFY Stage 5b (:540-709) per section 6; Stage 6 :742-746 sentence | doc |
| `deploy/cp0708/README.md` header | keep "DRAFT - not installed" (:3-5) for the interlock files | - |

`_connect_verified(current, directory)` (the only new SQLite-open code, built from kernel primitives
in the same order as `safety._open_db` :145-163, minus the WAL requirement and `BEGIN`):

```
info, sidecars = current.db_inventory(directory)            # R6
before = safety._sqlite_descriptor_identities()
conn = sqlite3.connect(f"{current.db.as_uri()}?mode=rw", uri=True, timeout=2, isolation_level=None)
try:
    safety._verify_open(current, directory, info, sidecars, before)   # R9
    conn.execute("PRAGMA trusted_schema=OFF")
    if conn.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",): raise BindingError
    return conn, info, before
except BaseException: conn.close(); raise
```

After `_transition` returns, and before `conn.close()`:
`sc = safety._trip_sidecars(current, directory, sidecars)`; `safety._verify_open(current, directory, info, sc, before)`.
**UNVERIFIED**: that `-wal` and `-shm` both exist while the connection is open after the WAL switch and the
transaction (`_trip_sidecars` stats both, :281-284). If not, the post-close `_read_db` plus the root inventory are
the authoritative checks, and the builder must record which behaviour the VM shows.

---

## 4. Tests

### 4.1 Hermetic unit tests (`tests/test_cp0708_enroll.py`; Windows and Linux)

The emulation is `emulate()`/`setup_enrollment(..., create=False)` from `tests/_cp0708_service_worker.py:73-105`.
Seams are injected with monkeypatch: `_require_root` (fake uid tuple), `_account`, `_writer_inventory` (fake `/proc` tree under `tmp_path`
and a fake systemctl), `_machine_id`, and `_as_daemon` (run `fn` in-process; real fork in T15/T16).
"Nothing written" means: the names, sizes, mtimes and SHA-256 of every file under the anchor, the store and
the data dir are identical before and after.

| # | Test name | Expected |
|---|---|---|
| T1 | `test_refuses_non_root` (euid 1000) | exit 1, `REFUSED: must run as root`, nothing written |
| T2 | `test_refuses_euid_root_with_real_uid_nonzero` | exit 1, nothing written |
| T3 | `test_prepare_refuses_existing_state[manifest,INSTALLED,db,wal,shm,journal,witness,store_other_entry,manifest_tmp,legacy_data_db]` | exit 1, the reason names the path, nothing written |
| T4 | `test_prepare_and_commit_refuse_without_halt` | exit 1 `HALT absent or unverifiable`, nothing written; HALT is never created |
| T5 | `test_prepare_restart_block_foreign_vs_own` | foreign bytes: exit 1. Own deterministic bytes plus nothing else: continues to PREPARED |
| T6 | `test_prepare_publishes_canonical_manifest_and_prints_hashes` | exit 0; `load_binding()` OK; policy SELF_BIND; printed `manifest_sha256` == file SHA-256; printed `intent_sha256` == sha256(canonical(INTENT)); RESTART_BLOCK present; DB, witness and INSTALLED absent |
| T7 | `test_prepare_second_run_refuses` | exit 1 `manifest exists`, nothing written |
| T8 | `test_commit_refuses_bad_attestations[manifest_sha,intent_sha,intent_utc,no_custody,no_prior_flag,empty_authorization]` | exit 1; **INSTALLED absent**; no DB |
| T9 | `test_commit_refuses_writers[uid_process,saved_uid_process,group_process,group_member,second_primary_gid_account,unit_active,unit_enabled]` | exit 1; findings listed; nothing written |
| T10 | `test_commit_happy_path_enrolls_and_keeps_halt` | exit 0; final line starts `ENROLLED`; `_read_db == (1,"ACTIVE","ARMED")`; witness `{1,id,1,ARMED}`; INSTALLED == canonical INTENT; HALT bytes and identity unchanged; RESTART_BLOCK present; the fresh-process worker (`_cp0708_service_worker.py emulated-refusal`) returns **78** with sources exactly `{halt_file}` (minus the latch); after a synthetic `halt.unlink()` *in the test only*, the worker returns **0** (proves the enrollment is real) |
| T11 | `test_commit_crash_then_resume[after_intent,after_db_create,inside_p1_before_commit,after_p1,witness_before_replace,after_witness,after_active,before_verify]` | the injected exception gives exit 3 naming the step; HALT present; the fresh worker returns 78; re-running `commit` with the same arguments gives exit 0 and a final state equal to T10's |
| T12 | `test_commit_witness_temp_leftover_stops` | killed publish (temp file left) gives exit 4; nothing deleted |
| T13 | `test_commit_unrecognized_states_stop[intent_differs,witness_tripped,epoch2,active_without_witness,journal,wal_without_shm,foreign_entry,manifest_uid_mismatch,manifest_same_as_root]` | exit 4 (`manifest_*` cases: exit 1); no file changed |
| T14 | `test_no_production_code_references_enroll` | grep over `core/ security/ infrastructure/ capabilities/` and every platform/daemon package for `jarvis-safety-enroll`, `jarvis-safety-maintenance`, `_as_daemon`: no hits (modelled on `tests/platform/test_b6_test_binding_scope.py:86-111`) |
| T15 | `test_never_writes_or_removes_halt` | spy on `Directory.publish/unlink/replace` and `assert_flag`: names written are only `RESTART_BLOCK`, `safety-manifest.json`, `INSTALLED`, `jarvis_safety.db` (+ the witness via the helper); no unlink or replace of HALT, RESTART_BLOCK or INSTALLED in any test path. An AST check of the enroll file finds no string literal `"HALT"` passed to a write/unlink call |
| T16 | `test_real_as_daemon_refuses_without_privilege` (`skipif sys.platform != "linux" or os.geteuid() == 0`) | real fork; `setresuid` raises; parent gets exit 3 for the step; root-side state unchanged after the failed step |
| T17 | `test_real_as_daemon_child_identity` (`skipif` not Linux or not root: VM/CI-root only) | the child reports resuid == resgid == manifest values, capabilities 0, `require_daemon()` OK |
| T18 | `test_usage_errors_exit_2[no_subcommand,unknown,extra_arg,bad_hex,missing_required]` | exit 2, nothing written |
| T19 | `test_kernel_private_api_pinned` | `inspect.signature` of `safety._verify_open (current, directory, previous, sidecars, descriptors_before)`, `_trip_sidecars (current, directory, previous)`, `_sqlite_descriptor_identities ()`, `_read_db (current)`, and helper `_transition (conn, current, operation, *, expected=None, epoch=1)` match exactly |
| T20 | `test_helper_unchanged_and_prepublication_compatible` | SHA-256 of `deploy/cp0708/jarvis-safety-maintenance` equals the recorded `90A47BE6...FF479B42` (LF-normalized as stored in git); its `main()` still prints only prepublication |
| T21 | `test_verify_is_read_only_and_reports` | on an enrolled store: exit 0 `VERIFIED`, nothing written. On S3: exit 4 `NOT ENROLLED (state S3)`, nothing written |
| T22 | `test_lock_refuses_concurrent_run` | a second invocation while the anchor flock is held gives exit 1, nothing written |

Also, unchanged and still required to pass: all of `tests/test_cp0708_maintenance.py`,
`tests/test_cp0708_interlock.py`, `tests/platform/test_b6_test_binding_scope.py`, every `enroll_runtime`
user listed in 0.1, and the full default suite (`python -m pytest -q` from `01-CORE-ENGINE/`). The only
failures allowed are those already failing on the base commit. The base baseline is **UNVERIFIED** in this pass; the builder must record
the before and after counts on the same machine.

### 4.2 VM proof (disposable linked clone of `jarvis-cleanbase`, never `jarvis-gateb2`, never cleanbase itself)

Known facts from earlier runs (`followups/proto-2026-12-09/NTI-RUN3-1210.md:12,41`, `LINUX-F102-S1-1210.md:17-22`):
snapshot `clean-base`, Ubuntu 24.04.5, Python 3.12.3, sqlite 3.45.1, key `D:\jarvis-vm\access\id_ed25519`,
user `jarvisadmin`, and an inherited 2222 NAT rule that must be replaced. **UNVERIFIED**: passwordless sudo for
`jarvisadmin` (NTI runs installed units, so it is probably present), and whether `python3-venv` is installed (the proof uses
`/usr/bin/python3`, so no installs are needed).

Host side (PowerShell; write guest scripts as LF, no BOM, and never pipe strings into ssh, per the standing lesson):

1. `VBoxManage showvminfo jarvis-cleanbase --machinereadable > pre-cleanbase.txt` and the same for `jarvis-gateb2`;
   confirm both are powered off; pick a free port (e.g. 2251, `Get-NetTCPConnection`).
2. `VBoxManage clonevm jarvis-cleanbase --snapshot clean-base --options link --name jarvis-b6enroll-<yymmdd> --register`;
   remove the inherited 2222 rule (name per `showvminfo`); `--natpf1 "b6,tcp,127.0.0.1,2251,,22"`; `startvm --type headless`.
3. `git archive` the build commit's `01-CORE-ENGINE/` into a tar; record its SHA-256; scp it to the guest; verify the hash in the guest.

Guest side (each block `set -euo pipefail`; capture stdout, stderr and the exit code of every command):

4. Runbook Stage 2 blocks verbatim (account, `/etc/jarvis` 0755, `/srv/jarvis/{data,backups}`, store
   `root:jarvis 1770`, HALT root:root 0644 empty, same-mount and ACL checks). Stage 3: extract to
   `/srv/jarvis/app`, `chown -R root:root`, `chmod -R go-w`, workspace `jarvis:jarvis 0750`. Stage 5
   env file. Record `sha256sum /etc/jarvis/HALT` and `stat` as **H0**.
5. Pre-enrollment preflight as jarvis (Stage 6 command, with `/usr/bin/python3` in place of the venv): exit 1,
   `safety binding verified: False`.
6. Negative: `sudo -u jarvis /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare --daemon-user jarvis`
   gives exit 1 `REFUSED: must run as root`; `ls -la /etc/jarvis /srv/jarvis/safety` is unchanged.
7. Negative: `sudo mv /etc/jarvis/HALT /root/HALT.held`, then `prepare` gives exit 1 `HALT absent`; restore with
   `sudo mv`, and confirm stat and SHA-256 == H0. (This briefly makes HALT absent on a disposable VM with no daemon
   installed. It tests the refusal; **if the owner prefers, skip it and rely on T4**. See 7.4.)
8. Negative: `sudo -u jarvis sleep 300 &` then `prepare` gives exit 1 listing the PID; kill it.
9. `sudo ... prepare --daemon-user jarvis | tee prepare.out`: exit 0, `PREPARED`. Copy `prepare.out` off the
   guest (the off-host archive for the proof). Check `sha256sum /etc/jarvis/safety-manifest.json` == printed.
10. Negative: `commit` with a wrong `--intent-sha256` gives exit 1; `test ! -e /etc/jarvis/INSTALLED`.
11. `sudo ... commit ... | tee commit.out`: exit 0; last line starts `ENROLLED installation_id=`.
12. Root listing of the store: exactly `jarvis_safety.db root:jarvis 660 1`, `jarvis_safety.db.witness jarvis:jarvis 640 1`,
    optional `-wal/-shm jarvis:jarvis 660 1`, nothing else. Run Stage 5b Step 5's subversion block
    (runbook :687-704): `PASS: jarvis cannot remove or rewrite the B6 safety state`.
13. Idempotency: re-run the same `commit`: exit 0 `ALREADY ENROLLED (verified)`; SHA-256 of manifest, INSTALLED,
    RESTART_BLOCK, DB and witness unchanged (sidecars may come and go). Re-run `prepare`: exit 1.
14. **Preflight as jarvis** (Stage 6 command): exit **1**, with lines
    `halted:   True`, `safety binding verified: True`, `restart block: PRESENT (service enforcement unverified)`,
    `[ok] kill_switch_os_enforced = True`. BLOCKERS contains
    `kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT`. **No** blocker
    contains `safety binding`, `safety DB`, `safety witness` or `pending`. Every other blocker is in an
    allowlist recorded before the run: `scope guard is advisory: ...` (F-093, Decision 21), and any
    `executable configuration:` line from Stage 5's unset binaries.
15. HALT still asserted: stat `root:root 644 1 regular empty file` and SHA-256 == H0.
16. Fresh status as jarvis: `KillSwitch(_defer_status=True).status().sources == [HaltSource.HALT_FILE]`.
17. Function proof (last, because it consumes the enrollment): as jarvis, `KillSwitch().trip("vm proof")` gives
    `code == "TRIPPED"` (both sinks CONFIRMED). The sources then include `database`, `witness` and `halt_file`.
    `enroll verify` gives exit 4 (state not S5); `commit` re-run gives exit 4 (C1 deferred).
18. Optional: run `python3 -m pytest -q tests/test_cp0708_enroll.py tests/test_cp0708_maintenance.py
    tests/test_cp0708_interlock.py` as an unprivileged user, and T17 as root on the clone.
19. Tar all outputs and copy them off the guest with SHA-256. Power off and `unregistervm --delete`. `list vms` shows only the
    original VMs. Diff `showvminfo` for cleanbase and gateb2 against the pre-run captures (expect the linked-clone media
    registry churn only, as recorded in NTI-RUN3 :297-300).

---

## 5. PASS criteria

### 5.1 Builder PASS (all must hold; attach the outputs)

B1. The only files changed are `deploy/cp0708/jarvis-safety-enroll` (new), `deploy/cp0708/README.md`,
`tests/test_cp0708_enroll.py` (new) and `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`, checked with
`git diff --stat <base>..HEAD`. **No file under `core/`, `security/` or `infrastructure/` changed**: `git diff --name-only <base>..HEAD -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure` is empty.
B2. `deploy/cp0708/jarvis-safety-maintenance` is byte-identical (T20 passes; `git diff` is empty).
B3. `python -m pytest -q tests/test_cp0708_enroll.py` passes all of T1-T22 on Windows. T16 and T17 may be skipped on Windows only.
B4. The full default suite before and after: the after-failures are a subset of the before-failures; counts recorded.
B5. The VM proof (4.2) runs end to end with every listed exit code and line, evidence tar SHA-256 recorded, clone deleted,
cleanbase and gateb2 untouched.
B6. Step 14's output is pasted verbatim and contains `safety binding verified: True` while step 15 shows HALT unchanged.
B7. Grep: the enroll file contains no `hashlib.sha256(` other than the acknowledgement compare and evidence hashing,
and no `CREATE TABLE`, `INSERT`, `UPDATE`, `canonical(` record construction except the deterministic RESTART_BLOCK fields and the INTENT rebuild
(both are compared against the helper's own outputs in T6/T8).
B8. The branch is not pushed to master. It is a draft PR carrying the Decision 47 record.

### 5.2 Reviewer PASS (independent Opus reviewer, not the builder)

V1. Re-run B3 and B4 locally; the results match.
V2. Check each refusal R1-R17 against the code: the command calls (or does not bypass) the cited primitive. Any new
open, publish or flag path not built from `binding`/`helper` primitives is a FAIL.
V3. Confirm that no code path writes, renames or removes `/etc/jarvis/HALT` (T15 plus a read of every write call).
V4. Confirm that no daemon-identity path can start enrollment: `_require_root` runs before `_load_helper`'s side effects
and before any write. The children are reachable only through `_as_daemon` from a root parent. T14 passes.
V5. For each crash point in T11, confirm by reading the code that the S-state detection in 2.6 is exact (no state is
handled by two rows, and no unhandled state falls through to a write).
V6. Confirm that exit 1 means nothing was written: every check runs before step 10 (prepare) or step 8 (commit).
V7. Confirm that the evidence output and the runbook text say "operator-attested acknowledgement" and do not claim off-host
cryptographic proof or custody verification.
V8. Read the VM evidence tar: the step 11, 12, 14, 15 and 17 outputs match 4.2.

---

## 6. Runbook Stage 5b text change

Replace the STOP box (runbook :542-548) **and** the "Reference for a fresh disposable VM only" header and
Steps 2-4 (:550-683) with the text below. Step 1 (preconditions) and Step 5 (subversion check) are kept,
and Step 1 loses its `systemd-detect-virt` VM-only guard only once the owner lifts the real-host
restriction (see the condition line). **Until this PR is merged and the owner records the lift, the
original STOP stays in force.**

> **STAGE 5b - B6 SAFETY ENROLLMENT (P1, fresh host only).** Use the reviewed command
> `deploy/cp0708/jarvis-safety-enroll` (review record: `<REVIEW-ID>`; Owner Decision 47; lift recorded as
> Decision `<N>`). It performs first-time enrollment of a brand-new store only. Any existing manifest,
> `INSTALLED`, safety DB, witness, sidecar, legacy `/srv/jarvis/data/jarvis_safety.db`, or foreign
> `RESTART_BLOCK` makes it refuse. That host needs the B0-B3 migration ceremony, which is not implemented. HALT stays
> asserted throughout, and the command never creates or removes it. Before running it, record HP
> authorization and fill the custody sheet (ceremony log template). You will pass its SHA-256.
>
> **Step 1** preconditions (unchanged block).
>
> **Step 2 prepare (root).**
> `sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare --daemon-user jarvis | tee prepare.out`
> Expect exit 0 and `PREPARED`. Copy `prepare.out` off the machine. It holds the manifest bytes, `manifest_sha256`,
> `installation_id`, the canonical INTENT and `intent_sha256`. Obtain the off-host acknowledgement (the custodian
> confirms the archived bytes). If `prepare` stopped after asserting `RESTART_BLOCK`, re-run it. If it reports
> `manifest exists`, go to Step 3 with the printed hashes. Do not regenerate the manifest.
>
> **Step 3 commit (root).**
> `sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll commit --daemon-user jarvis --manifest-sha256 <..> --intent-utc <..> --intent-sha256 <..> --custody-sha256 <..> --no-prior-install --authorization "<decision ref>" | tee commit.out`
> Expect exit 0 and a last line starting `ENROLLED`. Copy `commit.out` off the machine. Exit 3 means it was
> interrupted: re-run the same command. Exit 4 means STOP. Do not delete or edit anything in `/etc/jarvis` or `/srv/jarvis/safety`;
> record the output and ask for an HP recovery decision. The acknowledgement is operator-attested,
> not a cryptographic off-host receipt.
>
> **Step 4 verify (root).** `sudo ... jarvis-safety-enroll verify --daemon-user jarvis` gives exit 0 `VERIFIED`.
>
> **Step 5** subversion check (unchanged block). Keep `RESTART_BLOCK`; its removal is the HP-only release (Stage 15).

Stage 6 :742-746: change "until Stage 5b's STOP is lifted" to "until Stage 5b has been completed". Keep
the F-093 STOP box (:763-791) unchanged. Stage 6 "go" remains unreachable (Decision 21).

---

## 7. Risks, open questions, and what stays with people

### 7.1 Risks

1. **Operator-attested acknowledgement.** The INTENT acknowledgement is the operator re-typing a hash. That
   proves the operator saw the bytes. It does not prove that an off-host party received them. Mitigation: labelled in the output and
   runbook (V7). A signed adapter is deferred.
2. **Custody is attested, not verified.** `--no-prior-install` plus the custody hash is a human assertion. The
   command's own evidence is limited to empty anchor files, store and legacy path, plus the writer inventory.
3. **Privilege-drop window.** Between the fork and the child's exit, a process running as jarvis could interfere with
   the child (ptrace, signals). Mitigation: the B0 inventory refuses if any jarvis-uid process exists, and the account is
   locked with no shell (runbook :143-149). **UNVERIFIED**: that the kernel marks the post-setuid child
   non-dumpable (`suid_dumpable` = 0), and that no jarvis process can start during the window (cron, at,
   systemd user units). The VM proof should record `/proc/sys/fs/suid_dumpable`.
4. **SQLite sidecar timing and ownership** (3.2, F1) are UNVERIFIED and are proved on the VM.
5. **machine-id on linked clones** is inherited from cleanbase, so `host_key` is not unique across clones. That is fine
   for a disposable proof. A real host must have its own machine-id; the runbook should check it.
6. **Flock on `/etc/jarvis`.** jarvis can open the directory read-only and hold a flock, which blocks enrollment
   (a fail-safe denial of service). It is caught by the writer inventory anyway.
7. **Private kernel API coupling** (T19 mitigates).
8. **F-093 remains.** After enrollment, Stage 6 still fails on ScopeGuard. "Binding verified" is not "go".
9. **The existing residual F6** (the daemon can roll back both stores together) is unchanged.
10. **Interlock not installed.** RESTART_BLOCK has no service effect until the cp0708 drop-in is installed (deferred).

### 7.2 Open questions (for owner/Council before build)

Q1. Is the operator-attested acknowledgement acceptable for P1, or must a signed off-host receipt exist first?
(Recommendation: accept for the VM and WSL2 proofs; decide separately for any real host.)
Q2. Should the command also write a local root-only (0600, root 0700 dir) copy of the evidence? The design says no (no
new protected state). If yes, it must be added to `security/protected_state_registry.py`, which is a protected change.
Q3. VM step 7 (briefly moving HALT aside on the disposable clone to prove the refusal): allowed, or rely on T4
only? Decision 47 forbids "removing HALT". The conservative reading is to skip step 7.
Q4. Who runs the VM proof? Decision 22 gives Javed the #83 P1-P4 proofs. Decision 47 says "Opus ... proof on a
disposable VM clone". Needs a one-line owner ruling.
Q5. Should the real-host use stay VM-only (keep the `systemd-detect-virt` guard) until the WSL2 jarvis-kernel host
proof passes?

### 7.3 Optional protected change (separate owner decision, not in this build)

Add `deploy/cp0708/jarvis-safety-maintenance`, `deploy/cp0708/jarvis-safety-enroll`,
`deploy/cp0708/jarvis-death-check` and `deploy/cp0708/jarvis-restart-block-check` to `FORBIDDEN_RELATIVE`
(`security/scope_guard.py:67-103`) and to the registry's `SOURCE_ARTIFACTS`, in lockstep (enforced by
`tests/test_protected_state_registry.py`). Reason: they are root-executed, safety-critical helpers. Today only OS ownership protects them, not ScopeGuard.

### 7.4 What stays with people

- **Aditya (owner):** Q1-Q5; HP authorization for every real enrollment; the custody sheet; the off-host archive
  and acknowledgement; the decision that lifts the Stage 5b STOP after review; any exit-4 recovery decision; all
  of the deferred items (M1, C1, release, backup/restore, interlock install, 7.3).
- **Javed (second-person check):** review of the PR and its Decision 47 record; the merge; running or witnessing the
  VM proof if Q4 says so; the second-person check on the Stage 5b lift decision.
- **Not delegable to any AI agent:** running `commit` on any non-disposable host, removing HALT or RESTART_BLOCK,
  and deciding recovery after exit 4.

---
END OF DESIGN (complete; not PARTIAL).
