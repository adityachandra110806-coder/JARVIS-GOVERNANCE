# G0 PROPOSAL (PAPER ONLY): F-093/F-094 remedy in a deployment profile with no reachable tool-image launch, "NTI" (r1)

STATUS: DRAFT, PAPER ONLY. Pinned to `aec1c878fde45c68620283d60f312f44b1f5aeeb`. Authority: the "different architecture" condition of `wave3-2026-12-04/COUNCIL-f093-feasibility-review-1204-r1/RESULT.md` (final CONDITIONS bullet). This paper authorizes nothing (see section 7). It needs Director verification, a bounded independent G1 review and an explicit Council disposition. Any change to the production scope also needs Aditya's explicit approval.

Paths under `core/`, `security/`, `infrastructure/`, `capabilities/` are relative to `01-CORE-ENGINE/`. `RUNBOOK` means `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`. Record paths are relative to `followups/`. All `file:line` citations are at `aec1c87`.

## PASS CRITERIA (verbatim, for the reviewer)

PC1 every Council condition (2)-(5) answered with mechanism + files + evidence; PC2 no check weakened, no protected state exempted, no workspace widened; PC3 every v3 G1 failure reason traced and avoided; PC4 no-tool-image property enforced by OS mechanism with a source-level argument, not Python; PC5 every claim about current code cites aec1c87 file:line and is accurate; PC6 residual risks and lost capability stated honestly; PC7 implementation scope bounded with protected files named.

## 0. The mechanism in brief

1. **No tool image can start.** Every unit that runs JARVIS code carries a kernel MAC (AppArmor) profile with no exec permission at all. The kernel checks a static policy before exec's point of no return, so no permit exists and nothing can race a cutoff. The remaining layers back this up: accounts with no login, no cron/at, no user manager, no manager bus, noexec mounts, an empty bounding set, `NoNewPrivileges`, and the Codex/O2/F-108/recovery components not installed.
2. **F-093 is resolved by splitting principals, not by changing checks.** Protected runtime state moves to `/srv/jarvis/state`, owned by a new account `jarvis-state`. The `jarvis` account, which runs every preflight, gets read-only access to it. ScopeGuard Layer 1 then reports ENFORCED truthfully, using its unchanged code. `JARVIS_DATA` stays writable by `jarvis`.
3. **Writers are separate from verifiers.** Only a fixed `jarvis-state` publisher unit writes protected state, and it runs no model-influenced code. The confined sweep (as `jarvis`) verifies and observes. The publisher commits only after PID 1 shows that the sweep invocation completed successfully in the same root-held transaction.
4. **Evidence is bound by PID 1, not by a receipt protocol.** A root interlock helper holds a single lock for each transaction. Each step is a fixed unit whose InvocationID, exit status and journal records (trusted fields set by journald) bind the evidence. No caller receives a receipt, permit or session.
5. **Every boot is a disarmed epoch.** A root boot guard asserts HALT. Epoch authorization lives in volatile `/run`. A restore stays disarmed until an off-host witness shows that every epoch since the snapshot was NTI, which means no admission-capable component existed, and so no admitted intent can have been erased.

## 1. Profile definition

### 1.1 What "no reachable tool-image launch" means

**Tool-image launch** means any `execve`/`execveat` performed by, or on behalf of, any process that runs JARVIS code or runs under the `jarvis` or `jarvis-state` UIDs. This includes the Codex CLI, systemctl, OpenSSL, shells, F-108 workers, interpreters reached through shebang or binfmt, `ld.so` invoked directly, `/proc/self/fd/N` and memfd images. The only image installed for each NTI unit is the single, unit-file-fixed `ExecStart`/`ExecStartPre` binary that PID 1 executes when it applies the profile.

**Census of every exec site at the pin, and why each is unreachable in NTI:**

