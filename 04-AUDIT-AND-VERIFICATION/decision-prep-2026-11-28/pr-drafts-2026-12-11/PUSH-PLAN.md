# PUSH PLAN: #84 update + 5 stacked draft PRs (drafted 2026-12-11, NOT executed; m1/review-fixes added as Step 5b)

Rules:
- PowerShell only. Always use `git -C <explicit repo>`.
- **master is never a push target.** Every PR is `--draft`.
- No `--force`. No merges.
- Body files are UTF-8, no BOM, LF line endings. Pass them with `--body-file`; never pipe text into git or gh.
- Each step lists its **gate**. Do not run a step until its gate is met and recorded.
- Decision texts are Council `COUNCIL-open-items-pr-decisions-r1` §8a to §8e. They are already in the body files.

## Step 0: preflight (read-only)

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo fetch origin
git -C $repo status --short
gh auth status
# Expected SHAs (stop if any differ):
git -C $repo rev-parse cand/pr84-1211             # c3ad34b1e0e54cec1d6c04f44aea210d69f794cc
git -C $repo rev-parse origin/bundle/platform     # 3b2c20664cd84ffb2af9fa2d56e3ddcadbfabfbb
git -C $repo rev-parse integrate/m1-night-shift   # ec1c0939f997dfe28f7640d5120cba112f8b05dd
git -C $repo rev-parse m1/pin-sandbox-base        # 4e2e808...
git -C $repo rev-parse m1/nproc-linux-fix         # 62e6fc1...
git -C $repo rev-parse m1/host-pins               # 45430f13474814c97504a6170912debe1ccf3ef3
git -C $repo rev-parse m1/review-fixes            # 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575 (was 451ae27)
# Stack ancestry (each must print rc=0):
git -C $repo merge-base --is-ancestor origin/bundle/platform cand/pr84-1211; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor integrate/m1-night-shift m1/pin-sandbox-base; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor m1/pin-sandbox-base m1/nproc-linux-fix; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor m1/nproc-linux-fix m1/host-pins; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor m1/host-pins m1/review-fixes; "rc=$LASTEXITCODE"
# None of the new branches may already exist on origin (each should print nothing):
git -C $repo ls-remote --heads origin integrate/m1-night-shift m1/pin-sandbox-base m1/nproc-linux-fix m1/host-pins m1/review-fixes
```

## Step 1: update PR #84. NEEDS CONFIRMATION OF HOW

**Gate (Council 8a):** all of the following must exist first:
- a passing Opus review of the exact candidate `cand/pr84-1211` (`21532d6`): placeholder `<OPUS-REVIEW-PR84-CANDIDATE>`;
- a green clean-Linux run of the candidate: placeholder `<LINUX-RESULT>`;
- green Windows evidence: present for the trial tip `f5a4f93`, which contains the candidate;
- the sequential merge trial: present.

Fill the remaining placeholders in `D:\jarvis-work\prs\PR84-update.md` before running this step.

**CONFIRM WITH ADITYA (or the Council) which option to use:**

### Option A: push the candidate commits onto `bundle/platform`
This is a fast-forward of the existing #84 head, with no force push. Decision 45 says "Push the #84 fixes to PR #84", so this is the default reading.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo merge-base --is-ancestor origin/bundle/platform cand/pr84-1211; if ($LASTEXITCODE -ne 0) { throw 'not a fast-forward: STOP' }
git -C $repo push origin cand/pr84-1211:refs/heads/bundle/platform
gh pr edit 84 --body-file D:\jarvis-work\prs\PR84-update.md
gh pr view 84 --json isDraft,baseRefName,headRefName,headRefOid
# expect isDraft=true, base master, head bundle/platform, headRefOid c3ad34b1e0e54cec1d6c04f44aea210d69f794cc
```

