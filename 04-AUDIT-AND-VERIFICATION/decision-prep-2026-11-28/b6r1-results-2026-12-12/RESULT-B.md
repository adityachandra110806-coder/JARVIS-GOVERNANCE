# RESULT-B: WP-B `b6r1/b-state-writer`: DONE on Windows (hermetic green); Linux L/LR/clone tests written, NOT RUN

Date: 2026-12-11. Contract: `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` revision 2.1, section 6 WP-B.

- **Branch:** `b6r1/b-state-writer`. **Worktree:** `D:\jarvis-work\b6r1\b`.
- **Base:** `b6r1/a-layout-v2` at `f2a1896` (the WP-A commit), as instructed.
- **Commits:**
  - `2adb399`: protocol, writer, units, AppArmor profile, hermetic tests.
  - `a7ffec2`: AppArmor static test, Linux/root/clone tests, a supervisor test seam, small fixes.
  - `70f0740`: REVIEW-B fixes F1-F7 (see "Review round 1" below). Its trailer also cites COUNCIL-b6r1-trip-sweeprole-r1 (Q1).
  - `dd17309`: REVIEW-B2 fixes N1, N2, L3 (see "Review round 2" below).
  - **`33f5bf2` (current tip): journal lines for accepted TRIP / SWEEP_PASS** (F-ALIGN-3; see "Journal formats" below).

## Journal formats (F-ALIGN-3, `33f5bf2`; supports A27 text of COUNCIL-b6r1-verify-a27-r1 N-1)
All lines are written to the writer's stderr (journal), one line each, and never change an outcome.
- **Accepted TRIP** (an admitted request: frame, peer, socket, keys, types and replay all passed). Written once, including for degraded or failed persistence and for internal errors:
  `STATE-WRITER-TRIP peer_uid=<int> peer_pid=<int> code=<TRIPPED|HALT_PERSIST_DEGRADED|NO_DURABLE_HALT_CONFIRMED|INTERNAL> epoch=<int|-> correlation_id=<32 lowercase hex|-> reason_len=<int> reason_sha256=<64 lowercase hex>`
  - `epoch` is the database sink epoch, else the witness sink epoch, else `-`.
  - `reason_len` (characters) and `reason_sha256` (of the UTF-8 bytes) are computed over the **normalized** reason.
  - No reason text and no `by` value appear in the line.
- **Accepted SWEEP_PASS** (passed peer admission (a), including the ptrace gate and the 150 s / per-process rule). Written once, whatever the outcome:
  `STATE-WRITER-SWEEP peer_uid=<int> peer_pid=<int> cgroup=0::/system.slice/jarvis-reconciliation-sweep.service swept=<true|false> refused=<HALTED|HALTED_DURING_PASS|AUDIT|AUTONOMY|INTERNAL|-> heartbeat_at=<python repr of the float|->`
  - `cgroup` is the exact line that admission verified.
- **Refused requests** (including ERR_SWEEP_PEER / ERR_SWEEP_RATE and any refused TRIP) produce only the existing rate-limited `STATE-WRITER-REFUSAL code=<C> verb=<V> peer_uid=<u> peer_pid=<p>[ suppressed=<n>]` line.
- **Hermetic tests:** `test_falign3_*` (4 tests) pin both formats by full-match regex. They check:
  - a 600-character reason never appears;
  - refused TRIPs and refused sweeps produce no accepted-action line;
  - a degraded TRIP and an internal sweep error are each logged once.
- **WP-B test files after `33f5bf2`:** 158 passed, 25 skipped (Windows). Linux tests NOT RUN.
- All commits carry the Decision 47 / Council G-3 / Javed-pending trailer and the Co-Authored-By line.
- Nothing was pushed or merged, and master was not touched.

