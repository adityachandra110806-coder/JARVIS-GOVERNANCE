# G0 PROPOSAL (PAPER ONLY): F-093/F-094 in a deployment profile with no reachable tool-image launch ("NTI"), r2a (final copy)

STATUS: DRAFT, PAPER ONLY. Pinned to `aec1c878fde45c68620283d60f312f44b1f5aeeb`. **r2a is r2 plus the required edits E1 to E7 only**, as ruled ACCEPT WITH REQUIRED EDITS in `COUNCIL-f093-notoolimage-review-1206-r2/RESULT.md` (see the closing table). r2 itself revised r1 (`W-f093-notoolimage-proposal-1206-r1/RESULT.md`, kept as a record) in response to Council's REVISE ruling (`COUNCIL-f093-notoolimage-review-1206-r1/RESULT.md`, defects B1 to B6). The authority is the "different architecture" condition in `wave3-2026-12-04/COUNCIL-f093-feasibility-review-1204-r1/RESULT.md`. This paper authorizes nothing (section 9). Accepting it requires Director verification, a bounded independent G1, an explicit Council disposition, and explicit owner approval from Aditya, because it changes production scope.

Paths under `core/`, `security/`, `infrastructure/` and `capabilities/` are relative to `01-CORE-ENGINE/`. `RUNBOOK` is `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`. Every `file:line` citation is at `aec1c87`. External platform sources are cited separately and are not part of the pin.

## PASS CRITERIA (verbatim)

PC1 every Council condition (2)-(5) answered with mechanism + files + evidence; PC2 no check weakened, no protected state exempted, no workspace widened; PC3 every v3 G1 failure reason traced and avoided; PC4 no-tool-image property enforced by OS mechanism with a source-level argument, not Python; PC5 every claim about current code cites aec1c87 file:line and is accurate; PC6 residual risks and lost capability stated honestly; PC7 implementation scope bounded with protected files named.

## Defect traceability (Council r1 ruling, B1 to B6)

| Defect | Fixed where | How |
|---|---|---|
| B1: read path incomplete; `immutable=1` could miss a later TRIPPED | §2.4, §2.5, X5 | Every reader is listed by line. `immutable=1` is dropped entirely. Protected DBs are held in rollback-journal mode at rest, so the main DB file is the only committed state. Each read takes a SQLite SHARED lock and checks for a `-wal` file and a hot journal. A section-level argument shows that no read can return a state older than the last commit before the read began. Every failure maps to the existing fail-closed outcome. |
| B2: durable self-halt lost | §3 | A root-owned, socket-activated halt sink accepts only `HALT` and `LOWER <level>`. Anything else is treated as `HALT`. The sink writes the root-owned `/etc/jarvis/HALT`, which is an existing halt source, before it acknowledges. `trip()` and lowering `set_level()` fall back to the sink when the process does not own the DB. No path exists to clear a halt. |
| B3: new writer and assets unprotected | §7.2 | Exact new `FORBIDDEN_RELATIVE` and `SOURCE_ARTIFACTS` entries are listed, plus a new `INSTALLED_ARTIFACTS` set (absolute paths) added to `forbidden_absolute`. All need a ruled protected-file scope. |
| B4: publisher inputs | §4.3 | The heartbeat time is the publisher's own `time.time()`, bounded by PID 1 timestamps. Nothing `jarvis` writes supplies a time. The new observe-mode exit codes are defined against `main()` at `reconciliation_sweep.py:182-186`. |
| B5: D-1 decoy | §1.4 | Option (b) is chosen: the real Codex binary is installed and bound, and the profile denies exec. The stub option is withdrawn. |
| B6: PC4 not argued on the pinned platform | §1.3 | Source-level ordering is given for systemd v255 `exec-invoke.c` and Linux v6.8 `fs/exec.c` and `security/apparmor/domain.c`. An import-closure argument is included. Delivery of AppArmor DENIED records is specified. Every claim not verified against the Ubuntu 24.04 package source is labelled SUSPECTED and assigned to X1. |
| Non-blocking: components installed between authorizations | §5.3 | Attestation is re-run at the start of every transaction and by a root timer. Every loaded unit is enumerated by `User=`. A residual remains for changes by a trusted root. |

## 0. Value of this proposal (stated plainly)

NTI runs diagnostics only. Under NTI, JARVIS dispatches nothing, recovers nothing and probes nothing. It publishes a heartbeat that nothing consumes. Clearing F-093 and F-094 inside NTI clears them only where their consequences no longer matter. **NTI does not justify closing F-093 or F-094.** At most, Council could record them as "resolved for the NTI profile only". The tool-start cutoff stays open for every operational profile.

Three parts are reusable as building blocks for a later full-capability route:
- **(R1) Account split:** protected state is owned by `jarvis-state`, and ScopeGuard is truthful for `jarvis`.
- **(R2) Authenticated preflight transaction:** a root interlock, evidence bound by PID 1, and attribution of the sole writer.
- **(R3) Monotone halt channel.**

None of these depends on the absence of tools. A later O2-class design could adopt them unchanged and still owe the image-start cutoff.

## 1. Profile and OS enforcement

### 1.1 Definition and census

"Tool-image launch" means any `execve`/`execveat` by a process running under `jarvis` or `jarvis-state` or running JARVIS code. The only exception is the `Exec*` image fixed in a unit file, which PID 1 starts while applying the profile. The exec sites at the pin, all unreachable in NTI, are:

| Site | Callers |
|---|---|
| `security/exec_verify.py:101-110` | `core/codex_cli_dispatcher.py:247-255`, `core/recovery_executor.py:159,217` |
| `core/f108_output.py:23-28` | `codex_cli_dispatcher.py:242-245` |
| `core/f108_launcher.py:139-146` | `/route` and the continuous cycle |
| `core/observation_sources.py:220-228` | the certificate observer |
| `capabilities/` | `deployment.py:68`, `local_dispatcher.py:788`, `scheduling.py:128,143,168`, `security_assistant.py:88`, `voice.py:66` |

