# DESIGN: F-093 / F-094 remedy (account split R1 + typed state writer + B6 reader role + P1)

STATUS: DESIGN ONLY (read-only Opus design agent, 2026-12-11). No repo file, VM, git state or register row was changed.
This file is the only output.
Authority: Owner Decision 47 (2026-12-11), `followups\proto-2026-12-09\audit-2026-12-10\OWNER-DECISIONS-2026-12-10.md:155-157`:
build the F-093/F-094 remedy "following the NTI design", on branches only, Opus design/build/independent review,
proof on a disposable VM clone and then the WSL2 jarvis-kernel host, draft PRs only. NOT authorized: weakening checks,
exempting protected state, removing HALT, merging, master. F-093/F-094 stay OPEN until reviewed, merged and verified.
Second-person check: pending (Javed).

Code pin: worktree `D:\jarvis-work\m1\nproc`, branch `m1/nproc-linux-fix`, HEAD `5eeaab0` (stacked on the B6 code of #83:
`core/safety_binding.py` exists there). All `core/`, `security/`, `infrastructure/`, `tests/`, `deploy/cp0708/` paths are
relative to `01-CORE-ENGINE/`; `deploy/wsl`, `deploy/nightshift`, `deploy/systemd` without prefix are the ROOT `deploy/`.
`RUNBOOK` = `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` in that worktree. Every `file:line` is at `5eeaab0`.
NOTE: FINDINGS rows F-093/F-094 cite older line numbers (`bootstrap.py:60-67,107-108,130-133`, `scope_guard.py:282-307`);
the same code is now at the lines cited below.

Not read (did not exist when this was written): `D:\jarvis-work\blockers\DESIGN-B6-ENROLLMENT.md`. Section 7.1 lists what
that design must agree with.

---

## 0. Inventory (exhaustive, at 5eeaab0)

### 0.1 Every protected path ScopeGuard checks in the Runtime built by `core/bootstrap.py`

ScopeGuard Layer 1 (`security/scope_guard.py:297-347`) reports ADVISORY if, for the process running preflight:
(a) any target in `_forbidden_real | _forbidden_absolute_real` is writable (`:308-309`) or cannot be stat'ed for a reason
other than absence (`:305-306`); (b) its immediate parent is writable, also when the file is absent (`:310-313`; skipped for
resolved safety paths); (c) for every safety path, any ancestor up to `/` is writable, not a real directory, or unverifiable
(`:314-332`); or the safety path is aliased (`:315-317`).

| # | Target (prescribed layout today) | Registered at | Owner:group mode today | Who writes at runtime, and why |
|---|---|---|---|---|
| P1 | `/srv/jarvis/data/jarvis_audit.db` (`JARVIS_AUDIT_DB`, RUNBOOK:464) | `bootstrap.py:249` (`forbidden_absolute`) | jarvis-created in `data` (`jarvis:jarvis 0750`, RUNBOOK:178) | daemon/MissionRunner audit rows (`AuditLog.record_*`, `core/audit_log.py:458-498`); daemon lifecycle rows (`jarvis_platform/daemon/daemon.py:101-119`); WAL set at `audit_log.py:176` |
| P2 | `jarvis_audit.db.checkpoint`, `.checkpoint.lock` | `bootstrap.py:251` via `protected_state_registry.py:231-240` | jarvis-created | AuditLog checkpoint on append; `verify_chain()` opens the lock `"a+b"` (`audit_log.py:355`) so even preflight needs write/create access |
| P3 | `/srv/jarvis/data/jarvis_autonomy.db` (RUNBOOK:463) | `bootstrap.py:250` | jarvis-created | `AutonomyDial` schema init (`autonomy.py:80`), daemon lowering `set_level` (`:102`), operator raise |
| P4 | `data/f108_attempts.sqlite3`, `-journal`, `data/f108_secrets` | `bootstrap.py:252` via `protected_state_registry.py:157-171` | jarvis-created | F-108 route admission (`core/f108_supervision.py:285-307`); F-108 is off the product path (Decision 42) |
| P5 | `data/jarvis_intent.db` (idempotency ledger) | `protected_state_registry.py:172-176`; name `core/mission_runner.py:136` | jarvis-created | `IdempotencyLedger` per step (`core/idempotency.py:225-341`), built at `mission_runner.py:1825-1833` and `jarvis_platform/__main__.py:138` |
| P6 | `data/jarvis_recovery_guard.db` (lease store) | `protected_state_registry.py:177-181`; `mission_runner.py:137,1659` | jarvis-created | recovery reservations; sweep (`core/reconciliation_sweep.py:100-101,142`) |
| P7 | `data/<RECOVERY_CLAIM_STATE_FILENAME>` (claims + heartbeat) | `protected_state_registry.py:182-186` | jarvis-created | sweep claims, failure counts, heartbeat (`reconciliation_sweep.py:96-97,166-170`; `infrastructure/persistent_guards.py:499`); route recovery (`core/route_entrypoint.py:367`) |
| P8 | `data/<RECOVERY_AUTHORIZER_STATE_FILENAME>` | `protected_state_registry.py:187-191` | jarvis-created | persisted blast-radius counters (`route_entrypoint.py:400`) |
| S1 | `/etc/jarvis/safety-manifest.json`, `HALT`, `RESTART_BLOCK`, `INSTALLED` | `protected_state_registry.py:243-251` -> `bootstrap.py:220` | root:root, dir 0755 (RUNBOOK:162-164,186-191) | root only (operator / B6 ceremony). Daemon only reads. |
| S2 | bound safety DB `/srv/jarvis/safety/jarvis_safety.db` | `protected_state_registry.py:249`; `bootstrap.py:220-224` | `root:jarvis 0660` (B6 `safety_binding.py:476`) | daemon `trip()` writes TRIPPED (`core/safety.py:238-276`) in WAL (`:158`) |
| S3 | witness `jarvis_safety.db.witness` | `protected_state_registry.py:249` | `jarvis:jarvis 0640` (`safety_binding.py:462`) | daemon `trip()` republishes TRIPPED (`safety.py:295-316`, `safety_binding.py:350-369`) |
| S4 | safety DB sidecars `-wal -shm -journal` | `protected_state_registry.py:250`; `bootstrap.py:224` | `jarvis:jarvis 0660` (`safety_binding.py:480-481`) | SQLite during trip |
| S5 | store dir `/srv/jarvis/safety` (ancestor of S2-S4) | ancestor walk `scope_guard.py:318-332` | `root:jarvis 01770` (RUNBOOK:182; checked `safety_binding.py:390-392`) | daemon creates sidecars and witness temp files (`safety_binding.py:351-352`) |
| S6 | default name `/srv/jarvis/data/jarvis_safety.db` + `.witness` + sidecars, always added | `bootstrap.py:221-224` | absent normally | nobody (B6 binds via manifest); but its ancestor `/srv/jarvis/data` is jarvis-writable -> "writable safety parent" |
| G  | `FORBIDDEN_RELATIVE` under `JARVIS_APP` (`scope_guard.py:67-103`) | `scope_guard.py:132-135` | root-owned app tree (RUNBOOK Stage 3) | nobody at runtime (F-090 covers the app-root ancestry separately) |

