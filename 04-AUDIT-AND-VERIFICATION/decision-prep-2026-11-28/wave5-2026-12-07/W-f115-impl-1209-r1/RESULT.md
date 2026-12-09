STATUS: PARTIAL - code, tests and mutations meet the ruling, but the Windows suite gate cannot pass: two tests in tests/test_bootstrap.py (a file outside the allowed set) fail on Windows because of behaviour the design requires (R4: Windows never releases). Needs a Council ruling (section 7).

# W-f115-impl-1209-r1: F-115 clock-only implementation (worker report)

Worker: Claude implementation worker (no Codex). Date: 2026-12-09.
Authority: owner decision "F-115: implement" (Aditya, 2026-12-08); scope `COUNCIL-f115-impl-scope-1209-r1/RESULT.md` (binding); design `W-f115-clock-design-1208-r1a/RESULT.md` plus `COUNCIL-f115-clock-design-review-1208-r1/RESULT.md`.
No push, no PR, no Linux/VM work, no VirtualBox VM touched.

## 1. Commit
- Branch `fix/f115-clock-boot-deadline` in `D:\jarvis-work\wave5-2026-12-07\wt-f115-clock`, LOCAL ONLY.
- Commit **`58f2f60b00c411f87013a8b55e8390cf75ef6759`**, parent `2130c76` (#60). Message from file `D:\jarvis-scratch\f115-commit-msg.txt`; it ends with the `Co-Authored-By: Claude Opus 5.5` line and carries the Decision lines from ruling section 6.
- Working tree is clean after the commit.

## 2. Files changed (all under 01-CORE-ENGINE/, all on the ruling's allowed list; no protected file touched)
| File | Change |
|---|---|
| `core/f108_clock.py` (new, 398 lines) | `ClockSample`, `ClockUnavailable`, `InvalidDeadline`, `DeadlineTuple`; Linux adapter (BOOTTIME, boot_id lowercase UUID with one newline stripped, `os.readlink("/proc/self/ns/time")`, any error -> `ClockUnavailable`); Windows adapter (`GetTickCount64`, `nt-unbound-v1`, `nt-none`); TEST-ONLY `FakeClock` + `seam()` ContextVar; `release_open` (R1-R9; exceptions -> False); per-process `_Latch` (on a fake clock, the latch belongs to the fake instance); `duration_ticks` (exact `Fraction`, floor); `make_deadline`/`validate_deadline`; helpers `open_now`, `parent_boot_open` (no R4, so a Windows parent admits and expires), `wait_seconds` (min(civil, boot) seconds, microsecond floor, error -> 0). Constants `SUPPORTED`, `TPS`, `INT64_MAX`, `MAX_DURATION_TICKS = 86435*TPS`. |
| `core/f108_supervision.py` | Wall seam `:30-38` removed. `initialize_store`: fresh v2 schema (seven NOT NULL columns, `CHECK(typeof(x)='integer')`, `PRAGMA user_version=2`). New `migrate_store_v2` (one `BEGIN EXCLUSIVE`; legacy v0 + exact column set or refuse; seven nullable columns; requested/launching/go -> uncertain; `user_version=2` inside the transaction). Supporting module constants `STORE_VERSION`, `LEGACY_COLUMNS`, static `_V2_ADD_COLUMNS`, class `StoreVersionError`. `admit(..., deadline: DeadlineTuple)`: validates the tuple and `user_version==2` before the secret is created; writes `deadline_wall=0.0`. `assert_release` body only (zero-arg kept). `supervise`: one sample inserted before `started` (refusal `{"status":"refused","dispatched":False,"reason":"deadline clock unavailable"}`, before Runtime()/F-109); tuple built at the old `:227` expression; loop = monotonic AND `parent_boot_open`; typed refusals mapped to `{"status":"refused","dispatched":False,"reason":"F-115 admission refused: <Type>"}`. #60's `Runtime()` block is byte-identical. No `journal_mode` change. |
| `core/f108_worker.py` | Import line; `_work` wait loop uses `f108_clock.open_now` (not open or error -> `return 2`); `work(..., clock=)` replaces `now_wall=`. |
| `core/f108_launcher.py` | Import, `CLOCK = None` seam attribute, and `launch_one`: the seam wrapper calls `_launch_one`, which holds the old `launch_one` body. The boot check stays before the `os.name=="nt"` branch. After spawn, under BEGIN IMMEDIATE, the code needs tuple equality AND open; otherwise ROLLBACK, killpg, uncertain. The wait is `f108_clock.wait_seconds`. Old lines `:171-195` are byte-identical (see the note in section 7). |
| `tests/test_f115_clock.py` (new) | All binding test names (section 4). |
| `tests/test_f108_proposal.py` | Only admit callers and clock seams (hunks at old `:18,160-166,243-249,288,354-361`). `late_spawn` keeps one shared clock (wall and tick move together). `:207-224` (#57) untouched. |
| `tests/test_f108_recovery_proposal.py` | `admitted()` helper, the `now_wall` seams (`:107,125,145` -> `clock=FakeClock(wall=...)`), child-script callers, and the concurrent-admission caller. The F-116 test is rewritten per r1a section 7: the patched `time.time` is 60 s later, so the test proves that only the fake wall is read. `test_pre_release_cancel...` admits with the REAL clock because the real worker process reads the real clock. |
| `tests/test_spawn_boundary_integration.py` | Seam-only adaptation, because `test_cli_real_supervision_handoff_codes[4..8]` failed on the candidate on Windows (nt sentinel). One shared FakeClock goes to the parent (`seam`), the launcher (`CLOCK`) and the worker (`clock=`). No assertion was changed. `test_cycle_uncertainty_fences_retry_and_next_step` was not touched (it still passed). On Windows it now reaches `uncertain` through the launcher's R4 refusal, not through the capped tool. |

Not touched: `core/mission_runner.py`, `core/bootstrap.py`, `security/*`, `route_entrypoint.py`, `continuous_cycle.py`, runbook, FINDINGS.md, CLAUDE.md, pytest.ini, and CI.

## 3. Red-first evidence (T1, T3)
**Base `2130c76` with `test_f115_clock.py` applied alone** (copied in, run, removed; base tree status clean afterwards). Command: `python -m pytest -q -p no:cacheprovider tests/test_f115_clock.py -k "t1_ or t3_"`. Raw output (`D:\jarvis-scratch\f115-redfirst-base.log`):
```
ERROR collecting tests/test_f115_clock.py
tests\test_f115_clock.py:25: in <module>
    from core import f108_clock as clk
E   ImportError: cannot import name 'f108_clock' from 'core'
1 error in 0.35s
exit=2
```
Result: FAIL. The failure mode is a collection ImportError, because the clock module does not exist on the base. **Behavioural red probe (extra)**: `D:\jarvis-scratch\f115-redprobe.py` was run against the base launcher with a fake wall (`D:\jarvis-scratch\f115-redprobe-base.log`):
```
T1 back 2 s (boot +6 s): base launcher spawned worker = True (wall +4.0 s vs cap +5.0 s)
T1 back 6.5 s (boot +6 s): base launcher spawned worker = True (wall -0.5 s vs cap +5.0 s)
T3 pre-reboot row after restart (no boot id in base): base launcher spawned worker = True (wall +1.0 s vs cap +5.0 s)
BASE RELEASES IN F-115 SCENARIOS: True
```
**Candidate `58f2f60`**: all T1 (15 cases), T3 (5 sites + restart) PASS. The new and adapted F-108 files give: `124 passed, 2 skipped` (the skips are `test_linux_adapter_reads_real_clock`, Linux-only, and the existing `test_pipe_holding_descendant...`, Linux-only).

## 4. Tests written (names binding, from ruling 4.1)
`test_t1_backward_wall_step_refused_at_every_site` (sites pre_spawn, after_spawn during a blocked fake Popen, worker_wait, fence, launcher_wait x steps -2 s, -6.5 s, -6.5/+6.7 s; afterwards no marker, row uncertain, retry escalated; the launcher wait equals min(boot 4.0 s, civil)), `test_t2_forward_wall_step_closes_release`, `test_t3_reboot_boot_id_change_refused` (+ parent_loop), `test_t3_launcher_restart_old_boot_rows_end_uncertain`, `test_t4_time_namespace_mismatch_refused`, `test_t4_missing_ns_time_raises_clock_unavailable`, `test_t4w_windows_sentinel_row_ends_uncertain_without_popen` (real_nt_adapter on nt; emulated_nt_sample on every OS, which patches only the `launcher.os` module attribute; both include the same-key retry `escalated`), `test_t5_clock_unavailable_at_every_site` (includes parent_start_before_f109: with a working clock, the control shows the AUDIT_DB_BLANK refusal; with a failing clock, the clock refusal wins and `Runtime()` is never constructed), `test_t6_tick_below_start_and_decrease_latches`, `test_t7_malformed_fields_refused` (all ruled cases plus baseline_open, exception_is_closed, admit_refuses_before_secret and tuple_rewritten_during_spawn), `test_t8_deadline_boundaries`, `test_t9_tick_conversion_floors_and_zero_refused` (ns and ms, 0-tick admission refused with no row and no secret, INT64/MAX bounds, microsecond floor of the wait), `test_t10_migration` (migrate, rerun_refused, wrong_schema_refused, fail_at_update, fail_at_user_version, unmigrated_store_refused), `test_t11_aec1c87_expressions_refuse_v2_row`, `test_t12_new_open_implies_old_open_grid` (41x33 grid; also new_wait <= old_wait; checked to be non-vacuous), `test_t13_late_go_refused_by_worker_or_fence`, and `test_linux_adapter_reads_real_clock` (skipped off Linux).

## 5. Mutation table (scratch copy `D:\jarvis-scratch\f115-mut\engine`, runner `run_mutants.py`, one mutant at a time, pristine file restored after each; the worktree was never mutated)
Each mutant ran against test_f115_clock + test_f108_proposal + test_f108_recovery_proposal + test_spawn_boundary_integration. M6/M10/M11/M12 were split into a/b sub-mutants so that both enforcement points are covered.

| Mutant | Mutation | Killing test(s) | Result |
|---|---|---|---|
| M1 | drop boot_id compare (R3) | t3_reboot[pre_spawn, after_spawn, worker_wait, ...] (5) | KILLED |
| M2 | drop time_ns compare | t4_time_namespace_mismatch[predicate, pre_spawn, fence] | KILLED |
| M3 | R8 `<` -> `<=` | t8_deadline_boundaries, t13[worker], t13[fence] | KILLED |
| M4 | drop R9 | t2_forward, t8, t12_grid, ... (5) | KILLED |
| M5 | drop R6 | t6 | KILLED |
| M6a | drop R7 latch test | t6 | KILLED |
| M6b | reset R7 latch (fresh latch per call) | t6 | KILLED |
| M7 | `type(v) is int` -> `isinstance` | t7[start_true], t7[duration_true] | KILLED |
| M8 | accept test-fake-v1 with no seam | t7[fake_row_without_seam], + 7 F-108 tests | KILLED |
| M9 | drop R4 sentinel refusal | t4w[real_nt_adapter], t4w[emulated_nt_sample], t7[nt_sentinel] | KILLED |
| M10a | floor -> round | t9 | KILLED |
| M10b | floor -> ceil | t9 | KILLED |
| M11a | drop INT64 overflow check (make_deadline) | t9 | KILLED |
| M11b | drop INT64 range check (release_open R1) | t7[int64_overflow] | KILLED |
| M12a | drop MAX_DURATION_TICKS (make_deadline) | t9 | KILLED |
| M12b | drop MAX_DURATION_TICKS (release_open R5) | t7[over_max_duration] | KILLED |
| M13 | release_open exception -> True | t7[exception_is_closed] | KILLED |
| M14 | launcher wait uses only the wall value | t1[launcher_wait-back_2s], t1[launcher_wait-back_6_5s], t5[launcher_wait] | KILLED |
| M15 | after-spawn skips tuple equality | t7[tuple_rewritten_during_spawn] | KILLED |
| M16 | boot check moved after the nt branch | t4w[real_nt_adapter], t4w[emulated_nt_sample] | KILLED |
| M17 | parent loop drops the boot test | t3_reboot[parent_loop], t5[parent_loop] | KILLED |
| M18 | assert_release ignores the clock | t1[fence-*] (3), + 7 more (10) | KILLED |
| M19 | worker wait uses only wall time | t1[worker_wait-*] (3), + 5 more (8) | KILLED |
| M20 | deadline_wall written as the real wall | t11 | KILLED |
| M21 | migration skips the -> uncertain UPDATE | t10[migrate], t10[rerun_refused], t10[fail_at_update] | KILLED |
| M22 | migration writes clock fields into legacy rows | t10[migrate], t10[rerun_refused] | KILLED |
| M23 | migration sets user_version after COMMIT | t10[fail_at_user_version] | KILLED |
| M24 | monotonic fallback when /proc/self/ns/time is missing | t4_missing_ns_time | KILLED |
| M25 | clock sample moved after Runtime() | t5[parent_start_before_f109] | KILLED |

**Survivors: none** (29/29 killed). Full table with pytest summaries: `D:\jarvis-scratch\f115-mut\table.md`; log: `D:\jarvis-scratch\f115-mut\run.log`. Note: the M9 and M16 kills through `real_nt_adapter` happen on Windows only. The `emulated_nt_sample` and T7 kills are platform-independent.

## 6. Full hermetic suite, Windows (same host, same day; Python 3.12.10, pytest 9.1.1)
Command from 01-CORE-ENGINE: `python -m pytest -q -p no:cacheprovider --basetemp=<D:\jarvis-scratch\...>`
| Tree | Result | Failures |
|---|---|---|
| Base `2130c76` (detached worktree `D:\jarvis-scratch\f115-base`, removed afterwards) | `2 failed, 2124 passed, 16 skipped, 21 deselected, 26 xfailed` | `test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`: F-122 strict XPASS (known) |
| Candidate `58f2f60` (tree identical to the commit) | `4 failed, 2201 passed, 17 skipped, 21 deselected, 26 xfailed` | the same two F-122 cases, **plus** `test_bootstrap.py::test_f109_released_worker_blank_audit_orderings[publication_first]` (`assert 2 == 0`, `:1081`) and `[deadline_first]` (`assert 2 == 9`, `:1087`) |

Logs: `D:\jarvis-scratch\f115-base-suite.log`, `D:\jarvis-scratch\f115-cand-suite.log`. The F-116 test `test_post_side_effect_crash_is_uncertain` passed on both runs (no flake seen; this does not close F-116).

## 7. BLOCKER: Windows suite gate conflict (not a deviation; nothing was changed to hide it)
- `tests/test_bootstrap.py:1015-1100` calls `f108_worker.work(rt.data, attempt_id)` in-process with no clock seam, so it reads the real clock. On Windows the real adapter returns the `nt-unbound-v1` sentinel. R4, required by ruling B1/B5 and r1a sections 2.1/2.3 ("Windows admits and expires in the parent but **never releases**"), refuses it, so the worker returns 2 at its go-wait instead of reaching the F-109 refusal. This failure is a direct consequence of the ruled design. On Linux, with a real BOOTTIME clock in both parent and worker, the test is expected to pass, but that has NOT been run (no Linux work was permitted here).
- Ruling section 2 does not list `test_bootstrap.py`, and section 4.3 says "Never accepted as known: any failure in ... `test_bootstrap.py`". Ruling section 2 says that any need to touch another file "stops the work and returns to Council". I therefore did not edit it, skip it, or weaken anything.
- Options for Council (I do not choose): (a) allow a seam-only edit to `test_bootstrap.py` (give the worker `clock=FakeClock()`, and give the parent thread's `route_entrypoint.main()` the same clock through `seam`); (b) allow `skipif(os.name=="nt")` on those two cases with a reason citing R4, and keep the Linux run as the gate; (c) accept them as named Windows-only known failures, with Linux required to pass.
- Minor scope note for the reviewers: in `f108_launcher.py`, `launch_one` became a 2-line wrapper (`with f108_clock.seam(CLOCK): _launch_one(...)`), and the old body moved unchanged into `_launch_one`. This keeps old lines `:171-195` byte-identical instead of re-indenting them. The ruling's "launch_one only" allowance is read as covering this. The module constants and `StoreVersionError` added in `f108_supervision.py` exist only to support `migrate_store_v2` and the typed admission refusal.

## 8. Taint scan (`python -m tools.interpreter_trace .`)
| Tree | CRITICAL | HIGH | total |
|---|---|---|---|
| Base `2130c76` | 0 | 10 | 15 |
| Candidate | 0 | 10 | 15 |

`Compare-Object` of every `[CRITICAL|HIGH|MEDIUM]` finding line: no difference. No f108 file appears in any finding. No new HIGH. Logs: `D:\jarvis-scratch\f115-trace-base.log`, `D:\jarvis-scratch\f115-trace-cand.log`.

## 9. What Linux must verify (director; Gate B VM jarvis-gateb2 or a disposable VM; never the Windows host clock)
1. Hermetic suite on exactly `58f2f60`, from 01-CORE-ENGINE: `python -m pytest -q` (Ubuntu 24.04, Python 3.12). Also run it on `2130c76` the same day. Confirm that `test_linux_adapter_reads_real_clock` RUNS and passes (no skip), that all of `test_f115_clock.py`, `test_f108_proposal.py` (including `test_pipe_holding_descendant...`), `test_f108_recovery_proposal.py`, `test_spawn_boundary_integration.py`, `test_route_entrypoint.py`, `test_mission_runner.py`, `test_continuous_cycle.py` and `test_bootstrap.py` pass, and in particular that `test_f109_released_worker_blank_audit_orderings[both]` passes on Linux. Any other failure must be named and must also fail on the base run. If `test_post_side_effect_crash_is_uncertain` flakes, 10 consecutive reruns must pass, recorded under F-116.
2. On Linux, `test_pre_release_cancel_prevents_real_worker_dispatch` runs a real `-m core.f108_worker` process against a row admitted with the real clock: check that it still waits in `launching` and exits 2 after cancellation.
3. Real-clock mutation spot checks on Linux (optional but useful): M1, M2, M24 and M25 with the scratch runner.
4. Host evidence (ruling section 5): (a) real `CLOCK_BOOTTIME`/`boot_id`/`time_ns` read by the parent, launcher and worker in three real processes (stored row fields equal each process's sample identity); (b) root `date -s` backward step with NTP off during a live attempt: refused, row `uncertain`, no effect; (c) reboot before the launcher restarts: old requested/launching/go rows end `uncertain`, no spawn; (d) suspend/resume: best effort, or record a named gap; (e) `unshare --time` with a boottime offset: refused (`time_ns` mismatch).
5. Taint scan on the Linux tree: CRITICAL 0, no new HIGH.
6. Windows host evidence (ruling 5): the parent admits and expires, and the launcher ends the row `uncertain` without spawning. Hermetically this is covered by `test_t4w[real_nt_adapter]` (passed on this Windows host); a live demonstration remains for the director.

## 10. Housekeeping
- The base worktree `D:\jarvis-scratch\f115-base` was removed (`git worktree remove`). The scratch evidence stays under `D:\jarvis-scratch\` (`f115-mut\`, the logs, `f115-redprobe.py`, `f115-commit-msg.txt`).
- Not done (out of scope or not permitted): push, PR, merge-guide entry, Linux/VM runs, the two independent reviews, and any FINDINGS disposition.

## Owner-decision follow-up 2026-12-09

Commit c0a143e on fix/f115-clock-boot-deadline (not pushed). Owner decision (Aditya, 2026-12-09): the 2 cases test_bootstrap.py::test_f109_released_worker_blank_audit_orderings[publication_first|deadline_first] are skipped on Windows. Reason: "F-115 R4: Windows never releases a worker by design; gated on Linux (owner decision 2026-12-09)". They passed on a real Linux clone (LINUX-REPORT-P7.md).

Diff (+5 lines, test_bootstrap.py only, no assertion changed):

    +@pytest.mark.skipif(
    +    sys.platform == "win32",
    +    reason="F-115 R4: Windows never releases a worker by design; "
    +           "gated on Linux (owner decision 2026-12-09)",
    +)
     @pytest.mark.parametrize("ordering", ["publication_first", "deadline_first"])

Counts: test_bootstrap.py + test_f115_clock.py: 204 passed, 3 skipped (2 new skips + 1 Linux-only clock test), 0 failed. Full suite: 2 failed, 2201 passed, 19 skipped, 21 deselected, 26 xfailed; the 2 failures are only the known F-122 [AUX:] / [sub/AUX:] strict-XPASS pair.