No NTI unit composes any of these. If one were reached, the kernel would deny it (§1.3). `jarvis.service` (`-m main`, RUNBOOK:533) is not installed.

### 1.2 Layers

| Layer | Mechanism | Closes |
|---|---|---|
| E1. Accounts | `jarvis` and `jarvis-state` have a nologin shell and locked passwords. Neither has a sudoers or polkit grant. Lingering is disabled. `cron.allow` and `at.allow` list root only. Stages 6 and 15 run as fixed units, not through `sudo -u jarvis`. | Every unconfined context for these UIDs |
| E2. AppArmor `jarvis-nti`, enforce mode (primary) | Set by `AppArmorProfile=jarvis-nti` on every NTI unit running as these UIDs. The profile has no `x`/`ix`/`px`/`cx`/`ux` rule. `r` is granted (with no `m`) on the two bound executables and their ancestor directories. `r`/`m` covers only the interpreter, venv, stdlib and `/usr/lib`. `rw` covers only each unit's own paths. Further rules: deny `/run/systemd/private`, `/run/dbus/**`, `ptrace` and signals to peers; deny `network inet, inet6`; deny `m` on data, state, workspace, `/tmp` and `/dev/shm`. The only socket allowed is `/run/jarvis-nti/halt.sock rw` (§3). | Exec by any route, including `/proc/self/fd`, memfd, shebang, binfmt and `ld.so`; manager-bus control without exec |
| E3. systemd and sysctl | `NoNewPrivileges=yes`, empty `CapabilityBoundingSet=`, `RestrictSUIDSGID=yes`, `NoExecPaths=/srv /tmp /var /run /dev/shm`, `MemoryDenyWriteExecute=yes`, `PrivateNetwork=yes`, `RestrictAddressFamilies=AF_UNIX`, `ProtectSystem=strict`, and `vm.memfd_noexec=2` | A second barrier; no change to policy and no privilege gain |
| E4. Absence | No O2 or F-108 units; `JARVIS_AUTORECOVER_SERVICES` empty; no `/route` tooling | Defense in depth only |

### 1.3 Source-level ordering (PC4, B6)

**(a) systemd 255 applies the profile before the command image runs.** Source: systemd tag `v255`, `src/core/exec-invoke.c`, function `exec_invoke()`. In order of appearance, it:
1. calls `aa_change_onexec(context->apparmor_profile)` inside `if (use_apparmor && context->apparmor_profile)`;
2. then calls `prctl(PR_SET_NO_NEW_PRIVS, 1, ...)`;
3. then applies the seccomp group (`apply_address_families`, `apply_memory_deny_write_execute`, `apply_restrict_suid_sgid`, ..., and last `apply_syscall_filter`);
4. finally calls `fexecve_or_execve(executable_fd, executable, final_argv, accum_env)`.

An in-source comment says MAC contexts are applied "late, but before seccomp". `aa_change_onexec` arms a transition that takes effect at that final exec, so the ExecStart image starts already confined and every later exec is mediated.
- **SUSPECTED:** that Ubuntu's `systemd 255.4-1ubuntu*` package carries no patch changing this order. **X1-a** decides this by a diff of the package source plus `/proc/<pid>/attr/current` read from inside the unit.

**(b) The kernel denies before the point of no return.** Source: Linux `v6.8`, `fs/exec.c`.
- `bprm_execve()` calls `security_bprm_creds_for_exec(bprm)` and returns the error before it calls `exec_binprm(bprm)`.
- `exec_binprm()` → `search_binary_handler()` calls `security_bprm_check()` before `fmt->load_binary()`.
- `begin_new_exec()`, reached only from `load_binary`, sets `bprm->point_of_no_return = true` ("Calling this is the point of no return"). Only after that do `exec_mmap()` and `commit_creds()` install the image.

Source: Linux `v6.8`, `security/apparmor/domain.c`, `apparmor_bprm_creds_for_exec()`.
- Without `onexec`, a confined label goes through `profile_transition()`, which matches the path against file rules with `aa_str_perms()`.
- Without `MAY_EXEC`, in enforce mode, it takes the fail branch: `error = -EACCES`, audited through `aa_audit_file(... OP_EXEC, MAY_EXEC ...)`, and no new label is returned, so the exec fails.
- In complain mode the exec **proceeds** (a learning label is created). So enforce mode is mandatory, and X1's census run must use a disposable clone.
- Interpreter and binfmt re-entry loops through `search_binary_handler` and the same hooks.
- Unconfined labels skip the NNP subset check. This is relevant to (a): at the ExecStart exec the task is still unconfined, with `onexec` pending.

The deny comes from static policy with no runtime permit, so there is no authorization-to-installation gap to race.
- **SUSPECTED:** that Ubuntu noble's `linux 6.8.0-*` AppArmor delta, which carries out-of-tree AppArmor patches, leaves this path unchanged. **X1-b** decides this by a diff against the Ubuntu tag plus a behavioral matrix: exec of codex, systemctl, `/bin/sh`, `/proc/self/fd/N`, a memfd, a shebang script and `ld.so <bin>`. Each must return `EACCES` and must not produce `PTRACE_EVENT_EXEC`. A positive control must run outside the profile.

**(c) Import closure: no exec attempt in normal operation.** The NTI entry points are:
- `core.bootstrap`, importing `audit_log`, `autonomy`, `recovery_authorization`, `safety`, `protected_state_registry` (which imports `core.mission_runner`, `core.persistent_recovery_authorizer` and `infrastructure.persistent_guards`), `scope_guard` and `exec_verify`;
- `core.reconciliation_sweep`, adding `infrastructure.guards`;
- the new `core.state_publish`.