| Exec site | Reached from | NTI disposition |
|---|---|---|
| `security/exec_verify.py:101-110` (`ExecutableBinding.run`) | `core/codex_cli_dispatcher.py:247-255` (local branch), `core/recovery_executor.py:159`, `:217` | No dispatcher, recovery executor or health probe is composed by any NTI unit. If one were reached anyway, the kernel would deny the exec (layer E2) and the result would fail closed as `FD_EXEC_UNAVAILABLE` (`exec_verify.py:107-108`). |
| `core/f108_output.py:23-28` (`managed_run`) | `codex_cli_dispatcher.py:242-245` (worker branch) | No F-108 coordinator, launcher or worker unit is installed. Kernel denial as above. |
| `core/f108_launcher.py:139-146` (worker `Popen`) | `/route`, continuous cycle (`core/route_entrypoint.py`, `core/continuous_cycle.py`) | `/route` and the cycle are not installed as units. Kernel denial as above. |
| `core/observation_sources.py:220-228` (PATH `openssl`) | certificate observation | Not composed. Kernel denial as above. The service observer's `_health_check` (`:83-86`) is injected, and no NTI unit injects one. |
| `capabilities/deployment.py:68`, `local_dispatcher.py:788`, `scheduling.py:128,143,168`, `security_assistant.py:88`, `voice.py:66` | capabilities layer | No NTI unit imports `capabilities/`. Kernel denial as above. |

The census is source-level only. **INSUFFICIENT EVIDENCE**: the separate Phase 4 entry point (`-m main`, RUNBOOK:533) is a held placeholder, so it cannot be censused. NTI therefore does not install `jarvis.service` at all.

### 1.2 OS enforcement layers (none is Python)

| Layer | Mechanism | What it closes |
|---|---|---|
| E1. Accounts | `jarvis` and `jarvis-state` are system accounts with shell `/usr/sbin/nologin`, a locked password, no sudoers or polkit grants, `loginctl disable-linger`, and `/etc/cron.allow` and `/etc/at.allow` listing root only. Stages 6 and 15 run as fixed units, not through `sudo -u jarvis` (a runbook change, section 3.3). | Any **unconfined** execution context for these UIDs. Without one, E2 governs every process that runs under them. |
| E2. Kernel MAC (primary) | AppArmor profile `jarvis-nti` in enforce mode, attached through `AppArmorProfile=jarvis-nti` on every NTI unit that runs as `jarvis` or `jarvis-state`. The profile contains **no `x`, `ix`, `px`, `cx` or `ux` rule**. It grants `r` and `m` only on the interpreter, venv, stdlib and `/usr/lib` libraries, and grants `rw` only on the unit's write paths. It has an explicit `deny /run/systemd/private rw`, `deny /run/dbus/** rw`, `deny ptrace`, `deny signal (send) peer=unconfined`, `deny network inet, inet6`, and denies `m` on data, state, workspace, `/tmp` and `/dev/shm`. | Every exec, including through `/proc/self/fd`, memfd, shebang, binfmt and `ld.so`. Also manager-bus control (systemctl-equivalent D-Bus calls) made without exec. |
| E3. Mount and syscall | `NoNewPrivileges=yes`, `CapabilityBoundingSet=` (empty, so no `CAP_MAC_ADMIN`), `RestrictSUIDSGID=yes`, `NoExecPaths=/srv /tmp /var /run /dev/shm`, `MemoryDenyWriteExecute=yes`, `PrivateNetwork=yes`, `RestrictAddressFamilies=AF_UNIX`, `ProtectSystem=strict`, and host sysctl `vm.memfd_noexec=2`. | Second barrier on writable trees. No policy change from inside the unit, no privilege gain, no network. |
| E4. Absence | The Codex CLI is not installed. No `deploy/o2/` assets, no F-108 coordinator or launcher units, no `jarvis.service`, `JARVIS_AUTORECOVER_SERVICES` empty, no `/route` tooling on the host. | Defense in depth only. Absence is configuration, and the safety claim does not rest on it. |

### 1.3 Source-level argument (PC4)

On Linux, `execve`/`execveat` reach `bprm_execve()` in `fs/exec.c`. That function calls `bprm_creds_for_exec()`, which invokes the LSM hook `security_bprm_creds_for_exec()`, before `exec_binprm()` and before `begin_new_exec()`, the point of no return where the new image replaces the old one. AppArmor implements this hook as `apparmor_bprm_creds_for_exec()` in `security/apparmor/domain.c`. That function finds the exec permission for the target in the current profile and returns `-EACCES` when no `x` rule matches. That happens before any image installation. Interpreter re-entry (binfmt_script/binfmt_misc) loops back through the same `bprm` path, and each new target is mediated again.

