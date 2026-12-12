# REVIEW-B: WP-B state writer (b6r1/b-state-writer, f2a1896..a7ffec2) -- PARTIAL

Reviewer: independent, read-only (Claude, Opus). Date: 2026-12-11.
Spec: CONTRACT-B6-R1 r2.1 sections 0, 1.4-1.5, 3, 6 WP-B, 8.4; Council r1/r2 rulings; RESULT-B D1-D12.
Status: **PARTIAL**. The review was stopped early because credits were running out. What was and was not checked is listed at the end.

## VERDICT (so far): PASS-WITH-FIXES

I found no verb that can arm the switch, raise autonomy, clear HALT, delete audit rows, or forge the server-side actor prefix. Peer admission follows the Council CQ-3 text step by step. The status supervisor follows S-1/F-2/F-8. The 3.8(g) publication step is correctly ordered against TRIP under `_LATCH_LOCK`, with a bounded wait. The unit files and the AppArmor profile match section 8.4 byte for byte.

None of the Linux, root (LR) or clone tests have run, so every kernel-level claim stays UNVERIFIED. This review did not run any tests either.

BLOCKING: F1 and F2.

## Findings

**F1 (HIGH, BLOCKING; this is D2). A TRIP whose `reason` or `by` is too long, or holds a lone surrogate, is refused with no durable trip.**
- Where: `core/state_protocol.py:282-286` (`VERB_OVERRIDES`: TRIP reason <= 500, by <= 100) and `:151-163` (`_str` raises ERR_TOO_LARGE / ERR_MALFORMED). These checks run in `core/state_writer.py:584` (`validate_args`) before `_v_trip` (`:658-665`) is reached.
- Effect: only the client's own process latches. Neither the DB nor the witness sink is written, so other processes (sweep, Night Shift, platform) never see a durable halt.
- Comparison: today's in-process `KillSwitch.trip` (`core/safety.py:440-443`) accepts any reason. That makes this a safety regression, not an acceptable fail-closed refusal. Fail-closed for TRIP means "halt anyway". It does not mean "refuse the halt".
- The contract text conflicts with itself. The 3.4 table says 500/100; the cap list says reason/error <= 16384 and actor/by <= 256. So D2 is a defensible reading, but the outcome is unsafe either way.
- Fix (recommended):
  1. In the writer, for TRIP only, never refuse because of the content of `reason` or `by`. If a value is too long, or holds a lone surrogate or NUL (in `by`), replace it with a truncated, sanitized form: `reason[:484] + "…[truncated]"` (keeps it <= 500 characters) and `by[:88] + "…[truncated]"`. Then call `KillSwitch.trip`.
  2. To do that, move TRIP's reason/by checks out of `validate_args`, or add a TRIP-specific lenient validator.
  3. Keep refusing envelope, key or type errors (ERR_MALFORMED). A request that cannot be parsed cannot be trusted as a TRIP.
  4. Add tests: a TRIP with a 600-character reason and with a lone-surrogate reason both give `TRIPPED`, and `updated_by` carries the truncated value.
  5. Also require WP-C to truncate client-side, with a C-test.
- This needs a Council/owner ruling, because it changes "the writer re-checks and refuses" (3.4a) for TRIP. Changing only the caps to 16384/256 is not enough: a longer value would still be refused.

**F2 (MEDIUM, BLOCKING for clone evidence). B-T28 can pass without testing anything.**
- Where: `tests/test_state_writer_linux.py:469-493`.
- The test only asserts that `"WROTE"`, `"ATTACHED"` and `"OPENED"` are absent from the probe's stdout. If the probe crashes, stdout is empty and the test passes. Ways it can crash:
  - `sudo` fails;
  - `open(.../mem)` raises anything other than PermissionError (only PermissionError is caught);
  - `ctypes` fails.
- `systemctl start` only checks `returncode != 0`, which any failure satisfies.
- Fix:
  1. Require `returncode == 0` from the probe.
  2. Parse its output as JSON and assert exact values: cgroup in {EACCES, EROFS, EPERM}, ptrace == EPERM, mem == EACCES (catch `OSError` broadly and record the errno name).
  3. Assert that the `systemctl start` stderr contains the polkit/access-denied text ("Access denied" or "Interactive authentication required").

