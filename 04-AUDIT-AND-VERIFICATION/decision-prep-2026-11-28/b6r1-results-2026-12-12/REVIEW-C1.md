# REVIEW-C1: early review of WP-C (finished part), branch `b6r1/c-client`

Reviewer: independent, read-only (Claude Opus 5.5 agent). Nothing changed in any repository or worktree.
Scope: `git diff e955839 0986fd1`, WP-C commits only: f94f0ac, 68e1747, 0986fd1. The cherry-picked WP-B commit
12f0b24 is excluded (its `state_protocol` helpers were read only where the client calls them).
Files: `security/scope_guard.py`, `security/protected_state_registry.py`, `core/state_client.py`,
`core/safety_reader.py`, `tests/conftest.py`, `tests/_r1_support.py`, `tests/test_state_client.py`,
`tests/test_safety_reader.py`. Line numbers below are at 0986fd1, relative to `01-CORE-ENGINE/`.
Spec: CONTRACT-B6-R1 r2.3, sections 1.4, 2 (W15/W16/W22), 3.1, 3.2 client part (CQ-2), 3.3, 3.4, 3.4a, 3.4b, 3.6, 3.7, 3.9,
WP-C, C-T list. Council: contract-r1 (CQ-2/CQ-5/CQ-9), trip-sweeprole-r1 (Q1/Q2). Builder notes: RESULT-C.md.
Absent wiring (bootstrap, mission_runner, route_entrypoint, sweep, f108, jarvis_platform, harnesses) is not reviewed.

## VERDICT: PASS-WITH-FIXES

The client and reader are carefully built and fail closed on every path I traced. No path admits work, clears
a latch, opens a protected store, or retries a write. Two places do not match normative contract text: section 3.9
(how an unauthenticated or EOF reply to a write is classified) and section 3.1 (client socket buffers). The full
hermetic suite has also not been re-run since the suite-wide autouse `conftest.py` was added. All three are small
and must be fixed or evidenced before merge.

## What was checked and holds

- **CQ-2 transport (`state_client.py:148-301`)**: `/run` pinned with `O_NOFOLLOW|O_DIRECTORY|O_CLOEXEC` and checked
  root-owned and not g/o-writable. `/run/jarvis-state` pinned the same way and `fstat` requires root:root 0755. The
  socket entry is `stat(dir_fd=fd, follow_symlinks=False)` and must be `S_ISSOCK`, `daemon_uid`:`jarvis`, 0660.
  `SO_PASSCRED` is set before `connect`. Connect uses the absolute path, not `/proc/self/fd`, as specified. The entry
  identity is re-checked relative to the pinned fd after connect. Every reply needs exactly one SOL_SOCKET/SCM_CREDENTIALS
  record of `struct ucred` size (`sp.parse_credentials`): zero, duplicate, short, long or foreign records, and `MSG_CTRUNC`,
  all fail. The ancillary buffer has room for exactly one record, so an extra one forces `MSG_CTRUNC`. uid must equal the
  manifest `daemon_uid` and gid the `store_gid`. An unknown writer identity (unreadable manifest) refuses every reply. The
  fd and the socket are closed on every path.
- **Correlation and freshness**: `decode_reply` does strict canonical ASCII decoding, requires the exact 5 keys and v=1,
  requires `id == expected_id`, and checks that the error code is known. SafetyReader uses a fresh `secrets.token_hex(16)`
  nonce, requires it echoed, enforces 2.0 s on the monotonic clock (transport deadline 2.0 plus a STALE check after
  return), and requires installation_id, manifest digest and protocol 2 to match the reader's own `load_binding()`.
- **Reply size**: `recvmsg(REPLY_CAP + 1, CMSG_SPACE(ucred))`, refused on `MSG_TRUNC` or `len > cap`. An empty record is
  treated as EOF, but see F-1 for the order of checks.
- **3.9**: no write is retried (one `exchange` per `call`). Reads raise Unavailable, which callers fail closed on: autonomy
  falls back to OBSERVE, `verify_chain` returns `{"intact": False, "reason": "state writer unavailable: <CODE>"}`, and
  ledger reads raise. `ERR_INTERNAL` maps to Uncertain for writes and Unavailable for reads (`sp.exception_for`).
