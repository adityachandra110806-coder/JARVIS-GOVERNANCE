# REVIEW: CONTRACT-B6-R1.md (B6 enrollment + F-093/F-094 R1 remedy, P1, Codex-disabled)

Reviewer: independent read-only Opus reviewer, 2026-12-11. I did not write the contract. This file is my only output.
I made no repo edits, no git writes and no VM actions, and I ran no tests. I used read-only `git` and one SHA-256
of a git blob.

What I checked: `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` (1479 lines) against:
- worktree `D:\jarvis-work\m1\nproc`, which is checked out on `m1/host-pins` at `45430f1`, not the `e5bbb9a` the contract
  names (`git diff 2be407b m1/nproc-linux-fix` touches only `jarvis_platform/tools/containment.py`);
- both design reviews and both Council rulings;
- Owner Decisions 47-50;
- FINDINGS rows F-093, F-094 and F-105.

Paths are relative to `01-CORE-ENGINE/` unless they start with root `deploy/`. The helper hash
`c44a39ce63e60aa58ab564cbc1e1a49a7d50154730909457e2b9eadf1f784552` checks out: it is the SHA-256 of the
`m1/nproc-linux-fix` git blob.

## VERDICT: PASS-WITH-FIXES

The contract settles the two designs into one coherent build. Every BLOCKING item of both design reviews and every
Council condition has a home in the text (table in section 1), and nearly all code citations are exact.

**Two BLOCKING defects must be fixed in the contract text before WP-B and WP-C build:**
- **B-1:** the `SWEEP_PASS` liveness check cannot succeed on Linux, so V9's heartbeat can never be produced.
- **B-2:** the protocol's field caps and ASCII rule would block required audit and ledger writes on the daemon
  path, which breaks F-093's own "do not prevent required database writes" condition.

The SHOULD-FIX items below do not weaken any check. All of them fail closed today, but several would make the
mandated VM proofs (A17, V9-4, V9-5) fail.

**CQ-1 answer (item 2): 01771 does not fail closed for the reader, as specified.** No code path that the K-2 reader
takes opens the store directory. This holds on one condition: SafetyReader must not reuse KillSwitch methods (S-9).

---

## 1. Resolution of review BLOCKING items, review findings and Council conditions