**F3 (MEDIUM). No test checks the 3.10 startup order through `main()`.**
- Where: `core/state_writer.py:1127-1146`. The code order is correct.
- B-T26 (`tests/test_state_writer_linux.py:237-261`) checks thread count and SQLite fds in a standalone script, not in `main()`.
- The code itself enforces only the single-thread condition (`StatusSupervisor.start`, `:451`). Nothing enforces "no open SQLite fd at fork".
- Fix:
  - Add a hermetic test that monkeypatches `listeners_from_env`, `startup_checks`, `StatusSupervisor.start`, `AuditLog`, `AutonomyDial` and `IdempotencyLedger` to record call order. Assert that the supervisor starts before any store is constructed.
  - Optionally, have `StatusSupervisor.start` scan `/proc/self/fd` and refuse if any link ends in `.db`, `-wal` or `-shm`.

**F4 (LOW). SWEEP_PASS reports `swept:true` even when the heartbeat CAS was lost.**
- Where: `core/state_writer.py:875-878`. `write_heartbeat` (`infrastructure/persistent_guards.py:515-523`) ignores a `None` result from `transition`.
- This is inherited behaviour, and in R1 no other writer exists. Even so, `heartbeat_at` can be claimed without a committed row.
- Fix: in `_publish`, re-read the heartbeat row with `cs_pub.read` after the write and require `last_swept_at == now`. Otherwise reply `HALTED_DURING_PASS`. Alternatively, record this as a residual.

**F5 (LOW; this is D6). AUDIT_READ_RECENT has no read-side budget.**
- Where: `core/state_writer.py:696-702`.
- Each `reason` can be up to 16384 characters, and `ensure_ascii` can expand that up to 6 times. Even modest `limit` values can then exceed 196608 bytes and give ERR_REPLY_TOO_LARGE. The morning report and API view would become unavailable; this fails closed but is an availability loss.
- Fix: apply the same `reason_truncated` substitution used by AUDIT_READ_BY_CORRELATION, and drop rows from the end with `rows_truncated`. This needs a contract note.

**F6 (LOW). Some hermetic tests are weaker than their B-T IDs claim.**
- B-T26 "hammers SAFETY_STATUS" but actually calls `encode_reply` (`tests/test_state_writer_linux.py:311-313`). Fix: call `writer._v_safety_status` against an emulated store.
- B-T18 kills the writer *after* `_append_checkpoint` (`:169-174`), which is after the row commit, so "mid-append" is never exercised. Fix: also kill before the commit (patch inside `record_intent`, before COMMIT) and assert the chain is intact and the row count is unchanged.
- B-T16 uses a stub handler (`:111-113`), so the real TRIP sink latency is not measured. Acceptable for transport priority; record it.
- B-T26 timeout reaping uses `os.waitpid(-1, WNOHANG)` (`:301-302`). This is flaky if other tests leave children; use the specific pid.

**F7 (LOW; this is D8). The per-request deadline is not enforced on the server.**
- A handler blocked on SQLite (`AuditLog`/`IdempotencyLedger` use a 30 s busy timeout) blocks the state thread for longer than 10 s. The client does see `StateWriterUncertain`.
- Accept as disclosed, or set `PRAGMA busy_timeout` <= 8000 on the writer's store connections.

**F8 (INFO). Ledger terminal rows can be rewritten.**
- LEDGER_COMPLETE, LEDGER_COMPLETE_OVERSIZE and LEDGER_FAIL can change an already-completed row: a new `result_hash`, or COMPLETED -> FAILED for `side_effect_free=1` or with a matching lease. This is today's `IdempotencyLedger` semantics (R-9 disclosed), not a WP-B regression.
- Council may want an `AND state='in_flight'` guard in R1 later. That would be a semantics change outside WP-B.

**F9 (INFO). AppArmor census items (RQ-3).**
- Debian Python startup reads paths the profile does not allow: `/etc/python3.12/sitecustomize.py`, `/usr/lib/python3/dist-packages/`, `/usr/local/lib/python3.12/`.
- NSS (`grp.getgrnam`) may try an AF_UNIX stream `create` toward nscd or systemd-userdb. The profile correctly denies it, and the `files` source should resolve the group first.
- Both should appear as denials in the complain-mode census. Do not add a unix `create` rule.

**F10 (INFO). Possible unit hardening (needs a contract change, not WP-B).**
- Candidates: `ProtectClock`, `ProtectHostname`, `ProtectKernelLogs`, `RestrictRealtime`, and `SystemCallFilter=@system-service`.
- Do not add `ProtectProc=invisible` or `ProcSubset=pid`. They would break the `/proc/<peer>/cgroup` and `ptrace_scope` reads.

