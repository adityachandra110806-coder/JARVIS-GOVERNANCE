> **SUPERSEDED 2026-12-15** by `02-DOCUMENTATION/04-reports-and-reviews/SECOND-PERSON-ANSWER-SHEET-2026-12-15.md` in the code repository (docs branch stacked on PR #94). The merge directions for #60, #49 and #50 below, and for #65 and #68 in the 12-09 answer sheet, are withdrawn: do not merge or reopen them from this guide; their commits are already inside PR #94. The PRs this guide lists were closed unmerged on 2026-12-09. Everything below is kept as history only (finding JV-GOV-1751).

# JARVIS merge-day guide for Javed (prepared 2026-12-07, refreshed 2026-12-08, for about 2026-12-21)

Claude prepared this guide for Aditya to pass on. Claude merges nothing; you do the merges. It replaces
`JARVIS-MERGE-ORDER-2026-12-04.md` and section 1 of issue #51, which list only 19 PRs. Nine PRs have been
opened since then (#52-#60). A one-page brief for each open PR is in
`JARVIS-REVIEW-BRIEFS-FOR-JAVED-2026-12-21.md`.

- Master is still `aec1c87`. There are **28 open PRs**: #31-#34 and #36-#60, with no #35 or #51 (#51 is
  the handoff issue).
- **24 of them can be merged** in the order below.
- **Close #55 without merging.** #59 supersedes it: the same change, rebased onto #33 so that it no
  longer conflicts with #31/#33.
- **#49, #50 and #60 are drafts** and must not be merged yet (section 3).
- Every step below was trial-merged on 2026-12-08 in a throwaway local copy, which was never pushed. The
  result is at the end of this guide.

Before you start, check that master is still `aec1c87` and that no PR head has moved since the heads
listed in the trial-merge section. If one has moved, merge it anyway but watch for new conflicts.

## 1. Step-by-step merge list

"Retarget" means: on the PR page, Edit, then change the base branch to `master`. Do this after the PR
it was stacked on has merged. GitHub then shows only the PR's own commits.

| Step | PR | Title (short) | Action |
|---|---|---|---|
| 1 | #37 | test(f122): Windows F-122 strict-xfail tests become regression tests | Merge |
| 2 | #38 | test(f122): POSIX strict-xfail test becomes a regression | Merge (after #37) |
| 3 | #45 | test(f138): scope the fake os.fstat for pytest 9.2 (+ register F-138..F-140, F-140 `live` marker) | Merge |
| 4 | #46 | test(f139): SSRF IPv6-zone case uses an interface that exists | Merge |
| 5 | #47 | docs(runbook): pin pytest==9.2.0 in Stage 4 | Merge (after #45) |
| 6 | #52 | test(path_containment): fix the cross-drive filesystem-root test | Merge (independent) |
| 7 | #31 | fix(f127): interpreter_trace scanner coverage, stale-copy pruning, file closure | Merge |
| 8 | #33 | fix(f110): interpreter_trace reads BOM sources; exits non-zero on incomplete scans | **Retarget to master**, then merge, in the same sitting as #32 |
| 9 | #32 | docs(runbook): Stage 7 stops on any non-zero interpreter_trace exit | Merge right after #33. It is #33's companion; never merge one without the other. |
| 10 | #59 | fix(interpreter_trace): close the 21 pinned taint-tracer blind spots (rebased on #33; supersedes #55) | **Retarget to master**, then merge (it was stacked on #33's branch `fix/f110-bom-and-incomplete-scan-exit`). Then **close #55** with a pointer to #59. |
| 11 | #36 | fix(f126): close every guard-store SQLite connection | Merge |
| 12 | #34 | docs(findings): land the F-134 owner ruling on master | Merge |
| 13 | #39 | docs(findings): register update after PRs #13-#28 | Merge. It **conflicts** with #34 in `FINDINGS.md`; resolve as described in **Conflict A** below. |
| 14 | #48 | docs(findings): Gate B credit on F-092; F-017 partially closed | **Retarget to master**, then merge (it was stacked on #39) |
| 15 | #53 | docs(findings): merge duplicate rows, F-131/F-132 order, F-093/F-094 refs | **Retarget to master**, then merge (it was stacked on #48) |
| 16 | #58 | docs(findings): register reconciliation of 19 rows | **Retarget to master**, then merge (it was stacked on #53) |
| 17 | #40 | docs(f032): the repository does not read the planner/Ollama settings | Merge |
| 18 | #41 | docs(f080): write_file hardlink rejection is best-effort | Merge |
| 19 | #42 | docs(f021): per-step configuration lifetime in the runbook | Merge |
| 20 | #43 | docs(f086): reconcile the original 14 campaign folders | Merge |
| 21 | #44 | docs(f033): define the scoped H0-bypass audit task | Merge |
| 22 | #54 | docs(claude-md): missing daemon entry point; unverified-item count | Merge |
| 23 | #56 | ci: add the hermetic test workflow (Ubuntu 24.04 + Windows, Python 3.12) | Merge |
| 24 | #57 | test: fix CI-environment preconditions in two tests | **Retarget to master**, then merge (it was stacked on #56) |
| close | #55 | fix(interpreter_trace): close the 21 pinned taint-tracer blind spots | **Close without merging** after step 10. #59 carries the same change. |

Steps 17-22 are docs only and can go in any order. If you would rather leave #39 to last, merge #39 →
#48 → #53 → #58 in a row. Do not merge #48, #53 or #58 before #39.

### Conflict A: #34 then #39, in `02-DOCUMENTATION/04-reports-and-reviews/FINDINGS.md` (documented)

The trial merge showed two conflict hunks.

1. **Main-table block F-129..F-140.**
   - Take **#39's side** for rows F-129 to F-137. #39's F-134 row already carries #34's wording and adds a
     "Disposition note (2026-12-03)". Every #39 row in this block contains the #34/master text and adds
     to it.
   - **Then keep the three rows F-138, F-139 and F-140 from the HEAD side.** They come from #45, which is
     already merged at step 3, and #39 does not have them.
   - Careful: picking "accept theirs" for the whole hunk **silently deletes F-138..F-140**. That was not
     visible in the 2026-12-06 notes.
2. **Change-history block.** HEAD's side is empty; take #39's two lines, dated 2026-12-03 and 2026-12-04.
   The 2026-11-28 F-134 history line from #34 stays, and it appears exactly once.

**Check:** after resolving, `git diff origin/docs/findings-register-2026-12-03 -- 02-DOCUMENTATION/04-reports-and-reviews/FINDINGS.md`
shows only **3 added lines** (the F-138..F-140 rows).

After #48, #53 and #58 merge (all three merged cleanly in the 2026-12-08 trial):
- The register runs F-120 ... F-130, **F-131, F-132**, F-133 ... F-140, in order. #53 puts F-131
  before F-132.
- There are 133 finding rows in the register's section tables and no duplicates. Later summary tables
  list some IDs again; that is expected.
- The F-134 cell is #39's (which includes #34's ruling), and its 2026-11-28 history line appears once.

If you use GitHub's web conflict editor instead of a local merge, apply the same result.

### #55 conflict: resolved by #59 (2026-12-07)

The 2026-12-07 trial found that #55 conflicted with #31 and #33 in `tools/interpreter_trace.py` (the
BOM read and the test-file skip rule) and in `tests/test_fable_periph_interpreter_trace.py`. Claude
rebased the same change onto #33's branch as **#59** (one signed commit, `999b809`):
- where #33 already did the same thing, #33's version is kept: the F-110 BOM read, the skip rule, and
  #31's stronger assertion;
