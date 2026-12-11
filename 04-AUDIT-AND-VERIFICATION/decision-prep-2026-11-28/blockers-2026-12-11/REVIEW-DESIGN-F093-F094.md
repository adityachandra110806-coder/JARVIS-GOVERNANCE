# REVIEW: DESIGN-F093-F094.md (account split R1 + typed state writer + B6 reader role + P1)

Reviewer: independent read-only Opus design reviewer, 2026-12-11. I did not write the design. This file is the only
output. No repo, git, VM, unit, kit or register change was made. No tests were run.
Authority checked: Owner Decision 47 (`OWNER-DECISIONS-2026-12-10.md:155-157`). FINDINGS F-093/F-094
(`02-DOCUMENTATION/04-reports-and-reviews/FINDINGS.md:276-277`). Council r1 + r2 addendum (`COUNCIL-f093-nti-design-1210-r1.md`,
`-r2-addendum.md`). NTI paper r2a (`W-f093-notoolimage-proposal-1206-r2a/RESULT.md`).

Code base: worktree `D:\jarvis-work\m1\nproc`, branch `m1/nproc-linux-fix`. **The worktree HEAD is `03e20b3`, not `5eeaab0`.**
`git diff --stat 5eeaab0 HEAD` touches only `jarvis_platform/tools/containment.py` and its test, so every line number the
design cites still holds. Paths below are relative to `01-CORE-ENGINE/` unless they start with root `deploy/`.

---

## VERDICT: PASS-WITH-FIXES

The architecture is right. Splitting into the `jarvis` and `jarvis-state` accounts, with a writer that cannot exec, is the only
route the evidence supports (Council S4 (a), X3-0/X3-1). ScopeGuard can truthfully report ENFORCED under the new layout
without loosening `scope_guard.py`. P1 is the Council-approved F-094 remedy. Every defect I found fails closed, and none
weakens a check.

However, the design as written would not work, and parts of it are factually wrong. Two protocol details guarantee permanent
fail-closed (findings 1 and 2). The "exhaustive" inventory misses production write paths (finding 3). Its protocol and modes
contradict the parallel B6 enrollment design (finding 4 and the Conflicts section). **All BLOCKING fixes need a design r2 and a
short delta review before any build starts.**

BLOCKING: 1, 2, 3, 4.

---

## Spot-check of factual claims (item 1)

I checked 38 claims against the code. These are correct, so I do not repeat them in the findings:
- `scope_guard.py:297-347` Layer 1: `:305-306` cannot verify, `:308-309` writable target, `:310-313` parent check skipped for
  resolved safety paths, `:314-332` ancestor walk, `:315-317` alias.
- `scope_guard.py:67-103` FORBIDDEN_RELATIVE and `:132-135`.
- `bootstrap.py:221-224` default safety name always added; `:249-253` forbidden_absolute; `:229-267` store blocker and latch;
  `:283-394` preflight; `:308-309` workspace/data writable; `:355-378` blockers.
- `safety_binding.py:390-392` store exactly `0o1770`; `:441-455` require_daemon; `:462` witness 0640; `:476` DB 0660;
  `:480-481` sidecars 0660; `:350-369` publish with temp file.
- `safety.py:144-235` read path (immutable only without sidecars); `:238-276` trip DB; `:295-316` trip witness;
  `:423-443` trip; `:463-476` binding_report; `:478-487` enforcement_report with require_daemon at `:483`.
- `audit_log.py:176` WAL; `:355` lock opened `"a+b"`, and `verify_chain` takes that lock (`:569-573`); `:458-493` record_*.
- `autonomy.py:80`, `:102-131` (a raise without operator is refused).
- `idempotency.py:225-493`.
- `protected_state_registry.py:157-191`, `:192-204`, `:231-240`, `:243-251`.
- `reconciliation_sweep.py:96-101`, `:129-131`, `:142`, `:166-170`, `:182-194`; `persistent_guards.py:499`.
- `mission_runner.py:136-137`, `:1659`, `:1825-1833`; `route_entrypoint.py:367`, `:400`, `:479-481`.
- `jarvis_platform/__main__.py:122`, `:130-148`, `:138`; `api/server.py:498`; `daemon.py:67-70`, `:86-89`, `:101-119`.
- `exec_verify.py:49-52`; root `deploy/systemd/README.md:67-70`.
- RUNBOOK `:178`, `:182`, `:200`, `:463-467`, `:540-548`, `:691-693`, `:726-731`, `:1100`, `:1108-1110`.

Wrong or misleading claims:

