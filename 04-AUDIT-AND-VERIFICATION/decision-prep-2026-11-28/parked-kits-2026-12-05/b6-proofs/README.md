# B6 (KillSwitch CP-07/08) disposable-VM systemd proof kit

**Status: DRAFT, NOT YET RUN. The Director runs it only after an independent review.**
Authorization: Aditya (owner), 2026-12-05. Run the B6 systemd proofs on a DISPOSABLE VM, with privileged
installation of B6's draft deploy artifacts on a throwaway clone. Never on the official VM.
Code under test: branch `fix/b6-killswitch-cp0708`, commit `9a6503544fdc80ebad997e6019c3ea1da48e8fc8`,
delivered as `D:\jarvis-vm\gateb\jarvis-b6-9a65035.bundle`.
Scope rulings: `COUNCIL-B6-repin-1203-r1` and `COUNCIL-b6-scope-amendment-1204-r1`.

| File | Role |
|---|---|
| `b6proof-host.ps1` | Windows PowerShell 5.1. Dot-sourcing it imports a private module that exports only the six lifecycle functions |
| `b6proof-guest.py` | Python 3.12 guest orchestrator. It runs as root on the clone only, and its drivers run as `jarvis` |
| `b6proof-offline-checks.ps1` | Windows-side negative checks for gate 1 (host targeting and isolation helpers). Contacts no VM |
| `b6proof-offline-checks.py` | Windows-side negative checks for gate 2 (guest identity, pins and write targets). Contacts no VM |
| `kit.sha256` | SHA-256 of `b6proof-guest.py` and `b6proof-host.ps1`, enforced by the launcher |

## Safety design, by review gate

### Gate 1: host targeting and isolation (`b6proof-host.ps1`)

- **Only the lifecycle entry points are callable.**
  - The file builds the module `B6Proof` and exports only `New-`, `Start-` and `Stop-B6ProofClone`,
    `Invoke-B6Proof`, `Get-B6ProofEvidence` and `Remove-B6ProofClone`.
  - All helpers are module-private. Each lifecycle function opens a named gate (`new`, `start`, `proof`,
    `evidence`, `stop`, `remove`) and closes it in `finally`. A second gate cannot be opened while one is active.
- **`Invoke-B6Process`** refuses outside a gate and runs only the VBoxManage, `ssh.exe` and `tar.exe` paths.
- **`Invoke-B6VBox`** refuses outside a gate and allows only these forms:
  - read-only `list vms`, `showvminfo <orig>` and `snapshot <orig> list`
  - the exact linked clone `clonevm <orig> --snapshot pre-a5-trace-1204 --options link --name jarvis-b6proof
    --register`, only in gate `new` before any clone is recorded
  - `showmediuminfo disk <path>`, only for a path inside the clone folder with no reparse points
  - commands whose second argument is the recorded clone UUID, with no other UUID or source reference:
    - `showvminfo`, read-only
    - `modifyvm` and `storageattach`, gate `new` only
    - `startvm <clone> --type headless`, gate `start` only, after `Assert-B6Clone` verified isolation in the
      same gate
    - `controlvm acpipowerbutton|poweroff`, gate `stop` only, after the same check
    - `unregistervm <clone> --delete`, gate `remove` only, after isolation, verified evidence and a verified
      deletion set
- **`Invoke-B6SshOp`** accepts no command text. It builds one of seven fixed operations, each bound to its
  gate and to the recorded clone, after isolation was verified in that gate:
  - `probe`
  - `paths`
  - `prepare`, only after `paths`
  - `upload`, only after `prepare`, and only for three fixed names
  - `run`, only after verified uploads
  - `fetch`
  - `remote-sha`

  Each operation requires `known_hosts_b6proof` to equal exactly the pinned ed25519 host key and starts with
  the DMI guard.
- **Isolation before boot.** `Assert-B6Clone` runs at the start of every gate. It requires:
  - the recorded `UUID`, `name`, `hardwareuuid` and folder, and the original VM `poweroff` with a different
    folder
  - `nic1=nat`, nic2–nic8 `none`, and exactly the one NAT rule `b6ssh,tcp,127.0.0.1,2224,,22` (handled as an
    array)
  - no shared folders, USB filters or devices, host PCI or snapshots
  - usb, ehci, xhci, vrde, uart and lpt `off`; clipboard and drag-and-drop `disabled`; 2048 MB of memory
  - every attached medium `none`, `emptydrive`, or a differencing disk inside the clone folder. For each disk,
    `showmediuminfo` must show exactly one user (the clone), a parent UUID, and no children

  Host port 2224 must be free before cloning and before boot.