**Why the v3 cutoff problem does not arise here.** The Council's cutoff obligation (disposition condition 2) exists because a permitted launch has a window between the authorization decision and image installation. In NTI the decision is a **static, unconditional deny**. The policy is loaded and enforced before the unit starts, and no permit, grant or state transition changes it, so there is no "permit then unguarded start". This argument applies only to the kernel and AppArmor versions pinned in experiment X1 (section 5). The function names above come from mainline v6.x and **must be re-verified against the pinned Ubuntu 24.04 kernel source**. Until X1 confirms them, this is **SUSPECTED, not CONFIRMED**.

### 1.4 Capability lost (PC6)

NTI runs exactly two things: preflight diagnostics and the reconciliation-sweep heartbeat. It has no Codex dispatch, no `/route`, no continuous cycle, no F-108 execution, no recovery and no service-status or certificate probes. It has no capabilities-layer execution (documents, voice, scheduling, deployment, security assistant, playwright), and no daemon, since G5 already holds it. `jarvis` processes cannot durably trip the safety DB or append audit rows. They keep the in-process latch (`core/safety.py:182-183`), and the root helper reasserts the HALT file instead. Every reboot requires explicit operator re-authorization. "Observation from externally supplied records" names the profile's intended purpose, but no consumer is wired at the pin. NTI does not add one.

## 2. F-093 structural resolution

### 2.1 The contradiction at the pin

- `Runtime` builds `forbidden_absolute` from the three DBs, the HALT file, the audit checkpoint and its lock, and every PROTECTED runtime artifact (`core/bootstrap.py:63-74`). Those artifacts resolve directly under `JARVIS_DATA` (`security/protected_state_registry.py:153-188,239-245`). ScopeGuard marks a target unprotected if the target or its parent is writable, including the parent of an absent target (`security/scope_guard.py:284-298`). Preflight requires writable data (`bootstrap.py:111,144-145`).
- **Second contradiction, inside one process.** `verify_chain()` opens the checkpoint lock with mode `"a+b"` (`core/audit_log.py:355,573`). That requires write access to a path ScopeGuard requires to be unwritable (`registry:227-236`). No UID layout satisfies both under current code.
- **Third contradiction.** The sweep runs preflight and then writes PROTECTED stores in the same process (`core/reconciliation_sweep.py:129-131,140-142,166-170`; claim and lease stores in `registry:174-183`). Any process that writes protected state sees ScopeGuard ADVISORY, so it can never pass preflight.

### 2.2 Layout (proposed; installed by root at Stage 2)

| Path | Owner:group | Mode | Notes |
|---|---|---|---|
| `/srv`, `/srv/jarvis` | `root:root` | 0755 | unchanged (RUNBOOK:72) |
| `/srv/jarvis/state` | `jarvis-state:jarvis-stateread` | 0750 | **new**. Holds the safety, autonomy and audit DBs, audit `.checkpoint` and `.checkpoint.lock`, all PROTECTED runtime artifacts, and their `-wal`/`-shm`/`-journal` files |
| files in state | `jarvis-state:jarvis-stateread` | 0640 | the publisher runs with `UMask=0027`. The lock is pre-created by provisioning |
| `/srv/jarvis/data` | `jarvis:jarvis` | 0750 | unchanged. Non-protected only: `sweep/out/`, test output |
| `/srv/jarvis/handoff` | `jarvis-state:jarvis-stateread` | 0750 | **new**. Read-only snapshots for the sweep. The parent is root-owned, so `jarvis` cannot rename the directory |
| `/srv/jarvis/state-backups` | `root:root` | 0700 | **new**. State backups move out of the `jarvis`-owned `/srv/jarvis/backups` (RUNBOOK:76), so `jarvis` cannot plant a forged restore set |
| `/srv/jarvis/app/workspace` | `jarvis:jarvis` | 0750 | **unchanged** (RUNBOOK:77). It is not widened |
| `/var/lib/jarvis-nti`, `/run/jarvis-nti` | `root:root` | 0700 | interlock lock, transaction records, epoch authorization (in `/run`, so volatile) |

`jarvis` is a member of `jarvis-stateread` and of no other new group. `jarvis-state` has no access to the workspace (`InaccessiblePaths=` in its units). The environment sets `JARVIS_SAFETY_DB`, `JARVIS_AUTONOMY_DB` and `JARVIS_AUDIT_DB` under `/srv/jarvis/state`; these are already env-selectable (`bootstrap.py:48-50`). A new `JARVIS_STATE=/srv/jarvis/state` drives the registry.