Not registered but writable state under data: autonomy/audit DB sidecars (only used in the overlap test,
`bootstrap.py:227`), platform DBs (`jarvis_platform/__main__.py:130-148`, not protected), objection log (UNRESOLVED,
`protected_state_registry.py:192-204`).

### 0.2 Every preflight check touching them (`core/bootstrap.py:283-394`)

| Check | Line | Why it fails today under the prescribed layout |
|---|---|---|
| `scope_guard_os_enforced` | `:289,304,361-362` | P1-P8 and S6 live in jarvis-writable `data` (parent check `scope_guard.py:310-313`, ancestor check `:325-326`); S2-S5 are jarvis-writable by B6 design (Decision 21) |
| `kill_switch_os_enforced` | `:288,303,359-360` | needs B6 enrolled (`safety.py:478-487`, `require_daemon` at `:483`); Stage 5b is a STOP (RUNBOOK:540-548) |
| safety binding verified | `:287,357-358` | same (`safety.py:463-476`) |
| `audit_chain_intact` | `:290,305,363-364` | needs AuditLog opened (`:269-270`) and the lock opened `"a+b"` (`audit_log.py:355`) |
| `autonomy_is_observe` | `:291,306` | reported only, no blocker (Council S4 (b) correction; still true at `:346-378`) |
| `workspace_writable` | `:308,375-376` | F-094: Stage 9b sweep has only `/srv/jarvis/data` writable (RUNBOOK:1108-1110) |
| `data_writable` | `:309,377-378` | required; it is exactly what makes P1-P8/S6 parents writable (F-093) |
| `running_as_root` | `:310,365-369` | must be false |
| `executable_identity_bound` | `:312-318,353-354` | SEPARATE blocker: `JARVIS_CODEX_BIN`/`JARVIS_SYSTEMCTL_BIN` are set nowhere -> `INVALID_EXECUTABLE_CONFIG` (`security/exec_verify.py:49-52`; root `deploy/systemd/README.md:67-70`) |
| `state_paths_absolute` | `:319-352` | fine with absolute env |
| kill switch halted | `:355-356` | HALT asserted by design (RUNBOOK:184-191) |
| `_store_blocker` | `:229-241,261-267,284-286` | binding unverified -> stores never opened -> latch |

### 0.3 Every place the sweep and the daemon depend on preflight

- Sweep: `core/reconciliation_sweep.py:129-131` returns `swept: False` before any store open/heartbeat when `go` is false;
  `main()` exits 2 (`:182-194`). Unit also refuses on HALT via `ExecStartPre` exit 3 (RUNBOOK:1100), so with HALT present
  the sweep never reaches Python.
- Daemon: `jarvis_platform/__main__.py:122` builds `Runtime()`; strict preflight always refuses on any blocker
  (`jarvis_platform/daemon/daemon.py:67-70,86-89`); unit `RestartPreventExitStatus=2 3` (root `deploy/systemd/jarvis-platform.service:38`).
- Other preflight gates (unchanged by this design, kept full-profile): `core/route_entrypoint.py:479-481`,
  `core/continuous_cycle.py:280`, `core/f108_supervision.py:267-274`; dev harnesses `capabilities/demo_harness.py:600`,
  `capabilities/memory_documents_integration_harness.py:81`; sim `jarvis_platform/sim/harness.py:54-56`;
  deploy check `deploy/check/enforcement_check.py:31-128` (root deploy).
- Night Shift: `deploy/nightshift/jarvis-nightshift.service` runs jarvis commands via runuser with the daemon's write set
  (`:29`); `deploy/nightshift/OWNER-CHECKLIST.md:26,148` requires strict preflight GO.

### 0.4 Raw (non-API) state access that a split must handle
- `jarvis_platform/api/server.py:498` reads `rt.audit.conn` directly (app audit view).
- `jarvis_platform/sim/scenarios.py:781-782` tampers the audit DB in-process (sim only; stays legacy mode).
- API surface actually used on `rt.audit` / `rt.autonomy` / `rt.kill_switch` in non-test code (grep at 5eeaab0):
  `kill_switch.status` x10, `assert_running` x3, `binding_report` x3, `trip` x2, `_latch` x2, `halt_file`,
  `enforcement_report`, `bound_paths`; `audit.verify_chain` x4, `conn` x3 (above), `record_authorization` x2,
  `record_outcome` x2, `record_approval` x2, `record_intent`; `autonomy.current` x3, `permits_execution` x2,
  `set_level`, `check_execution`.

---

## 1. Root cause (one paragraph)

The process that runs preflight is the same OS principal (`jarvis`) that must write every protected store: audit,
autonomy, idempotency ledger, recovery stores, and (under B6) the safety DB, witness and store directory. ScopeGuard's
Layer 1 truthfully asks "can THIS process write the protected path or replace it through a writable parent?"
(`scope_guard.py:297-332`), and preflight separately requires `data` (and `workspace`) writable (`bootstrap.py:308-309,
375-378`). Under one identity both cannot hold, which is exactly Council's S4 (a) conclusion ("no file layout fixes F-093
under the current same-identity architecture", `followups/COUNCIL_RULING_S4-F093-F094.md`). F-094 is a second, independent
mismatch: one shared resource profile is applied to a confined caller (the sweep) that legitimately never writes the
workspace (`reconciliation_sweep.py:129`; RUNBOOK:1108-1110). Evidence: NTI run 1 X3-0 reproduced both; X3-1 showed
ScopeGuard ENFORCED for `jarvis` with unchanged code once protected state was owned by a different account
(`COUNCIL-f093-nti-design-1210-r1.md:64-66`) -- but that run was at `aec1c87`, BEFORE the B6 safety paths and the
`bootstrap.py:221-224` default-name entries existed, so it does not yet cover S2-S6.

---

## 2. Chosen remedy

### 2.1 Decision on evidence: is a smaller remedy possible?

- **Smaller than an account split: NO.** Relocation, mode changes or a role flag alone either leave a jarvis-writable
  protected path (ADVISORY, truthfully) or prevent required writes (forbidden). Council S4 (a) and X3-0 confirm. Measuring
  ScopeGuard in a different process from the one that writes and executes tools would make ENFORCED a false statement:
  rejected.
- **Smaller than full NTI: YES.** NTI (`W-f093-notoolimage-proposal-1206-r2a/RESULT.md`) bundled F-093 with a
  diagnostic-only "no tool image" profile. Its own §0 says NTI "does not justify closing F-093 or F-094" and names three
  reusable blocks R1/R2/R3. The Night Shift daemon must exec tools (docker CLI, sandbox), so the NTI `deny /** x` profile
  cannot confine the daemon. What resolves the F-093 contradiction is **R1 (account split)** plus a way for `jarvis` to
  still cause every required write. What resolves F-094 is **P1** (Council-approved G0 v1, `followups/P1-G0-design-v1.md`;
  `COUNCIL_RULING_O2-P1-G1.md` (a)), which NTI §4.2 already adopted.
