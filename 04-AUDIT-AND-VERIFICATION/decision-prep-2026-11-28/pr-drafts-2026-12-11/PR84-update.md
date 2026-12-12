Combines 9 earlier PRs into one, on Aditya's decision of 2026-12-10 (after Javed was worried by the number of PRs). Every original commit is kept; each original PR is closed as 'superseded by' this one, and its branch stays on GitHub.

**DRAFT - do not merge.** See the notes from the included PRs.

> **Update 2026-12-11:** this PR now also carries the reviewed Phase 4 follow-up branches `feat/p4-integrate`, `fix/p4-containment3`, `fix/p4-b6-test-fixture`, `fix/p4-wsl-deploy` and the Linux containment follow-up `fix/p4-containment4-linux`. See "Update 2026-12-11" below. Everything above that section is the original combined-PR text, unchanged except for this note and the heading of the original Decision section. **Merge order: #83 before #84** (Decision 24).

## Included PRs
- #70 UNVERIFIED BUILD P0: records, Volume I specs, F-102 broker modules
- #71 UNVERIFIED BUILD P1: platform foundation (compose stack, bus, registry, memory, graph, world)
- #72 UNVERIFIED BUILD P2: brain (planner, mission engine, executive, agents, reflection)
- #73 UNVERIFIED BUILD P3: body (daemon, queue, initiative, systemd/WSL deploy, ambient)
- #74 UNVERIFIED BUILD P4: Tier-1 tools (dispatcher + 16 features)
- #75 UNVERIFIED BUILD P5: Tier 3 (build chain, coordination, ops) + daemon wiring
- #76 UNVERIFIED BUILD P6: product (desktop app, local API, phone PWA, installer script)
- #77 P7: simulation harness (41/41 SIMULATED) + verify-flag fixes
- #63 deploy: extract runbook unit/env blocks into files with a sync test

## Decision records carried from the included PRs
### From #70
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #71
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #72
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #73
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #74
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #75
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #76
Decided by: Aditya (owner) 2026-12-09: build all phases first, verify later; push draft branches. Second-person check: pending (Javed).

### From #77
Decided by: Aditya (owner) 2026-12-09: simulate and verify with what we have; --no-strict removed; app_write_files tier 2 confined to one folder. Second-person check: pending (Javed).

### From #63
**APPROVE (prepare as reviewed draft PR).** Extract the runbook's deployment blocks into files per `COUNCIL-scope-four-fixes-1208-r1` fix (13); the runbook stays authoritative.
Decided by: Aditya (owner) 2026-12-08. Second-person check: pending (Javed). Javed may prefer docs-only; that is his call at review.

### Original combine decision (2026-12-10)
_(This was the `## Decision` section of this PR before the 2026-12-11 update. Only the heading changed.)_
Decided by: Aditya (owner) 2026-12-10: combine the open PRs into 8 combined draft PRs and close the originals as superseded. Second-person check: pending (Javed).

---

# Update 2026-12-11: Phase 4 follow-ups

## Summary

This update adds five reviewed follow-up branches to #84. Without them, #84 alone is not at parity with the tree that was tested together with the other combined PRs. They also close WSL2 deployment gaps.

- **`feat/p4-integrate`**: Phase 4 integration (computer control, voice/phone, memory/world wiring, deprecations). It also adds the first best-effort containment hook for model-written code and aligns #84's deploy files with #83's B6 runbook paths (Decision 24).
- **`fix/p4-containment3`**: rounds 3 to 5 of the containment review fixes. Native extensions are limited to an explicit stdlib allowlist, and the pytest config is read safely.
- **`fix/p4-b6-test-fixture`**: a TEST-ONLY emulated B6 kill-switch binding for `tests/platform` and the simulation (Decision 33). With it, #84's tests run on Windows next to #83's strictly fail-closed B6 kill switch. **There is no production bypass.**
- **`fix/p4-wsl-deploy`**: closes WSL2 deploy gaps W8/W9 (Decision 34), plus review fixes F1 to F12.
- **`fix/p4-containment4-linux`**: makes the containment hook work on a clean Linux host (AUD-1211-036), with Linux-correct tests and the REVIEW-wp00a fix. Missing pytest excuses only sim F17/F19/F25.

