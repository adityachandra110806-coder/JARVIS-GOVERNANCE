# RESULT: publish M1 stacked draft PRs (2026-12-11)

Agent: publishing agent (Claude Opus). PowerShell only. Rules: no push to master/main, no --force, no merge, PRs --draft, no code edits. PR #84 not touched.

## 0. Preflight (read-only)
- `git ls-remote origin refs/heads/master` BEFORE: `aec1c878fde45c68620283d60f312f44b1f5aeeb`
- `git fetch origin`: OK (only "Permission denied" warnings for stray temp dirs inside the worktree; untracked `rel.db` only in `git status --short`).
- `gh auth status`: logged in as the repo owner account, scopes include `repo`.
- `git ls-remote --heads origin <5 new branches>`: none exist on origin. `bundle/platform` on origin = `c3ad34b1e0e54cec1d6c04f44aea210d69f794cc` (the #84 update, already pushed by the lead).
- Open PRs before: #80-#87, all draft, all base master. No PR exists for any of the 5 new heads.
- Local branch tips (`git rev-parse`):
  - integrate/m1-night-shift = `ec1c0939f997dfe28f7640d5120cba112f8b05dd` (expected ec1c093: OK)
  - m1/pin-sandbox-base = `4e2e808f9d6ba2c6093728449f3dc6527b984115` (expected 4e2e808: OK)
  - m1/nproc-linux-fix = `62e6fc125f2ed66b0eb798db67f7269e1e5de04d` (expected 62e6fc1: OK)
  - m1/host-pins = `45430f13474814c97504a6170912debe1ccf3ef3` (expected: OK)
  - m1/review-fixes = `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575` (expected 5d5a40d: OK; one commit on 451ae27, test files only)
- Ancestry (`git merge-base --is-ancestor`):
  - integrate/m1-night-shift -> m1/pin-sandbox-base rc=0; pin -> nproc rc=0; nproc -> host-pins rc=0; host-pins -> review-fixes rc=0.
  - **Deviation, recorded:** `origin/bundle/platform` (c3ad34b) is NOT an ancestor of integrate/m1-night-shift (rc=1). The old #84 head `3b2c206` IS an ancestor (rc=0); merge-base with c3ad34b = `4df8364`. This is expected per PUSH-PLAN Step 2 and the lead notes (Option A fast-forwarded #84 to c3ad34b after M1 was built; c3ad34b's conftest was made byte-identical). `git merge-tree --write-tree origin/bundle/platform integrate/m1-night-shift` = clean (tree `65f5cb9`, no conflicts). Proceeded: no force is involved, the PR simply targets a base that moved forward.

## 1. Body updates
(see below)
- PR-m1-review-fixes.md: head -> `5d5a40d` (full SHA), commit table + `5d5a40d` row (test files only, 2 files +25/-3), shortstat `45430f1..5d5a40d` = 47 files +2,531/-174, new "Linux test-only fixes" section, Linux evidence = 5d5a40d full run 4573 passed / 0 failed / 187 skipped / 25 deselected / 2 xfailed (sha256 67c2234d...7a27a, hash-verified, clone deleted), 451ae27 run kept as history, Windows: targeted runs + 4c1ad15 chunked run stopped for low memory (all chunks run green, tools1/tools2/workspace not run) + "Full Windows run on the final tip (5d5a40d): NOT DONE", known-gaps line added, stack/diff command -> 5d5a40d, one note before the Decision section saying the Decision text is verbatim and its 451ae27 Linux note is superseded. **Decision section unchanged.**
- PR-m1-night-shift.md: new "Full suites on the combined stack" (Linux 5d5a40d green; Windows full 45430f1 all 21 chunks rc=0 per logs\stack-tip-45430f1\SUMMARY.txt; Windows full on 5d5a40d NOT DONE), m1/review-fixes named as PR 6 carrying the integration review fixes, stack item 6 -> 5d5a40d, stale conftest-conflict note replaced (merge-tree with c3ad34b now clean), LEAD-comment gap notes 48eaeb3. Decision unchanged. Head ec1c093 current.
- PR-pin-sandbox-base.md / PR-nproc-linux-fix.md / PR-host-pins.md: head SHAs verified current (4e2e808, 62e6fc1, 45430f1); stack lines extended with `m1/review-fixes` (5d5a40d, PR 6, carries the integration review fixes); later-run evidence added (Windows full 45430f1 green from SUMMARY.txt; Linux 5d5a40d green). PR-host-pins: replaced the now-inaccurate "No test run is recorded on 45430f1" with the 45430f1 Windows chunked result (file exists: D:\jarvis-work\m1\logs\stack-tip-45430f1\SUMMARY.txt). Decisions unchanged.
- PUSH-PLAN.md: Step 0 and 5b expected SHA -> 5d5a40d; 5b Linux gate -> **MET at 5d5a40d** with the numbers above; Windows line updated.
- All 6 files checked: UTF-8 no BOM, no CR.

## 2. Push + PR creation (stack order)
For every branch: `git rev-parse <br>` == expected; `git merge-base --is-ancestor origin/<base> <br>` (rc=0 for steps 2-5; step 1 see the deviation in section 0); `git ls-remote origin refs/heads/<br>` printed nothing (branch new); `git push -u origin <br>` (no force) -> "* [new branch]", rc=0 (pre-push guard passed; PowerShell shows git's stderr as NativeCommandError text, not a failure); `git ls-remote` after push = expected SHA; `gh pr list --head <br> --state open` empty -> `gh pr create --draft`.

| Step | Branch (tip) | Base | PR | URL |
|---|---|---|---|---|
| 2 | integrate/m1-night-shift (`ec1c093`) | bundle/platform | #89 | https://github.com/adityachandra110806-coder/JARVIS/pull/89 |
| 3 | m1/pin-sandbox-base (`4e2e808`) | integrate/m1-night-shift | #90 | https://github.com/adityachandra110806-coder/JARVIS/pull/90 |
| 4 | m1/nproc-linux-fix (`62e6fc1`) | m1/pin-sandbox-base | #91 | https://github.com/adityachandra110806-coder/JARVIS/pull/91 |
| 5 | m1/host-pins (`45430f1`) | m1/nproc-linux-fix | #92 | https://github.com/adityachandra110806-coder/JARVIS/pull/92 |
| 5b | m1/review-fixes (`5d5a40d`) | m1/host-pins | #93 | https://github.com/adityachandra110806-coder/JARVIS/pull/93 |

Titles: exactly as in PUSH-PLAN.md Steps 2, 3, 4, 5, 5b. Bodies: `--body-file` from D:\jarvis-work\prs\ (PR-m1-night-shift.md, PR-pin-sandbox-base.md, PR-nproc-linux-fix.md, PR-host-pins.md, PR-m1-review-fixes.md).

**Finding after creation:** `gh pr view 89` reports `mergeable: CONFLICTING`, `mergeStateStatus: DIRTY` against `bundle/platform` (c3ad34b), although local `git merge-tree --write-tree --name-only origin/bundle/platform origin/integrate/m1-night-shift` is clean (rc=0, tree 65f5cb9; git 2.53). `git merge-base --all` shows three merge bases (4df8364, d795003, ed1e487): a criss-cross history, so GitHub's merge can differ. Not resolved (no code edits allowed). The M1 body's reviewer note was corrected to say so, and `gh pr edit 89 --body-file D:\jarvis-work\prs\PR-m1-night-shift.md` applied it (rc=0). #90-#93 are MERGEABLE onto their bases.
No STOP condition was hit: no new branch existed on origin before its push.

## 3. Verify
- `gh pr list --state open --json number,headRefName,baseRefName,isDraft`: #93 (m1/review-fixes -> m1/host-pins), #92 (m1/host-pins -> m1/nproc-linux-fix), #91 (m1/nproc-linux-fix -> m1/pin-sandbox-base), #90 (m1/pin-sandbox-base -> integrate/m1-night-shift), #89 (integrate/m1-night-shift -> bundle/platform), plus the existing #80-#87 (base master). **All isDraft=true.** (#88 = closed scratch/ci-proof-1210, not ours.)
- `gh pr view <n>` for #89-#93: isDraft=true; headRefOid = expected SHA for each; each body contains its `## Decision` section.
- `git ls-remote origin refs/heads/master` BEFORE: `aec1c878fde45c68620283d60f312f44b1f5aeeb`; AFTER: `aec1c878fde45c68620283d60f312f44b1f5aeeb`. **Master unchanged.**
- `bundle/platform` on origin unchanged at `c3ad34b` (PR #84 not touched).
- Nothing merged, nothing force-pushed, no code edited.

## Follow-ups (not done here)
- #89 conflict on GitHub (needs a mechanical resolution on a branch, by a separate authorized step).
- Bodies say "PR 6" / "the m1/review-fixes PR" rather than "#93"; optionally edit to link numbers (#91 is the NPROC follow-up named in the M1 Decision record).
- Full Windows run on 5d5a40d: NOT DONE. 451ae27 and 5d5a40d have no own Opus review.
- Record the PR numbers in LOGBOOK-M1; sync records per the records-branch rule.