- **External reachability.** The VirtualBox NAT engine cannot block guest egress from the host. The guest
  therefore installs an nftables output policy `drop`, allowing loopback and established traffic only, as
  its first write after verification. It confirms the policy with `nft list` and refuses (exit 93) if it
  cannot. The rule set is saved as `egress-nft.txt` in the evidence.

### Gate 2: guest identity, pins and write order

- **Write order on the host.**
  - `Invoke-B6Proof` checks both scripts against `kit.sha256` and the bundle against
    `33aee42f…f99e` before any SSH.
  - It writes a launcher record `launch.json`: run ID, clone UUID, guest digest, bundle digest and the commit
    `9a6503544fdc80ebad997e6019c3ea1da48e8fc8`. It appends the record to `runs\ledger.jsonl`.
  - The unprivileged `paths` operation runs before any guest write. It resolves every write target. It refuses
    any link, any target that is not on the local `/` (ext4, xfs or btrfs), nested mounts below
    `/srv`, `/etc/jarvis`, `/etc/systemd/system`, `/usr/local`, `/var/lib/jarvis-interlock`, `/root` or
    `$HOME`, any host or network filesystem, and a `/run` that is not tmpfs.
  - Only after `paths` succeeds does `prepare` clean the upload directory.
  - `run` verifies the three uploaded files against the pins without privilege. Then it stages them with
    `sudo install` (root:root 0600) and verifies the root copies again before executing.
  - The DMI guard's read-only `sudo cat` is the only privileged action before that verification.
- **Every guest route authenticates.**
  - `root` takes no caller identity. It reads `/root/b6proof-in/launch.json`, which must be a root:root 0600
    regular file in a root 0700 directory. It requires:
    - DMI UUID equals the recorded clone UUID
    - neither UUID is the official `fd58d61b-…`
    - the running script's digest equals the launcher's guest digest
    - the bundle digest equals the constant pin
    - the commit equals the constant pin

    Any failure exits 97. It then re-resolves the write targets (links, nested mounts, backing) and exits 94
    without writing on a problem.
  - `enroll`, `flag RESTART_BLOCK` and root `drv` call `require_clone()`. That needs the authenticated launcher
    record and this run's root 0600 `run-info.json` with the same clone UUID and run ID.
  - Every `drv` route, including non-root `p2-trip`, requires a per-run nonce argument equal to the nonce in the
    root-written `/run/b6proof/session.json` (root:jarvis 0640). The session record names the clone and refuses
    the official UUID, and the orchestrator deletes it when the run ends.
- **Install layout pin.** `S1-COMMIT` requires the pinned git blob ID for each of the ten layout files in
  the bundle. `S2-ARTIFACTS` requires the same blob ID (`git hash-object`) on every installed copy.

### Gate 3: effective units and cleanup

- Before any unit start, `verify_units()` compares the full effective configuration from `systemctl show --all`:
  - **jarvis.service** must equal `EXPECT_UNIT`:
    - type, user and group; no supplementary groups or ambient capabilities; empty capability bounding set;
      NoNewPrivileges
    - environment file and working directory
    - `Restart=on-failure`, `RestartUSec=10s`, `RestartPreventExitStatus=78`, start limit 10 min / 3
    - `OnFailure=jarvis-halt-alert@jarvis.service.service`
    - empty `OnSuccess`, `ExecCondition`, `ExecStartPost`, `ExecReload`, `ExecStop` and `ExecStopPost`
    - the runbook sandbox: ProtectSystem strict, ProtectHome, PrivateTmp, the exact ReadWritePaths, kernel and
      cgroup protections, RestrictSUIDSGID
    - `UnitFileState=disabled`
  - **ExecStartEx** must be exactly one entry: the fixture, with argv `/usr/local/libexec/b6proof-fixture` and
    no flags.
  - **ExecStartPreEx** must be exactly, in order:
    1. the HALT shell gate with its full argv
    2. `jarvis-restart-block-check`, flag `privileged`
    3. `jarvis-death-check`, flag `privileged`
  - **The alert instance** must equal `EXPECT_ALERT` (oneshot, root, 3 min, no other hooks) with ExecStart
    `jarvis-death-check --alert`.