The Python audit hook is **defense in depth, not a security boundary**. On a Night Shift host the real boundary for model-written code is the container sandbox, which arrives in the stacked "M1 Night Shift" PR.

## Changes

Candidate branch: `cand/pr84-1211`, tip `21532d64c8979b6ef89f2047a20e49a0f0fe0853`. It is built on the current #84 head `bundle/platform` `3b2c20664cd84ffb2af9fa2d56e3ddcadbfabfbb` by five `--no-ff` merges:

| # | Merged branch | Source SHA | Merge commit | Result |
|---|---|---|---|---|
| 1 | `feat/p4-integrate` | `3c9dc1f` | `c099bd8` | clean |
| 2 | `fix/p4-containment3` | `2f12eeb` | `29910e5` | clean |
| 3 | `fix/p4-b6-test-fixture` | `ed1e487` | `c9b2cf9` | clean |
| 4 | `fix/p4-wsl-deploy` | `d795003` | `fc26a5b` | clean (git auto-merged `tests/platform/deploy/test_enforcement_check_fix.py`) |
| 5 | `fix/p4-containment4-linux` | `4df8364` | `21532d6` | add/add conflict in `01-CORE-ENGINE/tests/platform/conftest.py`, resolved mechanically |

Conflict resolution (merge 5): both sides created `tests/platform/conftest.py`. One side has the `b6_binding` fixture. The other has `ISOLATED_PYTEST_REASON`, `isolated_pytest_ok` and `needs_isolated_pytest`. No names are shared. The resolution is the union: both docstrings, merged imports, and all three fixtures verbatim.

Size of the update: 30 commits, 108 files changed, +9,189 / -309 (`git diff --shortstat bundle/platform cand/pr84-1211`).

### By area (commits on top of `3b2c206`)

**Platform features and wiring (`feat/p4-integrate`)**
- `1b483c9` computer.screenshot/move/click/type via Windows ctypes, all tier 3 (owner decision 9); `43c261f` computer control uses the runtime's own kill switch.
- `387dddc` old capabilities voice/scheduling/sync/vision/smart-home modules marked DEPRECATED (owner decision 8).
- `0215331` lexical TF-IDF embedder is the SQLite memory default (**lexical, NOT semantic**).
- `c2044c9` persistent World Model + ambient presence wired into `build_daemon`.
- `2e5deb9` voice.turn + self_improve wired into `build_daemon`; phone sync API + PWA panel.
- `10a7838` runbook/deploy Stage 5 planner provider deterministic -> fake (owner decision 1).

**Containment of model-written code (best effort; `feat/p4-integrate`, `fix/p4-containment3`, `fix/p4-containment4-linux`)**
- `2388e38` best-effort containment for model-written code (audit H11 / C-3).
- `a4763ac` per-thread containment hook, sqlite/_winapi/winreg refusals (REVIEW-P4-1210 fixes).
- `38f7479` sealed deny-by-default containment hook (Decisions 14/15).
- `24f7048`, `2bc18dd`, `2f12eeb` hardening rounds 3 to 5: stdlib-only native extensions with an explicit allowlist, and a safe pytest config read.
- `e2e2076`, `b8a579d` containment works on a clean Linux host and the tests are Linux-correct (AUD-1211-036). Only `jarvis_platform/tools/_containment_boot.py` changes in product code: `cpython.PyInterpreterState_Clear` is allowed (`PyInterpreterState_New` stays refused), and a POSIX-only stdlib-extension stem allowlist is added. The Windows allowlist is unchanged.
- `4df8364` sim F17/F19/F25 are excused only for a missing isolated pytest (REVIEW-wp00a).

