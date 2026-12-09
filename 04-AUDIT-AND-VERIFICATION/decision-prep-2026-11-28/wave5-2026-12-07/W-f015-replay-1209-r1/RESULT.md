STATUS: FINAL
Worker: F-002 Track 2A (F-015 sub-claim 2 + F-111). Branch fix/f015-objection-pending-replay, base aec1c87, commit 4ce0adb (not pushed).

## Diff stat
- 01-CORE-ENGINE/core/objection.py: 210 lines changed (+ ~182 / - 28)
- 01-CORE-ENGINE/security/protected_state_registry.py: 9 lines (rationale text + KNOWN_FILENAMES gains `objections.pending`, `objections.pending.tmp`)
- 01-CORE-ENGINE/tests/test_objection_durability.py: new, 18 tests
- 3 files, 511 insertions, 28 deletions. Nothing else touched. tests/test_objection.py is UNEDITED and passes.

## Design as implemented (D1-D6)
- `_stage_pending`: temp file, fsync, os.replace, POSIX dir fsync, BEFORE `_append_checkpoint`. Pending file `objections.pending`.
- `_reconcile` runs on open and at the start of every append, under both locks: row present -> clear pending (no duplicate); witnessed or not -> publish witness if missing, commit same seq, clear only after COMMIT. Stale-pointer repair via the CAS (best effort, monotonic).
- Malformed / hash-mismatched / not-extending-chain / witness-conflicting pending -> ValueError (verify_chain not intact, append refuses, nothing written, pending never deleted). Constructor does not raise; it logs and leaves refusal to verify/append.
- Legacy hash-only orphans: unchanged (`_checkpoint_orphans` only gained an `ignore_seq` for the pending's own witnessed seq).
- raise_objection still contains all exceptions.

## Judgment calls to flag for review (not ruling deviations, but the reviewers should look)
1. Staging fsyncs use a module alias `_fsync = os.fsync` captured at import. Reason: existing `test_objection.py::test_fsync_precedes_commit_and_failed_commit_orphans_recover` monkeypatches `os.fsync` and requires exactly one fsync per append; it must pass unedited.
2. A CAUGHT (live exception) failure after staging clears pending and leaves a legacy checkpoint orphan. Same test requires that a live injected INSERT failure is skipped (committed seqs 2,4,6), not replayed. Consequence: the caller was told "not recorded"; only a process kill leaves pending for replay. Residual: two consecutive CAUGHT commit failures still leave 2 legacy orphans (D5 semantics, rollback). F-111's crash case (kills) is fixed; the caught-failure variant is not wedge-proof. If the Council wants that closed too it needs a ruling because it conflicts with the unedited existing test.
3. Reads (history/current/verify_chain) report "pending objection awaiting replay" (not intact) when a valid replayable pending exists; open/append resolve it.

## Red-first evidence (unmodified base aec1c87 core + the new test file, scratch D:\jarvis-scratch\f015-base; output saved at D:\jarvis-scratch\f015-red-final.txt)
`13 failed, 3 passed` (16 tests at that time). Genuine reproductions (real child kill, payload really lost): `test_kill_after_pending_before_checkpoint_recovers_once` (assert False) and `test_kill_after_checkpoint_before_commit_recovers_same_seq[ckpt_done]` (`1 == 1 and False`: checkpoint witnessed, row never appears). F-111 `test_two_consecutive_kills_do_not_wedge` fails on base too. The remaining failures need new hooks/behaviour (`_repair_pointers`, `_commit_row`, `_fsync`, pending file). The 3 that pass on base are the preserved-behaviour tests (legacy single orphan, legacy double orphan, truncation/replacement). The `unwitnessed` test was added after that run (red-first not separately recorded; it is killed by mutation A5b).

## Mutation table (scratch copy D:\jarvis-scratch\f015-mut\ce; run set = test_objection_durability.py + test_objection.py)
| Mutation | Killed by | Result |
|---|---|---|
| A1 skip replay on open | 8 durability tests incl. test_kill_after_pending_before_checkpoint_recovers_once, test_kill_after_checkpoint_before_commit_recovers_same_seq[both], test_two_consecutive_kills_do_not_wedge, test_kill_during_replay_is_idempotent | KILLED |
| A2 replay without row-present check | test_kill_during_replay_is_idempotent | KILLED |
| A3 stage pending after checkpoint | test_pending_durable_before_checkpoint_order, test_kill_after_pending_before_checkpoint_recovers_once, test_kill_after_checkpoint_before_commit_recovers_same_seq[ckpt_done], test_two_consecutive_kills_do_not_wedge | KILLED |
| A4 clear pending before COMMIT (append) | test_kill_after_checkpoint_before_commit_recovers_same_seq[commit] + 7 others | KILLED |
| A4b clear pending before COMMIT (replay path) | test_kill_during_replay_is_idempotent | KILLED |
| A5 accept hash-mismatched pending | test_pending_mismatch_refuses_integrity[evidence] | KILLED |
| A5b accept pending not extending chain | test_unwitnessed_pending_not_extending_chain_refuses (first attempt via witnessed case survived because the witness check also caught it; test added) | KILLED |
| A6 relax `len(pending) > 1` | test_legacy_double_orphan_still_rollback, plus existing test_objection.py::test_multiple_pending_orphans_refuse_further_appends and test_valid_older_snapshot_and_coordinated_wipe_are_detected | KILLED |
Unmutated control: 18/18 pass. A3/A4 first run reported PATTERN NOT FOUND because of CRLF line endings in objection.py (file is all-CRLF, preserved); re-run with CRLF patterns, results above.

## Tests run (from 01-CORE-ENGINE, `python -m pytest -q -p no:cacheprovider --basetemp=D:\jarvis-scratch\f015-pt ...`), Windows only
- tests/test_objection_durability.py: 18 passed
- tests/test_objection.py: passed (unedited)
- tests/test_bootstrap.py, tests/test_protected_state_registry.py: passed
- Combined run of the four files: 91 passed. Files found importing core.objection / protected_state_registry: those three existing ones.
- NOT run (low memory): full suite, `python -m tools.interpreter_trace .`, registry drift scanner as a standalone call (test_protected_state_registry passes; the new literals do not match the scanner regex and are declared anyway).

## What Linux must verify
- The full hermetic suite (allowed failures: base list only) and `python -m tools.interpreter_trace .` (no new CRITICAL/HIGH).
- The real-kill tests (`os._exit(37)` in a child process) on POSIX with the fcntl lock path and the POSIX directory-fsync branch of `_fsync_dir` (not exercised on Windows); `test_pending_durable_before_checkpoint_order` additionally asserts a dir fsync between replace and checkpoint on POSIX.
- Kill harness uses os._exit (abrupt, no cleanup), not SIGKILL by signal; reviewers should read CHILD in the test file to confirm the kills are real processes.
- Registry drift scanner (`discover_undeclared_persistent_state_literals`) clean on Linux.
- Note: the working copy shows an LF->CRLF git warning for the new test file (autocrlf); no content issue.


## Council amendment 2026-12-10
Commit 828cb75 on fix/f015-objection-pending-replay (not pushed). Change: `_append_with_repair` only (had_tip_orphan guard; post-COMMIT clear wrapped, N3). Tests added to tests/test_objection_durability.py: test_two_consecutive_caught_failures_do_not_wedge[insert_trigger|begin_immediate], test_caught_failure_then_kill_after_checkpoint_recovers, test_witnessed_pending_conflicting_checkpoint_refuses, plus N3 test_post_commit_clear_failure_is_contained_and_not_duplicated. test_objection.py unedited.

Counts: durability + objection + bootstrap = 86 passed; test_protected_state_registry.py = 10 passed. Control (both objection files) clean.

| Mutation | Killing tests | Result |
|---|---|---|
| A1 skip replay on open | 9 durability tests (kill-recovery, two_consecutive_kills, both caught-failure params) | KILLED |
| A2 replay without row-present check | test_kill_during_replay_is_idempotent, test_post_commit_clear_failure_is_contained_and_not_duplicated | KILLED |
| A3 stage pending after checkpoint | test_pending_durable_before_checkpoint_order + 5 others | KILLED |
| A4 clear pending before COMMIT | test_kill_after_checkpoint_before_commit_recovers_same_seq[commit] + 10 others | KILLED |
| A5 accept mismatched pending | test_pending_conflicting_with_committed_row_refuses | KILLED |
| A6 relax len(pending) > 1 | test_legacy_double_orphan_still_rollback, test_objection.py::test_multiple_pending_orphans_refuse_further_appends, ::test_valid_older_snapshot_and_coordinated_wipe_are_detected | KILLED |
| R1 ignore = None | both caught_failures params, test_caught_failure_then_kill_after_checkpoint_recovers | KILLED |
| R2 drop witness row_hash match | test_witnessed_pending_conflicting_checkpoint_refuses | KILLED |
| F0 always clear on caught failure | both caught_failures params | KILLED |
| F1 never clear on caught failure | both caught_failures params, test_caught_failure_then_kill..., test_objection.py::test_fsync_precedes_commit_and_failed_commit_orphans_recover | KILLED |
Scratch copies and script: D:\jarvis-scratch\f015-amend-mut\ (run.py).

PR body disclosure text: "A call reported as sequence=None because of a caught failure that was immediately preceded by another failed call may still be recorded later, exactly once, by replay (at-least-reported-once; never duplicated by the module). A caller that retries the same objection after sequence=None may therefore produce a second row with the same correlation_id. RecordingResult remains diagnostic-only. Not fixed here (Review A N4-N8): interrupt path, Windows power-loss rename, partial pointer repair, _fsync alias, torn final checkpoint line. Still owed: Linux run, full suites, trace, drift scanner. The PR claims F-111 closed only after all of this passes on both OSes."
