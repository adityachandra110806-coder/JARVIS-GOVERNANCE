# REVIEW-B2: WP-B round 2 (b6r1/b-state-writer, `git diff a7ffec2 70f0740`)

Reviewer: independent, read-only (Claude, Opus). Date: 2026-12-11.
Inputs: REVIEW-B.md (round 1, PARTIAL), COUNCIL-b6r1-trip-sweeprole-r1-RULING.md Q1, RESULT-B.md "Review round 1", CONTRACT-B6-R1 r2.3 (sections 3.1-3.10, 3.4a, 6 WP-B B-T11/B-T28).
Tree read: worktree `D:\jarvis-work\b6r1\b` at `70f07403` (clean before and after). Nothing in the repo was changed.
Tests I ran (read-only, temp on D:): `python -m pytest -q -p no:cacheprovider tests/test_state_protocol.py tests/test_state_writer.py tests/test_state_writer_linux.py tests/test_apparmor_profile_static.py` on Windows: **153 passed, 25 skipped**. Linux, root and clone tests are still NOT RUN. I also ran two small scratch reproductions (below) against the real modules.

## VERDICT: PASS-WITH-FIXES

The code changes are correct and match the Council Q1 text. I found no weakening of any safety check. The two round-1 blockers are closed: F1 by the Council normalization, and F2 because B-T28 can no longer pass without testing anything.

Two newly edited **Linux tests are broken**. Both will fail loudly on Linux, so neither can pass vacuously. Both must be fixed before any Linux or VM evidence run. Each is a one-line or two-line test fix (N1, N2).

BLOCKING (for the Linux/VM evidence run, not for the code design): **N1, N2**.

## Checks

### (1) TRIP normalization against the Q1 ruling: PASS
- **Order.** `StateWriter.handle` (`core/state_writer.py:619-636`) runs these steps in order:
  1. `admit_peer`: peer uid and SCM_CREDENTIALS.
  2. `decode_request`: the 196608-byte frame cap, ASCII, canonical re-encode, envelope keys, 32-hex id, known verb.
  3. The socket check.
  4. `validate_args`: exact ordered keys; for TRIP, `_trip_string` checks the type only (`core/state_protocol.py:290-292, 327-331`).
  5. `replay.admit`.
  6. Only then `_v_trip` → `sp.normalize_trip_args` (`state_writer.py:701-711`).

  This is exactly "after validating the original frame, peer, socket, request ID, replay status, exact ordered keys and string types".
- **Character handling** (`normalize_trip_text`, `state_protocol.py:295-317`; checked byte-exact: the replacement literal is U+FFFD and `TRUNCATION_SUFFIX` is U+2026 + `[truncated]`, 12 characters):
  - A valid pair becomes its scalar; each unpaired surrogate becomes U+FFFD.
  - NUL becomes U+FFFD in `by` and is kept in `reason`.
  - Replacement happens before truncation.
  - Truncation keeps `limit - 12` characters and appends the suffix, so the limit is 500/100 including the suffix.
  - The `jarvis-peer:` prefix is added afterwards (`:708`).
  - Note: `json.loads` already joins escaped valid pairs, so on the writer side the pair branch only matters for client-side Python strings. It is harmless and correct.
- **Always trips.** An admitted TRIP always calls `KillSwitch.trip`; `TripPersistenceError` → `ok:true` with its result. If any other exception occurs inside `trip`, the reply is `ERR_INTERNAL` → client Uncertain. That path is unchanged from round 1 and acceptable, because `KillSwitch.trip` latches first.
- **Normalization never repairs the frame.** Uppercase `\uD800` escapes or any non-canonical bytes are still refused by the canonical re-encode check.
- **Over-cap frames** are still refused (`decode_request:480`, before any args are looked at).
- **Other verbs are unchanged.** Only the two TRIP rows of `VERB_OVERRIDES` changed. AUTONOMY_LOWER `by` is still refused above 100 characters. All `FIELD_CHECKS` are untouched.