The transitive closure also includes:
- `core.mission_runner`'s top-level imports: `core.f108_errors`, `core.idempotency`, `core.identity`, `core.plan_safety`, `core.tool_registry`, `core.recovery_authorization`, `core.safety`, `core.autonomy`, `infrastructure.guards` and `security.scope_guard`;
- `core.campaign_state`, through `core.persistent_recovery_authorizer:86` and `infrastructure/persistent_guards.py:110`.

`core.f108_supervision` is imported **lazily**, inside a function (`mission_runner.py:1401`), so it is not in the import closure. Nor are `core.route_entrypoint`, `core.codex_cli_dispatcher` or `core.recovery_executor`.

At the pin, every exec site in §1.1 sits inside a function body, and none is in this closure's call graph from `preflight()`, `run_one_sweep()` or the publisher. `exec_verify` imports `subprocess` but calls it only in `run()` (`:101-110`). The closure's `uuid.uuid4()` (`infrastructure/guards.py:265`, `persistent_guards.py:307`) uses `os.urandom`. `ctypes` and `shutil.which` occur only in `observation_sources.py:27,220`, which is outside the closure.
- **SUSPECTED until tested:** transitive stdlib behavior. **X1-c** decides it: a test asserting that, after import, `sys.modules` contains none of `core.observation_sources`, `core.codex_cli_dispatcher`, `core.f108_launcher`, `core.f108_output`, `core.recovery_executor` or `capabilities.*`; plus an AppArmor complain-mode run on a clone recording **zero** exec events for Stage 6/15 diagnose, snapshot, observe and publish.

**(d) How DENIED records reach the helper.** AppArmor audits through the kernel audit subsystem. With no `auditd`, records go to the kernel log, which journald ingests as `_TRANSPORT=kernel`. If `systemd-journald-audit.socket` is enabled, journald ingests them as `_TRANSPORT=audit`. After each step the helper (root) reads both transports over the step's monotonic window and matches `apparmor="DENIED"` with `profile="jarvis-nti"`. Any match is a profile violation: HALT is reasserted and the transaction is not credited. Because printk rate limits and audit backlog can drop records, **an absence of records is never evidence of no attempt**. The guarantee rests on (b), and X1-c measures absence.
- **SUSPECTED:** which transport Ubuntu 24.04 enables by default. **X1-d** decides it.

### 1.4 Executable bindings (B5)

Option D-1(b) is chosen. The real Codex CLI is installed root-owned at `/opt/jarvis/codex/bin/codex` (0755, with root-owned ancestors), and `JARVIS_SYSTEMCTL_BIN=/usr/bin/systemctl`. `executable_identity_bound` (`bootstrap.py:114-120`) therefore verifies the real files. Verification needs only `O_RDONLY` opens and `fstat`, plus a DAC mode-bit test (`exec_verify.py:13-24,45-78`). The profile grants `r` and never `x` or `m`. No credentials for Codex are installed. Residual: a trusted root operator could run the binary outside NTI units.

### 1.5 Capability lost

The following capabilities are lost:
- dispatch, `/route`, the continuous cycle and F-108;
- recovery, and probes;
- the capabilities layer;
- the daemon (already held under G5);
- reboot without operator action: every reboot needs re-authorization.

`jarvis` keeps a durable halt and lowering (§3), but loses durable audit appends. No NTI unit performs an audited action.

## 2. F-093 resolution (R1)

### 2.1 Contradictions at the pin

1. Protected targets in `forbidden_absolute` (`bootstrap.py:63-74`) resolve under data (`registry:153-188,239-245`). ScopeGuard rejects writable targets and writable parents (`scope_guard.py:284-298`), while data must be writable (`bootstrap.py:111,144-145`).
2. `verify_chain()` opens the protected lock with `"a+b"` (`audit_log.py:355,573`).
3. The sweep runs preflight and then writes protected stores (`reconciliation_sweep.py:129-131,140-142,166-170`).

### 2.2 Layout

| Path | Owner:group | Mode |
|---|---|---|
| `/srv`, `/srv/jarvis` | root:root | 0755 (RUNBOOK:72) |
| `/srv/jarvis/state`: the safety, autonomy and audit DBs, checkpoint, pre-created lock, all PROTECTED runtime artifacts and their journals | `jarvis-state:jarvis-stateread` | dir 0750, files 0640; writers use `UMask=0027` |
| `/srv/jarvis/data`: non-protected only | jarvis:jarvis | 0750 (unchanged) |
| `/srv/jarvis/handoff`: snapshots | `jarvis-state:jarvis-stateread` | 0750 |
| `/srv/jarvis/state-backups` | root:root | 0700. State backups leave the jarvis-owned `backups/` (RUNBOOK:76) |
| `/srv/jarvis/app/workspace` | jarvis:jarvis | 0750, **unchanged** |
| `/var/lib/jarvis-nti`, `/run/jarvis-nti`: interlock lock, transaction records, epoch authorization, halt log | root:root | 0700. The `halt.sock` directory is 0755 and the socket 0660 `root:jarvis` |

`jarvis` belongs to `jarvis-stateread`. The env file sets the three DB paths under `/srv/jarvis/state` (`bootstrap.py:48-50`) and adds `JARVIS_STATE`.

### 2.3 Why ScopeGuard is truthful, and nothing is exempted (PC2)

For `jarvis`, no protected entry and no parent of one is DAC-writable. ScopeGuard's unchanged `enforcement_report()` (`scope_guard.py:282-312`) therefore returns ENFORCED, exactly as its own verdict text prescribes (`:310`). Council accepted this as "not an exemption". Nothing leaves the registry, and no preflight or blocker code changes.

