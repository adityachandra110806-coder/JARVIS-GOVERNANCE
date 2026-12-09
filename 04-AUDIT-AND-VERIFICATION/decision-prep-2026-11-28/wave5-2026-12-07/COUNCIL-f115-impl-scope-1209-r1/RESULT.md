STATUS: FINAL
Ruled by: Council (delegated by Aditya)
Date: 2026-12-09

# COUNCIL implementation-scope ruling: F-115 clock-only fix (r1)

Read-only Claude Council (G-3 EDIT 12-04). No Codex. Second-person check: pending (Javed). Aditya may overrule.
Pins read: origin/master `aec1c87`; #60 `origin/fix/f109-blank-audit-path` `2130c76`. Nothing was run except git/gh reads.

## Authority
- Owner decision (Aditya, 2026-12-08, `JARVIS-OPEN-DECISIONS-2026-11-27.md`): **F-115: implement.**
- Design: `W-f115-clock-design-1208-r1a/RESULT.md` (cited below as "r1a §n"), accepted at G0 by `COUNCIL-f115-clock-design-review-1208-r1` (ACCEPT WITH REQUIRED EDITS; all five edits are applied in r1a).
- This ruling authorizes one DRAFT PR on a non-master branch. It authorizes no merge, no master push, no FINDINGS disposition change, and no host action beyond the disposable/Gate B VM. The quorum/key parts of r5 stay owner-deferred (batchI).