- **AppArmor, S-A, audit-deny tripwire and stop verification are kept, but on the right principal.** The new state writer
  never needs to exec anything, so the r1+r2(+run 3) profile fits it exactly, and its evidence (X0, X1-b, S-A K-a/K-b/K-c,
  audit deny 10/300) transfers on the Ubuntu 6.8 VM. These are defense in depth for the writer; F-093's property itself
  rests on DAC, so it does not depend on AppArmor being present (important for WSL2, §7.6).

### 2.2 The remedy

1. **R1 account split.** New system account `jarvis-state` (nologin, locked, no sudo, no linger; its private primary
   group `jarvis-state` is the B6 `store_gid`). Protected runtime state moves out of `data` into `/srv/jarvis/state`
   (`jarvis-state:jarvis-stateread 0710`, files 0600; `jarvis` is the only member of `jarvis-stateread`, which gives it
   traverse-only so ScopeGuard can `stat` targets -- a `0700` dir would make `os.stat` raise PermissionError and report
   "cannot verify", `scope_guard.py:305-306`). `data` stays `jarvis:jarvis 0750` and writable, and holds no protected
   target. Workspace unchanged.
2. **Typed state writer (`jarvis-state-writer`).** A small, long-running, socket-activated service running as
   `jarvis-state`, the only process that opens the protected SQLite stores. It reuses the UNCHANGED owner-side classes
   (`AuditLog`, `AutonomyDial`, `IdempotencyLedger`, `KillSwitch` as B6 daemon, `persistent_guards` sweep functions). It
   exposes a closed verb set over `SOCK_SEQPACKET` at `/run/jarvis-state/state.sock` (`root:root 0755` dir from
   `DirectoryMode=`, socket `jarvis-state:jarvis 0660`). Peer authentication by `SO_PEERCRED` both ways: the server
   accepts only the configured `jarvis` uid; the client accepts only a server whose uid is `jarvis-state`.
   Verb set v1 (monotone or append-only; NO verb arms, resets, raises, deletes, rewrites or clears):

   | Verb | Effect (owner side) | Notes |
   |---|---|---|
   | `PING` | none | liveness |
   | `AUDIT_RECORD{phase, ...fields}` | `AuditLog.record_intent/authorization/approval/outcome` | exact field schema per phase; strings capped (e.g. 2 KiB each, 16 KiB request); parameterized SQL is inside AuditLog already |
   | `AUDIT_VERIFY` | `AuditLog.verify_chain()` result | preflight's `audit_chain_intact` source |
   | `AUDIT_READ_RECENT{limit<=500}` | read-only select | replaces `api/server.py:498` raw `conn` in R1 mode |
   | `AUTONOMY_CURRENT` | `AutonomyDial.current()` | client maps any error to OBSERVE (mirrors `autonomy.py` broken -> OBSERVE) |
   | `AUTONOMY_LOWER{level}` | `set_level(level, operator=False)` | lowering only; a raise is refused by AutonomyDial itself; operator raises use a root-run admin CLI as `jarvis-state`, never the socket |
   | `LEDGER_BEGIN/COMPLETE/FAIL/CLAIM/LOOKUP/RESUME_ACTION` | `IdempotencyLedger` methods (`idempotency.py:225-493`) | 1:1 with today's API; no delete |
   | `TRIP{reason, by}` | `KillSwitch.trip()` as the B6 daemon | returns `TripResult`; client keeps its in-process latch first; failure -> `TripPersistenceError` exactly as today (`safety.py:423-443`) |
   | `SWEEP_PASS` | `reconcile_service` for pending claims + `_save_failure_counts` + `write_heartbeat(cs, time.time())` | server refuses if its OWN `KillSwitch.status()` is halted; heartbeat time is the server's clock; the request carries no time (NTI §4.3 B4 rule) |

   Any other verb, malformed or oversize request -> error reply, no write, journal record. The writer runs no preflight
   and never claims ENFORCED (it owns state; ScopeGuard would correctly say ADVISORY for it).
3. **Client mode in the Runtime.** `core/bootstrap.py` reads `JARVIS_STATE` and `JARVIS_STATE_SOCKET` (root-set in
   `/etc/jarvis/jarvis.env`). When `JARVIS_STATE_SOCKET` is present (R1 mode): runtime protected artifacts resolve under
   `JARVIS_STATE` (`resolve_runtime_protected_paths(self.state)`), audit/autonomy defaults derive from `JARVIS_STATE`, the
   data-derived default safety name (S6) becomes `<state>/jarvis_safety.db` (review question RQ-1), and `rt.audit`,
   `rt.autonomy` and the ledger factory are client objects with the same method signatures used today (§0.4). Writer
   unreachable or peer uid wrong -> `_store_blocker = "state writer unavailable: ..."`, latched, preflight blocked
   (fail closed, same path as `bootstrap.py:229-267`). Without `JARVIS_STATE_SOCKET` (legacy mode: Windows, tests,
   laptop) nothing changes and ScopeGuard keeps reporting ADVISORY truthfully. `forbidden_absolute` and `safety_paths`
   keep every artifact id; only the directory they resolve under changes. Layout guard: R1 mode refuses (typed
   `StateConfigurationError`) if `JARVIS_STATE` equals, contains or is inside `data`, `workspace` or `app`.
4. **B6 reader role (protected change to `core/safety_binding.py` and `core/safety.py`).** Manifest protocol 2 adds
   `reader_uid`; `daemon_uid` becomes `jarvis-state`, `store_gid` its group. Read-only methods (`status`,
   `binding_report`, `enforcement_report`) accept the reader identity (exact uid, no capabilities, NOT a member of
   `store_gid`); `trip()` in the reader forwards `TRIP` to the writer after latching. Protocol-2 exact modes: store dir
   `root:store_gid 01771` (others traverse-only), DB `root:store_gid 0664`, witness `jarvis-state:store_gid 0644`,
   sidecars `0664` (SQLite copies the main DB mode -- UNVERIFIED on this code path, tested in V5). Protocol 1 is unchanged
   and still accepted in legacy mode; R1 mode requires protocol 2 (blocker otherwise). Read path unchanged: at rest no
   sidecars -> `ro&immutable=1` with size/mtime re-check (`safety.py:144-235`); a transient `-wal/-shm` during a trip makes
   the reader fail closed (`-shm` not writable by the reader), which reports halted -- correct direction, disclosed.
   Fallback if the owner/B6 reviewers reject protocol 2 (option K-2): the reader gets DB/witness state via a
   `SAFETY_STATUS` verb and reads only HALT itself; B6 layout untouched, but the gate process then depends on the writer
   for two of its sources (still fail closed). Recommendation: K-1 (protocol 2), because the gate keeps reading its own
   sources.
