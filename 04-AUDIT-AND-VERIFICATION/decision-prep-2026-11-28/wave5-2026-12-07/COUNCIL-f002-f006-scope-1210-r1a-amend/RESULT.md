STATUS: FINAL
Ruled by: Council (delegated by Aditya)
Date: 2026-12-10

# COUNCIL-f002-f006-scope-1210-r1a-amend: amendment to COUNCIL-f002-f006-scope-1209-r1 section 5 (Track 2A)

Fresh, read-only Claude agent; no Codex. Aditya may overrule. Second-person check: pending (Javed).
Amends section 5 only. Everything else in 1209-r1 stands. Inputs: W-f015-replay-1209-r1, R-f015-reviewA-1210-r1.

## Verified by the Council (own scratch copy D:\jarvis-scratch\f015-council, `git archive` of 4ce0adb, Windows)
- FINDINGS.md:295: F-111 was registered from a CAUGHT fault injected at `BEGIN IMMEDIATE`, not a kill.
- On 4ce0adb, two consecutive caught post-checkpoint failures still wedge the log: every later `raise_objection` returns `RecordingResult(None, False, 'ValueError')`. Reproduced two ways: Review A's INSERT trigger, and the Council's own `_commit_row` raising `OperationalError('database is locked')`, which is what a failed BEGIN IMMEDIATE does.
- Review A's 3-line fix (`had_tip_orphan` guard in `_append_with_repair`) was applied. Result: test_objection.py (unedited) + test_objection_durability.py + Review A's 3 tests + the Council test = 59 passed.
- Removing the guard (F0) brings back both wedge tests (KILLED).
- R1 (`ignore = None`) and R2 (no witness row_hash match) both survive the PR's own 55 tests.
  - R1 is KILLED by `test_caught_failure_then_kill_after_checkpoint_recovers` (and by both wedge tests).
  - R2 is KILLED by `test_witnessed_pending_conflicting_checkpoint_refuses`.
- The worker's report breaks no ruling. The gap was in the ruling: D4 said "crashes", but section 1 states F-111 as the caught-fault case.

## Decision (1): YES. Track 2A must close the caught-failure variant of F-111 in this PR.
Reasons:
- The owner condition (wiring only after F-015/F-111 durability) refers to F-111 as registered.
- The fix is small and stays inside the files and region already allowed.
- No existing test changes.

## Decision (2): allowed change
D4 is amended to read: "Two or more consecutive failures, whether process kills or caught exceptions anywhere after staging (including at BEGIN IMMEDIATE, INSERT or COMMIT), never wedge the log. Every payload that is replayed appears exactly once."

Allowed files: unchanged from section 5. No new files beyond those listed below.
- `core/objection.py`, `_append_with_repair` only:
  - Before staging, compute `had_tip_orphan = len(checkpoints) > (last committed row seq, or 0)`.
  - On a caught failure, clear pending ONLY if `not had_tip_orphan`. Otherwise keep pending for replay.
  - Nothing else in the module changes for this amendment.
  - Optional (Review A N3): wrap the post-COMMIT `_clear_pending()` so that an OSError is logged and the call continues. Reconcile already treats a committed pending as "committed". If adopted, add a test.
- `tests/test_objection_durability.py`: add the tests below there. A separate new test file is NOT allowed.
- `tests/test_objection.py` stays UNEDITED and must pass.

Behaviour required:
- A first caught failure keeps today's semantics: the pending file is cleared and one legacy orphan is skipped (D5).
- A caught failure while a tip orphan already exists keeps pending.
  - The next open or append replays it once.
  - While the fault persists, the next call refuses (reported `sequence=None`) and adds NO checkpoint and NO stage. So there is never a second legacy orphan.
- Accepted new meaning, which must be stated in the docstring comment and the PR body: a call reported as `sequence=None` because of a caught failure that was IMMEDIATELY preceded by another failed call may still be recorded later, exactly once, by replay.
  - Recording is at-least-reported-once, never duplicated by the module.
  - A caller that retries the same objection after `None` may produce a second row with the same correlation_id. Disclose this. RecordingResult stays diagnostic-only (D6).

Required tests (names binding, in tests/test_objection_durability.py):
- `test_two_consecutive_caught_failures_do_not_wedge`, parametrized `[insert_trigger, begin_immediate]`.
  - begin_immediate injects the fault before any SQL in `_commit_row` runs, or at the BEGIN statement itself.
  - Assert the third call still returns `None` while the fault persists and adds no checkpoint line.
  - Then clear the fault. The next call succeeds, `verify_chain` reports intact, and history equals `[0, second-failed payload, new]` with no duplicate.
- `test_caught_failure_then_kill_after_checkpoint_recovers` (Review A, kills R1).
- `test_witnessed_pending_conflicting_checkpoint_refuses` (Review A, kills R2; pending file must survive).

Required mutations (record each in the PR body; run set = both objection test files):
- A1-A6 as in section 5, re-run on the amended code.
- R1 `ignore = None`.
- R2 drop the witness row_hash match in `_classify_pending`.
- F0 always clear pending on a caught failure (guard removed).
- F1 never clear pending on a caught failure. It must be killed by the unedited `test_objection.py::test_fsync_precedes_commit_and_failed_commit_orphans_recover`.

All must be KILLED.

Disclose in the PR body, not fixed here: Review A N4-N8 (interrupt path, Windows power-loss rename, partial pointer repair, `_fsync` alias, torn final checkpoint line). The section 5 Linux run, full suites, trace and drift scanner are still owed.

## Decision (3): not applicable
Decision (1) is YES. The PR may claim "fixes F-015 sub-claim 2 and F-111 (crash and caught-failure variants)" only when everything above passes on both OSes. Until then the PR stays draft, and its body must not claim that F-111 is closed.

Both section 7 reviews must be given this amendment together with 1209-r1. Review A's verdict carries over only after a re-check of the amended diff against this file.