**Deploy (`feat/p4-integrate`, `fix/p4-wsl-deploy`)**
- `3c9dc1f` #84's `deploy/env/jarvis.env.template`, `deploy/systemd/jarvis.service` and runbook-sync blocks match #83's B6 runbook paths (Decision 24).
- `66425b4` WSL2 deploy gaps W8/W9 (Decision 34); `d795003` review fixes F1 to F12 (REVIEW-P4-WSL-DEPLOY-66425b4).

**Tests only (`fix/p4-b6-test-fixture`)**
- `0839afd` TEST-ONLY emulated B6 binding for `tests/platform` and the sim (Decision 33); `ed1e487` review fixes (REVIEW-P4-B6-FIXTURE-0839afd).

### Review records (read-only Opus/Claude reviews, outside the repo)
Folder `followups\proto-2026-12-09\audit-2026-12-10\` of the records tree:
- `REVIEW-P4-1210.md`: PASS-WITH-FIXES. Fixed by `a4763ac`.
- `REVIEW-FIX-P4-a4763ac.md`: FAIL. Fixed by `38f7479`.
- `REVIEW-FIX-P4-38f7479.md`: PASS-WITH-FIXES. Fixed by `24f7048`.
- `REVIEW-FIX-P4-24f7048.md`: PASS-WITH-FIXES. The round-4 re-check of `2bc18dd` was FAIL (R1, tkinter file I/O). `2f12eeb` (round 5) answers R1.
- `REVIEW-P4-B6-FIXTURE-0839afd.md`: PASS-WITH-NITS. Fixed by `ed1e487`.
- `REVIEW-P4-WSL-DEPLOY-66425b4.md`: PASS-WITH-NITS. Fixed by `d795003`.
- `D:\jarvis-work\m1\REVIEW-wp00a.md`: PASS-WITH-FIXES. Fixed by `4df8364`, confirmed in `D:\jarvis-work\m1\SPOTCHECK-fixes.md`.

## Evidence

### Sequential merge trial (Council condition: record it and keep #83 before #84)
Source: `D:\jarvis-work\m1\RESULT-pr84-candidate.md` section 2. The worktree was `D:\jarvis-work\m1\seqtrial` on branch `trial/merge-order-1211`, starting from master `aec1c87`. The PR heads were taken from `gh pr view`.

| Order | PR | Head ref | Head SHA | Trial merge commit | Result |
|---|---|---|---|---|---|
| 1 | #82 | bundle/recovery-lock | `1d5df91` | `d92fab3` | clean |
| 2 | #86 | bundle/tests-ci | `ed3db74` | `132d034` | clean |
| 3 | #81 | bundle/path-safety | `7bada3f` | `57ea25c` | clean |
| 4 | #87 | bundle/kernel-safety | `10de2ce` | `3404e58` | clean |
| 5 | #85 | bundle/scanner | `6087fc1` | `0f84202` | clean |
| 6 | #80 | bundle/docs | `7d966cb` | `9317379` | clean |
| 7 | #83 | bundle/killswitch-b6 | `9174a46` | `a5d8c50` | clean |
| 8 | #84 (this candidate) | cand/pr84-1211 | `21532d6` | `f5a4f93` | clean |

All 8 merges were clean (git ort auto-merges only, no manual resolution). After #83, the trial tree (`22dacbc9...`) is **identical** to the tree of the earlier audited trial `b74ce9a`'s "merge PR#83" commit `29deb6a`. The final trial differs from `b74ce9a` only by `fix/p4-containment4-linux`, which `b74ce9a` did not contain. Excluding `conftest.py`, the diff is line-for-line identical to `git diff 2f12eeb 4df8364` (866 lines each, 0 differences). `conftest.py` differs only by the union resolution described above.

_(The merge trial above comes from `RESULT-pr84-candidate.md` sections 1 to 3, status COMPLETE, file written 2026-12-11 13:09.)_

### Windows tests
Source: `RESULT-pr84-candidate.md` section 4.
- Runner: `D:\jarvis-work\scripts\Run-P6WindowsChunked-MemGate-1211.ps1`, chunked, waiting for free RAM of at least 2.5 GB and no running VM before each chunk; no gate timeout.
- Logs: `D:\jarvis-work\m1\logs\trial-after83\` and `D:\jarvis-work\m1\logs\trial-final\` (`SUMMARY.txt` plus one file per chunk).

| Test point | Commit | Result |
|---|---|---|
| Trial tip after #83 | `a5d8c50505665c33b7d9323fe1c0ebb9c63500db` | kernel 2,348 passed, 22 skipped, 5 xfailed; capabilities 315 passed, 6 skipped, 22 deselected (no `tests/platform` exists before #84). **0 failed** |
| Trial final tip (master + #82, #86, #81, #87, #85, #80, #83 + this candidate) | `f5a4f9301436f013255cf68f185c250e55e656fb` | **3,697 passed, 0 failed, 0 errors**, 50 skipped, 5 xfailed, 25 deselected (18 chunks: kernel 2,360; capabilities 315; platform-tools1 285 / 9 skipped; platform-sim 61; others in the log) |

Caveat: the Windows run was made on the trial tip `f5a4f93`, which **contains** the candidate `21532d6` merged on top of #80 to #83 and #85 to #87. The candidate alone, on top of `bundle/platform` without the other combined PRs, was not run separately. Skip reasons are not itemized: the runs used `-rfE`, not `-rs`.

### Clean Linux tests (exact candidate)
**Linux (clean disposable clone of jarvis-cleanbase, Ubuntu 24.04, Python 3.12.3, with HARDWARE_RUNBOOK Stage 4 packages installed offline: Pillow 12.3.0, opencv-python-headless 5.0.0.93, numpy 2.5.2, playwright 1.62.0, pytest 9.2.0): 3619 passed, 0 failed, 131 skipped, 25 deselected, 2 xfailed** on the rebuilt merge-trial tip `2544d9d` (master + #82, #86, #81, #87, #85, #80, #83 + this candidate `c3ad34b`). Windows on the same tip: 3697 passed / 0 failed. The earlier clean-clone run without those packages (`f5a4f93`) had 16 failures, all ModuleNotFoundError for PIL/cv2/playwright (Council COUNCIL-pr84-linux-r1 required this re-run). The separate Linux RLIMIT_NPROC follow-up is in the stacked m1/nproc-linux-fix PR.
_Still pending: `RESULT-pr84-candidate.md` says "Linux runs out of scope". No clean-Linux run of `21532d6` or `f5a4f93` exists yet. The full SHAs for that run are in section 5 of that file. Earlier Linux evidence covers only the containment4 branch on its own. `wp00a-r2` at `b8a579d` had 353 passed, 4 failed, 37 skipped; the 4 failures were sim tests missing PIL/cv2, handled later by `m0/test-parity` (LOGBOOK-M1, WP-00a entry). That is not evidence for this candidate._

### Opus review of the exact candidate
**Opus review of the exact candidate: PASS-WITH-FIXES** (`D:\jarvis-work\m1\REVIEW-pr84-candidate.md`; static review of `git diff 3b2c206 21532d6` plus c3ad34b; no tests or attack probes run by the reviewer). No blocking code defect. Containment still refuses when OS limits cannot be applied; the round-5 extension allowlist (2f12eeb) refuses `_tkinter`, `winsound`, `_msi`, `_ssl`, `_sqlite3`, `_wmi`, `_test*`; the B6 test fixture stays in tests/sim; WSL deploy scripts remove no HALT, widen no privilege, LF/no-BOM verified.
Pushed SHA: `c3ad34b` (= `21532d6` + conftest docstring close made byte-identical to `integrate/m1-night-shift`). Tested SHA: merge-trial tip `f5a4f93` (built from `21532d6`).
Recorded follow-ups (not changed here, to keep the candidate identical to what was tested and to avoid a conflict with the stacked M1 PR):
- Round 5 (2f12eeb) was reviewed statically only (this review), not attack-tested.
- `_containment_boot.py:259-264` comment says allowlisted extensions take no paths; on Linux `_multiprocessing` can create/unlink named semaphores without an audit event (low impact). Comment to be corrected in a follow-up.
- Linux `RLIMIT_NPROC` per-uid issue is fixed on the stacked `m1/nproc-linux-fix` PR, not in this candidate.
- NIT: if the WSL bootstrap's HALT-removal self-check ever succeeded, the script stops without recreating HALT; follow-up to recreate HALT before exit.
_Council 8a requires a passing Opus review of the exact #84 candidate before push. The branch-level reviews listed above exist. A review of `cand/pr84-1211` as a whole, including the conftest.py union resolution, has not been recorded yet._

## Known gaps / UNVERIFIED items
- **Clean-Linux and Opus-review evidence for the exact candidate are still pending** (placeholders above). Windows is green on the merge-trial tip, which contains the candidate (see the caveat above). Per Council 8a these are preconditions for pushing this update.
- The containment hook is **best effort and defense in depth**. It is a Python audit hook, not an OS boundary. Known open items, recorded as finding candidates in Council ruling `COUNCIL-open-items-pr-decisions-r1` §3:
  - (b) on Linux the read roots include all of `/usr` (Low);
  - `_posixsubprocess.fork_exec` audit behaviour is unverified;
  - the POSIX allowlist was reviewed only on the Ubuntu 24.04 layout.
- Linux `RLIMIT_NPROC`: the containment limit in this candidate is the old flat value. On Linux under same-UID load it causes `can't start new thread` / `EAGAIN` failures (Council §3 d, Medium). The fix is the separate stacked draft `m1/nproc-linux-fix`, which is **not** part of this update.
- On Linux clones, 14 contained-pytest tests skip when pytest is not visible to `python -I` children. The venv-based runner later made them run in the M1 Linux runs, which are not runs of this candidate.
- The B6 fixture is **TEST/SIMULATION ONLY**. Per the review nit, its `emulate()` replaces `SafetyBinding.require_daemon` and `safety.verify_sqlite_descriptor` with path-independent no-ops for the rest of the test or sim process. It is never imported by production code.
- WSL2 deploy scripts are **UNVERIFIED-ON-HOST**: the laptop had no running hypervisor when these branches were written.
- The `REVIEW-FIX-P4-24f7048` round-4 FAIL (R1) is answered by `2f12eeb`. The drafter found no separate re-review record of round 5. The pending exact-candidate review should cover it.
- Not deployable. B6 enrollment (runbook Stage 5b) and F-093/F-094 still block deployment.