- `S2-UNIT` failure stops the run. Every later start re-verifies first (`gated_start`).
- The P3-SD-CLEAN-NS drop-in may change only `ProtectSystem` (to `no`) and `ReadWritePaths` (to empty). Its
  starts are verified against exactly that variant. After the drop-in is removed, the original `EXPECT_UNIT`
  must verify again, or the run stops.
- `systemctl stop` is issued only through `gated_stop`, and only while the unit is verified. A rejected
  initial state (S0) or a failed allowlist never triggers a stop, a reset or a final stop.

### Gate 5: evidence and disposal

- **Binding.** The archive is bound to the launcher ledger entry, run ID and clone UUID. The guest prints
  `RUN_ID <id> CLONE <uuid>` and writes both into `summary.json`. `run.json` keeps the `EVIDENCE_SHA256` only
  if that line matched.
- **Fetch checks.** `Get-B6ProofEvidence` requires:
  - matching local, logged and fresh remote digests
  - safe inspection before extraction: every name matches `^evidence(/[A-Za-z0-9._-]+)*/?$` with no `.`/`..`,
    and every member is a plain file or directory
  - after extraction, no reparse point anywhere, every `SHA256SUMS` path inside the root, every hash matching,
    and no uncovered file
  - `summary.json` naming the same run and clone
- **Removal is optional.** The run may end with `Stop-B6ProofClone`, with the clone retained and powered off.
  `Remove-B6ProofClone -RunDir <dir> -DisposalRecord <file> -Confirmed` requires:
  - a powered-off, isolation-verified clone
  - the ledger, run record and verified-evidence record all bound to the run, clone and logged digest, plus a
    fresh tree re-verification
  - an owner disposal record naming the clone UUID and Aditya's disposal decision (its SHA-256 is written to
    `removal.json`)
  - a verified deletion set:
    - the clone folder has no reparse points
    - every attached disk is exclusive to the clone
    - the folder holds only `<clone>.vbox(-prev)`, `Logs\*` and the attached `Snapshots\{uuid}` disks
### Daemon and fixtures

6. **The real daemon never runs.** The guest aborts setup unless `jarvis.service` is-enabled prints exactly `disabled` and is
   inactive or failed. A fixture drop-in replaces `ExecStart` with `/usr/local/libexec/b6proof-fixture`, which
   exits 78 or 1 or runs the B6 test worker `tests/_cp0708_service_worker.py clean`. The guest never enables
   the unit. HALT is removed only for the P3 cases that need the main process to run. It is restored with its
   original bytes after each case and checked at the end (`FINAL-HALT`).
7. **Fixtures are labelled, not reviewed artifacts.** The kit adds these fixtures:
   - `20-b6proof-fixture.conf`: the fixture ExecStart, `StartLimitBurst=3`/600 s to bound restart loops.
   - `30-b6proof-nosandbox.conf`: used for P3-SD-CLEAN-NS only.
   - `/etc/jarvis/alert-transport`: a local stub that appends the event to `/var/log/b6proof-alerts.jsonl`.
     It is NOT the off-host transport. It lets the helper finish without three 30-second waits and records
     the event JSON.

   Every other installed byte comes from the commit. `S2-ARTIFACTS` checks the installed copies byte for byte.

### What the guest changes on the clone (disposable)

- Moves any existing `/srv/jarvis/app` to `/srv/jarvis/app.pre-b6proof`.
- Installs `01-CORE-ENGINE` of the commit as `/srv/jarvis/app`, root:root, directories 0755, files 0644/0755.
- Sets `/srv`, `/srv/jarvis` and `/etc/jarvis` to root:root 0755, and HALT to root:root 0644.
- Installs as root:root, from `deploy/cp0708/README.md`:
  - the three helpers, mode 0755, in `/usr/local/libexec`
  - `10-cp0708-interlock.conf` in `/etc/systemd/system/jarvis.service.d/`
  - `jarvis-halt-alert@.service`