| # | Design claim | Actual |
|---|---|---|
| W1 | Code pin "HEAD `5eeaab0`" (line 11) | Worktree HEAD is `03e20b3` (one later commit, containment files only). Harmless, but the builder's §5.1 item 1 diff base must be named explicitly. |
| W2 | root `deploy/systemd/jarvis-platform.service:38` is `RestartPreventExitStatus=2 3` (§0.3) | The line reads `RestartPreventExitStatus=2 3 64 78`. |
| W3 | §0 is "exhaustive"; §0.4 lists the raw accesses as `server.py:498` plus the sim, and `audit.conn` x3 | `audit.conn` appears 5 times: also `jarvis_platform/report/morning.py:172` (Night Shift morning report) and `capabilities/memory_documents_integration_harness.py:137`. Missing calls: `audit.close` x8 and `audit.reconstruct` (`core/f108_launcher.py:108`). Missing direct constructors of protected stores: `core/route_entrypoint.py:527` (`IdempotencyLedger(ledger_path(rt))` on the production `/route` path), `core/mission_runner.py:698` (default ledger), `jarvis_platform/daemon/intake.py:254` (`AuditLog(...)` writing audit rows at `intake.py:158`), `morning.py:191-208` (`ReadOnlyAuditLog` opened by path), `core/f108_launcher.py:96,104`. Missing `KillSwitch()` constructions that run as `jarvis`: `intake.py:240`, `jarvis_platform/tools/computer.py:274`. See finding 3. |
| W4 | §2.2.4: protocol-2 store `root:store_gid 01771` ("others traverse-only") lets the reader keep reading its own sources | False. `pin_directory` opens every component with `O_RDONLY|O_DIRECTORY` (`safety_binding.py:378-379,397`), and `Directory.verify()` does the same (`:262`). Linux `open(2)` of a directory for reading needs read permission, so `--x` gives EACCES. See finding 1. |
| W5 | §2.2.2: "the client accepts only a server whose uid is `jarvis-state`" with a socket-activated `.socket` unit | Under socket activation, PID 1 (root) calls `listen()`. A connecting client's `SO_PEERCRED` returns the listener's credentials from `listen()` time, which here are uid 0 / pid 1, never `jarvis-state`. See finding 2. |
| W6 | §2.2.2 verb set "monotone or append-only; NO verb ... rewrites" | `LEDGER_BEGIN` maps to `begin()`, whose UPSERT resets an existing row to IN_FLIGHT and clears `finished_at` and `result_hash` (`idempotency.py:286-289`). The `claim()` side-effect-free path does the same (`:449-457`). `max_attempts` and `lease_seconds` are caller-chosen (`:349-350`, used at `:440`). These are today's API semantics (no worse than today), but they are not monotone. See finding 7. |
| W7 | §2.3: "No bypassing preflight ... writer refuses `SWEEP_PASS` while halted" | The writer checks only its own KillSwitch. Any `jarvis` process can send `SWEEP_PASS` without running preflight. Today the sweep is preflight-gated in code (`reconciliation_sweep.py:129-131`). Also, the writer's KillSwitch latches for the life of the process on the first halt it sees (`safety.py:402-403`, `:407-411`; `_LATCH_REASON` is module-global). A long-running writer that once saw HALT therefore refuses `SWEEP_PASS` until it restarts, so V9 cannot pass as written. See finding 5. |
| W8 | §2.2.4: a transient `-wal/-shm` "makes the reader fail closed (`-shm` not writable by the reader)" | This is stated as fact but is unverified. Council r1 Q3 (X5-3) saw `mode=ro` fail on a WAL DB without a writable `-shm`. SQLite 3.22+ also has a read-only-shm path when `-shm` already exists. Either outcome is safe (a successful read returns true state), but T17's "always FAIL_CLOSED" assertion may be wrong or flaky. |
| W9 | §2.3: "every write the deployed Night Shift path needs ... is performed by the writer" | False as written. Intake audit rows (`intake.py:158,254`) and the `/route` ledger (`route_entrypoint.py:527`) open the stores directly and would get EACCES under `0710`/`0600`. See finding 3. |

---

## Findings

### 1. BLOCKING: the protocol-2 store mode 01771 makes the reader's own `pin_directory` fail with EACCES

**Evidence.** `pin_directory` opens every path component with `os.open(part, O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC, dir_fd=fd)`
(`safety_binding.py:378,397`), and `Directory.verify()` reopens the store path the same way (`:262`). The kernel's `may_open` path
requires MAY_READ for an `O_RDONLY` directory open. With `01771` and `jarvis` not in `store_gid`, `jarvis` has only `x`, so
`status()`, `binding_report()` and `enforcement_report()` in the reader all hit `with current.store()` and fail. The result is
a permanent `FAIL_CLOSED` ("safety DB unavailable"), `safety binding verified: False`, and no GO-READY. The design's own V5
would expose this, but only after the build.

**Fix.** The protocol-2 store must be `root:store_gid 01775` (others `r-x`, no write). ScopeGuard still sees no writable
parent (`os.access(store, W_OK)` is false for `jarvis`). The disclosed confidentiality cost grows slightly, because local users
can list two file names, so add that to R-4/O-1. Change `pin_directory`'s store branch (`:390-392`) to accept exactly `0o1770`
for protocol 1 and exactly `0o1775` for protocol 2. The runbook Stage 2/5b listings become `1775`. Make T16 assert that a
reader with no store-group membership can open the pinned store, and run it on the VM (see finding 12).