5. **P1 role-scoped preflight (F-094)**, exactly as `P1-G0-design-v1.md` §3-§5: `Runtime.preflight(*, role="full")`;
   only `"full"` and `"reconciliation_sweep"`; sweep role observes but does not require workspace writability; every other
   check, blocker and protected target unchanged; unknown role -> full requirements + `unknown preflight role` blocker;
   literal bound only at `reconciliation_sweep.py:129`; report adds `role`, `role_valid`, `resource_requirements`.
6. **Sweep under R1.** Sweep process stays `jarvis` with UNCHANGED Stage 9b confinement (`ProtectSystem=strict`,
   `ReadWritePaths=/srv/jarvis/data`); it runs `preflight(role="reconciliation_sweep")` and, only if `go`, sends
   `SWEEP_PASS`. `jarvis` influences one bit (whether a pass happens), never the content or time (NTI §4.3 property kept).
   Unix-socket `connect()` is not blocked by a read-only mount (Linux returns EROFS only for regular files, dirs and
   symlinks) -- expected, UNVERIFIED here, tested in V8.
7. **Confinement of the writer** (defense in depth): unit E3 set from NTI r2a §1.2 (`NoNewPrivileges`, empty
   `CapabilityBoundingSet=`, `ProtectSystem=strict`, `ReadWritePaths=/srv/jarvis/state /srv/jarvis/safety`,
   `ProtectHome=yes`, `PrivateNetwork=yes`, `RestrictAddressFamilies=AF_UNIX`, `MemoryDenyWriteExecute=yes`,
   `RestrictSUIDSGID=yes`, `NoExecPaths=/srv /tmp /var /run /dev/shm`, `UMask=0077`) and `AppArmorProfile=jarvis-state`:
   no `include <abstractions/...>`, hand-written base, `audit deny /** x,` (r2 rec 6), `signal (receive) peer=unconfined,`
   verbatim (S-A, r2 rec 2), ancestor `r` rules needed by B6 `pin_directory` and SQLite, `/etc/ssl/openssl.cnf r` with its
   sha256 recorded (r2 rec 9), unix rules for the inherited seqpacket listener (exact rules UNVERIFIED; discovered by
   census on the clone), `deny network inet, inet6`. Paper text lists every non-file rule class with keep/drop reason
   (r2 rec 5). Units installed under `/usr/local/lib/systemd/system` (r1 Q2 = 2A).
8. **Stop/HALT verification that does not trust systemd** (r2 rec 4): `jarvis-verify-stopped` (root) captures the unit's
   cgroup path while active, and after stop requires the directory absent or `cgroup.events populated 0`, no process with
   a `jarvis-state*` AppArmor label (`/proc/*/attr/current`), and no process with any real/effective/saved/fs uid of
   `jarvis-state`. Any survivor: write HALT (root, 0644, fsync), exit nonzero, journal alert. Used by Stage 12 backup and
   any maintenance stop; never inferred from `Result=success`.
9. **Audit-deny tripwire** (r1 rec 8 as amended by r2 recs 6-7): `jarvis-state-tripwire.timer` (root oneshot, 60 s)
   reads kernel/audit journal transports after a stored cursor; a security-class DENIED record for `profile="jarvis-state"`
   (exec / mmap-exec, signal send, ptrace, network, unix connect, write to a non-granted path), or a rate-limit / audit-loss
   notice in the window, writes HALT (if absent) and an alert record. Explicit noise allowlist (disconnected-path getattr
   on inherited stdout / `/dev/null`). One-way: never clears anything; absence of records proves nothing (about 3%
   delivery under burst, r1 §3.3, r2 §3).

### 2.3 Why this honours every finding constraint

| Constraint (FINDINGS F-093/F-094; Decision 47) | How |
|---|---|
| Do not weaken checks | `scope_guard.py` logic untouched (only `FORBIDDEN_RELATIVE` additions); every preflight check and blocker unchanged; P1 changes only the sweep's workspace RESOURCE requirement, as Council approved |
| Do not exempt protected state | every RuntimeArtifact id, checkpoint path and safety path stays registered; new writer/client/units/profile are ADDED as protected |
| Do not prevent required DB writes | every write the deployed Night Shift path needs (audit, autonomy lowering, ledger, trip, sweep heartbeat) is performed by the writer on `jarvis`'s request; see §2.5 for capabilities that are not on the Night Shift path |
| Do not remove HALT to get a pass | HALT stays asserted through every proof on the jarvis-kernel host; full GO (exit 0) only on a disposable clone with an explicit owner OK (V9) |
| No widening workspace access | sweep keeps `ReadWritePaths=/srv/jarvis/data`; daemon set unchanged except it can DROP `/srv/jarvis/safety` (narrowing) |
| No bypassing preflight | all gates still call full preflight; sweep role literal bound in code; unknown role fails closed; writer refuses `SWEEP_PASS` while halted |
| Preserve confinement | Stage 9b unit text unchanged except ordering (`After=/Wants=jarvis-state-writer.socket`) |

### 2.4 Minimal first build (unblocks "preflight GO-READY" on the Night Shift host)

"GO-READY" = Stage 6 PASS shape: exit 1, `halted: True`, `safety binding verified: True`, every check `[ok]`, exactly one
blocker `kill switch halted: halt file present: /etc/jarvis/HALT; ...` (RUNBOOK:726-731). Full GO (exit 0) additionally
needs the operator HALT release at Stage 15, which stays an owner decision.

Build 1 (one stacked draft PR series, in this order):
- B1a: P1 (bootstrap role + sweep literal + tests). Independent; smallest; Council-approved design.
- B1b: R1 runtime: `JARVIS_STATE`, `JARVIS_STATE_SOCKET`, layout guard, path consumers (`mission_runner.py:1659,1825-1833`,
  `reconciliation_sweep.py:96-101`, `route_entrypoint.py:367,400`), `core/state_writer.py`, `core/state_client.py`,
  `api/server.py` audit view, `jarvis_platform/__main__.py:138` ledger factory, units, env template.
- B1c: B6 protocol 2 reader role (coordinated with the B6 enrollment command, §7.1).
- B1d: AppArmor profile + static check test, `jarvis-verify-stopped`, tripwire timer, runbook changes.
- Separate prerequisite, NOT part of F-093: `executable_identity_bound` needs `JARVIS_SYSTEMCTL_BIN=/usr/bin/systemctl`
  and a real root-owned `JARVIS_CODEX_BIN` (NTI D-1(b)); no Codex is installed and Decision 10 forbids downloads. Owner
  item O-4. Without it GO-READY shows a second blocker `executable configuration: INVALID_EXECUTABLE_CONFIG`.

### 2.5 Deferred (each disclosed, none needed for the F-093/F-094 contradiction)

