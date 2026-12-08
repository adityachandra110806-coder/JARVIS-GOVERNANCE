# F-115 clock-only G0 design, r1a (W-f115-clock-design-1208-r1a)

r1a is r1 plus the required edits from `COUNCIL-f115-clock-design-review-1208-r1/RESULT.md` (ACCEPT WITH REQUIRED EDITS at G0). The edits are listed at the end; r1 itself is unchanged.

Paper design only, pinned at `aec1c87`; code paths are under `01-CORE-ENGINE/`. It authorizes no edit, PR, merge or closure. Written by a Claude worker without Codex. Nothing was run except `git show`/`git grep` and one Windows probe: `hasattr(time, "CLOCK_BOOTTIME")` is `False` on 3.12.10.

## PASS CRITERIA (verbatim from the brief, for the reviewer)

- PC1 threat precisely stated with file:line at aec1c87 (how a backward wall-clock step extends the effective deadline across parent/launcher/worker);
- PC2 mechanism uses monotonic time within a boot and a boot-id binding across processes (Linux /proc/sys/kernel/random/boot_id; Windows dev behaviour stated), with integer fields;
- PC3 fail-closed on any clock anomaly, boot-id mismatch, missing/invalid field (refuse release, never extend);
- PC4 migration: rows with old wall deadlines are never converted — they are refused/expired fail-closed;
- PC5 every check is no weaker than today (no deadline can become later than now's behaviour);
- PC6 files/interfaces listed, protected files named (check scope_guard FORBIDDEN_RELATIVE / protected_state_registry);
- PC7 tests and evidence (including negative tests with a faked backward wall-clock step and faked reboot), and what needs Linux/host evidence;
- PC8 what stays open (quorum/keys, cross-host, F-087/F-112/F-116 links);
- PC9 citations accurate.

Council fix (11) items (`COUNCIL-scope-four-fixes-1208-r1/RESULT.md:84-92`) are covered in this order: 1 (§0), 2 (§2.1), 3 (§2.2), 4 (§2.4), 5 (§4), 6 (§7), 7 (§5.2), 8 (§6).

## 0. Authority and relation to r5

- **Owner position:** the owner decision record `C:\Users\DELL\Downloads\JARVIS-OPEN-DECISIONS-2026-11-27.md:406` reads: "**Fix 11 (F-115): deferral lifted for a CLOCK-ONLY design.** Claude writes a paper design covering parent, launcher and worker. Council reviews it. Code only after a later Decision. The quorum/key parts of r5 stay deferred."
  - Also cited: `wave5-2026-12-07/WAVE5-TRACKER.md:53`, and the earlier deferral `codex-2026-11/COUNCIL-batchI-low-unclassified-r1/RESULT.md:313-315` (also `JARVIS-OPEN-DECISIONS-2026-11-27.md:67`).
  - **Reading (Council item 1):** this is an **interim step**. The deferral is lifted only for this design. Code needs a later owner Decision, and batchI still governs release authority (quorum/keys).
- **Kept from r5** (`sol-wave-2026-10-03/W-f115-g0-design-r5/G0-design-F115-r5.md`, PASS at `R-f115-g0-r5-84c2716/RESULT.md:1`):
  - §2 `:13-17`: the clock domain, the integer fields, checked arithmetic, rounding down, and equality-is-expired;
  - §4 `:35`: the launcher decides at its clock sample, not at COMMIT; a late durable `go` is possible and must be refused later;
  - §4 `:39`: migration never converts `deadline_wall`;
  - §6 `:52-56`: the step, boundary and stall tests.
- **Dropped** (owner-deferred; see section 7): all of r5 §3 (`:19-31`): the quorum journal, fencing epochs, host keys, IPC permits, one-use rights, and restore/dual-active control. r5 rated "B alone" **insufficient** (`:46`). This design is only B's clock half. It removes the clock mixing and does not claim the F-108 deadline contract is verified.

## 1. Threat (PC1)

At `aec1c87` the parent measures its deadline with `time.monotonic()` but publishes a civil-time deadline that two other processes enforce with `time.time()`:

| Process | Site | Behaviour |
|---|---|---|
| Parent | `core/f108_supervision.py:193,203,226` | deadline and loop on `time.monotonic()` |
| Parent | `core/f108_supervision.py:219-220,114,152` | stores `deadline_wall = time.time() + max(0.0, deadline - time.monotonic())` (REAL) |
| Launcher | `core/f108_launcher.py:124-132` | pre-spawn: `if time.time() >= deadline_wall` -> `uncertain` |
| Launcher | `core/f108_launcher.py:149-157` | after-spawn, under `BEGIN IMMEDIATE`: `time.time() >= deadline_wall` -> kill and `uncertain`; otherwise `go` at `:158-161` |
| Launcher | `core/f108_launcher.py:162-170` | worker lifetime: `proc.wait(timeout=deadline_wall - time.time())`, then `killpg` |
| Worker | `core/f108_worker.py:48-66` | waits for `go` while `_worker_wall_now() < deadline` (`time.time()` unless a test seam is set: `core/f108_supervision.py:32-38`) |
| Worker | `core/f108_supervision.py:171-183` | `assert_release()` at the dispatch boundary, called from `core/f108_worker.py:77-78` and `core/mission_runner.py:1400-1402`: closes if `_worker_wall_now() >= deadline_wall` |

Mechanism: after admission, a backward civil step of size S (NTP step, operator `date -s`, VM resume correction) makes every `time.time()` read S seconds smaller. The stored `deadline_wall` does not move. So the launcher's pre-spawn check (`:130`), after-spawn check (`:153`) and worker-lifetime timeout (`:162`, computed **once**, then enforced by `proc.wait` on monotonic time), the worker's `go` wait (`:56`) and the dispatch-boundary fence (`supervision :182`) all stay open for S seconds longer than the parent's own monotonic deadline. The parent expires on time (`:226`), and if it is alive and its expiry write succeeds, it sets `uncertain` (`:247-251`). That closes the state tests in `_transition` (`launcher :122`), the worker wait (`worker :62`) and the fence (`supervision :181`). The wall deadline is therefore the **only** bound in these cases:
- (a) the parent died, was killed, or stalled before expiry. Its own exit is not fenced, and `requested`/`launching` rows are consumed by the independent launcher (`supervision :3-4`);
- (b) the parent's expiry write failed. `sqlite3.Error` at `:247-251` is caught at `:253`, which returns `uncertain` without writing the row;
- (c) the interval between the parent's last loop sample and its COMMIT;
- (d) a worker already past `assert_release`. The parent's state write does not stop a running dispatch; only the launcher's `proc.wait` timeout and `killpg` (`launcher :162-166`) bound it, and a backward step before `:162` lengthens that bound by S.

A backward step therefore extends release or execution past the parent's deadline. A forward step closes early, which costs availability, not safety. F-115 remains a code-read candidate; production impact is unproven (`02-DOCUMENTATION/04-reports-and-reviews/FINDINGS.md:299`).

## 2. Mechanism (PC2, PC3)

### 2.1 Clock adapters (one clock for parent, launcher and worker)

New module `core/f108_clock.py` exposes `sample() -> ClockSample(clock_id: str, boot_id: str, time_ns: str, tick: int)` and raises `ClockUnavailable` on any failure. No other module reads a deadline clock directly.

- **Linux, `clock_id = "linux-boottime-ns-v1"`:**
  - `tick = time.clock_gettime_ns(time.CLOCK_BOOTTIME)`: integer ns, system-wide, includes suspend (r5 `:13`).
  - `boot_id`: `/proc/sys/kernel/random/boot_id` with one trailing newline removed. It must be a lowercase UUID.
  - `time_ns = os.readlink("/proc/self/ns/time")`. Time namespaces can offset `CLOCK_BOOTTIME` while `boot_id` stays the same. **Kept** per the Council ruling. If `/proc/self/ns/time` is missing or unreadable, `ClockUnavailable` is raised; there is no fallback.
  - Any read error or bad format raises `ClockUnavailable`.
- **Windows dev, `clock_id = "nt-tick64-ms-v1"`:**
  - Python 3.12 on Windows has no `CLOCK_BOOTTIME` (probe above). `tick` comes from `kernel32.GetTickCount64` via `ctypes`: integer ms, includes sleep, 10-16 ms resolution (r5 `:13`).
  - There is no boot ID on Windows, so `boot_id` is the sentinel `"nt-unbound-v1"` and `time_ns` is `"nt-none"`.
  - Rule R4 refuses the sentinel, so Windows admits and expires in the parent but **never releases**.
  - **Launcher order (edit 1):** the boot check stays where today's wall check is (`:130`), before the nt branch (`:133-138`). On Windows the launcher therefore moves a row `launching -> uncertain` at pre-spawn, never reaching `not_dispatched`.
    - Today a Windows row ends `not_dispatched` unless its wall deadline has already passed, in which case it ends `uncertain`.
    - Neither path spawns a worker, and both block same-key retry. `uncertain` is the more conservative state.
    - The `aec1c87` order of `launch_one` is otherwise unchanged.
- **Test seam:** a fake clock (`clock_id = "test-fake-v1"`), injected in-process only. Mechanisms: a `ContextVar` like `_worker_wall_clock` (`supervision :30-33`), a `work(..., clock=)` keyword, and a launcher module attribute. Production adapters never return this ID, so R2 refuses test rows.

### 2.2 Stored fields and integer arithmetic

New `attempts` columns: `clock_id TEXT`, `boot_id TEXT`, `time_ns TEXT`, `start_tick INTEGER`, `duration_ticks INTEGER`, `deadline_tick INTEGER`, `wall_cap REAL`. In a fresh store all are `NOT NULL`, and the integer columns carry `CHECK(typeof(x)='integer')`. The store is marked `PRAGMA user_version = 2`.

Parent computation in `supervise()`:
1. Take `s0 = clock.sample()` **just before** `started = time.monotonic()` (`:193`).
2. `duration_ticks = floor(Fraction(deadline_s) * TPS)`, where `TPS` is 10**9 for ns and 10**3 for ms. This is exact and rounds down. `deadline_s` is already bounded at `:196-201`. Refuse if the result is `< 1` or above `MAX_DURATION_TICKS = 86435 * TPS`.
3. Require `0 <= s0.tick <= INT64_MAX - duration_ticks`, then set `deadline_tick = s0.tick + duration_ticks`.
4. `wall_cap` = today's expression at `:220`, unchanged.
5. Write the legacy `deadline_wall` as the sentinel `0.0`. New code never reads it, and every `aec1c87` reader (`launcher :130,153`, `worker :56`, `supervision :182`) refuses it.
6. `created_wall` is kept only for ordering (`launcher :204`).

`admit()` takes a frozen `DeadlineTuple` in place of `deadline_wall: float` (`:123-124`). It validates the tuple before creating the secret.

### 2.3 One shared check: `release_open(row, now: ClockSample, wall_now: float) -> bool`

This lives in `core/f108_clock.py` and is the only release predicate. It returns `True` only if **all** of these hold. Any exception inside it counts as `False`.

- R1: every field is present. The integer fields satisfy `type(v) is int` (this rejects `bool`, `float`, `str`, `None`) and lie in `[0, INT64_MAX]`. `wall_cap` is a finite float.
- R2: `row.clock_id == now.clock_id` and the ID is in `SUPPORTED = {"linux-boottime-ns-v1", "nt-tick64-ms-v1"}` (plus `test-fake-v1` only while the seam is set).
- R3: `row.boot_id == now.boot_id` and `row.time_ns == now.time_ns`. A mismatch means a reboot or a different time namespace.
- R4: `row.boot_id` is not the Windows sentinel.
- R5: `0 < duration_ticks <= MAX_DURATION_TICKS[clock_id]` and `deadline_tick == start_tick + duration_ticks`.
- R6: `start_tick <= now.tick`. A sample earlier than the stored start in the same boot is an anomaly.
- R7: `now.tick >= the process's last sample` (a per-process high-water mark). A decrease latches the process closed for the rest of its life.
- R8: `now.tick < deadline_tick` (equality is closed).
- R9: `wall_now < wall_cap`. This is today's civil test, kept (section 3).

### 2.4 Use at each site (PC3: refuse, never extend)

| Site (aec1c87) | New behaviour; any refusal is final |
|---|---|
| Parent start (`supervision :193`) | `ClockUnavailable`: refused (`dispatched: False`) before preflight; no row, no secret. This sample and its refusal run **before** #60's F-109 `AuditConfigurationError` refusal at `Runtime()` construction (#60 hunk at `:204-213`). A clock failure therefore wins over an audit-path refusal; both outcomes are refusals with `dispatched: False`. |
| Parent admission (`:216-221`) | `user_version != 2` or an invalid tuple: typed refusal before the secret is created (`:132-140`) |
| Parent loop (`:226,246`) | loop while the monotonic test **and** the boot test both pass; a clock error goes to the existing expiry block (`:247-252`) |
| Launcher pre-spawn (`launcher :124-132`) | not open, or an error: `uncertain`. Runs before the nt branch (`:133`), so Windows rows end `uncertain` (§2.1) |
| Launcher after-spawn (`:149-157`) | under `BEGIN IMMEDIATE`, the immutable tuple must equal the pre-spawn read **and** be open; otherwise ROLLBACK, `killpg`, `uncertain` |
| Launcher wait (`:162`) | `min(wall_cap - time.time(), boot_s)`, floored at 0. `boot_s = (max(0, deadline_tick - tick) * 10**6 // TPS) / 10**6`: integer floor to the microsecond, exact as a float below 2**53 µs, never rounded up and not truncated to whole seconds. A clock error gives 0, so the kill path runs |
| Worker wait (`worker :48-66`) | not open, or an error: `return 2` |
| Fence (`supervision :171-183`) | zero-argument signature kept; not open, or an error: `UncertainDispatch` |
| Launcher restart (`:54-58,197-207`) | unchanged; rows from an older boot fail R3 in `launch_one` |

The finite gap between the last sample and the side effect remains, as in r5 `:35`. A late durable `go` is possible and is refused at the worker and fence checks.

## 3. No weaker than today (PC5)

- **Every release check keeps today's test.** Today each check is one civil test, `time.time() < deadline_wall`. `wall_cap` uses the same expression (`:220`), and R9 applies that test unchanged. R1-R8 are extra conditions on top, so `new_open => old_open` for every input.
- **The waits and loops are bounded the same way.** The launcher wait is the `min` of today's value and the boot value. The parent loop requires both today's test and the boot test.
- **Forward steps still close early.** Dropping R9 (the r5 `:13` goal) would make some deadlines later than today. It needs a separate decision.
- **The boot deadline is never later than the monotonic one.** The duration is floored, and `s0` is sampled before `started`. Suspend makes the boot deadline earlier.
- **Every other new outcome is a refusal.**

## 4. Migration (PC4)

- New operator-gated function `migrate_store_v2(data_dir)` in `core/f108_supervision.py`, next to `initialize_store` (`:104-116`). Like `initialize_store`, it is never called by route or the launcher. Precondition, enforced by the runbook procedure and not detectable in code: the launcher service is stopped and no route parent is running (Council item 5).
- Steps, in one `BEGIN EXCLUSIVE` transaction:
  1. Require `user_version == 0` and exactly the legacy column set; otherwise refuse with no changes.
  2. `ALTER TABLE ADD COLUMN` for the seven columns (nullable, because SQLite cannot add `NOT NULL` without a default).
  3. `UPDATE attempts SET state='uncertain' WHERE state IN ('requested','launching','go')`.
  4. `PRAGMA user_version = 2`, then COMMIT.
- Rows in other states are unchanged. Evidence and `deadline_wall` are kept.
- **No legacy row ever gets clock fields.** They stay NULL and fail R1. Nothing converts a wall deadline into an elapsed one. The row still blocks same-key retry (`supervision :142-148,222-225`).
- **Atomicity:** `PRAGMA user_version` is stored in the database header (page 1), so writing it inside the `BEGIN EXCLUSIVE` transaction is part of that transaction. It commits or rolls back together with the `ALTER TABLE` and `UPDATE` statements. T10 is the proof: it must show that a rollback leaves version 0 with no new columns.
- **Mixed versions fail closed both ways:**
  - new code on a v1 store refuses through the version check or R1;
  - old code refuses new rows because `deadline_wall = 0.0`;
  - new readers refuse rows from an old parent because their clock fields are NULL.

## 5. Files and interfaces (PC6)

### 5.1 Files

| File | Change | Protected? |
|---|---|---|
| `core/f108_clock.py` (new) | adapters, `ClockSample`, `ClockUnavailable`, `DeadlineTuple`, `release_open` | no |
| `core/f108_supervision.py` | v2 schema; `migrate_store_v2`; `admit`; `assert_release`; `supervise` (before `:193`, then `:216-252`); remove the wall seam at `:30-38` | no |
| `core/f108_worker.py` | `_work` (`:46-66`); `work(..., clock=)` replaces `now_wall` (`:106-123`) | no |
| `core/f108_launcher.py` | `launch_one` `:120-164` only | no |
| `tests/test_f108_proposal.py`, `tests/test_f108_recovery_proposal.py` | `admit` callers (`proposal :161,288,356`; `recovery :37-41,78,189`) and `now_wall` seams (`recovery :107,125,145`) move to the fake clock; `late_spawn` (`proposal :239-275`) keeps one shared clock | no |
| `tests/test_f115_clock.py` (new) | section 6 | no |
| `tests/test_spawn_boundary_integration.py` | adapt only if it fails (`:54,162`) | no |

### 5.2 Not touched, with reasons

- **Protected caller, interface kept:** `core/mission_runner.py` (`FORBIDDEN_RELATIVE`, `security/scope_guard.py:89`) calls `assert_release()` at `:1401-1402`. Its signature is unchanged, and so are the `JARVIS_F108_*` environment variables.
- **Protected and untouched:**
  - `core/bootstrap.py` (`scope_guard.py:74`);
  - `security/scope_guard.py`;
  - `security/protected_state_registry.py`. It already marks `f108_attempts.sqlite3`, its `-journal` and `f108_secrets` PROTECTED (`:154-168,289`). No new durable file means no registry edit.
- **`supervise()` unchanged at its boundary:** its signature, its return shapes, and its callers (`route_entrypoint.py:589`, `continuous_cycle.py:118`).
- **Rebase with #60:** #60's only hunk in this file is `@@ -202,8 +202,15 @@` (the `Runtime()` construction). This design keeps `:197-213` byte-identical. It inserts one line before `:193` and edits from `:216` on. Base the implementation on #60 after it merges (Council `:14`).
  - **Order:** the new clock sample and its refusal come before #60's F-109 refusal (§2.4).

## 6. Tests and evidence (PC7)

Each test injects the fake clock (wall, boot tick, boot ID, time namespace, failure) through the seams in 2.1. **Red-first:** T1 and T3 must fail when run against the `aec1c87` code and pass on the candidate; record both raw outputs.

- **T1 backward step (core negative test):** boot tick past `deadline_tick`; wall stepped back 2 s, then 6.5 s, so today's test alone passes. Also opposing steps (−6.5 s then +6.7 s within 0.1 s; r5 `:52`).
  - Expect a refusal at pre-spawn, after-spawn (step during a blocked `Popen`), worker wait and `assert_release`.
  - The launcher wait must use the boot value.
  - Afterwards: no effect marker, the row is `uncertain`, a retry is `escalated`.
- **T2 forward step:** +6.5 s closes release through R9. This is today's availability cost, kept on purpose.
- **T3 faked reboot:**
  - The fake `boot_id` changes before each check: refused.
  - A launcher restart with `requested`/`launching`/`go` rows from an old boot: all end `uncertain`, none spawn.
- **T4:** a `time_ns` mismatch is refused, and a missing `/proc/self/ns/time` raises `ClockUnavailable`.
- **T4w Windows launcher (edit 1):** on nt, `launch_one` on a sentinel-boot row ends `uncertain` with no `Popen` call, and the same-key retry is `escalated`.
- **T5:** `ClockUnavailable` at every site in 2.4. At parent start: no row and no secret. In the parent loop: the row ends `uncertain`. In the launcher: the kill path runs.
- **T6:** a tick below `start_tick`; a decreasing sample (the process latches closed).
- **T7 malformed fields:** NULL, REAL, TEXT, `True`; negative values; zero duration; a wrong sum; INT64 overflow; an unknown clock ID; a fake-clock row read by the production adapter; the Windows sentinel; a non-finite `wall_cap`.
- **T8 boundaries:** deadline−1 is open; deadline and deadline+1 are closed.
- **T9 conversion:** ns and ms flooring; a duration that rounds to 0 ticks is refused at admission.
- **T10 migration:**
  - One legacy row per state: the active states become `uncertain`; the others are unchanged.
  - Clock fields are NULL, every check refuses, and a retry is escalated.
  - A rerun or a wrong schema is refused.
  - An unmigrated store makes `supervise` refuse, with no row and no file.
- **T11 mixed version:** the `aec1c87` expressions refuse a v2 row (`deadline_wall = 0.0`).
- **T12 PC5 property:** across a (wall, tick) grid, `new_open => old_open`.
- **T13 late go:** advance the tick across the after-spawn COMMIT; the worker or the fence refuses (r5 `:54`).
- **Gates:** the full hermetic suite on Windows and Linux on the exact tree, with known failures named.
- **Linux/host evidence (not hermetic), on the Gate B VM or a disposable VM:**
  - a) real `CLOCK_BOOTTIME` and `boot_id` read in three real processes;
  - b) a root wall step (`date -s`, NTP off) during a live attempt;
  - c) a reboot before the launcher restarts;
  - d) suspend/resume;
  - e) `unshare --time`.
  - Windows: only show that the parent admits and expires, and the launcher ends the row `uncertain` without spawning.