### (2) B-T11 and the refusal test against the ruling text: PASS
- `test_b_t11_trip_normalizes_and_always_trips` (`tests/test_state_writer.py:1269-1290`) sends hand-built canonical frames through `StateWriter.handle` on the control path. It asserts in the test itself that each frame is canonical. Cases:
  - overlength;
  - lone surrogates in both fields;
  - a valid pair plus NUL in `by`;
  - NUL kept in `reason`;
  - exact limits 500/100;
  - one over (501/101);
  - 600 lone surrogates followed by truncation.

  Each case requires `TRIPPED` and checks the exact latch reason, the exact `updated_by = "jarvis-peer:" + normalized`, DB `TRIPPED`, witness `TRIPPED`, and the same epoch in DB, witness and reply.
- `test_b_t11_trip_still_refuses_invalid_requests_without_a_trip` (`:1312-1345`) covers wrong type (int and null), key order, extra key, non-canonical frame, over-cap frame (ERR_TOO_LARGE), wrong socket, wrong uid, missing credentials, and replay. It checks that `KillSwitch.trip` (stubbed) is never called, apart from the one admitted request.
- Every case in the ruling's B-T11 sentence is covered.

### (3) F2, B-T28 non-vacuous: PASS
`tests/test_state_writer_linux.py:493-540`:
- MainPID > 0.
- The probe must exit 0.
- Its JSON output is parsed and the probe uid must be non-zero.
- Exact errno names are required: cgroup ∈ {EACCES, EROFS, EPERM}, ptrace == EPERM, mem == EACCES. `OSError` is caught broadly and the errno name recorded.
- `ptrace.argtypes` are now declared.
- `systemctl --no-ask-password start` must fail with "Access denied" or "Interactive authentication required".
- A crash anywhere now fails the test.

### (4) F3, supervisor fd guard and `main()` order: PASS, with N1 and L3
- `StatusSupervisor.start` refuses if `open_sqlite_descriptors()` is non-empty (`state_writer.py:473-474`). An unreadable `/proc/self/fd` gives a non-empty marker, so it refuses.
- The hermetic `main()` tests (`tests/test_state_writer.py:1084-1151`) are real:
  - They record the order listeners → startup_checks → supervisor.start → AuditLog/AutonomyDial/IdempotencyLedger → timeouts → threads → supervisor.close.
  - Exit 78 builds nothing after startup_checks.
  - A supervisor failure gives exit 1 and builds no store.
- See L3 for a fail-open corner in the scan, and N1 for the broken Linux companion test.

### (5) F4, `swept:true` only on this pass's persisted heartbeat: PASS
- `_publish` re-reads `_HEARTBEAT_RESOURCE_KEY` through `cs_pub` inside the same `_LATCH_LOCK` hold and the same `try` (`state_writer.py:929-939`). It requires `payload["last_swept_at"] == now`; `write_heartbeat` stores the float `now` (`persistent_guards.py:513-516`), which round-trips exactly.
- A lost CAS, a failed `create`, or a read error all give `HALTED_DURING_PASS` with `heartbeat_at: null`.
- Two tests cover this (`:1174-1185`).
- INFO: a pass whose `now` exactly equals the time already stored (the wall clock did not advance between two passes at least 150 s apart) would be credited even if its own CAS was lost. This is negligible.

### (6) F5, AUDIT_READ_RECENT `rows_truncated`: safe; needs a contract addition (L5)
- The substitution is reply-only (`state_writer.py:742-761`, `_budget_reason :966-972`). Rows are dropped from the end of a `seq DESC` list, so the oldest go first. Stored rows are unchanged (tested, `:1189-1205`).
- This is not a safety change: the verb is read-only and nothing admissive consumes it.
- It is a **wire-shape change beyond contract r2.3**: §3.4 says `{"rows":[...]}`, and `reason` may now be an object. See L5.

### (7) F7, deadlines: PASS, with L4
- `serve_request` (`state_writer.py:598-617`) drops a reply only on the state socket, and only when the server-measured elapsed time is over the limit (10 s; SWEEP_PASS 300 s). The server's elapsed time is never longer than the client's, so the client has already given up at that point.
  - Writes → Uncertain.
  - Reads → Unavailable.
  - An effect already committed, such as a heartbeat, remains the truth.