| Deferred | Why safe to defer | Effect until built |
|---|---|---|
| Writer verbs for route recovery (claims begin/transition, authorizer counters, reservations) | `JARVIS_AUTORECOVER_SERVICES` empty (RUNBOOK:467); recovery frozen off the product path | in R1 mode route recovery fails closed with an explicit `state writer: recovery verbs not implemented` refusal (DENIED, never a crash) |
| F-108 store verbs | F-108 off the product path (Decision 42) | `f108_supervision` refuses in R1 mode (explicit reason) |
| R3 root halt sink (`/etc/jarvis/HALT` writer for jarvis) | B6 trip via the writer is durable; if the writer is down, trip is process-only plus `TripPersistenceError`, same as a B6 sink failure today | disclosed residual |
| R2 authenticated preflight transaction, epoch, boot guard, off-host witness (NTI §4.2-4.4) | needed for NTI attribution/no-tool-image claims, not for ScopeGuard truth or writability | none on F-093/F-094 |
| NTI observe/publish split | replaced by `SWEEP_PASS` in the writer (same one-bit property) | none |
| X1 source halves (Decision 11/19/32 DEFER) | needed before any PC4/kernel-ordering claim; this design makes no no-tool-image claim | AppArmor layer claims limited to behavior on the tested kernel |
| Two-state mask attestation (r2 rec 8), attestation timer | maintenance hygiene | Stage 12 manual checks |
| AppArmor confinement of the daemon itself | daemon must exec tools | daemon confined by systemd + sandbox only, as today |
| Moving operator admin (raise autonomy, safety reset) to a reviewed `jarvis-state-admin` CLI | today's operator procedures run as `jarvis`; in R1 they run `runuser -u jarvis-state` from root | runbook text only in Build 1 |

---

## 3. Files to create / modify

PROTECTED = in `core/`, `security/`, `infrastructure/` or in `FORBIDDEN_RELATIVE`; every PR touching one carries the
Decision 47 record and a Decision section (feedback rule, PRs on safety-critical code).

| File | P? | Change |
|---|---|---|
| `core/bootstrap.py` | **PROTECTED** | P1 role arg + metadata; `JARVIS_STATE`/`JARVIS_STATE_SOCKET` resolution (F-144-style validation); R1 client wiring; layout guard; `<state>/jarvis_safety.db` default in R1 mode; protocol-2 requirement in R1 mode |
| `core/safety.py` | **PROTECTED** (KillSwitch frozen per Council S4 (c): bounded reopening under Decision 47) | reader-role status/reports; `trip()` forwarding in reader role |
| `core/safety_binding.py` | **PROTECTED** | manifest protocol 2 (`reader_uid`), protocol-2 modes, `require_reader()` |
| `core/mission_runner.py` | **PROTECTED** | `ledger_path(rt)` and `:1659` use `rt.state` when present |
| `security/scope_guard.py` | **PROTECTED** | `FORBIDDEN_RELATIVE` additions only (new files below) |
| `security/protected_state_registry.py` | **PROTECTED** | matching `SourceArtifact` entries; docstring "resolved under the state dir in R1 mode"; resolver unchanged |
| `core/state_writer.py` (new) | **PROTECTED** (add to lists) | server: verb table, framing, SO_PEERCRED, owner-side calls; imports no `capabilities`, `jarvis_platform`, dispatcher or `exec_verify` |
| `core/state_client.py` (new) | **PROTECTED** (add) | client transport + `RemoteAuditLog`, `RemoteAutonomyDial`, `RemoteIdempotencyLedger`, trip forwarder |
| `core/reconciliation_sweep.py` | core/ (NTI proposed PROTECTED; add) | P1 literal; R1 path: `SWEEP_PASS`; docstring fix (P1 §4) |
| `core/route_entrypoint.py`, `core/f108_supervision.py` | core/, governed | state-dir path consumers; explicit R1 refusals (§2.5) |
| `core/audit_log.py`, `core/autonomy.py`, `core/idempotency.py`, `infrastructure/persistent_guards.py` | PROTECTED/governed | **NO CHANGE** (used unchanged inside the writer) -- a builder who finds a needed change must STOP and report |
| `jarvis_platform/__main__.py`, `jarvis_platform/api/server.py` | product | ledger factory; audit view via `AUDIT_READ_RECENT` |
| `deploy/state/jarvis-state-writer.socket`, `.service` (engine `deploy/`) | add to protected list | units (§2.2.7) |
| `deploy/apparmor/jarvis-state` | add | profile |
| `deploy/state/jarvis-verify-stopped`, `jarvis-state-tripwire`, `.service`, `.timer` | add | §2.2.8-9 |
| `deploy/env/jarvis.env.template` | runbook-synced | `JARVIS_STATE=/srv/jarvis/state`, `JARVIS_STATE_SOCKET=/run/jarvis-state/state.sock`, `JARVIS_AUTONOMY_DB`/`JARVIS_AUDIT_DB` under state |
| `deploy/systemd/jarvis-reconciliation-sweep.service` (engine) | runbook-synced | add `Wants=/After=jarvis-state-writer.socket` only |
| root `deploy/systemd/jarvis-platform.service`, `deploy/nightshift/jarvis-nightshift.service` | runbook-synced | `Wants/After` socket; drop `/srv/jarvis/safety` from `ReadWritePaths` (narrowing; amends Decision 24's reason -> owner note) |
| root `deploy/wsl/provision-jarvis-kernel.sh`, `deploy/wsl/bootstrap-in-wsl.sh` | deploy | `jarvis-state` account, groups, `/srv/jarvis/state`, store protocol-2 modes, read-only AppArmor probe (§7.6) |
| tests (§4.1) | governed | new and adapted tests |
| `HARDWARE_RUNBOOK.md` | docs | §6 |

---

## 4. Tests

### 4.1 Hermetic unit tests (W = runs on Windows and Linux; L = Linux-only, skipped elsewhere with reason)

| # | Test | OS | Expected |
|---|---|---|---|
| T1 | Legacy mode unchanged: without `JARVIS_STATE_SOCKET`, every existing test in `test_bootstrap.py`, `test_bootstrap_state_paths.py`, `test_h0.py`, `test_halt_parent.py`, `test_protected_state_registry.py`, `test_route_entrypoint.py`, `test_continuous_cycle.py`, `test_reconciliation_scheduler.py` passes with byte-identical blockers/verdicts | W | all pass |
| T2 | R1 mode: every RuntimeArtifact id resolves under `JARVIS_STATE`; set of ids equals legacy set; none under `data` | W | pass |
| T3 | `forbidden_absolute` + `safety_paths` in R1 mode: same multiset of artifact ids/suffixes as legacy (relocated, none dropped) | W | pass |
| T4 | `JARVIS_STATE` blank / `:memory:` / `file:` / relative / NUL / whitespace -> `StateConfigurationError` with stable codes | W | pass |
| T5 | Layout guard: state == data, state under data/workspace/app, data under state -> typed refusal before any resource | W | pass |
| T6 | Writer unreachable -> `_store_blocker` "state writer unavailable", process latch set, preflight `go False`, blocker present | W | pass |
| T7 | Server peer uid != configured client uid -> refused, no write; client sees server uid != jarvis-state -> refused (credential function injected on Windows; real `SO_PEERCRED` on Linux) | W+L | pass |
| T8 | Verb table equals exactly the v1 set; no verb name containing ARM/RESET/RAISE/DELETE/CLEAR/SET_ARMED exists; unknown verb -> error, DB unchanged | W | pass |
| T9 | `AUTONOMY_LOWER` to a higher level -> refused (AutonomyViolation mapped), level unchanged | W | pass |
| T10 | `AUDIT_RECORD` x4 phases -> rows appended, `verify_chain` intact; oversize / extra field / wrong type -> refused, no row | W | pass |
| T11 | `TRIP`: client latches before sending; server sink results returned; server failure -> client raises `TripPersistenceError`, latch held | W | pass |
| T12 | `SWEEP_PASS` refused when server KillSwitch halted; when armed, heartbeat time comes from server clock (request schema has no time field; injected time field -> refused) | W | pass |
| T13 | P1 matrix = P1 §6 items 1-8 (default compatibility, resource matrix, safety parity incl. HALT/advisory/audit/root/topology, unknown roles incl. None/bool/list/dict/case variants, autonomy regression, payload cannot select role, no persistent weakening, entrypoint literal) | W | pass |
| T14 | R1 sweep: preflight refusal -> no `SWEEP_PASS` sent (spy); go -> exactly one `SWEEP_PASS` | W | pass |
| T15 | DAC truth (non-root): tmp `state` dir 0510 + files 0400 -> ScopeGuard ENFORCED for those targets; `chmod u+w` one file -> ADVISORY naming it; parent `u+w` -> ADVISORY naming parent | L | pass |
| T16 | B6 protocol 2: reader uid = current, daemon uid = other -> `status()` reads DB/witness; `enforcement_report` ENFORCED; reader in `store_gid` -> refused; protocol-2 mode mismatch -> refused; protocol-1 manifest behaves exactly as before | L (existing B6 fixtures style, `test_cp0708_*`, `test_halt_parent.py`) | pass |
| T17 | B6 reader with transient `-wal/-shm` present -> FAIL_CLOSED halted (never ARMED) | L | pass |
| T18 | Import closure: importing `core.state_writer` loads no `capabilities.*`, `jarvis_platform.*`, `core.codex_cli_dispatcher`, `core.f108_*`, `core.recovery_executor`, `security.exec_verify` | W | pass |
| T19 | Registry lockstep includes the new protected files (`tests/test_protected_state_registry.py`) | W | pass |
| T20 | Runbook sync: new units/env blocks byte-identical between `deploy/` and RUNBOOK (`tests/test_deploy_runbook_sync.py`) | W | pass |
| T21 | AppArmor profile static check (text): no allow rule with any `x`/`ix`/`px`/`cx`/`ux`/`Px` mode; contains `audit deny /** x,`; contains `signal (receive) peer=unconfined,`; no `include <abstractions/`; no `capability` allow; `deny network inet,` and `inet6` | W | pass; negative control: the r1 kit profile text fails |
| T22 | `api/server.py` audit view in R1 mode uses `AUDIT_READ_RECENT`, never `.conn` | W | pass |
| T23 | `ledger_path(rt)` returns `<state>/jarvis_intent.db` when `rt.state` set, legacy otherwise | W | pass |
| T24 | R1 route recovery and F-108 paths refuse with explicit reasons (no crash, no write) | W | pass |
| T25 | Full hermetic suite: Windows `python -m pytest -q` and clean-Linux run (WP-00b parity) both green; counts recorded | W+L | green |

### 4.2 VM proof (disposable VirtualBox LINKED CLONE of `jarvis-cleanbase`; never `jarvis-gateb2`, never cleanbase itself)

Downloads: none, or only `sqlite3`, `apparmor-utils`, `dpkg-dev` (Decision 11). Record `jarvis-gateb2` state-record sha256
before and after (must be byte-identical, as in the NTI runs). Every step prints its command and raw output to a log copied
back with sha256.

- V0 Platform record: `uname -r`, `/proc/version_signature`, systemd/AppArmor/Python/SQLite versions,
  `/sys/kernel/security/apparmor/profiles` presence, repo commit.
- V1 Provision R1 layout with the branch's provisioning steps (accounts, groups, `/srv/jarvis/state 0710`, safety store
  protocol-2 modes, HALT `root:root 0644`). Verify with `stat` and `sudo -u jarvis test -w` on every protected path and
  ancestor: all "not writable".
