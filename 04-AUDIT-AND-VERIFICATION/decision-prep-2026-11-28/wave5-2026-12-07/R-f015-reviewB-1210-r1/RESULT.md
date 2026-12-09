STATUS: FINAL - VERDICT: PASS-WITH-NITS
Reviewer: Independent Reviewer B (fresh Claude agent, read-only on the worktree; no Codex). Date: 2026-12-10.
Under review: D:\jarvis-work\build\wt-f015, branch fix/f015-objection-pending-replay, commits 4ce0adb + 828cb75 on base aec1c87.
Binding: COUNCIL-f002-f006-scope-1209-r1 section 5, as amended by COUNCIL-f002-f006-scope-1210-r1a-amend. Worker report W-f015-replay-1209-r1 (including the amendment section).
I formed this view and ran all checks before reading Review A. Worktree `git status --short` was clean before and after.

## 1. Scope (PASS)
- `git diff --stat aec1c87 828cb75`: 3 files: core/objection.py (+194/-28), security/protected_state_registry.py (9), tests/test_objection_durability.py (new, 407). tests/test_objection.py has no diff (unedited).
- Registry hunks: `@@ -193` (UNRESOLVED rationale text) and `@@ -288 +290,2` (KNOWN_FILENAMES gains `objections.pending`, `objections.pending.tmp`). Classification is unchanged. Inside the allowed region.
- objection.py hunks: the module `_fsync` alias; `__init__` (open path: pending paths, reconcile under both locks, pointer repair); `_checkpoint_orphans(ignore_seq)`; new private helpers; the `_append` body moves to `_append_with_repair`; `raise_objection` body (2 lines). Public signatures, categories, MAX_EVIDENCE_BYTES and hash formats are unchanged.
- Amendment commit `git diff 4ce0adb 828cb75`: objection.py touches only `_append_with_repair` (the had_tip_orphan guard and the wrapped post-COMMIT clear, N3). The rest is tests in test_objection_durability.py. This matches "nothing else in the module changes".
- Nit S1: the 2-line `raise_objection` body edit is strictly outside "_append, open/replay path, private helpers". It is the minimal call-site change and the public signature and D6 containment are unchanged. Not blocking. Mention it in the PR hunk list.

## 2. Required behaviour, checked from my own angles
Code walk (append = reconcile -> stage(tmp, fsync, replace, dir-fsync on POSIX) -> checkpoint(fsync) -> BEGIN/INSERT/head/COMMIT -> clear; all under the threading lock and the kernel file lock):
- D1: staging happens strictly before `_append_checkpoint`. The order test spies on fsync, replace, checkpoint, commit and clear.
- D2: `_classify_pending` gives "committed" (row present, hash equal, clear only) or "replay" (seq == len+1: publish the witness, then commit; seq == len with a matching witness row_hash: commit the same seq). Clear is called only after `_commit_row` returns. The pointer is repaired through the monotonic CAS.
- D3: malformed JSON, a wrong key set, a hash mismatch, a non-extending previous, seq <= last, a committed-row conflict and a witness conflict all raise before any write. The constructor logs and does not raise. verify_chain reports not intact. Appends refuse. The pending file is never unlinked on these paths.
- D5: `_checkpoint_orphans` gains only `ignore_seq` for the pending's own witnessed seq. The single-orphan skip, `> 1` rollback, truncation and replacement logic are textually unchanged.
- D6: `raise_objection` still catches Exception.
- Amended D4: a caught failure with an existing tip orphan keeps pending. While the fault persists, the next call fails inside `_reconcile` before staging, so it adds no checkpoint and no stage.
- Kill harness: CHILD is a separate `python -I` process started with `subprocess.run`. It calls `os._exit(37)` at a patched function boundary (no finally, no atexit), and the parent asserts returncode 37. These are real process deaths, not simulated ones. This is self-termination, not an external SIGKILL. It is equivalent for process-crash durability and does not model power loss.

My own probes (scratch D:\jarvis-scratch\f015-revB\, Windows; script probe_revb.py in my session scratchpad):
- P1, two real processes appending concurrently (60 each): 120 rows, 120 unique correlation_ids, the exact expected set, verify_chain intact, both exit 0, no failed result. The kernel lock serialises reconcile and append across processes.
- P2, kill at `os.replace` (tmp written, pending not published): no pending, stray tmp left. Reopen gives intact and empty. The next append is seq 1. The stray tmp is harmless.
- P3, kill after staging (no witness), then a reopen whose replay writes the checkpoint and is killed before COMMIT: the third open replays via the seq == len path. Result: 1 row, 1 checkpoint line, intact, pending cleared. This exercises a replay-path window that the PR's tests do not.
- P4, caught INSERT failure (legacy orphan seq 2), then a caught OSError inside `_append_checkpoint` with the orphan present: pending is kept unwitnessed (seq == len+1). Readers report "uncommitted checkpoint". The next append replays it (seq 3) and then commits its own payload (seq 4). Intact, history [0, 2, 3], no duplicate.
- P5 (semantic note, see N-B2): a FIRST caught failure whose `_clear_pending` also raises OSError leaves pending behind. The next append replays that payload although its caller got None and the previous call had not failed. It is still recorded exactly once and the log is intact.
- P6, stray garbage `objections.pending.tmp`: ignored. Intact; the next append succeeds.
- Hash chain and witness after replay: the replayed row reuses the staged previous/row_hash, which `_read_pending` re-derives from the fields. The test asserts the checkpoint bytes are unchanged for a witnessed replay, and verify_chain (row chain + watermark + witness) is intact in every probe.
- Duplicate correlation_id: the only new duplicate path is a caller retrying after a `None` that is later replayed. The module itself never writes a seq twice (A2 and my B4 kill it). It is disclosed in the code comment and the worker's PR text.
- Windows rename durability: there is no directory fsync on nt, and os.replace is not write-through. Power loss can drop the rename after the checkpoint fsync. That loses the payload as a legacy orphan; it does not wedge. Disclosed as Review A N5. Process kills are unaffected.