## Stack / merge order
- Master stays untouched. Nothing here merges until Javed's second-person check.
- Order of the combined drafts, as in the trial: #82, #86, #81, #87, #85, #80, **#83, then #84**.
- Stacked on this PR, as separate drafts:
  1. **M1 Night Shift**: `integrate/m1-night-shift` (`ec1c093`), base `bundle/platform`.
  2. `m1/pin-sandbox-base` (`4e2e808`)
  3. `m1/nproc-linux-fix` (`62e6fc1`)
  4. `m1/host-pins` (`45430f1`)
- Note for the stacked M1 PR: `integrate/m1-night-shift` resolved the same `tests/platform/conftest.py` add/add conflict with its own union text. A local `git merge-tree` of `cand/pr84-1211` with `integrate/m1-night-shift` reports a **content conflict in that file**. It will need one mechanical resolution when the stack is rebased or merged.

## Decision
Update draft PR #84 with `feat/p4-integrate`, `fix/p4-containment3`, `fix/p4-b6-test-fixture`, and `fix/p4-wsl-deploy`, including the reviewed Linux containment follow-up from `fix/p4-containment4-linux`.
Aditya authorized the update in Decisions 24, 33, 34, 39, 42 and 45 to restore integration parity and address WSL2 deployment gaps. The B6 fixture is test/simulation only. The Python audit hook is defense in depth.
Conditions: Before push, attach passing Opus review and green Windows and clean-Linux evidence for the exact #84 candidate. Record the sequential merge trial and preserve #83 before #84. Keep #84 draft and leave master untouched.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