- Creates the store `/srv/jarvis/safety`, root:jarvis 1770.
- Sets the marker directory `/srv/jarvis/data` to root:jarvis 1770.
- Creates `/var/lib/jarvis-interlock`, root:root 0700, with `last-invocation` = `RELEASED\n` at 0600.
- Writes the manifest `/etc/jarvis/safety-manifest.json` (root 0644) from the real helper's `prepublication`
  command. The DB is `/srv/jarvis/safety/jarvis_safety.db`.
- Enrolls with the real maintenance primitives under protected HALT and a restart block: P1, then witness
  staging, then ACTIVE. This leaves the DB root:jarvis 0660 and the witness jarvis:jarvis 0640.
- Builds the P1 fixtures under `/srv/b6p1`, with two bind mounts that are removed after P1.

## Preconditions (Director)

1. An independent review returned PASS on these exact bytes, per Council ruling `COUNCIL-b6-proof-kit-disposition-1205-r1`.
   `Get-FileHash` of both scripts equals `kit.sha256` and the reviewed values. Both offline check scripts exit 0.
2. `jarvis-gateb2` is powered off. Snapshot `pre-a5-trace-1204` exists. No other VM forwards host port 2224.
3. `D:\jarvis-vm\gateb\jarvis-b6-9a65035.bundle` exists and contains commit `9a65035…8fc8` (the guest
   re-checks this).
4. The guest has `strace`, `setfacl`/`getfacl` (package `acl`), `setpriv`, `git`, `findmnt`, `sha256sum` and `nft`.
   The `paths` operation exits 93 and names any missing tool. The kit installs nothing. Installing a missing package
   on the clone is a separate Director decision.
5. You have about 15 minutes. P3 waits 25 to 35 seconds per systemd case.

## Run order (Director)

```powershell
. D:\jarvis-work\b6-proofs\b6proof-host.ps1
New-B6ProofClone            # linked clone from pre-a5-trace-1204, 2048 MB, 127.0.0.1:2224->22,
                            # writes runs\clone-state.json and D:\jarvis-vm\access\known_hosts_b6proof
Start-B6ProofClone          # headless; waits until SSH answers with the clone's DMI UUID
$run = Invoke-B6Proof       # uploads, verifies hashes, runs the guest; live log: $run\guest-run.log
Get-B6ProofEvidence -RunDir $run   # download + three-way hash + SHA256SUMS verification
Stop-B6ProofClone                  # the run may end here: clone retained, powered off
# Optional, only with the owner's written disposal record naming the clone UUID:
Remove-B6ProofClone -RunDir $run -DisposalRecord <path> -Confirmed
```

`Invoke-B6Proof` records the guest exit status in `run.json`:

| Exit | Meaning |
|---|---|
| 0 | Every check passed |
| 1 | At least one FAIL |
| 2 | Setup error. The proofs did not run and evidence is still packed |
| 93 | A guest write target is unsafe, a tool is missing, or the egress block could not be confirmed |
| 94 | The guest mount table or write targets violate the isolation rules. No write was made |
| 95 | Earlier run state exists. Use a fresh clone |
| 97 | DMI mismatch |
| 97 (also) | The launcher record failed authentication: pin, digest, commit or official UUID |

The kit does not support re-running on the same clone. To repeat a run, remove the clone and clone again.

## Verdict rule

The run passes only when `results.tsv` lists all 74 check IDs below as PASS. Any FAIL, or any ID recorded
as "NOT EXECUTED", fails the run. NOT_TESTED rows are labels, not passes. Each FAIL row records the exact
observation. Code reading predicts four FAILs, marked **(predicted FAIL)**. They are real findings to report,
not kit defects.

## PASS/FAIL table

The P1 checks run the real functions as `jarvis`, via `setpriv --reuid/--regid --clear-groups`, unless the
table says otherwise. Each row gives the exact expected observation.

### Setup

