# CONTRACT-B6-R1: one reconciled build contract for B6 enrollment + F-093/F-094 remedy (R1 account split, typed state writer, K-2 SAFETY_STATUS), P1 role preflight, Codex-disabled mode

Status: CONTRACT (design only). Written 2026-12-11 by a read-only Opus design agent. Nothing here is built, run or
reviewed. This file supersedes `DESIGN-B6-ENROLLMENT.md` and `DESIGN-F093-F094.md` for building; where this file is
silent, those designs do NOT apply by default; ask.

Authority: Owner Decisions 47 (build both, branches only; NOT authorized: weakening checks, exempting protected state,
removing HALT, merging, master), 48 (P1 hold released), 49 (reviewed Codex-disabled mode), 50 (one-time HALT
exception on ONE named disposable linked clone for V9). Council rulings `COUNCIL-b6-enroll-design-r1-RULING.md`
(Q1-Q7) and `COUNCIL-f093-remedy-design-r1-RULING.md` (O-1..O-8). Reviews `REVIEW-DESIGN-B6-ENROLLMENT.md`
(F1-F13, N1-N9) and `REVIEW-DESIGN-F093-F094.md` (findings 1-13, W1-W9, Conflicts C1-C9).
Decided by: Aditya (owner) 2026-12-11 (Decisions 47-50). Second-person check: pending (Javed).

Code pin. Verified at `2be407b` (worktree `D:\jarvis-work\m1\nproc`). The branch `m1/nproc-linux-fix` has since moved
to `62e6fc1`; `git diff --stat 2be407b 62e6fc1` touches only `jarvis_platform/tools/containment.py` (docstring). The
worktree checkout itself is on `m1/host-pins` (`e5bbb9a`), whose extra commits touch only sandbox/WSL pin files and
one nightshift test. **Every builder branches from `m1/nproc-linux-fix` at the commit current when the branch is
cut and records that commit in the PR.** Paths are relative to `01-CORE-ENGINE/` unless they start with root
`deploy/` (repository root) or `02-DOCUMENTATION/`. `RUNBOOK` = `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`.
Draft helper `deploy/cp0708/jarvis-safety-maintenance` LF git-blob SHA-256 at `2be407b`:
`c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552` (re-hashed by me from `git show` bytes; the
`90A47BE6...` value in the B6 design is the CRLF checkout and is wrong).

Marked **UNVERIFIED** = not provable from code; must be proven on the VM clone (section 7) and recorded.

---

## 0. Reconciliation decisions (read first; every conflict and how it was settled)

| # | Conflict | Settled as | Why (constraint kept) | Council? |
|---|---|---|---|---|
| R-1 | K-1 (reader reads DB/witness itself, protocol-2 world-readable files 0664/0644) vs K-2 (authenticated `SAFETY_STATUS` from writer) | **K-2** (Council O-1 AMEND). Files keep protocol-1 modes: DB `root:store_gid 0660`, witness `daemon:store_gid 0640`, sidecars `daemon:store_gid 0660`. | No world-readable DB/witness/sidecars (O-1). | no (ruled) |
| R-2 | Store dir mode: Council O-1 candidate traverse-only `01771`; F-093 review finding 1 says `01771` breaks the reader's `pin_directory` (O_RDONLY dir open needs `r`) and proposes `01775` | **`root:store_gid 01771`** for layout v2. | Review finding 1 is true only for K-1, where the reader pins the store. Under K-2 the reader NEVER opens the store: it only `stat()`s registered paths (ScopeGuard `security/scope_guard.py:300-332`, `KillSwitch.enforcement_report` style `os.stat(db)`), which needs search (`x`) only. The writer (`jarvis-state`) is in `store_gid` and gets `rwx` through the group, so its `O_RDONLY` pin works. `01775` would let every local user list the store; `01771` does not. Every finding constraint holds; the confidentiality cost of `01771` (any local user can `stat` a known name: size/mtime/owner) is disclosed. | **YES, CQ-1** |
| R-3 | B6 design: protocol 1, `--daemon-user jarvis`, helper pinned byte-identical, no `core/` change. F-093 design: protocol 2, `daemon_uid=jarvis-state`, `reader_uid=jarvis` | **One versioned layout** in `core/safety_binding.py` (protocol 1 = legacy/test/Windows layouts, unchanged; protocol 2 = every real host, R1 accounts). Enrollment emits protocol 2 only. Helper stays **byte-identical** (its file modes are the same in both protocols; it reaches the store only through `current.store()`, which becomes protocol-aware). The protocol-2 manifest bytes come from a new kernel function, not from the helper's `manifest_bytes` (`jarvis-safety-maintenance:48-53`, protocol 1 only, left untouched). B6 "no core change" is amended to "no core change outside WP-A". | One real-host enrollment ever, at protocol 2 (review C1 reconciliation 1); helper re-review avoided. | no (O-8 asked for exactly this) |
| R-4 | Writer authentication under socket activation: client `SO_PEERCRED` returns PID 1 / uid 0 (F-093 review finding 2); option (a) accept uid 0, option (b) drop socket activation; Council O-8 "Prove client authentication identifies the responding writer under actual socket activation" | **Keep socket activation.** Client authenticates **every reply** by kernel-attached `SCM_CREDENTIALS` (client sets `SO_PASSCRED` before `connect`): reply uid must equal manifest `daemon_uid`, gid must equal `store_gid`. Plus a pinned check of `/run/jarvis-state` (root:root 0755) and the socket inode (`jarvis-state:jarvis 0660`, `S_ISSOCK`). `SO_PEERCRED` is used only server-side (on the accepted fd it names the real client). | Identifies the responding process, not the listener (option (a) would only authenticate "root made the listener"). An uncapable process cannot forge `SCM_CREDENTIALS` for another uid (kernel `scm_check_creds`; writer has an empty capability bounding set). **UNVERIFIED** until proof V-A12/V-A13. | **YES, CQ-2** |
| R-5 | `SWEEP_PASS` admitted from any `jarvis` peer (F-093 design) vs O-8 "bind SWEEP_PASS to an authorized sweep invocation that passed preflight; a same-UID peer calling the socket directly must be unable to publish a heartbeat; define HALT-during-pass refusal and heartbeat credit" | Writer admits `SWEEP_PASS` only if the peer process (identified by `SO_PEERPIDFD`, cross-checked with the request's `SCM_CREDENTIALS` pid) is uid `jarvis` **and** its cgroup is exactly `0::/system.slice/jarvis-reconciliation-sweep.service`; at most one pass per peer process and per 150 s (server clock); halt checked in a fresh child before and after the pass; heartbeat written last and only if both checks pass. No `SO_PEERPIDFD` on the kernel → `SWEEP_PASS` refused (no heartbeat; recovery stays fail-closed). | A `jarvis` process cannot enter a root-owned system-slice cgroup or start that unit (no sudo/polkit, Stage 2 gate). The sweep code in that unit is root-owned and sends only after `preflight(role="reconciliation_sweep")["go"]`. | **YES, CQ-3** |
| R-6 | B6 review F2 (prove HALT-absent refusal on the VM by running `prepare` before Stage 2 creates HALT) vs Council Q3 ("Use T4 with a hermetic fixture initialized without HALT. Keep the real flag asserted throughout the VM proof") | **Council Q3.** HALT-absent refusal is proven hermetically (D-T4) only. On VM clone A, HALT is created in Stage 2 before anything else and stays. Stage 2's `sudo -u jarvis rm -f /etc/jarvis/HALT` and Stage 5b's deletion-attempt loop become non-mutating `test -w` checks. | Ruled; stricter. VM HALT-absent refusal recorded **NOT RUN**. | no |
| R-7 | V9 (real GO + heartbeat): Council O-3 REJECT under Decision 47; Owner Decision 50 later grants ONE named disposable clone | V9 runs **only** on clone `jarvis-b6r1-v9-<yymmdd>` (clone B), created for V9 alone, deleted after. Clone A keeps HALT throughout. `RESTART_BLOCK` is **not** removed in V9 (Decision 50 names HALT only; preflight does not fail on `RESTART_BLOCK`, `core/bootstrap.py:355-358` only blocks on `verified`). | Decision 50 scope kept literally. | **YES, CQ-4** (RESTART_BLOCK stays during V9) |
| R-8 | Codex: O-4 "retain blocker unless a separately approved disabled mode"; Decision 49 approves it | Explicit `JARVIS_CODEX_BIN=disabled` (exact literal) → Codex-disabled mode (section 5.2). `JARVIS_SYSTEMCTL_BIN` keeps full binding, no disabled form. | Decision 49. | **YES, CQ-5** (literal vs separate variable; protecting `security/exec_verify.py`) |
| R-9 | Ledger verbs: F-093 design exposes `LEDGER_BEGIN` (UPSERT resets rows, `core/idempotency.py:286-289`, review W6/finding 7) | No `LEDGER_BEGIN`. Verbs are exactly what MissionRunner calls: lookup (`mission_runner.py:1238`), resume_action (`:1242`), claim (`:1333`, code-default lease/attempts), complete (`:1426`), fail (`:1430`). Writer fixes `lease_seconds`/`max_attempts` to code defaults (`idempotency.py:349-350`). | Removes the non-monotone verb; carries today's semantics for the rest (disclosed: claim/complete keep today's re-claim behaviour). | no |
| R-10 | Audit `actor` is caller-chosen (review finding 6) | Writer stores `actor = "jarvis-peer:" + actor` for every `AUDIT_RECORD` and `"jarvis-peer:" + by` for `TRIP`. Nothing in production parses `actor` (checked: only `audit_log.py:216,435` write it). | Rows written by `jarvis` are attributable in the row itself; no audit_log.py change. | **YES, CQ-6** |
| R-11 | Writer HALT latch is process-global (`core/safety.py:57,402-411`) | Writer never calls `KillSwitch.status()` in its own process. `SAFETY_STATUS` reads sources non-admissively (DB/witness/binding) and reports the writer's latch separately; `SWEEP_PASS` halt checks run `KillSwitch(...).status()` in a forked short-lived child. `TRIP` runs `KillSwitch.trip()` in-process (latches the writer for life; desired). Readers treat a latched writer as a `FAIL_CLOSED` source. Release procedure restarts the writer after the authorized HALT release (O-8 dissent). | Latch behaviour preserved; fresh process after release. | no |
| R-12 | Default-name safety path S6 (`bootstrap.py:221-224`) | O-2a APPROVE: in R1 mode `<state>/jarvis_safety.db` + `.witness` + every sidecar replaces `<data>/...` as the registered default; plus a **new** blocker if any `<data>/jarvis_safety.db{,.witness,-wal,-shm,-journal}` exists (lstat, any type); enrollment refuses on both default names. Legacy mode registration unchanged. | Relocation, not exemption; presence check strengthens. | no (ruled) |
| R-13 | Exit code for unknown on-disk states in `prepare` (B6 design: foreign RESTART_BLOCK → exit 1) vs Council Q7 ("exit 4 for unknown or unsafe states") | Any state not in the exact tables → exit 4 (STOP). Exit 1 only for precondition refusals in recognized states. Both write nothing. | Council Q7. | no |

---

## 1. Final architecture (one page)

### 1.1 Accounts and groups

| Name | Kind | Members | Purpose |
|---|---|---|---|
| `jarvis` | system user, nologin, locked, no sudo, no linger; home `/home/jarvis` (unchanged) | primary group `jarvis`; supplementary **exactly** `jarvis-stateread` | daemon, sweep, every tool, Night Shift children. B6 **reader** (`reader_uid`). |
| `jarvis-state` | system user, nologin, locked, no sudo, no linger, home `/nonexistent`, no home created | primary group `jarvis-state`; **no** supplementary groups | the state writer only. B6 **daemon** (`daemon_uid`); its primary gid is `store_gid`. |
| group `jarvis-state` | private group | **no** members (`gr_mem == []`), no other account with this primary gid | `store_gid` |
| group `jarvis-stateread` | group | exactly `[jarvis]` | traverse of `/srv/jarvis/state` |
| group `jarvis` | private group | no members | socket group (connect permission) |

### 1.2 Paths (owner:group mode). Layout version = manifest `protocol_version` 2.

| Path | Owner:group mode | Writer | Readers |
|---|---|---|---|
| `/`, `/etc`, `/srv`, `/srv/jarvis` | root:root 0755, no ACL, on `/` mount | operator | all |
| `/etc/jarvis` | root:root 0755 | operator / root CLIs | all |
| `/etc/jarvis/HALT` | root:root 0644 nlink 1 | **operator only** (+ root `jarvis-verify-stopped` / tripwire may only CREATE it) | everyone; reader checks it locally |
| `/etc/jarvis/safety-manifest.json` | root:root 0644, ≤4096 B, canonical, protocol 2 (9 fields) | `jarvis-safety-enroll prepare` | all |
| `/etc/jarvis/RESTART_BLOCK`, `INSTALLED` | root:root 0644 nlink 1 | enroll (helper `assert_flag`/`record_intent`) | all |
| `/etc/jarvis/jarvis.env` | root:root 0644 | operator | units |
| `/srv/jarvis/safety` | **root:jarvis-state 01771** | (dir) | writer `rwx` via group; others (`jarvis`) `--x` |
| `/srv/jarvis/safety/jarvis_safety.db` | root:jarvis-state 0660 nlink 1 | created empty by root (enroll), content by `jarvis-state` (enroll children, writer) | writer only |
| `...db-wal`, `...db-shm` | jarvis-state:jarvis-state 0660 | SQLite in a `jarvis-state` process | writer only |
| `...db-journal` | must not exist | - | - |
| `...db.witness` | jarvis-state:jarvis-state 0640, ≤256 B | enroll child, writer (`trip`) | writer only |
| `/srv/jarvis/state` | **jarvis-state:jarvis-stateread 0710** | (dir) | `jarvis` traverse only |
| `/srv/jarvis/state/jarvis_audit.db` (+`-wal -shm`, `.checkpoint`, `.checkpoint.lock`), `jarvis_autonomy.db`, `jarvis_intent.db`, `jarvis_recovery_guard.db`, `<RECOVERY_CLAIM_STATE_FILENAME>`, `<RECOVERY_AUTHORIZER_STATE_FILENAME>`, `f108_*` | jarvis-state:jarvis-state 0600 (UMask 0077) | writer only | writer only |
| `/srv/jarvis/state/jarvis_safety.db{,.witness,-wal,-shm,-journal}` | must not exist (registered default name, R-12) | nobody | - |
| `/srv/jarvis/data` | jarvis:jarvis 0750 | daemon (non-protected platform DBs, `daemon_state.json`, `api_token`, objection log) | daemon |
| `/srv/jarvis/data/jarvis_safety.db{...}` | must not exist (R1 blocker, R-12) | - | - |
| `/srv/jarvis/app` (+ workspace `jarvis:jarvis 0750`) | root-owned, go-w (Stage 3) | operator | all |
| `/run/jarvis-state` | root:root 0755 (systemd `DirectoryMode=0755`) | systemd | all |
| `/run/jarvis-state/control.sock`, `state.sock` | jarvis-state:jarvis 0660, `SOCK_SEQPACKET` | systemd (listen), writer (accept) | `jarvis` (connect by DAC) |
| `/srv/jarvis/backups-protected` | root:root 0700 | root (Stage 12) | root |

Manifest protocol 2 fields, in this exact order: `protocol_version`(=2), `installation_id`, `db`, `witness`, `halt`,
`daemon_uid`(=jarvis-state uid), `store_gid`(=jarvis-state gid), `reader_uid`(=jarvis uid), `mount_policy`
(=`same-as-root-or-identity-self-bind`). Witness record and DB enrollment row stay protocol 1 (`WITNESS_FIELDS`,
`ENROLLMENT_SCHEMA` `protocol_version = 1`, `core/safety.py:44`, `core/safety_binding.py:468`): their format does not change.

### 1.3 Who writes and reads what

- Only `jarvis-state` processes open protected SQLite stores: the writer service (runtime) and the forked children of
  the root `jarvis-safety-enroll` (enrollment), plus operator `runuser -u jarvis-state` maintenance under HALT.
- `jarvis` processes never open a protected store. They reach every protected write and read through the closed verb
  set over `/run/jarvis-state/*.sock` (section 3).
- Root writes `/etc/jarvis/*` (operator, enroll), the empty safety DB file (enroll), backups (Stage 12).

### 1.4 How a `jarvis` process gets safety status (K-2)

`core/safety_reader.SafetyReader.status()` (replaces `KillSwitch` in every `jarvis` process in R1 mode):
1. process latch (shared `core.safety` latch);
2. local binding: `load_binding()` (anchor is world-readable), protocol must be 2, `_check_overrides` (`safety.py:339-345`
   semantics), `require_reader()` (resuid = `reader_uid`, `store_gid` not in resgid or supplementary groups, CapEff/CapPrm/CapAmb = 0);
3. `SAFETY_STATUS` over `control.sock` with a fresh 16-byte nonce; reply accepted only if: `SCM_CREDENTIALS` uid =
   `daemon_uid` and gid = `store_gid`; nonce echoed; reply within 2.0 s (monotonic); `installation_id` and
   `manifest_sha256` equal the reader's own `load_binding()` values; `protocol == 2`;
4. composes halt sources from the reply exactly like `KillSwitch.status()` (`safety.py:356-405`): DB TRIPPED → `database`;
   witness TRIPPED → `witness`; phase ≠ ACTIVE, DB/witness unavailable, epochs differ, writer binding unverified, writer
   latched, writer unreachable/unauthenticated/stale → `fail_closed`;
5. **HALT checked locally last**: `pin_directory(ANCHOR)` + `verified_flag(HALT)` (`safety.py:392-401` semantics), then
   re-check the binding is unchanged; any source → latch.

### 1.5 How HALT is checked locally

Every reader and the writer's status child pin `/etc/jarvis` with `SAME_AS_ROOT` and use `verified_flag`
(`safety_binding.py:493-501`): root:root 0644 nlink 1 regular or absent; anything else is `fail_closed`. Units keep the
`ExecStartPre` HALT refusal (`RUNBOOK:916`, `:1100`). The writer unit has **no** HALT `ExecStartPre` (it must serve
`SAFETY_STATUS` and `TRIP` while halted).

---

## 2. Complete production state-writer inventory (verified at 2be407b)

Protected state = everything registered by `security/protected_state_registry.py:156-251` + `audit_checkpoint_paths`
+ audit/autonomy DBs (`bootstrap.py:248-253`) + bound safety paths. "R1 route" is what the code must do in R1 mode.