## 1. Base branch: STACK ON #60 (`fix/f109-blank-audit-path`, `2130c76`)
Overlap check (`git diff --name-only <merge-base> <branch>` for every open PR branch, filtered on the F-115 file set):
| Open PR | F-115 file touched | Hunk |
|---|---|---|
| #60 fix/f109-blank-audit-path | core/f108_supervision.py | `@@ -202,8 +202,15 @@` in `supervise()` (Runtime() construction + F-109 refusal) |
| #65 fix/f109-audit-db-absolute-path (on #60) | core/f108_supervision.py | none beyond #60 (diff #60..#65 on this file is empty) |
| #68 fix/f144-halt-state-paths-absolute (on #65) | core/f108_supervision.py | none beyond #65 (empty) |
| #57 fix/ci-env-test-preconditions (on #56) | tests/test_f108_proposal.py | `:207-224` only (`test_pipe_holding_descendant_has_bounded_reader_wait`) |
| all others (#31-#69) | none | - |

Justification:
- F-115 edits the same function as #60 (`supervise()`), and r1a §2.4/§5.2 require an **ordering** against #60's code: the clock sample and its refusal run before the F-109 `AuditConfigurationError` refusal. That order can only be implemented and tested with #60's code present. The G0 review (`:14`) and the four-fixes scope (`COUNCIL-scope-four-fixes-1208-r1:14`, "after #60") already point here.
- #60 cannot merge before Javed returns (2026-12-21), so "base on #60 after it merges" is replaced by stacking. If #60 changes before merge, rebase F-115 onto the new #60 tip and re-run the gates.
- Not stacked on #65/#68: they add nothing to the F-115 files and would chain F-115 behind two unrelated protected-file PRs.
- Branch: `fix/f115-clock-boot-deadline`; worktree `D:\jarvis-work\wave5-2026-12-07\wt-f115-clock`; PR base = `fix/f109-blank-audit-path`; title suffix "(stacked on #60)".

## 2. Files allowed to change (all paths under 01-CORE-ENGINE/)
| File | Allowed change |
|---|---|
| `core/f108_clock.py` (NEW) | `ClockSample`, `ClockUnavailable`, `DeadlineTuple`, Linux and Windows adapters, test-fake seam, `release_open()`, per-process high-water latch, constants (`SUPPORTED`, `MAX_DURATION_TICKS`, `INT64_MAX`, TPS) |
| `core/f108_supervision.py` | `initialize_store` (fresh v2 schema), new `migrate_store_v2`, `admit` (takes `DeadlineTuple`), `assert_release` (body only; zero-arg signature kept), `supervise` (one sample inserted before `started = time.monotonic()`, then the admission/loop/expiry region), removal of the wall seam `:30-38` |
| `core/f108_worker.py` | `_work` wait loop (`:46-66`) and `work()` (`now_wall=` replaced by `clock=`); import line |
| `core/f108_launcher.py` | `launch_one` (`:120-170`) only, plus a module attribute for the fake-clock seam and its import |
| `tests/test_f115_clock.py` (NEW) | the tests in section 4 |
| `tests/test_f108_proposal.py` | `admit` callers and clock seams only (`:161,288,356`; `late_spawn` `:239-275` keeps one shared clock). Do NOT touch `:207-224` (#57's hunk) |
| `tests/test_f108_recovery_proposal.py` | `admitted()` helper (`:37-41`), `now_wall` seams (`:107,125,145`), and callers needing the fake clock; the F-116 test (`:97-113`) may be rewritten as r1a §7 states |
| `tests/test_spawn_boundary_integration.py` | only if it fails on the candidate; seam/fixture adaptation only, no assertion weakened |

**Protected files: none may change.** Checked against `security/scope_guard.py` `FORBIDDEN_RELATIVE` (`:66-101`): no `core/f108_*` file and no test file is listed.
- `core/mission_runner.py` (`:89`, protected) calls `assert_release()` at `:1401-1402`; it stays untouched because the signature and the `JARVIS_F108_*` environment contract are unchanged.
- `core/bootstrap.py` (`:74`) is inherited unchanged from #60; F-115 adds no bootstrap hunk.
- `security/protected_state_registry.py` (`:155-168,:289`) already marks `f108_attempts.sqlite3`, its `-journal` and `f108_secrets` PROTECTED. F-115 adds columns to the existing store, creates no new durable file, and must keep the default rollback journal: **no `journal_mode=WAL`** (that would create unregistered `-wal`/`-shm` files). Hence no registry edit.
- Any need to touch another file (including the runbook, FINDINGS.md, CLAUDE.md, route_entrypoint.py, continuous_cycle.py, pytest.ini) stops the work and returns to Council.

## 3. Required behaviour (testable; r1a §2-§4 are binding where this is silent)
- B1 Clock: `f108_clock.sample()` is the only deadline-clock reader. Linux: `clock_id="linux-boottime-ns-v1"`, `tick=time.clock_gettime_ns(time.CLOCK_BOOTTIME)`, `boot_id` from `/proc/sys/kernel/random/boot_id` (one trailing newline stripped, must match a lowercase UUID), `time_ns=os.readlink("/proc/self/ns/time")`. Any read/format error, including a missing `/proc/self/ns/time`, raises `ClockUnavailable`; no fallback to any other clock. Windows: `"nt-tick64-ms-v1"`, `GetTickCount64` via ctypes, `boot_id="nt-unbound-v1"`, `time_ns="nt-none"`.
- B2 Seam: a fake clock (`"test-fake-v1"`) is accepted only while set in-process (ContextVar, `work(..., clock=)`, launcher module attribute). Production adapters never return it; with no seam set, `release_open` refuses a `test-fake-v1` row.
- B3 Fields: v2 `attempts` adds `clock_id TEXT, boot_id TEXT, time_ns TEXT, start_tick INTEGER, duration_ticks INTEGER, deadline_tick INTEGER, wall_cap REAL`; fresh store NOT NULL with `CHECK(typeof(x)='integer')` on the integer columns; `PRAGMA user_version=2`. `deadline_wall` is written as `0.0`. `created_wall` kept for ordering only.
- B4 Arithmetic: `s0` sampled before `started`; `duration_ticks=floor(Fraction(deadline_s)*TPS)` (no float multiply); refuse `<1` or `>86435*TPS`; require `0<=s0.tick<=INT64_MAX-duration_ticks`; `deadline_tick=s0.tick+duration_ticks`; `wall_cap` = today's `:227` expression on #60 (`time.time()+max(0.0, deadline-time.monotonic())`), unchanged.
- B5 Predicate: `release_open(row, now, wall_now)` returns True only if R1-R9 of r1a §2.3 all hold (exact types via `type(v) is int`, same clock/boot/namespace, not the nt sentinel, sum check, `start_tick<=now.tick`, monotone high-water latch, `now.tick<deadline_tick`, `wall_now<wall_cap`); any exception returns False. A tick decrease latches the process closed for its lifetime.
- B6 Sites (r1a §2.4): parent-start `ClockUnavailable` -> `{"dispatched": False, ...}` refusal with no row, no secret, before Runtime()/F-109 and preflight; `user_version!=2` or invalid tuple -> typed refusal before the secret is created; parent loop requires monotonic AND boot test, clock error -> existing expiry block; launcher pre-spawn check stays before the `os.name=="nt"` branch so Windows rows end `uncertain` with no Popen; after-spawn under `BEGIN IMMEDIATE` requires the tuple equal to the pre-spawn read AND open, else ROLLBACK, killpg, `uncertain`; launcher wait = `max(0, min(wall_cap-time.time(), boot_s))` with `boot_s=(max(0,deadline_tick-tick)*10**6//TPS)/10**6`, clock error -> 0; worker wait not-open/error -> `return 2`; fence not-open/error -> `UncertainDispatch`.
- B7 Monotone safety (PC5): for every input `new_open => old_open`; no wait, loop bound or deadline is later than at `aec1c87`.
- B8 Migration: `migrate_store_v2(data_dir)` (never called by route or launcher) in one `BEGIN EXCLUSIVE`: require `user_version==0` and exactly the legacy column set, else refuse with no change; add the seven nullable columns; set `requested/launching/go` rows to `uncertain`; set `user_version=2`; COMMIT. Legacy rows never receive clock fields. A failure mid-way leaves version 0 and no new column.
- B9 Unchanged interfaces: `supervise()` signature and return shapes; `assert_release()` zero-arg; `JARVIS_F108_*` env names; `route_entrypoint.py:589` and `continuous_cycle.py:118` callers.

## 4. PASS CRITERIA
### 4.1 Tests to add (`tests/test_f115_clock.py`, names binding; parametrize freely)
- `test_t1_backward_wall_step_refused_at_every_site` (pre-spawn, after-spawn during a blocked Popen [POSIX], worker wait, `assert_release`; steps -2 s, -6.5 s, and -6.5/+6.7 s within 0.1 s; launcher wait uses the boot value; afterwards no effect marker, row `uncertain`, retry `escalated`)
- `test_t2_forward_wall_step_closes_release` (R9 kept)
- `test_t3_reboot_boot_id_change_refused` and `test_t3_launcher_restart_old_boot_rows_end_uncertain` (requested/launching/go; no spawn)
- `test_t4_time_namespace_mismatch_refused` and `test_t4_missing_ns_time_raises_clock_unavailable`
- `test_t4w_windows_sentinel_row_ends_uncertain_without_popen` (runs on nt; on POSIX, monkeypatch `os.name` only if safe, else skip with reason) and same-key retry `escalated`
- `test_t5_clock_unavailable_at_every_site` (parent start: no row, no secret, and refusal precedes the F-109 refusal when both apply; parent loop -> `uncertain`; launcher -> kill path)
- `test_t6_tick_below_start_and_decrease_latches`
- `test_t7_malformed_fields_refused` (NULL, REAL, TEXT, `True`, negative, zero duration, wrong sum, INT64 overflow, unknown clock_id, fake-clock row with no seam, nt sentinel, non-finite wall_cap)
- `test_t8_deadline_boundaries` (deadline-1 open; deadline and deadline+1 closed)
- `test_t9_tick_conversion_floors_and_zero_refused` (ns and ms)
- `test_t10_migration` (one legacy row per state; NULL clock fields; every check refuses; retry escalated; rerun and wrong schema refused; injected failure rolls back to version 0 with no new column; unmigrated store makes `supervise` refuse with no row and no file)
- `test_t11_aec1c87_expressions_refuse_v2_row` (`deadline_wall=0.0`)
- `test_t12_new_open_implies_old_open_grid`
- `test_t13_late_go_refused_by_worker_or_fence`
- `test_linux_adapter_reads_real_clock` (POSIX-only, skip elsewhere; asserts types/format of a real sample)
- Red-first: T1 and T3 run against #60's code (`2130c76`, test file applied alone) must FAIL, and PASS on the candidate. Record both raw outputs in the PR record.
### 4.2 Mutations that must be killed (one at a time, in the D: worktree; record killer test per mutant)
M1 drop the boot_id compare (R3); M2 drop the time_ns compare; M3 R8 `<` -> `<=`; M4 drop R9; M5 drop R6; M6 drop or reset the R7 latch; M7 `type(v) is int` -> `isinstance(v, int)`; M8 accept `test-fake-v1` with no seam; M9 drop R4 sentinel refusal; M10 floor -> round/ceil in tick conversion; M11 drop the INT64 overflow check; M12 drop the `MAX_DURATION_TICKS` check; M13 `release_open` exception -> True; M14 launcher wait uses only the wall value; M15 after-spawn skips the tuple-equality test; M16 boot check moved after the nt branch; M17 parent loop drops the boot test; M18 `assert_release` ignores the clock; M19 worker wait uses only wall time; M20 `deadline_wall` written as the real wall value instead of 0.0; M21 migration skips the `-> uncertain` UPDATE; M22 migration writes clock fields into legacy rows; M23 migration sets `user_version` after COMMIT (outside the transaction); M24 `ClockUnavailable` replaced by a monotonic fallback when `/proc/self/ns/time` is missing; M25 clock sample moved after Runtime() (F-109 order). Any surviving mutant = FAIL.
### 4.3 Suite gates
- `python -m pytest -q` from 01-CORE-ENGINE/ on the exact candidate tree, on Windows AND on Linux (Gate B VM, Ubuntu 24.04, Python 3.12). Also run the same command on the base `2130c76` on the same host the same day.
- Green except known pre-existing failures, each named, each also failing on the base run: timing flakes F-087/F-112 (`tests/test_a3_bounded_execution.py`); F-116-named tests in `tests/test_persistent_recovery_guard.py`; F-138 (pytest 9.2 fstat fake, fixed by #45); F-122 strict-xfail/XPASS cases (#37/#38); the cross-drive filesystem-root test (#52). No other failure is accepted.
- Never accepted as known: any failure in `test_f115_clock.py`, `test_f108_proposal.py`, `test_f108_recovery_proposal.py`, `test_spawn_boundary_integration.py`, `test_route_entrypoint.py`, `test_mission_runner.py`, `test_continuous_cycle.py`, `test_bootstrap.py`. If `test_post_side_effect_crash_is_uncertain` (F-116) flakes, 10 consecutive Linux reruns must pass and the flake is recorded under F-116.
- `python -m tools.interpreter_trace .` on the candidate: CRITICAL 0 and no new HIGH versus the base.

## 5. Linux verification: REQUIRED
- Hermetic Linux run (4.3) is a PASS precondition: the BOOTTIME adapter, `/proc` reads and the spawn/after-spawn/killpg paths exist only on POSIX.
- Host evidence on the Gate B VM or a disposable VM (never the Windows host clock), required before the PR leaves draft: (a) real `CLOCK_BOOTTIME`/`boot_id`/`time_ns` read by parent, launcher and worker in three real processes; (b) root `date -s` backward step with NTP off during a live attempt: refused; (c) reboot before launcher restart: old rows end `uncertain`, no spawn; (e) `unshare --time` with a boottime offset: refused.
- (d) suspend/resume: best effort; if the VM cannot guest-suspend, record it as a named gap (r1a §7 suspend residual stays open either way).
- Windows: show only that the parent admits and expires and the launcher ends the row `uncertain` without spawning.

## 6. Reviews: TWO independent reviews (safety code: release fence and deadline)
- Two fresh Claude reviewers, neither the implementer and not each other (no Codex, per the 12-08 rule). Review 1: fail-closed predicate, PC5 property, migration atomicity, mutation table. Review 2: adapters, launcher/worker/fence sites, Linux evidence a-e, test seams cannot leak into production.
- Both must PASS against these criteria on the same commit; a fix after review restarts the affected review. Then Javed's second-person check before any merge.
- PR body Decision section: "Decided by: Aditya (owner) 2026-12-08 (F-115: implement). Scope: Council COUNCIL-f115-impl-scope-1209-r1. Second-person check: pending (Javed)."

## 7. Out of scope
- r5 §3: quorum journal, fencing epochs, host keys, IPC permits, one-use rights, restore/dual-active control (owner-deferred).
- Dropping R9 / forward-step availability; a polling re-check replacing the single `proc.wait` (suspend residual); namespace-inode reuse; cross-host stores; Windows process/Job adapter (`launcher :133-138`); containment verifier stub (`launcher :183`).
- Any edit to protected files, the runbook (migration procedure for operators is a follow-up records/runbook item), FINDINGS.md (disposition update only via a later register PR; claim "clock mixing removed", never "F-108 deadline contract verified"), CLAUDE.md, CI workflow.
- F-114, F-116, F-087, F-112 dispositions (F-116 evidence must be named; a pass does not close it).
- Calling `migrate_store_v2` from any code path.

## 8. Conflicts and merge order
- Required order: #60 -> F-115 PR. F-115 must not merge while #60 is unmerged (it carries #60's commits).
- #65 and #68 are siblings on the #60 line with no extra hunk in F-115 files: either order is fine; check `git merge-tree` before merge.
- #57 edits `tests/test_f108_proposal.py:207-224`; F-115 must leave that region untouched. Prefer merging #57 first; verify a clean merge-tree of F-115 onto #57's tip.
- #49/#50 (B6) touch mission_runner/scope_guard/registry, not F-115 files; the known #49 vs #60 `bootstrap.py` conflict also applies to F-115 through #60.
- Register PRs #53/#58/#62 edit FINDINGS.md; F-115 does not, so no conflict.
- Add F-115 to the merge guide (`Downloads\JARVIS-MERGE-GUIDE-FOR-JAVED-2026-12-21.md`) directly after #60.