### 2.4 Non-owner read path: every reader (B1)

**Rule.** When the process cannot write an existing DB, that is, when `os.access(db, W_OK)` is false, each read opens a **new** connection `file:<db>?mode=ro` with `uri=True` and `PRAGMA query_only=1`, and fails closed if any of the following holds:
- (i) `<db>-wal` exists (checked with `os.lstat` before the read and again after it);
- (ii) `PRAGMA journal_mode` does not report `delete`;
- (iii) SQLite raises (hot journal, `SQLITE_BUSY` after the timeout, or `SQLITE_READONLY_*`);
- (iv) the schema row is missing.

`immutable=1` and `nolock=1` are **forbidden**. Owners (writable) keep the current code paths. The read sites are:

| Site | Change | Fail-closed outcome (existing) |
|---|---|---|
| `safety.py:99-103` `KillSwitch.__init__` | Non-owner: verify that `safety_state` exists instead of running `journal_mode=WAL` and `executescript` | latch (`:104-106`) |
| `safety.py:141-152` `status()` (connection at `:142`), on every call | Non-owner rule | `FAIL_CLOSED` halt source (`:150-152`) |
| `safety.py:185` `trip()` | Write; non-owner falls back to the sink (§3) | latch kept (`:182-183`) |
| `autonomy.py:77-83` `__init__` | Non-owner: verify the schema | `_broken` → OBSERVE (`:82-83,88-89`) |
| `autonomy.py:90-95` `current()` | Non-owner rule | OBSERVE (`:94-95`) |
| `autonomy.py:110` `set_level` | Write; a non-owner lowering goes to the sink (§3); a non-owner raise is refused as today | unchanged |
| `autonomy.py:135` `request_raise`, `:145` `pending_requests` | `request_raise` is a write: a non-owner raises `PermissionError` (no caller in NTI). `pending_requests` follows the non-owner rule | exception to the caller |
| `audit_log.py:150-151,174-179` constructor and `_connect` (used by `_conn` `:184-186`) | Non-owner: ro connection with no `journal_mode=WAL` or `executescript`; the rule is re-checked at each `_conn()` use, because per-thread connections are reused (`:184-186`) | `verify_chain`: `intact: False` (`:575-577`); `reconstruct` (`:501`) and `reconstruct_step` (`:554`): exception |
| `audit_log.py:355` lock | Non-owner opens an existing lock `O_RDONLY`. `flock` does not depend on the open mode | `OSError` → `intact: False` |
| `audit_log.py:236` checkpoint read | already `"r"` | unchanged |
| `audit_log.py:293,395` appends | Writes; non-owner fails | exception, as today |

### 2.5 Staleness argument (B1)

1. In rollback-journal (DELETE) mode, a transaction commits atomically when its `-journal` is deleted, after the new pages have been synced into the main file (`synchronous=FULL`). Committed state never lives in a side file, unlike WAL.
2. A reader holds a POSIX SHARED lock on the main file for the whole read transaction. A writer needs PENDING, then EXCLUSIVE, to write pages, and cannot obtain them while any SHARED lock is held. Every commit therefore happens either strictly before the reader's SHARED lock is acquired, and is fully visible, or strictly after it is released.
3. A crashed writer leaves a hot journal. A read-only connection cannot roll it back, so SQLite raises and the read fails closed. It does not read torn pages.
4. Check (i) excludes a DB someone switched back to WAL, where committed frames could sit unread. Check (ii) catches the switch itself.

Therefore every non-owner read returns a state no older than the last commit before the read began, which is the same freshness owners get today. A TRIPPED or lowering commit by any writer becomes visible to the next `status()` or `current()` call. The argument depends on local POSIX locks on the state filesystem (local ext4, not a network filesystem). X5 tests it.

**Writer side.** In NTI, owners must keep these DBs in DELETE mode. `safety.py:100` and `audit_log.py:176` currently force WAL. The change: the journal mode comes from `JARVIS_SQLITE_JOURNAL`, accepting exactly `WAL` (the default, so non-NTI layouts are unchanged) or `DELETE`. Any other value fails closed. It is set only in root-owned `jarvis-state` unit files. Readers never set a mode.

**X5 must:**
- race a TRIPPED commit, an autonomy lowering and an audit append against looping non-owner `status()`, `current()` and `verify_chain()` calls, and show that no read issued after the commit returns the old value;
- inject a hot journal, a `-wal` file, mode drift and `SQLITE_BUSY`;
- confirm the exact Stage 6 output under a clean state.

## 3. Durable self-halt channel (B2, R3)