| # | Writer / opener (file:line) | Store | Today | R1 route |
|---|---|---|---|---|
| W1 | MissionRunner audit rows `core/mission_runner.py:1380,1383,1462,1483,1714,1768,1795` (via `rt.audit`) | audit DB + checkpoint | `AuditLog._append` | `RemoteAuditLog.record_*` → `AUDIT_RECORD` |
| W2 | Daemon lifecycle rows `jarvis_platform/daemon/daemon.py:110-117` | audit | `rt.audit.record_authorization` | same object → `AUDIT_RECORD` |
| W3 | Intake rows `jarvis_platform/daemon/intake.py:158`, opener `:251-254` (`AuditLog(db_path=...)` by path) | audit | direct open | `_open_audit()` returns `core.state_client.open_audit()` in R1 → `AUDIT_RECORD` |
| W4 | Audit schema/WAL init `core/bootstrap.py:270`; `AuditLog.__init__` | audit | direct | writer only; client never constructs `AuditLog` in R1 |
| W5 | `verify_chain()` (opens `.checkpoint.lock` `"a+b"`, `audit_log.py:346-355,569-573`) from `bootstrap.py:290,426`, `morning.py:181-208`, `sim/scenarios.py:779-783` | audit lock | direct | `AUDIT_VERIFY` (morning report: `open_audit()`; sim: legacy only) |
| W6 | Audit reads `jarvis_platform/api/server.py:497-503`, `jarvis_platform/report/morning.py:165-178` (`audit.conn`) | audit | raw SQL | `AUDIT_READ_RECENT`, `AUDIT_READ_BY_CORRELATION` |
| W7 | Autonomy schema init `bootstrap.py:269` | autonomy | direct | writer only |
| W8 | Autonomy lowering `jarvis_platform/api/server.py:533` (`set_level(..., operator=False)`) | autonomy | direct | `AUTONOMY_LOWER` |
| W9 | Autonomy operator raise `jarvis_platform/sim/harness.py:202`, `capabilities/demo_harness.py:190`, `capabilities/memory_documents_integration_harness.py:89` | autonomy | direct | R1: refused (`StateWriterRefused("operator raise not available over the state socket")`); dev/sim are legacy-mode only |
| W10 | Ledger opens `core/route_entrypoint.py:527`, `core/mission_runner.py:698`, `jarvis_platform/__main__.py:138`, `jarvis_platform/sim/harness.py:209`, `capabilities/demo_harness.py:196`, `capabilities/memory_documents_integration_harness.py:102` | `jarvis_intent.db` | `IdempotencyLedger(ledger_path(rt))` | all production sites call `rt.ledger_factory()` → `RemoteIdempotencyLedger` in R1 (verbs `LEDGER_*`); capability harnesses/sim: R1 → typed refusal |
| W11 | Recovery reservation store `core/mission_runner.py:1658-1660`, `infrastructure/guards.py:334,341` | `jarvis_recovery_guard.db` | direct | R1: recovery steps refused before any guard is built (`route_entrypoint.py:499` branch) with `RECOVERY_NOT_AVAILABLE_IN_R1` |
| W12 | Recovery claims `core/route_entrypoint.py:367-374`, `infrastructure/persistent_guards.py:261,269` | claims store | direct | same refusal |
| W13 | Recovery authorizer `core/route_entrypoint.py:400-402` | authorizer store | direct | same refusal |
| W14 | Sweep `core/reconciliation_sweep.py:140-170` (claims, reservations, failure counts, heartbeat) | claims, reservations | direct | `SWEEP_PASS` (writer does the pass; R-5) |
| W15 | Safety trip `core/safety.py:238-316` via `jarvis_platform/api/server.py:377` (`rt.kill_switch.trip`) | safety DB + witness | KillSwitch as daemon | `SafetyReader.trip` → latch locally → `TRIP` → confirm by `SAFETY_STATUS` |
| W16 | `KillSwitch()` built in `jarvis` processes: `core/bootstrap.py:214`, `jarvis_platform/daemon/intake.py:240`, `jarvis_platform/tools/computer.py:274` (note: `computer.py:274` always passes a `<data>` db override, which already latches on any B6 host; pre-existing defect) | reads safety | KillSwitch | all three call `core.safety_reader.switch_for_environment()` (SafetyReader in R1, KillSwitch in legacy); `computer.py` passes only explicit env overrides |
| W17 | F-108 stores `core/f108_supervision.py:267-307`, `core/f108_launcher.py:96,104,108` | f108 store/secrets, ledger, audit | direct | R1: typed refusal `F108_NOT_AVAILABLE_IN_R1` before any open (Decision 42 freeze) |
| W18 | `core/continuous_cycle.py:280` (A5, frozen Decision 42) | via `run_one_step` + UNRESOLVED decision/campaign stores | - | unchanged code; through `run_one_step` it gets R1 ledger; its own unregistered stores are out of scope (disclosed) |
| W19 | B6 enrollment `deploy/cp0708/jarvis-safety-enroll` (new) | manifest, flags, safety DB, witness | - | root + `jarvis-state` children (section 4) |
| W20 | Operator maintenance (Stage 12 backup/restore, autonomy raise, HALT) | all | root / `jarvis` today | root, or `runuser -u jarvis-state` under HALT (section 8) |

Not protected state (unchanged, stay in `data`): `platform_memory.db`, `platform_queue.db`, `platform_reflection.db`,
`platform_missions.db`, `platform_budget.db`, `platform_schedule.db`, `world_state.json`, `daemon_state.json`, cooldown
file, `api_token` (`jarvis_platform/__main__.py:130-148`, `daemon.py:79-82`). **Disclosed registry gap (not fixed
here):** the objection log is now constructed in production (`jarvis_platform/__main__.py:81`, under `data`) although
the registry still classifies it UNRESOLVED with "constructed nowhere" (`protected_state_registry.py:192-204`); it is
not routed through the writer (CQ-9). `core/coordinator.py:452` and `core/decision_ledger.py` stay UNRESOLVED.

Grep gate (WP-C C-T24): in non-test code under `core/ security/ infrastructure/ jarvis_platform/ capabilities/`, every
occurrence of `AuditLog(`, `AutonomyDial(`, `IdempotencyLedger(`, `KillSwitch(`, `RecoveryReservationStore(`,
`_open_campaign_state_with_retry(`, `PersistentRecoveryGuard(`, `.conn` on an audit object, `ReadOnlyAuditLog(` must be
in an explicit allowlist (file, line-anchored function name, reason, and whether R1 reaches it). New hits fail the test.

---

## 3. State-writer protocol v1 (normative)

### 3.1 Transport

- Two listeners from one socket unit (`Accept=no`), both `SOCK_SEQPACKET`, `SocketUser=jarvis-state`,
  `SocketGroup=jarvis`, `SocketMode=0660`, `DirectoryMode=0755`, `PassCredentials=yes`, `Backlog=64`:
  `control.sock` (verbs `PING`, `SAFETY_STATUS`, `TRIP`) and `state.sock` (all other verbs + `PING`). A verb sent to
  the wrong socket → `ERR_WRONG_SOCKET`, no effect.
- Writer: one process, two threads. Control thread: non-blocking selector over the listener and ≤64 accepted
  connections; a connection that has not delivered a complete request within 1.0 s is closed; at 64 open connections
  the oldest idle one is closed before accepting; `TRIP` is handled the moment its frame is read. State thread: one
  connection at a time, per-request deadline 10 s (`SWEEP_PASS`: 300 s); a peer silent for 5 s is closed.
- One message = one request or reply. Request cap **16384 bytes**, reply cap **196608 bytes**. Both sides read with
  `recvmsg(cap + 1, CMSG_SPACE)` and refuse on `len > cap` or `MSG_TRUNC`/`MSG_CTRUNC`; empty message = EOF.
- One request per connection on `control.sock`; up to 64 sequential requests per connection on `state.sock`.

### 3.2 Peer authentication (both directions, under socket activation)

Server (writer), per accepted connection and per request:
1. `SO_PEERCRED` on the accepted fd: uid must equal manifest `reader_uid` (`jarvis`); anything else → close, no reply
   body beyond `ERR_PEER`. uid 0 is refused (root tools use `runuser -u jarvis`; Night Shift script already does).
2. `SO_PASSCRED` set on the accepted fd before the first `recvmsg`; every request must carry `SCM_CREDENTIALS` whose uid
   equals the `SO_PEERCRED` uid; missing creds → `ERR_PEER` (catches an fd passed to another uid).
3. `SWEEP_PASS` only: `getsockopt(SOL_SOCKET, SO_PEERPIDFD=77)`; read `Pid:` from `/proc/self/fdinfo/<pidfd>` and require
   it equals the request's `SCM_CREDENTIALS` pid; read `/proc/<pid>/cgroup`, require exactly one line
   `0::/system.slice/jarvis-reconciliation-sweep.service`; then `signal.pidfd_send_signal(pidfd, 0)` must succeed (process
   still the same). Any failure, or `SO_PEERPIDFD` unsupported (`ENOPROTOOPT`) → `ERR_SWEEP_PEER`, no effect.
   **UNVERIFIED** on WSL2 (kernel version).
Client (`jarvis`):
1. Before connecting: `lstat("/run/jarvis-state")` must be a real directory root:root 0755; `lstat` of the socket must be
   `S_ISSOCK`, uid `daemon_uid`, gid of group `jarvis` (`grp` lookup at `Runtime` construction), mode 0660.
2. `SO_PASSCRED` set before `connect`.
3. Every reply must carry `SCM_CREDENTIALS` with uid = manifest `daemon_uid` and gid = `store_gid`; else
   `StateWriterUnauthenticated` (treated as unavailable: fail closed).

### 3.3 Framing

Request (canonical JSON, `core.safety_binding.canonical`, keys exactly and in this order):
`{"v":1,"id":"<32 lowercase hex, random>","verb":"<VERB>","args":{...}}`.
Reply: `{"v":1,"id":"<echo>","ok":true|false,"result":<object or null>,"error":"<CODE>"|null}`.
Unknown/extra/missing key, non-canonical bytes, wrong types, non-ASCII → `ERR_MALFORMED`, no effect. The writer keeps
the last 4096 request ids of this boot and refuses a repeat with `ERR_REPLAY` (no effect). Strings are ASCII,
length-capped per field (below); JSON nesting depth ≤ 6.

### 3.4 Closed verb set (no verb arms, resets, raises, deletes, rewrites, clears, or sets a time)

| Verb | Socket | Args (exact) | Effect (owner side) | Reply `result` |
|---|---|---|---|---|
| `PING` | both | `{}` | none | `{"writer_pid":int,"boot_id":str}` |
| `SAFETY_STATUS` | control | `{"nonce":"<32 hex>"}` | non-admissive read (3.6) | 3.6 fields |
| `TRIP` | control | `{"reason":str≤500,"by":str≤100}` | `KillSwitch(_defer_status=True).trip(reason, by="jarvis-peer:"+by)` in the writer | `{"code","correlation_id","installation_id","witness":{outcome,stage,epoch,error},"database":{...}}`; `TripPersistenceError` → `ok:true` with its result (client decides) |
| `AUDIT_RECORD` | state | `{"phase":"INTENT","correlation_id","actor","tool","payload"}` / `{"phase":"AUTHORIZATION","correlation_id","decision","reason","risk_tier","actor"}` / `{"phase":"APPROVAL","correlation_id","decision","reason","actor"}` / `{"phase":"OUTCOME","correlation_id","result","error","actor"}` (keys exact per phase) | `AuditLog.record_<phase>(..., actor="jarvis-peer:"+actor)` | `{"row_hash":str}` |
| `AUDIT_VERIFY` | state | `{}` | `AuditLog.verify_chain()` | the dict |
| `AUDIT_READ_RECENT` | state | `{"limit":1..200}` | `SELECT seq, correlation_id, phase, actor, tool, decision, reason, risk_tier, recorded_at ... ORDER BY seq DESC LIMIT ?` (`server.py:499` columns) | `{"rows":[...]}` |
| `AUDIT_READ_BY_CORRELATION` | state | `{"ids":[≤50 ids]}` | per id: `seq, phase, actor, tool, decision, reason, risk_tier, payload_json` (`morning.py:169` columns) | `{"rows":{id:[...]}}` |
| `AUTONOMY_CURRENT` | state | `{}` | `AutonomyDial.current()` | `{"level":name}` |
| `AUTONOMY_LOWER` | state | `{"level":name,"by":str≤100}` | `set_level(level, by="jarvis-peer:"+by, operator=False)` (a raise is refused by `autonomy.py:116-121`) | `{"level":name}` or `ERR_AUTONOMY_RAISE` |
| `LEDGER_LOOKUP` | state | `{"mission_id","step_id","payload"}` | `lookup` | `IntentRecord` or null |
| `LEDGER_RESUME_ACTION` | state | `{"mission_id","step_id","payload","side_effect_free":bool,"has_verifier":bool}` | `resume_action` (default `max_attempts`) | `{"action":name}` |
| `LEDGER_CLAIM` | state | `{"mission_id","step_id","payload","side_effect_free":bool,"has_verifier":bool,"correlation_id"}` | `claim` with code-default `lease_seconds`, `max_attempts` | `ClaimResult` |
| `LEDGER_COMPLETE` | state | `{"key","result","lease_token":str|null}` | `complete` | `{"outcome":name}` |
| `LEDGER_FAIL` | state | `{"key","lease_token":str|null}` | `fail` | `{"outcome":name}` |
| `SWEEP_PASS` | state | `{"role":"reconciliation_sweep","preflight_go":true,"report_sha256":"<64 hex>"}` | 3.8 | `{"swept":bool,"results":{...},"persistent_failures":[...],"heartbeat_at":float|null,"refused":code|null}` |

Field caps: `correlation_id`, `mission_id`, `step_id`, `key`, `lease_token` ≤ 128 chars `[0-9A-Za-z_:.-]`; `actor`/`by` ≤ 100;
`tool` ≤ 200; `decision` ≤ 50; `reason`/`error` ≤ 2000; `payload`/`result` any JSON value whose canonical encoding ≤ 8192
bytes; `risk_tier` int 0..3 or null. Any other verb name → `ERR_UNKNOWN_VERB`.

### 3.5 Rate limits and logging

Per peer pid on `state.sock`: token bucket 50 requests/s, burst 100; `AUDIT_RECORD` additionally 20/s. Over limit →
`ERR_RATE`, no effect. Every refusal is written to the writer's stderr (journal) as one line
`STATE-WRITER-REFUSAL code=<C> verb=<V> peer_uid=<u> peer_pid=<p>`, at most one line per (code, pid) per 10 s with a
suppressed count. `TRIP` and `SAFETY_STATUS` are never rate-limited.

### 3.6 `SAFETY_STATUS` (writer side, non-admissive; never latches the writer)

Writer computes, in this order, catching each step's exception into its own field:
1. `current = load_binding()`; `binding_verified` requires: equal to the writer's startup binding, `protocol == 2`,
   `current.require_daemon()` passes, `with current.store(): pass`, `with current.anchor() as d:` succeeds;
   `restart_block` = `verified_flag(d, "RESTART_BLOCK")` → `PRESENT|ABSENT`, error → `UNKNOWN`.
2. `db` = `safety._read_db(current)` → `{"ok":true,"epoch","phase","switch"}` else `{"ok":false,"error":"<Type>: <msg≤200>"}`.
3. `witness` = `with current.store() as d: current.read_witness(d)` → `{"ok":true,"epoch","state"}` else error.
4. `writer_latched` = `safety.process_latch_reason() is not None`, `writer_latch_reason`.
Reply result keys, exact order: `nonce, protocol, installation_id, manifest_sha256, binding_verified, binding_detail,
restart_block, db, witness, writer_latched, writer_latch_reason, writer_pid, boot_id`. The writer does **not** report HALT.

Reader composition (SafetyReader.status), exact detail strings (match `KillSwitch` where analogous):
latch → `process_latch` (`<latch reason>`); local binding/reader failure → `fail_closed`
`safety binding unavailable: <exc>`; writer unreachable/unauthenticated/stale/mismatch → `fail_closed`
`state writer unavailable: <CODE>`; `binding_verified false` → `fail_closed` `safety binding unavailable: writer: <detail>`;
`db.ok` false → `fail_closed` `safety DB unavailable: <error>`; `switch == TRIPPED` → `database`
`safety_state.KILL_SWITCH = TRIPPED`; `phase != ACTIVE` → `fail_closed` `safety enrollment is pending`; `witness.ok` false →
`fail_closed` `safety witness unavailable: <error>`; `state == TRIPPED` → `witness` `safety witness is TRIPPED`; epochs
differ → `fail_closed` `DB and witness epochs differ`; `writer_latched` → `fail_closed` `state writer latched: <reason>`;
then local HALT → `halt_file` `halt file present: /etc/jarvis/HALT` or `fail_closed` `cannot verify protected HALT: <exc>`;
then local binding re-check. Any source → latch with `"; ".join(details)`. Codes for `state writer unavailable`:
`CONNECT`, `TIMEOUT`, `EOF`, `PEER`, `NONCE`, `STALE`, `DIGEST`, `INSTALLATION`, `PROTOCOL`, `MALFORMED`, `SOCKET_PATH`.

`SafetyReader.binding_report()` → `verified` iff local binding + `require_reader` OK and writer `binding_verified` with
matching digest; `restart_block` read **locally** from the anchor; `service_enforcement: "UNVERIFIED"`.
`SafetyReader.enforcement_report()` → same keys as `KillSwitch.enforcement_report` (`safety.py:478-536`), with
`require_reader()` in place of `require_daemon()`; `safety_db_writable_by_this_process` = `writable(db)` (stat via traverse).

### 3.7 `TRIP` (priority, latch, confirmation)

Reader: (1) latch locally first (`process_latch(reason)`); (2) bind check + `require_reader`; failure → result with both
sinks `FAILED/binding` → `TripPersistenceError`; (3) send `TRIP` on a fresh `control.sock` connection, 5 s deadline;
(4) then a fresh `SAFETY_STATUS`; the trip is CONFIRMED only if the reply shows `db.switch == TRIPPED` and
`witness.state == TRIPPED` at the same epoch **and** the `TRIP` reply code was `TRIPPED`; return the writer's
`TripResult`. Otherwise (no reply, uncertain, partial) raise `TripPersistenceError` with sinks `UNCERTAIN` where the writer
reply was lost and `FAILED` where it reported failure. The reader latch is never cleared.

### 3.8 `SWEEP_PASS` (binding, HALT during a pass, heartbeat credit)