- **3.4a**: pre-dispatch overflow raises `StateWriterRefused("TOO_LARGE:<field>")` before sending (C-T32 asserts
  `transport.sent == []`). `UNNORMALIZABLE` is handled. reason/error over 16384 keep 16368 characters plus the suffix,
  shortened further to fit the frame. CQ-12 oversize verbs are chosen only by the measured `value_bytes(normalize(x))`,
  carrying the full SHA-256 and `payload_hash(norm)`. An envelope-shaped ordinary result stays ordinary (tested). TRIP text
  goes through `sp.normalize_trip_args`, the same function the writer uses (Council Q1), and only after the local latch.
- **3.4b**: `IntentState(..)`, `ResumeAction(..)`, `LeaseOutcome(..)` and `AutonomyLevel[name]` return the real enum
  members, so `is` comparisons hold (tested). Exact key lists are checked for every result shape.
  `RemoteAutonomyDial` overrides every `AutonomyDial` method that opens SQLite (`current`, `set_level`, `request_raise`,
  `pending_requests`). The inherited `permits_*` and `check_execution` go through `current()`, which fails closed to OBSERVE.
- **1.4 / 3.6 (`safety_reader.py:203-239`)**: the order is latch, then local binding (protocol 2, overrides,
  `require_reader`), then writer status, then composition with the exact 3.6 detail strings, then **HALT locally and last**
  via `pin_directory(ANCHOR)` (default `SAME_AS_ROOT`) and `verified_flag(HALT)`, then the binding re-check. The HALT check
  runs even when the local binding or the writer failed. Any source latches. This mirrors `KillSwitch.status`
  (`safety.py` at 0986fd1).
- **3.7 trip (`safety_reader.py:265-316`)**: latches before anything else, then the bind check with `require_reader`
  (failure gives FAILED/binding). TRIP goes on a fresh control connection with the 5 s deadline. Confirmation needs a fresh
  `SAFETY_STATUS` with db.switch and witness.state both TRIPPED at the same epoch **and** the reply code TRIPPED. The latch is
  never cleared (tested).
- **S-9**: by reading the code, the only filesystem access is `pin_directory(ANCHOR)`, `current.anchor()` (the
  `/etc/jarvis` anchor), `halt_present()`, `binding.writable(halt.parent)`, and `os.stat` plus `binding.writable(db_path)`.
  There is no `store()`, `read_witness`, `db_inventory` or `_read_db` call, no KillSwitch method, and no subclassing.
  C-T29 (reader part) spies on all of them, including `KillSwitch.__init__`.
- **S-6 / F-5**: `r1_required()` follows the F-5 order exactly. When the probe is missing it returns before `load_binding`
  (no pin). An unknown protocol or an unreadable manifest raises `R1Undetermined`. `open_audit()` never constructs
  `AuditLog` and never creates a file. `switch_for_environment` returns a SafetyReader that is always halted for
  `R1_STATE_MISSING` and `R1_UNDETERMINED`, and builds `KillSwitch` only in legacy mode.
- **Lockstep (f94f0ac)**: `FORBIDDEN_RELATIVE` gains exactly 5 lines and `SOURCE_ARTIFACTS` exactly 5 matching
  `SourceArtifact` entries (state_protocol, state_writer, state_client, safety_reader, security/exec_verify). Both are
  additions only. The only other registry changes are the CQ-9 rationale text (classification stays UNRESOLVED, binding
  `$JARVIS_DATA/objections` recorded, wording matches the Council text) and the resolver docstring. The resolver code is
  unchanged. The existing `test_source_artifacts_match_forbidden_relative_exactly` enforces set equality.
- **Protected files**: `core/audit_log.py`, `autonomy.py`, `idempotency.py`, `safety.py`, `safety_binding.py` and
  `infrastructure/` are byte-identical between e955839 and 0986fd1 (`git diff --stat` is empty).

## Findings

### F-1 [MEDIUM, BLOCKING] An EOF or unauthenticated reply to a write is classified as Unauthenticated, not Uncertain (3.9), and EOF is reported as PEER
- `core/state_client.py:296-300`: `authenticate_reply` runs before the `if not data` EOF check. When the writer closes
  without replying (for example it crashed after committing), the record is empty and carries no credentials, so the
  result is `TransportError(PEER)`, not `EOF`.
- `core/state_client.py:417-418`: `PEER` always raises `StateWriterUnauthenticated`, including for write verbs.
  Section 3.9 says: "On timeout, EOF, malformed or unauthenticated reply: ... writes (...) raise
  `StateWriterUncertain`." `StateWriterUnauthenticated` is not a subclass of `StateWriterUncertain` (`state_protocol.py:119,127`).
  A write the writer may already have applied therefore reaches callers as a credential failure. SafetyReader also reports
  `state writer unavailable: PEER` where 3.6 has the `EOF` code.