- **Endpoint.** `jarvis-nti-halt.socket` (`ListenSequentialPacket=/run/jarvis-nti/halt.sock`, `SocketUser=root`, `SocketGroup=jarvis`, `SocketMode=0660`, `Accept=yes`, `MaxConnections=8`) is held by PID 1 from early boot, so connections queue even while the sink restarts. The service is `jarvis-nti-halt@.service`: root, a fixed binary `/usr/local/sbin/jarvis-nti-halt-sink`, no input except the connection.
- **Protocol (monotone).** A single datagram of at most 256 bytes. `HALT <reason>` writes `/etc/jarvis/HALT` (root:root 0644) with `fsync` on the file and its directory. `LOWER <LEVEL>` runs a lowering-only `set_level` as `jarvis-state` (`autonomy.py:102-131` permits lowering without an operator). The sink drops privileges to `jarvis-state` for that step, for example with `setpriv --reuid jarvis-state --regid jarvis-state --clear-groups` on a fixed helper. **Root never opens the DB.** The sink also appends a record to the root-owned `/var/lib/jarvis-nti/halt.log` with the peer credentials (`SO_PEERCRED`, plus `SO_PEERPIDFD` where available) and the unit name from PID 1. It sends `ACK` only after these durable writes. `halt.log` is capped at 16 MiB, rotated by root under the maintenance inhibit, and keeps at most 4 generations. Writing HALT comes before logging: if the log is full or fails to write, the sink still writes HALT, then reports the logging fault in the journal and sends no `ACK` for any `LOWER` it could not record. **Anything else**, including a raise, a malformed datagram, an oversize datagram or an empty connection, is treated as `HALT`. No verb clears HALT, resets TRIPPED or raises the level.
- **Use.** In `trip()`, after the in-process latch, if this process cannot write the DB, connect and send `HALT`. In `set_level()`, a non-owner lowering sends `LOWER`. Without an `ACK`, the call reports the failure: `trip()` keeps its latch, and `set_level()` raises.
- **Fail-closed consumption.** The channel's durable effect is the existing HALT-file source, which `KillSwitch.status()` reads (`safety.py:127-139`), together with the autonomy DB. Neither the readers nor the Stage 6 output need a new halt source. The boot guard (§5.2) never removes HALT. Operator clearing uses the existing procedure.
- **Why this is not an exemption.** The socket is not state. Every durable artifact (the HALT file, the halt log, the DBs) is root- or `jarvis-state`-owned, and they are registered in §7.2.
- **Residual.** If PID 1's socket is unavailable, the halt lasts only for the process (as at the pin). X5b tests it: kill the sink mid-request, send a flood, fuzz malformed datagrams, check that no clear path exists, and check that the requester's identity is recorded.

## 4. Council conditions

### 4.1 Condition (2): what can start across a cutoff

No tool image can start at all (§1.3). The remaining effect-owning boundary is the publisher's commit, which proceeds in four steps:
- **(a)** Under the transaction lock, check HALT, the inhibit, epoch authorization for the current `boot_id`, and the deadline (`CLOCK_BOOTTIME`).
- **(b)** `BEGIN IMMEDIATE`.
- **(c)** Recheck everything listed in (a).
- **(d)** `COMMIT`.

A cutoff before (c) prevents the write. A raw HALT after (c) can be followed by the commit. That commit is non-effectful, because nothing consumes the heartbeat and recovery is absent. The transaction is **never credited** if a cutoff is present at read-back.

NTI emits no dispatch classifications. A DENIED record means a profile violation and HALT. It is never reported as "never dispatched". There is no awaiting caller and no admission authority. If the helper loses a PID 1 job result or the journal, or passes its 120 s deadline, the transaction fails with HALT. There are no probes.

**Evidence X2:** pause at (a), (b) and (c) and cross each cutoff in turn. **FAIL** if a commit lands after a cutoff that won before (c), or if a transaction is credited despite a cutoff.

### 4.2 Condition (3): authenticated preflight (R2)

**Roles.**
- **Verifier and interlock owner:** `/usr/local/sbin/jarvis-nti-verify` as `jarvis-nti-txn@<txn>.service` (root). It holds `flock` on `/var/lib/jarvis-nti/interlock.lock` for the whole transaction.
- **Endpoint:** PID 1's root-only manager bus, used for `StartUnit`, job results, `InvocationID`, `ExecMainCode`/`ExecMainStatus`, `ExecMainStartTimestamp`/`ExecMainExitTimestamp` and cgroup state. Journald trusted fields (`_SYSTEMD_UNIT`, `_SYSTEMD_INVOCATION_ID`, `_UID`) supplement it.
- **No caller-facing endpoint:** `jarvis` receives no receipt, permit, lease or session.

**Binding.** For each step the helper records:
- the `txn` and `boot_id`;
- the unit's `InvocationID`, exit status, PID 1 timestamps and journal cursor range;
- digests of the unit files, drop-ins, env, the loaded AppArmor policy (the kernel-exposed policy hash under `/sys/kernel/security/apparmor/policy/`) and the manifest;
- before and after the step: UID emptiness for both accounts (real, effective, saved and filesystem UIDs, from `/proc/*/status`), no pending jobs, and no populated cgroups.

Same-UID impersonation is excluded because no other process with either UID exists.

**Stage 6** (HALT asserted, epoch unauthorized).
1. The helper starts `jarvis-preflight-diagnose.service` once. It runs `User=jarvis` and `AppArmorProfile=jarvis-nti`, executes `/srv/jarvis/venv/bin/python -m core.bootstrap preflight` with the RUNBOOK:425-426 env and cwd, and has `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data` (Stage 9 paths at RUNBOOK:543, minus backups). It has no HALT `ExecStartPre`.
2. **PASS:** exit 1, `halted: True`, every check `[ok]`, and exactly one blocker, `kill switch halted: halt file present: /etc/jarvis/HALT` (`bootstrap.py:124-125,190-202`; `safety.py:137-139`).
3. The helper verifies teardown.
4. Separately, the observe unit's HALT `ExecStartPre` refusal (exit 3) is observed.

**Stage 15** (after RUNBOOK:1435-1453 and owner approval).
0. **P1 dependency (E3).** The role-aware preflight `rt.preflight(role="reconciliation_sweep")` **does not exist at `aec1c87`**: `Runtime.preflight(self)` takes no arguments (`core/bootstrap.py:88`). It is P1's future API (`P1-G0-design-v1.md:52-74`). Until P1 lands, the observe unit runs without workspace write access, gets a `workspace not writable` blocker (`bootstrap.py:142-143`), and can only exit 2. Stage 15 under NTI therefore **depends on P1**, which stays held behind F-090 and F-092.
1. The operator authorizes the epoch (§5.2) and sets OBSERVE through `jarvis-nti-state-admin` (`jarvis-state`).
2. After the authorized HALT release, the diagnose unit must exit 0 with every check `[ok]` and zero blockers. NTI is disarmed by construction.
3. Under the same lock, the sweep transaction runs once: snapshot → observe → publish → read-back (§4.3).
4. The daemon is not installed (G5).
5. On any failure, HALT is reasserted by `ExecStopPost=` and `OnFailure=jarvis-nti-reassert-halt.service`, and on the next boot by the boot guard.