- V2 Install app (Stage 3 contents of `01-CORE-ENGINE` at the branch commit) and venv (Stage 4).
- V3 B6 protocol-2 enrollment (needs the reviewed enrollment command from the parallel B6 work, or its disposable-VM
  reference procedure updated to protocol 2). HALT stays.
- V4 Install writer units + profile; `apparmor_parser -r`; start socket. Verify from OUTSIDE: `/proc/<pid>/attr/current`
  = `jarvis-state (enforce)`; NoNewPrivs=1, CapEff=0; static check (T21 logic) on the loaded preprocessed profile
  (`apparmor_parser -p`).
- V5 Stage 6 preflight as `jarvis` inside a transient unit with the Stage 9 confinement (`systemd-run --uid=jarvis ...`),
  HALT asserted. PASS = GO-READY shape (§2.4) with `[ok] scope_guard_os_enforced = True`,
  `[ok] kill_switch_os_enforced = True`, `[ok] audit_chain_intact = True`, `safety binding verified: True`, and exactly the
  HALT blocker. If `JARVIS_CODEX_BIN` uses a stand-in, label that line GAP (as NTI run 1 did, r1 §1 X0 note).
  Also record `ls -l` of every sidecar created (confirms protocol-2 sidecar modes).
- V6 Negative controls (each must FAIL CLOSED, then be reverted): (a) `chmod g+w` one state file -> ScopeGuard ADVISORY
  naming it; (b) stop the writer -> blocker `state writer unavailable`; (c) `jarvis` direct `open(...,'r+')` on each state
  DB and the safety DB -> EACCES; (d) forged verbs (ARM, RAISE, DELETE, oversize, garbage) from `jarvis` -> refused, DB
  sha256 unchanged; (e) `nobody` connects -> refused; (f) `jarvis` cannot create or replace anything in `/run/jarvis-state`;
  (g) R1 env with protocol-1 manifest -> blocker.
- V7 Sweep with HALT asserted: real unit -> `JARVIS-HALT-REFUSAL` exit 3. Then the same ExecStart via `systemd-run` with
  the IDENTICAL Stage 9b confinement minus the ExecStartPre -> exit 2, report `role: reconciliation_sweep`,
  `workspace_writable: False` reported, NO `workspace not writable` blocker, exactly the HALT blocker, no `SWEEP_PASS` in
  the writer journal. (This is the F-094 proof under HALT.)