## 7. What stays open (PC8)

- **Release authority** (r5 §3; deferred under batchI): a durable `go` can still outlive a crashed launcher. F-115 may claim "clock mixing removed", never "deadline contract verified".
- **Clone/restore and dual-active:**
  - a running VM snapshot keeps its `boot_id` and boot clock, so its attempts look current;
  - a store copied to another host is refused only because the boot ID differs;
  - two launchers on one store are not excluded.
- **Cross-host:** the binding is per host. A store shared between hosts is unsupported.
- **Windows:** no boot binding and no release. The process/Job adapter (`launcher :133-138`) is still missing.
- **Containment:** the verifier is still a stub (`launcher :183`), so terminal promotion stays impossible.
- **Kill timing across suspend (edit 4):** `proc.wait(timeout=...)` (`launcher :164`) measures on `CLOCK_MONOTONIC`, which excludes suspend. After a suspend, the kill can come later than the boot deadline by the suspend time. This gap already exists today. An optional fix, left open: a polling loop that re-checks `release_open` instead of one long `wait`.
- **Namespace-inode reuse:** the `time:[inode]` value can be reused after a time namespace is destroyed. A new namespace in the same boot with a different offset could then match a stored `time_ns`. This is an accepted residual.
- **Linked findings:**
  - F-114 (`FINDINGS.md:298`): stays separate; its test semantics are kept.
  - F-116 (`:300`): its observed test (`recovery :97-113`) is rewritten here. Gate evidence must name F-116, and a pass does not close it.
  - F-087 (`:270`) and F-112 (`:296`): `tests/test_a3_bounded_execution.py`, no shared code. They are only possible known failures in gate runs.
  - F-108's deadline contract stays unverified.