**F-094.** The observe unit keeps the Stage 9b confinement (`ProtectSystem=strict`, `ReadWritePaths=/srv/jarvis/data`, RUNBOOK:624-637). It reports `workspace_writable=False` truthfully. P1's unchanged literal sweep role, bound at `reconciliation_sweep.py:129` (`P1-G0-design-v1.md:52-102`), stops treating the workspace as required, and every shared blocker is kept. P1 keeps its own gates. **Interaction disclosed:** P1's B2 expectation that the sweep writes the audit lock and checkpoint must be restated at P1's re-pin. Under NTI only the publisher writes protected state.

**Three operational preflight sites** (`continuous_cycle.py:280`, `f108_supervision.py:204-209`, `route_entrypoint.py:473-485`): not installed and kernel-denied. B2's obligations carry forward unchanged, and NTI takes no credit for them.

### 4.3 Publisher inputs and observe exit semantics (B4)

At the pin, `main()` constructs `Runtime`, runs `run_one_sweep`, and returns 0 only when `swept` is true. That requires the heartbeat write to happen in the same process (`reconciliation_sweep.py:182-186,166-177`). **No NTI unit runs that combined `main()`.** Under the NTI layout it could not open state for writing, would fail and would exit nonzero.

**New observe mode** (`python -m core.reconciliation_sweep observe <txn>`):

| Exit | Meaning |
|---|---|
| 0 | `rt.preflight(role="reconciliation_sweep")["go"]` was true (P1 API, absent at the pin; see §4.2 item 0), the claim-store snapshot was read **read-only** (`mode=ro` under the §2.4 rule, from `/srv/jarvis/handoff/<txn>/`), the pending-service set was computed, and the image `/srv/jarvis/data/sweep/out/<txn>.json` was written and fsynced |
| 2 | Preflight refusal. Same code as today's non-swept path; no image is written |
| 1 | Any other error |

The image contains only `{schema, txn, preflight_go: true, pending_services: [...]}`. **It contains no timestamp, and no counts are used.**

**Publisher** (`jarvis-state-publish@<txn>`, as `jarvis-state`, `ReadWritePaths=/srv/jarvis/state`, `InaccessiblePaths=` workspace). It proceeds only if all of the following hold:
- PID 1 reports the observe `InvocationID` exited with code `exited` and status 0, and its cgroup is empty;
- the image passes the strict checks: `O_NOFOLLOW`, a regular file, owner `jarvis`, at most 4 KiB, exact schema, matching `txn`, `pending_services == []`;
- the **real** claim store also has zero pending claims, and the store generations equal those recorded at snapshot.

Observe mode only **reads** the claim store; it never writes it (E7). The publisher's own check of the real store, as owner, is authoritative. The observe image is advisory: it can stop a publish, but it can never cause one.

The commit follows §4.1. **Heartbeat time** = the publisher's own `time.time()`, sampled at step (c). It must satisfy `observe ExecMainExitTimestamp ≤ t ≤ observe ExecMainExitTimestamp + 60 s` (PID 1 wall clock); otherwise the publisher fails. The failure counts are loaded from the real store and saved unchanged, since no services exist. The payload adds `txn`, `observe_invocation` and `publish_invocation`. `_heartbeat_admissible` reads only `last_swept_at` (`persistent_guards.py:465-480`). Publisher exit 0 means committed and rechecked.

`jarvis` can therefore influence only one bit: whether a publish happens. It cannot influence the content.

**Attribution at read-back:**
- the row generation advanced by exactly one, or the row was created;
- the payload IDs match;
- the row is admissible under the 900 s/5 s window (`persistent_guards.py:127-129`);
- `jarvis-state`'s only process during the window was the publish unit.

An already-fresh row, an unexplained change, or success at unit level only is a **FAIL**.

**Evidence X3:** both Stage transactions; exact outputs; negative tests (stale `txn`, forged image, a same-UID process present, an already-fresh row, an image carrying an injected time field); helper SIGKILL after HALT release; a distinct boot.

### 4.4 Condition (4): restart and restore without replay

- **Inhibit.** `/etc/jarvis/BACKUP_IN_PROGRESS` drop-ins (RUNBOOK:980-1000) are extended to every NTI unit, template and timer, and the helper refuses to run under them. Under the lock: mask the timer; cancel pending jobs; stop units and verify each job result; check cgroups are empty; take a UID inventory for both accounts. Writers are excluded because only an absent principal can write state. All of this happens before backup, update or restore touches state, data or state-backups. The halt socket stays live during maintenance; halting is always allowed.
- **Epoch.** `jarvis-nti-boot-guard.service` (root, `DefaultDependencies=no`, ordered before every NTI unit) writes HALT on every boot. Epoch authorization lives in tmpfs (`/run/jarvis-nti/epoch`). `authorize-epoch`, run at the root console, binds:
  - `boot_id`;
  - the policy digests;
  - fresh emptiness evidence;
  - the admission-store digest.

  It is independent of clearing HALT, and of a TRIPPED reset, in both orders.
- **Restore.** Each authorization appends `{boot_id, epoch, manifest digest, admission-store digest}` to a root witness. That witness is copied off-host, outside every rollback domain, before authorization completes. A restored system stays disarmed unless both of these hold:
  - (i) the witness covers every epoch since the snapshot, and each was NTI;
  - (ii) the restored admission-bearing stores (F-108 store and secrets, idempotency ledger, blast-radius state, pending claims, leases) are absent or empty.

  Otherwise the full C1 regime applies.