### 2.3 Why ScopeGuard is then truthful, and nothing is weakened (PC2)

For the `jarvis` principal, every entry in `_forbidden_real | _forbidden_absolute_real` and every parent is non-writable by DAC: source files are root-owned (RUNBOOK:73), `/etc/jarvis` is root-owned, and the state entries and their parent belong to `jarvis-state` with mode 0750. `enforcement_report()` therefore returns ENFORCED from unchanged code (`scope_guard.py:282-312`), and the verdict text's own condition, "chowned to an account JARVIS does not run as" (`:310`), is literally met. `data_writable` and `workspace_writable` are true in the diagnostic unit. No ScopeGuard, KillSwitch, preflight or blocker code changes. No artifact leaves the registry: protected entries are **relocated, not exempted**, and still resolve into `forbidden_absolute`. Required database writes are **performed by `jarvis-state`, not prevented** (section 3.3).

### 2.4 Code changes this layout requires (all future, all needing ruled scope)

- **`security/protected_state_registry.py` [PROTECTED, `scope_guard.py:82`]**: resolve RUNTIME_ARTIFACTS from a `state_dir`, with `resolve_runtime_protected_paths(state_dir)`. Classifications are unchanged.
- **`core/bootstrap.py` [PROTECTED, `:74`]**: add `self.state = env("JARVIS_STATE", self.data)`, so non-NTI layouts are unchanged by default, and pass `self.state` at `:69`. **No change to `preflight()` or its blockers.** Serialize this with P1's separate edit to the same file.
- **`core/safety.py`, `core/autonomy.py`, `core/audit_log.py` [all PROTECTED, `scope_guard.py:70-73`]**: add a non-owner read path. When an existing DB is not writable by this process, open it as `file:<path>?mode=ro&immutable=1`, verify the schema exists instead of running `executescript(SCHEMA)`/`PRAGMA journal_mode=WAL` (`safety.py:99-102`, `autonomy.py:78-80`, `audit_log.py:150-151,176`), and **fail closed if `<path>-wal` exists with nonzero size** (the existing latch, broken or `intact: False` outcomes). In `verify_chain`, open an existing lock with `O_RDONLY` when it is not writable. `flock` is independent of the open mode. Verification logic, owner behavior and all fail-closed paths are unchanged. One fail-closed condition is added.
- **`core/reconciliation_sweep.py`, `infrastructure/persistent_guards.py`** (governed, not on the protected list): split the sweep into observe and publish halves (section 3.3), and resolve store paths through `rt.state` (`reconciliation_sweep.py:96-101`). Add `txn`, `observe_invocation` and `publish_invocation` to the heartbeat payload. `_heartbeat_admissible` reads only `last_swept_at` (`persistent_guards.py:465-480`).
- **Path consumers that NTI never reaches but that must stay consistent**: `core/mission_runner.py:1658,1832` [PROTECTED, `scope_guard.py:89`], `core/route_entrypoint.py:367,400`, and `core/f108_supervision.py:23,120,132`. All move to `rt.state`, or the package must show they cannot diverge from the registry.

## 3. Council conditions

### 3.1 Condition (2): what can start across a cutoff

**Mechanism.** No tool image can start at any time (sections 1.2 and 1.3), so no cutoff race exists at image start. The **remaining effect-owning boundary** is the publisher's SQLite commit of the heartbeat and failure counts into `/srv/jarvis/state`. The rule there is:

- (a) Under the transaction lock, the publisher checks HALT, the maintenance inhibit, epoch authorization for the current `boot_id`, and the transaction deadline (`CLOCK_BOOTTIME`).
- (b) It runs `BEGIN IMMEDIATE`.
- (c) It rechecks all four inside the transaction.
- (d) It commits.

A cutoff that wins before (c) prevents the write. A raw HALT asserted after (c) may still be followed by the commit. That commit can cause no external effect, because NTI has no consumer that acts on it (recovery is absent). The helper's read-back rechecks HALT, and the **transaction is never credited** when a cutoff is present at read-back.