## Review round 1 (REVIEW-B.md PASS-WITH-FIXES, partial; fixes in `70f0740`)
| Finding | Fix |
|---|---|
| **F1 / D2 (TRIP refused on long or invalid text)** | **Superseded by Council COUNCIL-b6r1-trip-sweeprole-r1 Q1 AMEND, implemented exactly.**<br>For TRIP only: validation covers the frame, peer, socket, request id, replay, exact ordered keys and string types only (wrong type → ERR_MALFORMED).<br>The writer then normalizes `reason`/`by` via `state_protocol.normalize_trip_args`: valid surrogate pairs → their scalar; unpaired surrogates → U+FFFD; NUL in `by` → U+FFFD; NUL in `reason` kept; truncation to 500 / 100 characters **including** `…[truncated]`, applied before `jarvis-peer:` is added.<br>An admitted TRIP always calls `KillSwitch.trip`. The 196608-byte frame cap still refuses. Every other verb keeps refuse-on-invalid.<br>Tests: B-T11 is extended per the ruling text (7 parametrized cases through `StateWriter.handle` with hand-built canonical frames, each requiring TRIPPED with DB and witness persisted at the same epoch, the exact latch reason and `updated_by`; plus a refusal test showing wrong type, key order, extra key, non-canonical frame, over-cap frame, wrong socket, unauthenticated peer and replay all refuse with no trip). The B-T29 TRIP cap rows were removed. |
| F2 (B-T28 could pass vacuously) | The probe must exit 0 and print JSON. Exact values required: cgroup ∈ {EACCES, EROFS, EPERM}, ptrace == EPERM, mem == EACCES (OSError caught broadly, errno name recorded). `systemctl --no-ask-password start` must fail with "Access denied" or "Interactive authentication required" in stderr. MainPID must be > 0. |
| F3 (startup order untested) | `StatusSupervisor.start` now also refuses while any `*.db/-wal/-shm/-journal` descriptor is open (`open_sqlite_descriptors`; an unreadable `/proc/self/fd` refuses).<br>Hermetic tests run `main()` with recording fakes: order is listeners → startup_checks → supervisor.start → stores → timeouts → threads → supervisor.close. A startup refusal (78) builds nothing; a supervisor failure (1) builds no store. |
| F4 (lost heartbeat CAS credited) | After `write_heartbeat`, the row is re-read; the pass is credited only if `last_swept_at == now`. Otherwise the reply is `HALTED_DURING_PASS`, `heartbeat_at: null`. Two tests. |
| F5 (READ_RECENT budget) | Same `reason_truncated` substitution as AUDIT_READ_BY_CORRELATION; rows are dropped from the end (oldest) with `rows_truncated`. **The result shape is now `{"rows":[...],"rows_truncated":bool}`; WP-C must read the new key.** This is a contract extension (needs a contract note); stored rows are unchanged (tested). |
| F6 (weak tests) | **B-T18:** parametrized at two kill points: after the checkpoint fsync and before the DB commit (row count 0, 1 checkpoint line), and after the commit (row count 1). (Corrected in round 2, N2: before the restart append, case 1 is `intact: False`, an uncommitted checkpoint; case 2 is `intact: True`. After the append, both are intact.) Note: the original kill point already was before the DB commit, because `AuditLog._append` writes the checkpoint before BEGIN/INSERT/COMMIT; now asserted.<br>**B-T26:** hammers real `SAFETY_STATUS` on the emulated store; reaping is checked via `/proc/self/task/*/children`, not `waitpid(-1)`.<br>**B-T16:** the stub handler stays (transport priority only, recorded). |
| F7 / D8 (deadline) | `StateWriter.serve_request` enforces the state-socket per-request deadline: 10 s, SWEEP_PASS 300 s. On overrun: no reply, the connection is closed, and a `STATE-WRITER-DEADLINE verb=... elapsed=... limit=...` journal line is written (client: reads → unavailable, writes → uncertain). Control-socket replies are never dropped.<br>`bound_store_timeouts` sets `PRAGMA busy_timeout=8000` on the writer's audit and ledger connections.<br>Residual: this text was understated; it is superseded by the round-2 L4 text below. |
| F8, F9, F10 | Info only; not changed (F8 is today's ledger semantics; F9 belongs to the RQ-3 census; F10 needs a contract change). |

## Review round 2 (REVIEW-B2.md PASS-WITH-FIXES; fixes in `dd17309`)
| Finding | Fix |
|---|---|
| N1 (B-T26 child script broken) | Removed the stray unindented import inside the `textwrap.dedent` child script of `test_b_t26_supervisor_forked_single_threaded_without_sqlite_fds`. The dedented child script was checked by compiling it (scratch check, `python -I`): it compiles and no longer contains the import. The module-level import stays. |
| N2 (B-T18 case 1 asserted the wrong thing) | Right after the restart, `checkpoint_fsynced_before_db_commit` now expects `intact: False` with a reason containing "uncommitted checkpoint at seq 1" and "database ends at seq 0". `after_db_commit_before_reply` expects `intact: True`. After the restart append, `intact: True` is required for both cases. |
| N2 residual (record) | **Side effect of existing AuditLog behaviour, not a WP-B regression:** after a writer crash between the checkpoint fsync and the DB commit, `verify_chain` reports not intact until the next audit append resolves the orphan. Until some client appends an audit row, SWEEP_PASS step (d) refuses with `refused: AUDIT` and no heartbeat is credited, so recovery admission stays closed (fail closed). On an idle daemon this can last until the next audit write. Should also go into contract §9.2. |
| L3 (fd scan fail-open corner) | `open_sqlite_descriptors` now skips only `FileNotFoundError` (an fd closed in a race). Any other `readlink` error is recorded as `unreadable <fd>: ...`, so the supervisor refuses to fork. A trailing `" (deleted)"` is stripped before the suffix test, so deleted-but-open SQLite files count. New test: `test_l3_fd_scan_refuses_unreadable_links_and_counts_deleted_files`. |
| L4 (residual understated) | Corrected text, replacing the F7 residual in "Review round 1": **Under external lock contention, which in R1 can come only from operator maintenance (only `jarvis-state` and root can open these stores), one audit append can hold the state thread for about 6 × 8 s plus the 30 s checkpoint flock (≈ 78 s).** The reason: `AuditLog._append` retries `BEGIN IMMEDIATE` up to 6 times, and each attempt now waits up to the 8 s busy timeout, on top of `_checkpoint_lock`'s 30 s file-lock wait. Beyond that bound: `IdempotencyLedger` cold open (`_open_with_retry`, 30 s per attempt, up to 6 attempts) and `AutonomyDial.set_level` (fresh connection, 30 s) keep their module defaults. The outcome stays fail-safe: `serve_request` drops the overdue reply (the client gets Uncertain for writes, Unavailable for reads), and TRIP and SAFETY_STATUS run on the control thread, untouched. This should also go into contract §9.2. |
| L5 (AUDIT_READ_RECENT shape needs a contract note) | Proposed contract §3.4 text for the contract author (review text, verbatim): "`AUDIT_READ_RECENT` … read-side budgeting as `AUDIT_READ_BY_CORRELATION`: a `reason` longer than 4096 characters is replaced **in the reply only** by `{"reason_truncated":true,"bytes":n,"sha256":<64-hex of the stored UTF-8 text>}`. If the reply would exceed 196608 bytes, rows are dropped from the end (oldest first, since the order is `seq DESC`) and `"rows_truncated": true` is set. Stored rows are never modified. Reply `{"rows":[...],"rows_truncated":bool}`." WP-C (morning report, API view) must accept an object-valued `reason` and the new key, with a C-test. Needs a contract note or Council acknowledgement before WP-C relies on it. |

**Tests after `dd17309`:**
- `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\b\bt-b2 tests/test_state_protocol.py tests/test_state_writer.py tests/test_state_writer_linux.py tests/test_apparmor_profile_static.py`: **154 passed, 25 skipped**.
- The four WP-B test files changed and were re-run; nothing outside `core/state_writer.py` and the WP-B tests changed, so the wider affected set was not re-run.
- Linux / root / clone tests are still NOT RUN.

**Tests after `70f0740`:**
- Same affected-set command as below, with `--basetemp ...\bt-after2`: **528 passed, 60 skipped**, no failures. Log: `D:\jarvis-work\b6r1\pt\b\after2.txt`.
- The new skip is the second B-T18 case. Linux / root / clone tests are still NOT RUN.
- Notes for WP-C:
  - Apply `state_protocol.normalize_trip_args` before encoding TRIP (C-T10 per the ruling).
  - TRIP has no field-length refusal any more.
  - READ_RECENT replies carry `rows_truncated`.

## Files (`git diff --stat f2a1896 HEAD`: 14 files, all new, 3980 insertions)
| File | Protection |
|---|---|
| `01-CORE-ENGINE/core/state_protocol.py` | **[P-DIR]**; WP-C adds it to P-LIST |
| `01-CORE-ENGINE/core/state_writer.py` | **[P-DIR]**; WP-C adds it to P-LIST |
| `01-CORE-ENGINE/deploy/state/jarvis-state-writer.socket` | unit text exactly as in section 8.4 |
| `01-CORE-ENGINE/deploy/state/jarvis-state-writer.service` | unit text exactly as in section 8.4 |
| `01-CORE-ENGINE/deploy/apparmor/jarvis-state` | the section 8.4 rule list, verbatim |
| `01-CORE-ENGINE/tests/fixtures/state_units/jarvis-state-writer.{socket,service}` | byte-identical fixture for B-T23 |
| `01-CORE-ENGINE/deploy/state/.gitattributes`, `deploy/apparmor/.gitattributes`, `tests/fixtures/state_units/.gitattributes` | **extra**, see deviation D10 |
| `01-CORE-ENGINE/tests/test_state_protocol.py` | W |
| `01-CORE-ENGINE/tests/test_state_writer.py` | W |
| `01-CORE-ENGINE/tests/test_state_writer_linux.py` | L / LR / clone |
| `01-CORE-ENGINE/tests/test_apparmor_profile_static.py` | W |

The deploy paths are engine paths (N-4), so they install from `/srv/jarvis/app/deploy/...`.

These modules are reused unchanged: AuditLog, AutonomyDial, IdempotencyLedger, KillSwitch, CampaignStateStore, persistent_guards and guards. `git diff` shows that no existing file changed.

## Built vs contract
| Contract item | Status |
|---|---|
| 3.1 transport | Done. Two SEQPACKET listeners from `LISTEN_FDS`, each checked by `getsockname()` path.<br>Control thread: a selector over at most 64 connections; 1.0 s to deliver a complete request; oldest connection evicted at the limit; one request per connection; TRIP handled the moment it is read.<br>State socket: one connection at a time, at most 64 requests, closed after 5 s of silence.<br>Request and reply caps are 196608. `recvmsg(cap+1, CMSG_SPACE(ucred))` refuses MSG_TRUNC / MSG_CTRUNC.<br>`ensure_buffers` sets SNDBUF/RCVBUF to at least 2 × cap and verifies the result. |
| 3.2 server authentication | Done. SO_PEERCRED uid must equal manifest `reader_uid`; uid 0 is refused. SO_PASSCRED is set; each request needs exactly one valid SCM_CREDENTIALS record whose uid equals the peercred uid, otherwise `ERR_PEER`. The check runs at connection level and again per request inside `handle()`. |
| 3.2(3) SWEEP_PASS admission (CQ-3, B-1) | Done in `PidfdAdmission`, steps (a) to (g) in order:<br>(a) `getsockopt(SO_PEERPIDFD=77)`<br>(b) fdinfo `Pid:` must equal the credentials pid<br>(c) zero-timeout poll<br>(d) exact cgroup line<br>starttime (field 22) read<br>(e) poll again<br>(f) fdinfo re-read: same pid, not -1<br>(g) `ptrace_scope` ≥ 1<br>Then (h): one accepted pass per (pid, starttime) and passes at least 150 s apart on the monotonic clock. The pidfd stays open until the reply is sent. There is no signal probe (AST-checked). |
| 3.3 framing | Done. Canonical JSON (`safety_binding.canonical`) with envelope keys in their exact order and args keys in verb-table order. Strict decode by re-encoding; NaN/Infinity rejected. Wire bytes must be ASCII; lone surrogates are rejected anywhere and NUL in identifier fields. Envelope depth ≤ 6 (payload/result counted as leaves); payload depth ≤ 32. Replay window: 4096 ids. |
| 3.4 closed verb set | All 17 verbs, mapped 1:1 to owner calls. Server-side prefixes are `jarvis-peer:` and `jarvis-peer-oversize:`. The ledger uses code-default lease and attempts; there is no BEGIN path. AUTONOMY_LOWER calls `set_level(operator=False)`, and a raise returns `ERR_AUTONOMY_RAISE`. |
| 3.4 field caps / 3.4a writer side | Done. Length caps give `ERR_TOO_LARGE`; form and type errors give `ERR_MALFORMED`. An ordinary OUTCOME or COMPLETE result over 131072 bytes is refused.<br>The CQ-12 typed verbs validate `bytes > 131072`, a 64-hex sha256 and a 32-hex fingerprint.<br>`LEDGER_COMPLETE_OVERSIZE` executes the exact `complete()` UPDATE text; B-T30 compares the source text via AST. |
| 3.4b wire encoding | IntentRecord, ClaimResult, ResumeAction, LeaseOutcome and level names are sent in the listed key orders. `exception_for()` gives the client exception mapping. |
| 3.5 rate limits and logging | Per SO_PEERCRED pid on the state socket: 50/s with burst 100, plus 20/s for audit-append verbs. TRIP, SAFETY_STATUS and the whole control socket are never limited.<br>The refusal line format is exact; at most one line per (code, pid) per 10 s, with `suppressed=<n>`. |
| 3.6 SAFETY_STATUS | Done. The key order is exact. It is non-admissive: it never latches the writer and never reports HALT. `binding_detail` is null when the binding is verified. |
| 3.7 TRIP (writer side) | `KillSwitch(_defer_status=True).trip(reason, by="jarvis-peer:"+by)`. A `TripPersistenceError` returns `ok:true` with its result. The writer stays latched for life. |
| 3.8 SWEEP_PASS | Steps (a) to (g) are done.<br>Two status checks run through the supervisor.<br>Before the pass, `verify_chain` must be intact and `AutonomyDial._broken` must be False.<br>The pass body copies `run_one_sweep` with the pass-start wall clock, under `JARVIS_STATE`.<br>`cs_pub` is a dedicated `CampaignStateStore`, opened at step (e) with `busy_timeout=500`.<br>Publication happens under `_LATCH_LOCK` (2 s acquire). It rechecks the latch, then does an in-process `pin_directory(ANCHOR)` + `verified_flag(HALT)`, then `write_heartbeat`. Any failure gives `HALTED_DURING_PASS` and no heartbeat. |
| 3.10 startup | The order is exact: (1) listener env, then the `LISTEN_*` variables are unset; (2) checks that open no SQLite; (3) fork the supervisor while single-threaded (asserted); (4) build the stores.<br>Startup refusals exit 78. A supervisor fault, or a lost control thread, ends with exit 1. |
| Status supervisor (S-1, F-2, F-8) | Uses two `os.pipe()` pairs and no socketpair (AST-checked). Each check runs in a fresh child that is SIGKILLed after 10 s and always reaped. "Armed" requires exactly one byte `0` and exit status 0. The supervisor exits on EOF of its request pipe. |
| Failure-count helpers | `_load/_save_failure_counts` use the same key and the same CAS logic; B-T25 checks them against `core.reconciliation_sweep`. |
| Units / AppArmor | Text as in 8.4, byte-for-byte; static checks are B-T22 and B-T23. The exact AppArmor file/proc/unix rules stay **UNVERIFIED** until the complain-mode census on clone A (RQ-3). |
| Imports (B-T19) | Stdlib plus the allowed kernel modules only. In a fresh interpreter, neither `subprocess` nor `core.mission_runner`/`bootstrap`/`reconciliation_sweep` gets loaded. `tools.interpreter_trace .` reports no finding in either new module. |

Non-file rule classes for the PR (r2 rec 5):
- **signal:** keep receive from unconfined (systemd stop) and kill to/from `jarvis-state` (supervisor timeout).
- **unix:** keep seqpacket receive/send/accept/getattr/getopt/setopt/shutdown; no `create` (F-2).
- **network:** deny inet/inet6.
- **capability, ptrace, mount:** none.

## Deviations (each fails closed; please review)
- **D1 (thread layout).** The state socket is served on the **main thread** (which built AuditLog, AutonomyDial and IdempotencyLedger at step (4)), plus one control thread.
  - Why: the contract says "two threads" (control + state). But `IdempotencyLedger` holds a single sqlite3 connection that only its creating thread may use, so a separate state thread would have to build the ledger itself, after step (4).
  - Task count: 4 tasks (main/state + control + supervisor + 1 child), within TasksMax=16.
- **D2 (per-verb caps). SUPERSEDED in `70f0740` by Council COUNCIL-b6r1-trip-sweeprole-r1 Q1 (TRIP text is normalized, never refused; see "Review round 1"). Original text kept for the record:** The specific per-verb caps in the 3.4 table are applied: TRIP `reason` ≤ 500 and `by` ≤ 100; AUTONOMY_LOWER `by` ≤ 100.
  - The general cap list (actor/by ≤ 256, reason ≤ 16384) applies everywhere else.
  - The two texts conflict, and I took specific over general. **WP-C must truncate the TRIP reason/by before sending**; otherwise a long reason gets ERR_TOO_LARGE and the durable trip does not happen (the reader's local latch is still immediate). Council or the reviewer may prefer the general caps; changing them is two lines in `VERB_OVERRIDES`.
- **D3 (wrong hex length).** A fixed-length hex field (`nonce`, `sha256`, `result_fingerprint`, `report_sha256`) with the wrong length is `ERR_MALFORMED`, not `ERR_TOO_LARGE`. It is a form error, and either code refuses.
- **D4 (reply id).** The reply to a refused request echoes the id only if it parses as 32-hex; otherwise the id is `null`. The client then sees an id mismatch, which it treats as unavailable/uncertain.
- **D5 (truncation shape).** Read-side truncation of `reason` in AUDIT_READ_BY_CORRELATION uses `{"reason_truncated":true,"bytes":n,"sha256":hex}`; the contract only said "likewise". "bytes" is the UTF-8 length of the stored text; payload truncation counts the same way.
- **D6 (AUDIT_READ_RECENT).** It returns rows as dicts keyed by the `server.py:499` column names; AUDIT_READ_BY_CORRELATION does the same with the `morning.py:169` columns. AUDIT_READ_RECENT has no read-side truncation (the contract specifies none), so a reply over the cap becomes `ERR_REPLY_TOO_LARGE`.
- **D7 (supervisor fds).** The supervisor keeps fds 0, 1 and 2 (stdio to the journal) and closes every other inherited fd. Contract text: "every fd except its two pipe ends". Closing stdio would let a later `open()` reuse fd 2 and receive stray stderr writes.
- **D8 (server deadlines).** The server-side "per-request deadline" is applied as the reply-send timeout (10 s). Handler run time is bounded by the SQLite busy timeouts and the bounded status children; there is no watchdog timer.
- **D9 (store-file checks).** Startup also refuses a `JARVIS_AUDIT_DB` or `JARVIS_AUTONOMY_DB` that differs from the default under `JARVIS_STATE`. Any existing store file must be regular, nlink 1, owned by `daemon_uid`, with no group/other mode bits. This implements "every store path under it".
- **D10 (extra files outside the WP-B list).** I added three one-line `.gitattributes` files (`* text eol=lf`) inside WP-B's own new directories.
  - Why: the repo has `core.autocrlf=true`. Without them, Windows checkouts get CRLF units and profile, and the B-T23 byte comparison and Linux installs from a Windows tree would differ.
  - If they are not accepted, drop them and add the patterns to `01-CORE-ENGINE/deploy/.gitattributes`, which another WP would have to own.
- **D11 (test seam).** `run_status_child(child_body=...)` is a test seam for the F-8 malformed-child cases.
- **D12 (B-T11 LR).** B-T11 LR ("real store on clone fixture") is a skip that points to clone step A27, because WP-B has no client (`SafetyReader.trip` is WP-C). B-T11 is fully covered hermetically on the emulated store.

## Tests
All runs: from `D:\jarvis-work\b6r1\b\01-CORE-ENGINE`, with `TMP`/`TEMP` = `D:\jarvis-work\b6r1\pt\b`, on Windows 11 with Python 3.12.

**Before** (base f2a1896, unmodified):
`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\b\bt-before tests/test_h0.py tests/test_idempotency.py tests/test_campaign_state.py tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_halt_parent.py tests/test_safety_layout_v2.py tests/test_reconciliation_scheduler.py tests/test_persistent_recovery_guard.py`
Result: **375 passed, 35 skipped** in 59.5 s. Log: `D:\jarvis-work\b6r1\pt\b\before.txt`.

**After** (HEAD a7ffec2): the same command with `--basetemp ...\bt-after`, plus `tests/test_state_protocol.py tests/test_state_writer.py tests/test_state_writer_linux.py tests/test_apparmor_profile_static.py`.
Result: **510 passed, 59 skipped** in 67.2 s. Log: `D:\jarvis-work\b6r1\pt\b\after.txt`.
- That is the 375 existing passes, unchanged, plus 135 new passes.
- The 24 new skips are the L/LR/clone tests, plus one W test that skips because Windows lacks SOCK_SEQPACKET.
- Failures: none before, none after.

**Additional after-only checks:**
- Repo-scanning tests: `tests/test_a3_bounded_execution.py tests/test_bootstrap_state_paths.py tests/test_deploy_runbook_sync.py tests/test_f115_clock.py tests/test_optional_deps_lazy_import.py tests/test_review_regressions.py tests/platform/test_b6_test_binding_scope.py tests/platform/core/test_deprecated_capabilities_p4.py tests/test_protected_state_registry.py` plus the interpreter-trace test files: **515 passed, 1 skipped**.
- `tests/test_fable_periph_interpreter_trace.py tests/test_interpreter_trace_exit_status.py tests/test_steps_2_5.py`: **158 passed**.
- `python -m tools.interpreter_trace .`: no finding in either new module.
- I did not run the full suite (shared memory limit). It is still owed on Windows and Linux.

Test-ID coverage:
- **W (passing):** B-T1, B-T2, B-T3 (unit and writer parts), B-T3b, B-T4, B-T5 (injected), B-T6, B-T7, B-T8, B-T9, B-T10, B-T11 (emulated), B-T12 (seams + AST), B-T13, B-T14, B-T15, B-T17, B-T19, B-T20 (W parts), B-T21, B-T22, B-T23, B-T25, B-T26 (pipe-only AST), B-T27 (a)-(d) with real threads, B-T29, B-T30.

**NOT RUN** (no Linux available: WSL2 cannot start on this host, and I touched no VM). All are in `tests/test_state_writer_linux.py`:
- **L (non-root Linux):**
  - `test_b_t3_real_seqpacket_cap_and_buffers`
  - `test_b_t12_real_peer_outside_the_sweep_unit_is_refused`
  - `test_b_t16_trip_lands_within_two_seconds_under_idle_flooding` (skips as root)
  - `test_b_t18_sigkill_mid_audit_append_then_restart` (skips as root)
  - `test_b_t20_real_listeners_at_wrong_paths_refused`
  - `test_b_t20_real_state_dir_wrong_mode_refused`
  - `test_b_t26_supervisor_forked_single_threaded_without_sqlite_fds`
  - `test_b_t26_verdict_rule_f8` (9 cases)
  - `test_b_t26_child_timeout_sigkilled_at_ten_seconds_and_reaped`
  - `test_b_t26_two_hundred_checks_under_load_then_kill_and_eof`
- **LR (root):** `test_b_t5_real_setresuid_peers`, `test_b_t24_reply_credentials_identify_the_responder`.
- **VM clone A only** (`JARVIS_B6R1_CLONE_A=1`, root, enrolled, writer socket started):
  - `test_b_t11_real_trip_on_clone_store` (placeholder; A27)
  - `test_b_t12b_cross_uid_positive_and_shell_negative` (A20b)
  - `test_b_t28_same_uid_cannot_enter_or_control_the_sweep_unit` (A20c)
- VM proof steps A14-A16 / A20b / A20c are owed by the VM proof agent.

Suggested Linux commands, run once as a normal user and once as root on a clean Linux clone:
`python3 -m pytest -q -p no:cacheprovider tests/test_state_writer_linux.py tests/test_state_writer.py tests/test_state_protocol.py tests/test_apparmor_profile_static.py`

Because none of the Linux code paths have run, these remain **unproven**: the sockets, pidfd, fork/supervisor, SO_PEERPIDFD and real SCM_CREDENTIALS. Writer authentication stays UNVERIFIED on every target (CQ-2).

## Notes for WP-C (client)
- Use `core.state_protocol`:
  - `encode_request(verb, args)` orders and validates the args, and refuses pre-dispatch with `ProtocolError(ERR_TOO_LARGE|ERR_MALFORMED)`; map that to `StateWriterRefused`.
  - `decode_reply(raw, rid)`, `recv_message`, `parse_credentials` (exactly one record, else `ERR_PEER` → `StateWriterUnauthenticated`), `ensure_buffers` and `exception_for(code, verb)` are the other pieces.
  - Map `ERR_AUTONOMY_RAISE` to `AutonomyViolation` yourself.
- The CQ-12 measure is `state_protocol.value_bytes(normalized)`: compact, ensure_ascii, no trailing newline. Byte count and SHA-256 are computed over those bytes. The ledger fingerprint is `idempotency.payload_hash(normalized)`. `truncate_text(text, frame_budget)` implements the 16368 + `…[truncated]` rule.
- TRIP caps are 500 / 100 (D2): truncate before sending. AUTONOMY_LOWER `by` is capped at 100. All other caps are in `FIELD_CHECKS`.
- Send `actor` explicitly. The writer adds the prefix; never add `jarvis-peer:` client-side.
- SAFETY_STATUS: `binding_detail` is null when the binding is verified. `db`/`witness` are `{"ok":false,"error":"<Type>: <msg>"}` on failure. `writer_latched` is a bool.
- Read results: AUDIT_READ_RECENT `rows` are dicts. In AUDIT_READ_BY_CORRELATION, `payload_json`/`reason` may be truncation objects (D5).
- SWEEP_PASS:
  - Refusals at the result level come back with `ok:true` and a `refused` code (`HALTED`, `HALTED_DURING_PASS`, `AUDIT`, `AUTONOMY`).
  - Peer and rate refusals come back with `ok:false` and `ERR_SWEEP_PEER` / `ERR_SWEEP_RATE`.
  - The `role` must be the literal `reconciliation_sweep`, `preflight_go` must be `true`, and `report_sha256` must be 64 lowercase hex.
- The writer refuses any peer uid other than the manifest `reader_uid`. Root tools must use `runuser -u jarvis`.

## Notes for WP-E (ops / runbook)
- WP-E mirrors (does not edit) `deploy/state/*` and `deploy/apparmor/jarvis-state`. Their byte-exact text is pinned by `tests/fixtures/state_units/` (B-T23) and by the 8.4 list inside `tests/test_apparmor_profile_static.py`.
- The `.gitattributes` in those directories keep them LF (D10).
- The writer prints these journal lines:
  - `STATE-WRITER-STARTUP-REFUSED <reason>` (exit 78)
  - `STATE-WRITER-FATAL <reason>` (exit 1)
  - `STATE-WRITER-REFUSAL ...`
  - `STATE-WRITER-INTERNAL verb=<V> <Type>: <msg>`
- Startup requires:
  - `JARVIS_STATE` to be a canonical absolute path to a directory `jarvis-state:jarvis-stateread 0710`;
  - `JARVIS_AUDIT_DB` / `JARVIS_AUTONOMY_DB` to be unset, empty, or exactly `<state>/jarvis_audit.db` / `<state>/jarvis_autonomy.db`;
  - the group `jarvis-stateread` to resolve via NSS.
- The writer reads `/proc/self/{fd,fdinfo,status,mountinfo}`, `/proc/<peer>/{cgroup,stat}`, `/proc/sys/kernel/{random/boot_id,yama/ptrace_scope}`, `/etc/{passwd,group,nsswitch.conf}`. All of these are in the 8.4 profile; the RQ-3 census still decides.