| ID | Expected observation |
|---|---|
| S0-DAEMON-DISABLED | `systemctl is-enabled jarvis.service` prints exactly `disabled` (not `enabled-runtime`, not empty), and `is-active` is `inactive` or `failed`. A FAIL stops the run |
| S1-COMMIT | The bundle resolves the pinned commit `9a6503544fdc80ebad997e6019c3ea1da48e8fc8`, and every one of the ten pinned layout paths has its pinned git blob ID. A FAIL stops the run |
| S1-LF | Each helper starts with `#!/usr/bin/python3 -I\n`. No CR byte appears in `deploy/cp0708/*` |
| S2-ARTIFACTS | Every installed copy (app tree, `/usr/local/libexec` helpers, drop-in, alert unit) is a root-owned regular file whose `git hash-object` equals the pinned blob ID. A FAIL stops the run |
| S2-UNIT | `verify_units()` returns no difference: jarvis.service equals `EXPECT_UNIT`; ExecStartEx is exactly the fixture with argv `/usr/local/libexec/b6proof-fixture`; ExecStartPreEx is exactly [HALT shell gate with full argv, `jarvis-restart-block-check` privileged, `jarvis-death-check` privileged]; the alert instance equals `EXPECT_ALERT` with ExecStart `jarvis-death-check --alert`. **A FAIL stops the run, and no unit is ever started or stopped** |
| S2-ENROLLED | As jarvis, `_read_db` returns `[1,"ACTIVE","ARMED"]` and the witness has epoch 1, state ARMED |

### P1: real descriptor and path checks under jarvis credentials

| ID | Expected observation |
|---|---|
| P1-POS-PIN | `pin_directory(/srv/b6p1/store root:jarvis 1770, writable_group=jarvis)` and `Directory.verify()` raise nothing |
| P1-POS-OPEN | `checked_open('ok.w', uid=jarvis, gid=jarvis, mode=0o640)` returns a descriptor |
| P1-POS-DBOPEN | `checked_open('ok.db', uid=0, gid=jarvis, mode=0o660)` returns a descriptor |
| P1-POS-DAEMON | `SafetyBinding(uid=jarvis, gid=jarvis).require_daemon()` raises nothing |
| P1-POS-SQLFD | `verify_sqlite_descriptor` finds the descriptor newly opened by `sqlite3.connect('file:/srv/b6p1/store/ok.db?mode=ro')` |
| P1-MOUNTID | `mount_id` returns decimal IDs. `/` and the store share one ID. The bind mount `/srv/b6p1/d-bind` has a different ID |
| P1-R-UID | `baduid.w` (root:jarvis 0640): BindingError `unexpected owner, mode or alias` |
| P1-R-GID | `badgid.w` (jarvis:root 0640): BindingError `unexpected owner, mode or alias` |
| P1-R-MODE | `badmode.w` (jarvis:jarvis 0644): BindingError `unexpected owner, mode or alias` |
| P1-R-ACL-WIDE | `aclwide.w` (0640 plus ACL `u:nobody:rw-`, so the mask shows 0660): BindingError `unexpected owner, mode or alias` |
| P1-R-ACL-NARROW | `aclnarrow.w` (0640 plus ACL `u:nobody:r--`, mode stays 0640): BindingError `unexpected owner, mode or alias`. **(predicted FAIL: no ACL check in `check_file`)** |
| P1-R-SYMLINK | `link.w` (symlink to `ok.w`): BindingError `unexpected owner, mode or alias` |
| P1-R-HARDLINK | `hl1.w` (nlink 2): BindingError `unexpected owner, mode or alias` |
| P1-R-FILEMOUNT | `mnt.w` (a file bind mount): BindingError `unexpected file mount` |
| P1-R-DIR-UID | `d-baduid` (jarvis:jarvis 1770): BindingError `unexpected directory owner or mount` |
| P1-R-DIR-GID | `d-badgid` (root:root 1770), as jarvis: PermissionError `[Errno 13]`. DAC refuses the open before the policy check |
| P1-R-DIR-GID-POLICY | The same directory as root (DAC bypassed): BindingError `expected root-owned sticky safety store` |
| P1-R-DIR-MODE | `d-badmode` (root:jarvis 0770): BindingError `expected root-owned sticky safety store` |
| P1-R-DIR-ACL | `d-acl` (root:jarvis 1770 plus ACL `u:nobody:rwx`, mode stays 1770): BindingError. **(predicted FAIL: no ACL check in `pin_directory`)** |
| P1-R-DIR-WANC | `d-wanc/child`, whose ancestor is root:root 0777: BindingError `unverified or replaceable directory: /srv/b6p1/d-wanc` |
| P1-R-DIR-SYMLINK | `d-link` (a symlink to the store): OSError with errno 20 (ENOTDIR) or 40 (ELOOP) |
| P1-R-DIR-MOUNT | `d-bind` (a bind mount of the store): BindingError `unexpected directory owner or mount` |
| P1-R-REPLACED | Root renames the pinned `/srv/b6p1/repl` away and recreates it with the same policy. `Directory.verify()` then raises BindingError `directory replaced: /srv/b6p1/repl` |
| P1-R-DAEMON-UID | Manifest uid = jarvis+1: BindingError `runtime UID or primary GID differs from the manifest` |
| P1-R-DAEMON-GID | Manifest gid = jarvis+1: the same message |
| P1-R-DAEMON-CAPS | As root, with manifest uid 0 and gid 0: BindingError `daemon has Linux capabilities` |
| P1-R-SQLFD-STALE | The descriptor inventory is taken after `connect`: BindingError `no newly observed matching SQLite file descriptor` |
| P1-R-SQLFD-MOUNT | `connect` goes through `/srv/b6p1/d-bind/ok.db` (same inode, other mount): BindingError `no newly observed matching SQLite file descriptor` |