### Option B: open a new draft PR for the follow-ups, stacked on #84
Use this if #84 must stay frozen at `3b2c206`. The body would need light edits: drop the "Included PRs" and carried-records part, and keep the Update section and Decision 8a. The 8a wording says "Update draft PR #84", so Option B probably needs a new ruling or the owner's confirmation.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo push -u origin cand/pr84-1211
gh pr create --draft --base bundle/platform --head cand/pr84-1211 --title "#84 follow-ups: P4 integrate, containment 3/4, B6 test fixture, WSL deploy (DRAFT)" --body-file D:\jarvis-work\prs\PR84-update.md
```

With Option B, every later step still uses `bundle/platform` as the M1 base. Merge order becomes #83, #84, the follow-up PR, then M1.

## Step 2: M1 Night Shift (stacked on #84)

**Gate (Council 8b):**
- Step 1 is done ("after #84").
- Link the NPROC follow-up (Step 4's PR). Edit the body after Step 4 if the PR number is wanted.
- Full green Windows and Linux evidence for the reviewed combined tip, and the Opus integration reviews: placeholder `<OPUS-INTEGRATION-REVIEWS>` in the body.
- Keep it draft.

Ask whether these are needed **before opening** or **before leaving draft**. The 8b text says "Open one stacked draft ... Conditions: ... attach", so this is ambiguous.

Known issue: after Option A, `integrate/m1-night-shift` conflicts with `bundle/platform` in `01-CORE-ENGINE/tests/platform/conftest.py` (two different union resolutions; local `git merge-tree` shows it). GitHub will show "conflicts". A mechanical resolution is needed later; do not resolve it in this push.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo push -u origin integrate/m1-night-shift
gh pr create --draft --base bundle/platform --head integrate/m1-night-shift --title "M1 Night Shift: task intake, repo isolation, sandbox, halt watcher, budgets, Morning Report (DRAFT, stacked on #84)" --body-file D:\jarvis-work\prs\PR-m1-night-shift.md
```

## Step 3: sandbox base-image pin

**Gate (Council 8c):** the registry index and target manifest were verified independently (`REVIEW-small-branches-1211.md` §1), and the digest is recorded (Dockerfile and body). **Open:** a clean build on the supported Linux engine. It is a condition, not explicitly "before push". Keep draft.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo push -u origin m1/pin-sandbox-base
gh pr create --draft --base integrate/m1-night-shift --head m1/pin-sandbox-base --title "sandbox: digest-pin python:3.12-slim base image (DRAFT, stacked on M1 Night Shift)" --body-file D:\jarvis-work\prs\PR-pin-sandbox-base.md
```

## Step 4: Linux NPROC fix

**Gate (Council 8d, "before draft push"):**
- Independent review: `REVIEW-small-branches-1211.md` §2, PASS-WITH-FIXES at `2be407b`. **Met.**
- Green full Linux run on the revised tip: 4,497 passed, 0 failed at tree `2be407b` (`p6-linux-nproc-fix3\out\fix2-full.txt`). **Met.**
- `62e6fc1` adds only the module docstring (+4/-1). Confirm this counts as "the revised tip", or run one more Linux pass on `62e6fc1`.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo push -u origin m1/nproc-linux-fix
gh pr create --draft --base m1/pin-sandbox-base --head m1/nproc-linux-fix --title "containment: Linux RLIMIT_NPROC as a real-UID ceiling (DRAFT, stacked)" --body-file D:\jarvis-work\prs\PR-nproc-linux-fix.md
```

## Step 5: host and sandbox requirement locks (+ CLAUDE.md:153)

