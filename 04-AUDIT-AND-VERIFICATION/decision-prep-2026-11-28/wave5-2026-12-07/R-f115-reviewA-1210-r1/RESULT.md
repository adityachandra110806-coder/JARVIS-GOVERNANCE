STATUS: FINAL - VERDICT: PASS-WITH-NITS

# R-f115-reviewA-1210-r1: independent review A of F-115 (boot-bound deadline clock)

Reviewer: independent Claude reviewer A (not the implementer, no Codex). Date: 2026-12-10. Read-only on the worktree.
Under review: `D:\jarvis-work\wave5-2026-12-07\wt-f115-clock`, branch `fix/f115-clock-boot-deadline`, HEAD `c0a143e` (impl `58f2f60`, base `2130c76` = #60). Worktree clean at review time.
Binding: COUNCIL-f115-impl-scope-1209-r1 (B1-B9, 4.1-4.3, 5); design W-f115-clock-design-1208-r1a; worker report W-f115-impl-1209-r1 (+ owner-decision follow-up); LINUX-REPORT-P7.md.

## 1. Scope
- `git diff --stat 2130c76 c0a143e`: 9 files, all under 01-CORE-ENGINE/: `core/f108_clock.py` (new), `core/f108_supervision.py`, `core/f108_worker.py`, `core/f108_launcher.py`, `tests/test_f115_clock.py` (new), `tests/test_f108_proposal.py`, `tests/test_f108_recovery_proposal.py`, `tests/test_spawn_boundary_integration.py`, `tests/test_bootstrap.py`. Every file is on the ruling section 2 list, except `test_bootstrap.py`, which the owner sanctioned on 2026-12-09.
- No protected file: `security/scope_guard.py` lists no f108 or test file; mission_runner, bootstrap, route_entrypoint, continuous_cycle, registry, runbook, FINDINGS, CLAUDE.md and pytest.ini are untouched. No `journal_mode=WAL`.
- `test_f108_proposal.py:207-224` (#57's hunk) is untouched. The spawn-boundary edits only adapt seams; no assertion changed.
- `test_bootstrap.py` skip: +5 lines, a decorator only, `skipif(sys.platform == "win32")` with an R4 reason. `sys` is imported at module level (`:454`). The parametrized body and its assertions are unchanged. It weakens nothing on Linux, where LINUX-REPORT-P7 line 21 says the 2 cases PASS.
- Scope note (acceptable): `launch_one` became a seam wrapper around `_launch_one`, which holds the old body. This is within the spirit of "launch_one only".

## 2. B1-B9 (code read line by line)
- B1: `sample()` is the only clock reader. On Linux, any exception from BOOTTIME, boot_id or ns/time becomes `ClockUnavailable`; after that, the UUID fullmatch (one newline stripped), the `time:[N]` fullmatch and the int range `0..INT64_MAX` are checked. There is no fallback, and a non-Linux POSIX system raises. NT gives `nt-tick64-ms-v1`/`nt-unbound-v1`/`nt-none`. OK.
- B2: FAKE is allowed only while the ContextVar seam is set (`_clock_id_allowed`). `seam(None)` is a no-op. Production adapters never return FAKE. `launcher.CLOCK` defaults to None. OK.
- B3: the fresh schema has NOT NULL + `CHECK(typeof)='integer'` and `user_version=2`; `deadline_wall` is written as 0.0; `_connect` uses `mode=rw` (no accidental store creation). OK.
- B4: the sample is taken before `started` and before Runtime(); duration = `floor(Fraction(s)*TPS)`, bounded `1..86435*TPS`; `0<=tick<=INT64_MAX-duration`; the `wall_cap` expression matches #60. NaN/inf deadline gives InvalidDeadline. OK.
- B5: R1-R9 are in order, with exact `type(v) is int`, and any exception returns False (also `is True`). The latch is fed only after the identity checks pass, and a decrease latches the process closed. OK.
- B6: ClockUnavailable at parent start refuses before Runtime/F-109/preflight, with no row and no secret. `admit` validates the tuple and `user_version` BEFORE `token_bytes`/`os.open`. The parent loop needs monotonic AND `parent_boot_open`; failure falls into the existing expiry block (uncertain). The launcher pre-spawn `open_now` comes before the `os.name=="nt"` branch. After spawn, under BEGIN IMMEDIATE, it needs full tuple equality AND open, else ROLLBACK + killpg + uncertain. The wait is `min(civil, boot)` and a clock error gives 0. The worker loop returns 2 when not open. The fence raises UncertainDispatch. OK.
- B7 (PC5): every release site keeps R9 (old civil test) and only adds conjuncts. The parent loop and launcher wait only add an AND or a min. new_open => old_open holds by construction. OK.
- B8: `migrate_store_v2` runs in one BEGIN EXCLUSIVE: version==0 AND exact legacy column tuple, else refuse. It adds 7 nullable columns, sets active rows to uncertain, and sets user_version=2 before COMMIT; ROLLBACK on any BaseException (SQLite DDL and the PRAGMA are transactional). No legacy row gets clock fields, and old wall deadlines are never converted. There is no caller in core/tools (grep). OK.
- B9: the `supervise()` signature, zero-arg `assert_release()`, `JARVIS_F108_*` names and callers are unchanged. OK.

## 3. Fail-open hunt (all negative unless noted)
- Boot ID read failure, empty, uppercase or doubled newline: all give ClockUnavailable. A missing ns/time gives ClockUnavailable (M24 test).
- Time-namespace offsets: an `unshare --time` child gets a different `/proc/self/ns/time` inode, so R3 refuses. Inode reuse is out of scope (ruling section 7).
- Integer overflow: checked in make_deadline, validate_deadline and R1. A SQLite value beyond int64 would come back as REAL and fail `type is int`.
- Negative ticks: R1 refuses a negative row tick or now-tick; adapters refuse below 0.
- Windows: R4 refuses at every release site (`open_now` in launcher pre/after-spawn, worker and fence). `parent_boot_open` deliberately omits R4 only so the parent can admit and expire. Windows never releases.
- Check-vs-spawn race: pre-spawn check, then Popen, then a re-check under BEGIN IMMEDIATE with tuple equality, then `go`. The worker re-checks every poll and the fence re-checks. Only the inherent fence-to-effect TOCTOU remains (pre-existing; unchanged).
- Old aec1c87 readers on a v2 row see `deadline_wall=0.0` and refuse (T11).
- No fail-open path found.

## 4. Tests re-run (scratch copy `D:\jarvis-scratch\f115-revA\engine`, from c0a143e, Windows, Python 3.12)
`python -m pytest -q tests/test_f115_clock.py tests/test_f108_proposal.py tests/test_f108_recovery_proposal.py tests/test_spawn_boundary_integration.py`
-> `124 passed, 2 skipped` (skips: Linux-only real-adapter test; Linux-only pipe test). This matches the worker.
The full suite was NOT run by me, as instructed. The worker's run on c0a143e reports 2 failed (only the known F-122 `[AUX:]`/`[sub/AUX:]` strict-XPASS pair), 2201 passed, 19 skipped. Linux on 58f2f60: 2 failed, the same as base (F-138, F-122).

## 5. Mutations (runner `C:\Users\DELL\AppData\Local\Temp\claude\s\733922350444\scratchpad\revA_mut.py`, one at a time, `-x`, file restored after each; the hash check confirmed the scratch copy matches the worktree afterwards)
| Mutant | Result | First killer |
|---|---|---|
| M1 drop boot_id compare | KILLED | t3_reboot[pre_spawn] |
| M3 R8 `<` -> `<=` | KILLED | t8_deadline_boundaries |
| M7 isinstance | KILLED | t7[start_true] |
| M13 exception -> True | KILLED | t7[exception_is_closed] |
| M15 after-spawn skips tuple equality | KILLED | t7[tuple_rewritten_during_spawn] |
| M17 parent loop drops boot test | KILLED | t3_reboot[parent_loop] |
| M23 user_version after COMMIT | KILLED | t10[fail_at_user_version] |
| O1 parent_boot_open drops latch | KILLED | t6 |
| O2 migration skips column-set check | KILLED | t10[wrong_schema_refused] |
| O3 Linux boot_id format unchecked | KILLED | t4_missing_ns_time (adapter cases) |
| O4 admit skips user_version check | KILLED | t10[unmigrated_store_refused] |
| O6 wait_seconds error -> 86435 s | KILLED | t5[launcher_wait] |
| O8 parent_boot_open drops identity | KILLED | t3_reboot[parent_loop] |
| O9 Linux tick range unchecked | KILLED | t4_missing_ns_time (adapter cases) |
| O5 R2 `clock_id != now.clock_id` dropped | SURVIVED | none (see N1) |
| O7 wait_seconds identity check dropped | SURVIVED | none (see N2) |
All 7 named mutants I ran (M1, M3, M7, M13, M15, M17, M23) were KILLED. Both survivors are my own extra mutants, against defence-in-depth branches that cannot be reached in production (explained below). Neither is a ruled mutant (M1-M25), so the 4.2 "any surviving mutant = FAIL" rule does not apply.

## 6. Nits (non-blocking)
- N1 (test gap): no test isolates the R2 clock_id comparison. A row and a sample with different clock_ids but the same boot_id/time_ns is unreachable in production: NT pairs with the sentinel and R4, Linux with a UUID, and FAKE needs the seam. Suggest one T7 case: an NT_ID row against a LINUX sample with matching boot/ns, under a seam that sets clock_id.
- N2 (test gap): the identity mismatch branch in `wait_seconds` is untested. It can only be reached if boot/ns change inside one launcher process between the after-spawn check and the wait, which cannot happen. Even if it were reached, `min()` with the civil value bounds the wait.
- N3: `initialize_store` runs CREATE TABLE and then `PRAGMA user_version=2` in autocommit, so the two steps are not atomic. A crash between them leaves version 0 with v2 columns. Both `admit` (version) and `migrate_store_v2` (column set) then refuse: fail-closed, but the operator must recreate the store. Consider wrapping it in one transaction later.
- N4: the red-first evidence for T1/T3 on the base is a collection ImportError. It is backed by a behavioural probe log showing that the base releases in the T1/T3 scenarios. That is acceptable, but weaker than a behavioural red.
- N5 (process, not code): the ruling section 5 Linux HOST evidence (a)-(e) (three real processes, `date -s`, reboot, `unshare --time`, suspend gap) is not in LINUX-REPORT-P7. That report covers the hermetic suite on 58f2f60, not on c0a143e; the difference is only a win32 skip, so it has no effect on Linux. Section 5 requires this host evidence before the PR leaves draft. It belongs to review B's remit and does not block this review.

## 7. Verdict
PASS-WITH-NITS. Scope is respected, B1-B9 hold, and every clock anomaly, mismatch or malformed field refuses; none extends a deadline. Windows never releases. The migration never converts old wall deadlines. No fail-open path was found. Second-person check: pending (Javed).