### P2: SQLite descriptors and substitution after inventory

These checks use the real KillSwitch as jarvis, under strace. The trace covers
`open,openat,close,dup,dup2,dup3,fcntl`, run with `-f -yy`.

| ID | Expected observation |
|---|---|
| P2-STATUS-BASE | `status()`: halted=true, and sources are exactly `["halt_file"]` (DB and witness admitted, HALT present) |
| P2-WAL-SIDECARS | A forked jarvis process holds a WAL connection. Meanwhile `-wal` and `-shm` exist as `[jarvis_uid, jarvis_gid, 0o660]` |
| P2-WAL-STATUS | Contemporaneous WAL and SHM evidence: `-wal` and `-shm` are stat'd immediately before AND immediately after `status()`, with the holder still connected, and both times are `[jarvis_uid, jarvis_gid, 0o660]`. `status()` is halted=true with sources exactly `["halt_file"]` |
| P2-FD-READ | In the status process's trace lines only (holder excluded), SQLite opens the DB, `-wal` and `-shm` by absolute pathname, each returning an fd. Binding inventory opens use a directory fd and a relative name, so they are counted separately and do not count here |
| P2-SUB-SWAP-READ | During the first `sqlite3.connect`, the root coordinator renames the DB aside and puts a content-identical copy (root:jarvis 0660) at the pathname. `connect` sees the replacement inode. The original inode is back at the pathname before verification |
| P2-SUB-STATUS-REFUSED | `status()`: halted=true, sources contain `fail_closed`, and detail contains `safety DB unavailable: no newly observed matching SQLite file descriptor` |
| P2-SUB-SWAP-TRIP | The same substitution, during `trip()` |
| P2-SUB-TRIP-UNCONFIRMED | `trip()` raises TripPersistenceError with code `HALT_PERSIST_DEGRADED`. The database sink is `FAILED`, stage `open`, error `BindingError`. The witness sink is `CONFIRMED` |
| P2-SUB-REPL-UNCHANGED | The substitution receipt passes the P2-SUB-SWAP-TRIP predicate (the replacement was at the DB pathname during `connect`), AND the replacement file's SHA-256 is identical before and after the trip attempt |
| P2-SUB-ORIG-ARMED | The original DB read as jarvis is still `[1,"ACTIVE","ARMED"]` |
| P2-TRIP-CONFIRMED | An unsubstituted `trip()` returns code `TRIPPED`, with both sinks `CONFIRMED` |
| P2-FD-TRIP | In the trip process's trace, SQLite opens the DB, `-wal` and `-shm` by absolute pathname |
| P2-STATUS-AFTER-TRIP | A fresh `status()` reports sources exactly `["database","witness","halt_file"]` |

### P3: exit 78, restart, helpers, invocation marker