- `serve_control` still calls `handle` directly and always replies (`:1061-1062`). Test: `:1234-1238`.
- `bound_store_timeouts` sets `busy_timeout=8000` on `audit.conn` and `ledger.conn`. Both are main-thread connections, which is correct because the state socket is served on the main thread (D1).
- The remaining 30 s waits are acceptable for R1. Only `jarvis-state` and root can open these stores, so contention means operator maintenance. TRIP and SAFETY_STATUS run on the control thread and never touch them. The disclosed bound is understated, though (L4).

### (8) Round-1 unreached items: done
- I read in full `tests/test_state_protocol.py`, `tests/test_apparmor_profile_static.py`, `tests/test_state_writer.py`, `tests/test_state_writer_linux.py` and `deploy/apparmor/jarvis-state`.
  - The AppArmor static test pins the exact 8.4 list. It detects exec-capable rules, abstractions, capability rules and unix `create`. Its negative control fails as intended.
- **Writer sweep body vs `run_one_sweep` after line 164** (`core/reconciliation_sweep.py:166-177` vs `state_writer.py:891-909`):
  - Same order: per-service reconcile, then `_save_failure_counts(cs, counts)`, then the heartbeat.
  - Same threshold (3) and same counter key (B-T25).
  - Same `results` / `persistent_failures` values.
  - Differences, all mandated by contract 3.8:
    - `now` is taken before the stores open, not after `RecoveryReservationStore`; contract (e) says the pass-start clock.
    - The heartbeat is written through `cs_pub`, after status check #2 (f) and under the (g) publication lock, not straight through `cs`.
    - Preflight is not run in the writer.
  - The constants match `core.mission_runner` / `persistent_guards` (B-T21).
- AuditLog oversize row: the oversize verb calls the ordinary `record_outcome` with the writer-prefixed actor; chain intact (B-T30).

### (9) Weakening: none found
- The only relaxed validation is TRIP `reason`/`by` content and length, exactly as ruled.
- No new verb, no removal path, and no `operator=True`.
- The AST guards (`test_no_halt_removal_or_raise_paths_in_writer_source`, B-T19 imports) still pass.
- The new private import `_HEARTBEAT_RESOURCE_KEY` comes from an already-allowed module.

## Findings

**N1 (MEDIUM, BLOCKING for the Linux run). B-T26 `test_b_t26_supervisor_forked_single_threaded_without_sqlite_fds` is broken.**
- Where: `tests/test_state_writer_linux.py:262`. An unindented copy of the new module-level line `from tests.test_state_writer import FakeAdmission, call, env, peer  # noqa: ...` was pasted inside the `textwrap.dedent(f"""...""")` child script, apparently by a replace-all edit.
- Effect: `dedent` then removes no indentation, and the child fails with `IndentationError: unexpected indent`. Reproduced: compiling the dedented script raises `IndentationError ... line 2`. On Linux the test fails at `returncode == 0`. This is the only real-kernel proof of "fork single-threaded with no SQLite fd".
- Fix: delete line 262. The module-level import at `:32` stays.

**N2 (MEDIUM, BLOCKING for the Linux run). B-T18 case `checkpoint_fsynced_before_db_commit` asserts the wrong thing before the restart append.**
- Where: `tests/test_state_writer_linux.py:218` (`assert restarted.verify_chain()["intact"] is True` right after `AuditLog(db)`). In this case the checkpoint holds seq 1 and the DB holds 0 rows.
- Effect: `AuditLog._verify_chain_locked` (`core/audit_log.py:659-664`) returns `intact: False`, "uncommitted checkpoint at seq 1: database ends at seq 0", until the next append resolves the orphan. Reproduced with the real AuditLog:
  - before the append: `{'intact': False, 'broken_at_seq': 1, 'reason': 'uncommitted checkpoint at seq 1: database ends at seq 0'}`;
  - after the append: `intact: True`.
- Fix: make the pre-append expectation depend on the case. For `checkpoint_fsynced_before_db_commit`, assert `intact is False` and `"uncommitted checkpoint at seq 1" in reason`. For `after_db_commit_before_reply`, assert `intact is True`. Keep the post-append `intact is True` for both.
- Residual to record (INFO, existing AuditLog behaviour, not a WP-B regression): after a writer crash mid-append, SWEEP_PASS step (d) refuses `AUDIT` until some client appends an audit row. While the daemon is idle, no heartbeat is credited, so recovery admission fails closed. Note it in RESULT-B and contract §9.2.