- This is not fail-open: an exception is always raised. But the classification that drives "may have been applied, never
  retry, leaves UNKNOWN" is wrong for writes.
- **Fix**: in `exchange`, before `authenticate_reply`:
  `if not data and not ancdata and not (flags & (sp.MSG_TRUNC | sp.MSG_CTRUNC)): raise TransportError(EOF, "writer closed without a reply")`.
  In `call()`, replace line 418 with
  `raise (StateWriterUncertain if write else StateWriterUnauthenticated)(PEER, verb) from None`.
  A writer-sent `ERR_PEER` refusal (`exception_for`) has no effect and may stay Unauthenticated. Add tests: an empty
  reply with no ancdata gives code `EOF`; a write with bad credentials gives `StateWriterUncertain`.

### F-2 [MEDIUM, BLOCKING] The client does not set or verify SO_SNDBUF/SO_RCVBUF >= 2 x cap (3.1 "Both sides")
- `core/state_client.py:268-269`: the socket gets `SO_PASSCRED` only. `sp.ensure_buffers` exists (`state_protocol.py:607`)
  but is never called on the client. Section 3.1: "Both sides set `SO_SNDBUF`/`SO_RCVBUF` >= 2 x cap and verify with
  `getsockopt`." Without it, a request near the cap can fail `sendmsg` with EMSGSIZE. That is reported as Uncertain or
  Unavailable, so not fail-open, but it does not follow the normative text.
- **Fix**: call `sp.ensure_buffers(sock)` right after `sock = self.ops.socket()`, inside the existing CONNECT `try`, so
  that failure gives `TransportError(CONNECT)` with nothing sent. Give the test `FakeSock` a `getsockopt` and add one case
  where the buffer is too small and the result is `CONNECT` with `sent == []`.

### V-1 [BLOCKING, evidence only] Full hermetic suite not re-run after the suite-wide autouse conftest
- `tests/conftest.py` is autouse for every test under `tests/`, including `tests/platform/**` and the containment and
  import-hook tests. It imports `core.state_client`, which brings in `core.autonomy`, `core.idempotency` and
  `core.state_protocol`, and it deletes `JARVIS_STATE` from every test. RESULT-C reports only 4 files run after 0986fd1
  (210 passed, 1 skipped). The 68e1747 message reports 82 passed. The 7-set baseline was recorded only at e955839.
- **Fix**: run sets 1-7 at the WP-C tip and record the counts against the e955839 baseline (the known P1-T11 failure
  excepted).

### F-3 [LOW] A raw `ValueError` escapes `record_outcome` and `complete` for non-finite floats
- `normalize()` (`state_client.py:316-319`) accepts NaN and Infinity (default `json.dumps`), but `sp.value_bytes`
  (`allow_nan=False`) is then called outside any `try` at `state_client.py:577` (`record_outcome`) and `:707`
  (`RemoteIdempotencyLedger.complete`). The caller gets a bare `ValueError`, not a typed `StateWriterError`.
  `record_intent` and `lookup` with NaN instead give `StateWriterRefused("MALFORMED:payload is not JSON")` through encode.
  Legacy `AuditLog` would have stored `NaN`, so in R1 the post-dispatch OUTCOME is lost (the row stays UNKNOWN, which is
  honest).
- **Fix**: in `normalize()`, after the round trip, `json.dumps(out, allow_nan=False)`. Map the `ValueError` to
  `StateWriterRefused("UNNORMALIZABLE", "non-finite number")`, so INTENT is refused before dispatch with the same code.
  Disclose that a NaN result cannot be recorded in R1.

### F-4 [LOW] The `rows_truncated` flag is dropped, and is not type-checked in `read_by_correlation`
- `state_client.py:598-605`: `read_recent` validates `rows_truncated` and then discards it.
  `state_client.py:607-615`: `read_by_correlation` does not check that `rows_truncated` is a bool and also discards it.
  With exactly one id per call, `rows_truncated: true` means the list for that id is partial, and the morning report would
  render it as complete.
- **Fix**: require `type(result["rows_truncated"]) is bool` in `read_by_correlation`. Surface the flag, for example by
  returning a `list` subclass carrying `.rows_truncated`, or with a `read_by_correlation_ex` returning `(rows, truncated)`,
  so C-T17/C-T37 wiring can show "rows truncated".

