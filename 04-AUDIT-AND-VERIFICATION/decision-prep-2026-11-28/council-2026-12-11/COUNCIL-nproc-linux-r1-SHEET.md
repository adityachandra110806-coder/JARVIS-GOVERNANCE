# COUNCIL-nproc-linux-r1 — question sheet (prepared by Claude, 2026-12-11)

You are the JARVIS Council: an independent, READ-ONLY reviewer that issues a RULING. You change no
file. Owner Aditya delegated rulings to the Council (G-3, 2026-11-28); he can overrule. Second-person
check: pending (Javed).

## Question
Should branch `m1/nproc-linux-fix` (commit 5eeaab0) change how the Linux containment applies
RLIMIT_NPROC, as described below? Rule ACCEPT / ACCEPT-WITH-CONDITIONS / REJECT, with reasons,
conditions and any dissent.

## Facts (verify them yourself in the files named)
- Repo worktree: D:\jarvis-work\m1\nproc (read it). File:
  `01-CORE-ENGINE/jarvis_platform/tools/containment.py`. Module docstring: "Best-effort containment
  for model-written code. NOT A SECURITY SANDBOX" (owner Decision 14). Layer 1 = OS rlimits applied
  fail-closed in preexec_fn; layer 2 = Python audit hook in the child. The real per-tree process limit
  on the Night Shift host is the container sandbox's pids limit (WP-04, `jarvis_platform/sandbox/`).
- Before: `posix_preexec` set RLIMIT_NPROC = `limits.max_processes` (dataclass default 8; production
  `_common.default_limits()` uses 32).
- Linux semantics: RLIMIT_NPROC is checked against ALL tasks (threads) of the caller's REAL uid, not
  the child's own tree.
- Evidence: full Linux suite on integrate/m1-night-shift ec1c093 (VirtualBox clone of
  jarvis-cleanbase, Ubuntu 24.04, Python 3.12.3): 4 failed / 4485 passed, all 4 in
  tests/platform/tools1 containment tests, errors "can't start new thread" and fork EAGAIN.
  Output: D:\jarvis-work\linux-runs\p6-linux-ec1c093-b\out\integ-full.txt.
  Probe on a fresh clone: the 3 failing files ALONE = 67 passed, 0 failed; the same files run AFTER
  tests/platform/daemon (which leaves threads alive) = 2 failed (EAGAIN).
  Output: D:\jarvis-work\linux-runs\p6-linux-nproc-probe\out\.
  Consequence claimed: under the production daemon (uid jarvis, many threads) every contained child
  would fail to start threads on Linux (fail-closed availability failure).
- Change (5eeaab0): new `_uid_task_count(uid)` sums `Threads:` from /proc/<pid>/status for processes
  whose real Uid == uid; `posix_nproc_limit(max_processes)` returns count + max_processes on Linux,
  the bare value elsewhere or if /proc is unreadable (strict fallback). Computed in the parent
  before fork; the hard-limit clamp is unchanged. New tests:
  `01-CORE-ENGINE/tests/platform/tools1/test_containment_nproc_linux.py`.
  Windows tools1: 471 passed. Full Linux re-run on 5eeaab0: in progress at the time of this sheet.

## Points to rule on
1. Is the diagnosis right?
2. Is "current uid task count + max_processes" an acceptable meaning for this best-effort layer
   (still caps a fork bomb at max_processes MORE tasks; budget shared with the uid's other
   processes; snapshot race), or must it be done differently (e.g. dedicated uid per run, cgroup
   pids.max, or keep the bare value and accept the failure)?
3. Is the fallback (bare value when /proc is unreadable) correctly fail-closed?
4. Any condition before it may be pushed as a draft PR (e.g. a docstring/label change, a test).

## Output format
Write your ruling as your final message:
RULING: <ACCEPT | ACCEPT-WITH-CONDITIONS | REJECT>
REASONS: numbered
CONDITIONS: numbered (or none)
DISSENT / RISKS: numbered (or none)
Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).