- **"Never dispatched":** NTI emits no dispatch classifications. A kernel exec denial (AppArmor `DENIED` audit record) in any NTI unit is classed as a **profile violation**. It latches HALT through the helper and is never reported as an ordinary or "never dispatched" result.
- **Caller-only status loss:** no caller awaits execution status, and there is no admission authority to keep open. The helper is the only party awaiting unit outcomes. If it loses the PID 1 job result or journal stream, or exceeds its 120 s `CLOCK_BOOTTIME` deadline, it treats the transaction as failed and reasserts HALT, independent of any `jarvis` process or safety DB write.
- **Standalone probes:** absent (section 1.1).

**Files:** the AppArmor profile and unit files (new, under a proposed `01-CORE-ENGINE/deploy/nti/`), the publisher entry point, and `core/reconciliation_sweep.py`.

**Evidence (X1, X2):**
- Under each NTI unit, attempted exec of codex, systemctl, `/bin/sh`, `/proc/self/fd/N`, a memfd image, a shebang script and `ld.so <bin>` must each return `EACCES` with an AppArmor `DENIED` record, and must leave no new image (no `PTRACE_EVENT_EXEC`, no `exec` audit success).
- A positive control (the same binary outside the profile) must start.
- The publisher must be paused at (a), (b) and (c) while HALT, inhibit, epoch removal and deadline are each crossed.
- **FAIL** if any image installs under the profile, if a write commits when the cutoff won before (c), or if a transaction is credited with a cutoff present.

### 3.2 Condition (3): complete authenticated preflight sequence

**Named roles.**
- **Verifier and interlock owner:** the root helper `/usr/local/sbin/jarvis-nti-verify`, running as `jarvis-nti-txn@<txn>.service`. It holds `flock` on `/var/lib/jarvis-nti/interlock.lock` for the whole transaction.
- **Authenticated endpoint:** PID 1's root-only manager bus (`/run/systemd/private`), used only by the helper for `StartUnit`, job results, `InvocationID`, `ExecMainCode`/`ExecMainStatus` and cgroup state. Journald records carry the trusted fields `_SYSTEMD_UNIT`, `_SYSTEMD_INVOCATION_ID` and `_UID`.
- **No caller-facing endpoint exists.** The `jarvis` process receives no receipt, permit, lease or session, so it can acquire no release authority and can replace no live session.

**Freshness and binding.** Each step is a fixed unit with a new InvocationID that PID 1 generates. The helper records `txn` (random), `boot_id`, unit name, InvocationID, the exit code and status, the journal cursor range, the digests of the unit files, drop-ins, the loaded AppArmor profile and the env file, and the profile manifest digest. Before and after every step it records UID emptiness for `jarvis` and `jarvis-state` (real, effective, saved and fs UIDs from `/proc/*/status`), with no pending jobs and no populated cgroups. Same-UID impersonation is excluded because no other process with these UIDs exists, which the helper checks, and journald trusted fields come from the sender's cgroup.

**Stage 6 (HALT asserted, epoch unauthorized).**
1. The helper takes the lock and verifies HALT is present, the inhibit is released for diagnostics, emptiness holds and the policy digests match.
2. It starts `jarvis-preflight-diagnose.service` once. This is `User=jarvis`, `Type=oneshot`, `AppArmorProfile=jarvis-nti`, with `ExecStart=/srv/jarvis/venv/bin/python -m core.bootstrap preflight` and the RUNBOOK:425-426 environment and cwd. It uses the Stage 9 write paths (`/srv/jarvis/app/workspace /srv/jarvis/data`, RUNBOOK:543, minus backups) and **no** HALT `ExecStartPre`, because the diagnostic must observe HALT itself.
3. **PASS:** `ExecMainStatus=1`, journal output with `halted: True`, every check `[ok]`, and exactly one blocker, `kill switch halted: halt file present: /etc/jarvis/HALT` (`bootstrap.py:124-125,190-202`; `safety.py:137-139`).
4. The helper then verifies teardown (unit inactive, cgroup empty, UID emptiness) and releases the lock. Separately, it starts the sweep observe unit and expects the HALT refusal (exit 3, `JARVIS-HALT-REFUSAL`) as an independent unit-level control.
5. **FAIL** on any additional blocker or halt detail, for example `safety store unreadable` from a failed read-only open, or on teardown failure.

