STATUS: FINAL - VERDICT: PASS-WITH-NITS
Reviewer: Independent Reviewer A (fresh Claude agent, read-only on the worktree). Date: 2026-12-10.
Under review: D:\jarvis-work\build\wt-f015, branch fix/f015-objection-pending-replay, commit 4ce0adb on base aec1c87.
Binding scope: COUNCIL-f002-f006-scope-1209-r1 section 5 (Track 2A). Worker report: W-f015-replay-1209-r1.

## 1. Scope (PASS)
- `git diff --stat aec1c87 4ce0adb`: 3 files only: core/objection.py (+182/-28), security/protected_state_registry.py (9 lines), tests/test_objection_durability.py (new, 320 lines).
- `git diff --quiet aec1c87 4ce0adb -- tests/test_objection.py`: exit 0 (unedited).
- objection.py hunks: module `_fsync` alias; `__init__` (pending paths, reconcile under both locks, pointer repair); `_checkpoint_orphans` gains `ignore_seq`; new private helpers (`_fsync_dir`, `_stage_pending`, `_clear_pending`, `_fields`, `_read_pending`, `_classify_pending`, `_verify_all`, `_commit_row`, `_reconcile`, `_repair_pointers`, `_append_with_repair`); `_append` becomes a wrapper; `raise_objection` calls the new path. Public API, categories, MAX_EVIDENCE_BYTES and hash formats unchanged.
- Registry hunks: UNRESOLVED rationale text and two KNOWN_FILENAMES entries (`objections.pending`, `objections.pending.tmp`) only. Classification unchanged. Drift scanner over core/security/infrastructure: `[]` (clean). tests/test_protected_state_registry.py: 10 passed.

## 2. Required behaviour (D1-D6): holds for process kills
Crash-window walk (append path: reconcile -> stage -> checkpoint -> commit -> clear; all under append + checkpoint locks):
- Kill during tmp write / before replace: no pending, no checkpoint; equivalent to "never called". Tmp is overwritten next time.
- Kill after replace, before checkpoint: pending seq == len(checkpoints)+1, previous == tip -> replay publishes witness then commits. Tested.
- Kill after checkpoint fsync, before COMMIT: seq == len(checkpoints) and witness row_hash matches -> same-seq commit; `ignore_seq` stops the witnessed seq counting as an orphan. Tested.
- Kill after COMMIT, before clear: row present with equal hash -> "committed" -> clear, no duplicate. Tested (open_clear).
- Kill during replay (before commit / before clear): idempotent. Tested.
- Kill after clear, before pointer publish: next open/append repairs the newest row's pointer via CAS. Tested.
- Concurrency: reconcile runs under the kernel file lock (flock / msvcrt per handle), so two openers cannot double-replay.
- D3: malformed, hash-mismatched, non-extending, committed-row-conflicting and witness-conflicting pending all raise ValueError before any write; the constructor logs and continues, verify_chain reports not intact, append refuses, pending is never deleted. Unreadable pending (PermissionError) also fails closed (OSError caught by verify_chain/raise_objection).
- D5: legacy hash-only orphans unchanged (1 skipped, >=2 rollback); truncation/replacement unchanged. D6: raise_objection still catches Exception.
- Kill harness: CHILD is a real `subprocess.run` of a separate interpreter (`-I`) that calls `os._exit(37)` at a function boundary (no finally/atexit). Real process death, not SIGKILL by signal; acceptable for the named points. Linux run still owed (fcntl path, POSIX dir fsync branch, the order assert on POSIX).