### F-5 [LOW] The post-connect directory re-check is a tautology
- `state_client.py:277`: `self.ops.fstat(fd)` on the already-pinned fd always returns the same `(st_dev, st_ino)`.
  `connect` resolves the absolute path, so replacing `/run/jarvis-state` by rename between pin and connect is not detected.
  The entry re-stat at `:280` is relative to the old fd. The contract text prescribes exactly this re-fstat. The window is
  root-only (`/run` was checked as not g/o-writable) and the per-reply credentials stay authoritative, so the residual risk
  is low. The C-T9 case `run_after` tests a seam that cannot happen in reality.
- **Fix (recommended)**: also `os.lstat(self.run_dir)` (no follow) before and after connect and require its identity to
  equal `dir_id`. Add an `ops.lstat_path` seam and change the `run_after` case to exercise that seam.

### F-6 [LOW] Status fields `db.phase`, `db.switch` and `witness.state` are not validated
- `safety_reader.py:96-104` checks only `epoch` as an int. `_compose` (`:189-196`) treats any `switch` or `state` other
  than `TRIPPED` as armed. An authenticated writer is trusted, and this matches `KillSwitch`'s `== TRIPPED` semantics.
  Hardening it costs nothing.
- **Fix**: in `_parse_status`, when `ok`, require `switch in ("ARMED", "TRIPPED")`, `state in ("ARMED", "TRIPPED")`
  (use the `core.safety` constants) and `type(phase) is str`; otherwise raise `_Unavailable(MALFORMED)`.

### F-7 [LOW, test gap] Surrogate pair to scalar conversion is not exercised
- `tests/test_state_client.py:475`: `pair = "🚀"` is a literal single code point (file bytes `F0 9F 9A 80`), not two
  surrogate code points. The same applies at `tests/test_safety_reader.py:160`. C-T10 (Council Q1 text) requires
  "malformed text is normalized to the exact expected outbound values", and pair conversion is part of that rule.
- **Fix**: use `"\ud83d\ude80"` in both places and assert that the output is `"\U0001F680"`.

### F-8 [INFO] TRIP over a connection that never opened is reported as UNCERTAIN
- `safety_reader.py:290-294`: `StateWriterUnavailable(CONNECT|SOCKET_PATH)` (nothing delivered, per D-C2) falls into the
  generic branch and gives UNCERTAIN/writer. FAILED/writer would be more accurate, but UNCERTAIN is the conservative
  report and does not change behaviour (the latch is set and `TripPersistenceError` is raised). Optional alignment.

### F-9 [INFO] Seam versus probe
- `r1_required()` lstats `MANIFEST_PROBE` but parses `binding.ANCHOR/MANIFEST` through `load_binding()`. These are the same
  path in production. The contract says the seam also patches "the anchor used by `load_binding` in that call". This does
  not matter today because the patched probe never exists, so `load_binding` is not reached. Note it for the C-T31 Linux
  case.

## Deviations
- **D-C1 (conftest also deletes `JARVIS_STATE`)**: ACCEPT. It is needed for hermeticity: a developer shell or CI with
  `JARVIS_STATE` set would otherwise flip every test into R1. Tests that need R1 set it explicitly. This is subject to V-1.
- **D-C2 (CONNECT/SOCKET_PATH give Unavailable even for writes)**: ACCEPT. Verified that both codes are raised only
  before `send_message` (`state_client.py:234-285`), so nothing was delivered and "unavailable" is accurate. A connect
  *timeout* stays Uncertain, which is conservative.
- **D-C3 (TRIP outcome mapping)**: ACCEPT. Writer refusal gives FAILED/writer. Lost or unauthenticated reply gives
  UNCERTAIN/writer. A writer TRIPPED reply not confirmed by status gives `NO_DURABLE_HALT_CONFIRMED` with the CONFIRMED
  sinks downgraded to UNCERTAIN/confirmation. This matches 3.7. See F-8.

## Summary
- Path: `D:\jarvis-work\b6r1\REVIEW-C1.md`
- Verdict: **PASS-WITH-FIXES**
- BLOCKING: **F-1** (3.9: write with EOF or unauthenticated reply must be Uncertain; EOF misreported as PEER),
  **F-2** (3.1: client `ensure_buffers`), **V-1** (full hermetic suite at the WP-C tip with the autouse conftest).
- Non-blocking: F-3, F-4, F-5, F-6, F-7 (LOW); F-8, F-9 (INFO).