- V8 Inside the Stage 9b confinement: `connect()` to the socket succeeds; workspace write fails with EROFS; data write
  succeeds (P1 §6 Linux acceptance, first three bullets).
- V9 **Only with an explicit owner OK for this disposable clone** (Decision 47 excludes removing HALT; this step is an
  experiment, not a pass-by-removal): operator removes HALT by the documented procedure; preflight exit 0
  `Preflight passed`; start the sweep timer unit once -> exit 0; heartbeat row generation advanced by one,
  `last_swept_at` within 5 s of the writer's journal timestamp, writer journal shows `SWEEP_PASS` from peer uid=jarvis;
  `_heartbeat_admissible` true. Re-assert HALT; preflight back to GO-READY shape; sweep unit back to exit 3. Without the
  owner OK, V9 is reported as NOT RUN and the heartbeat claim stays UNVERIFIED.
- V10 Trip via client from `jarvis` (`python -c` using the client): DB and witness TRIPPED; preflight sources
  `database`, `witness`, `halt_file`. Run LAST (a trip needs the B6 reset ceremony to undo).
- V11 Stop verification: positive control (writer active, cgroup populated); `systemctl stop`; `jarvis-verify-stopped`
  reports cgroup gone, no `jarvis-state*` label, no `jarvis-state` uid; root `kill -9` on a confined writer PID succeeds
  within 1 s; negative control: a throwaway unit with the profile minus S-A shows survivors and the verifier catches them
  (writes HALT, exit nonzero) although systemd reports success.
- V12 Tripwire: a throwaway unit under `AppArmorProfile=jarvis-state` attempts `os.execv('/bin/true')` -> EACCES; within
  one timer period the tripwire records the DENIED line and (HALT already present) logs the alert; with a temp HALT-free
  copy of the check in a scratch dir, it would write HALT (assert by reading its dry-run output, do not remove the real
  HALT). Noise allowlist: the known getattr records do NOT alert.
- V13 Integrity and teardown: copy back logs + sha256; gateb2 state record unchanged; cleanbase disks unwritten; delete
  the clone.

Then the WSL2 `jarvis-kernel` host (only after the owner enables the hypervisor, Decision 34 W2/W3): V0-V8 and V10-V12
with HALT asserted throughout; V9 is NEVER run there; V4/V11/V12 only if the AppArmor probe (§7.6) shows AppArmor active,
otherwise they are reported as "AppArmor layer ABSENT on this kernel" and the DAC/systemd results stand alone.

---

## 5. PASS criteria

### 5.1 Builder (all checkable by command or file)
1. Every file in §3 marked NO CHANGE is byte-identical to `5eeaab0` (`git diff --stat 5eeaab0 -- <file>` empty).
2. `security/scope_guard.py` diff contains only added `FORBIDDEN_RELATIVE` lines; `protected_state_registry.py` diff only
   adds `SourceArtifact` entries and docstring text; no RuntimeArtifact removed or reclassified.
3. T1-T25 pass; full suite green on Windows and clean Linux; test counts and commands recorded in the PR.
4. In legacy mode, `python -m core.bootstrap preflight` output on a fixture is byte-identical to `5eeaab0`.
5. Verb set in code equals §2.2 table; grep finds no write path to protected stores outside `core/state_writer.py` in R1
   mode (`grep -n "IdempotencyLedger(\|AuditLog(\|AutonomyDial(" core jarvis_platform` reviewed, each hit justified).
6. Profile passes T21; units pass `systemd-analyze verify` on the clone.
7. V0-V8, V10-V13 logs present with sha256; V5 output matches §2.4 exactly (stand-in GAP labelled); V9 either run with a
   recorded owner OK or marked NOT RUN.
8. Each PR: draft, branch only, Decision 47 record, Decision section, evidence comment; never master.

### 5.2 Reviewer (independent; reads code, not this design's conclusions)
1. Confirms no check weakened: compare `preflight()` blocker logic old/new; only P1's sweep-role resource conditional differs.
2. Confirms no protected state exempted: R1 `forbidden_absolute`/`safety_paths` contain every artifact id; decides RQ-1
   (S6 relocation) explicitly.
3. Confirms no verb can arm, reset, raise, delete, rewrite or clear; tries malformed frames, oversize, wrong peer, replay.
4. Confirms fail-closed: writer down, wrong peer, protocol mismatch, reader in store group, transient sidecars, socket
   path replaced -> halted / blocker, never GO.
5. Confirms the writer import closure and that it runs no tool, no subprocess, no network.
6. Re-runs V5, V6 and V7 on a fresh clone from the builder's commit (not from the builder's logs) and gets the same
   outputs.
7. Confirms `ENFORCED` wording in docs/PR is limited to "against the `jarvis` uid on this host" (WSL: not against
   Windows-side `wsl -u root`).
8. Confirms deferred items (§2.5) fail closed with explicit reasons, not silently.

---

## 6. Runbook changes (HARDWARE_RUNBOOK.md)

- Stage 2 (RUNBOOK:77-245): add `jarvis-state` account (same checks as `jarvis`, `:130-150`) and group `jarvis-stateread`
  (member: jarvis only); `/srv/jarvis/state` `jarvis-state:jarvis-stateread 0710`; safety store becomes
  `root:jarvis-state 01771` (replaces `:182`, `:200`); STOP checks for both accounts having no sudo, no linger, locked;
  `sudo -u jarvis test -w` must fail on every state/safety path and ancestor.
- Stage 5 (`:449-480`): env template adds `JARVIS_STATE`, `JARVIS_STATE_SOCKET`; audit/autonomy DBs under state; set
  `JARVIS_SYSTEMCTL_BIN` (and `JARVIS_CODEX_BIN` per owner item O-4).
- Stage 5b (`:540-711`): protocol-2 manifest (`daemon_uid`=jarvis-state, `reader_uid`=jarvis, `store_gid`=jarvis-state);
  expected listing becomes `store root:jarvis-state 1771; db root:jarvis-state 664; witness jarvis-state:jarvis-state 644`
  (replaces `:691-693`). Stays coupled to the reviewed enrollment command (Decision 47 item 1).
- New Stage 5c: install writer units under `/usr/local/lib/systemd/system`, AppArmor profile, provision DB schemas as
  `jarvis-state` (`runuser -u jarvis-state`), OBSERVE level; verify label from outside; start the socket only.
- Stage 6 (`:713-791`): PASS text adds `[ok] scope_guard_os_enforced = True`; the F-093 STOP box and the Decision 21 box
  are replaced only after merge + verification (until then they stay, with a pointer to this remedy).
- Stage 9 (`:851-1055`): unit `Wants=/After=jarvis-state-writer.socket`; drop `/srv/jarvis/safety` from ReadWritePaths.
- Stage 9b (`:1057-1195`): unit ordering lines only; confinement unchanged; F-094 STOP box replaced only after merge +
  V7/V9 evidence.
