# RESULT: PR #84 candidate + sequential merge trial (Council ruling 8a) - 2026-12-11

STATUS: COMPLETE (all merges clean or mechanically resolved; Windows suite green at both test points)

## 1. Candidate branch
- Worktree D:\jarvis-work\m1\pr84, branch `cand/pr84-1211`, base `bundle/platform` 3b2c20664cd84ffb2af9fa2d56e3ddcadbfabfbb (PR #84 head, confirmed by gh).
- Tip: **21532d64c8979b6ef89f2047a20e49a0f0fe0853**

| # | Merged | Source SHA | Merge commit | Result |
|---|---|---|---|---|
| 1 | feat/p4-integrate | 3c9dc1f | c099bd8 | clean |
| 2 | fix/p4-containment3 | 2f12eeb | 29910e5 | clean |
| 3 | fix/p4-b6-test-fixture | ed1e487 | c9b2cf9 | clean |
| 4 | fix/p4-wsl-deploy | d795003 | fc26a5b | clean (auto-merged tests/platform/deploy/test_enforcement_check_fix.py) |
| 5 | fix/p4-containment4-linux | 4df8364 | 21532d6 | CONFLICT, resolved mechanically |

Conflict (merge 5): add/add on `01-CORE-ENGINE/tests/platform/conftest.py`. Both sides created this file independently:
ed1e487 adds fixture `b6_binding` (+ import of `enroll_test_binding`); 4df8364 adds `ISOLATED_PYTEST_REASON`,
`isolated_pytest_ok`, `needs_isolated_pytest` (+ imports subprocess, sys). No shared names, no overlapping logic.
Resolution = union: both docstrings concatenated (containment4 text under a sub-heading), imports merged, all three
fixtures kept verbatim. No judgement needed. (integrate/m1-base-1210 does NOT contain containment4, so there was no
earlier resolution to reuse.) File written LF, no BOM.

## 2. Sequential merge trial
- Worktree D:\jarvis-work\m1\seqtrial, branch `trial/merge-order-1211`, base master aec1c87.
- PR heads from `gh pr view` (all OPEN) - identical to the second parents used in b74ce9a.

| Order | PR | Head ref | Head SHA | Trial merge commit | Result |
|---|---|---|---|---|---|
| 1 | #82 | bundle/recovery-lock | 1d5df913e872faf70f32a22545f73eca7948329c | d92fab3c9d7fb71368d8b8ce3273d6e00e65377e | clean |
| 2 | #86 | bundle/tests-ci | ed3db74ab702e04ad5e12c921750e22a5347abb7 | 132d0343aaefb9e14996965f53c693bb63554bd3 | clean |
| 3 | #81 | bundle/path-safety | 7bada3ffb3ffaa3f4e319c92a6eba5c3361bb652 | 57ea25c963ec59c8f0723ab61b5a4f76adbe6746 | clean |
| 4 | #87 | bundle/kernel-safety | 10de2ceb1ba9474fc52cfe36e569b94829e1da85 | 3404e58d5698544f424f2b3ed22b7beccee73945 | clean |
| 5 | #85 | bundle/scanner | 6087fc1c20b6cb572b059d1f7a24fb72bef3891c | 0f84202739f81f20527e5eeccb3517fbcea0bead | clean |
| 6 | #80 | bundle/docs | 7d966cb8e983c47591c074f32134980008ed0614 | 931737917369236e197d1d85c47cdaf9d3df3449 | clean |
| 7 | #83 | bundle/killswitch-b6 | 9174a462375dfcdd9c3e79a7eb3ae2d29cee86ae | **a5d8c50505665c33b7d9323fe1c0ebb9c63500db** | clean |
| 8 | cand/pr84-1211 | (candidate) | 21532d64c8979b6ef89f2047a20e49a0f0fe0853 | **f5a4f9301436f013255cf68f185c250e55e656fb** | clean |

All 8 merges clean (git ort auto-merges only; no manual resolution).

## 3. Tree comparison vs integrate/m1-base-1210 (b74ce9a)
- Trial tip after #83 (a5d8c50) tree 22dacbc9dcbea4007e74412786f3ca5272e5023d == tree of b74ce9a's "merge PR#83" commit 29deb6a: **identical**.
- `git diff --stat b74ce9a trial/merge-order-1211`: 11 files, +609/-18. Explanation: b74ce9a does not include
  fix/p4-containment4-linux (4df8364). Verified: excluding conftest.py, the diff b74ce9a..trial is line-for-line identical
  to `git diff 2f12eeb 4df8364` (866 lines each, 0 differences). conftest.py differs only by the union resolution above
  (containment4's three fixtures added next to b6_binding). No other difference.

## 4. Windows tests
Script: D:\jarvis-work\scripts\Run-P6WindowsChunked-MemGate-1211.ps1 (copy of Run-P6WindowsChunked.ps1; original untouched).
Changes: params -Label/-MinFreeGB 2.5/-MaxWaitMin 90; pytest temp = D:\jarvis-work\m1\pt\<label>; before each chunk it
waits (Start-Sleep 60) until `VBoxManage list runningvms` is empty AND free RAM >= 2.5 GB (90 min cap, then exit 3);
adds `-rfE`. Logs: D:\jarvis-work\m1\logs\trial-after83\ and D:\jarvis-work\m1\logs\trial-final\ (SUMMARY.txt + per chunk).
Gate waits happened (a VM "jarvis-lnx-p6-linux-nproc-fix3" was running at start - not touched by me; it stopped after 4 min;
several low-RAM waits of 1-5 min). No gate timeout.

### (a) Trial tip after #83 - a5d8c50505665c33b7d9323fe1c0ebb9c63500db (worktree D:\jarvis-work\m1\seqtrial83, detached)
| Chunk | rc | Result |
|---|---|---|
| kernel | 0 | 2348 passed, 22 skipped, 5 xfailed |
| capabilities | 0 | 315 passed, 6 skipped, 22 deselected |
`tests/platform` does not exist at this commit (it arrives with #84), so these two chunks are the full suite there
(the script printed a harmless "path not found" for tests\platform).

### (b) Trial final tip - f5a4f9301436f013255cf68f185c250e55e656fb
| Chunk | rc | Result |
|---|---|---|
| kernel | 0 | 2360 passed, 22 skipped, 5 xfailed, 4 warnings |
| capabilities | 0 | 315 passed, 6 skipped, 22 deselected, 7 warnings |
| platform-top | 0 | 11 passed |
| platform-ambient | 0 | 11 passed |
| platform-api | 0 | 83 passed |
| platform-approval | 0 | 92 passed, 4 skipped |
| platform-brain | 0 | 53 passed |
| platform-core | 0 | 99 passed |
| platform-daemon | 0 | 66 passed |
| platform-deploy | 0 | 43 passed, 1 skipped |
| platform-infra | 0 | 19 passed, 2 skipped |
| platform-p4world | 0 | 12 passed |
| platform-planner | 0 | 18 passed, 1 skipped, 2 deselected |
| platform-sim | 0 | 61 passed |
| platform-tier3build | 0 | 49 passed, 5 skipped |
| platform-tier3ops | 0 | 26 passed |
| platform-tools1 | 0 | 285 passed, 9 skipped, 1 deselected |
| platform-tools2 | 0 | 94 passed |
Totals (b): 3697 passed, 50 skipped, 5 xfailed, 25 deselected (live), **0 failed, 0 errors**.

FAILURES: none at either test point.

## 5. SHAs for Linux runs (full 40-hex)
- cand/pr84-1211 tip: 21532d64c8979b6ef89f2047a20e49a0f0fe0853
- trial after #83: a5d8c50505665c33b7d9323fe1c0ebb9c63500db
- trial/merge-order-1211 final: f5a4f9301436f013255cf68f185c250e55e656fb
- base master: aec1c878fde45c68620283d60f312f44b1f5aeeb
- PR #84 head bundle/platform: 3b2c20664cd84ffb2af9fa2d56e3ddcadbfabfbb

## NOT DONE
- Nothing pushed (by instruction). Branches cand/pr84-1211 and trial/merge-order-1211 are local only. Linux runs out of scope.
- Skip reasons not itemized (runs used -rfE, not -rs).