**L3 (LOW). `open_sqlite_descriptors` lets an fd through whenever `readlink` fails, and it misses deleted files.**
- Where: `core/state_writer.py:446-451`.
  - `except OSError: continue` skips any fd whose link cannot be read. If `readlink` failed with EACCES/EPERM, for example under an AppArmor or proc policy change, the scan would return `[]` and the supervisor would fork. That contradicts "an unreadable fd directory refuses".
  - A still-open but unlinked SQLite file reads as `/path/x.db (deleted)` and passes the `endswith` test.
- Fix:
  - `except FileNotFoundError: continue` (the fd closed in a race, including listdir's own fd);
  - `except OSError as exc: found.append(f"unreadable {name}: {exc}")`;
  - strip a trailing `" (deleted)"` before the suffix test.
  - Add both cases to `test_f3_open_sqlite_descriptor_scan`.
- This is defence in depth; the code order in `main()` already ensures no store exists at fork.

**L4 (LOW). The F7 residual understates the worst-case state-thread block.**
- Where: `AuditLog._append` (`core/audit_log.py:423-428`) retries `BEGIN IMMEDIATE` up to 6 times, and each attempt now waits up to 8 s. That is about 48 s plus the 30 s checkpoint flock, not "below 10 s". `IdempotencyLedger._open_with_retry` and `AutonomyDial`'s fresh connection still use 30 s.
- Outcome stays fail-safe: the reply is dropped, the client gets Uncertain or Unavailable, and TRIP and SAFETY_STATUS are unaffected.
- Fix: correct the residual text in RESULT-B and contract §9.2 ("an audit append can hold the state thread up to ≈ 6 × 8 s + 30 s flock under external lock contention, possible only during operator maintenance"). No code change required.

**L5 (LOW, contract). F5 changes the AUDIT_READ_RECENT reply beyond r2.3.**
- Needed contract §3.4 row text: "`AUDIT_READ_RECENT` … read-side budgeting as `AUDIT_READ_BY_CORRELATION`: a `reason` longer than 4096 characters is replaced **in the reply only** by `{"reason_truncated":true,"bytes":n,"sha256":<64-hex of the stored UTF-8 text>}`. If the reply would exceed 196608 bytes, rows are dropped from the end (oldest first, since the order is `seq DESC`) and `"rows_truncated": true` is set. Stored rows are never modified. Reply `{"rows":[...],"rows_truncated":bool}`."
- WP-C (morning report and API view) must accept an object-valued `reason` and the new key; add a C-test.
- This needs a contract note or Council acknowledgement, because the builder may not extend the wire format unilaterally.

**I6 (INFO, for WP-C).**
- `state_protocol.encode_request("TRIP", ...)` no longer caps TRIP text. A raw over-long TRIP that has not been normalized can exceed the 196608-byte frame and is then refused client-side. The client must therefore normalize before encoding, as C-T10 requires. Its local latch is set first, so safety holds either way.

**I7 (INFO). Items carried over from round 1, still open:**
- F6 B-T16 still uses a stub handler (recorded).
- F8, F9 and F10 are unchanged.
- B-T29 has dropped its TRIP rows; B-T11 now covers them.

## Deviation status after round 2
- D2 is superseded by Council Q1 and implemented correctly.
- D6 and D8 are resolved through F5 (needs L5) and F7 (needs the L4 text).
- Everything else stays as accepted in round 1.

---
Path: D:\jarvis-work\b6r1\REVIEW-B2.md
Verdict: PASS-WITH-FIXES
BLOCKING: N1 (B-T26 Linux test broken by a stray unindented import inside its child script, `tests/test_state_writer_linux.py:262`: delete the line); N2 (B-T18 case 1 wrongly asserts `intact` before the restart append, `tests/test_state_writer_linux.py:218`: expect "uncommitted checkpoint at seq 1" for that case). Both block only the Linux/VM evidence run; there are no code-level blockers.