**Gate (Council 8e):** keep draft pending an Opus review of the revised head (`66cce16`, `45430f1`; the review covered `e5bbb9a`) and target evidence (hash-enforced provisioner install, clean sandbox build, wrong-hash refusal). `COUNCIL-claudemd-pin-line-r1` requires the CLAUDE.md edit to be in this same draft PR, off master.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo push -u origin m1/host-pins
gh pr create --draft --base m1/nproc-linux-fix --head m1/host-pins --title "deploy: hash-lock jarvis-kernel venv and sandbox pytest; CLAUDE.md:153 (DRAFT, stacked)" --body-file D:\jarvis-work\prs\PR-host-pins.md
```

## Step 5b: M1 review fixes (stacked on host-pins)

Branch `m1/review-fixes`, tip `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575` (9 commits on `m1/host-pins` 45430f1: 48eaeb3, 030a9fb, 4c1ad15, c76cf42, 835b081, 384413a, 9a3908e, 451ae27, 5d5a40d; 5d5a40d = Linux test-only fixes, `D:\jarvis-work\m1\RESULT-fix-linux3.md`). Body: `D:\jarvis-work\prs\PR-m1-review-fixes.md`.

**Gate (Council COUNCIL-m1-hostfix-r1, COUNCIL-m1-safety-r1, COUNCIL-claudemd-m1fix-r1; REVIEW-M1-fixes finding 2, REVIEW-M1-fixes-delta F):**
- Opus reviews: `REVIEW-M1-fixes.md` (PASS-WITH-FIXES, BLOCKING 1 resolved in c76cf42) and `REVIEW-M1-fixes-delta.md` (PASS-WITH-FIXES, 0 BLOCKING; A/C/D/E fixed in 451ae27, B disclosed in the body). **Met** for 9a3908e; 451ae27 itself has not been re-reviewed.
- Linux full run on the tip with 0 failed, and `tests/platform/workspace/test_approved_repos_s4.py` (POSIX S4) plus the B1 sample-path test PASSED, not skipped (`D:\jarvis-work\m1\RESULT-m1-linux.md`). **MET at 5d5a40d:** full Linux 4573 passed, 0 failed, 187 skipped, 25 deselected, 2 xfailed (`D:\jarvis-work\linux-runs\m1-revfix-5d5a40d\out\revfix-full.txt`, sha256 67c2234d5ee28f8ef38108b2d07a38adf678507991cd7abde3392137d920a27a, hash-verified, clone deleted); S4 POSIX (9/9) and the B1 sample-path test PASSED on Linux (targeted run at 451ae27; 5d5a40d touches neither test). History, superseded: **Partly met at 451ae27:** S4 (9/9) and the sample-path test PASSED in the targeted -v -rA run, but the full suite is **3 failed** / 4,570 passed / 187 skipped (test-side: order-dependent `test_controller_reap_s1.py::test_standalone_api_construction_and_authorization_reap_nothing`; `test_approved_repos_p4f2.py::test_no_registry_approves_nothing` and `::test_relative_entries_are_ignored` not pinned to POSIX=False). Fixed in 5d5a40d (test files only).
- Windows: targeted runs only (RESULT-fix-*.md; `tests/platform/daemon` 173 passed / 5 skipped at 451ae27; after 5d5a40d the two changed files 44 passed / 2 skipped and daemon+workspace 268 passed / 11 skipped). Full Windows chunked run on 4c1ad15 stopped by the system for low memory (chunks run so far green). Full Windows run on the final tip 5d5a40d: NOT DONE.
- Keep draft. This PR carries the fixes for M1's BLOCKING B1/B2, so M1 must not leave draft without it.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
git -C $repo rev-parse m1/review-fixes                                   # 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575
git -C $repo merge-base --is-ancestor m1/host-pins m1/review-fixes; "rc=$LASTEXITCODE"   # must be 0
git -C $repo ls-remote --heads origin m1/review-fixes                    # must print nothing
git -C $repo push -u origin m1/review-fixes
gh pr create --draft --base m1/host-pins --head m1/review-fixes --title "M1 review fixes: clone root, rootless gate, HALT-aware scope close, root-owned repo approvals, AC7 (DRAFT, stacked)" --body-file D:\jarvis-work\prs\PR-m1-review-fixes.md
```

## Step 6: verify (read-only)

```powershell
gh pr list --state open --draft --json number,title,baseRefName,headRefName,isDraft
git -C 'C:\Users\DELL\Downloads\jarvis-h0' rev-parse origin/master   # must still be aec1c878fde45c68620283d60f312f44b1f5aeeb
```

Afterwards:
- Record the PR numbers in LOGBOOK-M1.
- Optionally edit the M1 body to link the NPROC PR number (`gh pr edit <M1#> --body-file ...` after editing the file).
- Sync the records per the records-branch rule.


