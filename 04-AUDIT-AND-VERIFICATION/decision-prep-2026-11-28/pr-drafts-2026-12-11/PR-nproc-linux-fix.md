**DRAFT - do not merge.** This PR is stacked on `m1/pin-sandbox-base`, which is stacked on "M1 Night Shift".

## Summary

On Linux, the best-effort containment for model-written code set `RLIMIT_NPROC` to a flat value: `max_processes`, 8 by default and 32 in production. On Linux that limit counts **every task (thread) of the caller's real UID**, not just the child's own tree. Once the UID already ran that many tasks, a contained child could not start a thread or fork. The run failed with `can't start new thread` / `EAGAIN`. The failure was fail-closed, so it was an availability problem and not a safety one, but it would break contained code on the Linux host, where the daemon runs as `jarvis` alongside its own threads.

The fix computes, in the parent before fork, an estimate of the real UID's current task count from `/proc` and sets the ceiling to that estimate plus the configured allowance, clamped by the inherited hard limit. The fallback is conservative. The limit is documented as a **best-effort real-UID ceiling, not a per-tree limit**. The per-tree cap on a Night Shift host is the container `--pids-limit` from WP-04.

Head: `m1/nproc-linux-fix` at `62e6fc1`. Base: `m1/pin-sandbox-base` (`4e2e808`).

## Changes

3 files, +168 / -3 (`git diff --stat m1/pin-sandbox-base m1/nproc-linux-fix`).

**Containment (`01-CORE-ENGINE/jarvis_platform/tools/containment.py`)**
- `5eeaab0`:
  - new `_uid_task_count(uid)` lists the numeric `/proc` entries (TGIDs), keeps those whose `Uid:` real field matches, and sums `Threads:`;
  - new `posix_nproc_limit()` returns that count plus `max_processes` on Linux and the bare value on other POSIX systems;
  - it is called in `posix_preexec()` **in the parent before fork**, so no file I/O runs in the post-fork child;
  - the hard-limit clamp is kept;
  - if the `/proc` listing fails, the old strict ceiling is used; unreadable or malformed status files are skipped.
- `03e20b3` (Council `COUNCIL-nproc-linux-r1` conditions):
  - helper docstrings describe a real-UID ceiling from a pre-fork estimate;
  - they distinguish a failed directory listing from skipped status files;
  - they say the reported `max_processes` is the configured allowance;
  - the claim that the child can create "at most that many more tasks" is removed.
- `62e6fc1` (review SHOULD-FIX, **docstring only**, +4/-1):
  - the module docstring says `RLIMIT_NPROC` is not a per-tree limit; on Linux it is a real-UID ceiling;
  - macOS/BSD also count per user and keep the bare value (not addressed, not a target).

**Tests**
- New `01-CORE-ENGINE/tests/platform/tools1/test_containment_nproc_linux.py` (`5eeaab0`, `03e20b3`):
  - `test_contained_child_can_thread_and_fork_under_same_uid_task_pressure`: an unprivileged regression through the normal spawn path. 40 same-UID threads, then `cm.run` with `Limits()` (`max_processes=8`), and the child starts a thread and a subprocess. Skipped for UID 0. It fails under the old bare ceiling.
  - `test_real_proc_counts_this_process`: a real-`/proc` smoke test where each assertion comes from one snapshot.
- `01-CORE-ENGINE/tests/platform/tools1/test_containment_p4.py::test_posix_rlimits_applied` (`2be407b`): it used to assert the old flat cap (it failed on Linux with `129 <= 32`, where 129 = 97 UID tasks + 32). It now requires a bounded value and, on Linux, `MAX_PROCS` plus a fresh UID task count within 64.

## Evidence

**Before: full Linux suite at `ec1c093`** (M1 Night Shift tip; clean Ubuntu 24.04.5 clone, Python 3.12.3, pytest 9.1.1)
- 4,485 passed, **4 failed**, 187 skipped (plus 2 xfailed and 25 deselected).
- Log: `D:\jarvis-work\linux-runs\p6-linux-ec1c093-b\out\integ-full.txt`.
- All 4 failures are in the containment files: `test_containment_fixreview_p4.py` x2 (helper threads), `test_containment_p4.py::test_whole_child_tree_killed_on_timeout`, and `test_containment_review5_p4.py::test_r1_allowlisted_stdlib_work_still_runs`. The errors were `RuntimeError: can't start new thread` and `BlockingIOError: [Errno 11]`.

