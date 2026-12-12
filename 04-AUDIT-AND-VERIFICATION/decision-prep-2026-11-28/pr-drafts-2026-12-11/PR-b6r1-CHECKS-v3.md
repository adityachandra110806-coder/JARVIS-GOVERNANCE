# PR-b6r1 blocker draft PR: read-only checks (v3) and the commands to run later

Run 2026-12-12 by the PR-prep agent. Read-only only: no push, no PR created, no branch or worktree changed, no VM touched. Repository `C:\Users\DELL\Downloads\jarvis-h0`; worktree `D:\jarvis-work\b6r1\final`. Body file: `D:\jarvis-work\prs\PR-b6r1-blockers-v3.md` (supersedes v2; UTF-8 without BOM, LF only, 55369 bytes, **55361 characters**, under the 65536 limit and the 60000 target). Supersedes `PR-b6r1-CHECKS.md`.

## 1. Results of the checks run now

| # | Check | Command | Result | Status |
|---|---|---|---|---|
| 1 | #93 head | `gh pr view 93 --repo adityachandra110806-coder/JARVIS --json headRefOid,headRefName,baseRefName,isDraft,state` | `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575`, head `m1/review-fixes`, base `m1/host-pins`, isDraft true, OPEN | PASS |
| 2 | origin `m1/review-fixes` | `git ls-remote --heads origin m1/review-fixes`; `git rev-parse origin/m1/review-fixes` | both `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575` | PASS |
| 3 | Blocker head | `git -C <repo> rev-parse b6r1/integration-final`; `git -C D:\jarvis-work\b6r1\final rev-parse HEAD` | both `3dd8b5b044d25df0cacd2ff1478774fc78792219` (tree `c557aa1b75b449f6ce9eb36d1793fa71f5ce873f`); worktree on `b6r1/integration-final`, clean | PASS |
| 4 | #93 head is an ancestor | `git merge-base --is-ancestor 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575 3dd8b5b` | rc=0 | PASS |
| 5 | No merge commits | `git log --merges --oneline 5d5a40d..3dd8b5b`; `git rev-list --merges --count 5d5a40d..3dd8b5b` | empty; 0 | PASS |
| 6 | Commit count | `git rev-list --count 5d5a40d..3dd8b5b` | **38** (= 33 at `9025f87` + `c177439`, `e11e088`, `7e2181a`, `58009cb`, `3dd8b5b`) | PASS |
| 7 | Diff scope | `git diff --shortstat 5d5a40d 3dd8b5b`; `git diff --name-status 5d5a40d 3dd8b5b` | 83 files changed, +18884/-447; same 83 paths as at `9025f87` (listed in `PR-b6r1-CHECKS.md` section 1) | PASS: every path is b6r1 work |
| 8 | New since `9025f87` | `git diff --name-only 9025f87 3dd8b5b`; `git diff --stat ...` | 9 files, +558/-19, all already in the diff and all b6r1: `core/state_writer.py`, `deploy/apparmor/jarvis-state`, `deploy/state/jarvis-state-writer.service`, `tests/fixtures/state_units/jarvis-state-writer.service`, `tests/test_apparmor_profile_static.py`, `tests/test_deploy_runbook_sync.py`, `tests/test_state_writer.py`, `tests/test_state_writer_linux.py` (all under `01-CORE-ENGINE/`), `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` | PASS |
| 9 | master on origin | `git ls-remote origin refs/heads/master` | `aec1c878fde45c68620283d60f312f44b1f5aeeb` | PASS (unchanged) |
| 10 | Head not yet on origin | `git ls-remote --heads origin b6r1/integration-final` | prints nothing | PASS |
| 11 | `deploy/cp0708/.gitattributes` | `git show 3dd8b5b:01-CORE-ENGINE/deploy/cp0708/.gitattributes`; `git config core.autocrlf` | does not exist (rc=128); `core.autocrlf=true` | FINDING (disclosed; not fixed) |
| 12 | No placeholder in v3 | `Select-String` for the 9 placeholders + `<LINUX-FULL-6fbec6f>` | none | PASS |
| 13 | Other `<...>` tokens in v3 | `Select-String '<[A-Za-z][A-Za-z0-9_-]*>'` | 2, neither a placeholder: `python3 -I <path>` (usage notation in WP-D D-8..D-14) and `jarvis-b6r1-a-<date>` (verbatim Decision 51 text, must not be edited) | PASS |
| 14 | Decision line | `$t.Contains('Decided by: Aditya (owner) 2026-12-11/12: build and propose under Decisions 47-53 (incl. Decision 53 AI-attested custody for the VM proofs). Second-person check: pending (Javed).')` | True | PASS |
| 15 | Custody label | `$t.Contains('custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)')` | True | PASS |
| 16 | Ending | `$t.EndsWith(...)` robot line, blank line, session URL, LF | True | PASS |
| 17 | Encoding | BOM bytes / byte 13 present | False / False | PASS |
| 18 | Size | `$t.Length` | 55361 (< 60000 < 65536) | PASS |

## 2. Problems and notes