- **Evidence X4:** pending jobs; an incomplete inhibit; a competing writer; drift; a lost acknowledgement; both reset orders; coherent and powered-off whole-guest rollback with the witness kept off-guest.

### 4.5 Condition (5): holds

Every existing hold remains in force:
- HALT stays asserted; the daemon stays unstarted (G5); recovery stays disabled.
- B4 stays deferred; Stage 15 stays blocked.
- P1 stays held behind F-090 and F-092. The owner's Codex hold continues.
- F-093 and F-094 stay PARKED. The B1/C1 kit stays parked.
- The chain of Director verification, G1 and a Council disposition under Q7 still applies.
- Owner approval is required for the scope change.

## 5. Residual risks, unknowns, FAIL conditions (PC6)

### 5.1 Experiments (not authorized here)

- **X1-a:** systemd ordering.
- **X1-b:** the Ubuntu kernel exec path.
- **X1-c:** import closure and complain-mode zero-exec census.
- **X1-d:** DENIED-record delivery.
- **X2:** the commit cutoff.
- **X3:** the transactions and attribution.
- **X4:** maintenance and restore.
- **X5:** read freshness and fail-closed behavior.
- **X5b:** the halt channel.

### 5.2 FAIL conditions

The proposal fails if any of the following occurs:
- any exec succeeds under the profile;
- any non-owner read returns a pre-commit value issued after the commit, or succeeds over a hot journal or WAL;
- Stage 6 shows extra detail;
- the halt channel can clear a halt or raise autonomy;
- heartbeat attribution is ambiguous;
- an unconfined context exists for either account;
- Council rules the relocation, the publisher or the read path an exemption or weakening;
- the witness does not survive whole-guest rollback.

### 5.3 Residuals

- Root, PID 1, the kernel and policy loading are trusted.
- `jarvis` can read protected state (a confidentiality cost).
- A raw HALT can land after a commit.
- Clock rollback is possible after a restore.
- DELETE mode lowers concurrency (`SQLITE_BUSY` maps to fail-closed).
- Absence of DENIED records proves nothing.
- **A self-halt is cleared together with an operator HALT (E5).** A self-halt lands in the operator HALT-file source, so the operator procedure that clears HALT also clears the self-halt. `halt.log` is the record of it, and the operator must review `halt.log` before clearing HALT.
- The halt sink adds root attack surface: a root parser for 256-byte datagrams from group `jarvis`, and one root instance per connection, capped by `MaxConnections=`. A flood is fail-safe (no `ACK`, so the latch is kept).
- Component drift between attestations: the helper re-attests at each transaction, a root `jarvis-nti-attest.timer` appends digests and enumerates every loaded unit with `User=jarvis*` to the witness, but a trusted root could still install and remove a component between samples.
- The B1/C1 kit failed, so X3 and X4 have no harness.

## 6. PC3 trace and required writes (E1)

### 6.1 v3 G1 failure reasons (`wave2-2026-12-03/R-o2-v3-g1-1203-r1/RESULT.md`) and how NTI avoids each

| v3 G1 reason | How NTI avoids it |
|---|---|
| D1. The release rule ends before the effect: a consumed permit can still be followed by an exec | No permit exists. A static deny is enforced before the point of no return (§1.3). The commit boundary has its own recheck, and no transaction is credited after a cutoff (§4.1). |
| D2. Three operational preflight sites and attemptless HALT left unspecified | These sites are not installed, and the kernel denies them. The obligation is carried forward explicitly, not claimed (§4.2). |
| D3. Caller-only status loss leaves admission open; no terminal evidence for standalone probes | There is no admission authority and there are no probes. If the helper loses status, the transaction fails within a bounded time and HALT is set (§4.1). |
| D4. Disarmed handoff incomplete | One root helper owns the lock across diagnose, snapshot, observe, publish and read-back. Evidence is bound by PID 1. There is no session and no permit (§4.2, §4.3). |
| D5. No O2 maintenance inhibit; coherent rollback unresolved | The inhibit covers every NTI unit and UID. Restore relies on the off-host NTI witness plus empty admission stores; otherwise the full C1 regime applies (§4.4). |
| v3 made ScopeGuard depend on an executor-context receipt | ScopeGuard is unchanged and truthful through DAC (§2.3). Preflight consumes no receipt. |
| Same-UID coordinator and worker identity | There are no shared-UID peers. Emptiness is verified, and the evidence uses journald trusted fields (§4.2). |
| `trip()` persistence is best-effort | A durable, monotone halt channel to the root sink (§3), plus root HALT reassertion and the boot guard (§4.2, §4.4). |
| SUSPECTED: effective units, rapid-restart teardown, policy drift, Phase 4 census | These become experiments X1 to X5b. The Phase 4 entry point is not installed. |

### 6.2 Required writes preserved

- **Schema creation, the lock file and the checkpoint:** done by provisioning, running as `jarvis-state`.
- **Heartbeat and failure counts:** written by the publisher (§4.3).
- **OBSERVE setting and the operator's safety-DB reset:** done by `jarvis-nti-state-admin`, invoked by root.
- **Durable self-halt and autonomy lowering by `jarvis`:** go through the halt sink (§3).
- **Not required in NTI:** audit appends from `jarvis` processes, because no NTI unit performs an audited action. This is a lost capability (§1.5), not a required write that is being prevented.

## 7. Implementation scope (future authorized package only, PC7)

### 7.1 Existing PROTECTED files (each needs ruled scope)

