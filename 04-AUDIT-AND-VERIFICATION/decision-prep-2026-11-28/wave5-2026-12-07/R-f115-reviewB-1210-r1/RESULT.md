STATUS: FINAL - VERDICT: PASS-WITH-NITS (code, tests, mutations at c0a143e); section 5 Linux host evidence still PENDING, so the PR stays draft

# R-f115-reviewB-1210-r1: independent review B of F-115 (boot-bound deadline clock)

Reviewer: independent Claude reviewer B (not the implementer, not reviewer A, no Codex). Date: 2026-12-10. Read-only on the worktree.
Under review: `D:\jarvis-work\wave5-2026-12-07\wt-f115-clock`, `fix/f115-clock-boot-deadline`, `58f2f60` + `c0a143e` on base `2130c76` (#60).
Binding: COUNCIL-f115-impl-scope-1209-r1 (B1-B9, 4.1-4.3, section 5); design r1a; worker report W-f115-impl-1209-r1; LINUX-REPORT-P7.md.
I formed my view before reading review A. Review A was read afterwards; the overlap is noted under each item.

## 1. Scope
- 9 files, all under 01-CORE-ENGINE/: the 4 `core/f108_*` files, the new `tests/test_f115_clock.py`, 3 allowed F-108 test files, and `tests/test_bootstrap.py`.
- `test_bootstrap.py` is outside the ruling's section 2 list. The worker stopped and asked, as the ruling requires. The owner decision of 2026-12-09 is recorded in `JARVIS-OPEN-DECISIONS-2026-11-27.md:526` and in the worker report's follow-up. The edit is a 5-line `skipif(win32)` decorator; no assertion changed, and both cases pass on Linux (P7). Accepted.
- No protected file changed. No `journal_mode=WAL`. #57's region (`test_f108_proposal.py:207-224`) is untouched. `migrate_store_v2` has no caller. The spawn-boundary and F-108 test edits adapt seams only.

## 2. B1-B9 (read line by line)
- B1 OK. `sample()` is the only reader. On Linux, every read exception becomes `ClockUnavailable`: BOOTTIME, `open(boot_id, encoding="ascii")` (non-ASCII is included) and `readlink(ns/time)`. After that come one `\n` strip, a lowercase-UUID fullmatch, a `time:[N]` fullmatch and an int range check. There is no fallback. On NT: `GetTickCount64` with the sentinel IDs.
- B2 OK. FAKE is accepted only while the ContextVar seam is set. `launcher.CLOCK` defaults to None. Threads do not inherit the ContextVar in 3.12, so a leak could only fail closed.
- B3 OK. The fresh schema has NOT NULL + `CHECK(typeof)` and `user_version=2`. `deadline_wall` is written as 0.0 (T11).
- B4 OK. `s0` is sampled before `started` and before `Runtime()`. The `Fraction` floor, the bounds and the INT64 headroom are all present, and `wall_cap` keeps #60's expression.
- B5 OK. R1-R9 are present, with `type(v) is int`, `is True`, and exceptions counted as False.
- B6 OK. Every site is as ruled: parent start, admission, parent loop, the pre-spawn check before the nt branch, the after-spawn tuple equality under BEGIN IMMEDIATE, the wait `min`, the worker returning 2, and the fence.
- B7 OK by construction. Every release site keeps R9, the loop adds an AND, and the wait adds a `min`. T12 checks this on a grid.
- B8 OK. The migration below is atomic. B9 OK: signatures, environment names and callers are unchanged.

## 3. Adversarial hunt (angles different from review A)
- **Launcher/worker/parent concurrency.** These are separate processes, so each has its own latch. `BEGIN IMMEDIATE` serialises the launcher's after-spawn check against the parent's expiry UPDATE. The worker re-checks the clock on every poll, then the fence runs. The only remaining gap is the inherent fence-to-effect TOCTOU (pre-existing). No fail-open found.
- **N1 (new, non-blocking; fail-closed availability only).** `_Latch.observe()` takes the lock, but `sample()` is read *outside* it. When two threads share one latch, a thread holding an older tick can observe after a newer one. The process then latches closed for good, even though the clock is monotone. Demo `D:\jarvis-scratch\f115-revB\latch_race.py`: 4 threads on one FakeClock, `setswitchinterval(1e-6)`, **50/50 trials false-tripped**. Today's production callers are single-threaded per process, so the impact is nil. But a future threaded caller (or the long-lived continuous_cycle process, if it ever runs supervise in threads) would lose release until restart. `test_spawn_boundary_integration` shares one fake latch across the parent, launcher and worker threads; 20/20 reruns passed, but it carries a small flake risk. Fix later: sample inside the lock (`observe_sample(fn)`), or keep a high-water mark per thread.
- **Boot-ID source.** A read failure, a masked `/proc/sys`, a foreign-pidns `/proc` (no `/proc/self`), uppercase or `\n\n` all give ClockUnavailable, so all sites refuse. A kernel without CONFIG_TIME_NS (no `ns/time`) refuses everything. That is fail-closed; Ubuntu 24.04 (6.8) has it.
- **Time-namespace detection.** `readlink(/proc/self/ns/time)` reads the inode of the namespace the process *runs in*. A process that calls `unshare(CLONE_NEWTIME)` keeps its own namespace, but its children get the new one. So a worker in an offset namespace sees a different inode and R3 refuses. The script's (e) step tests both offset signs, including the extending (negative) direction, where only R3 can refuse. Inode reuse is out of scope.
- **SQLite migration atomicity.** `_connect` uses `isolation_level=None`, so there is no implicit COMMIT around DDL. Python 3.12 does not auto-commit ALTER, and SQLite's ALTER and `PRAGMA user_version` are transactional. The `BaseException` path rolls back. If `BEGIN EXCLUSIVE` itself fails (busy, 250 ms), nothing changes. My mutant O5 (no transaction) is killed by `t10[fail_at_update]`.
- **N2 (= review A N3).** `initialize_store` runs CREATE and then `user_version=2` in autocommit. A crash between them leaves a store that both `admit` and `migrate_store_v2` refuse. That is fail-closed; the operator recreates the store.
- **N3 (new test gap).** The ruling's B8 requires BEGIN EXCLUSIVE, but no test separates it from a deferred BEGIN (mutant O6 survives). Atomicity is the same either way. The difference is exclusion of concurrent readers and writers, which the runbook precondition (launcher stopped) covers. Suggest a test where a second connection holding a read transaction makes the migration refuse with no change.
- **N4 (new test gap).** `parent_boot_open` drops `start_tick <= now.tick` (O2 survives). The parent loop is not a release site, and the monotonic AND bounds it, so the impact is nil. Suggest one T6 line: `parent_boot_open` with tick < start returns False.
- **N5 (= review A N2).** The identity branch in `wait_seconds` is untested (O3 survives). It cannot be reached in production, and `min` with the civil value still bounds the wait.
- **Windows-dev residual (info).** On Windows the parent admits and then waits the full deadline (~36 s), because the launcher marks the row `uncertain` only if it runs. That is the intended design.

## 4. Tests (scratch `D:\jarvis-scratch\f115-revB\01-CORE-ENGINE`, `git archive c0a143e`, Windows, Python 3.12.10)
`python -m pytest -q tests/test_f115_clock.py tests/test_f108_proposal.py tests/test_f108_recovery_proposal.py tests/test_spawn_boundary_integration.py` -> **124 passed, 2 skipped** (Linux-only cases). No full suite was run, as instructed. WSL2 cannot start on this host (no virtualisation), so POSIX-only branches were covered through the tests' launcher harness (patched `os`/`Popen`), not a real kernel.

## 5. Mutations (`D:\jarvis-scratch\f115-revB\mutate.py`, one at a time, `-x`; the file hash is identical after the run)
| Mutant | Result | First killer |
|---|---|---|
| M2 drop time_ns compare | KILLED | t4_time_namespace_mismatch_refused[predicate] |
| M4 drop R9 | KILLED | t2_forward_wall_step_closes_release |
| M6 drop R7 latch | KILLED | t6_tick_below_start_and_decrease_latches |
| M8 fake id without seam | KILLED | t7[fake_row_without_seam] |
| M10 floor -> ceil | KILLED | t9_tick_conversion_floors_and_zero_refused |
| M11 drop INT64 overflow check | KILLED | t9_tick_conversion_floors_and_zero_refused |
| M14 launcher wait wall only | KILLED | t1[launcher_wait-back_2s] |
| M16 boot check after nt branch | KILLED | t4w[real_nt_adapter] (the emulated variant also asserts uncertain) |
| M21 migration skips -> uncertain | KILLED | t10_migration[migrate] |
| M24 fallback when ns/time missing | KILLED | t4_missing_ns_time_raises_clock_unavailable |
| M25 sample after Runtime() | KILLED | t5[parent_start_before_f109] |
| O1 parent_boot_open drops identity | KILLED | t3_reboot[parent_loop] |
| O2 parent_boot_open drops start<=tick | SURVIVED | none (N4) |
| O3 wait_seconds drops identity | SURVIVED | none (N5) |
| O4 admit skips user_version | KILLED | t10[unmigrated_store_refused] |
| O5 migration without a transaction | KILLED | t10[fail_at_update] |
| O6 BEGIN EXCLUSIVE -> BEGIN | SURVIVED | none (N3) |
| O7 R1 drops the now.tick type check | KILLED | t7[tick_real] |
All 11 ruled mutants I ran were killed (none are A's M1/M3/M7/M13/M15/M17/M23). Together with review A, ruled mutants M1-M4, M6-M8, M10, M11, M13-M17, M21 and M23-M25 have been re-killed independently. The 3 survivors are my own extra mutants, against branches that cannot be reached or that are covered by the runbook. They are not ruled mutants, so the 4.2 rule does not apply.

## 6. Section 5 host evidence: script delivered (not yet run)
`D:\jarvis-work\build\f115-host\host_evidence.sh` (POSIX sh, LF, no BOM; `sh -n` clean; the embedded Python parses; the helper subcommands were dry-run on Windows against c0a143e). Run it as root in a disposable 24.04 clone with the repo at `~/q/f115` and the venv at `~/q/venv-f115`:
- `sudo sh host_evidence.sh phase1` runs (a), (b) and (e), then sets up (c). Reboot the VM, then run `sudo sh host_evidence.sh phase2` to verify (c). `sudo sh host_evidence.sh suspend` runs (d), best effort: it uses `rtcwake -m freeze`; if the guest does not wake, resume it by hand; it records a GAP if the guest cannot suspend.
- (a): the real `core.f108_launcher` service, the real `supervise()` parent, and the worker the launcher spawns. A trace-only `sitecustomize` logs every `f108_clock.sample()` call with its pid, ppid and cmdline. The check requires all three roles, real `linux-boottime-ns-v1` samples, and boot_id/time_ns equal to `/proc`.
- (b): NTP off and `vboxadd-service` stopped, then the civil clock is stepped back 60 s while a real worker is live. The worker must exit rc=2 at the 12 s boot deadline. After that, the predicate, fence, worker and launcher are each refused while the old civil test alone would release. The clock is restored by an EXIT/INT trap and checked against a `/proc/uptime` reference.
- (e): `unshare --time --fork --boottime=+2` and `=-5`, covering the predicate, fence and real worker inside the namespace, plus the reverse direction.
- (c): the requested, launching and go rows have 3600 s deadlines. After the reboot, the real `launcher.serve()` restart path must spawn no Popen and no worker, all rows must end `uncertain`, and the same-key retry must not be fresh.
- JARVIS_* points at a scratch environment with a HALT file, so no effect is possible. Output goes to `~/q/out/f115-host-<phase>-<UTC>.txt` with PASS/FAIL/GAP lines and a SUMMARY line.

## 7. Verdict
PASS-WITH-NITS for the code at `c0a143e`. Scope is respected (the test_bootstrap edit is owner-sanctioned), B1-B9 hold, and I found no fail-open path. All 11 ruled mutants I ran were killed. N1 (latch race, availability only), N3 and N4 are new non-blocking items. Gate still open: ruling section 5 host evidence (a)-(e) must be run with the script above and PASS before the PR leaves draft; this review does not certify it. Second-person check: pending (Javed).