| ID | Expected observation |
|---|---|
| P3-RB-ABSENT | `jarvis-restart-block-check` exits 0 when RESTART_BLOCK is absent |
| P3-RB-PRESENT | It exits 1 when RESTART_BLOCK (root:root 0644, created by the real `assert_flag`) is present |
| P3-RB-BADMODE | It exits 1 with RESTART_BLOCK at 0600, and stderr contains `restart-block check refused: BindingError` |
| P3-RB-UNPROTECTED | It exits 1 while `jarvis-safety-maintenance` is 0775, and exits 0 after 0755 is restored |
| P3-DC-RELEASED | `jarvis-death-check` (INVOCATION_ID=A) exits 0 on a `RELEASED` record with no marker. The record becomes `{invocation_id:A, boot_id:<current>}`, root:root 0600, in a root:root 0700 directory |
| P3-DC-MARKER | With a valid marker for A and invocation B: exit 0, the marker is removed, and the record becomes `{B, boot}` |
| P3-DC-NOMARKER | With record B, no marker and invocation C: exit 1. The stderr event has reason `unknown trip state (FileNotFoundError)`. The record is still B |
| P3-DC-STALE | With record B and a marker for Z: exit 1, reason `unknown trip state (BindingError)`, and the marker stays (jarvis:jarvis 0640) |
| P3-DC-REUSED | With record B, marker B and invocation B again: exit 1, reason `unknown trip state (BindingError)` |
| P3-SD-HALTREFUSE | With HALT present, `systemctl start jarvis.service` fails, 0 fixture runs occur in 25 s, and the journal shows `JARVIS-HALT-REFUSAL` from the runbook's own ExecStartPre |
| P3-SD-EXIT78 | HALT absent, fixture exits 78. After 25 s: `ExecMainStatus=78`, `NRestarts=0`, `ActiveState=failed`, exactly 1 fixture run, and no `Scheduled restart job` in the journal |
| P3-MARKER-RECORD | `/var/lib/jarvis-interlock/last-invocation` names that run's InvocationID and is root:root 0600, in a root:root 0700 directory |
| P3-SD-EXIT1 | HALT absent, fixture exits 1. Journal JSON since the case cursor shows:<br>• exactly 1 fixture launch, invocation I1<br>• PID 1 `Main process exited` with `EXIT_CODE=exited`, `EXIT_STATUS=1` for I1<br>• a `Scheduled restart job` entry<br>• a later invocation I2 ≠ I1 whose `COMMAND=ExecStartPre` control process exited non-zero (the restart was refused before any main process) |
| P3-SD-CLEAN-1 | Unit as installed (runbook `ProtectSystem=strict` and `ReadWritePaths`), HALT absent, worker `clean`:<br>• `ExecMainStatus=0`<br>• `Result=success`<br>• marker jarvis:jarvis 0640 naming this InvocationID<br>• record naming this InvocationID<br>**(predicted FAIL: `ReadWritePaths` makes `/srv/jarvis/data` a separate mount inside the service, so `same-as-root` refuses the marker directory)** |
| P3-SD-CLEAN-2 | The second start consumes the marker:<br>• `ExecMainStatus=0`<br>• a new InvocationID<br>• the record and the new marker name it<br>• 2 fixture runs in total<br>**(predicted FAIL, follows CLEAN-1)** |
| P3-SD-CLEAN-NS-1 | The same as CLEAN-1 with fixture drop-in `30-b6proof-nosandbox.conf` (`ProtectSystem=no`, `ReadWritePaths=` reset) |
| P3-SD-CLEAN-NS-2 | The same as CLEAN-2 with that drop-in |

### P4: helper ordering on unknown trip state

Each case runs `jarvis-death-check` directly as root, under strace. Every P4 predicate, including P4-ORDER, also requires the captured-trace condition, so a missing or empty trace cannot pass an absence check. The record names a previous
invocation and no marker exists, so the trip state is unknown. Delivery goes to the local stub.