| Item | Where resolved in the contract | Adequate |
|---|---|---|
| B6 review F1 (BLOCKING): step-10 crash/resume, `_connect_verified` sidecars | 4.7 `_connect_verified` passes `{}` at the open boundary (:481-492); S2 widened (:429); child closes in `finally` (:476-477); D-T12 sidecar cases (:705); D-T23 real SIGKILL (:716); A7 (:930) | yes |
| B6 review F2 (BLOCKING): VM step 7 moves HALT | R-6 (:37); D-T4 hermetic (:697); 7.2 HALT kept throughout (:907, :954); Stage 2 and 5b checks made non-mutating (8.1(f), 8.3 Step 5) | yes |
| B6 F3 `_probe_empty` | 4.7 :493-496 | yes |
| B6 F4 partial-flag/DB windows | 4.5 "other" row (:400); 4.6 "any other" (:433); D-T5, D-T13 | yes |
| B6 F5 exit 3 vs 4 mapping | 4.7 :478-479 | yes |
| B6 F6 helper hash and runtime pin | 4.1 (4)-(5) :325-328; A-T11, D-T19, D-T20 | yes (hash re-verified) |
| B6 F7 HALT/RESTART_BLOCK before ACTIVE | step 12 :448-451 | yes |
| B6 F8 B0 re-run | :467-468, step 14 | yes |
| B6 F9 fds, dumpable, CapInh | 4.7 :472-475; C9 :389 | yes |
| B6 F10 seams | WP-D seam list :688-690 | yes |
| B6 F11 runbook resume text | 8.3 Step 0, Step 1 "run once" (:1140), tmp file → HP (:1153-1154) | yes |
| B6 F12 "nothing written" | 4.3 :362-363 | yes |
| B6 F13 dependents of the Stage 5b text | WP-E file list :864-866 | yes |
| B6 N1-N9 | code pin; A17 `[ok  ]`; D-T14; D-T15; `--db` removed; C6; 4.9; C3 parses `/etc/passwd` | yes |
| F-093 review 1 (BLOCKING): 01771 vs reader pin | R-2: under K-2 the reader never pins the store (verified, section 2 below) | yes, if S-9 is applied |
| F-093 review 2 (BLOCKING): `SO_PEERCRED` under socket activation | R-4, 3.2 client side (`SCM_CREDENTIALS` on each reply); proof A16 | yes (kernel semantics confirmed in section 3) |
| F-093 review 3 (BLOCKING): inventory | section 2 W1-W20; WP-C file list | mostly; gaps S-6, S-8, N-11 |
| F-093 review 4 (BLOCKING): protocol 2 vs B6 | R-3, 1.2 manifest table, WP-A | yes |
| F-093 review 5 `SWEEP_PASS` / latch | R-5, R-11, 3.8 | no: B-1 (liveness check always fails), S-1 (fork deadlock), S-7 (ptrace) |
| F-093 review 6 DoS, framing, lost replies, attribution, TRIP priority | 3.1, 3.5, 3.7, 3.9, R-10 | yes (N-10 on MaxConnections) |
| F-093 review 7 ledger monotonicity | R-9 | yes; wire encoding missing (S-10) |
| F-093 review 8 S6 relocation + presence blocker | R-12, C7, WP-C blocker, C-T21 | yes |
| F-093 review 9 deviations from NTI | CQ-7 | yes (pending Council) |
| F-093 review 10 backups and operator raise | 8.8, A24 | yes |
| F-093 review 11 WSL2/AppArmor wording | WP-E tripwire NOT APPLICABLE, verify-stopped, 7.4 | yes |
| F-093 review 12 tests/proofs | A-T5 LR, A16, A18-A21, B-T3/16/18, C-T21/22 | partly: no positive real-peer `SWEEP_PASS` test (B-1) |
| F-093 review 13 NITs | `nobody` = DAC (A19(e)); Night Shift via `runuser` (3.2) | partly: "sandbox never mounts `/run/jarvis-state`" is promised ("WP-E checks", :1457) but no E-T test exists (S-12) |
| F-093 conflicts C1-C9 | R-3, 1.1, 1.2, C8 unit list, 4.6 children, 8.3, shared clone recipe | yes |
| Council Q1 (operator-attested INTENT, off-host archive before commit) | 4.6 :417-418, A8 :931, evidence words | yes |
| Council Q2 (no on-host evidence file) | step 15 :465, D-T26 | yes |
| Council Q3 (no HALT removal, hermetic T4, non-mutating check, HALT sole source) | R-6, D-T4, D-T11, 8.1(f) | yes |
| Council Q4 (Opus proof after review + HP auth; Javed keeps #83) | 7 "Who" :900-901 | yes |
| Council Q5 (STOP + VM-only guard; WSL2 read-only; human execution) | 8.3 STOP + `systemd-detect-virt` (:1142); 7.4 | yes |
| Council Q6 (defer FORBIDDEN_RELATIVE for helpers) | 4.1 :319 | yes |
| Council Q7 (live SQLite checks, no fallback, exact S0-S5, INSTALLED bytes, 3/4 split, custody/quiescence, exec-path checks first, Decision 47) | step 10 :444-445; 4.6 table; 4.1 order; flags :340 | yes |
| Council O-1 (K-2, versioned layout, local HALT, fresh authenticated response, halt on any doubt) | R-1, R-2, 1.4, 3.6 | yes |
| Council O-2a | R-12 | yes |
| Council O-2b | superseded by Decision 48; census refreshed 5.1 | yes |
| Council O-3 | superseded for clone B only by Decision 50; NOT RUN items recorded (:954-955) | yes (CQ-4 open) |
| Council O-4 | superseded by Decision 49 → 5.2, X-T2/T4/T10 | yes |
| Council O-5 | Stage 5c ABSENT branch, A15 label from outside, verify-stopped independent of AppArmor | yes |
| Council O-6 (narrowing; record the Decision 24 amendment in the PR; "verify direct writes are denied from both units"; #83-before-#84) | 8.6 unit text | partly: no proof step for the Night Shift unit (S-12); #83-before-#84 order not stated (N-12) |
| Council O-7 (draft F-093/F-094 register text) | not addressed | NIT (outside the build; N-12) |
| Council O-8 (one contract; auth proof under activation; `SWEEP_PASS` bound; HALT-during-pass; integrated diff; Decision 11) | whole contract; A16; 3.8; 7 | yes, except B-1 |

---

## 2. CQ-1: does any reader path open the store directory read-only? (exact answer)

The store directory is opened read-only at exactly these code sites:
- `safety.py:218` (`_read_db_locked`), `:246` (`_trip_database_locked`), `:298` (`_trip_witness`), `:384` (`status`,
  witness), `:467` (`binding_report`), each through `SafetyBinding.store()` (`safety_binding.py:437-439`).
  `pin_directory` opens every component `O_RDONLY|O_DIRECTORY` (`:378-379, :397`), and `Directory.verify()` reopens
  the store the same way (`:262`).
- the helper: `jarvis-safety-maintenance:87, :110, :227, :290, :301`;
- `jarvis-death-check:129`.

Each of these is reached only by the writer (`jarvis-state`, which gets `rwx` through its primary group on 01771),
by root, or by enrollment's `jarvis-state` children.

What the R1 reader does instead, step by step:
- **Runtime construction:**
  - `load_binding()` pins only `/etc/jarvis` (`safety_binding.py:506`);
  - `safety_protected_paths()` is pure (`protected_state_registry.py:243-251`);
  - `_same_path()` uses `os.path.realpath` (lstat per component) and `os.stat` (`bootstrap.py:41-54`); search
    permission is enough;
  - `SafetyReader.binding_report()` does a local binding check, `require_reader`, the writer exchange and the local
    anchor (contract 3.6 :263-264).
- **Preflight:**
  - `SafetyReader.status()` pins the anchor and talks to the writer (1.4);
  - `enforcement_report()` calls `halt_present()` (anchor), `writable(/etc/jarvis)`, and `os.stat(db)` plus
    `writable(db)` (as `safety.py:484-503`), which need search permission only;
  - `ScopeGuard.enforcement_report()` uses only `os.stat`, `os.access`, `os.path.isdir` and `realpath`
    (`scope_guard.py:300-332`; `path_containment.resolve` = `os.path.realpath`, `path_containment.py:63-68`);
  - `verify_chain()` and `current()` go to the writer.
- No `listdir`, `scandir` or `os.open` of the store happens on any reader path. I grepped all non-test code.

Result: with `--x` for others, every reader path works, and listing or reading the store gives `EACCES` (enroll
verify child #2 and Step 5 assert this). **01771 holds.**

Hazards (fail-closed, but they would break GO-READY):
- SafetyReader must not subclass KillSwitch or call its `status`, `binding_report` or `trip` (S-9).
- A legacy-mode KillSwitch on a protocol-2 host pins the store, gets `PermissionError` and goes to `fail_closed`.
  This is safe, and it is what A-T12 tests.

---

## 3. Findings

### B-1. BLOCKING: the `SWEEP_PASS` liveness check `pidfd_send_signal(pidfd, 0)` always fails across uids

**Evidence.**
- Contract 3.2(3) (:189-190) requires `signal.pidfd_send_signal(pidfd, 0)` to succeed, else `ERR_SWEEP_PEER`.
- The writer runs as uid `jarvis-state` with `CapabilityBoundingSet=` (:1263). The peer runs as uid `jarvis`.
- In the kernel, `check_kill_permission()` applies to signal 0 as well: `kill_ok_by_cred()` needs a matching
  real/effective/saved uid or `CAP_KILL`. Otherwise it returns `EPERM`.

So every `SWEEP_PASS` is refused, no heartbeat is ever written, and V9-5 (:966) cannot pass. B-T12 (:755) lists only
negative cases, so the defect would first show up on the single Decision 50 clone.

**Contract fix.**
1. Replace the signal probe in 3.2(3) with the following, in this order:
   - read the pid from fdinfo;
   - read `/proc/<pid>/cgroup`;
   - `select.poll()` the pidfd with timeout 0 and require that `POLLIN` is not set (process still alive; works for
     non-children since Linux 5.3, no permission needed);
   - re-read `/proc/self/fdinfo/<pidfd>` and require `Pid:` to equal the creds pid and not be `-1`.
2. Add **B-T12b (LR, clone A, HALT present):**
   - a transient `systemd-run --unit=jarvis-reconciliation-sweep.service --uid=jarvis --gid=jarvis` peer
     (installed unit not loaded) sends `SWEEP_PASS`;
   - expected: `refused: HALTED` (the peer was accepted and status child #1 saw HALT), not `ERR_SWEEP_PEER`;
   - the same request from a `jarvis` shell gets `ERR_SWEEP_PEER`.
3. Add this as step A20b, so the positive peer binding is proven before clone B.
4. State that no AppArmor `signal (send)` rule is needed.

### B-2. BLOCKING: field caps and the ASCII rule would block required DB writes (F-093 condition)

**Evidence.**
- 3.3 (:205) says "Strings are ASCII". 3.4 (:228-230) caps `payload`/`result` at 8192 canonical bytes and
  `reason`/`error` at 2000. The request cap is 16384 (:176).
- Production callers send larger or non-ASCII values:
  - MissionRunner INTENT `payload=payload` (`mission_runner.py:1380-1381`) carries the step args;
  - OUTCOME stores the whole result (`audit_log.py:485-493`, `mission_runner.py:1483`);
  - `ledger.complete(key, result)` (`mission_runner.py:1426`; hashed at `idempotency.py:328`);
  - approval reasons concatenate reasons, provenance and an approver note (`mission_runner.py:1767`).
- The R1 daemon path runs MissionRunner with local tools (`jarvis_platform/__main__.py:125-138`). Their results can
  exceed 8 KB (for example memory values up to 65,536 characters, `capabilities/local_dispatcher.py:204`, and
  document text up to 32,000 characters, `:208`).
- An oversize OUTCOME or COMPLETE fails **after dispatch**. The INTENT is then left without an OUTCOME (`UNKNOWN`)
  and the ledger row stays IN_FLIGHT.
- Reading "Strings are ASCII" as applying to decoded values would also refuse any non-English mission.

This violates "do not prevent required database writes" (FINDINGS F-093 row, :276) and contradicts the claim that
W1/W10 replace today's writes.

**Contract fix.**
- (a) ASCII applies to wire bytes only (canonical encoding uses `ensure_ascii`). Decoded strings may hold any
  Unicode except lone surrogates.
- (b) Set the request cap to 196608 (same as the reply cap). Set `payload`/`result` to ≤ 131072 canonical bytes and
  `reason`/`error` to ≤ 16384.
- (c) Define overflow:
  - the client measures before sending;
  - INTENT, `LEDGER_LOOKUP` and `LEDGER_CLAIM` overflow raises `StateWriterRefused` **before dispatch** (step
    refused);
  - for OUTCOME and COMPLETE overflow, pick one rule and test it. Either send a fixed envelope
    `{"oversize_result":true,"bytes":n,"sha256":<sha256 of json.dumps(result, sort_keys=True, default=str)>}`, a
    disclosed semantic change needing a CQ, or document the post-dispatch UNKNOWN as a residual.
- (d) Add tests C-T32 (oversize pre-dispatch refusal, no dispatch), C-T33 (Unicode payload round trip, local and
  remote `intent_key` equal) and C-T34 (oversize result handling per (c)).

### S-1. SHOULD-FIX: forking the status child in a two-thread writer can deadlock

**Evidence.**
- The writer runs two threads (3.1 :172). The control thread runs `SAFETY_STATUS` → `safety._read_db`, which holds
  the module `_SQLITE_LOCK` (`safety.py:55, :213`).
- The state thread forks status children (3.8 (d)/(g)).
- A child forked while the control thread holds `_SQLITE_LOCK` inherits a held lock whose owner thread does not
  exist in the child. The child's `KillSwitch.status()` → `_read_db` then blocks forever, and the parent times out
  after 10 s with `refused: HALTED`.
- Nothing kills the timed-out child, and `TasksMax=16` (:1283) will eventually stop all forks. The result is
  fail-closed but flaky (V9-5, B-T13).

**Contract fix.**
- In the parent, acquire `safety._SQLITE_LOCK` and `safety._LATCH_LOCK` (plus any writer locks) immediately before
  `os.fork()` and release them in both processes after it.
- The child always ends with `os._exit`.
- On timeout, the parent sends `SIGKILL` and then calls `waitpid`.
- Add **B-T26 (L):** 200 status forks while another thread hammers `SAFETY_STATUS`. Expect no hang, no leftover
  child, and every pass verdict correct.
- Record the Python 3.12 fork-with-threads `DeprecationWarning` as accepted.

### S-2. SHOULD-FIX: missing attributes would add a preflight blocker (A17 and V9-4 cannot pass)

**Evidence.**
- Preflight re-checks `getattr(self.autonomy, "db_path", None)` and the kill switch's `db_path`/`halt_file`
  (`bootstrap.py:327-345`).
- `RemoteAutonomyDial(AutonomyDial)` "overriding `__init__`" (:778) is not required to set `db_path`. If it is None
  → blocker `state path not absolute: JARVIS_AUTONOMY_DB` and `state_paths_absolute = False`. A17 requires every
  check `[ok]`.
- The WP-C R1 sweep branch calls `rt.state_client.sweep_pass` (:801), but `self.state_client` is not in the WP-C
  bootstrap list (:784-795).

**Contract fix.**
- `RemoteAutonomyDial.db_path` = effective `JARVIS_AUTONOMY_DB`.
- `SafetyReader.db_path`/`halt_file` = manifest values.
- `RemoteAuditLog.db_path` = effective audit path.
- Add `Runtime.state_client`.
- Add **C-T30:** a fully green R1 fixture shows `state_paths_absolute True` and has no blocker other than HALT.

### S-3. SHOULD-FIX: the base and branch names in the contract do not match the live builders

**Evidence.**
- Contract :17 and :572 say to branch from `m1/nproc-linux-fix`, and :630/:654 name `b6r1/p1-role-preflight` and
  `b6r1/x-codex-disabled`.
- The live worktrees `D:/jarvis-work/b1/p1` (`b1/p1-sweep-preflight`), `D:/jarvis-work/b1/codex-disabled` and
  `D:/jarvis-work/b6r1/a` (`b6r1/a-layout-v2`) all sit at `45430f1` = `m1/host-pins`.
- `m1/host-pins` adds 3 commits touching `deploy/nightshift/OWNER-CHECKLIST.md`,
  `tests/deploy_nightshift/test_nightshift_host_scripts.py` and `deploy/wsl/provision-jarvis-kernel.sh`, all three
  of which WP-E also edits.
- If `b6r1/integration` is cut from `nproc-linux-fix` and these branches are merged into it, those commits come in
  unreviewed and collide with WP-E.

**Contract fix.**
- One base for all work packages and for `b6r1/integration`: `m1/host-pins` at `45430f1`.
- Accept `b1/p1-sweep-preflight` and `b1/codex-disabled` as the WP-P1 and WP-X branches.
- Each PR records its base.

### S-4. SHOULD-FIX: the WP-P1 file list omits `tests/test_bootstrap.py`

**Evidence.**
- `test_f109_supplied_runtime_keeps_bindings_and_normal_preflight` patches `rt.preflight` with a zero-argument lambda
  (`tests/test_bootstrap.py:1133`). It must accept `role=` once the sweep passes it.
- The P1 builder has already edited it (`:1133, :1143`), which breaks the WP-P1 PASS rule "only the listed files
  changed" (:651).

**Contract fix.** Add `tests/test_bootstrap.py` (preflight doubles only) to WP-P1.

### S-5. SHOULD-FIX: Night Shift refuses an R1 `jarvis` account, and WP-E does not list the fix

**Evidence.**
- `deploy/nightshift/lib-nightshift.sh:44` defines `ns_jarvis_no_extra_groups() { [ "$(id -G jarvis)" = "$(id -g jarvis)" ]; }`.
- It is used by `run-acceptance.sh:331`, `build-sandbox-image.sh:91` and `install-docker-in-wsl.sh:78`.
- Under R1, `jarvis` is in `jarvis-stateread` (1.1), so all three STOP.
- None of these files is in WP-E (:856-867).

**Contract fix.**
- Add them, plus their tests, to WP-E.
- The check accepts exactly `{gid}` or `{gid, gid(jarvis-stateread)}`, and still refuses docker, sudo or any other
  group.
- Add **E-T10**.

### S-6. SHOULD-FIX: the R1/legacy mode switch is selected by one environment variable and can split the audit log

**Evidence.**
- R1 is "iff `"JARVIS_STATE" in os.environ`" (:784).
- A `jarvis` process started without that environment (for example `sudo -u jarvis python -m jarvis_platform cancel 7`,
  since sudo resets the environment) runs in legacy mode. There, intake `_open_audit` builds
  `AuditLog(<data>/jarvis_audit.db)` with no binding check (`intake.py:251-254`), and `cancel_task` writes rows
  (`intake.py:193`).
- The result is a jarvis-owned audit DB in `data` that R1 does not register, and the rows silently miss the
  authoritative chain. Runtime itself fails closed (`bootstrap.py:228-231, :266-270`); intake does not.

**Contract fix.**
- One function, `r1_required()` = `JARVIS_STATE` set **or** the manifest is protocol 2.
- Protocol 2 without `JARVIS_STATE` → a typed refusal at every client constructor site: the Runtime blocker, intake
  `_open_audit`, the morning report, `__main__` and `ledger_factory`.
- Add **C-T31**.

### S-7. SHOULD-FIX: the CQ-3 binding relies on YAMA ptrace restrictions, and the contract does not say so

**Evidence.** The sweep process runs as uid `jarvis` and is dumpable. With `kernel.yama.ptrace_scope = 0`, any `jarvis`
process (daemon, tools, rootless containers sharing the uid) can ptrace it or write `/proc/<pid>/mem` and make it send
`SWEEP_PASS` without passing preflight. The cgroup check would still pass. A0 records `ptrace_scope` (:923) but
nothing acts on it.

**Contract fix.**
- The writer refuses `SWEEP_PASS` (`ERR_SWEEP_PEER`) unless `/proc/sys/kernel/yama/ptrace_scope` reads ≥ 1.
- Add the AppArmor rule `@{PROC}/sys/kernel/yama/ptrace_scope r,`.
- State the dependency in CQ-3 and in residual risk 7.
- Add a B-T14 case for it.

### S-8. SHOULD-FIX: the cp0708 interlock under protocol 2 is not in the inventory (W21)

**Evidence.**
- `jarvis-death-check` pins `MARKER_DIR=/srv/jarvis/data` with `writable_group=current.gid` (`:16, :58, :77`). Under
  R1 that is `jarvis:jarvis 0750` with the gid of `jarvis-state`, so the pin raises `BindingError` and
  `block_and_alert` fires on every start.
- It also drops to the daemon uid to trip the DB (`:112-124`) and renames the witness as root (`:127-144`). These are
  root/daemon writers of the protected safety store.
- Enrollment C8(b) (:381-385) does not list `jarvis-interlock.service` or `jarvis-halt-alert@.service`.

**Contract fix.**
- Add W21 "cp0708 interlock: unchanged, not installed (CQ-4); incompatible with R1 (start always refused, fail
  closed); redesign separately authorized".
- Add both interlock units and the two tripwire units to C8(b), with `ActiveState` inactive or failed.

### S-9. SHOULD-FIX: make "the reader never opens the store" normative and tested (CQ-1)

**Contract fix.**
- Add to 1.4: "SafetyReader does not subclass KillSwitch and never calls `SafetyBinding.store()`, `pin_directory` on
  the store, `safety._read_db`, `read_witness`, `db_inventory`, or `KillSwitch.status/binding_report/trip`."
- Add **C-T29 (W):** a spy on `core.safety_binding.pin_directory` and the functions listed above, across Runtime
  construction, preflight, status, trip, `binding_report` and `enforcement_report` in R1. Expect zero calls with the
  store path.

### S-10. SHOULD-FIX: the wire encoding of ledger results and audit defaults is not specified

**Evidence.**
- MissionRunner uses `existing.side_effect_free`, `.result_hash`, `claim_result.action/.record/.intent.intent_key/.intent.lease_token`
  (`mission_runner.py:1238-1253, :1333-1350, :1426-1430`).
- It compares `completion_outcome is LeaseOutcome.STALE_LEASE_IGNORED` with `is` (`:1463, :1484`), so the client must
  rebuild real enum members.
- `record_*` defaults (`actor="trust_engine"/"operator"/"executor"`, `audit_log.py:469, :478, :487`) are omitted by
  callers (`mission_runner.py:1483`).
- `payload_hash` uses `json.dumps(sort_keys=True, default=str)` (`idempotency.py:92-95`). The JSON round trip changes
  non-str keys and their order.

**Contract fix.**
- Add a table giving the exact JSON fields for `IntentRecord`, `ClaimResult`, `ResumeAction` (by name),
  `LeaseOutcome` (by name) and the error-code-to-exception map.
- `RemoteAuditLog` applies the local defaults.
- The client normalizes `payload` by a JSON round trip before both the local `intent_key` computation and sending,
  and C-T11 asserts that the keys are equal.

### S-11. SHOULD-FIX: the O-6 proof misses the Night Shift unit

**Evidence.** O-6 says "Verify direct writes are denied from both units". A19(c) tests only `jarvis` processes. The
Night Shift unit runs as `User=root` (`deploy/nightshift/jarvis-nightshift.service:19`), so after the narrowing only
`ProtectSystem=strict` protects `/srv/jarvis/state` and `/srv/jarvis/safety`.

**Contract fix.** Add **A19(i):** `systemd-run --wait --pipe` with the narrowed Night Shift confinement as root. A
`touch` in `/srv/jarvis/state` and `/srv/jarvis/safety` gets `EROFS`, and HALT is unchanged.

### S-12. SHOULD-FIX: the sandbox `/run/jarvis-state` check is promised but has no test

**Evidence.** Residual risk 3 (:1457) says "The sandbox must never mount `/run/jarvis-state` (WP-E checks)", but no
E-T test exists.

**Contract fix.** Add **E-T9:** a static scan of `jarvis_platform/sandbox/` and root `deploy/sandbox/`. Expect no
bind of `/run`, `/run/jarvis-state` or `/srv/jarvis/state`, and no `--pid=host` or `--ipc=host`.

### NITs

- N-1. Heartbeat time. Today it is the pass start `now` (`reconciliation_sweep.py:143, :170`); 3.8(h) writes
  `time.time()` at the end. Say which is intended.
- N-2. The tripwire flag `--assume-halt-absent` (A23) must be accepted only together with `--dry-run`. Test it in
  E-T5.
- N-3. The verify-stopped and tripwire scripts take the HALT path and the proc/cgroup roots as test parameters, so a
  Linux-root CI run can never create `/etc/jarvis/HALT`.
- N-4. "`deploy/state/jarvis-verify-stopped` (new root script)" (:859-860) is ambiguous against the "root `deploy/`"
  convention. It is the engine path (Stage 12 calls `/srv/jarvis/app/deploy/state/...`).
- N-5. Decision 50 names ONE clone. Fix the exact clone name (not `<yymmdd>`) in the HP authorization record before
  V9.
- N-6. Order of the f108 refusals (X `F108_CODEX_DISABLED` vs C `F108_NOT_AVAILABLE_IN_R1`), and where layer 1 sits
  relative to `validate(mission_id)` (`route_entrypoint.py:494`). Both are unspecified; pick one.
- N-7. B-T23 compares unit text with "section 8 Stage 5c" before WP-E writes the runbook. Embed the expected text in
  a B fixture; E-T1 then ties the runbook to it.
- N-8. The A17 check `executable_identity_bound = True` holds while Codex is DISABLED. Decision 49 accepts this and
  the extra `codex dispatch:` line discloses it. Keep that line mandatory.
- N-9. The code pin says the worktree is on `e5bbb9a`; it is now `45430f1`.
- N-10. `MaxConnections=` (NTI E5) does not apply with `Accept=no`. Say that the in-process 64-connection limit is
  the substitute.
- N-11. Add to W2 the other `rt.audit` writers. They route automatically but should be listed and covered:
  `api/server.py:415, :725`, `budget/hook.py:103`, `daemon/procs.py:513`. Note that HaltWatcher polls
  `SAFETY_STATUS` about once a second per process (`procs.py:502`).
- N-12. State the O-6 "#83-before-#84 merge order" and "record the Decision 24 amendment in the PR". O-7 register
  drafting is not addressed (it is outside the build, so record it as deferred).

---

## 4. Items 3-7 summary

**Item 3, writer protocol:**
- **Reply authentication** (client `SO_PASSCRED` before connect; kernel-attached `SCM_CREDENTIALS` on every reply;
  uid = `daemon_uid`, gid = `store_gid`) is sound under socket activation. The kernel adds creds when either end has
  PASSCRED (`unix_maybe_add_creds`). Unprivileged processes cannot forge another uid (`scm_check_creds`). Only root
  can listen in root-owned `/run/jarvis-state`.
- **`SO_PEERPIDFD`** (option 77) needs Linux ≥ 6.5. The Ubuntu 24.04 VM runs 6.8. The WSL2 6.6 series should have
  it, but that is correctly marked UNVERIFIED.
- **Framing, size, replay, lost replies, trip priority and actor prefixing** are adequate. Size limits: see B-2.
- **Ledger verbs** match MissionRunner exactly: `lookup :1238`, `resume_action :1242`, `claim :1333`,
  `complete :1426`, `fail :1430`. No production `begin()` call exists (only comments at `:859, :905`).
- **Defects:** B-1, S-1, S-7, S-10.

**Item 4, state-writer inventory:** I grepped every constructor, `.conn` access and `record_*` writer in non-test
`core/`, `security/`, `infrastructure/`, `jarvis_platform/` and `capabilities/`. No production writer of a
*registered* protected store is missing, except:
- the cp0708 interlock (S-8);
- the legacy-mode intake split (S-6);
- the `rt.audit` writers that are routed but unlisted (N-11).

`evidence/store.py` opens only missions/queue DBs (`:399, :452`). `approved_repos.py:95-110` already covers state via
`JARVIS_HOME`/`JARVIS_AUDIT_DB`. `mission/engine.py:228` has no production DecisionLedger (`build_daemon` passes none).

**Item 5, work packages:**
- The A, P1 and X file sets are disjoint except `core/bootstrap.py` (P1 and X: adjacent hunks in `preflight()`'s
  return dict, so the integrator must resolve them).
- B and D are disjoint. C correctly waits for A, P1, X and B. E waits for B, C and D.
- Hidden dependencies and collisions: the base mismatch (S-3), `tests/test_bootstrap.py` (S-4), the Night Shift
  scripts (S-5), and `tests/_cp0708_service_worker.py`, which B, C and D may read only (A owns it; a protocol-2
  reader worker must be added in A).

**Item 6, tests and PASS criteria:**
- The criteria are checkable.
- Gaps: no positive real-peer `SWEEP_PASS` test (B-1), no fork-concurrency test (S-1), no reader-never-pins spy
  (S-9), no oversize/Unicode tests (B-2), no green-R1 `state_paths_absolute` test (S-2), no Night Shift unit write
  proof (S-11), no sandbox mount test (S-12).
- **HALT:**
  - The only removal anywhere is V9-3 on clone B (Decision 50).
  - Clone A keeps HALT throughout: A25 asserts the H0 hash, A22/A23 leave the existing HALT untouched, A19(h)
    removes only a scratch `data/jarvis_safety.db`.
  - Hermetic tests use fixtures without HALT or a tmp anchor (D-T4, D-T23, A-T5).
  - Stage 15 leaves removal to the owner.
  - Nothing else removes HALT.

**Item 7, weakening, exemption, widening, preflight bypass:**
- No check is weakened. ScopeGuard changes only by additions. The store-mode generalization is exact-match per
  protocol. P1 is the literal sweep role only.
- No protected state is exempted (R-12 is a relocation plus a presence blocker).
- Workspace access is not widened; the units narrow.
- The writer has no preflight and no HALT gate by design, and accepts only the closed verb set.
- The risk is in substance, not intent: B-2 (writes blocked), S-6 (audit rows written outside the chain), S-7
  (heartbeat without preflight when `ptrace_scope` is 0).

---

## 5. Builder notes per WP

- **WP-A** (worktree `D:/jarvis-work/b6r1/a`, base `45430f1`, see S-3):
  - Keep `pin_directory`'s default `store_mode=0o1770`, so death-check's `MARKER_DIR` pin keeps today's behaviour.
  - `store_mode` must be one of `STORE_MODE.values()`.
  - Add a protocol-2 **reader** variant to `tests/_cp0708_service_worker.py` now; B, C and D cannot edit it later.
  - The `safety.py` diff must be limited to `process_latch` and `process_latch_reason` plus the `_latch` delegation.
- **WP-P1** (`b1/p1-sweep-preflight`, already in progress):
  - Follow 5.1 exactly: `type(role) is str` and membership in the set; blocker `unknown preflight role` appended last;
    report keys `role`, `role_valid`, `resource_requirements`; literal `role="reconciliation_sweep"` only at
    `reconciliation_sweep.py:129`; docstrings `:9-12`, `:36-38`; P1-T11 census.
  - Your `tests/test_bootstrap.py` edit is needed. Get it added to the file list (S-4); do not revert it.
- **WP-X** (`b1/codex-disabled`, already in progress):
  - The exact literal is `disabled`. `DisabledExecutable` attributes are exactly as 5.2 says.
  - `ExecutableBinding.disabled = False` as a class attribute, with no other logic change.
  - `executable_security["codex"]` takes `DISABLED`, `FD_BOUND` or `REFUSED`.
  - The `main()` line text must be byte-exact, and the `checks` key set must not change.
  - Layer 1 comes after `_validate_executable_payload` (F-105 first) and before any authorizer, ledger, dispatcher or
    MissionRunner; it applies to non-service steps only.
  - X-T13 allowlist.
  - Your `_codex_executable` helper and the `CODEX_DISABLED_VALUE` constant are acceptable (equivalent to 5.2).
    Note in the PR that CQ-5 is still pending.
- **WP-D:**
  - Apply S-8 (interlock and tripwire units in C8(b)).
  - Record `core/safety.py` and `safety_binding.py` SHA-256 at the integration commit after A (D-T19).
  - The real SIGKILL matrix (D-T23) runs only on tmp anchors.
- **WP-B:**
  - Apply B-1 (poll and fdinfo instead of a signal; B-T12b), S-1 (locks around fork, kill on timeout; B-T26),
    S-7 (`ptrace_scope` gate), B-2 (caps and the ASCII rule), N-7 (embedded unit fixture) and N-10.
  - The writer must not import `core.reconciliation_sweep`; B-T25 checks failure-count parity.
- **WP-C:**
  - Apply S-2 (`db_path` attributes, `state_client`), S-6 (`r1_required()`), S-9 (C-T29), S-10 (wire table, enum
    rehydration, defaults, payload normalization) and B-2 client-side size checks (C-T32 to C-T34).
  - Keep legacy mode byte-identical.
- **WP-E:**
  - Apply S-5 (Night Shift group check + E-T10), S-11 (A19(i) text), S-12 (E-T9), N-2, N-3 and N-4.
  - Rebase on the S-3 base, because `OWNER-CHECKLIST.md`, `test_nightshift_host_scripts.py` and
    `provision-jarvis-kernel.sh` already changed on `m1/host-pins`.
  - Keep the Stage 5b, 6 and 9b STOP boxes (E-T8).

END OF REVIEW (complete; not PARTIAL).

File: `D:\jarvis-work\blockers\REVIEW-CONTRACT-B6-R1.md`. Verdict: PASS-WITH-FIXES. BLOCKING: B-1 (`SWEEP_PASS`
`pidfd_send_signal` EPERM across uids, so no heartbeat ever and V9-5 fails), B-2 (protocol caps and the ASCII rule
block required audit and ledger writes on the daemon path).