- **Register notes (records only):**
  - at `aec1c87`, the rows for F-112, F-114, F-115 and F-116 appear twice (`:296-300` and `:301-305`);
  - PR #58's "not fixed in code" note for F-115 cites `supervision :220` and `worker :56`, but omits the launcher sites `:130,153,162` and the fence at `supervision :182`.

## 8. Citations (PC9)

- Code lines were checked with numbered `git show aec1c87:<path>` output.
- The #60 and PR #58 diffs were read from the origin branches.
- Platform facts come from r5 `:13`, whose review checked the official documentation (`R-f115-g0-r5-84c2716/RESULT.md:11`). This worker did not re-fetch the documentation.
- The Council review accepted the time-namespace binding and ruled that `user_version` is written within the transaction. T4 and T10 test both.

## Edits applied (r1 -> r1a)

| # | Required edit (Council review) | Where applied |
|---|---|---|
| 1 | Windows contradiction | §2.1 (launcher order note), §2.4 pre-spawn row, §6 T4w and Windows host evidence: rows end `uncertain`, not `not_dispatched` |
| 2 | Cite the owner record | §0: `JARVIS-OPEN-DECISIONS-2026-11-27.md:406` quoted |
| 3 | `user_version` is written within the transaction | §4 atomicity point, with T10 as proof; §8 |
| 4 | Suspend gap in `proc.wait`; namespace-inode reuse | §7 (two new points) |
| 5 | Launcher wait arithmetic | §2.4 launcher wait row: integer floor to the microsecond |
| Note A | Keep the time-namespace ID; a missing file raises `ClockUnavailable` | §2.1, §6 T4 |
| Note B | Clock sample runs before the F-109 refusal | §2.4 parent start row, §5.2 |