- `security/protected_state_registry.py`: `state_dir` resolution and the new entries below.
- `security/scope_guard.py`: new `FORBIDDEN_RELATIVE` entries.
- `core/bootstrap.py`: `JARVIS_STATE`, plus adding `INSTALLED_ARTIFACTS` to `forbidden_absolute`. This adds targets and removes none. Serialize with P1.
- `core/safety.py`, `core/autonomy.py`, `core/audit_log.py`: §2.4, §2.5 and §3.
- `core/mission_runner.py`: path consumers at `:1658,1832`.

### 7.2 New entries to add (B3)

All require a ruled protected-file scope.

**In `security/scope_guard.py` `FORBIDDEN_RELATIVE`, and the matching `SourceArtifact(..., Classification.PROTECTED, ...)` in `SOURCE_ARTIFACTS`,** kept in lockstep by `tests/test_protected_state_registry.py`:
- `core/state_publish.py`
- `core/reconciliation_sweep.py` (its observe mode feeds the publisher)
- `deploy/nti/manifest.sha256`
- `deploy/nti/apparmor/jarvis-nti`
- `deploy/nti/sbin/jarvis-nti-verify`
- `deploy/nti/sbin/jarvis-nti-halt-sink`
- `deploy/nti/sbin/jarvis-nti-state-admin`
- `deploy/nti/sbin/jarvis-nti-provision`
- `deploy/nti/units/jarvis-preflight-diagnose.service`
- `deploy/nti/units/jarvis-state-snapshot@.service`
- `deploy/nti/units/jarvis-sweep-observe@.service`
- `deploy/nti/units/jarvis-state-publish@.service`
- `deploy/nti/units/jarvis-nti-txn@.service`
- `deploy/nti/units/jarvis-nti-boot-guard.service`
- `deploy/nti/units/jarvis-nti-reassert-halt.service`
- `deploy/nti/units/jarvis-nti-halt.socket`
- `deploy/nti/units/jarvis-nti-halt@.service`
- `deploy/nti/units/jarvis-nti-attest.service`, `.timer`
- `deploy/nti/units/90-backup-inhibit.conf`

Individual files are listed because ScopeGuard compares exact resolved paths (`scope_guard.py:160-173`).

**New `INSTALLED_ARTIFACTS` in `security/protected_state_registry.py`** (absolute, PROTECTED, added to `forbidden_absolute`):
- `/etc/apparmor.d/jarvis-nti`;
- each `/etc/systemd/system/<unit>` above, and its `.d/` drop-ins;
- `/usr/local/sbin/jarvis-nti-*`;
- `/etc/jarvis/HALT` (already present);
- `/var/lib/jarvis-nti/halt.log`, `/var/lib/jarvis-nti/interlock.lock`, `/var/lib/jarvis-nti/witness.log`;
- (E6) `/run/jarvis-nti/epoch` (volatile epoch authorization);
- (E6) the transaction records `/var/lib/jarvis-nti/txn/<txn>.json`. Each record path is created by the helper, and each new record is registered through a fixed-directory resolver, because ScopeGuard compares exact paths;
- (E6) the parent directories `/var/lib/jarvis-nti/txn` and `/run/jarvis-nti`. These are root-owned, 0700 except the socket directory at 0755, so a missing record is covered by the parent-writability check (`scope_guard.py:295-297`).

**New `RuntimeArtifact` entries** (PROTECTED, resolved under `state_dir`): `/srv/jarvis/handoff` snapshots.

### 7.3 Governed, non-protected files

- `infrastructure/persistent_guards.py` (heartbeat payload fields);
- `core/route_entrypoint.py:367,400` and `core/f108_supervision.py:23,120,132` (path consumers);
- tests: §2.4 readers, X5-style unit races, the split sweep, attribution, the registry and lockstep;
- RUNBOOK Stages 2, 5, 6 (unit instead of `sudo`), 9 (no `jarvis.service` in NTI), 9b, 12 and 15.

**Excluded:** the F-092 drain, O2/F-108, P1 content, and gate logic beyond §2.4 and §3.

## 8. Decisions this would put to Aditya

1. Whether to accept a diagnostic-only production scope.
2. Whether to accept the `jarvis-state` principal and the read-confidentiality cost.
3. Whether to grant the protected scope in §7.
4. Whether to confirm D-1(b).
5. Whether to authorize X1 to X5b on a VM clone.
6. How to record the findings as "resolved for the NTI profile only", without closing them.

## 9. NOT authorized by this paper

This paper authorizes none of the following:
- implementation, or edits to any code, test, unit or runbook;
- protected-file edits;
- privileged installation or policy loading;
- any experiment (X1 to X5b);
- deployment;
- removing HALT, starting the daemon or enabling recovery;
- Stage 15;
- unparking B4;
- closing F-093 or F-094;
- any production-enforcement claim;
- a production-scope change without Aditya's explicit approval;
- reuse of B1/C1 authority.

Ruled by: none. Worker draft. Council disposition pending; Aditya may overrule; second-person check pending (Javed).

## Edits applied (E1-E7)

| Edit | Section changed |
|---|---|
| E1: PC3 trace table and "Required writes preserved" restored | §6 (replaces placeholder), as §6.1 and §6.2 |
| E2: mojibake | Whole file re-encoded as UTF-8 without BOM. r2's bytes contained no mojibake sequences; the garbling came from reading the file as a non-UTF-8 encoding |
| E3: `rt.preflight(role=...)` absent at the pin; Stage 15 depends on P1 | §4.2 (Stage 15, item 0), §4.3 (exit-0 row) |
| E4: complete import closure; `f108_supervision` lazy | §1.3(c) |
| E5: halt.log cap and rotation, `MaxConnections=`, `LOWER` via `jarvis-state`, disclosure that clearing HALT also clears a self-halt | §3, §5.3 |
| E6: epoch file and transaction records registered | §7.2 `INSTALLED_ARTIFACTS` |
| E7: observe reads the claim store read-only; the publisher's recheck is authoritative | §4.3 |