| ID | Expected observation |
|---|---|
| P4-HALT-PRESENT | Trace captured (non-empty, `execve("/usr/local/libexec/jarvis-death-check", …) = 0`, `+++ exited with 1 +++`). HALT root:root 0644:<br>• exit 1<br>• reason `unknown trip state (FileNotFoundError)`<br>• refusal `HALT`, halt `HALT_CONFIRMED`, restart_block `CONFIRMED`<br>• no `unconfirmed` stderr lines<br>• the witness and DB are never opened |
| P4-HALT-ABSENT | HALT absent: exit 1, refusal `HALT`, and HALT is created root:root 0644 containing this invocation_id. No `unconfirmed` lines |
| P4-F2 | Trace captured (as P4-HALT-PRESENT). HALT at 0600 (cannot be asserted):<br>• stderr `unconfirmed` lines are exactly `HALT unconfirmed: BindingError`, `F1 unconfirmed: BindingError`<br>• refusal `F2`, halt `HALT_NOT_ASSERTED`<br>• the witness now has state TRIPPED<br>• the DB is never opened |
| P4-F3 | HALT at 0600, witness at 0600:<br>• `unconfirmed` == [HALT, F1]<br>• refusal `F3`<br>• the trace shows a child `setuid(<jarvis uid>) = 0`<br>• the DB read as jarvis is `[1,"ACTIVE","TRIPPED"]` |
| P4-F4 | HALT at 0600, witness with a foreign installation_id (policy intact), DB at 0640:<br>• `unconfirmed` == [HALT, F1]<br>• refusal `F4`<br>• the witness pathname is absent and `…witness.quarantine.<invocation>` exists |
| P4-ORDER | In the P4-F4 trace, by first line index: HALT access < witness access (F2) < DB access (F3) < witness quarantine rename (F4) |
| P4-F4-NOSYNC | As P4-F4, plus `strace -e inject=fsync:error=EIO:when=1`:<br>• exactly one `(INJECTED)` line, `fsync(N</srv/jarvis/safety>) = -1 EIO`<br>• `unconfirmed` == [HALT, F1, `F4 unconfirmed: OSError`]<br>• refusal `NO_REFUSAL_CONFIRMED`, halt `HALT_NOT_ASSERTED`<br>• exit 1 |

### Final

| ID | Expected observation |
|---|---|
| FINAL-HALT | HALT is present, root:root 0644, with bytes equal to the pre-run HALT |
| FINAL-DAEMON | `systemctl is-enabled jarvis.service` prints exactly `disabled`, and `is-active` is `inactive` or `failed` |
| FINAL-MOUNTS | `/proc/self/mountinfo` is read and parsed (the root mount is present; an unreadable table is a FAIL). Neither real P1 mountpoint (`/srv/b6p1/store/mnt.w`, `/srv/b6p1/d-bind`) nor any mount under `/srv/b6p1/` remains |

### NOT TESTED (labelled in results.tsv, never PASS)

| ID | Reason |
|---|---|
| NT-B0B3 | B0–B3 ceremony and custody need HP authorization, a custody record and writer quiescence. No ceremony adapter exists |
| NT-OFFHOST | Off-host alert delivery and outage: no reviewed transport exists. The local stub captured the event only |
| NT-RELEASE | HP-only release (P4/C4) is not implemented in the draft |
| NT-G5 | The real daemon entry point and shutdown hook are held by G5. The fixture ExecStart stands in |
| NT-B4 | The B4 target host is deferred |
| NT-MIGRATION | Migration, backup/restore, ceremony interruption and post-failure inventory are outside the P1–P4 scope |

## Design notes and limits

- **P2 substitution timing.** The jarvis driver wraps `sqlite3.connect` once. Before the real call, a root
  coordinator thread performs a whitelisted rename pair over root-owned FIFOs (`/run/b6proof/req`,
  `/run/b6proof/ack`, group jarvis). After the call, it restores the original. Root does the renames because
  the sticky store directory stops jarvis from renaming the root-owned DB. Only the timing is injected. Every
  admission check is the real code.
- **P4 fault injection.** strace syscall tampering fails only the first `fsync` of the death-check process.
  In these cases that is the F4 store-directory sync: the earlier steps fail before any fsync. The injection
  is verified from the trace (`P4-F4-NOSYNC` requires exactly one INJECTED line on `</srv/jarvis/safety>`).
  A read-only remount was rejected: it fails the rename itself, not the parent-directory fsync.
- **Credentials.** P1 and P2 use `setpriv` with the jarvis UID and primary GID, cleared supplementary groups,
  and no capabilities. The systemd-launched path is exercised in P3-SD-CLEAN*, where the worker runs
  `KillSwitch().assert_running()` and `require_daemon()` inside `jarvis.service`.
- The evidence tarball contains:

  | Contents | Files |
  |---|---|
  | Run record | `run.log`, `commands.log`, `run-info.json`, `summary.json`, `results.tsv` |
  | Command output | One file per command under `cmd/`, with stdout, stderr and exit code. Includes the `stat` / `getfacl` / `ls -l` receipts |
  | Traces | `strace/*.strace` |
  | Hashes | `artifact-hashes.txt` |
  | Alerts and logs | `alerts.jsonl`, `coordinator.log`, and the boot journal for both units |
  | Integrity | `SHA256SUMS` |