**Probe at `ec1c093`** (`D:\jarvis-work\linux-runs\p6-linux-nproc-probe\out\`)
- `integ-alone.txt`: the 3 containment files alone gave **67 passed, 5 skipped**.
- `integ-afterdaemon.txt`: the same files after `tests/platform/daemon` gave **2 failed**, 234 passed, 10 skipped. The failures need same-UID task pressure, which confirms the diagnosis.

**Intermediate run at `5eeaab0`:** `D:\jarvis-work\linux-runs\p6-linux-nproc-fix\out\fix-full.txt`, 4,495 passed, 1 failed, 187 skipped. The 4 EAGAIN failures were gone. The 1 failure was the old flat-cap assertion in `test_posix_rlimits_applied`, fixed in `2be407b`.

**After: full Linux suite at tree `2be407b`**
- **4,497 passed, 0 failed, 187 skipped** (plus 2 xfailed and 25 deselected, 1,056.88 s, `exit=0`).
- Log: `D:\jarvis-work\linux-runs\p6-linux-nproc-fix3\out\fix2-full.txt`, sha256 `ea95160602b1f9f29bc7fac05969481fe2c820ef2457c1f0c9b4de38f0c6e70f` (`SHA256SUMS.txt`). Driver tree line: `2be407b884beaefd4819d17b59744760f2e22db9`.
- The run user was `jarvisadmin`, not root. No `SKIPPED` line names `test_containment_nproc_linux.py`, so the new pressure and smoke tests ran.
- `62e6fc1` adds only the module docstring change on top of `2be407b` (`git diff --stat 2be407b 62e6fc1`: 1 file, +4/-1). The Linux evidence therefore covers the code of this tip, but no full run was made on `62e6fc1` itself.
- Later full Linux run on a tree that contains `62e6fc1`: `m1/review-fixes` `5d5a40d` (top of the stack), **4,573 passed, 0 failed, 187 skipped** (plus 2 xfailed and 25 deselected; `D:\jarvis-work\linux-runs\m1-revfix-5d5a40d\out\revfix-full.txt`, sha256 `67c2234d...7a27a`, unprivileged user, hash-verified).

**Windows:** the `tools1` directory gave 471 passed on `5eeaab0` and again on `03e20b3` (LOGBOOK-M1, entries 12:05 and 12:20). The Council noted it could not verify that number from artifacts. Later, a full Windows chunked run on `m1/host-pins` `45430f1` (contains `62e6fc1`) had all 21 chunks rc=0, 0 failed, `platform-tools1` 471 passed / 12 skipped / 1 deselected (`D:\jarvis-work\m1\logs\stack-tip-45430f1\SUMMARY.txt`).

**Council:** `D:\jarvis-work\council\COUNCIL-nproc-linux-r1-RULING.md`, **ACCEPT-WITH-CONDITIONS**.
- C1 (docstrings) is met by `03e20b3` (helpers) and `62e6fc1` (module).
- C2 (green full Linux run on the revised commit, unprivileged same-UID pressure regression through the normal spawn path, one-snapshot smoke test) is met at `2be407b`.

**Independent review:** `D:\jarvis-work\m1\REVIEW-small-branches-1211.md` §2 (Claude Opus, read-only, head `2be407b`), **PASS-WITH-FIXES**, no code defect found. The `/proc` parsing, the parent-side computation, the hard-limit clamp, the unchanged fail-closed path and the absence of `user=`/`group=` callers were all verified. Findings and status:
1. BLOCKING evidence gate: no full Linux result on the revised code. **Resolved** by the `2be407b` run above.
2. SHOULD-FIX: the module docstring. **Fixed** in `62e6fc1`.
3. NIT: `test_posix_rlimits_applied` edges (hard-limit clamp branch; ±64 window under parallel load). Not changed; the suite runs serially (no xdist).
4. NIT: pressure-test headroom under concurrent same-UID load. Not changed; acceptable for a serial suite.
5. NIT: macOS/BSD clause. Added in `62e6fc1`.
6. NIT: one `/proc` scan per contained spawn. Negligible; no action.

## Known gaps / UNVERIFIED items
- This is a **best-effort ceiling**, not an isolation boundary (Council dissent 1):
  - same-UID task arrivals or overlapping runs after the snapshot reduce the headroom, and exits after the snapshot can increase it;
  - restricted `/proc` visibility or a lower inherited hard limit can leave too little;
  - real UID 0 and processes with the applicable capabilities are exempt.
- The POSIX launch path still uses `preexec_fn` from a multithreaded daemon, with the documented deadlock risk (Council dissent 2).
- Live `--pids-limit` enforcement on the Night Shift host is **not verified**: no container engine has been used.
- The `62e6fc1` docstring commit was written after the review. It follows the review's suggested text but has not been re-reviewed.
- Recorded as a finding candidate, Medium, "Linux `RLIMIT_NPROC`" (Council `COUNCIL-open-items-pr-decisions-r1` §3 d). The fix belongs in the fix and audit evidence once verified.

## Stack / merge order
#83 -> #84 (`bundle/platform`) -> M1 Night Shift (`integrate/m1-night-shift`, `ec1c093`) -> `m1/pin-sandbox-base` (`4e2e808`) -> **this PR** (`m1/nproc-linux-fix`, `62e6fc1`) -> `m1/host-pins` (`45430f1`) -> `m1/review-fixes` (`5d5a40d`, PR 6, which carries the M1 integration review fixes). Master untouched. This PR is the "separate NPROC follow-up" that the M1 Night Shift Decision record refers to.

## Decision
Approve the Linux containment fix on `m1/nproc-linux-fix` through `2be407b`, subject to `COUNCIL-nproc-linux-r1`. The old flat `RLIMIT_NPROC` value caused thread and fork failures under same-real-UID load.
Set a pre-fork real-UID task estimate plus the configured allowance, clamped by the inherited hard limit, with conservative fallback. Document it as a best-effort UID ceiling. WP-04 supplies the separate container task cap.
Conditions: Before draft push, attach independent review and a green full Linux run on the revised tip. Retain the unprivileged same-UID pressure regression through the normal spawn path and the one-snapshot smoke test. Keep draft.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