## Lead notes (2026-12-11)
- Step 1 decided: OPTION A (fast-forward cand/pr84-1211 onto bundle/platform, then gh pr edit 84). Basis: Council 8a 'Update draft PR #84' and Decision 45 'Push the #84 fixes to PR #84'.
- cand/pr84-1211 tip is now c3ad34b (21532d6 + conftest docstring-close made byte-identical to integrate/m1-night-shift); git merge-tree cand/pr84-1211 integrate/m1-night-shift is clean.

## Step 7 (final): B6 enrollment + F-093/F-094 R1 blocker draft PR (stacked on #93)

**RUN ONLY AFTER the clone A and clone B results are filled in** (and the Linux full run on `6fbec6f`). Before pushing, the body file `D:\jarvis-work\prs\PR-b6r1-blockers.md` must have no `<LINUX-FULL-6fbec6f>`, `<CLONE-A-RESULT>` or `<CLONE-B-V9-RESULT>` placeholders left. Its Evidence table and Decision section must carry the real results.

Branch `b6r1/integration-final`, tip `6fbec6f76b8db16c42d38f099892d3ef570e5bb7` (30 linear commits on `m1/review-fixes` `5d5a40d`, tree `3e922f4e1f72145378f10da66fe6a6caf046b7e6` = reviewed `e0be1c6` tree).

**Gate:**
- Council 8f template (Decision section, already in the body) and COUNCIL-pr89-conflict-r1 condition 4: `5d5a40d` is an ancestor of the head, and the diff holds only b6r1 work.
- REVIEW-INTEGRATED PASS-WITH-FIXES (`c5799d9`). Windows full 5595 passed / 0 failed (E-1). **Met.**
- Linux full on `6fbec6f`, Clone A and Clone B V9 results recorded in the body. **Open.**
- #93 (`m1/review-fixes`) is already on origin (draft). Keep this PR draft.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
$body = 'D:\jarvis-work\prs\PR-b6r1-blockers.md'
git -C $repo fetch origin
git -C $repo rev-parse b6r1/integration-final                 # 6fbec6f76b8db16c42d38f099892d3ef570e5bb7
git -C $repo rev-parse origin/m1/review-fixes                 # 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575
git -C $repo rev-parse 'b6r1/integration-final^{tree}'        # 3e922f4e1f72145378f10da66fe6a6caf046b7e6
git -C $repo merge-base --is-ancestor origin/m1/review-fixes b6r1/integration-final; "rc=$LASTEXITCODE"   # must be 0
git -C $repo rev-list --merges --count origin/m1/review-fixes..b6r1/integration-final                     # must be 0
git -C $repo rev-list --count origin/m1/review-fixes..b6r1/integration-final                              # must be 30
git -C $repo ls-remote --heads origin b6r1/integration-final                                              # must print nothing
# Placeholders must all be filled (must print nothing):
Select-String -Path $body -Pattern '<LINUX-FULL-6fbec6f>|<CLONE-A-RESULT>|<CLONE-B-V9-RESULT>'
# Body must be UTF-8 without BOM, LF only (must print False False):
$bytes = [IO.File]::ReadAllBytes($body); ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF); ($bytes -contains 13)
git -C $repo push -u origin b6r1/integration-final
gh pr create --draft --base m1/review-fixes --head b6r1/integration-final --title "B6 enrollment + F-093/F-094 R1 remedy, P1 sweep preflight, Codex-disabled mode (DRAFT, stacked on #93)" --body-file $body
gh pr list --head b6r1/integration-final --json number,isDraft,baseRefName,headRefName,headRefOid
# expect isDraft=true, base m1/review-fixes, head b6r1/integration-final, headRefOid 6fbec6f76b8db16c42d38f099892d3ef570e5bb7
git -C $repo rev-parse origin/master                          # must still be aec1c878fde45c68620283d60f312f44b1f5aeeb
```

Afterwards: record the PR number in LOGBOOK-M1 and sync the records per the records-branch rule.