### 2. BLOCKING: client-side `SO_PEERCRED` cannot work with a socket-activated listener

**Evidence.** §2.2.2 says the client accepts only a server whose uid is `jarvis-state` and the socket comes from
`jarvis-state-writer.socket`. On Linux the connecting socket's peer credentials are copied from the listening socket, and those
were recorded when `listen()` was called (by systemd as uid 0, pid 1). Every client check would refuse, giving the blocker
"state writer unavailable" forever. T7 on Linux and V5 would both fail.

**Fix.** Choose one option and write it into r2:
- **(a) Recommended.** The client accepts peer uid 0 or uid `jarvis-state`. This is safe because only root can create a
  listener at `/run/jarvis-state/state.sock` (the directory is `root:root 0755`), and the socket file's owner can also be
  checked: `jarvis-state:jarvis 0660`, via `fstatat` with no-follow on a pinned `/run/jarvis-state` descriptor.
- **(b)** Drop socket activation. The writer binds and listens itself (`RuntimeDirectory=jarvis-state`, mode 0750
  `jarvis-state:jarvis`), and then the client check for uid `jarvis-state` is meaningful.

Either way, the server-side check (per-connection `SO_PEERCRED` on the accepted fd) is correct as designed. T7 must run against
a real `.socket` unit on the VM, not only with injected credentials.

### 3. BLOCKING: the inventory misses production state paths, so R1 mode silently breaks `/route`, intake and the morning report

**Evidence.** See W3/W9:
- `core/route_entrypoint.py:527` constructs `IdempotencyLedger(ledger_path(rt))` on the production `/route` path.
- `core/mission_runner.py:698` constructs a default ledger.
- `jarvis_platform/daemon/intake.py:254` constructs `AuditLog(...)`, which writes rows at `:158`.
- `jarvis_platform/report/morning.py:172,191-208` opens the audit DB by path (Night Shift morning report; OWNER-CHECKLIST needs it).
- `intake.py:240` and `jarvis_platform/tools/computer.py:274` construct `KillSwitch()` as `jarvis`, so they also need reader role.
- `audit.close()` is called 8 times and `audit.reconstruct()` once (the latter in F-108, which is deferred).

With `/srv/jarvis/state` at `0710` and files at `0600`, every direct open gets EACCES. This fails closed, but it means the
"do not prevent required DB writes" row in §2.3 is not met by the design as written. The §5.1 item 5 grep would surface these,
but only after the build.

**Fix.** Add each site to §0.4 and to B1b:
- Route the ledger through a single `rt.ledger_factory()`, used by `route_entrypoint.py:527`, `mission_runner.py:698`,
  `__main__.py:138` and the sim harness.
- Give intake and the morning report client objects (`AUDIT_RECORD`; `AUDIT_READ_BY_CORRELATION{ids<=N}` and `AUDIT_VERIFY` for
  the report).
- Clients implement `close()`.
- Every `KillSwitch()` built in a `jarvis` process uses reader role.
- In R1 mode, any direct `sqlite3`/`AuditLog(`/`IdempotencyLedger(`/`AutonomyDial(` open of a path under `JARVIS_STATE` from
  client code is a typed refusal with a stable reason. Do not rely on EACCES alone.

Add tests T26 (route non-recovery step in R1 uses the writer ledger), T27 (intake audit row via the writer) and T28 (morning
report chain and rows via the writer). Add a hermetic grep test listing every allowed constructor site.

### 4. BLOCKING: protocol 2 is underspecified and contradicts the B6 enrollment design

**Evidence.**
- `load_binding` accepts only `protocol_version == 1` and an exact `MANIFEST_FIELDS` set (`safety_binding.py:24-25,508-516`).
- `parse_witness` requires witness protocol 1 (`:468`), and `_snapshot` requires enrollment-row protocol 1 (`safety.py:135`).
- The B6 helper hard-codes protocol-1 modes (`deploy/cp0708/jarvis-safety-maintenance:91` inventory 0640/0660, `:242` witness
  0640, `manifest_bytes :48-53`).
- DESIGN-B6-ENROLLMENT pins that helper byte-for-byte (its T20, B2) and requires no `core/` change (its B1).

The F-093 design does not say whether the witness and DB-row protocol stay 1 or move to 2. It does not say which artifact owns
the per-protocol mode table, or how the enroll command learns `reader_uid`.

**Fix.** Before either builder starts, r2 must fix one shared protocol-2 table and the build order. Proposed text is in the
Conflicts section below:
- Manifest protocol 2 adds `reader_uid` in a fixed field order.
- Witness and DB enrollment rows stay protocol 1, because their format does not change.
- Modes per protocol live once in `core/safety_binding.py`, and the helper and enroll command import them.
- Exactly one real-host enrollment ever happens, at protocol 2.