**Stage 15 (only after every gate in RUNBOOK:1435-1453 and explicit owner approval).**
1. The operator authorizes the epoch (section 3.4) and sets OBSERVE through `jarvis-nti-state-admin` (running as `jarvis-state`).
2. After the authorized HALT release, the helper takes the lock and runs the same diagnostic unit. **PASS:** exit 0, every check `[ok]`, zero blockers. NTI is "disarmed" by construction: no release-capable component exists, the timer is disabled and no daemon unit is installed.
3. Still under the same lock, the helper runs the sweep transaction once:
   - `jarvis-state-snapshot@<txn>` (as `jarvis-state`) copies the claim and lease stores to `/srv/jarvis/handoff/<txn>/` with the SQLite backup API and records their generations.
   - `jarvis-sweep-observe@<txn>` (as `jarvis`, in the Stage 9b confinement: `ProtectSystem=strict`, `ReadWritePaths=/srv/jarvis/data`, RUNBOOK:624-637) runs `run_one_sweep`'s preflight using P1's literal sweep role and reads the snapshot. It writes `/srv/jarvis/data/sweep/out/<txn>.json` with its pass time and its pending-service set, which must be empty in NTI.
   - `jarvis-state-publish@<txn>` (as `jarvis-state`, `ReadWritePaths=/srv/jarvis/state`) checks that PID 1 recorded the observe InvocationID as exited with status 0 and torn down. It validates the image strictly (`O_NOFOLLOW`, a regular file owned by `jarvis`, a size cap, a schema, `txn` match, and a pass time within the observe unit's PID 1 start and exit timestamps). It checks that store generations are unchanged since the snapshot and that the real store has zero pending claims. It then runs `_save_failure_counts` and `write_heartbeat` with the cutoff rule from section 3.1.
4. **Attribution:** `jarvis-state` is the only principal that can write state, and its only process during the transaction is the publish unit (UID inventory). The row generation must advance by exactly one, or the row must be newly created. The payload must carry `txn` and both InvocationIDs. The row must be admissible at read-back under the existing 900 s/5 s window (`persistent_guards.py:127-129,465-480`). An already-fresh row, an unexplained generation change, or success at the unit level alone is a **FAIL**.
5. The daemon stays unstarted (G5). On any failure, including helper death, HALT is reasserted by `ExecStopPost=` and `OnFailure=jarvis-nti-reassert-halt.service`, and on the next boot by the boot guard (section 3.4).

**F-094 within (3).** The observe unit keeps the Stage 9b confinement and the existing data-only write path. Its preflight reports the true `workspace_writable=False`. Under P1's unchanged contract (`P1-G0-design-v1.md:52-102`), only the literal `reconciliation_sweep` role, bound at `reconciliation_sweep.py:129`, stops treating the workspace as required, and every shared blocker is kept. P1 keeps its separate return gates and its `core/bootstrap.py` protected scope. **Interaction disclosed:** under NTI the sweep makes no protected writes (the publisher does), so P1's B2 expectation of "audit lock/checkpoint ... writes" by the sweep must be re-stated at P1's re-pin.

**Three operational preflight sites.** The continuous cycle (`core/continuous_cycle.py:280`), the F-108 supervisor (`core/f108_supervision.py:204-209`) and the prepared route (`core/route_entrypoint.py:473-485`) are not installed and are kernel-denied (section 1.1). In NTI, attemptless HALT, reservation reuse and outer-cycle HALT have no executing subject. These obligations are **carried forward unchanged** (B2) to any profile that installs them. NTI claims no credit for them.

**Evidence (X3, an analogue of B1 on real units):** both transaction records; exact outputs; the observe and publish InvocationIDs; read-back; negative controls with a stale `txn`, a forged image, a same-UID process present, an already-fresh row, and helper SIGKILL after HALT release, followed by reassertion and a distinct-boot check.

### 3.3 Required writes preserved

- **Schema creation, lock file and checkpoint:** provisioning, run as `jarvis-state`.
- **Heartbeat and failure counts:** the publisher.
- **OBSERVE setting and an operator safety-DB reset:** `jarvis-nti-state-admin`, invoked by root.
- **Writes nobody needs in NTI:** audit appends and durable `trip()` from `jarvis` processes. No NTI unit performs an audited action. This is lost capability (section 1.4), not a prevented required write. **Reviewer judgment point.**

### 3.4 Condition (4): restart and restore cannot replay work

- **Persistent inhibit.** `/etc/jarvis/BACKUP_IN_PROGRESS` (RUNBOOK:980-1000) is extended with drop-ins to every NTI unit, template and timer, and the helper refuses every transaction under the inhibit. Applying the inhibit requires these, under the lock:
  - mask the timer persistently;
  - cancel pending jobs;
  - stop the units and verify each job's completion result;
  - check that cgroups are empty;
  - run a host-wide UID inventory for `jarvis` and `jarvis-state` (the only reserved UIDs, since no O2 UIDs exist);
  - exclude writers (the state directory is writable only by an absent principal; root writers by procedure).
  All of this must hold before backup, update or restore touches `/srv/jarvis/state`, `/srv/jarvis/data` or `/srv/jarvis/state-backups`.
- **Epoch.** `jarvis-nti-boot-guard.service` (root, `DefaultDependencies=no`, ordered before every NTI unit) writes HALT on every boot. Epoch authorization lives in `/run/jarvis-nti/epoch` (tmpfs), so every boot, helper failure and restore starts **unauthorized and halted**. Authorization (`jarvis-nti-verify authorize-epoch`, at the root console) binds `boot_id`, the policy digests, fresh emptiness evidence and admission-store emptiness. It does not clear HALT, and clearing HALT does not authorize the epoch. Both reset orders are tested. A safety-DB `TRIPPED` reset is a third, independent operator action.
- **Restore without replay.** NTI has no admission-capable component, so no intent can be admitted during an NTI epoch. Each authorization appends `{boot_id, epoch, profile manifest digest, admission-store digest}` to a root-owned witness log. The log is copied off-host into an operator evidence store outside every rollback domain, and authorization completes only after that copy is acknowledged. After a restore, the epoch stays disarmed unless both hold:
  - (i) the off-host witness covers every epoch from the restored snapshot's creation to the present, and all of them are NTI;
  - (ii) the restored admission-bearing stores (`f108_attempts.sqlite3`, `f108_secrets`, the idempotency ledger, blast-radius state, pending claims, leases) are absent or show zero admissions.
  Under those two conditions no admitted intent can have been erased, so nothing can be replayed. A missing witness, any non-NTI epoch or any admission row keeps the epoch disarmed and **defers to the full C1 regime**.
- **Evidence (X4, a C1 subset):** pending jobs, an incomplete inhibit, a competing writer, policy drift, lost authorization acknowledgement, both reset orders, coherent state rollback, and powered-off whole-guest rollback with the witness off-guest.

### 3.5 Condition (5): existing holds

All existing holds remain:
- HALT asserted; daemon disabled and unstarted (G5); service recovery disabled;
- B4 deferred; Stage 15 blocked;
- P1 held behind its F-090/F-092 gates;
- the owner's Codex hold;
- F-093 and F-094 **PARKED**;
- the B1/C1 kit parked (r4 FAIL, `R-f093-b1c1-fixtures-1205-r4`);
- Director verification, bounded independent G1 and an explicit Council disposition under Q7 are required for any commissioned design. Aditya's explicit approval is also required, because NTI changes the production scope.

## 4. Traceability: v3 G1 failure reasons (PC3)

| v3 G1 reason (`wave2-2026-12-03/R-o2-v3-g1-1203-r1/RESULT.md`) | How NTI avoids it |
|---|---|
| D1. The release rule ends before the effect: a consumed permit can still be followed by exec | No permit exists. A static deny is applied before the point of no return (section 1.3). The commit boundary has an explicit in-transaction recheck, and no transaction is credited after a cutoff (section 3.1). |
| D2. Three operational preflight sites and attemptless HALT were unspecified | The sites are not installed and are kernel-denied. The obligation is carried forward explicitly, not claimed (section 3.2). |
| D3. Caller-only status loss left admission open; no terminal evidence for standalone probes | There is no admission authority and there are no probes. The helper's loss of status means bounded failure plus HALT (section 3.1). |
| D4. Disarmed handoff incomplete: who serves the sweep, who owns the lock | One root helper owns the lock across diagnose, snapshot, observe, publish and read-back. Each invocation is bound by PID 1, and no session or permit exists (section 3.2). |
| D5. No O2 maintenance inhibit; coherent rollback unresolved | The inhibit covers every NTI unit and UID. Restore rests on the off-host NTI witness plus empty admission stores, and otherwise falls back to the full C1 regime (section 3.4). |
| v3 made ScopeGuard depend on an executor-context receipt | ScopeGuard is unchanged and truthful by DAC (section 2.3). No receipt is consumed by preflight. |
| Same-UID coordinator and worker identity | No shared-UID peers exist. Emptiness is verified, and journald trusted fields are used. |
| `trip()` best-effort persistence | NTI does not rely on it. Root HALT reassertion and the boot guard are used instead. |
| SUSPECTED: effective units, teardown under rapid restart, policy drift, Phase 4 census | These become experiments X1 to X4. The Phase 4 entry point is not installed. |

## 5. Residual risks, unknowns, and what makes this FAIL (PC6)

**Experiments needed (not authorized here):**
- **X1:** kernel/AppArmor ordering and the exec-deny census. This includes confirming that systemd applies `AppArmorProfile=` before the `ExecStart` image runs, and that the units and libraries perform **zero** exec attempts in complain mode (for example, `ctypes.util.find_library` spawning `ldconfig`).
- **X2:** the commit cutoff.
- **X3:** the transaction sequence and exact outputs.
- **X4:** maintenance and restore.
- **X5:** SQLite read-only behavior: `mode=ro&immutable=1` on WAL DBs with `-wal` absent or present, `CREATE TABLE IF NOT EXISTS` avoidance, `flock` on an `O_RDONLY` lock.

**FAIL if any of the following holds:**
- any exec succeeds under the profile;
- any read path needs write access, or reads stale data when the WAL is non-empty, instead of failing closed;
- the Stage 6 output contains any extra detail;
- the heartbeat cannot be attributed uniquely;
- an unconfined `jarvis` context is found (cron, linger, sudo, polkit, the user manager);
- Council rules that the publisher, a protected-state writer that does not itself pass ScopeGuard, counts as an exemption;
- Council rules that relocating protected state, or the non-owner read path, counts as weakening a check;
- the off-host witness cannot be shown to survive whole-guest rollback.

**Residual risks:**
- Root, PID 1, the kernel, AppArmor policy loading and the operator are trusted.
- `jarvis` can read protected state. This is a confidentiality cost; integrity holds.
- A raw HALT can land after a commit. This is non-effectful but real.
- The heartbeat's wall-clock window is exposed to clock rollback after restore.
- `executable_identity_bound` (`bootstrap.py:114-120`) still requires two root-owned files with the execute bit set (`exec_verify.py:13-24`). With Codex absent, `JARVIS_CODEX_BIN` must bind a reviewed inert root-owned file, which the check then reports as bound. **Decision for Council (D-1):** (a) bind a pinned inert stub, disclosed in the profile manifest, or (b) install the real binary and rely on the exec deny. Either way the check text does not mention the profile; the manifest must.
- The B1/C1 kit failed, so X3 and X4 have no tested harness.

## 6. Implementation scope, for a future authorized package only (PC7)

**PROTECTED files** (each needs an explicitly ruled protected-file scope):
- `security/protected_state_registry.py`
- `core/bootstrap.py` (serialized with P1)
- `core/safety.py`
- `core/autonomy.py`
- `core/audit_log.py`
- `core/mission_runner.py` (path consumer only)

**Governed, unprotected files:**
- `core/reconciliation_sweep.py`
- `infrastructure/persistent_guards.py`
- `core/route_entrypoint.py` and `core/f108_supervision.py` (path consumers)
- new `core/state_publish.py`
- new `01-CORE-ENGINE/deploy/nti/`: AppArmor profile, unit files and drop-ins, `jarvis-nti-verify`, boot guard, state-admin, provisioning, manifest
- tests: read-only paths, split sweep, attribution, registry relocation

**Runbook changes:** Stages 2, 5, 6 (unit in place of `sudo`), 9 (no `jarvis.service` in NTI), 9b, 12 and 15.

**Excluded:** the F-092 drain; O2/F-108 execution; P1 contents; frozen gate logic beyond the read path.

## 7. NOT authorized by this paper

This paper authorizes none of the following:
- implementation or any code, test, unit or runbook edit;
- protected-file edits;
- privileged installation or AppArmor policy loading;
- VM, kit or host experiments (X1 to X5);
- deployment;
- removing HALT, starting the daemon or enabling recovery;
- running Stage 15;
- unparking B4;
- closing F-093 or F-094;
- any production-enforcement claim;
- a change to production scope without Aditya's explicit approval;
- reuse of B1/C1 authority.

Ruled by: none. This is a worker draft. Council disposition is pending; Aditya may overrule; the second-person check is pending (Javed).