- Stage 12 (`:1426-1672`): backup includes `/srv/jarvis/state` and the safety store; stop writer and run
  `jarvis-verify-stopped` before any snapshot (no trust in `Result=`); restore re-runs Stage 6.
- Stage 13 (`:1674-1910`): add V6 negative controls and the trip test as validation tests.
- Stage 15 (`:1935-1970`): arming requires writer active, tripwire timer active, and no tripwire alert since the last
  HALT review.

---

## 7. Risks, open questions, ownership

### 7.1 Interaction with the B6 enrollment design (parallel, `DESIGN-B6-ENROLLMENT.md`, not readable at writing time)
Preflight GO needs B6 enrolled (Decision 21; RUNBOOK:540-548). This remedy CHANGES what enrollment must produce:
manifest protocol 2 with `reader_uid`, `daemon_uid = jarvis-state`, `store_gid = jarvis-state` group, protocol-2 modes
(01771 / 0664 / 0644 / 0664), and the maintenance helper `deploy/cp0708/jarvis-safety-maintenance` must write and verify
them. If the enrollment command is built for protocol 1 only, enrolling a real host under it and then migrating is a
second ceremony. Recommendation: the two builders agree protocol 2 before either is built; if not, adopt fallback K-2 (§2.2.4)
so B6 stays protocol 1.

### 7.2 Risks
- R-1 Writer is a single point: down -> everything halts (fail closed; availability cost). Serial request loop adds
  latency; a long `SWEEP_PASS` delays audit appends (bounded by unit timeouts).
- R-2 Writer compromise = state compromise. No worse than today (the daemon owns everything now); the writer is not
  exposed to model input except as size-capped audit strings, runs no tools, has no network, cannot exec (AppArmor where
  present).
- R-3 Any `jarvis` process (daemon, rootless docker daemon, containers sharing the uid) can append audit rows, lower
  autonomy, trip, or trigger a sweep. All monotone/append-only; audit rows from `jarvis` remain `jarvis`'s claims.
  Flooding -> rate/size caps; a flood cannot raise or clear anything.
- R-4 Confidentiality: protocol 2 makes the safety DB and witness readable by every local user (state values are not
  secret); `/srv/jarvis/state` is traverse-only for jarvis.
- R-5 X3-1 evidence predates B6; S2-S6 truthfulness under the split is a NEW claim proven only by V5.
- R-6 Kernel-level claims (AppArmor exec denial, S-A behavior) hold only for Ubuntu 6.8.0-155 / AppArmor .9 /
  systemd 255.4-1ubuntu8.18, single runs (REGISTER-CANDIDATE-F093-F094-1210.md); not for WSL2's Microsoft kernel.
- R-7 Same-identity daemon compromise is still not addressed (Council S4: O2 vs O1 distinction stands).
- R-8 Frozen modules: KillSwitch is reopened (safety.py, safety_binding.py); AuditLog/AutonomyDial are not touched.

### 7.6 WSL2 vs VM differences that matter
- Kernel: WSL2 runs Microsoft's kernel, not the Ubuntu 6.8 GA line; Council Q4 (Decision 19) pin cannot be met there.
  All NTI kernel evidence is VM-only. UNVERIFIED on WSL2.
- AppArmor: whether the WSL2 kernel has AppArmor built in and active as an LSM is UNVERIFIED; enabling it may need a
  host-wide `.wslconfig` `kernelCommandLine` (UNVERIFIED). If inactive, systemd is expected to skip `AppArmorProfile=`
  without failing the unit (UNVERIFIED on 255.4) -- so the label must be read from outside and reported. Read-only probe
  (allowed by Decision 34 W7 style): `cat /sys/kernel/security/lsm`, `cat /sys/module/apparmor/parameters/enabled`,
  `ls /sys/kernel/security/apparmor/`.
- cgroup v2 availability/hierarchy under WSL systemd: UNVERIFIED; `jarvis-verify-stopped` needs v2 `cgroup.events`
  (fails closed if absent).
- Kernel log transport for DENIED records (`/dev/kmsg` -> journald) on WSL2: UNVERIFIED; tripwire degraded if absent.
- Root from Windows: `wsl -u root` (Decision 34 W4 disclosed gap) and Windows-side access to the ext4 VHDX bypass all DAC;
  ENFORCED means "against the `jarvis` uid inside the distro" only.
- B6 SAME_AS_ROOT mount check: `/srv/jarvis/safety` must be on the `/` mount of the distro (expected on the VHDX root;
  UNVERIFIED until provision-jarvis-kernel.sh checks run).

### 7.3 Open questions
- RQ-1 S6: in R1 mode, replacing `<data>/jarvis_safety.db` (+witness/sidecars) by `<state>/jarvis_safety.db` as the
  default-name safety path. Without it, `/srv/jarvis/data` stays an ancestor of a safety path and ScopeGuard is ADVISORY
  forever. Reviewer/owner must rule this a relocation of a default (like every other runtime artifact), not an exemption.
- RQ-2 Does Decision 47 release P1's hold "behind F-090/F-092" (`COUNCIL_RULING_O2-P1-G1.md` (a))? F-092 Gate B is
  credited (Decision 26); F-090 v4 status is not established here.
- RQ-3 Unix rules needed by AppArmor 4.0 for an inherited seqpacket listener: UNVERIFIED (census on the clone).
- RQ-4 SQLite sidecar mode inheritance for the protocol-2 safety DB: UNVERIFIED (V5 records it).

### 7.4 Stays with the owner (Aditya)
- O-1 Approve B6 protocol 2 (K-1) or the fallback K-2; approve the world-readable safety DB/witness (R-4).
- O-2 Rule RQ-1 and RQ-2.
- O-3 Explicit OK (or not) for V9: HALT removal on one disposable clone only, to prove the heartbeat.
- O-4 `JARVIS_CODEX_BIN` on the Night Shift host (real root-owned binary, or another reviewed answer); this is the
  remaining non-F-093 preflight blocker.
- O-5 Whether AppArmor must be ACTIVE on the jarvis-kernel host before arming, or ABSENT is accepted with disclosure
  (enabling it may change the whole Windows WSL configuration).
- O-6 Narrowing `/srv/jarvis/safety` out of the daemon/Night Shift ReadWritePaths (amends Decision 24's stated reason).
- O-7 Register notes for F-093/F-094 through the Decision 7 candidates process; both stay OPEN until reviewed, merged
  and verified on the host.

### 7.5 Stays with the second-person checker (Javed)
- Second-person check on Decision 47 and on every PR of Build 1; merges (never by Claude); re-running V5-V7 on his own
  clone if he chooses; the deferred NTI items (R2/R3, X1 source halves) remain his-return items per Decisions 19/32.

---

## 8. Not authorized by this document
No implementation, no edit to any repo, kit, unit, profile or runbook file, no VM or host action, no download, no
register change, no HALT removal, no merge, no master push, no closure of F-093 or F-094. Build, review and VM proof run
under Decision 47 by separate agents; V9 needs a separate owner OK.
