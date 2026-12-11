# PUSH PLAN: #84 update + 4 stacked draft PRs (drafted 2026-12-11, NOT executed)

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
# Stack ancestry (each must print rc=0):
git -C $repo merge-base --is-ancestor origin/bundle/platform cand/pr84-1211; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor integrate/m1-night-shift m1/pin-sandbox-base; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor m1/pin-sandbox-base m1/nproc-linux-fix; "rc=$LASTEXITCODE"
git -C $repo merge-base --is-ancestor m1/nproc-linux-fix m1/host-pins; "rc=$LASTEXITCODE"
# None of the new branches may already exist on origin (each should print nothing):
git -C $repo ls-remote --heads origin integrate/m1-night-shift m1/pin-sandbox-base m1/nproc-linux-fix m1/host-pins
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