## 3. Item 3 - the worker's judgment call (caught failures)
Facts I confirmed:
- A caught failure after staging clears pending and leaves a legacy orphan. Two consecutive caught post-checkpoint failures STILL wedge the log permanently. My test `test_two_consecutive_caught_failures_do_not_wedge` (trigger RAISE(ABORT) on INSERT twice, then drop it) FAILS on 4ce0adb: the next raise_objection returns `RecordingResult(None, False, 'ValueError')` forever.
- FINDINGS.md F-111 (line 295) was reproduced ONLY with injected caught faults at `BEGIN IMMEDIATE`, not kills. So F-111 as registered is NOT closed by this commit; only its crash variant is.
Ruling reading: within the LETTER of section 5 (D4 says "consecutive crashes" and the Council's own PASS test `test_two_consecutive_kills_do_not_wedge (F-111)` frames F-111 as kills), so this is not a ruling violation by the worker. It is a gap in the ruling versus its stated purpose ("fixes F-111"), and versus the owner condition that F-015/F-111 durability precede wiring.
The worker's claim that closing it "conflicts with the unedited existing test" is incorrect. A minimal fix that keeps test_objection.py unedited exists. Prototype in my scratch copy (core/objection.py `_append_with_repair` only):
```
row_hash = _hash(previous, fields)
had_tip_orphan = len(checkpoints) > (rows[-1]["seq"] if rows else 0)
...
except BaseException:
    try:
        if not had_tip_orphan:   # a second consecutive failure keeps pending for replay
            self._clear_pending()
    except OSError: ...
```
Result: durability 18 + test_objection.py (unedited) + my 3 tests = 58 passed. The first failure keeps today's skip semantics (the existing 2,4,6 test passes); a second consecutive failure retains pending, which the next open/append replays (or refuses while the fault persists) without adding checkpoints, so no second orphan and no wedge.
Disclosed trade-off: the second failed call's payload is later recorded although its caller got `sequence=None` (at-least-reported-once, never duplicated). RecordingResult is diagnostic-only (D6), so I judge this acceptable.
Recommendation: adopt this fix plus a named test in this PR (allowed files only; no ruling text is broken). Because it changes what `sequence=None` means for a second consecutive failure, ask the Council for a short amendment (or note) that brings the caught variant of F-111 into D4 and accepts that semantic. If it is not adopted, the PR body and register must say "F-111 crash variant fixed; caught-failure variant (the registered reproduction) OPEN". The PR must not claim F-111 closed as it stands.

## 4. Tests and mutations (Windows, scratch copy D:\jarvis-scratch\f015-revA\ce; no full suite)
- Unmutated: tests/test_objection_durability.py + tests/test_objection.py = 55 passed.
- Named mutations, run set = both files: A1 skip open replay KILLED (8+ tests); A2 no row-present check KILLED (test_kill_during_replay_is_idempotent); A3 stage after checkpoint KILLED (order test + 4); A4 clear before COMMIT (append) KILLED; A4b clear before COMMIT (replay) KILLED; A5 accept hash mismatch KILLED (mismatch[evidence]); A6 relax `> 1` KILLED (legacy double orphan + 2 existing tests).
- My mutations: R3 drop staging fsync KILLED (order test); R4 keep pending on every caught failure KILLED (existing test_fsync_precedes_commit_...); R5 drop constructor pointer repair KILLED.
- SURVIVORS (test gaps): R1 `ignore = None` (witnessed pending counted as an orphan) and R2 drop the witness row_hash match in `_classify_pending`. Both survive the PR's tests. My tests `test_caught_failure_then_kill_after_checkpoint_recovers` (legacy orphan + kill after checkpoint) and `test_witnessed_pending_conflicting_checkpoint_refuses` pass on 4ce0adb and KILL R1 and R2. Scratch file: D:\jarvis-scratch\f015-revA\ce\tests\test_reva_extra.py.

## 5. Nits (non-blocking unless stated)
- N1 (claim, must fix in PR text): see section 3; no "fixes F-111" without the caught-variant fix.
- N2 (tests): add the two R1/R2-killing tests (section 4); the R1 path (caught failure then kill) is a realistic production sequence.
- N3: the post-COMMIT `self._clear_pending()` is outside the try. An unlink/dir-fsync OSError after a successful COMMIT (e.g. Windows AV sharing violation) makes raise_objection report `sequence=None` for a committed row and skip the publish. Recovery is correct (next reconcile sees "committed"), but the diagnostic is wrong. Wrap it: log and continue.
- N4: KeyboardInterrupt/SystemExit hit the `except BaseException` clear path, so an interrupt leaves a legacy orphan, not a replayable pending, and raise_objection does not report it. Same root cause as section 3; the section-3 fix limits it to one orphan.
- N5 (Windows durability): no directory fsync, and os.replace is not write-through. On POWER LOSS (not process kill) the rename may be lost while the later checkpoint fsync survives, which leaves a legacy orphan and loses the payload. Disclose in the PR; process-kill behaviour is unaffected.
- N6: `_reconcile` repairs only the replayed row and the newest row. A pointer left stale by an earlier kill, for a different mission, stays stale until that mission appends again (current() reports "stale"; no data loss). Disclose.
- N7: the `_fsync = os.fsync` alias exists only to keep the existing test's fsync count. Acceptable; say so in the PR body.
- N8: a torn final checkpoint line (power loss mid-write) still reads "malformed checkpoint" (wedge). This predates the PR; record it as a follow-up, not a regression.

## 6. Verdict
PASS-WITH-NITS. D1-D6 hold for process kills; scope is clean; 7/7 named mutations killed; registry drift clean.
Condition before the draft is lifted: resolve N1, either by adopting the section-3 fix (preferred; Council note recommended) or by narrowing the F-111 claim. Linux kill/fcntl run and full suites remain owed per section 5 of the ruling.
