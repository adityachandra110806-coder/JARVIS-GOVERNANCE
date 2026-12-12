# DESIGN: JARVIS restart interlock v2 (layout v2 / manifest protocol 2)

Status: DESIGN DRAFT for Council ruling (incl. G5). Authority: Owner Decision 58 (2026-12-12), full redesign before the
Hyper-V reboot. Nothing here is implemented, installed or authorized for installation. Read-only on code and contract.
Sources: worktree `D:\jarvis-work\b6r1\final` @ f234d72 (paths relative to `01-CORE-ENGINE\` unless they begin with
`deploy/systemd` = repo root); contract `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r2.9; port map
`D:\jarvis-work\blockers\PORTMAP-interlock-v2.md` (file:line facts used throughout, cited as PM §n).
Author: designer agent (Claude, Opus). Decision records: none here; Council rules, Aditya decides, Javed checks.

---

## 0. One-paragraph summary

The guarded unit is `jarvis-platform.service` only (G5). A drop-in adds two root `ExecStartPre=+` checks after the
unit's own HALT refusal: `jarvis-restart-block-check` (unchanged logic, new journal line and distinct exit 4) and a
rewritten `jarvis-death-check` (start mode). The daemon (uid `jarvis`) writes a clean-exit marker into its own
directory `/var/lib/jarvis-clean-exit` (`jarvis:jarvis 0700`) after an orderly, unlatched stop; it gets no write
access to any safety path. Root keeps the last-invocation record in `/var/lib/jarvis-interlock` (`root:root 0700`,
unchanged). `Restart=no` replaces auto-restart. Abnormal termination fires `OnFailure=jarvis-halt-alert@%n.service`,
which classifies the failed invocation against the root record (a start refused before the main process ran is
journalled and nothing else; any death after the main process was launched is ABNORMAL) and then, in order: asserts
root HALT, asserts RESTART_BLOCK, TRIPs the kill switch through the state writer from a child process dropped to the
manifest `reader_uid` (the only uid the writer admits; root is refused, PM §5.6), and delivers an alert (or journals
`NO_TRANSPORT`). The protocol-1 fallbacks F2 (root witness trip), F3 (DB trip as daemon uid) and F4 (witness
quarantine) are dropped: each bypasses the single-writer rule (`state_writer.py:3`). Enrollment C8(d) stays
byte-identical: the interlock is installed only after enrollment (new runbook Stage 9i, HALT asserted); any later
`jarvis-safety-enroll verify` (Stage 12 restore) first uninstalls the interlock under HALT. No change to
`jarvis-safety-maintenance`, `core/safety.py`, `core/safety_binding.py`, the state writer, its protocol or its
AppArmor profile, so the HELPER/KERNEL hash pins (PM §2) do not move.

---

## 1. Purpose and threat model

### 1.1 What the interlock guarantees (once installed, VM-proven and released by the HP)

| # | Guarantee | Mechanism |
|---|---|---|
| G-1 | While `/etc/jarvis/RESTART_BLOCK` is a verified root flag (root:root 0644, nlink 1), the guarded unit's main process is never executed, by any start route (manual `systemctl start`, boot, `Wants=`, socket/timer/dependency pull-in, auto-restart). | Root `ExecStartPre=+jarvis-restart-block-check` exits 4 before `ExecStart`; any check error exits 1 (fail closed). |
| G-2 | HALT keeps precedence: with `/etc/jarvis/HALT` present the unit's own HALT `ExecStartPre` refuses first (status 3) and nothing of the interlock runs in the unit. | systemd runs the unit file's `ExecStartPre=` lines before drop-in lines (appended). Proven on VM (§9 A18i-2). |
| G-3 | An abnormal end of a launched main process (non-zero exit, signal, core dump, watchdog, stop timeout/SIGKILL, OOM kill, exec failure after the start record) results in: HALT asserted (root, durable, fsync), RESTART_BLOCK asserted, kill switch TRIPPED in the safety DB + witness through the state writer (journal `STATE-WRITER-TRIP peer_uid=<jarvis>`), and an alert attempt; each outcome journalled. | `OnFailure=jarvis-halt-alert@%n.service` -> `jarvis-death-check --alert`. |
| G-4 | An end that systemd treats as clean (exit 0) but without a valid clean-exit marker for that exact invocation and boot (daemon crashed in a way that exited 0, marker not written, host power loss, kernel panic, VM reset, `systemctl kill` with exit 0 handler bypassed, marker forged for another invocation) is detected at the next start: start refused, then the same G-3 sequence. | `ExecStartPre=+jarvis-death-check` start mode compares marker with the root record. |
| G-5 | No automatic restart. After any G-3/G-4 event the unit stays down until the HP-only release (RESTART_BLOCK removal + `RELEASED` record). | `Restart=no` in the drop-in; RESTART_BLOCK. |
| G-6 | The interlock never removes or rewrites HALT or RESTART_BLOCK; it only creates them if absent and re-verifies them if present (one-way, same rule as the tripwire). | `assert_flag` (`jarvis-safety-maintenance:56-77`): `O_CREAT|O_EXCL`, never replace. |
| G-7 | The daemon (uid `jarvis`) gains no write access to any safety path (anchor, store, state, record dir). | Marker lives in a daemon-owned non-safety directory; root only reads/unlinks it. |

### 1.2 What it does NOT guarantee (stated, not hidden)

- N-1 It does not stop a running daemon. It acts at start and at death. A live, misbehaving daemon is the KillSwitch /
  HALT / AppArmor / ScopeGuard problem, not the interlock's.
- N-2 A compromised daemon can always end cleanly (write a valid marker for its own invocation, exit 0). A clean exit
  is not a safety event; the interlock does not claim to detect it. It can also forge "clean" only for its own
  invocation/boot (the root record binds the ID).
- N-3 It does not protect against root. Root can delete the drop-in, the flags or the record.
- N-4 Alert delivery is best-effort. With no transport configured the alert is a journal line and a failed
  `jarvis-halt-alert@` unit only (fail closed for the safety effect, fail loud locally, not off-host).
- N-5 The writer TRIP leg depends on the writer being startable (socket present, writer not refusing). If it is not,
  HALT + RESTART_BLOCK still hold (they are root-local); the event records `trip=UNCONFIRMED`.
- N-6 It does not guard the state writer, the sweep, Night Shift or the Docker stack (G5, §2).
- N-7 It does not detect a coordinated rollback of DB + witness by a compromised `jarvis-state` (B6 F6, unchanged).
- N-8 Service enforcement of RESTART_BLOCK is UNVERIFIED until the §9 VM steps pass and the Council accepts them.

### 1.3 Adversaries considered

| Actor | Capability | Interlock outcome |
|---|---|---|
| A-1 crashed/killed daemon (bug, OOM, SIGKILL) | none | G-3 or G-4 |
| A-2 compromised daemon uid `jarvis` | writes its own dirs, calls writer verbs as reader, controls own exit code, can write/forge marker | Cannot pass RESTART_BLOCK; cannot write record/flags; can force a TRIP (only lowers safety, allowed anyway via TRIP verb); can avoid the trip only by a clean, marker-backed exit (N-2); hostile marker-dir contents (symlink, hardlink, FIFO, extra files, ACL, wrong mode) -> refusal (fail closed = trip). |
| A-3 compromised `jarvis-state` | owns store/state | Out of scope of the interlock (N-7); cannot touch `/var/lib/jarvis-interlock` or `/etc/jarvis`. |
| A-4 other local unprivileged user | none on these paths | Cannot traverse `/var/lib/jarvis-clean-exit` (0700) or `/var/lib/jarvis-interlock` (0700). |
| A-5 operator error | e.g. starts unit after HALT removal | RESTART_BLOCK refusal (G-1); OnFailure classifies REFUSED_START, no trip. |
| A-6 power loss / host reset | — | G-4 at next start (by design: unknown state blocks). |

---

## 2. G5: which unit is guarded

### 2.1 Candidates and facts

| Candidate | Exists? | Runs what under R1 | Verdict |
|---|---|---|---|
| `jarvis-platform.service` (`deploy/systemd/jarvis-platform.service`, repo root) | Yes. Unit of record (Owner Decision 44, 2026-12-10); runbook Stage 9 byte-synced (`tests/test_deploy_runbook_sync.py:324`). | `User=jarvis`, `python -m jarvis_platform daemon --api`: the long-running autonomous daemon. HALT `ExecStartPre` (status 3); `Restart=on-failure`; `RestartPreventExitStatus=2 3 64 78`; RWP incl. `/var/lib/jarvis-interlock`. | **GUARD** |
| `jarvis-daemon.service` | **No.** Repo-wide grep: the only occurrence is the prose in `deploy/cp0708/README.md:7` ("r5 names `jarvis-daemon.service`"). No unit file, no runbook stage, no test. | nothing | Reject; retire the name in README. |
| `jarvis.service` (legacy) | Not in repo; runbook says never install both; C8(b) lists it. | legacy daemon | Not guarded; must stay absent (C8(b), Stage 9 legacy check). |
| `jarvis-reconciliation-sweep.service` | Yes (Stage 9b) | oneshot, exits every pass (status 0 or refusal). | Not guarded: oneshot exits are its normal life; it has its own HALT refusal and self-refusal; the marker model does not fit. |
| `jarvis-state-writer.service` | Yes (Stage 5c) | `jarvis-state`, must serve `SAFETY_STATUS`/`TRIP` while halted (unit comment, `:2`). | Not guarded: guarding it with RESTART_BLOCK would make TRIP impossible while blocked (circular; RESTART_BLOCK is present for the whole pre-release life of the host). See §6.6 for writer death. |
| `jarvis-nightshift.service` | Yes | root oneshot, runs commands as jarvis via runuser; never starts the platform. | Not guarded (oneshot; separate gates AC1-AC7). |
| `jarvis-platform-compose.service`, `jarvis-rootless-docker.service` | Yes | Docker backing stack | Not guarded (no JARVIS authority). |

### 2.2 Recommendation (for Council G5 ruling)

Guard exactly `jarvis-platform.service`, via drop-in
`/etc/systemd/system/jarvis-platform.service.d/10-cp0708-interlock.conf` (the platform unit is installed in
`/etc/systemd/system`, kit `g18-units-halt.sh`; runbook Stage 9). Reasons: (1) it is the only long-running process
that executes autonomous work; (2) it is the unit of record by Owner Decision 44; (3) `jarvis-daemon.service` does not
exist; (4) every other candidate either must run while halted (writer) or is a oneshot whose normal exit would
trip a death model. The design keeps the drop-in unit-agnostic (`%n`) so the Council can add a unit later without
code changes, but this revision installs it for one unit only, and the record file is single-unit (§3.2).

---

## 3. Layout v2 mapping

### 3.1 Paths, owners, modes

| Path | Owner:group | Mode | Written by | Read by | Notes |
|---|---|---|---|---|---|
| `/etc/jarvis/HALT` | root:root | 0644, nlink 1 | operator; tripwire; interlock (create-if-absent only) | everyone | unchanged |
| `/etc/jarvis/RESTART_BLOCK` | root:root | 0644, nlink 1 | enroll P1; interlock (create-if-absent only) | restart-block-check, preflight, writer `SAFETY_STATUS` | unchanged; removal = HP-only release |
| `/etc/jarvis/alert-transport` | root:root | 0700 regular, nlink 1 | operator (optional, separately reviewed) | alert path (root) | absent = `NO_TRANSPORT` (§3.6) |
| `/var/lib/jarvis-interlock/` | root:root | 0700 dir | runbook Stage 9 / F-A18 (already provisioned) | root only | unchanged; still in platform RWP (harmless: DAC denies `jarvis`) |
| `/var/lib/jarvis-interlock/last-invocation` | root:root | 0600, nlink 1, <= 256 B | death-check start mode (root); HP release writes `RELEASED\n` | death-check (both modes) | canonical `{"invocation_id","boot_id"}` or exactly `RELEASED\n`. Absent = never released. |
| `/var/lib/jarvis-clean-exit/` (NEW) | jarvis:jarvis (reader uid and its primary gid) | 0700 dir, no ACL, same mount as `/` (or the manifest's identity self-bind policy) | provisioned by Stage 9i `install -d` | daemon; root death-check | NOT a safety path. Not under `/srv/jarvis/data` (no reliance on its mode, PM §0). |
| `/var/lib/jarvis-clean-exit/marker` (NEW) | jarvis:jarvis | 0600, nlink 1, regular, <= 256 B | daemon (uid jarvis) after orderly unlatched stop | root death-check start mode (reads + unlinks) | canonical `{"invocation_id","boot_id","trip_state"}`, `trip_state` == `"NONE"` only |
| `/var/lib/jarvis-clean-exit/marker.tmp` | jarvis:jarvis | 0600 | daemon (transient) | — | any leftover entry -> refusal (crash during write) |
| drop-in `/etc/systemd/system/jarvis-platform.service.d/10-cp0708-interlock.conf` | root:root | 0644 | Stage 9i | systemd | dir `jarvis-platform.service.d` root:root 0755 |
| `/etc/systemd/system/jarvis-halt-alert@.service` | root:root | 0644 | Stage 9i | systemd | template, never enabled |
| `/usr/local/libexec/jarvis-restart-block-check`, `/usr/local/libexec/jarvis-death-check` | root:root | 0755, nlink 1 | Stage 9i | systemd (root) | LF bytes == reviewed SHA-256; `/usr/local/libexec/jarvis-safety-maintenance` already required there (loader) |

### 3.2 Record semantics (`last-invocation`)

- Absent: the interlock has never been released on this host. Start mode refuses (unknown state) -> G-3 sequence.
  In practice start mode is never reached while RESTART_BLOCK is present (restart-block-check refuses first).
- `RELEASED\n`: written by the HP-only release (Stage 15, not in this revision; §6.7). Start mode requires the marker
  directory to be EMPTY, then publishes the current `{invocation_id, boot_id}`.
- `{invocation_id, boot_id}` canonical: the invocation that last passed all pre-checks (its main process was about to be
  launched). Start mode requires a marker equal to `{**record, "trip_state": "NONE"}`, consumes it, publishes the new
  record. The alert path compares `MONITOR_INVOCATION_ID` with this record's `invocation_id`.
- Publication: `binding.Directory.publish` on the pinned private record dir (temp + fsync + rename + dir fsync, with
  the existing `before_replace` "unchanged" check), unchanged from the draft (`jarvis-death-check:101-109`).
- Single guarded unit per host: the record is not keyed by unit. (Council Q-9 if more units are ever guarded.)

### 3.3 How the daemon writes its clean-exit marker under R1

New module `core/interlock_marker.py` (stdlib only; no import of `core.safety`; the daemon is a reader and must
never instantiate `KillSwitch`, PM §0):

```python
MARKER_DIR_ENV = "JARVIS_CLEAN_EXIT_DIR"           # set ONLY by the interlock drop-in
MARKER_DIR = "/var/lib/jarvis-clean-exit"           # the only accepted value
MARKER, MARKER_TMP = "marker", "marker.tmp"
MARKER_FIELDS = ("invocation_id", "boot_id", "trip_state")

class MarkerError(RuntimeError): ...

def marker_required(environ=os.environ) -> bool:
    """True iff the drop-in set JARVIS_CLEAN_EXIT_DIR. Any value other than MARKER_DIR -> MarkerError."""

def write_clean_exit_marker(*, environ=os.environ, boot_id_path="/proc/sys/kernel/random/boot_id",
                            trip_state="NONE") -> None:
    """Called once by the daemon after an orderly, unlatched, quiescent stop.
    Preconditions (each failure -> MarkerError, nothing left except possibly marker.tmp):
      os.getresuid() == (st_uid of the directory,)*3; trip_state == "NONE";
      INVOCATION_ID env matches [0-9a-f]{32}; boot_id matches the UUID pattern of jarvis-death-check BOOT;
      dirfd = open(MARKER_DIR, O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC); fstat: dir, uid == getuid(), mode 0700;
      os.listdir(dirfd) == [] (no marker, no tmp).
    Write: fd = open(MARKER_TMP, O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW|O_CLOEXEC, 0o600, dir_fd=dirfd);
      write canonical bytes (same encoding as core.safety_binding.canonical: sort order = MARKER_FIELDS order,
      ASCII, trailing newline); fchmod 0600; fsync; close; os.rename(MARKER_TMP, MARKER, src_dir_fd=dirfd,
      dst_dir_fd=dirfd); fsync(dirfd); re-read and compare bytes."""
```

`core.safety_binding.canonical` may be imported (pure function; the daemon already imports `safety_binding`).

Hook in `jarvis_platform/__main__.py` `main()` (`:251-316`), `cmd == "daemon"` only, after the `try/except/finally`
that runs `d.run(...)` and shuts down the API server, before `return 0`:

```python
    if cmd == "daemon" and interlock_marker.marker_required():
        latched = bool(getattr(d, "_latched", True))
        if latched or not d.stopping:
            print("JARVIS-CLEAN-EXIT-MARKER: not written (latched or not an orderly stop)")
            return EXIT_FAILED          # 1: OnFailure fires now (G-3), instead of at the next start
        try:
            interlock_marker.write_clean_exit_marker()
        except Exception as exc:        # noqa: BLE001
            print(f"JARVIS-CLEAN-EXIT-MARKER: write failed: {type(exc).__name__}: {exc}")
            return EXIT_FAILED
        print("JARVIS-CLEAN-EXIT-MARKER: written")
    return 0
```

Notes: (a) a halt during the run (daemon latched, `hold_on_halt`) ends with exit 1 at stop -> OnFailure -> G-3
(idempotent: HALT already present, TRIP again recorded). Rationale: a run that saw a halt must go through the HP release
before restarting (Council Q-6). (b) The existing exception paths (exit 1/2/3/78) never write a marker. (c) Outside
systemd or without the drop-in the env var is unset and behaviour is unchanged (Windows, tests, legacy). (d) The
marker is not safety state: G-7 holds, and N-2 states the residual.

Rejected alternatives: (i) marker under `/srv/jarvis/data` (protocol-1 draft): v2 makes it `jarvis:jarvis 0750`,
pin raises (D-T27); (ii) writer-mediated marker (new verb `CLEAN_EXIT`): changes the closed 17-verb set, the writer,
the protocol tests and the AppArmor census, for no gain (the daemon is the only party that can know its exit was
orderly, so a writer verb would carry the same trust); (iii) systemd `StateDirectory=`: recursive chown on each start
and unclear interaction with `+` pre-commands; explicit provisioning is reviewable.

### 3.4 How death-check reads/consumes the marker (root, start mode)

Replace `MARKER_DIR` pinning (`jarvis-death-check:16,58-59,77-78`) with `open_marker_dir(current, reader)`:

1. `current = binding.load_binding()`; require `current.protocol == 2` and `type(current.reader_uid) is int`, else
   `BindingError("interlock v2 requires manifest protocol 2")`.
2. `reader = pwd.getpwuid(current.reader_uid)`; require `reader.pw_uid != 0`, `reader.pw_gid != current.gid`
   (reader must not hold the store gid; same rule as `require_reader`).
3. `with binding.pin_directory(Path("/var/lib"), mount_policy=current.mount_policy) as parent:` (all components
   root-owned, not group/other-writable, no ACL; existing primitive, unchanged).
4. `fd = parent.open("jarvis-clean-exit", os.O_RDONLY | os.O_DIRECTORY)` (existing `Directory.open`,
   `safety_binding.py:292-301`: adds `O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC`, `dir_fd=parent.fd`, and refuses a leaf whose
   `mount_id` differs from the pinned parent's, i.e. no foreign bind on the leaf); `fstat`: `S_ISDIR`,
   `st_uid == reader.pw_uid`, `st_gid == reader.pw_gid`, `S_IMODE == 0o700`; `binding.refuse_posix_acl(fd, path)`.
   Wrap `fd` in `binding.Directory(MARKER_PARENT / "jarvis-clean-exit", fd, parent.mount)` so the marker file is
   opened with the same `open`/`stat`/`unlink`/`sync` primitives. Nothing is added to `safety_binding.py` (KERNEL pins
   unchanged); do NOT call `Directory.verify()` on the wrapper after `pin_directory` exits, and close `fd` in a
   `finally`.
5. `entries = sorted(os.listdir(fd))`. RELEASED case: require `entries == []`. Normal case: require
   `entries == ["marker"]`; open `marker` with `O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC, dir_fd=fd`; `fstat`:
   regular, `st_uid == reader.pw_uid`, `st_gid == reader.pw_gid`, mode 0600, nlink 1, size <= 256;
   `refuse_posix_acl`; read <= 257 bytes; `binding.read_record(raw, MARKER_FIELDS)`; compare to
   `{**record, "trip_state": "NONE"}`; re-`fstat` by name (`os.stat(..., dir_fd=fd, follow_symlinks=False)`) identity
   == opened identity; `os.unlink("marker", dir_fd=fd)`; `os.fsync(fd)`; `os.listdir(fd) == []`.
6. Publish the new record (unchanged code). Any exception -> `block_and_alert("unknown trip state (...)")`, exit 1;
   the marker is left in place for forensics (draft behaviour kept, `test_unknown_invocation_keeps_marker_for_forensics`).

Root never writes into the daemon's directory except the single `unlinkat` of a verified regular file. A hostile
`jarvis` racing the directory can only cause a refusal (trip), never a root write elsewhere (`O_NOFOLLOW`, `dir_fd`
everywhere, `unlinkat` acts on the directory entry, not a path walk).

### 3.5 How the death paths trip (decision: root HALT first, writer TRIP via a reader-uid child)

Order in `block_and_alert(reason)` (both start-mode refusal and the OnFailure path), each step attempted regardless of
the previous one's result, each result recorded in the event:

1. **HALT** — `assert_flag("HALT", event)` (root, `/etc/jarvis`, create-if-absent, fsync, read-back verify). This is
   the primary, OS-level halt source: every unit with the HALT `ExecStartPre` refuses, preflight blocks, `SafetyReader`
   reports `halt_file`. Justification for root-direct: HALT is root-owned by design (Stage 2); the tripwire already does
   exactly this (`jarvis-state-tripwire.service` comment); it touches no writer-owned state.
2. **RESTART_BLOCK** — `assert_flag("RESTART_BLOCK", event)` (same primitive).
3. **TRIP via the writer** — `trip_via_writer(current, reason)`: root spawns a fresh interpreter as the manifest
   reader (no fork-after-import of root-loaded modules; nothing extended in the root validated loader, PM (b)):

   ```python
   TRIP_CHILD = ("import json, sys\n"
                 "sys.path.insert(0, '/srv/jarvis/app')\n"
                 "from core.state_client import StateClient\n"
                 "from core.safety_reader import SafetyReader\n"
                 "from core.safety import TripPersistenceError\n"
                 "a = json.loads(sys.stdin.read())\n"
                 "r = SafetyReader(StateClient.from_environment(), _defer_status=True)\n"
                 "try:\n    res = r.trip(a['reason'], by=a['by'])\n"
                 "except TripPersistenceError as exc:\n    res = exc.result\n"
                 "print(json.dumps({'code': res.code, 'correlation_id': res.correlation_id}, sort_keys=True))\n"
                 "raise SystemExit(0 if res.code == 'TRIPPED' else 1)\n")
   completed = subprocess.run(
       ["/usr/bin/python3", "-I", "-B", "-S", "-c", TRIP_CHILD],
       input=json.dumps({"reason": reason[:400], "by": "interlock"}).encode("ascii"),
       user=reader.pw_uid, group=reader.pw_gid, extra_groups=[], umask=0o077,
       env={"PATH": "/usr/bin:/bin"}, cwd="/", close_fds=True, capture_output=True, timeout=30, check=False)
   ```

   (Fixer: confirm `TripPersistenceError` is importable from `core.safety` in a reader process without side effects;
   if not, catch `Exception` and read `exc.result`. Before spawning, re-run the same root-owned-tree check as
   `_load_installed_core` over `/srv/jarvis/app` and `/srv/jarvis/app/core` so the child imports only root-owned
   source; the child itself runs as `jarvis`, which is how the daemon imports the same files.)
   Result: `trip = CONFIRMED` iff exit 0 and stdout `code == "TRIPPED"`; otherwise `UNCONFIRMED` with the code/exit.
   Writer journal shows `STATE-WRITER-TRIP peer_uid=<jarvis uid> ... code=TRIPPED`, DB `updated_by="jarvis-peer:interlock"`.
   Why this path: the writer admits only `reader_uid` and refuses uid 0 twice (`state_writer.py:1046`, `:589`);
   `SafetyReader._local_binding` requires `require_reader` (exact uid, no store gid, no caps) — a fresh `setuid` child
   from root with `extra_groups=[]` satisfies this (caps cleared on uid change from 0, no `SECBIT_KEEP_CAPS`).
   Rejected: root-direct `_trip_database`/`_trip_witness` or a child as `jarvis-state` (bypasses the single-writer
   rule and the writer latch/journal, PM (c)).
4. **Alert** — `deliver(event)` (unchanged transport contract) unless the transport is absent (§3.6).

Exit of `--alert`: 0 iff HALT CONFIRMED and RESTART_BLOCK CONFIRMED and TRIP CONFIRMED and alert DELIVERED; else 1
(the `jarvis-halt-alert@` unit ends `failed`, visible in `systemctl --failed`). The safety effect never depends on the
alert.

Journal lines (exact prefixes, one each, after the canonical event JSON line):
`JARVIS-INTERLOCK-HALT CONFIRMED|UNCONFIRMED`, `JARVIS-INTERLOCK-RESTART-BLOCK CONFIRMED|UNCONFIRMED`,
`JARVIS-INTERLOCK-TRIP CONFIRMED|UNCONFIRMED code=<code> exit=<n>`,
`JARVIS-INTERLOCK-ALERT DELIVERED|UNDELIVERED|NO_TRANSPORT`.
Event fields (canonical, in order): `time, invocation_id, unit, reason, class, service_result, exit_code, exit_status,
halt, restart_block, trip, trip_code, alert`.

### 3.6 Quarantine and alert transport

- **Quarantine (F4 witness rename): DROP.** Under v2 it is a root write into the writer's store that bypasses the
  writer and destroys the witness the writer needs for `SAFETY_STATUS`; its only purpose (a halt when HALT cannot be
  written) is better served by failing loudly. Also drop F2 (root `_trip_witness`) and F3 (`trip_database_as_daemon`).
  Delete functions `trip_database_as_daemon`, `quarantine`, `assert_refusal`; remove the `safety` and `F1-F4`
  vocabulary from death-check and README.
- **Alert transport.** `/etc/jarvis/alert-transport` root:root 0700 regular nlink 1, run with the canonical event on
  stdin, `timeout=20`, env `PATH=/usr/bin:/bin`, 3 attempts 30 s apart (unchanged). New: if `stat` raises
  `FileNotFoundError` the path is `NO_TRANSPORT`: no retries, journal line, exit 1 (fail closed for evidence: the unit
  fails; the safety effect (steps 1-3) already happened). A present but wrong-mode transport -> `UNDELIVERED`
  (refused, not executed). Stage 15 must decide whether a reviewed transport is mandatory before arming (Council Q-7).
  `jarvis-halt-alert@.service` `TimeoutStartSec=180s` still covers 30 s TRIP + 3x20 s + 2x30 s = 150 s.

### 3.7 OnFailure classification (`--alert`)

Inputs from systemd (root-set, not spoofable by `jarvis`): `MONITOR_UNIT`, `MONITOR_INVOCATION_ID`,
`MONITOR_SERVICE_RESULT`, `MONITOR_EXIT_CODE`, `MONITOR_EXIT_STATUS` (systemd >= 251; Ubuntu 24.04 ships 255; VM-proved
in A18i). Rule:

- Read the record (`records.read(RECORD, 256, uid=0, gid=0, mode=0o600)`).
- If `MONITOR_INVOCATION_ID` matches `[0-9a-f]{32}` AND the record is present AND (record == `RELEASED\n` OR record's
  `invocation_id != MONITOR_INVOCATION_ID`) AND the record read succeeded: **REFUSED_START** — the failed invocation
  never passed start mode, so its main process never ran (HALT refusal status 3, RESTART_BLOCK refusal status 4,
  start-mode refusal (which already ran `block_and_alert` itself), namespace setup failure such as `226/NAMESPACE`).
  Journal `JARVIS-INTERLOCK-REFUSED-START unit=<u> invocation=<id> result=<r> code=<c> status=<s>`; no flag write, no
  TRIP, no alert; exit 0.
- Record ABSENT (`FileNotFoundError`) and invocation id valid: also **REFUSED_START** (start mode cannot have
  passed without publishing a record).
- Everything else (record equals the invocation; record unreadable/invalid/wrong mode; env missing/malformed):
  **ABNORMAL** -> `block_and_alert("abnormal termination ...")`.

This removes any dependence on whether `RestartPreventExitStatus`/`MONITOR_EXIT_STATUS` reflect a pre-command or the
main process (the platform unit's own UNVERIFIED note) and on exit-code choices the daemon controls (a compromised
daemon exiting 3 after launch is still ABNORMAL).

---

## 4. RESTART_BLOCK check (reuse, confirmed)

Read `deploy/cp0708/jarvis-restart-block-check` (27 lines): requires euid 0; checks every component of
`/usr/local/libexec/jarvis-safety-maintenance` root-owned, not g/o-writable (file nlink 1); `runpy` loads the helper as
`_cp0708_installed` (its `_load_installed_core` validates `/srv/jarvis/app`, `/srv/jarvis/app/core` and the two source
files root-owned, not g/o-writable, nlink 1); then `pin_directory(binding.ANCHOR)` (`/etc/jarvis`, always
`same-as-root`) and `verified_flag(directory, "RESTART_BLOCK")` (root:root 0644, identity stable). It never calls
`load_binding()` and never touches the store: **layout-independent, confirmed** (also PM §1).

Required change (small, for attributable evidence): when the flag is present print
`JARVIS-RESTART-BLOCK-REFUSAL: /etc/jarvis/RESTART_BLOCK present` to stderr and return **4** (systemd shows
`status=4/NOPERMISSION`); absent -> 0; any exception -> the existing
`restart-block check refused: <type>: <msg>` line and return 1. Docstring "Root ExecStartPre restart-block check
(interlock v2)." No other change.

---

## 5. Enrollment C8(d): rule chosen

**Option U (recommended, simplest safe): C8(d) and `jarvis-safety-enroll` stay byte-identical.**
- `prepare`/`commit` keep refusing any interlock file, record or drop-in (fresh host). The interlock is installed only
  after enrollment, in new runbook Stage 9i, HALT asserted (§6.1). No enroll hash re-review; D-T9 interlock cases keep
  passing unchanged.
- `verify` (only legitimate post-writer use: authorized offline Stage 12 restore) also refuses while the interlock is
  installed. Stage 12 therefore gains a step: with HALT asserted, uninstall the interlock (§6.2, which archives the
  record to `/var/lib/jarvis-interlock/archive/last-invocation.<UTC>` so C8(d)'s exact path is absent), run `verify`,
  then reinstall (Stage 9i). After reinstall the record is absent, so the guarded unit cannot start until the HP
  release writes `RELEASED` again: a restore forces a fresh HP release, which is the desired property.
- C8(d) rationale text changes only (contract): "the interlock is installed after enrollment (Stage 9i) and must be
  absent while enrollment or `verify` runs".
- Not added to C8(d): `/var/lib/jarvis-clean-exit` and `jarvis-halt-alert@.service` file presence (C8(b) already
  inventories `jarvis-halt-alert@*` instances). Adding them would change enroll; a stray empty marker dir has no effect
  without the drop-in.

Option P (rejected, listed for Council): pin the reviewed v2 interlock SHA-256s inside enroll and allow them in
`verify`. Couples every interlock edit to an enroll re-review and the HELPER/D-T19 pins; no safety gain over U.

---

## 6. Install, uninstall and interactions

### 6.1 New runbook Stage 9i — RESTART INTERLOCK (after Stage 5b enrollment, 5c writer, Stage 9 unit install; HALT asserted)

Exact text to insert after Stage 9's F-A18 block:

```bash
# STAGE 9i - RESTART INTERLOCK v2 (layout v2). Root. HALT must be asserted for the whole stage.
set -euo pipefail
test "$(stat -c '%U:%G %a %h' /etc/jarvis/HALT)" = "root:root 644 1"
test "$(stat -c '%U:%G %a %h' /etc/jarvis/RESTART_BLOCK)" = "root:root 644 1"
test -f /etc/jarvis/INSTALLED                     # enrolled (Stage 5b) before any interlock file exists
systemctl is-active --quiet jarvis-platform.service && { echo 'STOP: platform active'; exit 1; }
# 0. Reviewed bytes: compare with the review record before copying.
sha256sum /srv/jarvis/app/deploy/cp0708/jarvis-restart-block-check /srv/jarvis/app/deploy/cp0708/jarvis-death-check \
          /srv/jarvis/app/deploy/cp0708/jarvis-halt-alert@.service /srv/jarvis/app/deploy/cp0708/10-cp0708-interlock.conf
# 1. Directories (F-A18 record dir must already be root:root 0700; never recreate, never touch its contents).
test -d /var/lib/jarvis-interlock && test ! -L /var/lib/jarvis-interlock
test "$(stat -c '%U:%G %a' /var/lib/jarvis-interlock)" = "root:root 700"
test ! -e /var/lib/jarvis-interlock/last-invocation   # fresh install: never released
test ! -e /var/lib/jarvis-clean-exit && test ! -L /var/lib/jarvis-clean-exit
install -d -o jarvis -g jarvis -m 0700 /var/lib/jarvis-clean-exit
# 2. Helpers (the maintenance helper is already at /usr/local/libexec from Stage 5b; verify, do not replace).
install -o root -g root -m 0755 /srv/jarvis/app/deploy/cp0708/jarvis-restart-block-check /usr/local/libexec/jarvis-restart-block-check
install -o root -g root -m 0755 /srv/jarvis/app/deploy/cp0708/jarvis-death-check /usr/local/libexec/jarvis-death-check
# 3. Units.
install -o root -g root -m 0644 /srv/jarvis/app/deploy/cp0708/jarvis-halt-alert@.service /etc/systemd/system/jarvis-halt-alert@.service
install -d -o root -g root -m 0755 /etc/systemd/system/jarvis-platform.service.d
install -o root -g root -m 0644 /srv/jarvis/app/deploy/cp0708/10-cp0708-interlock.conf /etc/systemd/system/jarvis-platform.service.d/10-cp0708-interlock.conf
systemctl daemon-reload
systemd-analyze verify jarvis-platform.service jarvis-halt-alert@jarvis-platform.service.service
# 4. Effective configuration (order matters: HALT line first).
systemctl show -p ExecStartPre -p Restart -p OnFailure -p Environment -p ReadWritePaths jarvis-platform.service
stat -c '%U:%G %a %h %n' /usr/local/libexec/jarvis-restart-block-check /usr/local/libexec/jarvis-death-check \
     /etc/systemd/system/jarvis-halt-alert@.service /etc/systemd/system/jarvis-platform.service.d/10-cp0708-interlock.conf \
     /var/lib/jarvis-clean-exit
# Nothing is enabled or started here. RESTART_BLOCK and HALT stay.
```

Expected: `ExecStartPre` lists, in order, `/bin/sh -c 'if test -f /etc/jarvis/HALT...'`,
`+/usr/local/libexec/jarvis-restart-block-check`, `+/usr/local/libexec/jarvis-death-check`; `Restart=no`;
`OnFailure=jarvis-halt-alert@jarvis-platform.service.service`; `Environment=JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-clean-exit`.

### 6.2 Uninstall (HALT asserted; used before Stage 12 `verify`, or to retire)

```bash
set -euo pipefail
test "$(stat -c '%U:%G %a %h' /etc/jarvis/HALT)" = "root:root 644 1"
systemctl stop jarvis-platform.service || true; systemctl reset-failed jarvis-platform.service || true
systemctl is-active --quiet jarvis-platform.service && { echo 'STOP: platform still active'; exit 1; }
for u in $(systemctl list-units --all --plain --no-legend --full -- 'jarvis-halt-alert@*' | awk '{print $1}'); do
  test "$(systemctl show -p ActiveState --value "$u")" != activating || { echo "STOP: $u running"; exit 1; }
done
rm -f -- /etc/systemd/system/jarvis-platform.service.d/10-cp0708-interlock.conf
rmdir --ignore-fail-on-non-empty /etc/systemd/system/jarvis-platform.service.d
rm -f -- /etc/systemd/system/jarvis-halt-alert@.service /usr/local/libexec/jarvis-death-check /usr/local/libexec/jarvis-restart-block-check
if [ -e /var/lib/jarvis-interlock/last-invocation ]; then
  install -d -o root -g root -m 0700 /var/lib/jarvis-interlock/archive
  mv -n -- /var/lib/jarvis-interlock/last-invocation "/var/lib/jarvis-interlock/archive/last-invocation.$(date -u +%Y%m%dT%H%M%SZ)"
fi
ls -la /var/lib/jarvis-clean-exit    # record contents (evidence); leave the directory and any marker in place
systemctl daemon-reload
```
HALT and RESTART_BLOCK are never touched by uninstall. Leftover marker files are evidence; Stage 9i refuses to
reinstall over a non-empty marker dir only via start-mode (RELEASED requires an empty dir) — the HP release
procedure clears it explicitly (§6.7).

### 6.3 Drop-in (exact proposed bytes) `deploy/cp0708/10-cp0708-interlock.conf`

```ini
# JARVIS restart interlock v2 (layout v2, manifest protocol 2). Guarded unit: jarvis-platform.service (G5).
# Install path: /etc/systemd/system/jarvis-platform.service.d/10-cp0708-interlock.conf root:root 0644 (Stage 9i).
# Installed only after enrollment, with HALT asserted. jarvis-safety-enroll refuses while it is installed (C8(d)).
# Drop-in ExecStartPre lines run AFTER the unit's own HALT refusal, so HALT (status 3) always wins.
[Unit]
OnFailure=jarvis-halt-alert@%n.service

[Service]
Restart=no
Environment=JARVIS_CLEAN_EXIT_DIR=/var/lib/jarvis-clean-exit
ReadWritePaths=/var/lib/jarvis-clean-exit
ExecStartPre=+/usr/local/libexec/jarvis-restart-block-check
ExecStartPre=+/usr/local/libexec/jarvis-death-check
```

`RestartPreventExitStatus=78` (draft) is removed: with `Restart=no` it is moot; the unit's own
`RestartPreventExitStatus=2 3 64 78` stays (unit of record unchanged, runbook byte-sync test unchanged).

### 6.4 Alert unit (exact proposed bytes) `deploy/cp0708/jarvis-halt-alert@.service`

```ini
# JARVIS restart interlock v2: OnFailure handler for %I (G5: jarvis-platform.service). Root oneshot. Never enable.
# Install path: /etc/systemd/system/jarvis-halt-alert@.service root:root 0644 (Stage 9i).
# A start refused before the main process ran is journalled only (REFUSED_START). Any other failure asserts HALT
# and RESTART_BLOCK (create-if-absent, never removes), TRIPs via the state writer as the manifest reader, then alerts.
[Unit]
Description=JARVIS interlock failure handler for %I
After=jarvis-state-writer.socket
Wants=jarvis-state-writer.socket

[Service]
Type=oneshot
ExecStart=/usr/local/libexec/jarvis-death-check --alert
TimeoutStartSec=180s
UMask=0077
PrivateTmp=yes
ProtectHome=yes
ProtectSystem=strict
ReadWritePaths=/etc/jarvis /var/lib/jarvis-interlock
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
LockPersonality=yes
RestrictSUIDSGID=yes
```

(No `NoNewPrivileges`-sensitive operation: dropping uid from root is allowed under NNP; NNP omitted only so the alert
transport, a separately reviewed root program, is not constrained by this design. `RestrictAddressFamilies` omitted for
the same reason. `Wants=jarvis-state-writer.socket` re-creates the socket if it was stopped, so the TRIP leg has a
listener; it never starts the platform. If the operator has masked the writer socket (Stage 12 inhibit), `Wants=`
fails silently and the TRIP leg reports UNCONFIRMED: an inhibit is never overridden. Council Q-8.)

### 6.5 Interactions

| Situation | Behaviour |
|---|---|
| HALT present, start requested | Unit HALT line exits 3 (`JARVIS-HALT-REFUSAL`); interlock pre-commands do not run; OnFailure -> REFUSED_START (record absent or other invocation), exit 0; HALT/RESTART_BLOCK unchanged; no TRIP. |
| HALT absent, RESTART_BLOCK present | restart-block-check exits 4 (`JARVIS-RESTART-BLOCK-REFUSAL`); death-check not run; OnFailure -> REFUSED_START; nothing written. |
| restart-block-check cannot verify (helper tree tampered, anchor ACL, mount) | exit 1, refusal line; start refused; OnFailure REFUSED_START (no record match). Fail closed. |
| Both flags absent, record absent | death-check start mode refuses (unknown state) -> HALT + RESTART_BLOCK + TRIP + alert, exit 1; OnFailure then sees REFUSED_START (record still absent) -> no double trip. |
| Normal released start | marker == record -> consumed; record := this invocation; main starts. |
| Orderly `systemctl stop` | SIGTERM -> `d.run` returns -> marker written -> exit 0 -> unit inactive; no OnFailure. |
| Stop timeout -> SIGKILL, OOM, crash, exit != 0 | unit `failed` -> OnFailure -> record == invocation -> ABNORMAL -> HALT, RESTART_BLOCK, TRIP, alert. |
| Exit 0 without marker | no OnFailure; next start: start-mode refusal -> same sequence. |
| State writer down, socket present | socket activation starts the writer (no HALT pre-check by design); TRIP served. |
| Writer socket stopped (`RemoveOnStop=yes` removed `/run/jarvis-state/*.sock`) | alert unit `Wants=` the socket -> systemd re-listens; if that fails the client raises `SOCKET_PATH`/`CONNECT` -> `trip=UNCONFIRMED`; HALT + RESTART_BLOCK still CONFIRMED; exit 1. |
| Writer latched (earlier TRIP) | TRIP still accepted and recorded (`KillSwitch.trip` on an already latched process persists again); `code` reported as returned. |
| Writer refuses startup (manifest/AppArmor) | `trip=UNCONFIRMED`; HALT holds. |
| Platform `Restart=on-failure` / `RestartPreventExitStatus` | overridden to `Restart=no`; abnormal death never auto-restarts; `OnFailure` fires on every failed start (systemd enters `failed` directly with `Restart=no`). |
| Reboot / shutdown | platform stops (orderly, marker) before the writer (`After=jarvis-state-writer.socket` reverses at shutdown); next boot start consumes the old-boot marker (record holds the old boot_id). Power loss -> start refusal at next boot (G-4), by design. |
| Platform enabled at boot while RESTART_BLOCK present | refused every boot, REFUSED_START each time; no trip. |

### 6.6 State writer death (PM (d))

The writer keeps `Restart=on-failure` and gets no interlock: it must serve TRIP while halted. TRIP effects are durable
(DB + witness TRIPPED; HALT asserted by root in our path), so a writer restart clears only its in-process latch, not the
trip. While the platform runs, a dead writer makes every state call fail closed in the daemon. Whether a writer
abnormal death should also assert HALT is a separate question (Council Q-10); not designed in here.

### 6.7 HP release (not part of this build; recorded for completeness)

Stage 15 (HP-only, separately decided): with the platform stopped and HALT removed by the owner per Stage 15, (1)
verify `/var/lib/jarvis-clean-exit` empty (archive any leftover to `/var/lib/jarvis-interlock/archive/` as root);
(2) publish `/var/lib/jarvis-interlock/last-invocation` = `RELEASED\n` root:root 0600 (helper `records.publish`);
(3) remove RESTART_BLOCK. No command is built now (contract: "the HP-only P4/C4 release has no command"). V9 does
NOT release RESTART_BLOCK.

---

## 7. Confinement and AppArmor

- `ExecStartPre=+` runs as root with full privileges in the host mount namespace (systemd `+` prefix: `User=`,
  capability and namespace settings of the unit are not applied), so the pre-checks see the real `/etc/jarvis`,
  `/var/lib` and write the record; the platform's `ProtectSystem=strict` sandbox is untouched for the main process.
- The alert unit is a separate root oneshot (§6.4) with write access only to `/etc/jarvis` and
  `/var/lib/jarvis-interlock`.
- The TRIP child runs as `jarvis` (reader), unconfined like any `jarvis` client; it does not run as `jarvis-state`, so
  the `jarvis-state` AppArmor profile and the tripwire classifier are unaffected (no new DENIED census entries).
  The writer itself handles the TRIP under its unchanged profile (TRIP is an existing verb on `control.sock`).
- No AppArmor profile is added for the helpers (root helpers, same status as `jarvis-safety-enroll`).
- `ReadWritePaths=/var/lib/jarvis-clean-exit` is the only new main-process write path.

---

## 8. Code changes and tests

### 8.1 Files and functions (fixer work list, ~2-3 h)

| File | Change |
|---|---|
| `deploy/cp0708/jarvis-death-check` | Rewrite per §3.4-3.7. Keep: shebang `#!/usr/bin/python3 -I`, `load_maintenance`, `invocation`, `consume_marker` structure, record publish, `deliver`, retry policy. Remove: `MARKER_DIR=/srv/jarvis/data`, `write_clean_marker`, `trip_database_as_daemon`, `quarantine`, `assert_refusal`, the `safety` global. Add: `require_v2(current)`, `reader_identity(current)`, `open_marker_dir(current, reader)` (contextmanager), `read_marker(...)`, `classify_failure(record_raw, environ)` -> `"REFUSED_START"|"ABNORMAL"`, `trip_via_writer(current, reader, reason)`, `TRIP_CHILD`, `alert_transport_present()`; new `block_and_alert` order HALT, RESTART_BLOCK, TRIP, alert; new journal lines; `main()` modes: no args (start), `--alert`. Constants: `RECORD_DIR`, `RECORD`, `MARKER_PARENT=Path("/var/lib")`, `MARKER_DIRNAME="jarvis-clean-exit"`, `MARKER="marker"`, `MARKER_FIELDS`, `RECORD_FIELDS`, `BOOT`. Update `tests/test_cp0708_enroll.py:38-39` `DEATH_CHECK_LF_SHA256` after review. |
| `deploy/cp0708/jarvis-restart-block-check` | §4: refusal line + exit 4. |
| `deploy/cp0708/10-cp0708-interlock.conf` | §6.3 exact bytes. |
| `deploy/cp0708/jarvis-halt-alert@.service` | §6.4 exact bytes. |
| `deploy/cp0708/README.md` | Replace "Layout v2 incompatibility" with "Interlock v2 (layout v2)" section: G5 unit, paths table §3.1, install-after-enrollment rule, F2-F4 dropped, release outline; drop `jarvis-daemon.service` mention; update `:77-81`, `:162-172`. Keep the sentence that `jarvis-safety-enroll` refuses while any interlock file is installed (test `:1291-1294` adjusted to the new heading). |
| `core/interlock_marker.py` (NEW) | §3.3. |
| `jarvis_platform/__main__.py` | §3.3 hook (import `core.interlock_marker` lazily inside the `daemon` branch). |
| `tests/_cp0708_service_worker.py` | Replace `_clean_marker_writer` / emulated-clean with an emulated reader-side marker writer (`core.interlock_marker`); keep `setup_enrollment(protocol=2)`, `setup_reader`. |
| `tests/test_cp0708_interlock.py` | Rework fixture `state` to protocol 2 (marker dir = tmp `jarvis-clean-exit`, owner emulated via the `TestDirectory`/`test_pin` doubles); replace F2-F4 parametrization with I2 tests below. Mount/ACL tests unchanged. |
| `tests/test_cp0708_enroll.py` | D-T27 rewritten (I2-T20); DEATH_CHECK pin updated; D-T9 unchanged; README test text updated. |
| `tests/test_interlock_marker.py` (NEW), `tests/platform/test_main_clean_exit.py` (NEW) | I2-T16/T17. |
| `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` | Stage 5b `:637-640` wording ("install no interlock before enrollment; Stage 9i installs it after"); new Stage 9i (§6.1); Stage 12 uninstall/reinstall around `verify` (§5); Stage 13 test list adds the interlock refusal test; Stage 15 release outline (§6.7). Not DEPLOY-SYNC'd (cp0708 files are not mirrored, PM §4), so `test_no_unmirrored_files_in_deploy_dirs` is unaffected; do NOT put any interlock file under `deploy/state/` or `deploy/systemd/`. |
| unchanged by design | `deploy/cp0708/jarvis-safety-maintenance`, `jarvis-safety-enroll`, `core/safety.py`, `core/safety_binding.py`, `core/state_writer.py`, `core/state_protocol.py`, `core/state_client.py`, `core/safety_reader.py`, `deploy/state/*`, `deploy/apparmor/jarvis-state`, `deploy/systemd/jarvis-platform.service` (unit of record, byte-sync). HELPER/KERNEL pins unchanged. |

### 8.2 Hermetic tests (W = runs on Windows+Linux with emulated policy, L = Linux non-root, LR = Linux root, disposable tmp anchor, never `/etc/jarvis`)

| ID | Test | Tag | Pass |
|---|---|---|---|
| I2-T1 | restart-block-check: absent -> 0; present -> 4 + exact line; 0600 partial flag -> 1 + `restart-block check refused`; non-root -> 1 | W | as stated |
| I2-T2 | start mode, record `RELEASED\n`, empty marker dir -> record published with current IDs, exit 0 | W | bytes equal canonical |
| I2-T3 | start mode, record = prev, marker = {prev, NONE} -> marker unlinked, dir empty, record = current, exit 0 | W | |
| I2-T4 | start mode, record present, marker missing -> exit 1; HALT asserted, RESTART_BLOCK asserted, TRIP child invoked once, alert attempted; order exactly HALT, RESTART_BLOCK, TRIP, alert | W | spy order |
| I2-T5 | marker stale (other invocation / other boot / trip_state != NONE / extra field / non-canonical) -> refusal; marker kept | W | |
| I2-T6 | marker dir: symlink, wrong uid, wrong gid, mode 0750/0701, ACL, foreign mount, extra entry, `marker.tmp` leftover, RELEASED with non-empty dir -> refusal | W (emulated) + L (real modes as non-root on tmp dir owned by the test user) | |
| I2-T7 | marker file: symlink, FIFO, hardlink (nlink 2), mode 0640, size 257, ACL -> refusal; never followed | W/L | |
| I2-T8 | record absent (never released) -> start refusal; record wrong mode/owner -> refusal | W | |
| I2-T9 | `--alert`, MONITOR_INVOCATION_ID != record / record RELEASED / record absent -> REFUSED_START line, no `assert_flag`, no TRIP, no deliver, exit 0 | W | spies untouched |
| I2-T10 | `--alert`, MONITOR_INVOCATION_ID == record -> ABNORMAL; TRIP child argv exactly `["/usr/bin/python3","-I","-B","-S","-c",TRIP_CHILD]`, `user=reader_uid`, `group=reader_gid`, `extra_groups=[]`, env exactly `{"PATH":"/usr/bin:/bin"}`, stdin `{"by":"interlock","reason":...}`; journal lines exact | W | |
| I2-T11 | `--alert` with env missing/malformed, or record unreadable -> ABNORMAL | W | |
| I2-T12 | TRIP child exit 1 / timeout / non-JSON -> `trip=UNCONFIRMED`, HALT and RESTART_BLOCK still CONFIRMED, exit 1 | W | |
| I2-T13 | transport absent -> `NO_TRANSPORT`, zero sleeps, exit 1; transport failing -> exactly 3 attempts, 2 sleeps of 30 s (patched), `UNDELIVERED` | W | |
| I2-T14 | HALT assert fails -> RESTART_BLOCK, TRIP, alert still attempted; event `halt=UNCONFIRMED`; exit 1 | W | |
| I2-T15 | static: death-check source contains no `/srv/jarvis/data`, `_trip_database`, `_trip_witness`, `quarantine`, `setuid(`, `KillSwitch`; requires protocol 2 (protocol-1 manifest -> refusal, alert) | W | AST/grep |
| I2-T16 | `core.interlock_marker`: env unset -> `marker_required()` False; env != MARKER_DIR -> MarkerError; writes canonical bytes 0600 via tmp+rename; refuses existing marker/tmp, wrong dir owner/mode, invalid INVOCATION_ID/boot_id, trip_state != NONE | W/L | |
| I2-T17 | platform `main(["daemon"])` with daemon stubbed: orderly unlatched stop + env -> marker written, rc 0; latched -> rc 1, no marker; write error -> rc 1; env unset -> rc 0, no marker call | W | |
| I2-T18 | drop-in and alert unit exact bytes == §6.3/§6.4; drop-in has no `RestartPreventExitStatus`; `ExecStartPre` order restart-block before death-check | W | golden |
| I2-T19 | `systemd-analyze verify` of the platform unit + drop-in + alert template in a tmp unit dir (skip if no systemd) | L | clean |
| I2-T20 | D-T27 rewritten: protocol-2 enrollment, marker dir emulated `reader:reader 0700` -> start mode passes on RELEASED and on a valid marker; protocol-1 control now refuses with "requires manifest protocol 2" | W | |
| I2-T21 | enroll C8(d) unchanged: existing D-T9 interlock cases still refuse; plus a case with the v2 drop-in bytes installed -> refusal (proves Option U) | W | |
| I2-T22 | record publish after a crash between marker unlink and record publish (draft `test_interruption_after_marker_consumption_refuses_next_start`) -> next start refuses | W | kept |
| LR-1 | real root on Linux, tmp root-owned tree, real `chown` of the marker dir to a throwaway uid: real `O_NOFOLLOW`/`dir_fd` reads, symlink swap race (thread replaces `marker` with a symlink to a root file between listdir and open) -> refusal, root file unchanged | LR | |
| LR-2 | real `subprocess.run(user=, group=, extra_groups=[])` child prints `os.getresuid()`, `os.getgroups()`, `/proc/self/status` CapEff/CapPrm -> `(reader,)*3`, `[]`, `0000000000000000` | LR | `require_reader` would pass |
| LR-3 | real `assert_flag` on a tmp anchor (monkeypatched `binding.ANCHOR`): create-if-absent, never replace existing bytes, 0644 root | LR | |

Linux root tests run only under the A7 conditions (Council D-1: disposable VM, recorded commit, CQ-11 command form),
never on the WSL2 host.

---

## 9. VM proof steps

### 9.1 Clone A (HALT asserted throughout; RESTART_BLOCK never removed)

Insert after A27 (trip is last today; the interlock's TRIP must not precede A24-A27) and before A28/A29, as **A27i**,
so earlier steps keep their ACTIVE/ARMED expectations. A27 already trips via `SafetyReader`, so A27i's TRIP
expectations are "accepted and recorded again" (epoch unchanged, second `STATE-WRITER-TRIP` line). If the Council
prefers an untripped writer for A27i, swap: A27i before A27 (Council Q-11).

| Step | Action | Expected / evidence |
|---|---|---|
| A27i-0 | Stage 9i text verbatim (§6.1) | all `test` lines pass; hashes == review record; `systemd-analyze verify` clean; ExecStartPre order HALT, restart-block, death-check; `Restart=no`; OnFailure set |
| A27i-1 | `systemctl start jarvis-platform.service` (HALT present) | rc != 0; journal `JARVIS-HALT-REFUSAL`; `ExecStartPre` status=3 captured before cleanup; NO `JARVIS-RESTART-BLOCK-REFUSAL` line (interlock pre-commands did not run); `jarvis-halt-alert@jarvis-platform.service.service` ran: `JARVIS-INTERLOCK-REFUSED-START ... status=3`, Result=success; HALT and RESTART_BLOCK SHA-256 unchanged; no new `STATE-WRITER-TRIP`; record absent; then `reset-failed` |
| A27i-2 | RESTART_BLOCK refusal without removing HALT: install proof-only unit `jarvis-interlock-probe.service` (`User=jarvis`, `ExecStart=/srv/jarvis/venv/bin/python -B /opt/b6r1proof/probe_daemon.py`, no HALT line) with the **identical** drop-in bytes in `jarvis-interlock-probe.service.d/`; `systemctl start` | `JARVIS-RESTART-BLOCK-REFUSAL: /etc/jarvis/RESTART_BLOCK present`, ExecStartPre status=4; death-check not run; alert unit REFUSED_START; flags unchanged |
| A27i-3 | Start-mode refusal (unknown state): proof-only drop-in variant `jarvis-interlock-probe.service.d/10-cp0708-interlock.conf` with the restart-block line removed (all other bytes identical; recorded hash); record absent; `systemctl start` probe | death-check exit 1, journal `JARVIS-INTERLOCK-REFUSAL` + event; HALT CONFIRMED (pre-existing, re-verified, SHA unchanged); RESTART_BLOCK CONFIRMED (SHA == R0); writer journal `STATE-WRITER-TRIP peer_uid=<jarvis> ... code=TRIPPED`; `SAFETY_STATUS` db/witness TRIPPED; `JARVIS-INTERLOCK-ALERT NO_TRANSPORT`; main process never ran |
| A27i-4 | Clean cycle: root publishes `RELEASED\n` to the record (proof step; not HALT/RESTART_BLOCK); start probe (variant drop-in); `systemctl stop` probe; start again; stop again | 1st start: record = invocation 1, dir empty; stop: probe writes marker via `core.interlock_marker` (journal `JARVIS-CLEAN-EXIT-MARKER: written`), unit inactive, no alert unit run; 2nd start: marker consumed, record = invocation 2, no TRIP line; stop clean |
| A27i-5 | Abnormal death: start probe; `systemctl kill -s KILL jarvis-interlock-probe.service` | unit failed (Result=signal); alert unit ran ABNORMAL: HALT CONFIRMED, RESTART_BLOCK CONFIRMED, `STATE-WRITER-TRIP peer_uid=<jarvis>` + `JARVIS-INTERLOCK-TRIP CONFIRMED code=TRIPPED`, `NO_TRANSPORT`; alert unit Result=exit-code (exit 1 by NO_TRANSPORT rule); next start refused (record = killed invocation, no marker) |
| A27i-6 | Exit-0-without-marker: probe variant exits 0 on SIGTERM without writing the marker (`probe_daemon.py --no-marker`); stop; start | stop: no OnFailure; start: start-mode refusal -> same sequence as A27i-3 |
| A27i-7 | Writer socket stopped: `systemctl stop jarvis-state-writer.socket jarvis-state-writer.service`; repeat A27i-5 | alert unit's `Wants=` re-listens the socket and TRIP succeeds, OR (if not) `trip=UNCONFIRMED` with HALT/RESTART_BLOCK CONFIRMED; record which; restart writer socket afterwards |
| A27i-8 | MONITOR_* evidence: `systemctl show-environment` is not enough — the alert event JSON records `invocation_id`, `service_result`, `exit_code`, `exit_status` for A27i-1/2/5 | values match `systemctl show -p InvocationID,Result` captured before cleanup |
| A27i-9 | Uninstall (§6.2) then `jarvis-safety-enroll verify` | uninstall leaves HALT/RESTART_BLOCK SHA unchanged; record archived; `verify` result as A13 shape for C8(d) (exit 0 if every other condition holds; any interlock leftover -> exit 1 naming it) |

`probe_daemon.py` (kit, proof-only): runs as `jarvis`, installs a SIGTERM handler, sleeps; on SIGTERM calls
`core.interlock_marker.write_clean_exit_marker()` (unless `--no-marker`) and exits 0. Proof-only units and drop-in
variants are deleted in A27i-9 and listed in A29 evidence.

### 9.2 Clone B (V9) changes

- **V9-1**: additionally install the platform unit (Stage 9 text, not enabled), provision `/srv/jarvis-repos` and
  `/var/lib/jarvis-interlock` exactly as A18/F-A18, and run Stage 9i (§6.1) with HALT asserted. Expected: as A27i-0.
- **V9-3-interlock** (replaces the UNVERIFIED verdict line in `v9-03-release.sh:58-60`; runs after
  `V9-3-RESTART_BLOCK PASS`, before V9-4; HALT is absent here and is NOT touched):
  ```bash
  t=$(date +%s); sleep 1
  rec systemctl start jarvis-platform.service; st=$REC_RC; sleep 2
  rec systemctl show -p ExecStartPre -p Result -p ActiveState -p ExecMainPID -p InvocationID jarvis-platform.service
  cp "$REC_O" "$OUT/V9-3-interlock.status"
  jctl_since "$t" -u jarvis-platform.service -u 'jarvis-halt-alert@*' >"$OUT/V9-3-interlock.journal" 2>&1 || true
  wj_since "$t" >"$OUT/V9-3-interlock.writer" 2>&1 || true
  check V9-3-interlock-rc "start refused rc=$st" test "$st" != 0
  check V9-3-interlock-line "JARVIS-RESTART-BLOCK-REFUSAL" grep -q 'JARVIS-RESTART-BLOCK-REFUSAL: /etc/jarvis/RESTART_BLOCK present' "$OUT/V9-3-interlock.journal"
  check V9-3-interlock-status4 "ExecStartPre status=4" grep -Eq 'status=4(/|[^0-9]|$)' "$OUT/V9-3-interlock.status"
  check V9-3-interlock-nohalt-line "HALT check passed (no JARVIS-HALT-REFUSAL)" bash -c "! grep -q JARVIS-HALT-REFUSAL '$OUT/V9-3-interlock.journal'"
  check V9-3-interlock-mainpid "main process never ran (ExecMainPID=0)" grep -qx 'ExecMainPID=0' "$OUT/V9-3-interlock.status"
  check V9-3-interlock-refused-start "alert unit REFUSED_START" grep -q 'JARVIS-INTERLOCK-REFUSED-START' "$OUT/V9-3-interlock.journal"
  check V9-3-interlock-notrip "no STATE-WRITER-TRIP" bash -c "! grep -q '^STATE-WRITER-TRIP ' '$OUT/V9-3-interlock.writer'"
  check V9-3-interlock-halt-absent "HALT still absent (interlock never asserts on REFUSED_START)" test ! -e "$HALT"
  check V9-3-interlock-rb "RESTART_BLOCK == R0" test "$(rb_sha)" = "$R0"
  rec systemctl reset-failed jarvis-platform.service
  [ "$FAILED" = 0 ] || stop_now V9-3-interlock "RESTART_BLOCK service enforcement not proven"
  ```
  Verdict: `V9-3-interlock PASS "RESTART_BLOCK blocked start of jarvis-platform.service after release (status 4)"`.
  If the interlock mistakenly asserted HALT, V9-4 would fail and the trap path still re-asserts HALT — fail safe.
- V9-8 additionally: `systemctl start jarvis-platform.service` -> HALT refusal status 3 wins (HALT re-asserted),
  REFUSED_START, RESTART_BLOCK == R0.
- HALT removal stays confined to `v9-03-release.sh` (`rec rm -- "$HALT"`); no other script removes HALT or
  RESTART_BLOCK; the interlock only creates flags.

---

## 10. Contract amendment text (r3.0)

- **§0 CQ-4 row (condition)**: replace "interlock enforcement UNVERIFIED" with "RESTART_BLOCK service enforcement on
  `jarvis-platform.service` proven at V9-3-interlock (interlock v2 installed at V9-1, start refused with status 4,
  no TRIP, HALT untouched); UNVERIFIED if V9-3-interlock is not PASS".
- **§0 R-17 (r3.0)**: "cp0708 interlock v2 (Owner Decision 58): guarded unit `jarvis-platform.service` (G5, Council
  ruling <id>); marker `/var/lib/jarvis-clean-exit/marker` (`jarvis:jarvis`, dir 0700, file 0600, daemon-written after
  an orderly unlatched stop); root record `/var/lib/jarvis-interlock/last-invocation` (unchanged); death paths: root
  HALT, root RESTART_BLOCK, writer TRIP from a reader-uid child, alert; F2-F4 dropped; installed only after
  enrollment (Stage 9i) with HALT asserted; enrollment and `verify` refuse while installed (C8(d) unchanged)." Last
  columns: "Not weakened; installed after enrollment." | "yes (Council)".
- **§2 W21 (r3.0)**: writer column "root (flags, record, marker unlink); reader uid via writer TRIP; daemon (marker)";
  state column "HALT, RESTART_BLOCK, record; safety DB/witness only through the writer's TRIP"; text: "Interlock v2
  per DESIGN-interlock-v2 §3; no direct store access; `RESTART_BLOCK` service enforcement proven only by A27i and
  V9-3-interlock".
- **§4.4 C8(d)**: keep the check text; replace the parenthesis with "(the interlock is installed only after
  enrollment, runbook Stage 9i; `verify` in Stage 12 runs only after the interlock uninstall of Stage 12, which
  archives the record)".
- **§7.2**: add rows A27i-0..A27i-9 (§9.1) and the proof-only probe unit/drop-in variant; A29 lists their removal.
- **§7.3**: V9-1 adds Stage 9 platform unit + Stage 9i; V9-3 expected column replaces "restart-interlock service
  enforcement recorded UNVERIFIED (interlock not installed)" with "V9-3-interlock PASS (§9.2 checks)"; V9-8 adds the
  platform HALT-refusal check.
- **§9.2 item 5**: replace "`RESTART_BLOCK` service enforcement unverified (interlock not installed)" with
  "`RESTART_BLOCK` service enforcement covers `jarvis-platform.service` only, proven on disposable clones; alert
  delivery off-host unproven without a reviewed transport (N-4)".
- **§9.2 item 13**: replace with "(r3.0) Interlock v2 residuals: N-1..N-8 of DESIGN-interlock-v2 §1.2; power loss
  blocks the daemon until HP release (by design); single-unit record; writer death is not interlock-guarded (§6.6)."
- **§6 WP list**: new WP-I (interlock v2) owning §8.1 rows; WP-D unchanged (no enroll change).

### 10.1 Residual risks after the amendment

R-a compromised daemon can exit "clean" (N-2). R-b alert off-host unproven (N-4). R-c TRIP leg depends on writer
availability (N-5), HALT covers. R-d `+` pre-commands and `OnFailure` environment semantics proven on one systemd
version (255) only. R-e the probe unit, not the real platform main process, carries the abnormal-death proof on
Clone A (HALT forbids starting the real unit). R-f the root helpers trust `/srv/jarvis/app` ownership checks (same as
today). R-g a power loss leaves the daemon blocked until an HP release (availability cost accepted). R-h halted runs
end with exit 1 -> a re-TRIP is recorded (noise, not unsafety).

---

### 10.2 Port-map traceability (Director facts PM (a)-(e))

| PM fact | Where handled |
|---|---|
| (a) writer refuses uid 0 (`state_writer.py:1046`, `:589`), admits only `reader_uid` | §3.5 step 3: fresh `subprocess.run(user=reader, group=reader gid, extra_groups=[])` child calling `SafetyReader.trip` (`safety_reader.py:276-330`); LR-2 proves resuid/groups/caps; A27i-3/5 prove `STATE-WRITER-TRIP peer_uid=<jarvis>` |
| (b) root validated loader loads only `safety_binding` + `safety`; `state_client` needs `state_protocol`, `autonomy`, `idempotency` | Loader NOT extended (HELPER pin unchanged). The child is a new `jarvis` interpreter importing from the root-owned `/srv/jarvis/app` exactly as the daemon does; root re-checks tree ownership before spawning (§3.5) |
| (c) direct SQLite/witness writes as `jarvis-state` bypass the single-writer rule | F2/F3/F4 dropped (§3.6); I2-T15 forbids `_trip_database`, `_trip_witness`, `quarantine`, `setuid(` in death-check |
| (d) writer `Restart=on-failure`, no interlock; TRIP latches the writer for life | §2.1 (writer not guarded: circular), §6.5 rows (latched writer still records TRIP), §6.6 (durable DB/witness/HALT survive a writer restart), Council Q-10 |
| (e) hash pins and deploy-dir mirror tests | §8.1: DEATH_CHECK pin updated after review; HELPER/KERNEL pins untouched (no change to maintenance, `safety.py`, `safety_binding.py`); all interlock files stay in non-mirrored `deploy/cp0708/`; platform unit of record and its runbook byte-sync untouched; D-T27 rewritten (I2-T20); D-T9 unchanged (I2-T21) |
| PM §1 `write_clean_marker` uses `switch._current_binding()` (absent on SafetyReader) and chowns to jarvis-state | Replaced by `core/interlock_marker.py` (no `KillSwitch`/`SafetyReader` internals; owner = the writing `jarvis` process itself) |
| PM §2 `test_ordered_halt_fallback_and_fresh_launcher[HALT,F2,F3,F4,...]`, `test_exit_78_has_no_clean_marker` | Replaced by I2-T4/T12/T14 (order HALT, RESTART_BLOCK, TRIP, alert) and I2-T16/T17 (marker writer); `_fresh()`==78 contract for `KillSwitch` callers is unaffected (the platform is a reader; exit 78 path unchanged) |

## 11. Open questions for the Council

1. **G5**: guard exactly `jarvis-platform.service` (recommended) — or also another unit? Confirm retiring the name
   `jarvis-daemon.service`.
2. Trip order: root HALT first, then RESTART_BLOCK, then writer TRIP from a reader-uid child (recommended). Accept the
   root-direct HALT (tripwire precedent) and the reader-uid child as the only TRIP route?
3. Drop F2/F3/F4 (root witness trip, DB trip as `jarvis-state`, witness quarantine) under v2 (recommended)?
4. Marker location `/var/lib/jarvis-clean-exit` (`jarvis:jarvis 0700`) daemon-written, vs a new writer verb
   (rejected). Accept that the marker is non-safety state (N-2)?
5. C8(d) Option U (enroll unchanged, uninstall before Stage 12 `verify`) vs Option P (pinned hashes in enroll).
6. A run that saw a halt (daemon latched) ends with exit 1 and a re-TRIP, forcing an HP release before restart.
   Accept, or allow a `trip_state="HALTED"` marker that still refuses but without the TRIP?
7. Alert transport: is `NO_TRANSPORT` (journal + failed unit) acceptable for Clone A/V9 and pre-arming, and must a
   reviewed transport exist before Stage 15?
8. Alert unit sandbox (§6.4) and `Wants=jarvis-state-writer.socket`: accept, or require NNP/`RestrictAddressFamilies`
   once a transport is chosen?
9. Single-unit record: accept (one guarded unit)?
10. Writer abnormal death: out of scope here (§6.6) or a follow-up design?
11. Clone A placement: A27i after A27 (writer already tripped) vs before A27; and acceptance of the proof-only probe
    unit + drop-in variant without the restart-block line as evidence for death detection under HALT.
12. `Restart=no` override of the platform's `Restart=on-failure` (Owner Decision 44 says "a crash (exit 1) is still
    restarted"): accept as an interlock-installed override, or keep `on-failure` and rely on the start-mode refusal at
    restart (more moving parts, OnFailure timing ambiguities)? This needs an owner decision because it overrides
    Decision 44 behaviour.
13. Exit status 4 for the RESTART_BLOCK refusal (distinct from HALT 3 and check error 1): accept?

---

Path: `D:\jarvis-work\blockers\DESIGN-interlock-v2.md`