- everything else from #55 is unchanged.

A fresh Claude agent reviewed the rebase: PASS (nothing lost from #55, nothing weakened from #31/#33).
In the 2026-12-08 trial, #59 merged cleanly right after #33/#32.

#55 was left untouched to avoid a force-push; close it. #55's owner APPROVE (2026-12-06) covers the
content, and your review of #59's diff covers the rebase.

## 2. Expected CI after key steps

CI (#56) is informational, not a required check. The analysis is in the comment on #56. Its first run on
`aec1c87` failed 6 tests on Windows and 3 on Ubuntu:

| After step | Expected CI state |
|---|---|
| 1-2 (#37, #38) | The F-122 strict-XPASS failures are gone (2 on Windows; the POSIX one on Ubuntu needs #38). |
| 3 (#45) | The F-138 os.fstat failure is gone on both runners. |
| 6 (#52) | The Windows cross-drive `test_is_within_filesystem_root` failure is gone. |
| 23 (#56) | The workflow itself exists on master from here. Before this step, CI runs only on PRs that contain the workflow file. Three CI-environment failures remain: two Windows 8.3 short-path failures in `test_h0.py::test_scope_report_checks_runtime_target_and_parent`, and the Ubuntu toolcache-Python failure in `test_f108_proposal.py::test_pipe_holding_descendant_has_bounded_reader_wait`. |
| 24 (#57) | **Master should be green on both runners**, except for the new intermittent candidate below. #57 fixes the short-path test (realpath) and skips the f108 test, with a reason, when the interpreter is not root-owned. On the Gate B VM and the target host, which use a root-owned system Python, that test still runs. |

So: master turns green after #37/#38 + #45 + #52 + #57, the last of which needs #56 as its base.

Two intermittent failures are unrelated to any PR:
- If `test_parent_deadline_with_independent_blocked_process` (F-092 A5 timing) fails once on a slow
  runner, rerun it.
- New on 2026-12-07, in #57's CI run on both runners: `test_patch.py::test_processes_get_exactly_one_shared_recovery_admission`.
  - What happened: one process got `database is locked`, and the other three then got
    `BrokenBarrierError`, so there were zero winners.
  - It fails closed (never two winners) and passed in #56's run and locally.
  - It is recorded as a candidate finding for Council/Aditya (see the comment on #57).
  - If it shows up, rerun and note it; do not treat it as caused by the PR being merged.

## 3. Do not merge (yet)

| PR | Why not |
|---|---|
| #49 (DRAFT) B6 KillSwitch CP-07/08 | Owner decision 2026-12-06: approved for your **security review** only. It stays a draft until the disposable-VM systemd proof evidence (P1-P4) is accepted. Open items listed on the PR: H3/L3 descriptor identity, M1 real ownership/ACL checks, M2 demo→tests coupling. |
| #50 (DRAFT) B6 follow-up, stacked on #49 | Approved for review; merge only after #49. When that time comes, merge #49, retarget #50 to master, then merge #50. In the 2026-12-08 trial, both still merge cleanly onto the combined tip (checked with `git merge-tree`, not merged). |
| #60 (DRAFT) fix(f109) blank `JARVIS_AUDIT_DB` refused | Owner decision 2026-12-07: **APPROVE (implementation)**. **Your review is the merge precondition.** It changes the protected `core/bootstrap.py`. It merges cleanly onto the combined tip (`git merge-tree`, 2026-12-08), but **conflicts with #49 in `core/bootstrap.py`** (also confirmed with `git merge-tree`). Whichever of #49/#60 lands second must be rebased and re-verified. |
| #55 fix(interpreter_trace) 21 blind spots | **Close, superseded by #59** (step 10). Do not merge. |

**PRs whose Decision is still pending:** none blocks merging.
- Every non-draft PR has its required Decision: an owner APPROVE, or a Council ruling under the G-3
  delegation.
- #52, #54 and #57 need no owner Decision: they are not finding fixes and change no protected file.
  #57 notes that Aditya *may* still want to record one because it adds a conditional skip. If you want
  that recorded first, hold #57 and ask him. Master CI would then stay red (3 CI-environment failures) until #57
  lands.
- #48 records a Council ruling (COUNCIL-register-closures-1204-r1). It has no separate owner APPROVE line,
  but under G-3 Council rulings are decisions, and Aditya may overrule.

## 4. Second-person check list (your confirmation needed)

Every item below is marked "Second-person check: pending (Javed)". Confirm or flag each one, either in
the PR or in `records/JARVIS-OPEN-DECISIONS-2026-11-27.md` (JARVIS-GOVERNANCE, sections 2026-12-03 to
2026-12-07).

**Owner decisions (Aditya):**
- 2026-12-03: work round authorized for #36-#44.
- 2026-12-04: APPROVE #38, #45 (incl. F-140 option A), #46, #47. The Gate B VM run is official.
- 2026-12-04: G-3 EDIT. While Codex was unavailable, separate fresh Claude agents could act as Council
  and reviewers.
- 2026-12-06: APPROVE #55. #49 approved for security review and kept as a draft. #50 approved for review.
- 2026-12-07: APPROVE #53 and #56.
- 2026-12-07: APPROVE (batch) #58, the register reconciliation sheet `COUNCIL-register-reconciliation-1207-r1`.
- 2026-12-07: APPROVE (implementation) #60 (F-109), as a draft; your review is the merge precondition.
- #59 carries #55's 2026-12-06 APPROVE (the same content, rebased).
- 2026-12-07: Claude runs the reviewed B6 P1-P4 checklist on a disposable VM; you review the evidence
  (see section 5).
- 2026-11-28 / 11-30: the F-134 ruling and opening #34.

**Council rulings (delegated by Aditya under G-3; Aditya may overrule):**
- #31: COUNCIL-batchI-low-unclassified-r1 (F-127) + COUNCIL-batchJ-protected-fixes-r1. The deferral of
  the nested-definition item is a recorded scope reduction.
- #32 and #33: COUNCIL-batchH-medium-r2 (F-110 EDIT) + batchJ, including the `interpreter_trace` exit
  contract (0 clean, 1 any CRITICAL, 2 usage, 3 incomplete without CRITICAL).
- #36: F-126 (EDIT, `contextlib.closing`). #37: F-122 Windows conversion. #40: F-032. #41: F-080.
  #43: F-086 (all COUNCIL-batchI-low-unclassified-r1).
- #42: F-021 (COUNCIL-batchH-medium-r2). #44: F-033 (COUNCIL-batchI).
- #39: COUNCIL-batchG/H/I/J/K/L, COUNCIL-batchM-new-findings-1203-r1, COUNCIL-f132-c11-1203-r1,
  COUNCIL-f093-route-1203-r1, R-f113-close-1203-r1.
- #48: COUNCIL-register-closures-1204-r1. F-092 stays OPEN with the Gate B credit; F-017 is PARTIALLY
  CLOSED.
- #50: COUNCIL-b6-harness-scope-1205-r1.

**Reviews you are the check for:**
- #37 and #39-#44 had a first-round Codex FAIL. Claude applied the corrections, but no Codex re-review
  was run (credits ran out). Your review is the check.
- #52, #53, #54, #55, #57, #58, #59 (rebase review) and #60 were reviewed by fresh Claude agents.

The other items waiting on you are unchanged from issue #51 sections 3 and 5-8: the F-107 D1 verdict, the
F-092 closure, the F-109 review, the Council questions, and the F-113/F-130 closures.

## 5. B6 proof evidence status (#49)

- An owner decision on 2026-12-07 replaces the 2026-12-06 note in issue #51 that asked you to run P1/P3
  by hand. **Claude is now running the reviewed manual P1-P4 checklist on a disposable Ubuntu 24.04 VM.**
  That checklist is the one posted on #49 with SHA-256 pins; the parked scripted kit is not used.
- **You review the evidence instead of running the checks.**
- When the evidence is posted on #49, check it against the checklist's "what to send back" list. If you
  accept it, #49 can leave draft and get its final Decision, and then #50 follows.
- As of 2026-12-08, no evidence has been posted on #49 (the last comment there is the 2026-12-06
  checklist), so #49/#50 stay draft.

## 6. Trial-merge result (2026-12-08; replaces the 2026-12-07 run)

The trial ran in a throwaway detached worktree from `origin/master` (`aec1c87`). Each head was merged in
the order of section 1 with `git merge --no-ff --no-edit`. The worktree was removed afterwards and nothing
was pushed.

PR heads used (all unchanged since 2026-12-07 except the new #58/#59/#60):
- #31 `13a367c`, #32 `0d05e88`, #33 `82320dd`, #34 `11a0987`, #36 `b0220fd`, #37 `773721e`, #38 `fc53041`
- #39 `0d1a3b1`, #40 `376c7eb`, #41 `4c4bb0f`, #42 `d6738f5`, #43 `a167b8c`, #44 `6085a8b`
- #45 `99be1b9`, #46 `a5431b8`, #47 `d26144e`, #48 `3fdeb4c`, #52 `7d45620`, #53 `3a5530a`
- #54 `80742f0`, #56 `89c125e`, #57 `3d1842b`, #58 `407c570`, #59 `999b809`
- Not merged: #55 `6bf2b4b` (to be closed), and the drafts #49 `9a65035`, #50 `4cb03d2`, #60 `2130c76`

Merge results:
- **24 PRs merged.** The only conflict was Conflict A (#39 after #34). It was resolved as documented
  above, keeping #45's F-138..F-140 rows. The check passed: the diff against #39's branch is exactly
  3 added lines, the F-138..F-140 rows.
- There were **no new conflicts**. #59 merged cleanly right after #33/#32, and #48, #53, #58 and #57
  merged cleanly through their stacked bases.
- Register after #58: F-131 comes before F-132, there are 133 unique finding rows, and the F-134
  2026-11-28 history line appears once.

**Hermetic suite on the combined tip (Windows, from the worktree root,
`python -m pytest -q --basetemp D:\jarvis-scratch\wave5\pt-mergetest2 -p no:cacheprovider`):**

**0 failed, 2,098 passed, 16 skipped, 22 deselected, 5 xfailed** (exit 0, 228.94 s). There were no
failures, so there are no failure names to report.

Compared with the 2026-12-07 run (2,047 passed, 22 xfailed), passed is up by 51 and xfailed is down
by 17. That matches #59 being the only new code PR: it replaces the tracer's pinned strict-xfails with
real tests and adds regression tests. #58 is docs only.

**Drafts checked with `git merge-tree --write-tree` against the final tip (not merged):**

| Draft | Result |
|---|---|
| #49 `9a65035` | Clean. |
| #50 `4cb03d2` | Clean. Its diff includes #49. |
| #60 `2130c76` | Clean. |
| #49 against #60 | **Conflict** in `01-CORE-ENGINE/core/bootstrap.py`. `tests/test_bootstrap.py` auto-merges. Whichever lands second rebases. |

Not run: the Linux/VM suite (Windows only this time) and CI. #56 runs CI on every PR, so the first PR you
merge after #56 shows the GitHub result.

## Addendum 2026-12-08: PR #61
- **#61** (docs: NOT_DONE_YET reconciliation of all 30 items) is stacked on #54. Merge it **right after #54**: retarget to master after #54 merges, then merge it.
- It is record-only (CLAUDE.md and NOT_DONE_YET.md) and needs no owner Decision. It was opened after the trial merge above, so it is not in that run.