Writer, in order: (a) peer check 3.2(3); (b) at most one accepted pass per peer process (pidfd identity) and none if the
last accepted pass began < 150 s ago (server `time.monotonic()`) → `ERR_SWEEP_RATE`; (c) writer process latched →
`refused: HALTED`; (d) **status child #1**: `os.fork()`; child runs `KillSwitch(_defer_status=True).status()` (as
`jarvis-state`, `require_daemon` passes), writes `0`/`1` to a pipe, `os._exit`; parent `waitpid` (10 s); halted, error or
timeout → `refused: HALTED`, no store touched; (e) `AuditLog.verify_chain()["intact"]` must be true and
`AutonomyDial._broken` false, else `refused: AUDIT` / `AUTONOMY`; (f) the pass body of `run_one_sweep`
(`reconciliation_sweep.py:140-166`) with `now = time.time()` of the writer, paths under `JARVIS_STATE`; (g) **status child
#2** as (d); halted → reply `swept:false, refused: HALTED_DURING_PASS, heartbeat_at:null`: per-service reconcile effects
and failure counts already committed stay (they are the same transitions today's sweep makes), **no heartbeat**;
(h) `write_heartbeat(cs, time.time())` last; reply `swept:true, heartbeat_at`. The request carries no time; any extra
arg (e.g. a time) → `ERR_MALFORMED`.

### 3.9 Lost replies, replay, retry

Client deadlines: control 5 s, state 10 s, `SWEEP_PASS` 300 s. On timeout, EOF, malformed or unauthenticated reply:
reads raise `StateWriterUnavailable` (callers fail closed: status halted, autonomy `OBSERVE`, `verify_chain` →
`{"intact": False, "reason": "state writer unavailable: <CODE>"}`, ledger lookups raise); writes (`AUDIT_RECORD`,
`AUTONOMY_LOWER`, `LEDGER_CLAIM/COMPLETE/FAIL`, `TRIP`, `SWEEP_PASS`) raise `StateWriterUncertain`. **No automatic retry
of any write.** MissionRunner already treats an exception from INTENT/claim as a refusal to dispatch
(`mission_runner.py:859-910`); WP-C adds a test that an uncertain INTENT dispatches nothing.

### 3.10 Writer startup and restart

Writer refuses to serve (exit 78, no listener accepted) unless: `load_binding()` OK, protocol 2, `require_daemon()` OK,
`JARVIS_STATE` valid and `/srv/jarvis/state` is `jarvis-state:jarvis-stateread 0710`, every store path under it.
It constructs `AuditLog`, `AutonomyDial`, `IdempotencyLedger` once (creating schemas as `jarvis-state`). It imports only
stdlib + `core.safety_binding`, `core.safety`, `core.audit_log`, `core.autonomy`, `core.idempotency`, `core.state_protocol`,
`core.campaign_state`, `infrastructure.persistent_guards`, `infrastructure.guards`, `core.mission_runner` constants only
via literal copy (no import of `core.mission_runner`). It runs no subprocess, no preflight, no network. A restart is the
only way to clear a writer latch (R-11).

---
## 4. B6 enrollment command `jarvis-safety-enroll` (P1 first-time enrollment, protocol 2, fresh host)

Base: `DESIGN-B6-ENROLLMENT.md` sections 1-2, with every review fix (F1-F13, N1-N9) and Council Q1-Q7 applied, and
R1 identities. Where this section differs from that design, this section wins.

### 4.1 Location, loading, invocation

- File `deploy/cp0708/jarvis-safety-enroll` (new; no suffix; shebang `#!/usr/bin/python3 -I`; LF; mode 0755 in the
  root-owned app tree). Not protected by ScopeGuard (Council Q6 defers the `FORBIDDEN_RELATIVE` addition); protected
  by Stage 3 root ownership and by the pre-run hash check (4.8 Step 0).
- Before importing anything outside the stdlib, in this order (Council Q7 "complete executable-path checks before
  privileged helper loading"): (1) root identity (4.2); (2) `os.path.realpath(sys.executable)` and `/usr/bin/systemctl`:
  every ancestor root-owned, not g/o-writable, regular file root-owned not g/o-writable; (3) `Path(__file__)`, its sibling
  helper, and every ancestor of `/srv/jarvis/app/deploy/cp0708`: root-owned, not g/o-writable, regular, nlink 1;
  (4) read the helper through one `O_RDONLY|O_NOFOLLOW` fd, SHA-256 must equal the embedded constant
  `HELPER_SHA256 = "c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552"`; (5)
  `exec(compile(raw, path, "exec"), {"__name__": "_cp0708_installed", "__file__": path})` on **those bytes** (the helper's
  `_load_installed_core`, `jarvis-safety-maintenance:16-39`, then loads `core.safety_binding`/`core.safety` from
  `/srv/jarvis/app`); (6) `binding.refuse_posix_acl` on fds of `/srv/jarvis/app`, `app/core`, `app/deploy`,
  `app/deploy/cp0708`, `core/safety.py`, `core/safety_binding.py`, the helper and the script.
- Commands (no others; no environment variable is read; `--db` is removed (N5): the db is fixed
  `/srv/jarvis/safety/jarvis_safety.db`):

```
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare \
     --daemon-user jarvis-state --reader-user jarvis
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll commit \
     --daemon-user jarvis-state --reader-user jarvis \
     --manifest-sha256 <64hex> --intent-utc <YYYY-MM-DDTHH:MM:SSZ from prepare> --intent-sha256 <64hex> \
     --custody-sha256 <64hex> --continuous-custody-confirmed --no-prior-install \
     --authorization "<decision ref, 1-200 printable ASCII>"
sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll verify \
     --daemon-user jarvis-state --reader-user jarvis
```

### 4.2 Identity, lock, platform

Root only: `os.getresuid() == (0,0,0)` and `os.getresgid() == (0,0,0)`; else exit 1 `REFUSED: must run as root`. Linux
only. Exclusive `fcntl.flock(LOCK_EX|LOCK_NB)` on an `O_RDONLY|O_DIRECTORY` fd of the pinned `/etc/jarvis` for the whole
run (seam `_lock_anchor`, `fcntl` imported lazily); busy → exit 1. No sudoers/polkit/unit/daemon path invokes it (D-T14).

### 4.3 Exit codes

| Code | Meaning | Guarantee |
|---|---|---|
| 0 | `PREPARED`, `ENROLLED`, `ALREADY ENROLLED (verified)`, `VERIFIED` | - |
| 1 | `REFUSED: <reason>` (precondition failed in a recognized state); `verify`: `NOT ENROLLED (state Sx)` | nothing written by this invocation |
| 2 | usage error | nothing written |
| 3 | `INTERRUPTED at <step>; state <Sx>`: a step failed and a fresh state read classifies the disk as one of S0-S5 / P0/Pa/Pb | HALT intact; same command resumes |
| 4 | `STOP: <reason>` unrecognized or unsafe state, post-commit live-verification failure, or HALT/RESTART_BLOCK changed during the run | HALT intact; nothing deleted/renamed/repaired; HP recovery decision needed |

"Nothing written" (F12): no entry created, removed or renamed in `/etc/jarvis`, `/srv/jarvis/safety`, `/srv/jarvis/state`,
`/srv/jarvis/data`; byte identity of manifest, flags, DB, `-wal`, witness; for `-shm` only (dev, ino, uid, gid, mode).

### 4.4 Common checks (both `prepare` and `commit`; all before any write)

C1 root (4.2) and lock. C2 loading checks (4.1). C3 accounts, parsed directly from `/etc/passwd` and `/etc/group` (N9) and
cross-checked equal to `pwd`/`grp`: `daemon-user` exists, uid > 0, its primary gid `G` > 0, group `G` has `gr_mem == []`,
no other passwd entry has primary gid `G`; `reader-user` exists, uid ≠ daemon uid, primary gid ≠ `G`, not a member of `G`,
member of `jarvis-stateread`; group `jarvis-stateread` members exactly `[reader-user]`; daemon-user not in any
supplementary group. C4 `pin_directory(ANCHOR)` (R1 of B6) and `verified_flag(HALT)` must be True; absent or raising →
exit 1 `HALT absent or unverifiable` (never created by this command). C5 `/srv/jarvis/state` is a real directory
`<daemon-user>:jarvis-stateread 0710`, root-owned ancestors. C6 `/etc/jarvis/jarvis.env`: absent, or root:root 0644
regular whose `JARVIS_DATA` and `JARVIS_STATE` lines (strict `NAME=value`, no quotes) are absent or exactly
`/srv/jarvis/data` and `/srv/jarvis/state`; else exit 1 (N6). C7 legacy/default-name absence (O-2a, R-12): `lstat` of
`/srv/jarvis/data/jarvis_safety.db{,.witness,-wal,-shm,-journal}` and `/srv/jarvis/state/jarvis_safety.db{...}` must all
be `FileNotFoundError` (any type, incl. symlink, counts) else exit 1. C8 **B0 writer and activation-route inventory**
(Council Q7, F8, review C-4): (a) no process (from `/proc/*/status`) whose real/effective/saved/fs uid is daemon or reader
uid, or whose Gid/Groups contain `G`, excluding this command's own live children by pid; (b) units via
`/usr/bin/systemctl show --property=LoadState,ActiveState,UnitFileState -- <unit>` (env `{"LC_ALL":"C","PATH":"/usr/bin:/bin"}`,
argv list, no shell): `ActiveState ∈ {inactive, failed}` for all of `jarvis-platform.service`, `jarvis.service`,
`jarvis-reconciliation-sweep.service`, `jarvis-reconciliation-sweep.timer`, `jarvis-state-writer.socket`,
`jarvis-state-writer.service`, `jarvis-nightshift.service`, `jarvis-nightshift.timer`, `jarvis-rootless-docker.service`;
`UnitFileState ∈ {"", disabled, masked}` or `LoadState == not-found` for every unit that has an `[Install]` section
(`jarvis-platform.service`, `jarvis.service`, both timers, `jarvis-state-writer.socket`, `jarvis-rootless-docker.service`),
and additionally `static` allowed for the three oneshot/socket-activated services; (c) absent:
`/var/spool/cron/crontabs/<daemon-user>`, `/var/spool/cron/crontabs/<reader-user>`, `/var/lib/systemd/linger/<daemon-user>`,
`/var/lib/systemd/linger/<reader-user>`; no file in `/var/spool/cron/atjobs` owned by either uid (missing directory is OK).
Any finding → exit 1 listing pids/units/paths. C9 `/proc/sys/fs/suid_dumpable` must not read `1` (F9); record it and
`/proc/sys/kernel/yama/ptrace_scope`. C10 `host_key` = `/etc/machine-id` matching `[0-9a-f]{32}`.

### 4.5 `prepare` (states and steps)

Prepare-state table (evaluated after C1-C10; any row not matched → exit 4):
| State | Detection | Action |
|---|---|---|
| P0 | manifest, INSTALLED, RESTART_BLOCK absent; no `.safety-manifest.json.*.tmp`; store has **no entries** (`os.listdir` on the pinned store fd, seam `_list_store`) | steps 1-5 |
| Pa | as P0 but RESTART_BLOCK is a verified flag whose bytes equal exactly `canonical({"event":"RESTART_BLOCK","reason":"B6-P1-enrollment","host_key":<machine-id>})` | steps 2-5 |
| Pb | manifest present (any content) | exit 1 `REFUSED: manifest exists (state Pb); run commit with the printed hashes, or escalate` |
| other | e.g. RESTART_BLOCK with other bytes or not a verified 0644 flag (partial create, F4); INSTALLED present; hidden manifest temp file; any store entry | exit 4 |
Store pin: `pin_directory(Path("/srv/jarvis/safety"), writable_group=G, mount_policy=SELF_BIND, store_mode=0o1771)` (WP-A).
Steps: (1) `helper.assert_flag("RESTART_BLOCK", <fields above>)` (`jarvis-safety-maintenance:56-77`); (2)
`raw = binding.manifest_bytes(protocol=2, db=<fixed>, daemon_uid, store_gid=G, reader_uid)` (WP-A kernel function: fresh
`installation_id`, `SELF_BIND`); (3) print to stdout, before publishing: the manifest bytes, `manifest_sha256`,
`installation_id`, `host_key`, `utc` (now, `YYYY-MM-DDTHH:MM:SSZ`), the canonical INTENT
`{"event":"INTENT","operation":"P1","installation_id","host_key","utc","manifest_sha256"}` (dict order of
`jarvis-safety-maintenance:208-209`) and `intent_sha256`; (4) `Directory.publish("safety-manifest.json", raw, uid=0, gid=0,
mode=0o644, before_replace=<lstat proves target still absent>)` (`safety_binding.py:350-369`); (5) `load_binding()` must
succeed, equal the intended values (protocol 2, db, uids, gid, SELF_BIND), `digest == manifest_sha256`; print `PREPARED`
and the operator instruction (archive off-host, obtain custodian confirmation, then `commit`). Exit 0.
A crash leaving a `.safety-manifest.json.*.tmp` → next run exit 4 (F11: HP decision, not operator deletion).

### 4.6 `commit` (states, steps, crash/resume)

Additional checks before any write: manifest present; `load_binding()` OK; protocol 2; digest == `--manifest-sha256`;
manifest `daemon_uid`/`store_gid`/`reader_uid` equal the accounts; `mount_policy == SELF_BIND`; RESTART_BLOCK exactly the
deterministic bytes; INTENT rebuilt from (`installation_id`, machine-id, `--intent-utc`, digest) and
`sha256(canonical(INTENT)) == --intent-sha256` (operator-attested acknowledgement, Council Q1); `--custody-sha256` 64 hex,
`--continuous-custody-confirmed` and `--no-prior-install` present (HP custody and quiescence confirmation, Council Q7);
`--authorization` 1..200 printable ASCII. Any failure → exit 1.

State detection reads the disk only (never a log). Root does the anchor/store listing; SQLite state reads run in a
`_child_state` forked as `daemon-user` (4.7). INSTALLED must equal the canonical INTENT bytes in S1-S5 (Council Q7).

| State | Exact detection (all of) | Next |
|---|---|---|
| S0 | INSTALLED absent; store has no entries | classify must return `("N", None)` (`classify(current, helper.inventory(current), custody_confirmed=True, prior_install=False)`, `jarvis-safety-maintenance:162-177`), then step 8 |
| S1 | INSTALLED verified flag == INTENT; store has no entries | step 9 |
| S2 | INSTALLED == INTENT; store entries ⊆ {db, db-wal, db-shm}; db `root:G 0660` nlink 1; `-wal`/`-shm` each `daemon:G 0660` nlink 1 if present, `-shm` never without `-wal`; no `-journal`, no witness; `_probe_empty` (4.7) shows `count(sqlite_master)=0` and `user_version=0` (file size 0 or more; journal mode `delete` or `wal`) | step 10 |
| S3 | INSTALLED == INTENT; entries ⊆ {db, -wal, -shm}; `safety._read_db(current) == (1,"PENDING","TRIPPED")`; witness absent | step 11 |
| S4 | INSTALLED == INTENT; entries ⊆ {db, -wal, -shm, witness}; `_read_db == (1,"PENDING","TRIPPED")`; `read_witness` = epoch 1 `ARMED` | step 12 |
| S5 | INSTALLED == INTENT; same entry set; `_read_db == (1,"ACTIVE","ARMED")`; witness epoch 1 `ARMED` | steps 13-15; if S5 held at entry, final line `ALREADY ENROLLED (verified)` |
| any other | e.g. INSTALLED present but not a verified 0644 flag or other bytes (partial `assert_flag`, F4); db `root:root 0600` or other policy (partial step 9, F4); `-journal` (hot journal after a crash during the WAL-header write, F1(b)); non-empty schema that is not a valid snapshot; `.jarvis_safety.db.witness.*.tmp`; witness TRIPPED; epoch ≠ 1; ACTIVE without witness; any foreign entry | exit 4 |

Writes (each step is entered only from its state):
8. `helper.record_intent(current, "P1", host_key, utc, acknowledge=lambda e: hashlib.sha256(binding.canonical(e)).hexdigest() == intent_sha256)` → S1.
9. Root: in the pinned store `fd = directory.open("jarvis_safety.db", O_WRONLY|O_CREAT|O_EXCL, 0o600)`;
   `Directory.set_policy(fd, 0, G, 0o660)`; `os.fsync(fd)`; `directory.sync()`; `directory.regular(name, uid=0, gid=G, mode=0o660)`, size 0 → S2.
10. P1 child (`daemon-user`): `require_daemon()`; pin store; `conn, info, before = _connect_verified(current, directory)`;
    `PRAGMA journal_mode=WAL` must return `("wal",)`; **pre-transaction live check**: `sc = safety._trip_sidecars(current,
    directory, {})` and `safety._verify_open(current, directory, info, sc, before)`; `helper._transition(conn, current, "P1",
    epoch=1) == (1,"PENDING","TRIPPED")`; **post-commit pre-close live check**: `sc2 = safety._trip_sidecars(current, directory,
    sc)`; `safety._verify_open(current, directory, info, sc2, before)`; `conn.close()` in `finally`; `_read_db == (1,"PENDING","TRIPPED")` → S3.
    No fallback: if a live check fails the step fails (Council Q7). A pre-transaction failure → exit 3/4 by fresh state read;
    a post-commit failure → exit 4.
11. Witness child: `helper.stage_armed_witness(current, 1)` (re-checks HALT and RESTART_BLOCK, `:218-226`); `read_witness`
    = epoch 1 `ARMED` → S4.
12. ACTIVE child: before connecting require `current.halt_present()` and `verified_flag(anchor,"RESTART_BLOCK")` (F7);
    `_connect_verified`; pre-transaction live check (as 10); `helper._transition(conn, current, "ACTIVE", epoch=1) ==
    (1,"ACTIVE","ARMED")`; post-commit live check; re-check HALT and RESTART_BLOCK; close; `_read_db == (1,"ACTIVE","ARMED")`
    → S5. HALT or RESTART_BLOCK not verified after the commit → exit 4 `HALT changed during enrollment`.
13. Verify child #1 (fresh fork, `daemon-user`): `ks = safety.KillSwitch(_defer_status=True)`; `ks.status().sources ==
    [HaltSource.HALT_FILE]`; `ks.binding_report()` → `verified True`, `restart_block "PRESENT"`;
    `ks.enforcement_report()["os_enforced"] is True`.
    Verify child #2 (fresh fork, `reader-user`, R1 reader probe): `load_binding()` OK; `require_reader()` OK; `os.stat` of db
    and witness succeed (traverse); `os.open(store, O_RDONLY|O_DIRECTORY)` raises `PermissionError`; `os.open(db, O_RDONLY)`
    raises `PermissionError`; `writable(store)`, `writable(db)`, `writable(witness)` all False; `halt_present()` True.
14. Root final inventory: store entries exactly {db, witness} ∪ optional {-wal, -shm}; `helper.inventory(current)` hashes;
    HALT identity/mode/SHA-256 unchanged since C4; INSTALLED bytes == INTENT; re-run C8 (B0) → no foreign finding.
15. Print one canonical JSON evidence record (inputs, hashes of manifest/INSTALLED/RESTART_BLOCK/DB/witness, all B0
    inventories, step UTC times, Python and `sqlite3.sqlite_version`, SHA-256 of the script, helper, `core/safety.py`,
    `core/safety_binding.py`, `suid_dumpable`, `ptrace_scope`, child results, the words
    `"acknowledgement":"operator-attested"` and `"custody":"attested-not-verified"`), then
    `ENROLLED installation_id=<id> protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT`.
    Exit 0. No on-host evidence file (Council Q2); the operator captures stdout off-host.

Before each `_as_daemon` step (10, 11, 12, 13) re-run C8 excluding own children; a foreign finding → exit 3 if the
fresh state read is S0-S5, else 4 (F8).

### 4.7 Child runner and the two new SQLite opens

`_as_daemon(uid, gid, groups, fn)`: `os.pipe()`; `os.fork()`. Child: `os.closerange(3, w)`, `os.closerange(w+1, MAXFD)`
(F9; the anchor lock fd is closed in the child); `os.setgroups(groups)` (`[G]` for daemon-user, `[reader_gid,
stateread_gid]` for reader-user); `os.setresgid(gid,gid,gid)`; `os.setresuid(uid,uid,uid)`; `os.chdir("/")`; require
`CapInh == 0` from `/proc/self/status` (F9); daemon: `current.require_daemon()`, reader: `current.require_reader()`; run
`fn`; write canonical JSON; `os._exit(0)`; any exception → `{"error":<type>,"stage":<s>}` and `os._exit(1)`. The child closes
its SQLite connection in `finally` (F1 fix 2). The parent never calls `_as_daemon` while holding a pinned directory other
than the lock fd (D-T15 fd-count spy). Parent mapping (F5): child exit ≠ 0, signal, or bad JSON → fork `_child_state`;
recognized S0-S5 → exit 3 naming the step and state; unrecognized or state read failed → exit 4.

`_connect_verified(current, directory)` (open #1; mirrors `safety._open_db` `:145-155` with `{}` at the open boundary, F1 fix 1):
```
info, sidecars = current.db_inventory(directory)
before = safety._sqlite_descriptor_identities()
conn = sqlite3.connect(f"{current.db.as_uri()}?mode=rw", uri=True, timeout=2, isolation_level=None)
try:
    safety._verify_open(current, directory, info, {}, before)
    conn.execute("PRAGMA trusted_schema=OFF")
    return conn, info, before
except BaseException:
    conn.close(); raise
```
`_probe_empty(current, directory)` (open #2, F3): `info, sidecars = current.db_inventory(directory)`; `before = ...`;
connect `mode=ro` if `sidecars` else `mode=ro&immutable=1` (kernel rule `safety.py:150`); `_verify_open(..., info, {}, before)`;
`PRAGMA trusted_schema=OFF`; `PRAGMA query_only=ON`; require `SELECT count(*) FROM sqlite_master` = 0 and `PRAGMA
user_version` = 0; close; `db_inventory` again: identities unchanged.
**UNVERIFIED** (prove on VM, record): that `-wal`/`-shm` both exist after `PRAGMA journal_mode=WAL` on the open connection
(required by the pre-transaction `_trip_sidecars`); that SQLite gives new sidecars mode 0660 owned by the child.

### 4.8 `verify`

Read-only. C1-C4, C6, C7, manifest checks, state detection. S5 → steps 13 (both children) and 14 (read-only parts) → exit 0
`VERIFIED`; S0-S4 → exit 1 `NOT ENROLLED (state Sx)`; other → exit 4. Nothing written (4.3 definition).

### 4.9 Refusal set kept from the B6 design (none weakened)

R1-R17 of `DESIGN-B6-ENROLLMENT.md` 0.5 hold, with R2 read as "store exactly `root:G 0o1771` for protocol 2" and R5 read
as "`require_daemon` for daemon children, `require_reader` for reader children". N7: only the anchor is strictly
`SAME_AS_ROOT`; the store may sit on an identity self-bind (`safety_binding.py:209-248`).

---

## 5. P1 role-scoped preflight (Decision 48) and Codex-disabled mode (Decision 49)

### 5.1 P1 (exactly `followups/P1-G0-design-v1.md` §3-§6, refreshed against this base)

- `Runtime.preflight(self, *, role="full")` in `core/bootstrap.py:283`. Recognized: exactly the built-in strings `"full"`
  and `"reconciliation_sweep"` (`type(role) is str and role in {...}`). Anything else (incl. `None`, `""`, case variants,
  `bool`, containers, str subclasses) → full requirements plus blocker `unknown preflight role` (appended last).
- Only difference for `"reconciliation_sweep"`: `workspace_writable` is still measured and reported but its blocker
  (`bootstrap.py:375-376`) is not added. Every other check, blocker, wording and order unchanged; `data_writable` stays
  required; topology check stays.
- Report adds `role` (recognized name or `None`), `role_valid` (bool), `resource_requirements`
  (`{"workspace_writable": bool, "data_writable": True}`; invalid role → both True).
- The only caller passing a role: `core/reconciliation_sweep.py:129` → `rt.preflight(role="reconciliation_sweep")`
  (literal). No role on `run_one_sweep`, no stored role on `Runtime`, no env/CLI/payload selector. Fix the docstring
  `reconciliation_sweep.py:36-38` ("autonomy/scope preconditions" → what preflight actually blocks on; autonomy is
  reported, not a blocker, `bootstrap.py:306,346-378`) and `:9-12` ("does not modify core/bootstrap.py").
- Refreshed census (non-test `preflight(` callers at 2be407b): `core/bootstrap.py:429` (CLI), `core/continuous_cycle.py:280`,
  `core/reconciliation_sweep.py:129`, `core/route_entrypoint.py:481`, `core/f108_supervision.py:274`,
  `capabilities/demo_harness.py:179,600`, `capabilities/memory_documents_integration_harness.py:81`,
  `jarvis_platform/sim/harness.py:56` (sim_preflight), daemon default `jarvis_platform/daemon/daemon.py:67-70` (injected or
  `rt.preflight`), root `deploy/check/enforcement_check.py`. All except the sweep keep the default.

### 5.2 Codex-disabled mode

- Trigger: environment `JARVIS_CODEX_BIN` exactly equal to the 8 ASCII bytes `disabled` (root-set in
  `/etc/jarvis/jarvis.env`). Any other value keeps today's behaviour (`ExecutableBinding`, `security/exec_verify.py:31-52`);
  unset, empty, `Disabled`, `DISABLED`, `" disabled"`, `"disabled\n"`, `off`, `none` → `INVALID_EXECUTABLE_CONFIG` blocker
  as today. `JARVIS_SYSTEMCTL_BIN` has **no** disabled form (`disabled` → `INVALID_EXECUTABLE_CONFIG`).
- `security/exec_verify.py`: add `class DisabledExecutable` with `path = None`, `identity = None`,
  `reason = "EXECUTABLE_DISABLED"`, `disabled = True`; `verify()` returns `None`; `open_bound()` and `run()` raise
  `ExecutableRefusal("EXECUTABLE_DISABLED")`. `ExecutableBinding` gains `disabled = False` (class attribute). No other change.
- `core/bootstrap.py:200`: `self.codex_executable = DisabledExecutable() if os.environ.get("JARVIS_CODEX_BIN") == "disabled"
  else ExecutableBinding(os.environ.get("JARVIS_CODEX_BIN"))`. Preflight (`:312-318`) unchanged in logic: `verify()` of both;
  `executable_security` gains `"codex": "DISABLED" | "FD_BOUND" | "REFUSED"`; `mode`/`residual_risk` keys unchanged.
  `checks` keys unchanged (no new check, so "every check `[ok]`" keeps its meaning). `main()` prints one extra line after
  `restart block:`: `codex dispatch: DISABLED (every Codex dispatch path refuses)` or `codex dispatch: BOUND` /
  `codex dispatch: REFUSED (<code>)`.
- Refusal layers (every Codex dispatch path refuses): (1) `core/route_entrypoint.py` `run_one_step`, after preflight and
  after `_validate_executable_payload` (F-105 keeps precedence), if `getattr(rt.codex_executable, "disabled", False)` and the
  step is not service-bearing → return `{"preflight": preflight, "dispatched": False, "refused": "CODEX_DISABLED"}` before
  any recovery authorizer, ledger, dispatcher or MissionRunner is built; (2) `build_dispatcher(rt, ...)` raises
  `CodexDisabled(ValueError)` if disabled; (3) `CodexCliDispatcher.__call__` refuses through `executable.run`/`managed_run`
  → `CodexCliDispatchError("CodexCliDispatcher: EXECUTABLE_DISABLED")` (`codex_cli_dispatcher.py:239-259`, no code change
  needed beyond the new class, asserted by test); (4) `core/f108_supervision.py`: when disabled, refuse with
  `F108_CODEX_DISABLED` before any F-108 store open. Service-bearing steps still go only to `recovery_dispatcher` with the
  real systemctl binding (CR-3 unchanged).
- F-105: payload `dispatcher.codex_bin` / `recovery.systemctl_bin` → `EXECUTABLE_OVERRIDE_FORBIDDEN` in both modes
  (`route_entrypoint.py:305-314`, unchanged).

---
## 6. Work packages

Legend: **[P-LIST]** file in `FORBIDDEN_RELATIVE` (`security/scope_guard.py:67-103`) / registry `SOURCE_ARTIFACTS`;
**[P-DIR]** other file under `core/`, `security/`, `infrastructure/`. Every PR touching either carries the Decision 47
record (plus 48 for WP-P1, 49 for WP-X, 50 for the V9 evidence) and a Decision section; draft PR, branch only, never
master, no merge to master. OS column: **W** = Windows and Linux hermetic; **L** = Linux non-root (skip elsewhere with a
reason); **LR** = Linux root (VM clone / CI-root only; skip otherwise). "Suite green" = `python -m pytest -q` from
`01-CORE-ENGINE/` on Windows and on clean Linux, after-failures ⊆ before-failures on the same machine, counts recorded.

Branch base: `m1/nproc-linux-fix` (commit recorded at cut). Stacking: an **integration branch `b6r1/integration`** is cut
from the same base; after each WP's independent Opus review PASS, the integrator merges it into `b6r1/integration`
(`--no-ff`), never into master. Later WPs branch from `b6r1/integration` at the stated point. Merge order:
**A → P1 → X → D → B → C → E.** The VM proof (section 7) and the integrated review (O-8 "review the exact integrated
diff") run on `b6r1/integration` after E.

Parallel waves: Wave 1 = A, P1, X (from base). Wave 2 = B, D (from integration after A). Wave 3 = C (from integration
after A, P1, X, B). Wave 4 = E (from integration after C and D; may draft runbook text earlier from section 8).

File-overlap control: `core/bootstrap.py` is touched by P1, X, C (sequential by merge order; C rebases on both);
`core/route_entrypoint.py` by X then C; `core/reconciliation_sweep.py` by P1 then C; `HARDWARE_RUNBOOK.md`,
`tests/test_deploy_runbook_sync.py` and every unit/env file **only by E**; `security/scope_guard.py` and
`security/protected_state_registry.py` **only by C** (it adds all four new core files at once); `tests/_cp0708_service_worker.py`
**only by A**.

### WP-A `b6r1/a-layout-v2` (size M) - versioned B6 layout (protocol 2, reader role)

Depends on: nothing. Files:
- `core/safety_binding.py` **[P-LIST]**: `MANIFEST_FIELDS` unchanged (protocol 1); add `MANIFEST_FIELDS_V2 =
  ("protocol_version","installation_id","db","witness","halt","daemon_uid","store_gid","reader_uid","mount_policy")`,
  `MANIFEST_FIELDS_BY_PROTOCOL = {1: MANIFEST_FIELDS, 2: MANIFEST_FIELDS_V2}`, `STORE_MODE = {1: 0o1770, 2: 0o1771}`;
  `load_binding()` reads `protocol_version` first (`type is int`, in {1,2}), then `read_record` with that protocol's exact
  fields; protocol 2: `reader_uid` `type is int`, > 0, ≠ `daemon_uid`; other rules (`:510-520`) unchanged for both.
  `SafetyBinding` gains trailing fields `protocol: int = 1`, `reader_uid: Optional[int] = None` (existing positional
  constructions stay valid). `store()` passes `store_mode=STORE_MODE[self.protocol]`. `pin_directory(..., store_mode=0o1770)`:
  `store_mode` must be in `STORE_MODE.values()` else `BindingError`; the store branch (`:390-392`) compares
  `mode != store_mode`. New `require_reader()`: Linux only; `protocol == 2` else `BindingError("reader role requires
  protocol 2")`; `os.getresuid() == (reader_uid,)*3`; `store_gid` not in `os.getresgid()` and not in `os.getgroups()`;
  CapEff/CapPrm/CapAmb all 0 (same parser as `:446-455`). New `manifest_bytes(*, protocol, db, daemon_uid, store_gid,
  reader_uid)`: protocol must be 2; returns `canonical` of `MANIFEST_FIELDS_V2` with a fresh `secrets.token_hex(16)`,
  `witness = db + ".witness"`, `halt = /etc/jarvis/HALT`, `SELF_BIND`; validates via the same rules as `load_binding`.
  File modes for DB/witness/sidecars are unchanged for both protocols (`:462,476,480-481`).
- `core/safety.py` **[P-LIST]**: additive only: `def process_latch(reason)` and `def process_latch_reason()` (module level,
  under `_LATCH_LOCK`, set-once, same global `_LATCH_REASON`); `KillSwitch._latch` delegates to `process_latch`. No other
  line changes (reviewer checks the diff).
- `tests/_cp0708_service_worker.py`: `setup_enrollment(..., protocol=1, reader_uid=None)` backward-compatible parameter.
- `tests/test_safety_layout_v2.py` (new).

| # | Test | OS | Expected |
|---|---|---|---|
| A-T1 | protocol-1 manifest parses exactly as before (all fields equal; `protocol == 1`, `reader_uid is None`) | W | pass |
| A-T2 | protocol-2 manifest (9 fields, order above) parses; `reader_uid` set; `digest` = sha256 of raw | W | pass |
| A-T3 | protocol-2 refusals: missing `reader_uid`; `reader_uid == daemon_uid`; 0, -1, `True`, `"1001"`; extra field; field order changed (non-canonical); `protocol_version` 3, `"2"`, `True` | W | each `BindingError` |
| A-T4 | protocol-1 manifest carrying `reader_uid` | W | `BindingError` |
| A-T5 | store mode selection: protocol 1 → `0o1770`, protocol 2 → `0o1771`; `pin_directory(store_mode=0o1775)` and `0o777` → `BindingError` | W (unit of the selection) + LR (real `pin_directory` on root-owned tmp trees under a root-owned 0755 dir on `/`: 1771 accepted for p2, refused for p1; 1770 accepted for p1, refused for p2; 1775/1777/0771 refused) | pass |
| A-T6 | `require_reader`: exact uid, not in store gid, caps 0 → ok; supplementary store gid → refuse; resuid mismatch → refuse; protocol-1 binding → refuse; CapEff ≠ 0 → refuse | L (seams for `getresuid`/`getgroups`/status reader) | pass |
| A-T7 | `manifest_bytes(protocol=2, ...)` is canonical, round-trips through the parser, id 32 hex, `SELF_BIND`; `protocol=1` → `BindingError` | W | pass |
| A-T8 | `process_latch` set-once; `KillSwitch._latch` delegates; existing latch tests unchanged | W | pass |
| A-T9 | DB/witness/sidecar policies identical for both protocols (`db_inventory`, `read_witness`) on emulated stores | W | pass |
| A-T10 | `tests/test_cp0708_maintenance.py::test_maintenance_boundaries_keep_fresh_process_halted` parametrized with protocol 2 (helper `inventory`, `stage_armed_witness`, `_transition` work unchanged) | W | pass |
| A-T11 | helper byte-identity: SHA-256 of `git show <base>:01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance` (or the file with CRLF→LF) == `c44a39ce...784552` | W | pass |
| A-T12 | a protocol-2 manifest read by `KillSwitch` in a process whose uid ≠ `daemon_uid` → `status()` halted `fail_closed` (downgrade to legacy mode fails closed) | L | pass |
| A-T13 | all existing tests (`test_cp0708_*`, `test_h0.py`, `test_halt_parent.py`, `tests/platform/_b6_test_binding.py` users, every `enroll_runtime` user) pass unchanged | W+L | pass |

PASS (reviewer-checkable): diff limited to the four files; `git diff` of `core/safety.py` shows only the two functions and the
`_latch` delegation; `KillSwitch.status/trip/binding_report/enforcement_report` bodies byte-identical; helper unchanged;
A-T1..A-T13 pass; suite green.

### WP-P1 `b6r1/p1-role-preflight` (size S) - Decision 48

Depends on: nothing. Files: `core/bootstrap.py` **[P-LIST]** (role argument, metadata, docstring); `core/reconciliation_sweep.py`
**[P-DIR]** (literal at `:129`, docstrings `:9-12`, `:36-38`); `tests/test_preflight_roles.py` (new);
`tests/test_reconciliation_scheduler.py` (adapt the four preflight doubles at `:234,275,323,360` to accept and assert
`role="reconciliation_sweep"`); `tests/test_route_entrypoint.py` (payload-role and reuse regressions only).

| # | Test (= P1-G0 §6 item) | OS | Expected |
|---|---|---|---|
| P1-T1 | default compatibility: `preflight()` == `preflight(role="full")` in checks, blockers, verdicts; only additive keys differ (§6.1) | W | pass |
| P1-T2 | resource matrix: read-only workspace blocks full, not sweep; unwritable data blocks both; `workspace_writable` reported honestly (§6.2) | W | pass |
| P1-T3 | safety parity for full, sweep and invalid role: HALT, advisory KillSwitch, advisory ScopeGuard, audit failure, root, bad topology each still block (§6.3) | W | pass |
| P1-T4 | unknown roles: typo, `""`, `None`, `True`, `[]`, `{}`, `object()`, `"Reconciliation_Sweep"`, str subclass → blocker `unknown preflight role`, full requirements, `role None`, `role_valid False`, never `go` (§6.4) | W | pass |
| P1-T5 | autonomy regression: OBSERVE vs non-OBSERVE changes only the reported field (§6.5) | W | pass |
| P1-T6 | payload cannot select role: `role`, `preflight_role`, nested in step/dispatcher/recovery → route still refuses on read-only workspace before any store construction (§6.6) | W | pass |
| P1-T7 | no persistent weakening: sweep-role preflight then route on the same `rt` → full checks (§6.7) | W | pass |
| P1-T8 | entrypoint binding: `run_one_sweep` passes exactly the literal; doubles assert it; refusal → no store open, no heartbeat (§6.8) | W | pass |
| P1-T9 | constructor coverage: cold/warm stores, lock-file creation, unavailable store → no heartbeat (§6.9) | W | pass |
| P1-T10 | regression suites bootstrap/sweep/route/continuous-cycle unchanged (§6.10) | W | pass |
| P1-T11 | census test: AST/grep finds `preflight(role=` only at `core/reconciliation_sweep.py` in non-test code | W | pass |

PASS: only the listed files changed; blocker wording for unchanged conditions byte-identical; the `role` literal appears
once in production code; P1-T1..T11 pass; suite green; Stage 9b confinement text untouched.

### WP-X `b6r1/x-codex-disabled` (size S) - Decision 49

Depends on: nothing. Files: `security/exec_verify.py` **[P-DIR]** (`DisabledExecutable`, `ExecutableBinding.disabled = False`);
`core/bootstrap.py` **[P-LIST]** (`:200` selection, `executable_security["codex"]`, `main()` line); `core/route_entrypoint.py`
**[P-DIR]** (refusal layer 1, `build_dispatcher` layer 2, `CodexDisabled`); `core/f108_supervision.py` **[P-DIR]** (refusal);
`tests/test_codex_disabled.py` (new).

| # | Test | OS | Expected |
|---|---|---|---|
| X-T1 | `JARVIS_CODEX_BIN=disabled` → `rt.codex_executable.disabled`; no `executable configuration` blocker from Codex; `executable_security.codex == "DISABLED"` | L (real root-owned systemctl or `/bin/true` binding) | pass |
| X-T2 | same on Windows: systemctl binding still refuses `FD_EXEC_UNAVAILABLE` → blocker present (systemctl keeps full checks) | W | pass |
| X-T3 | unset, `""`, `Disabled`, `DISABLED`, `" disabled"`, `"disabled\n"`, `off`, `none`, `/disabled` → `INVALID_EXECUTABLE_CONFIG` or `FD_EXEC_UNAVAILABLE` blocker as today | W | pass |
| X-T4 | `JARVIS_SYSTEMCTL_BIN=disabled` → `INVALID_EXECUTABLE_CONFIG` blocker | W | pass |
| X-T5 | `DisabledExecutable.verify()` returns None; `open_bound()`/`run()` raise `ExecutableRefusal("EXECUTABLE_DISABLED")` | W | pass |
| X-T6 | `CodexCliDispatcher(executable=DisabledExecutable(), ...)` call → `CodexCliDispatchError` containing `EXECUTABLE_DISABLED`; spy: no `subprocess.run`/`Popen` | W | pass |
| X-T7 | `f108_output.managed_run(DisabledExecutable(), ...)` → `ExecutableRefusal`, no `Popen` | W | pass |
| X-T8 | `run_one_step` disabled, non-service step, preflight faked go → `dispatched False`, `refused "CODEX_DISABLED"`; no ledger file, no audit row, `build_dispatcher`/`MissionRunner` not called | W | pass |
| X-T9 | `build_dispatcher(rt, {})` disabled → `CodexDisabled` | W | pass |
| X-T10 | F-105 in both modes: `dispatcher.codex_bin` / `recovery.systemctl_bin` → `EXECUTABLE_OVERRIDE_FORBIDDEN` (precedes the disabled refusal) | W | pass |
| X-T11 | service-bearing step in disabled mode is NOT refused by `CODEX_DISABLED` and still routes only to `recovery_dispatcher` | W | pass |
| X-T12 | `continuous_cycle` step under disabled mode → non-dispatch result, no exception | W | pass |
| X-T13 | allowlist: production constructions of `CodexCliDispatcher` only in `route_entrypoint.build_dispatcher`; `ExecutableBinding` consumers only `bootstrap`, `codex_cli_dispatcher`, `f108_output`, `recovery_executor` | W | pass |
| X-T14 | `main()` prints `codex dispatch: DISABLED (every Codex dispatch path refuses)`; `checks` key set unchanged | W | pass |
| X-T15 | f108 supervision disabled → `F108_CODEX_DISABLED` before any store open | W | pass |

PASS: listed files only; `ExecutableBinding` logic unchanged except the class attribute; X-T1..T15 pass; suite green.

### WP-D `b6r1/d-enroll` (size M) - B6 enrollment command

Depends on: WP-A (branch from integration after A). Files: `deploy/cp0708/jarvis-safety-enroll` (new; root-executed,
safety-critical, not ScopeGuard-listed per Council Q6); `deploy/cp0708/README.md` ("Ceremony gates": the enroll CLI
implements P1 at protocol 2 with operator-attested INTENT, custody/quiescence attestation and fresh-host B0 inventory;
M1, C1, release, backup/restore and the signed off-host adapter remain unimplemented; exact LF SHA-256 of the new file
recorded after review); `tests/test_cp0708_enroll.py` (new, hermetic); `tests/test_cp0708_enroll_linux.py` (new, LR).
`deploy/cp0708/jarvis-safety-maintenance` unchanged. Seams (monkeypatched in tests, F10): `_require_root`, `_lock_anchor`,
`_list_store`, `_require_app_acl_free`, `_machine_id`, `_accounts`, `_writer_inventory(proc_root, systemctl, spool_root)`,
`_as_daemon`, `_env_file`.

| # | Test | OS | Expected |
|---|---|---|---|
| D-T1 | non-root (euid 1000) | W | exit 1 `REFUSED: must run as root`, nothing written |
| D-T2 | euid 0 with real uid ≠ 0; egid ≠ 0 | W | exit 1, nothing written |
| D-T3 | prepare with existing `[manifest, INSTALLED, db, wal, shm, journal, witness, store_other_entry, manifest_tmp, data_default_db, data_default_wal, state_default_db, state_default_symlink]` | W | manifest → exit 1 (Pb); defaults → exit 1 naming path; others → exit 4; nothing written |
| D-T4 | prepare and commit with HALT absent (fixture initialized without HALT, Council Q3) | W | exit 1 `HALT absent or unverifiable`; HALT never created |
| D-T5 | RESTART_BLOCK own deterministic bytes vs other bytes vs 0600 partial | W | own → continues to PREPARED; other/partial → exit 4 |
| D-T6 | prepare happy path | W | exit 0; manifest protocol 2 with reader uid; printed `manifest_sha256` == file hash; printed `intent_sha256` == sha256(canonical INTENT); RESTART_BLOCK present; DB/witness/INSTALLED absent |
| D-T7 | second prepare | W | exit 1 (Pb), nothing written |
| D-T8 | commit bad attestations `[manifest_sha, intent_sha, intent_utc, no_custody, no_continuous_custody, no_prior_flag, empty_authorization, authorization_201_chars]` | W | exit 1; INSTALLED absent; no DB |
| D-T9 | B0 findings `[daemon_uid_process, reader_uid_process, saved_uid, fs_uid, store_gid_group, gid_member, second_primary_gid_account, unit_active[each of 9], unit_enabled, writer_socket_enabled, cron_daemon, cron_reader, linger_daemon, linger_reader, atjob]` | W | exit 1, findings listed, nothing written |
| D-T10 | account checks `[daemon_has_supplementary, reader_in_store_gid, stateread_extra_member, reader_equals_daemon, passwd_vs_nss_mismatch]` | W | exit 1 |
| D-T11 | commit happy path | W | exit 0; last line starts `ENROLLED installation_id=` and contains `protocol=2`; `_read_db == (1,"ACTIVE","ARMED")`; witness `{1,id,1,ARMED}`; INSTALLED == INTENT; HALT bytes/identity unchanged; fresh-process worker exits 78 with sources exactly `{halt_file}`; enrollment proven by DB and witness read-backs and fresh status with HALT the sole source (Council Q3: no synthetic HALT removal) |
| D-T12 | crash then resume (injected exceptions) `[after_intent, after_db_create, p1_before_wal, p1_after_wal_switch_sidecars_left, p1_before_commit, after_p1_commit_before_close, witness_before_replace, after_witness, active_before_commit, active_crash_sidecars_left, after_active, before_verify]` | W | exit 3 naming step and state; HALT present; fresh worker 78; same command → exit 0, end state == D-T11 |
| D-T13 | unrecognized states `[installed_other_bytes, installed_partial_0600, db_root_root_0600, journal_present, witness_tmp_left, witness_tripped, epoch2, active_without_witness, foreign_entry, nonempty_bad_schema, manifest_uid_mismatch, manifest_protocol1, manifest_same_as_root]` | W | exit 4 (manifest_* → exit 1); no file changed |
| D-T14 | no production reference: grep `core/ security/ infrastructure/ capabilities/ jarvis_platform/ tools/` (excluding `deploy/cp0708/`) for `jarvis-safety-enroll`, `jarvis-safety-maintenance`, `_as_daemon` | W | no hits |
| D-T15 | HALT never written: spy on `Directory.publish/unlink/replace`, `os.unlink`, `os.replace`, `assert_flag`; names written only RESTART_BLOCK, manifest, INSTALLED, db, witness (allow `publish`'s own temp unlink, N4); AST: no `"HALT"` literal reaches a write/unlink; fd-count spy: `_as_daemon` called with only the lock fd pinned | W | pass |
| D-T16 | real `_as_daemon` without privilege (`skipif` not Linux or euid 0) | L | `setresuid` fails; parent exit 3/4 by state read; nothing changed |
| D-T17 | real child identity: daemon child resuid/resgid = manifest, caps 0, CapInh 0, `require_daemon` ok; reader child `require_reader` ok, store open EACCES | LR | pass |
| D-T18 | usage `[no_subcommand, unknown, extra_arg, bad_hex, missing_required, db_flag_given]` | W | exit 2, nothing written |
| D-T19 | kernel private API pinned: signatures of `safety._verify_open`, `_trip_sidecars`, `_sqlite_descriptor_identities`, `_read_db`, helper `_transition`; plus SHA-256 of `core/safety.py` and `core/safety_binding.py` recorded as a re-review trigger (F6.3) | W | pass |
| D-T20 | embedded `HELPER_SHA256` == git-blob hash; a modified helper → exit 1 before any import of `core` | W | pass |
| D-T21 | verify: S5 → exit 0 `VERIFIED`; S3 → exit 1 `NOT ENROLLED (state S3)`; other → 4; nothing written (F12 definition) | W | pass |
| D-T22 | anchor lock held → exit 1 | L | pass |
| D-T23 | real SIGKILL resume (F1 fix 4): on a root-owned tmp anchor/store (test monkeypatches `binding.ANCHOR`; never `/etc/jarvis`), `_as_daemon` fn kills itself (a) after the WAL switch, (b) after the P1 COMMIT before close, (c) after the ACTIVE COMMIT before close; then `cmd_commit` again | LR | each exit 3 then exit 0 with D-T11 end state; a hot `-journal` case → exit 4 |
| D-T24 | `suid_dumpable == 1` → exit 1; 0/2 → recorded in evidence | W | pass |
| D-T25 | env file `JARVIS_DATA`/`JARVIS_STATE` non-default → exit 1; absent → ok | W | pass |
| D-T26 | evidence record contains `"acknowledgement":"operator-attested"` and `"custody":"attested-not-verified"`; no on-host file created | W | pass |

PASS: only the four listed files plus no change to the helper (`git diff` empty); D-T1..T26 pass (T16/T17/T22/T23 may skip on
Windows only); the enroll file contains no `CREATE TABLE`, `INSERT`, `UPDATE`, no manifest construction of its own
(manifest bytes only from `binding.manifest_bytes`), `canonical(` only for the deterministic RESTART_BLOCK fields and the
INTENT rebuild; every write path is a helper/kernel primitive (reviewer maps each write to R1-R17); suite green.

### WP-B `b6r1/b-state-writer` (size L) - protocol and writer

Depends on: WP-A. Files: `core/state_protocol.py` **[P-DIR, added to P-LIST by WP-C]** (constants, verb table with socket and
exact arg schema, canonical encode/strict decode, `recvmsg` with `MSG_TRUNC`/`MSG_CTRUNC` checks, `SCM_CREDENTIALS`
pack/parse (`struct ucred` = 3×int32), error codes, exceptions `StateWriterUnavailable`, `StateWriterUncertain`,
`StateWriterRefused`, `StateWriterUnauthenticated`); `core/state_writer.py` **[P-DIR, added to P-LIST by WP-C]** (server
per section 3: `main()`, startup checks 3.10, listeners from `LISTEN_FDS`/`LISTEN_FDNAMES` (no `systemd` Python
package; parse the env per `sd_listen_fds(3)` and verify `LISTEN_PID == os.getpid()`), verb handlers, `_safety_components`,
`_status_child`, SWEEP_PASS body; because the writer must not import `core.reconciliation_sweep` (it imports
`core.bootstrap`/`core.mission_runner`), it carries its own `_load_failure_counts`/`_save_failure_counts` with the same
resource key `recovery_sweep_failure_counts` and the same CAS semantics as `reconciliation_sweep.py:93,104-121`, pinned
by B-T25); `deploy/state/jarvis-state-writer.socket`, `deploy/state/jarvis-state-writer.service`
(text exactly as section 8 Stage 5c); `deploy/apparmor/jarvis-state` (section 8 Stage 5c rules);
`tests/test_state_protocol.py`, `tests/test_state_writer.py` (hermetic, injected transport/creds/proc seams),
`tests/test_state_writer_linux.py` (L/LR), `tests/test_apparmor_profile_static.py`.

| # | Test | OS | Expected |
|---|---|---|---|
| B-T1 | verb table == exactly the 15 verbs of 3.4 with their sockets; no name contains ARM/RESET/RAISE/DELETE/CLEAR/SET/BEGIN/REWRITE | W | pass |
| B-T2 | framing: non-canonical, extra/missing key, wrong type, non-ASCII, depth 7, bad id → `ERR_MALFORMED`; unknown verb → `ERR_UNKNOWN_VERB`; wrong socket → `ERR_WRONG_SOCKET`; no store change | W | pass |
| B-T3 | oversize: 16385-byte request → `MSG_TRUNC` detected → refused; reply > 196608 → `ERR_REPLY_TOO_LARGE` | L (real socketpair SEQPACKET) | pass |
| B-T4 | replay of an id → `ERR_REPLAY`, no second row | W | pass |
| B-T5 | server peer: `SO_PEERCRED` uid ≠ reader uid (injected) → `ERR_PEER`; uid 0 → refused; request without `SCM_CREDENTIALS` → refused; creds uid ≠ peercred uid → refused | W (injected) + LR (real forked `setresuid` peers) | pass |
| B-T6 | `AUDIT_RECORD` all 4 phases append rows with actor `jarvis-peer:<actor>`; `verify_chain` intact; over-cap field / extra key / bad phase → no row | W | pass |
| B-T7 | `AUDIT_VERIFY`, `AUDIT_READ_RECENT` (limit 0/201 refused), `AUDIT_READ_BY_CORRELATION` (51 ids refused) | W | pass |
| B-T8 | `AUTONOMY_LOWER` to higher level → `ERR_AUTONOMY_RAISE`, level unchanged; lower ok; `by` prefixed | W | pass |
| B-T9 | ledger verbs mirror `IdempotencyLedger` results; `lease_seconds`/`max_attempts` args → `ERR_MALFORMED`; no BEGIN path exists | W | pass |
| B-T10 | `SAFETY_STATUS` on emulated protocol-2 stores: fields and order exactly 3.6; never sets the writer latch; DB/witness errors reported per field | W | pass |
| B-T11 | `TRIP`: both sinks confirmed → `TRIPPED`, `updated_by == "jarvis-peer:<by>"`; writer latched after; subsequent `SAFETY_STATUS` `writer_latched true` | W (emulated) + LR (real store on clone fixture) | pass |
| B-T12 | `SWEEP_PASS` peer binding: wrong cgroup, pid mismatch, dead pidfd, `ENOPROTOOPT` → `ERR_SWEEP_PEER`, no store touched | W (seams) + LR (real `systemd-run --unit` peers on the clone) | pass |
| B-T13 | `SWEEP_PASS` halt: writer latched → `HALTED`; status child halted → `HALTED`, no store touched; HALT appears between child #1 and child #2 (seam) → `HALTED_DURING_PASS`, heartbeat generation unchanged | W | pass |
| B-T14 | `SWEEP_PASS` accepted: heartbeat `last_swept_at` from writer clock; request with a time field → `ERR_MALFORMED`; second pass same peer or < 150 s → `ERR_SWEEP_RATE` | W | pass |
| B-T15 | `SWEEP_PASS` requires `verify_chain` intact and autonomy readable | W | pass |
| B-T16 | trip priority: 64 idle `control.sock` connections + 200 idle `state.sock` connections, then `TRIP` lands within 2 s | L | pass |
| B-T17 | rate limit: 101st request in a burst → `ERR_RATE`; refusal log lines rate-limited | W | pass |
| B-T18 | writer SIGKILL mid-`AUDIT_RECORD`: client gets `StateWriterUncertain`; after restart next append ok; `verify_chain` intact | L | pass |
| B-T19 | import closure of `core.state_writer`: no `capabilities.*`, `jarvis_platform.*`, `core.codex_cli_dispatcher`, `core.f108_*`, `core.recovery_executor`, `security.exec_verify`, `core.mission_runner`, `subprocess` | W | pass |
| B-T20 | startup refusals: protocol-1 manifest, uid ≠ daemon_uid, state dir wrong mode, `LISTEN_PID` mismatch → exit 78, no listener served | W/L | pass |
| B-T21 | filename constants in the writer equal `core.mission_runner.LEDGER_FILENAME`, `RECOVERY_GUARD_FILENAME`, `infrastructure.persistent_guards.RECOVERY_CLAIM_STATE_FILENAME` (test-time import) | W | pass |
| B-T22 | AppArmor static: no allow rule with `x/ix/px/cx/ux/Px/Cx/Ux/pix/cix`; contains `audit deny /** x,`; contains `signal (receive) peer=unconfined,`; no `include <abstractions/`; no `capability` allow; contains `deny network inet,` and `deny network inet6,`; negative control: the NTI r1 kit profile text fails | W | pass |
| B-T23 | unit static: socket/service text == section 8 Stage 5c byte for byte | W | pass |
| B-T24 | real `SCM_CREDENTIALS` on replies over a real socket pair across a `setresuid` fork: client sees writer uid/gid | LR | pass |
| B-T25 | writer failure-count helpers produce the same rows as `core.reconciliation_sweep._load/_save_failure_counts` on the same store (test-time import) | W | pass |

PASS: only listed files; writer imports per B-T19; no subprocess, no network; every verb handler maps 1:1 to an owner-side
call listed in 3.4; B-T1..T25 pass (L/LR on the clone); suite green.

### WP-C `b6r1/c-r1-client` (size L) - R1 runtime wiring, SafetyReader, clients

Depends on: A, P1, X, B (branch from integration after B). Files:
- `core/state_client.py` **[P-DIR → P-LIST]** (transport per 3.2/3.9; `RemoteAuditLog` (`record_*`, `verify_chain`,
  `read_recent`, `read_by_correlation`, `close`; `conn` raises `StateWriterRefused`); `RemoteAutonomyDial(AutonomyDial)`
  overriding `__init__`, `current` (errors → OBSERVE), `set_level` (`operator=True` → refused; else `AUTONOMY_LOWER`),
  `request_raise`/`pending_requests` → refused; `RemoteIdempotencyLedger` (`lookup`, `resume_action`, `claim` (non-default
  lease/attempts → refused client-side), `complete`, `fail`, `close`; `begin` → refused); `open_audit()`; `StateClient.sweep_pass()`).
- `core/safety_reader.py` **[P-DIR → P-LIST]** (`SafetyReader` per 1.4/3.6/3.7 with attributes `db_path`, `halt_file`,
  `bound_paths`, `_latch`, `status`, `assert_running`, `permits_new_work`, `trip`, `binding_report`, `enforcement_report`;
  `switch_for_environment(db_override, halt_override)` → SafetyReader in R1, KillSwitch in legacy).
- `core/bootstrap.py` **[P-LIST]**: R1 mode iff `"JARVIS_STATE" in os.environ`; `state = _resolve_state_path("JARVIS_STATE",
  ..., "STATE")`; layout guard (typed `StateConfigurationError` codes `STATE_OVERLAPS_DATA`, `STATE_OVERLAPS_WORKSPACE`,
  `STATE_OVERLAPS_APP`, `STATE_STORE_OUTSIDE`) if state equals/contains/is inside data, workspace or app, or if the effective
  audit/autonomy DB is not inside state; R1 defaults `JARVIS_AUDIT_DB=<state>/jarvis_audit.db`,
  `JARVIS_AUTONOMY_DB=<state>/jarvis_autonomy.db`; `self.state`; `self.kill_switch = SafetyReader(...)`;
  `default_safety_db = <state>/jarvis_safety.db` in R1 (legacy `<data>/...` unchanged); `forbidden_absolute` uses
  `resolve_runtime_protected_paths(self.state)` in R1; `self.audit = RemoteAuditLog`, `self.autonomy =
  RemoteAutonomyDial`, `self.ledger_factory` (legacy: `lambda: IdempotencyLedger(ledger_path(self))`); writer unreachable or
  unauthenticated at construction → `_store_blocker = "state writer unavailable: <CODE>"` (latched, same path as `:229-267`);
  manifest protocol ≠ 2 in R1 → `_store_blocker = "R1 mode requires safety manifest protocol 2"`; preflight adds blocker
  `legacy safety artifact present: <path>` for each existing `<data>/jarvis_safety.db{,.witness,-wal,-shm,-journal}` (lstat,
  any type; R1 only). Legacy mode: byte-identical behaviour and CLI output.
- `core/mission_runner.py` **[P-LIST]**: `ledger_path(rt)` → `<rt.state>/jarvis_intent.db` when `getattr(rt, "state", None)`;
  `:698` default ledger = `rt.ledger_factory()` when present; `:1659` path under `rt.state` when set.
- `core/route_entrypoint.py` **[P-DIR]**: `:527` `rt.ledger_factory()` when present; in R1, a service-bearing step returns
  `{"preflight", "dispatched": False, "refused": "RECOVERY_NOT_AVAILABLE_IN_R1"}` before `build_recovery_authorizer`
  (`:499-514`); `:367,:400` paths under `rt.state` when set.
- `core/reconciliation_sweep.py` **[P-DIR]**: R1 branch after `go`: `rt.state_client.sweep_pass(report_sha256=sha256(canonical
  preflight report))` and return its result shape `{"preflight", "swept", "results", "persistent_failures", "heartbeat_at",
  "refused"}`; legacy branch unchanged.
- `core/f108_supervision.py` **[P-DIR]**: R1 → `F108_NOT_AVAILABLE_IN_R1` before any store open.
- `security/scope_guard.py` **[P-LIST]**: `FORBIDDEN_RELATIVE` += `core/state_protocol.py`, `core/state_writer.py`,
  `core/state_client.py`, `core/safety_reader.py` (additions only).
- `security/protected_state_registry.py` **[P-LIST]**: matching `SourceArtifact` entries; docstring: runtime artifacts resolve
  under `JARVIS_STATE` in R1 mode; resolver unchanged.
- `jarvis_platform/daemon/intake.py` (`:231-248` → `switch_for_environment`; `:251-254` → `open_audit()` in R1),
  `jarvis_platform/report/morning.py` (R1: `open_audit()`; `_audit_rows` uses `read_by_correlation`; no `ReadOnlyAuditLog`
  by path in R1), `jarvis_platform/tools/computer.py` (`:266-276` → `switch_for_environment`, passing only explicit env
  overrides), `jarvis_platform/api/server.py` (`:497-503` → `read_recent` when the audit object has it, never `.conn` in R1),
  `jarvis_platform/__main__.py` (`:138` → `rt.ledger_factory()`), `jarvis_platform/sim/harness.py` (assert legacy mode;
  refuse in R1), `capabilities/demo_harness.py`, `capabilities/memory_documents_integration_harness.py` (refuse in R1).
- Tests: `tests/test_r1_runtime.py`, `tests/test_safety_reader.py`, `tests/test_state_client.py`,
  `tests/test_r1_constructor_allowlist.py`, `tests/test_r1_linux.py` (L/LR), updates to `tests/test_protected_state_registry.py`.

| # | Test | OS | Expected |
|---|---|---|---|
| C-T1 | legacy mode unchanged: every existing test in `test_bootstrap.py`, `test_bootstrap_state_paths.py`, `test_h0.py`, `test_halt_parent.py`, `test_protected_state_registry.py`, `test_route_entrypoint.py`, `test_continuous_cycle.py`, `test_reconciliation_scheduler.py` passes; CLI output on a fixture byte-identical to the pre-C integration commit | W | pass |
| C-T2 | R1: every RuntimeArtifact id resolves under `JARVIS_STATE`; id set == legacy id set; none under data | W | pass |
| C-T3 | R1 `forbidden_absolute` + `safety_paths`: same multiset of ids/suffixes as legacy, default safety name relocated to state | W | pass |
| C-T4 | `JARVIS_STATE` blank/`:memory:`/`file:`/relative/NUL/whitespace → `StateConfigurationError` codes `STATE_*` | W | pass |
| C-T5 | layout guard cases (state == data; state under data/workspace/app; data under state; audit DB outside state) → typed refusal before any resource | W | pass |
| C-T6 | writer unreachable/unauthenticated → `_store_blocker "state writer unavailable: <CODE>"`, latch set, `go False` | W | pass |
| C-T7 | R1 + protocol-1 manifest → blocker | W | pass |
| C-T8 | SafetyReader composition matrix: each reply field case of 3.6 → exact source and detail string; HALT checked last locally; detail for HALT-only == `halt file present: /etc/jarvis/HALT` | W (fake transport) | pass |
| C-T9 | reply authentication: creds uid/gid wrong, nonce wrong, > 2.0 s, digest/installation mismatch, protocol ≠ 2, socket path not root-owned, socket inode wrong owner/mode → `fail_closed` `state writer unavailable: <CODE>` | W (seams) + LR (real impostor listener run as root on a scratch path) | pass |
| C-T10 | trip: latch set before send; writer reply TRIPPED + confirming status → `TripResult`; lost reply → `TripPersistenceError` with `UNCERTAIN`; writer reports FAILED sink → error; latch never cleared | W | pass |
| C-T11 | `RemoteAuditLog`/`RemoteAutonomyDial`/`RemoteIdempotencyLedger` return types equal the local classes' for the same operations (in-process writer over a fake transport) | W | pass |
| C-T12 | MissionRunner end-to-end non-recovery step in R1 over a real in-process writer on a socketpair: INTENT/AUTHORIZATION/OUTCOME rows and ledger rows written by the writer, none by the client | L | pass |
| C-T13 | uncertain INTENT (writer drops reply) → step not dispatched, dispatcher spy not called | W | pass |
| C-T14 | R1 recovery step → `RECOVERY_NOT_AVAILABLE_IN_R1`; no guard/authorizer/claim store opened | W | pass |
| C-T15 | R1 F-108 → `F108_NOT_AVAILABLE_IN_R1` | W | pass |
| C-T16 | intake `submit` in R1 writes its audit row via the writer (T27 of F-093 review) | W | pass |
| C-T17 | morning report in R1: chain status via `AUDIT_VERIFY`, rows via `AUDIT_READ_BY_CORRELATION` (T28) | W | pass |
| C-T18 | API audit view in R1 uses `read_recent`, never `.conn` | W | pass |
| C-T19 | `computer.check_halt` and intake halt check use `switch_for_environment`; no `<data>` default db override | W | pass |
| C-T20 | sweep R1: preflight refused → no `SWEEP_PASS` (spy); go → exactly one `SWEEP_PASS`, role literal still `reconciliation_sweep` | W | pass |
| C-T21 | legacy safety artifact presence blocker for each of 5 names incl. a dangling symlink (R1 only; legacy mode: no such blocker) | W/L | pass |
| C-T22 | DAC truth (non-root proxy): tmp state dir 0510 + files 0400 → ScopeGuard ENFORCED; `chmod u+w` a file → ADVISORY naming it; parent `u+w` → ADVISORY naming parent | L | pass |
| C-T23 | registry lockstep includes the four new files (`tests/test_protected_state_registry.py`) | W | pass |
| C-T24 | constructor/raw-access allowlist (section 2 grep gate) | W | pass |
| C-T25 | `ledger_path(rt)` → `<state>/jarvis_intent.db` with `rt.state`, legacy otherwise | W | pass |
| C-T26 | `RemoteAutonomyDial.set_level(..., operator=True)` refused; `current()` on writer error → OBSERVE | W | pass |
| C-T27 | reader-side `binding_report` reads RESTART_BLOCK locally; `enforcement_report` uses `require_reader` | W/L | pass |
| C-T28 | no persistent weakening across modes: an R1 `Runtime` never constructs `AuditLog`/`AutonomyDial`/`IdempotencyLedger`/`KillSwitch` locally (spy) | W | pass |

PASS: listed files only; `scope_guard.py` diff = four added `FORBIDDEN_RELATIVE` lines; registry diff = four `SourceArtifact`
entries + docstring; no RuntimeArtifact removed or reclassified; `core/audit_log.py`, `core/autonomy.py`, `core/idempotency.py`,
`infrastructure/persistent_guards.py`, `infrastructure/guards.py`, `core/safety.py`, `core/safety_binding.py` byte-identical to
the integration commit C branched from (a builder who needs a change STOPs and reports); C-T1..T28 pass; suite green.

### WP-E `b6r1/e-ops-runbook` (size M/L) - units, scripts, runbook, sync tests

Depends on: B (unit text), C (env variables), D (CLI). Files: `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` (section 8);
`deploy/env/jarvis.env.template` (engine; Stage 5 mirror); `deploy/systemd/jarvis-reconciliation-sweep.service` (engine;
Stage 9b mirror; ordering lines only); root `deploy/systemd/jarvis-platform.service` (unit of record; section 8 Stage 9);
root `deploy/nightshift/jarvis-nightshift.service` (drop `/srv/jarvis/safety` from `ReadWritePaths`); `deploy/state/jarvis-verify-stopped`
(new root script), `deploy/state/jarvis-state-tripwire` (new root script), `deploy/state/jarvis-state-tripwire.service`,
`deploy/state/jarvis-state-tripwire.timer` (new); `tests/test_deploy_runbook_sync.py` (`MIRRORS` += the two writer units and
two tripwire units at stage `5c`; `MIRROR_DIRS` unchanged unless the test requires mirrored files to sit in a mirror dir, in
which case add `deploy/state` and mirror the two scripts too); root `deploy/wsl/provision-jarvis-kernel.sh`,
`deploy/wsl/bootstrap-in-wsl.sh` (R1 accounts, `/srv/jarvis/state` 0710, store `root:jarvis-state 1771`; not run);
`tests/platform/deploy/test_wsl_deploy_w8_w9.py`, `tests/deploy_nightshift/test_nightshift_host_scripts.py`,
root `deploy/nightshift/OWNER-CHECKLIST.md` (only where the mirrored text changes; Stage 5b STOP stays, F13);
`tests/test_verify_stopped.py`, `tests/test_tripwire.py` (new).

`jarvis-verify-stopped <unit>` (root; Council O-5, r2 rec 4): before stop the caller passes the captured cgroup path
(`systemctl show -p ControlGroup`); after stop requires the cgroup directory absent or `cgroup.events` `populated 0`; no
process with any real/effective/saved/fs uid of `jarvis-state` (`/proc/*/status`); if AppArmor is enabled
(`/sys/module/apparmor/parameters/enabled` = `Y`), no process whose `/proc/*/attr/current` starts with `jarvis-state`;
unreadable `attr/current` = unverifiable = failure (finding 11). Any survivor or unverifiable: if `/etc/jarvis/HALT` is
absent, create it root:root 0644 + fsync file and dir (never modify an existing HALT); exit 1; journal line
`JARVIS-VERIFY-STOPPED-FAIL`. Never trusts `Result=`.
`jarvis-state-tripwire` (root oneshot, timer 60 s; only meaningful with AppArmor enforced): reads the kernel journal after a
stored cursor (`/var/lib/jarvis-tripwire/cursor`, root 0600 in root 0700); a DENIED record for `profile="jarvis-state"`
with operation in {exec, mmap with x, signal send, ptrace, network, unix connect to a non-allowed path, write to a
non-granted path}, or a rate-limit/audit-loss notice → if HALT absent create it as above; journal alert
`JARVIS-TRIPWIRE-ALERT`. Allowlist exactly: `getattr` on disconnected paths for inherited stdout/`/dev/null`. One-way. With
AppArmor absent it prints `tripwire: NOT APPLICABLE (AppArmor absent)` and exits 0 without claiming PASS. `--dry-run`
prints the action it would take and writes nothing.

| # | Test | OS | Expected |
|---|---|---|---|
| E-T1 | runbook sync: env template, sweep service/timer, writer socket/service, tripwire service/timer == runbook blocks byte for byte | W | pass |
| E-T2 | unit of record: root `deploy/systemd/jarvis-platform.service` == Stage 9 block; no `/srv/jarvis/safety` in its `ReadWritePaths`; has `Wants=` and `After=` of the writer socket | W | pass |
| E-T3 | sweep unit diff vs base == the two ordering lines only | W | pass |
| E-T4 | verify-stopped on fake `/sys/fs/cgroup` + `/proc` trees: clean → 0; populated → 1 + HALT created when absent; HALT present → untouched; jarvis-state survivor → 1; unreadable attr with AppArmor on → 1 | W (fake roots) | pass |
| E-T5 | tripwire parser on sample journal lines: each security DENIED class alerts; allowlisted getattr does not; audit-loss notice alerts; AppArmor absent → `NOT APPLICABLE`; `--dry-run` writes nothing | W | pass |
| E-T6 | WSL scripts static: create `jarvis-state`, `jarvis-stateread`, `/srv/jarvis/state` 0710, store `root:jarvis-state 1771`; no Stage 5b enrollment; no unit start | W | pass |
| E-T7 | nightshift unit: no `/srv/jarvis/safety`; existing nightshift tests pass | W | pass |
| E-T8 | runbook text gates: Stage 5b STOP box still present; Stage 6 and 9b F-093/F-094 STOP boxes still present with the remedy pointer; Stage 2/5b contain no `rm -f /etc/jarvis/HALT` and no deletion loop | W | pass |

PASS: listed files only; E-T1..T8 pass; suite green; no unit is enabled or started by any script.

---
## 7. VM proof plan (disposable linked clones of `jarvis-cleanbase`; never `jarvis-gateb2`, never cleanbase itself)

Who: an Opus agent after independent review of the exact integrated candidate and recorded HP authorization (Council
Q4); Javed keeps the #83 P1-P4 checklist (Decision 22) and the second-person check. Code: `git archive` of
`b6r1/integration` at the reviewed commit. Downloads: none planned (Decision 11 limit applies; `apparmor` and
`apparmor_parser` ship with Ubuntu 24.04; if anything is missing, STOP and ask). Write every guest script on the host as
**LF, no BOM**, copy with `scp`; never pipe strings into `ssh` (standing lesson). Every guest block runs under
`set -euo pipefail` and records command, stdout, stderr, exit code into a log copied back with SHA-256.

Two clones: **Clone A `jarvis-b6r1-a-<yymmdd>`: HALT asserted from Stage 2 to deletion.** **Clone B
`jarvis-b6r1-v9-<yymmdd>`: the single Decision 50 clone, V9 only.** Neither clone is the WSL2 host.

### 7.1 Host side (both clones)

H1 `VBoxManage showvminfo jarvis-cleanbase --machinereadable > pre-cleanbase.txt`, same for `jarvis-gateb2`; both
`VMState="poweroff"`; SHA-256 of the gateb2 state-record files as in the NTI runs. H2 `VBoxManage clonevm jarvis-cleanbase
--snapshot clean-base --options link --name <clone> --register`; delete the inherited 2222 NAT rule (name from
`showvminfo`); `--natpf1 "<clone>,tcp,127.0.0.1,<free port>,,22"` (free port from `Get-NetTCPConnection`);
`startvm --type headless`. H3 `git archive --format=tar <commit> 01-CORE-ENGINE > app.tar`; record SHA-256; `scp`; guest
`sha256sum` must match.

### 7.2 Clone A (HALT asserted throughout)

| Step | Action (guest unless noted) | Expected / recorded |
|---|---|---|
| A0 | platform record: `uname -r`, `/proc/version_signature`, `systemctl --version`, `python3 -VV`, `python3 -c 'import sqlite3;print(sqlite3.sqlite_version)'`, `cat /sys/module/apparmor/parameters/enabled`, `aa-status --enabled; echo $?`, `/proc/sys/fs/suid_dumpable`, `/proc/sys/kernel/yama/ptrace_scope`, `/etc/machine-id` (inherited from cleanbase, disclosed), `SO_PEERPIDFD` probe (Python socketpair `getsockopt(SOL_SOCKET, 77)`) | recorded; `suid_dumpable` ≠ 1 |
| A1 | Stage 2 (section 8 text) verbatim | accounts `jarvis`, `jarvis-state`, group `jarvis-stateread` (members `jarvis`); `/srv/jarvis/safety` `root:jarvis-state 1771`; `/srv/jarvis/state` `jarvis-state:jarvis-stateread 710`; HALT `root:root 644 1`; the non-mutating write checks print PASS. Record **H0** = `stat` + `sha256sum /etc/jarvis/HALT` |
| A2 | Stage 3 (extract to `/srv/jarvis/app`, `chown -R root:root`, `chmod -R go-w`, workspace `jarvis:jarvis 0750`); Stage 4 skipped (proof uses `/usr/bin/python3 -I -B`; kernel is stdlib-only); Stage 5 env (section 8 template) | recorded |
| A3 | pre-run hash check (Stage 5b Step 0): `sha256sum` of `jarvis-safety-enroll` and the helper == reviewed LF values | equal |
| A4 | pre-enrollment preflight as `jarvis` (Stage 6 command with `/usr/bin/python3 -B`) | exit 1; `safety binding verified: False`; a `safety binding unavailable` blocker |
| A5 | negative: `sudo -u jarvis /usr/bin/python3 -I .../jarvis-safety-enroll prepare ...`; same for `commit` and `verify` | exit 1 `REFUSED: must run as root` each; `ls -la /etc/jarvis /srv/jarvis/safety /srv/jarvis/state` unchanged |
| A6 | negative B0: `sudo -u jarvis-state sleep 300 &` then `prepare`; kill it; `sudo -u jarvis sleep 300 &` then `prepare`; kill it | exit 1 listing the pid each time; nothing written |
| A7 | LR suites as root: `python3 -I -B -m pytest -q tests/test_cp0708_enroll_linux.py tests/test_safety_layout_v2.py tests/test_state_writer_linux.py tests/test_r1_linux.py` (D-T17, D-T22, D-T23, A-T5, B-T5, B-T11, B-T12, B-T24, C-T9 run on root-owned tmp trees, never `/etc/jarvis`) | all pass; D-T23 kill matrix recorded (sidecar presence after the WAL switch: the UNVERIFIED item of 4.7) |
| A8 | `prepare --daemon-user jarvis-state --reader-user jarvis | tee prepare.out`; copy `prepare.out` off the guest (proof's off-host archive; custodian confirmation recorded on the host before A10, Council Q1) | exit 0 `PREPARED`; manifest has `protocol_version 2` and `reader_uid`; `sha256sum` == printed |
| A9 | negative: `commit` with a wrong `--intent-sha256` | exit 1; `test ! -e /etc/jarvis/INSTALLED` |
| A10 | `commit ... | tee commit.out`; copy off | exit 0; last line `ENROLLED installation_id=... protocol=2 epoch=1 state=ACTIVE/ARMED witness=ARMED halted_by=HALT restart_block=PRESENT` |
| A11 | root listing `sudo stat -c '%U:%G %a %h %n'` of store and entries | store `root:jarvis-state 1771`; `jarvis_safety.db root:jarvis-state 660 1`; witness `jarvis-state:jarvis-state 640 1`; optional `-wal/-shm jarvis-state:jarvis-state 660 1`; nothing else |
| A12 | Stage 5b Step 5 (non-mutating) block | `PASS: neither service account can write the B6 safety state; jarvis cannot read it` |
| A13 | idempotency: re-run the same `commit`; re-run `prepare`; `verify` | `ALREADY ENROLLED (verified)` exit 0 with manifest/INSTALLED/RESTART_BLOCK/DB/witness SHA-256 unchanged; `prepare` exit 1 (Pb); `verify` exit 0 `VERIFIED` |
| A14 | Stage 5c (section 8): install writer units + profile, `apparmor_parser -r -W`, `systemd-analyze verify`, `systemctl start jarvis-state-writer.socket` (not enable) | verify clean; `ls -l /run/jarvis-state` = dir `root:root 755`, sockets `srw-rw---- jarvis-state jarvis` |
| A15 | first connection: `sudo -u jarvis /usr/bin/python3 -I -B -c` client `PING`; outside: `systemctl show -p MainPID`, `/proc/<pid>/attr/current`, `/proc/<pid>/status` | `jarvis-state (enforce)`; NoNewPrivs 1; CapEff/CapPrm/CapBnd 0; uid/gid = jarvis-state; state files `jarvis-state:jarvis-state 600` |
| A16 | socket-activation auth proof (CQ-2): from a `jarvis` process print `SO_PEERCRED` of the client socket and the `SCM_CREDENTIALS` of the reply | `SO_PEERCRED` = pid 1 uid 0 (review finding 2 reproduced); reply creds uid/gid = jarvis-state, pid = writer MainPID |
| A17 | Stage 6 preflight as `jarvis` inside `systemd-run --wait --pipe --uid=jarvis --gid=jarvis -p NoNewPrivileges=yes -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p "ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock" -p EnvironmentFile=/etc/jarvis/jarvis.env -p WorkingDirectory=/srv/jarvis/app /usr/bin/python3 -B -m core.bootstrap preflight` | **GO-READY shape:** exit 1; `halted:   True`; `safety binding verified: True`; `restart block: PRESENT (service enforcement unverified)`; `codex dispatch: DISABLED (every Codex dispatch path refuses)`; every check line `[ok  ]` incl. `scope_guard_os_enforced = True`, `kill_switch_os_enforced = True`, `audit_chain_intact = True`, `executable_identity_bound = True`; exactly one blocker `kill switch halted: halt file present: /etc/jarvis/HALT; halt file present: /etc/jarvis/HALT` |
| A18 | real units under HALT: install `jarvis-platform.service` and the sweep service (Stage 9/9b text, not enabled); `systemctl start` each; `systemctl stop`; `is-active` | each start fails; journal `JARVIS-HALT-REFUSAL`, ExecStartPre status 3; units inactive, not enabled |
| A19 | negative controls (each fails closed; reverted where stated; none touches HALT): (a) `chmod o+w /srv/jarvis/state/jarvis_autonomy.db` → A17 preflight: `scope guard is advisory` naming that file; revert `chmod o-w`; (b) `systemctl stop jarvis-state-writer.socket jarvis-state-writer.service` → blockers incl. `state writer unavailable: CONNECT`; `systemctl start jarvis-state-writer.socket`; (c) as `jarvis`: `open(..., 'r+')` and `sqlite3.connect` on each state DB and the safety DB → `PermissionError`; (d) forged requests from `jarvis`: verbs `ARM`, `RAISE`, `DELETE`, `CLEAR`, `LEDGER_BEGIN`, `AUTONOMY_LOWER` upward, 16385-byte frame, non-canonical bytes, repeated id, `SWEEP_PASS` from a shell → `ERR_UNKNOWN_VERB`/`ERR_AUTONOMY_RAISE`/truncation refusal/`ERR_MALFORMED`/`ERR_REPLAY`/`ERR_SWEEP_PEER`; SHA-256 of every state DB (root, writer idle) unchanged except refusal-free reads; (e) `sudo -u nobody` connect → `EACCES` (DAC, disclosed, not a peer check); (f) `sudo -u jarvis test -w /run/jarvis-state` fails; (h) `sudo install -o jarvis -g jarvis -m 600 /dev/null /srv/jarvis/data/jarvis_safety.db` → A17: blocker `legacy safety artifact present: /srv/jarvis/data/jarvis_safety.db`; root removes that scratch file; (g) R1 + protocol-1 manifest: **NOT RUN on VM** (would require replacing the enrolled manifest); hermetic C-T7 | as stated |
| A20 | F-094 under HALT: start the real sweep unit → exit 3; then `systemd-run --wait --pipe --uid=jarvis --gid=jarvis` with the identical Stage 9b confinement (`NoNewPrivileges ProtectSystem=strict ProtectHome PrivateTmp ReadWritePaths=/srv/jarvis/data ProtectKernelTunables ProtectKernelModules ProtectControlGroups RestrictSUIDSGID LockPersonality CapabilityBoundingSet=`) minus the ExecStartPre, running `python3 -B -m core.reconciliation_sweep` | exit 2; JSON `"role": "reconciliation_sweep"`, `workspace_writable: false`, no `workspace not writable` blocker, exactly the HALT blocker; writer journal has no `SWEEP_PASS` |
| A21 | inside that confinement: `PING` on `state.sock` ok; write in workspace → `EROFS`; write in data ok | as stated |
| A22 | stop verification (O-5): capture `ControlGroup`; `systemctl stop jarvis-state-writer.socket jarvis-state-writer.service`; `jarvis-verify-stopped`; negative control: throwaway `systemd-run --uid=jarvis-state -p KillMode=none sh -c 'sleep 600 & sleep 1'` stopped → verifier exit 1 naming the survivor, **HALT already present → untouched** (H0 unchanged); root kills the survivor; restart the socket | positive exit 0; negative exit 1 |
| A23 | tripwire (AppArmor enforced on the VM): throwaway `systemd-run -p AppArmorProfile=jarvis-state --uid=jarvis-state /usr/bin/python3 -I -c "import os; os.execv('/bin/true',['true'])"` → `EACCES`; run the tripwire service once | alert line `JARVIS-TRIPWIRE-ALERT`; HALT untouched (H0); allowlisted getattr lines produce no alert; `--dry-run --assume-halt-absent` prints `would create /etc/jarvis/HALT` and writes nothing |
| A24 | operator raise (finding 10): `sudo runuser -u jarvis-state -- /usr/bin/python3 -I -B -c "<AutonomyDial(<state>/jarvis_autonomy.db).set_level(PROPOSE, by='operator', operator=True)>"`; then `jarvis` `AUTONOMY_LOWER` to `ACT_AND_REPORT`; then to `OBSERVE` | `AUTONOMY_CURRENT` = PROPOSE; upward → `ERR_AUTONOMY_RAISE`; OBSERVE restored |
| A25 | HALT still asserted | `stat` = `root:root 644 1`, SHA-256 == H0 |
| A26 | fresh status as `jarvis` (`SafetyReader().status()`) | `sources == [halt_file]` |
| A27 | trip (last): as `jarvis` `SafetyReader().trip("vm proof", by="proof")` | `code TRIPPED`, confirmed by `SAFETY_STATUS`; sources then include `database`, `witness`, `halt_file`, `process_latch`; DB `updated_by = "jarvis-peer:proof"`; writer journal `TRIP` from uid jarvis; `enroll verify` → exit 4; `enroll commit` re-run → exit 4 |
| A28 | optional hermetic suite as an unprivileged user | counts recorded |
| A29 | teardown: tar logs + outputs, SHA-256, copy off; poweroff; `VBoxManage unregistervm <clone> --delete`; `list vms` | only original VMs; gateb2 state records byte-identical; cleanbase `showvminfo` diff = linked-clone media churn only |

Recorded as **NOT RUN** on clone A: HALT-absent refusal (Council Q3; D-T4 only); R1 with a protocol-1 manifest (C-T7 only);
`SWEEP_PASS` HALT-during-pass (B-T13 only).

### 7.3 Clone B `jarvis-b6r1-v9-<yymmdd>` (Owner Decision 50; the only HALT removal anywhere)

| Step | Action | Expected |
|---|---|---|
| V9-0 | H1-H3; A0-A3, A8, A10, A11, A14, A15 scripted (same commands) | as clone A |
| V9-1 | install the sweep service + timer (Stage 9b text; timer **not** enabled) | `systemd-analyze verify` clean |
| V9-2 | A17 preflight | GO-READY shape |
| V9-3 | release (proof script, logged): `sudo rm -- /etc/jarvis/HALT`; `sudo systemctl restart jarvis-state-writer.service`; `SAFETY_STATUS` from `jarvis` | HALT absent; `writer_latched false`; `RESTART_BLOCK` stays (CQ-4) |
| V9-4 | A17 preflight again | exit 0, `Preflight passed. All known protected paths passed writability checks.`, every check `[ok  ]`, no blockers |
| V9-5 | `sudo systemctl start jarvis-reconciliation-sweep.service` (once) | exit 0; JSON `swept: true`; writer journal: `SWEEP_PASS` accepted from uid jarvis, cgroup `/system.slice/jarvis-reconciliation-sweep.service`; heartbeat generation +1; `last_swept_at` within 5 s of the journal timestamp; `_heartbeat_admissible` true (read via `runuser -u jarvis-state`) |
| V9-6 | start the sweep unit again at once; `SWEEP_PASS` from a `jarvis` shell | `ERR_SWEEP_RATE` (generation unchanged); `ERR_SWEEP_PEER` |
| V9-7 | Codex-disabled at real GO: as `jarvis`, `python3 -B -m core.route_entrypoint` with a non-service step payload (valid STRICT mission id) | `dispatched: false`, `refused: "CODEX_DISABLED"`; `LEDGER_LOOKUP` null; no INTENT row for that correlation |
| V9-8 | re-assert HALT: `sudo touch /etc/jarvis/HALT; sudo chown root:root /etc/jarvis/HALT; sudo chmod 0644 /etc/jarvis/HALT`; A17; start the sweep unit | GO-READY shape; sweep exit 3 |
| V9-9 | teardown as A29; clone deleted | as A29 |

### 7.4 After the clones: WSL2 `jarvis-kernel`

Only after the owner enables the hypervisor (Decision 34). Allowed without further authorization: read-only probes
(`cat /sys/kernel/security/lsm`, `cat /sys/module/apparmor/parameters/enabled`, `ls /sys/kernel/security/apparmor/`,
`uname -r`, `SO_PEERPIDFD` probe, `stat -f -c %T /sys/fs/cgroup`, `findmnt -n -o TARGET --target /srv/jarvis/safety`).
Any write-bearing step (Stage 2, enrollment, units) needs explicit host-specific authorization and **human execution**
with HALT asserted (Council Q5). V9 never runs there.

**Stays UNVERIFIED on WSL2 until its own proof:** AppArmor presence/enforcement (if absent: record ABSENT; arming then
needs a separately approved configuration, O-5); `SO_PEERPIDFD` (kernel ≥ 6.5; absent → no heartbeat ever, recovery stays
disabled); cgroup v2 `cgroup.events` (verify-stopped fails closed without it); `/dev/kmsg` → journald DENIED transport
(tripwire degraded); `SCM_CREDENTIALS` behaviour on the Microsoft kernel; SAME_AS_ROOT for `/etc/jarvis` and identity
self-bind for the store; systemd version behaviour of `AppArmorProfile=` when AppArmor is absent; SQLite sidecar
mode/owner. ENFORCED on WSL2 means "against the `jarvis` uid inside the distro" only (`wsl -u root` and Windows-side VHDX
access bypass DAC; Decision 34 W4).

---

## 8. Runbook changes (`02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`, applied only by WP-E)

Line numbers are at `2be407b`. "Replace" = exact replacement text; keep every other line.

### 8.1 Stage 2

(a) In the jarvis account block (`:143-146`), replace the condition fragment `"$(id -G jarvis)" != "$gid" ||` with:
```
      ! { [ "$(id -G jarvis)" = "$gid" ] ||
          [ "$(id -G jarvis)" = "$gid $(getent group jarvis-stateread | cut -d: -f3)" ]; } ||
```
(b) Insert after `:151` (after the jarvis block's closing fence) a new block:
```bash
( set -euo pipefail
# F-093 R1: the state writer's own account. It owns every protected runtime store; jarvis never does.
if ! getent passwd jarvis-state >/dev/null; then
  if getent group jarvis-state >/dev/null; then
    echo 'STOP: jarvis-state group exists without the expected account' >&2; exit 1
  fi
  sudo useradd --system --user-group --no-create-home \
    --home-dir /nonexistent --shell /usr/sbin/nologin jarvis-state
fi
IFS=: read -r s_account _ s_uid s_gid _ s_home s_shell < <(getent passwd jarvis-state)
sys_uid_max=$(awk '$1 == "SYS_UID_MAX" {print $2}' /etc/login.defs)
sys_uid_max=${sys_uid_max:-999}
if [[ "$s_account" != jarvis-state || "$s_uid" -eq 0 || "$s_uid" -gt "$sys_uid_max" ||
      "$s_home" != /nonexistent || "$s_shell" != /usr/sbin/nologin ||
      "$(id -gn jarvis-state)" != jarvis-state || "$(id -G jarvis-state)" != "$s_gid" ||
      -n "$(getent group jarvis-state | cut -d: -f4)" ||
      "$(awk -F: -v g="$s_gid" '$4 == g' /etc/passwd | wc -l)" -ne 1 ||
      "$(sudo passwd -S jarvis-state | awk '{print $2}')" != L ]]; then
  echo 'STOP: incompatible jarvis-state account; review it, do not silently alter it' >&2
  exit 1
fi
# Traverse-only group for /srv/jarvis/state: exactly one member, jarvis.
getent group jarvis-stateread >/dev/null || sudo groupadd --system jarvis-stateread
id -nG jarvis | tr ' ' '\n' | grep -qx jarvis-stateread || sudo usermod -a -G jarvis-stateread jarvis
test "$(getent group jarvis-stateread | cut -d: -f4)" = jarvis ||
  { echo 'STOP: jarvis-stateread members must be exactly jarvis' >&2; exit 1; }
for a in jarvis jarvis-state; do
  sudo test ! -e "/var/lib/systemd/linger/$a" || { echo "STOP: linger enabled for $a" >&2; exit 1; }
done
)
```
(c) In the sudo review paragraph (`:153-157`) replace `sudo -l -U jarvis` with `sudo -l -U jarvis` and `sudo -l -U jarvis-state`.
(d) In the layout block replace `:180-182` with:
```bash
# B6 safety store (layout v2, F-093 R1): root-owned, sticky; the state writer's group (jarvis-state)
# may create files (SQLite sidecars, witness); others (jarvis) may only traverse. Fresh host only.
if sudo test -e /srv/jarvis/safety && [ -n "$(sudo ls -A /srv/jarvis/safety)" ]; then
  echo 'STOP: /srv/jarvis/safety is not empty; prior safety state needs a separately authorized migration' >&2; exit 1
fi
sudo install -d -o root -g jarvis-state -m 1771 /srv/jarvis/safety
# Protected runtime state (audit, autonomy, ledger, recovery stores): owned by jarvis-state;
# jarvis may only traverse (to let ScopeGuard stat each file), never read or write.
sudo install -d -o jarvis-state -g jarvis-stateread -m 0710 /srv/jarvis/state
# Root-only destination for backups of protected state (Stage 12).
sudo install -d -o root -g root -m 0700 /srv/jarvis/backups-protected
```
(e) Replace `:200` with:
```bash
test "$(stat -c '%U:%G %a %F' /srv/jarvis/safety)" = "root:jarvis-state 1771 directory" || { echo 'STOP: safety store' >&2; exit 1; }
test "$(sudo stat -c '%U:%G %a %F' /srv/jarvis/state)" = "jarvis-state:jarvis-stateread 710 directory" || { echo 'STOP: state dir' >&2; exit 1; }
```
and add `/srv/jarvis/state` to the ACL check argument list at `:207`.
(f) Replace `:235-243` ("Verify jarvis genuinely cannot clear its own halt" through "decoration.") with:
```
**Verify neither service account can clear the halt (non-mutating):**

    ( set -euo pipefail
    for p in /etc/jarvis /etc/jarvis/HALT; do
      for a in jarvis jarvis-state; do
        if sudo -u "$a" test -w "$p"; then echo "STOP: $a can write $p" >&2; exit 1; fi
      done
    done
    echo 'PASS: neither jarvis nor jarvis-state can write /etc/jarvis or HALT'
    )

**STOP unless it prints PASS.** If either account can write there, the kill switch is decoration.
```

### 8.2 Stage 5

Replace the DEPLOY-SYNC block `:454-477` (and `deploy/env/jarvis.env.template` body) with:
```ini
JARVIS_HOME=/srv/jarvis
JARVIS_APP=/srv/jarvis/app
JARVIS_WORKSPACE=/srv/jarvis/app/workspace
JARVIS_DATA=/srv/jarvis/data
# F-093 R1: protected runtime state lives here, owned by jarvis-state (Stage 2); its presence selects R1 mode.
JARVIS_STATE=/srv/jarvis/state

JARVIS_HALT_FILE=/etc/jarvis/HALT
JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db
JARVIS_AUTONOMY_DB=/srv/jarvis/state/jarvis_autonomy.db
JARVIS_AUDIT_DB=/srv/jarvis/state/jarvis_audit.db

# Executables (Owner Decision 49): Codex dispatch is disabled; systemctl is bound to the real binary.
JARVIS_CODEX_BIN=disabled
JARVIS_SYSTEMCTL_BIN=/usr/bin/systemctl

# Recovery: empty means nothing is auto-recoverable. Leave empty until Stage 13.
# In R1 mode recovery steps are refused (writer recovery verbs are not implemented).
JARVIS_AUTORECOVER_SERVICES=
JARVIS_BLAST_WIDTH=2
JARVIS_BLAST_TOTAL=4

# Planner: fake (offline; plans nothing real) until an Anthropic API key exists, then claude.
JARVIS_PLANNER_PROVIDER=fake

PYTHONDONTWRITEBYTECODE=1
PYTHONUNBUFFERED=1
```
Keep the line `JARVIS_SAFETY_DB=/srv/jarvis/safety/jarvis_safety.db` exactly (it keys the strict xfail in
`tests/test_deploy_runbook_sync.py:68-74`). After `:498` add: "`JARVIS_STATE` selects R1 mode: the daemon, sweep and
tools then open no protected store themselves; they use the state writer (Stage 5c). `JARVIS_AUDIT_DB` and
`JARVIS_AUTONOMY_DB` must lie inside `JARVIS_STATE`, and `JARVIS_STATE` must not overlap data, workspace or app, or
startup refuses. `JARVIS_CODEX_BIN=disabled` is the only accepted non-path value and makes every Codex dispatch path
refuse; any other non-path value, or leaving it unset, keeps the `executable configuration` blocker. There is no disabled
form of `JARVIS_SYSTEMCTL_BIN`." Delete the now-false "Known gaps" bullet at `:1047-1049` (Stage 9) about both variables
being unset.

### 8.3 Stage 5b (replace `:540-709` entirely)

```
## STAGE 5b — B6 SAFETY ENROLLMENT (P1, fresh host, layout v2)

> **STOP: deployment use needs a recorded owner lift (Owner Decision <N>) after independent review of the exact
> `jarvis-safety-enroll` candidate and a passing target-host proof (Council COUNCIL-b6-enroll-design-r1 Q5). Until
> then this stage runs only on a disposable VM clone; Step 1 refuses elsewhere.** (Replaces the Decision 20 STOP text;
> Owner Decision 47.)

`deploy/cp0708/jarvis-safety-enroll` performs first-time enrollment of a brand-new store only, at manifest protocol 2
(`daemon_uid` = jarvis-state, `store_gid` = jarvis-state's group, `reader_uid` = jarvis). Any existing manifest,
`INSTALLED`, store entry, legacy `/srv/jarvis/data/jarvis_safety.db*` or `/srv/jarvis/state/jarvis_safety.db*`, or a
foreign `RESTART_BLOCK` makes it refuse or STOP; such a host needs the B0-B3 migration ceremony, which is not
implemented. HALT stays asserted throughout; the command never creates, moves or removes it. The INTENT
acknowledgement is **operator-attested** (you re-type the hash after archiving it off the machine); it is not a
cryptographic off-host receipt. Custody is **attested, not verified**. The command writes no on-host evidence file;
capture its output off the machine.

Before running: record HP authorization; fill the custody sheet (ceremony log template) and compute its SHA-256;
confirm continuous custody and that no JARVIS unit, timer, cron, at job or linger session for jarvis or jarvis-state can
start (the command also checks this and refuses).

**Step 0: verify the command's bytes (root).**
    sha256sum /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll /srv/jarvis/app/deploy/cp0708/jarvis-safety-maintenance
Both must equal the reviewed values in the review record `<REVIEW-ID>` (the helper is
`c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552`). STOP on any difference.

**Step 1: preconditions (root). Run once, before the first `prepare` only; never re-run it to resume.**
    ( set -euo pipefail
    systemd-detect-virt --vm -q || { echo 'STOP: not a VM; Stage 5b is VM-only until the owner lift' >&2; exit 1; }
    test "$(stat -c '%U:%G %a %h %F' /etc/jarvis/HALT)" = "root:root 644 1 regular empty file" || { echo 'STOP: HALT' >&2; exit 1; }
    test "$(stat -c '%U:%G %a %F' /srv/jarvis/safety)" = "root:jarvis-state 1771 directory" || { echo 'STOP: store' >&2; exit 1; }
    test "$(sudo stat -c '%U:%G %a %F' /srv/jarvis/state)" = "jarvis-state:jarvis-stateread 710 directory" || { echo 'STOP: state dir' >&2; exit 1; }
    )

**Step 2: prepare (root).**
    sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll prepare --daemon-user jarvis-state --reader-user jarvis | tee prepare.out
Expect exit 0 and `PREPARED`. Copy `prepare.out` off the machine (manifest bytes, `manifest_sha256`, `installation_id`,
canonical INTENT, `intent_sha256`, `utc`). Have the custodian confirm the archived bytes. Exit 1 `manifest exists (state
Pb)`: go to Step 3 with the hashes printed earlier; never regenerate the manifest. Exit 4: STOP, record the output, ask
for an HP recovery decision; do not delete or edit anything in `/etc/jarvis` or `/srv/jarvis/safety` (this includes a
leftover `.safety-manifest.json.*.tmp`).

**Step 3: commit (root).**
    sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll commit --daemon-user jarvis-state --reader-user jarvis --manifest-sha256 <..> --intent-utc <..> --intent-sha256 <..> --custody-sha256 <..> --continuous-custody-confirmed --no-prior-install --authorization "<decision ref>" | tee commit.out
Expect exit 0 and a last line starting `ENROLLED installation_id=`. Copy `commit.out` off the machine. Exit 3: re-run the
identical command. Exit 4: STOP as in Step 2.

**Step 4: verify (root).**
    sudo /usr/bin/python3 -I /srv/jarvis/app/deploy/cp0708/jarvis-safety-enroll verify --daemon-user jarvis-state --reader-user jarvis
Expect exit 0 `VERIFIED`.

**Step 5: neither service account can subvert the state (root; non-mutating).**
    ( set -euo pipefail
    sudo sh -c "stat -c '%U:%G %a %h %n' /srv/jarvis/safety /srv/jarvis/safety/* /srv/jarvis/safety/.[!.]* 2>/dev/null || true"
    # Expect: store root:jarvis-state 1771; jarvis_safety.db root:jarvis-state 660 1;
    # jarvis_safety.db.witness jarvis-state:jarvis-state 640 1; any -wal/-shm jarvis-state:jarvis-state 660 1; nothing else.
    for p in /srv/jarvis/safety /srv/jarvis/safety/jarvis_safety.db /srv/jarvis/safety/jarvis_safety.db.witness \
             /etc/jarvis /etc/jarvis/safety-manifest.json /etc/jarvis/RESTART_BLOCK /etc/jarvis/INSTALLED /etc/jarvis/HALT; do
      if sudo -u jarvis test -w "$p"; then echo "STOP: jarvis can write $p" >&2; exit 1; fi
    done
    for p in /etc/jarvis /etc/jarvis/safety-manifest.json /etc/jarvis/RESTART_BLOCK /etc/jarvis/INSTALLED /etc/jarvis/HALT; do
      if sudo -u jarvis-state test -w "$p"; then echo "STOP: jarvis-state can write $p" >&2; exit 1; fi
    done
    for p in /srv/jarvis/safety/jarvis_safety.db /srv/jarvis/safety/jarvis_safety.db.witness; do
      if sudo -u jarvis test -r "$p"; then echo "STOP: jarvis can read $p" >&2; exit 1; fi
      sudo -u jarvis stat -c %n "$p" >/dev/null || { echo "STOP: jarvis cannot stat $p (ScopeGuard needs it)" >&2; exit 1; }
    done
    if sudo -u jarvis ls /srv/jarvis/safety >/dev/null 2>&1; then echo 'STOP: jarvis can list the store' >&2; exit 1; fi
    echo 'PASS: neither service account can write the B6 safety state; jarvis cannot read it'
    )

Keep `RESTART_BLOCK`. Its removal belongs to the HP-only release (Stage 15). Preflight reports it but does not fail on it.
```

### 8.4 New Stage 5c (insert after Stage 5b)

```
## STAGE 5c — STATE WRITER (F-093 R1)

> NOT AUTHORIZED for deployment until F-093/F-094 are reviewed, merged and verified. Start the socket only; never
> `enable` here.

Install, as root, from the reviewed app tree: the two units to `/usr/local/lib/systemd/system/` (0644 root:root) and
the profile to `/etc/apparmor.d/jarvis-state` (0644 root:root); then:
    ( set -euo pipefail
    for f in jarvis-state-writer.socket jarvis-state-writer.service; do
      sudo install -o root -g root -m 0644 "/srv/jarvis/app/deploy/state/$f" "/usr/local/lib/systemd/system/$f"
    done
    sudo install -o root -g root -m 0644 /srv/jarvis/app/deploy/apparmor/jarvis-state /etc/apparmor.d/jarvis-state
    if [ "$(cat /sys/module/apparmor/parameters/enabled 2>/dev/null)" = Y ]; then
      sudo apparmor_parser -r -W /etc/apparmor.d/jarvis-state
    else
      echo 'AppArmor ABSENT on this kernel: record it; arming needs a separately approved configuration (Council O-5)'
    fi
    sudo systemctl daemon-reload
    sudo systemd-analyze verify /usr/local/lib/systemd/system/jarvis-state-writer.socket /usr/local/lib/systemd/system/jarvis-state-writer.service
    sudo systemctl start jarvis-state-writer.socket
    stat -c '%U:%G %a %F %n' /run/jarvis-state /run/jarvis-state/control.sock /run/jarvis-state/state.sock
    # Expect root:root 755 directory; jarvis-state:jarvis 660 socket (both).
    )
After the first client connection (Stage 6), read the writer's label from outside:
`cat /proc/$(systemctl show -p MainPID --value jarvis-state-writer.service)/attr/current` must print
`jarvis-state (enforce)` when AppArmor is enabled. The writer creates the protected stores (0600 jarvis-state) at its
first start, at autonomy OBSERVE.
```
Followed by two DEPLOY-SYNC blocks (`deploy/state/jarvis-state-writer.socket`, `deploy/state/jarvis-state-writer.service`)
with exactly this text:
```ini
# JARVIS state writer sockets (F-093 R1, CONTRACT-B6-R1). Install under /usr/local/lib/systemd/system.
# NOT AUTHORIZED for deployment until F-093/F-094 are reviewed, merged and verified. Do not enable.
[Unit]
Description=JARVIS state writer sockets (F-093 R1)

[Socket]
ListenSequentialPacket=/run/jarvis-state/control.sock
ListenSequentialPacket=/run/jarvis-state/state.sock
SocketUser=jarvis-state
SocketGroup=jarvis
SocketMode=0660
DirectoryMode=0755
Accept=no
Backlog=64
PassCredentials=yes
RemoveOnStop=yes
Service=jarvis-state-writer.service

[Install]
WantedBy=sockets.target
```
```ini
# JARVIS state writer (F-093 R1, CONTRACT-B6-R1): the only process that opens protected runtime state.
# No HALT ExecStartPre on purpose: it must serve SAFETY_STATUS and TRIP while halted.
# NOT AUTHORIZED for deployment until F-093/F-094 are reviewed, merged and verified. Do not enable.
[Unit]
Description=JARVIS state writer (F-093 R1)
Requires=jarvis-state-writer.socket
After=jarvis-state-writer.socket

[Service]
Type=simple
User=jarvis-state
Group=jarvis-state
EnvironmentFile=/etc/jarvis/jarvis.env
WorkingDirectory=/
ExecStart=/usr/bin/python3 -I -B -c "import sys; sys.path.insert(0, '/srv/jarvis/app'); from core.state_writer import main; raise SystemExit(main())"
Restart=on-failure
RestartSec=2
RestartPreventExitStatus=78
NoNewPrivileges=yes
CapabilityBoundingSet=
AmbientCapabilities=
ProtectSystem=strict
ReadWritePaths=/srv/jarvis/state /srv/jarvis/safety
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
PrivateNetwork=yes
RestrictAddressFamilies=AF_UNIX
RestrictNamespaces=yes
RestrictSUIDSGID=yes
MemoryDenyWriteExecute=yes
LockPersonality=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
SystemCallArchitectures=native
NoExecPaths=/srv /tmp /var /run /dev/shm
UMask=0077
AppArmorProfile=jarvis-state
TasksMax=16
MemoryMax=512M
```
Profile `deploy/apparmor/jarvis-state` (WP-B), starting set; the exact file, `/proc`, xattr and unix rules are
**UNVERIFIED** and fixed by a complain-mode census on clone A (RQ-3), then re-reviewed; the committed file must pass B-T22:
```
abi <abi/4.0>,
include <tunables/global>
profile jarvis-state flags=(enforce) {
  audit deny /** x,
  deny network inet,
  deny network inet6,
  signal (receive) peer=unconfined,
  unix (receive, send, accept, getattr, getopt, setopt, shutdown) type=seqpacket,
  /usr/bin/python3.12 mr,
  /usr/lib/python3.12/** r,
  /usr/lib/python3.12/lib-dynload/*.so mr,
  /usr/lib/x86_64-linux-gnu/*.so* mr,
  /etc/ld.so.cache r,
  /etc/localtime r,
  /etc/ssl/openssl.cnf r,
  /etc/passwd r,
  /etc/group r,
  /etc/nsswitch.conf r,
  / r, /etc/ r, /srv/ r, /srv/jarvis/ r,
  /etc/jarvis/ r,
  /etc/jarvis/** r,
  /srv/jarvis/app/ r,
  /srv/jarvis/app/** r,
  /srv/jarvis/state/ r,
  /srv/jarvis/state/** rwk,
  /srv/jarvis/safety/ r,
  /srv/jarvis/safety/** rwk,
  owner @{PROC}/@{pid}/status r,
  owner @{PROC}/@{pid}/mountinfo r,
  owner @{PROC}/@{pid}/fdinfo/* r,
  owner @{PROC}/@{pid}/fd/ r,
  @{PROC}/@{pid}/cgroup r,
  @{PROC}/sys/kernel/random/boot_id r,
  /dev/null rw,
  /dev/urandom r,
}
```
Record the SHA-256 of `/etc/ssl/openssl.cnf` in the evidence (r2 rec 9). The paper list of non-file rule classes
(signal, unix, network, capability (none), ptrace (none), mount (none)) with keep/drop reasons goes in the WP-B PR (r2 rec 5).

### 8.5 Stage 6

Replace the PASS paragraph `:726-731` with: "**PASS for Stage 6:** exit 1, `halted: True`, `safety binding verified:
True`, `restart block: PRESENT (service enforcement unverified)`, `codex dispatch: DISABLED (every Codex dispatch path
refuses)`, every check marked `[ok]` (including `scope_guard_os_enforced = True` and `executable_identity_bound = True`),
and exactly one `BLOCKERS:` entry, reading `kill switch halted: halt file present: /etc/jarvis/HALT; halt file present:
/etc/jarvis/HALT` (start-up latch plus the HALT file). Requires Stage 5c (the writer answers `SAFETY_STATUS`)." Replace
`:742-746` with "Until Stage 5b and 5c are complete, expect `safety binding verified: False` and a `kill switch halted:
... safety binding unavailable` or `state writer unavailable: <code>` blocker." Replace `:748-751` with "Run this as
`jarvis`. Do not run preflight as root or as jarvis-state to work around a refusal." Replace the F-093 STOP box
`:763-791` with: "> **STOP — [F-093](../04-reports-and-reviews/FINDINGS.md) remains OPEN until the R1 remedy
(CONTRACT-B6-R1: account split, state writer, K-2 safety status) is reviewed, merged and verified on this host.** The
R1 layout is what makes `scope_guard_os_enforced = True` truthful: no protected file or parent is writable by
`jarvis`. Do not weaken checks, exempt protected state, change permissions to prevent required database writes, or
remove HALT to obtain a pass. A passing Stage 6 is not deployment authority."

### 8.6 Stage 9 (unit of record; root `deploy/systemd/jarvis-platform.service` and `:889-960` identically)

In the unit: line `# NOT AUTHORIZED for deployment (F-093/F-094): do not install, enable or start.` stays; replace
`After=network-online.target` with `After=network-online.target jarvis-state-writer.socket` and `Wants=network-online.target`
with `Wants=network-online.target jarvis-state-writer.socket`; replace the comment `:935-939` with
`# The kernel preflight requires the workspace to be writable. Protected runtime state and the B6 store are written only`
`# by jarvis-state-writer (F-093 R1; Council O-6 amends Decision 24's reason), so neither is writable here.`
`# /var/lib/jarvis-interlock (cp0708 record dir, Decision 34/W8) must exist.`
and replace `:940` with `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock`.
In the "What changed" note add: "R1: `/srv/jarvis/safety` removed from `ReadWritePaths`; ordered after the state writer
socket." Same `ReadWritePaths` narrowing in root `deploy/nightshift/jarvis-nightshift.service:29`.

### 8.7 Stage 9b

In the sweep unit (`:1084-1120` and `deploy/systemd/jarvis-reconciliation-sweep.service`) replace
`After=network-online.target` with the two lines `Wants=jarvis-state-writer.socket` and
`After=network-online.target jarvis-state-writer.socket`. Nothing else in the unit changes (confinement unchanged).
Replace the F-094 STOP box `:1073-1079` with: "> **STOP — [F-094](../04-reports-and-reviews/FINDINGS.md) remains OPEN.
The remedy is built on branches: role-scoped preflight (`reconciliation_sweep` role observes but does not require
workspace writability; Owner Decision 48) and, in R1 mode, the heartbeat is written by the state writer only for a
`SWEEP_PASS` from this unit's own cgroup after this unit's preflight passed. Until reviewed, merged and verified (VM
V7/V9 evidence and target-host proof), do not enable or start these units." Replace `:1181-1185` with: "HALT prevents
startup via both `ExecStartPre` and preflight. With R1 and P1 in place, a heartbeat is expected only after an
authorized HALT release (Stage 15); loading unit files does not establish it."

### 8.8 Stage 12

Edit instructions: (1) the inhibit loop (`:1479`, `:1494-1497`) also covers `jarvis-state-writer.socket` and
`jarvis-state-writer.service`; stop order: timer, platform, sweep, writer socket, writer service. (2) Before any
snapshot, after the `pgrep -u jarvis` check, capture the writer's `ControlGroup` before stopping it and run
`/srv/jarvis/app/deploy/state/jarvis-verify-stopped jarvis-state-writer.service <cgroup>`; also refuse if
`pgrep -u jarvis-state` finds a process. Never infer stop from `Result=`. (3) `jarvis-backup` copies
`/srv/jarvis/state` and `/srv/jarvis/safety` **as root** into `/srv/jarvis/backups-protected/<utc>/` (root 0700, outside
every `jarvis` `ReadWritePaths`), records SHA-256 of every file, and the operator archives the hash list off the
machine; `/srv/jarvis/data` backup may stay as today. (4) Restore copies back preserving owner/mode exactly
(`jarvis-state:jarvis-state 0600` state files; B6 store per Stage 5b Step 5), verifies hashes against the off-host list,
then re-runs Stage 5b Step 4 (`verify`), Step 5 and Stage 6.

### 8.9 Stage 13 (add after the existing tests)

"**R1 validation tests (HALT asserted):** R1-1 `chmod o+w` one state file → Stage 6 `scope guard is advisory` naming it;
revert. R1-2 stop the writer socket and service → `state writer unavailable: CONNECT`; restart the socket. R1-3 as
`jarvis`, opening any state DB or the safety DB for writing fails with `PermissionError`. R1-4 forged writer requests
(unknown verbs, upward `AUTONOMY_LOWER`, oversize frame, repeated id, `SWEEP_PASS` from a shell) are refused and change
no store. R1-5 `nobody` cannot connect. R1-6 `jarvis-verify-stopped` positive and negative controls. R1-7 (last) trip via
the client: `TRIPPED` confirmed; `enroll verify` then exits 4."

### 8.10 Stage 15 (replace the numbered list `:1946-1961`; the STOP paragraph `:1937-1941` and `:1963-1968` stay)

```
1. Confirm deployed confinement unchanged or separately approved; explicitly authorize releasing any Stage 12
   inhibit; run Stage 13A-2 (test 1) with HALT asserted; stop the unit and verify inactive, dead, no pending job.
2. AppArmor: the writer label reads `jarvis-state (enforce)` from outside and the tripwire timer is active with no
   `JARVIS-TRIPWIRE-ALERT` since the last HALT review. If AppArmor is ABSENT, arming is not allowed without a
   separately reviewed and owner-approved configuration (Council O-5); the tripwire prints NOT APPLICABLE, never PASS.
3. Set OBSERVE explicitly: `sudo runuser -u jarvis-state -- /usr/bin/python3 -I -B -c` with `AutonomyDial(<state>/jarvis_autonomy.db).set_level(OBSERVE, by="operator", operator=True)`.
4. The owner removes HALT himself (Decision 50: only the named V9 clone was an exception). Then restart the writer so no
   process carries an old latch: `sudo systemctl restart jarvis-state-writer.service`; confirm `SAFETY_STATUS`
   `writer_latched false` from a `jarvis` client. `RESTART_BLOCK` removal is the separate HP-only release.
5. Run Stage 6 as jarvis: exit 0, every check `[ok]`, no blockers. On failure reassert HALT and stop.
6. Start the sweep unit once; require `swept: true` and a fresh heartbeat (writer journal `SWEEP_PASS` from the sweep
   cgroup) before starting the daemon. Reassert HALT and stop on any failure.
7. Enable `jarvis-state-writer.socket` and the tripwire timer before enabling any JARVIS service.
8. Run Stage 13B at OBSERVE (13C only if separately authorized; test 3 last).
```

---

## 9. Items for Council confirmation and residual risks

### 9.1 Council questions (exact)

- **CQ-1 (store mode).** Under K-2 the reader never opens the B6 store, so is layout v2 store `root:jarvis-state 01771`
  (others traverse-only; any local user can `stat` a known name, revealing size/mtime/owner of the DB, witness and
  sidecars, but cannot list or read) approved, rather than the review's `01775` (others can list) — given that the
  review's finding 1 applies only to K-1?
- **CQ-2 (writer authentication).** Is per-reply kernel `SCM_CREDENTIALS` (client `SO_PASSCRED`; reply uid = manifest
  `daemon_uid`, gid = `store_gid`) plus the pinned `/run/jarvis-state` and socket-inode ownership check an acceptable proof
  that "client authentication identifies the responding writer under actual socket activation" (O-8), with VM step A16
  as the required evidence, instead of dropping socket activation?
- **CQ-3 (SWEEP_PASS binding).** Is binding `SWEEP_PASS` to (uid `jarvis`) ∧ (peer process cgroup exactly
  `/system.slice/jarvis-reconciliation-sweep.service`, verified through `SO_PEERPIDFD`) ∧ (one pass per process, ≥150 s
  apart) an acceptable implementation of "bound to an authorized sweep invocation that passed preflight", given that the
  writer cannot itself verify the sweep's preflight report and relies on the root-owned sweep code in that unit; and is
  "no `SO_PEERPIDFD` → no heartbeat ever (recovery stays disabled)" the right fail-closed behaviour for kernels below 6.5
  (possibly WSL2)?
- **CQ-4 (V9 scope).** In V9 on the named clone, Decision 50 permits HALT removal "following the release procedure incl.
  any restart interlock". The interlock is not installed. Confirm that V9 keeps `RESTART_BLOCK` present (preflight does
  not block on it) and that restarting `jarvis-state-writer.service` after HALT removal is part of the release procedure.
- **CQ-5 (Codex-disabled form).** Is the exact literal `JARVIS_CODEX_BIN=disabled` acceptable as the explicit disabled
  mode (no separate variable), and should `security/exec_verify.py` (which now carries `DisabledExecutable`) be added to
  `FORBIDDEN_RELATIVE`/`SOURCE_ARTIFACTS` in this build or, like Council Q6, in a separately authorized change?
- **CQ-6 (actor attribution).** Is prefixing every writer-recorded audit `actor` and trip `updated_by` with
  `jarvis-peer:` in R1 mode acceptable (audit rows then differ between legacy and R1 modes; nothing parses the field)?
- **CQ-7 (deviations from NTI, review F-093 finding 9).** Confirm these are within Decision 47 "following the NTI design":
  a typed request/response writer instead of NTI §2.4/§2.5 non-owner reads and the Q3 journal-mode switch (no non-owner
  SQLite reads exist in R1); the B6 store kept at `/srv/jarvis/safety`; `SWEEP_PASS` instead of the observe/publish split;
  R2/R3 deferred; recovery and F-108 refused in R1 mode until writer verbs exist.
- **CQ-8 (integration branch).** Is the local stacking branch `b6r1/integration` (WPs merged into it after review, never
  into master, used for the VM proof and the integrated review) consistent with Decision 47 "draft PRs only, no merging"?
- **CQ-9 (objection log).** The objection log is now production-constructed in `data` (`jarvis_platform/__main__.py:81`)
  while the registry calls it UNRESOLVED/unwired. Is leaving it outside the writer (not protected, disclosed) acceptable
  for this build?

### 9.2 Residual risks (disclosed; none weakens a check)

1. K-2 makes the writer a common dependency for DB and witness evidence: writer loss halts everything (fail closed);
   writer compromise can misreport both sources. The local HALT check remains independent (O-1 dissent).
2. Writer compromise = protected-state compromise (no worse than today, where `jarvis` owns all state).
3. Any `jarvis` process (daemon, tools, rootless-docker processes sharing the uid) can append audit rows (attributed
   `jarvis-peer:`), lower autonomy, claim/complete ledger rows with today's semantics, and trip. Same-uid flooding can
   degrade `state.sock` (rate-limited) and occupy `control.sock` slots (oldest-idle eviction); the reader's local latch
   is immediate, only the durable trip may be delayed. The sandbox must never mount `/run/jarvis-state` (WP-E checks).
4. `01771`: local users can stat known names (CQ-1).
5. Enrollment: operator-attested acknowledgement and attested custody; point-in-time B0 (re-run before each child step);
   coordinated DB+witness rollback by a compromised `jarvis-state` remains (B6 F6); `RESTART_BLOCK` service enforcement
   unverified (interlock not installed).
6. ACTIVE/P1 live sidecar checks bracket the helper's transaction (before BEGIN, after COMMIT) but cannot run between
   BEGIN and COMMIT without changing the reviewed helper; a mid-transaction sidecar swap is caught after commit → exit 4.
7. `SWEEP_PASS` depends on `SO_PEERPIDFD` (Linux ≥ 6.5) and readable `/proc/<pid>/cgroup` (writer unit must not use
   `ProtectProc=invisible`).
8. AppArmor, S-A and tripwire evidence is kernel-specific (Ubuntu 6.8 VM); WSL2 is UNVERIFIED (7.4).
9. Machine-id is inherited by linked clones (disposable proofs only); a real host must have its own.
10. F-093/F-094 stay OPEN until reviewed, merged and verified on the target host; Stage 5b, 6, 9b, 15 STOP boxes stay.
11. Recovery and F-108 are unavailable in R1 mode (explicit refusals) until writer verbs are designed and reviewed.

### 9.3 What stays with people

Aditya: CQ answers (via Council or overrule), HP authorization and custody sheet for every enrollment, the off-host
archive/acknowledgement, the Stage 5b lift decision, every exit-4 recovery decision, HALT removal on any real host,
`RESTART_BLOCK` release. Javed: second-person checks, #83 P1-P4 proofs (Decision 22), all merges to master. Not
delegable to any AI agent: `commit` on a non-disposable host, HALT/RESTART_BLOCK removal outside clone B, recovery after
exit 4, merging.

END OF CONTRACT (complete; not PARTIAL).