1. **Clone B V9 is NOT YET PROVEN.** Run 1 (`jarvis-b6r1-v9-261212-20261212T013507Z`) had FAIL 3, all from the V9-5-journal kit defect; kit fixed (r8, REVIEW-r8-v9 PASS). A re-run needs a NEW owner authorization (HP-AUTH-B6R1-V9-261212 was one-time and is used). The body says so. If the V9 re-run happens before the push, update the body's V9 rows, Disclosures and Scope paragraph first.
2. **Restart interlock UNVERIFIED** (V9-3-interlock, V9-interlock): disclosed.
3. **A28 kit finding:** the hermetic copy lacks repo-root `apps/contract/api-contract.json`; A28 ran 0 tests. Disclosed; same tests pass in the Linux full run.
4. **`deploy/cp0708/` has no LF `.gitattributes`** while `core.autocrlf=true`: disclosed, open item.
5. **Custody** for both diag passes, formal Clone A and Clone B V9 is AI-attested (Decision 53), contrary to CQ-10, diag-custody-r1 and apparmor-r2 condition 6. Disclosed in the header, the tables, the Deviations and the Disclosures.
6. REVIEW-r8-v9 nits N1 (V9-5 evidence text still says "sweep ExecMainPID") and N2 (optional retry) are open; listed as non-blocking.
7. PUSH-PLAN Step 7 and the v2 commands (expecting 34 commits and the `<APPARMOR-FIX-SHA>` commit) are superseded by section 3 below (38 commits).
8. The contract file `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` is r2.9, sha256 `bcfb2a544030d77cb59518f37b71ef99dc0c9eaf2604ba8454db466f0bd7cf11` (computed now). If it changes again before push, update the body's two occurrences.

## 3. Commands to run later (owner go-ahead required; do not run as part of this prep)

Suggested title: `B6 enrollment + F-093/F-094 R1 remedy, P1 sweep preflight, Codex-disabled mode (DRAFT, stacked on #93)`

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
$body = 'D:\jarvis-work\prs\PR-b6r1-blockers-v3.md'
$finalTip = '3dd8b5b044d25df0cacd2ff1478774fc78792219'
$base = '5d5a40d0cefe5078ae9a0a7fc9a64cac645be575'
$fail = $false
git -C $repo fetch origin
if ((git -C $repo rev-parse b6r1/integration-final) -ne $finalTip) { 'STOP: head is not 3dd8b5b'; $fail = $true }
if (((gh pr view 93 --repo adityachandra110806-coder/JARVIS --json headRefOid | ConvertFrom-Json).headRefOid) -ne $base) { 'STOP: #93 head moved'; $fail = $true }
if ((git -C $repo rev-parse origin/m1/review-fixes) -ne $base) { 'STOP: origin m1/review-fixes moved'; $fail = $true }
git -C $repo merge-base --is-ancestor $base $finalTip; if ($LASTEXITCODE -ne 0) { 'STOP: base not an ancestor'; $fail = $true }
if (git -C $repo log --merges --oneline "$base..$finalTip") { 'STOP: merge commit present'; $fail = $true }
if ((git -C $repo rev-list --count "$base..$finalTip") -ne '38') { 'STOP: commit count is not 38'; $fail = $true }
if ((git -C $repo diff --name-only $base $finalTip | Measure-Object).Count -ne 83) { 'STOP: diff is not 83 paths'; $fail = $true }
if (git -C $repo ls-remote --heads origin b6r1/integration-final) { 'STOP: branch already on origin'; $fail = $true }
if ((git -C $repo ls-remote origin refs/heads/master) -notmatch '^aec1c878fde45c68620283d60f312f44b1f5aeeb') { 'STOP: origin master moved'; $fail = $true }
if (Select-String -Path $body -Pattern '<FINAL-TIP-SHA>|<APPARMOR-FIX-SHA>|<APPARMOR-FINAL-RULES>|<APPARMOR-REVIEW>|<CONTRACT-REV-FINAL>|<LINUX-FULL-FINAL>|<DIAG-REHEARSAL>|<CLONE-A-RESULT>|<CLONE-B-V9-RESULT>') { 'STOP: placeholder left'; $fail = $true }
$bytes = [IO.File]::ReadAllBytes($body); $t = [Text.Encoding]::UTF8.GetString($bytes)
if (($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) -or ($bytes -contains 13) -or ($t.Length -ge 65536)) { 'STOP: BOM/CR/size'; $fail = $true }
if (-not $t.Contains('Decided by: Aditya (owner) 2026-12-11/12: build and propose under Decisions 47-53 (incl. Decision 53 AI-attested custody for the VM proofs). Second-person check: pending (Javed).')) { 'STOP: Decision line'; $fail = $true }
if (-not $t.Contains('custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)')) { 'STOP: custody label'; $fail = $true }
if (-not $t.EndsWith("https://claude.ai/code/session_019qUH42WPkuJduC1azDgBY6`n")) { 'STOP: ending'; $fail = $true }
"fail=$fail"

# --- only if fail=False, and only with the owner's go-ahead ---
if (-not $fail) {
  git -C $repo push -u origin b6r1/integration-final   # check 3 above proved the branch == $finalTip
  gh pr create --repo adityachandra110806-coder/JARVIS --draft --base m1/review-fixes --head b6r1/integration-final --title "B6 enrollment + F-093/F-094 R1 remedy, P1 sweep preflight, Codex-disabled mode (DRAFT, stacked on #93)" --body-file $body
  gh pr list --repo adityachandra110806-coder/JARVIS --head b6r1/integration-final --json number,isDraft,baseRefName,headRefName,headRefOid
  # expect isDraft=true, base m1/review-fixes, head b6r1/integration-final, headRefOid = $finalTip
  git -C $repo ls-remote origin refs/heads/master   # must still be aec1c878fde45c68620283d60f312f44b1f5aeeb
}
```

Rules: no `--force`, no merge, never master, keep draft. Afterwards record the PR number in LOGBOOK-M1 and sync the records per the records-branch rule.