## 3. Tests and mutations (scratch D:\jarvis-scratch\f015-revB\tree, `git archive` of 828cb75; no full suite)
- Unmutated: test_objection_durability.py + test_objection.py (unedited) + test_protected_state_registry.py = 70 passed.
- Drift scanner `discover_undeclared_persistent_state_literals(['core','security','infrastructure'])` = [] (clean).
- Run set = both objection files, `-x`; every mutation's pattern was asserted unique before the run:
| Mutation | Result | First killing test |
|---|---|---|
| A1 skip replay on open | KILLED | test_kill_after_pending_before_checkpoint_recovers_once |
| A2 no row-present check | KILLED | test_kill_during_replay_is_idempotent |
| A3 stage after checkpoint | KILLED | test_kill_after_pending_before_checkpoint_recovers_once |
| A4 clear before COMMIT (replay path) | KILLED | test_kill_during_replay_is_idempotent |
| A5 accept witness-conflicting pending | KILLED | test_witnessed_pending_conflicting_checkpoint_refuses |
| A6 relax `> 1` to `> 2` | KILLED | test_legacy_double_orphan_still_rollback |
| R1 `ignore = None` | KILLED | test_two_consecutive_caught_failures_do_not_wedge[insert_trigger] |
| R2 drop witness row_hash match | KILLED | test_witnessed_pending_conflicting_checkpoint_refuses |
| F0 always clear on caught failure | KILLED | test_two_consecutive_caught_failures_do_not_wedge[insert_trigger] |
| F1 never clear on caught failure | KILLED | the same; also KILLED by the UNEDITED test_objection.py alone (test_fsync_precedes_commit_and_failed_commit_orphans_recover), as the amendment requires |
| B1 (own) drop the extends-chain check | KILLED | test_unwitnessed_pending_not_extending_chain_refuses |
| B2 (own) drop the pending hash re-derivation | KILLED | test_pending_mismatch_refuses_integrity[evidence] |
| B3 (own) replay skips publishing the missing witness | KILLED | test_kill_after_pending_before_checkpoint_recovers_once |
| B4 (own) append skips reconcile | KILLED | test_two_consecutive_caught_failures_do_not_wedge[insert_trigger] |
| B5 (own) had_tip_orphan off by one (always true) | KILLED | test_two_consecutive_caught_failures_do_not_wedge[insert_trigger] |
The source was restored after the run.

## 4. Nits (none blocking)
- N-B1 (S1 above): list the `raise_objection` body edit in the PR's hunk list.
- N-B2: the accepted-meaning text ("a None preceded IMMEDIATELY by another failed call may be replayed") is narrower than the code. P5 shows a double fault (a caught failure plus a failed clear) also replays a first-failure payload. The code comment's broader wording is accurate. Make the PR body match the comment, or add "or when clearing the stage itself failed".
- N-B3: every append now runs a CAS publish for the previous newest row, plus one extra CampaignStateStore open. This is cost only; it is monotonic and swallowed on error.
- N-B4: P3 (kill during an unwitnessed replay after it publishes the witness) is not a named test. Optionally add it in 2A or a follow-up.
- Agree with Review A N4-N8 (interrupt path, Windows power-loss rename, partial pointer repair, `_fsync` alias, torn final line). The amendment already requires disclosing them.

## 5. Verdict
PASS-WITH-NITS. Scope is clean; test_objection.py is unedited; amended D1-D6 hold under real child-process kills, caught failures and two-process concurrency; 10/10 required mutations and 5/5 of my own are KILLED; the registry drift scanner is clean.
Still owed per the ruling (not a defect of this diff): the Linux run (fcntl lock path, POSIX dir-fsync branch and order assert, real kills), the full hermetic suites on both OSes and `tools.interpreter_trace`. The PR must not claim F-111 closed until those pass.
Comparison with Review A (read afterwards): consistent. Review A's R1/R2 survivors and its caught-failure gap are closed by 828cb75, and I re-killed them. My added angles: P1-P6, B1-B5, and F1 run against the unedited file alone.