## Deviations: what I recommend
- **D1** (state socket served on the main thread): ACCEPT. `IdempotencyLedger` uses one connection that only its creating thread may use, and the startup order is still satisfied. A side effect is that SIGTERM handling waits during a SWEEP_PASS of up to 300 s; systemd's stop timeout bounds this, with the same effect as killing today's sweep.
- **D2**: see F1. REJECT the plain refusal behaviour.
- **D3-D7, D9-D12**: ACCEPT. D7 (keeping stdio fds) is fine. D9 is stricter than the contract. D10's `.gitattributes` files are fine.
- **D8**: see F7.

## Checks completed
- (1) Closed verb set and append/lower-only rules. All 17 verbs map 1:1 to owner-side calls. AUTONOMY_LOWER passes `operator=False`. No verb removes or clears anything (AST test exists).
  - The `jarvis-peer:` / `jarvis-peer-oversize:` prefixes are applied server-side and cannot be forged: an ordinary actor always starts with `jarvis-peer:`, and the 12th character differs between the two prefixes.
  - Correlation IDs chosen by the caller remain the caller's claim (CQ-6).
- (2) Peer admission:
  - SO_PEERCRED uid must equal `reader_uid` and must not be 0. Exactly one SCM_CREDENTIALS record is required, with a uid matching.
  - pidfd steps (a)-(h) are in CQ-3 order: poll before and after the cgroup read, fdinfo `Pid` read twice, starttime read, `ptrace_scope` >= 1.
  - (h) admits one pass per (pid, starttime) and spaces passes >= 150 s apart on the monotonic clock. A pass counts as accepted once admission succeeds.
  - No signal probe.
- (3) Framing:
  - Strict canonical re-encode check. Duplicate keys, NaN and -0 are rejected. ASCII is checked on wire bytes only.
  - Lone surrogates are rejected everywhere; NUL is rejected in identifier fields.
  - Size caps: 196608 request/reply, 131072 value, 16384 text. MSG_TRUNC/MSG_CTRUNC are refused.
  - Replay window of 4096 ids; rate buckets; control-connection limit of 64 with oldest-connection eviction.
- (4) Supervisor:
  - Forked after the startup checks and before any store or thread. Uses two `os.pipe()` pairs.
  - Each check runs in a fresh child. A timed-out child is SIGKILLed and always reaped.
  - "Armed" requires exactly one byte `0` and exit status 0.
  - EOF, timeout or a malformed answer from the supervisor makes the writer fatal: SWEEP_PASS gets `HALTED` and the writer exits 1. A stale-byte read cannot happen because the writer is fatal after any timeout.
- (5) Publication:
  - Under `_LATCH_LOCK` (2 s acquire): re-check the latch, then an in-process HALT read, then the heartbeat. `cs_pub` uses `busy_timeout=500`.
  - TRIP holds the lock for its whole run, so the two are mutually ordered.
  - B-T27 (a)-(d) cover these cases with real threads.
- (6) CQ-12:
  - `bytes` must be > 131072; the digest must be 64-hex and the fingerprint 32-hex.
  - `_COMPLETE_SQL` is identical to `idempotency.py:325-330`; the ledger uses autocommit (`isolation_level=None`), so the UPDATE commits.
  - Stale-lease behaviour is tested. Read-side truncation leaves stored rows unchanged.
- (7) Units and AppArmor match 8.4 exactly:
  - The profile has no unix `create` rule, has `signal (receive) peer=unconfined`, and has the `audit deny /** x` tripwire.
  - Signals between the supervisor and its children are limited to kill within `jarvis-state`.
  - `.gitattributes` keeps the files LF.
- (9) Linux tests are correctly skipped by OS, root status and the `JARVIS_B6R1_CLONE_A` gate (see F2 and F6 for weak ones).

## Not reached
- Line-by-line reading of `tests/test_state_protocol.py`, `tests/test_apparmor_profile_static.py`, and `tests/test_state_writer.py` lines 140-400 and 640-825 (B-T2..B-T11, B-T19..B-T25 bodies).
- Fidelity of `run_one_sweep` after line 164 (failure-count save and heartbeat) against the writer's copy.
- `AuditLog` internals for the oversize row.
- Running any test.
- Re-checking the Council r1/r2 ruling files beyond the CQ texts quoted in the contract.

---
Path: D:\jarvis-work\b6r1\REVIEW-B.md
Verdict: PASS-WITH-FIXES (PARTIAL)
BLOCKING: F1 (TRIP refused for an over-cap or invalid reason/by: the writer should truncate and still trip; needs a Council/owner ruling plus a WP-C truncation test), F2 (B-T28 can pass without testing anything).