Also correct §2.2.4's K-2 fallback. K-2 keeps the B6 layout, but it still needs protected changes, because the `jarvis`
process's `binding_report()`/`enforcement_report()` call `require_daemon()` (`safety.py:466,483`), which a non-daemon uid fails.
"B6 layout untouched" is true; "no kernel change" is not.

### 5. SHOULD-FIX: `SWEEP_PASS` gating is weaker than claimed, and the writer's latch blocks the heartbeat proof

**Evidence.** See W7. Today's sweep code refuses without preflight GO (`reconciliation_sweep.py:129-131`). In R1, the writer
admits `SWEEP_PASS` from any `jarvis` peer and checks only its own KillSwitch. The heartbeat's documented meaning is "the sweep
is completing full passes on schedule" (`persistent_guards.py:500-510`). That meaning no longer holds once any `jarvis` process
can refresh it. This is not a regression of the real boundary, because today `jarvis` owns the claim DB and can write the
heartbeat directly. But the §2.3 claim overstates it.

The `_LATCH_REASON` global makes a writer that has ever seen HALT refuse every later `SWEEP_PASS` until it restarts. HALT is
present through every proof, so V9 fails unless the writer restarts after HALT release.

**Fix.**
1. Reword §2.3: "preflight remains caller-side; the writer additionally enforces HALT and fails closed".
2. Inside `SWEEP_PASS`, the writer independently requires: its own KillSwitch not halted, `AuditLog.verify_chain()` intact,
   and autonomy readable. These are checks, so adding them only strengthens.
3. Rate-limit `SWEEP_PASS` to at most one per `SWEEP_INTERVAL_SECONDS/2`, by server clock.
4. Do the halt check in a short-lived forked child, or document that Stage 15 arming restarts `jarvis-state-writer.service`
   and re-verifies. Add T12b: HALT seen, then removed, gives `SWEEP_PASS` refused until restart (the documented fail-closed
   behaviour). Also amend V9.

### 6. SHOULD-FIX: writer DoS, framing, reply loss and audit attribution are unspecified

**Evidence.** §2.2.2 gives size caps only. Unspecified:
- **Connections.** No concurrency limit, per-connection timeout or idle limit. The NTI paper's own E5 required
  `MaxConnections=` (r2a closing table).
- **Oversize frames.** `SOCK_SEQPACKET` truncates an oversize message silently unless `MSG_TRUNC` is checked.
- **Lost replies.** The client's behaviour when a reply is lost (writer killed mid-request) is undefined. The audit path is
  checkpoint-before-commit (`audit_log.py:386-454`), so an orphaned checkpoint is possible and later skipped.
- **Attribution.** `actor` is caller-supplied (`audit_log.py:458-493`; e.g. `record_approval(actor="operator")`), so a `jarvis`
  peer can write rows that read as operator approvals. That was also true before, but R-3's "audit rows from jarvis remain
  jarvis's claims" is not represented anywhere in the row.
- **TRIP ordering.** A single serial loop lets one held `jarvis` connection delay a TRIP. That includes rootless-docker
  containers that share the uid (R-3).

**Fix.**
- Use `recvmsg` with a buffer of cap+1 and refuse on `MSG_TRUNC`.
- Set `MaxConnections=`, a per-connection deadline (e.g. 5 s), and a per-peer rate cap. Persist a rejection counter in the
  journal.
- Give TRIP a dedicated priority path: a separate listener or a pre-emptive check before each request.
- Specify that a lost reply raises in the client (`StateWriterUncertain`). No automatic retry for `AUDIT_RECORD`,
  `LEDGER_BEGIN` or `LEDGER_CLAIM`. MissionRunner treats an uncertain INTENT as a refusal to dispatch.
- The writer refuses `phase=APPROVAL` with an operator-class actor from a `jarvis` peer, or prefixes the actor with
  `peer:jarvis/`. Decide which, and test it.
- After a forwarded TRIP, the reader confirms by reading DB and witness itself (`status()` must show `database`/`witness`
  sources), instead of trusting the returned `TripResult`.

### 7. SHOULD-FIX: the ledger verbs are not monotone, so correct the claim and constrain the parameters

**Evidence.** See W6.

**Fix.** In §2.2 and T8, state that LEDGER verbs carry exactly today's semantics, including re-begin and side-effect-free
reclaim. The writer fixes `max_attempts` and `lease_seconds` to the code defaults (`idempotency.py:349-350`) and refuses
caller-supplied values that differ from the values MissionRunner uses today. Name `begin` on a COMPLETED row as a disclosed
non-monotone operation, or refuse it in R1 mode if no caller needs it. Check the MissionRunner call sites and record the
result.

### 8. SHOULD-FIX: RQ-1 (relocating S6) is a relocation, not an exemption, only with a presence check

**Both sides.**
- **Against.** `bootstrap.py:221-224` deliberately registers `<data>/jarvis_safety.db` (+witness and sidecars) on every host.
  After relocation, `jarvis` can create that file unseen. DESIGN-B6-ENROLLMENT treats its presence as legacy/prior-install
  evidence (prepare step 6, commit step 6), so a planted file becomes a denial of service on enrollment and could poison a
  future M1 classification.
- **For.** On a B6 host nothing opens that name as live state. KillSwitch uses only the manifest, and a differing
  `JARVIS_SAFETY_DB` override latches (`safety.py:339-345`; the same holds for `intake.py:236-242` and `computer.py:274`). Every
  other `<data>/X` default moves to `<state>/X` in the same way, and R1 is fresh-host only.

**Conclusion.** Acceptable as relocation only if r2 adds a strengthening check: in R1 mode, preflight adds a blocker if any of
`<data>/jarvis_safety.db{,.witness,-wal,-shm,-journal}` exists (lstat, any type). The B6 enroll command must refuse on both the
`<data>` and `<state>` default names. The owner rules RQ-1 with this condition recorded.

**Role-scoped preflight (P1).** This is not an exemption. It changes one resource requirement for one literal-bound caller
(`reconciliation_sweep.py:129`). It is Council-approved (O2-P1-G1 (a)), every protected target and check stays, and an unknown
role fails closed. RQ-2 (releasing P1's hold behind F-090/F-092) must be an explicit owner ruling before B1a is built, not
assumed.

### 9. SHOULD-FIX: the typed writer goes beyond "following the NTI design", so get an explicit ruling

**Evidence.** Decision 47 authorizes the remedy "following the NTI design (Council r1 + r2 addendum, NTI runs 1-3)". NTI R1 is
an account split with a **non-owner read path** and a **journal-mode switch** (r2a §2.4-2.5; Council r1 Q3 = 3A, rec 6;
rec 12 scope). It has no request/response writer with audit, ledger and sweep verbs, and it put the safety DB under
`/srv/jarvis/state`. The design justifies the change well (§2.1: Night Shift must exec tools). But it never addresses r1
rec 6 / Q3 at all, and the writer is new protected code in the trust path.

**Fix.** Add a short section in r2 headed "deviations from NTI". List each one: the typed writer instead of NTI §2.4/§2.5
non-owner reads; the safety store kept at `/srv/jarvis/safety`; `SWEEP_PASS` instead of the observe/publish split; R2/R3
deferred. Explain why Q3/3A is unnecessary: no non-owner reads of state stores in R1 except the B6 safety DB, which stays WAL
with the immutable read at rest. Then ask the owner for a one-line ruling that this is within Decision 47 (Council-style
ruling optional).

### 10. SHOULD-FIX: Stage 12 backups and the operator procedures need owner/mode specifications

**Evidence.** §6 Stage 12 adds `/srv/jarvis/state` and the safety store to backups. Today backups go to `/srv/jarvis/backups`
(`jarvis:jarvis 0750`, RUNBOOK:178), which stays in the daemon's `ReadWritePaths` (root `deploy/systemd/jarvis-platform.service:50`).
A `jarvis`-writable copy of protected state that is later restored would let `jarvis` rewrite history by the backup route.

**Fix.** State and safety backups go to a root-owned destination (`root:root 0700`, outside every `jarvis` `ReadWritePaths`).
Restore verifies hashes recorded off-host and re-runs Stage 6. Operator raise/reset via `runuser -u jarvis-state` from root:
add one hermetic test and one VM step (raise from OBSERVE to PROPOSE as the operator, then confirm `jarvis` cannot raise).

### 11. SHOULD-FIX: WSL2 and AppArmor wording on the arming criteria

**Evidence.** The §7.6 caveats are correctly labelled UNVERIFIED. systemd ignores `AppArmorProfile=` when AppArmor is not
enabled, so the label must be read from outside, as designed. But on a host without AppArmor, the Stage 15 criterion "no
tripwire alert since the last HALT review" is vacuously true. `jarvis-verify-stopped`'s label scan reads `unconfined` or fails
on every process.

**Fix.** On a host where the AppArmor probe is ABSENT:
- Stage 15 prints "tripwire: NOT APPLICABLE (AppArmor absent)", not PASS.
- The verifier relies on the cgroup and uid checks.
- An unreadable `/proc/*/attr/current` counts as unverifiable, not as clean.

Also list the `/proc` rules the profile needs: `/proc/self/{status,mountinfo,fd/}` (B6 `require_daemon`, `mount_id`,
`_sqlite_descriptor_identities`). Use `/usr/bin/python3 -I` in the writer's ExecStart instead of the `/srv/jarvis/venv`
interpreter (RUNBOOK:406), so `NoExecPaths=/srv` cannot interact with the venv symlink. The writer imports only the stdlib.

### 12. SHOULD-FIX: test and proof gaps (item 7)

The 25 tests and V0-V13 do not prove everything §5 asks for. Missing:
- **Real-Linux tests where the hermetic design cannot reach.** T16/T17 need files owned by another uid, so they need root.
  They cannot run as hermetic non-root Linux tests, and the B6 emulation ignores owner and mode (`tests/_cp0708_service_worker.py:37-40`).
  Mark them VM-only and list them in V5.
- **Proofs for findings 1, 2 and 5:** reader pin of the real store (V5), client peer check against a real `.socket` (V4/V5),
  and the writer latch after HALT release (V9).
- **The real units.** Add V5b: `jarvis-platform.service` under its real unit with HALT gives exit 3, and the same ExecStart via
  `systemd-run` with identical confinement builds `Runtime` in R1 mode and refuses with exactly the HALT blocker. Also add the
  Night Shift intake and morning report in R1 mode (T27/T28 plus one VM step).
- **Adversarial writer tests:** MSG_TRUNC/oversize, 200 concurrent idle connections followed by a TRIP (TRIP still lands within
  N s), writer SIGKILL mid-`AUDIT_RECORD` (client raises, next append succeeds, `verify_chain` intact), and actor forgery
  (finding 6).
- **Layout tripwire:** a test for the R1 `<data>/jarvis_safety.db*` presence blocker (finding 8).
- **Mode literals.** T15 uses 0510/0400, which differ from the design's 0710/0600. That is acceptable as a non-root proxy, but
  V1/V5 must use the real modes and owners.
- **Builder PASS criteria.** §5.1 item 4 (legacy CLI output byte-identical) is right. Add "R1 output: `[ok] scope_guard_os_enforced = True`
  appears only when every protected path is non-writable for the running uid (V6(a) negative control)". V6(a) already covers
  this, so restate it as a PASS criterion.

### 13. NIT

- §0.3: change `RestartPreventExitStatus=2 3` to `2 3 64 78` (W2).
- §2.2.2: socket `jarvis-state:jarvis 0660` makes the `nobody` refusal (V6(e)) a DAC result, not a peer check. Say so, and
  also test a peer that is in group `jarvis` but is not uid `jarvis`, if one can exist.
- §2.2.6: the `connect()` reasoning on a read-only mount is right (EROFS applies only to regular files, dirs and symlinks).
  Keep V8.
- §3: also list `jarvis_platform/daemon/intake.py`, `jarvis_platform/report/morning.py` and `jarvis_platform/tools/computer.py`
  as modified.
- §7.2 R-3: rootless-docker containers that share the `jarvis` uid can reach the socket only if it is bind-mounted or the host
  `/run` is visible. State that the sandbox never mounts `/run/jarvis-state`, and test it.
- Root `deploy/nightshift/jarvis-nightshift.service:19` runs as `User=root`. The writer refuses uid 0 peers, so the Night Shift
  script must reach the writer only through its `runuser` `jarvis` children. Say so.

---

## Item-by-item answers

**2. Constraints.**
- **No weakening of checks:** met. `scope_guard.py` changes only by FORBIDDEN_RELATIVE additions. P1 is the only conditional,
  and it is Council-approved. Finding 5 adds checks.
- **No exemption of protected state:** met, conditionally on finding 8 for S6. Every RuntimeArtifact, checkpoint and safety
  path stays registered.
- **No preventing required DB writes:** NOT met as written (finding 3). Recovery and F-108 are deferred with explicit refusals,
  which is acceptable because both are off the product path. Their re-enablement must be gated on the writer verbs.
- **No removing HALT:** met. V9 needs a separate owner OK on a clone, as with the B6 design's step 7.
- **No widening of workspace access:** met. The sweep unit is unchanged, and the daemon narrows.
- **No bypassing preflight:** met in substance, overstated in wording (finding 5).

**Is anything an exemption in disguise?**
- S6 relocation: acceptable only with the presence blocker (finding 8).
- Role-scoped preflight: no.
- Narrowing `/srv/jarvis/safety` out of the daemon's `ReadWritePaths`: no; it is a narrowing (O-6).

**3. State writer.**
- Arm, raise, clear HALT, or delete history: no verb can. AutonomyDial refuses a raise (`autonomy.py:116-121`). The writer
  cannot reach `/etc/jarvis` (root, and not in its `ReadWritePaths`). AuditLog has no update or delete (`:495-496`).
- Rewrite: the ledger verbs can reset rows (findings 6 and 7).
- Exhaust or poison: possible through connection holding, row flooding (the disk is shared with `/`, but `jarvis` can already
  fill `/` through `data`) and forged actor fields (finding 6).
- Socket auth: the server-side `SO_PEERCRED` design is right; the client side is broken under socket activation (finding 2).
- Request size: specified, but needs `MSG_TRUNC` handling.
- Replay: only within `jarvis`'s own authority; `LEDGER_BEGIN` replay increments the attempt count.
- Crash and partial writes: AuditLog's checkpoint-before-commit design covers the store side; the client side is unspecified
  (finding 6).
- Ordering against the hash chain and watermark: preserved. There is a single writer process, and the cross-process
  checkpoint lock covers the operator admin CLI (`audit_log.py:394`).

**4. Account split.**
- **State tree.** `/srv/jarvis/state` is `jarvis-state:jarvis-stateread 0710` with files `0600`. `jarvis` can `stat` targets
  and parents (x on the directory), `os.access(W_OK)` is false, and no parent is writable. ScopeGuard `:300-313` passes.
- **Safety paths.** The ancestors are `/srv/jarvis/safety` (protocol 2, see finding 1), `/srv/jarvis`, `/srv`, `/` and
  `/etc/jarvis`, all root-owned and not writable by `jarvis`. Relocated S6 sits under state.
- **App tree.** FORBIDDEN_RELATIVE targets sit under the root-owned app tree. The workspace nested under app is not the parent
  of any target.
- **Conclusion.** The parent-writability check passes for real without loosening `scope_guard.py`, provided RQ-1 (with
  finding 8) is adopted and the store mode is 01775. X3-1 shows this at `aec1c87` for the data-side paths only. V5 must prove
  it for S2-S6 (R-5 is correctly disclosed).
- **One gap: who writes the files.** The design never says, but files created by the writer get `UMask=0077`. SQLite sidecars
  of the protocol-2 safety DB copy the main DB mode (SQLite `fchmod`s new journal files to the DB file's mode), which
  supports RQ-4. Still record it in V5.

**5. F-094 / P1.**
- The sweep keeps `ProtectSystem=strict` and `ReadWritePaths=/srv/jarvis/data`, and its unit diff is ordering lines only.
  Preflight in the sweep role observes the workspace without requiring it. `connect()` to the socket is not blocked by the
  read-only mount.
- The heartbeat is produced by the writer, under the writer's own confinement (`/srv/jarvis/state`, a different principal).
  The sweep's write set is not widened.
- With HALT present, no heartbeat is ever produced (`ExecStartPre` exit 3), so the heartbeat claim depends on V9 plus the
  latch fix (finding 5). V7 is a correct F-094 proof under HALT.

**6. AppArmor and WSL2.**
- The design correctly rests F-093 on DAC only and treats AppArmor, S-A and the tripwire as defense in depth.
- Nothing is claimed as enforced on WSL2 except DAC "against the `jarvis` uid inside the distro" (§5.2 item 7). That is
  correct; keep it.
- Over-claim risks are the vacuous Stage 15 tripwire criterion and the label scan (finding 11), plus kernel-specific evidence
  (R-6, disclosed).

**7. Minimal and complete.** B1a-B1d is the right order and size, except that B1c must be agreed with B6 first (finding 4).
B1b's file list is incomplete (finding 3). Tests and proofs are missing as listed in finding 12.

---

## Conflicts with DESIGN-B6-ENROLLMENT

| # | Topic | DESIGN-B6-ENROLLMENT | DESIGN-F093-F094 |
|---|---|---|---|
| C1 | Manifest protocol | Protocol 1 only. The reviewed helper's `manifest_bytes` (`jarvis-safety-maintenance:48-53`) is pinned byte-identical (its T20, B2). No `core/` change (its B1). | Protocol 2 with `reader_uid` (§2.2.4). Protocol 1 still accepted in legacy mode. R1 mode requires protocol 2. |
| C2 | uids/gids | `--daemon-user jarvis`; `store_gid` = jarvis primary group; children drop to jarvis (its §2.6). | `daemon_uid` = `jarvis-state`, `store_gid` = `jarvis-state` group, `reader_uid` = `jarvis`; no enroll flag for the reader. |
| C3 | Modes | Store `root:gid 1770`, DB `root:gid 0660`, witness `uid:gid 0640`, sidecars `uid:gid 0660` (its §0.2; helper `:91`, `:242`). | Store `01771` (must be `01775`, finding 1), DB `0664`, witness `0644`, sidecars `0664`. |
| C4 | Paths | Store `/srv/jarvis/safety`. Refuses if the legacy `/srv/jarvis/data/jarvis_safety.db*` exists. | Same store path. RQ-1 moves the default-name safety path to `/srv/jarvis/state/jarvis_safety.db`. Introduces `/srv/jarvis/state`. |
| C5 | Who writes the safety store | During enrollment: root plus forked children as `daemon_uid`. At runtime: the daemon (`jarvis`) trips directly. B0 inventory refuses if any `daemon_uid` process exists and names only `jarvis-platform`, legacy `jarvis`, and the sweep units. | At runtime only the writer (`jarvis-state`) writes. The writer is socket-activated, so any `jarvis` connect can start a `daemon_uid` process during enrollment. |
| C6 | Runbook Stage 5b and Stage 2 | Rewrites Stage 5b :540-709. Step 5 listing stays `root:jarvis 1770 / 660 / 640` (:691-693). Stage 2 :182/:200 unchanged. Stage 6 keeps the F-093 STOP. | Rewrites the same :540-711 with `jarvis-state` and 1771/664/644. Changes Stage 2 :182/:200. Adds Stage 5c. Replaces the Stage 6 F-093 box after verification. |
| C7 | Protected code | None modified (its §3.1). T19 pins private `safety.py` signatures. | B1c modifies `safety_binding.py` (protocol 2, store mode check `:391`, `require_reader`) and `safety.py` (reader role, trip forwarding), which could break B6's T19 pins. |
| C8 | VM expectations | Step 14 allowlists the `scope guard is advisory` blocker. Steps 16-17 run `status()` and `trip()` "as jarvis". | V5 requires ScopeGuard ENFORCED. Under protocol 2, `jarvis` is the reader: status works only with reader role, and `trip()` forwards to the writer. |
| C9 | `verify` subcommand | Forks a `daemon_uid` reader. | Also needs a `reader_uid` check (the gate process is the reader). |

### Proposed reconciliation (needs owner ruling O-1 and agreement by both builders before either builds)

1. **One protocol from day one.** The protocol is 2 on every real or WSL2 host. Protocol 1 stays only for legacy, test and
   Windows layouts. This avoids the second ceremony that §7.1 warns about. If the owner rejects protocol 2, use K-2, and note
   that K-2 still needs protected changes to `binding_report`/`enforcement_report` in the `jarvis` process (finding 4).
2. **A single source of truth.** `core/safety_binding.py` gets `LAYOUT = {1: {...}, 2: {...}}`: field order, store/DB/witness/
   sidecar `(owner-role, mode)` per protocol, `0o1775` for the protocol-2 store, and `reader_uid` in protocol 2 only. Witness
   and DB-row `protocol_version` stay 1. The B6 helper reads modes from `LAYOUT` instead of literals (`:91`, `:242`) and gets a
   `manifest_bytes(db, uid, gid, *, protocol, reader_uid=None)`. That is a reviewed helper change, so the B6 design's T20 hash
   pin is re-recorded after review instead of kept.
3. **Build order.**
   - (i) F-093 B1c as a small protected PR: `LAYOUT`, protocol-2 parse, `require_reader`, reader-role reports, store-mode check.
     Include the tests for findings 1 and 4.
   - (ii) The B6 enroll command on top of it, with `--daemon-user jarvis-state --reader-user jarvis --protocol 2`. B6 B1 is
     amended: "no `core/` change beyond (i)".
   - (iii) F-093 B1a/B1b/B1d.
   - B6 T19 is updated in (i) if any pinned private signature moves.
4. **Enrollment and the writer.**
   - Add `jarvis-state-writer.socket` and `jarvis-state-writer.service` to B6's B0 unit list (both must be inactive, and
     masked or disabled).
   - The B0 uid scan covers `daemon_uid` (`jarvis-state`) and `reader_uid` (`jarvis`).
   - The `jarvis-state` private group must have no supplementary members. That is compatible with `jarvis-stateread`, which is
     a separate group.
   - Enrollment children drop to `jarvis-state`.
   - The B6 legacy-absence checks also cover `/srv/jarvis/state/jarvis_safety.db*` (finding 8).
5. **One Stage 5b text.** It uses the B6 command (prepare, commit, verify) with the protocol-2 arguments. The Step 5 listing is
   `store root:jarvis-state 1775; db root:jarvis-state 664 1; witness jarvis-state:jarvis-state 644 1; -wal/-shm jarvis-state:jarvis-state 664 1`.
   The subversion block keeps `sudo -u jarvis` (now the non-owner) and adds a `sudo -u jarvis-state` check that the manifest,
   HALT and RESTART_BLOCK cannot be written. Stage 2 :182/:200 become `root:jarvis-state 1775`. The Stage 6 F-093 box stays
   until F-093 is merged and verified (both designs agree).
6. **The VM proofs share one clone recipe.** Provision R1 accounts, enroll at protocol 2 with the B6 command (B6 steps 4-15),
   then run F-093 V4-V8. Run B6 step 17 (trip) and F-093 V10 last, as one trip done through the client. B6 steps 16-17 run as
   `jarvis` in reader role, and the trip goes via the writer.

---

## BLOCKING list

1. Protocol-2 store mode 01771 breaks the reader's `O_RDONLY|O_DIRECTORY` pin (`safety_binding.py:262,378-379,397`); use 01775.
2. Client-side `SO_PEERCRED` under socket activation returns PID 1 / uid 0; accept uid 0 with a pinned socket-owner check, or
   drop socket activation.
3. The inventory misses production state paths (`route_entrypoint.py:527`, `mission_runner.py:698`, `intake.py:240,254`,
   `morning.py:172,191-208`, `computer.py:274`, `audit.close`); R1 as designed breaks `/route`, intake and the morning report.
4. Protocol 2 is underspecified and contradicts DESIGN-B6-ENROLLMENT (protocol, uids, modes, helper pin, no-`core/` rule);
   agree the shared `LAYOUT` and build order first.

END OF REVIEW (complete; not PARTIAL).
