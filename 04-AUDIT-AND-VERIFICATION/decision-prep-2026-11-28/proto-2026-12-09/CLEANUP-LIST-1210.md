# Cleanup list 2026-12-10 (LIST ONLY)

Prepared 2026-12-10 by a read-only Claude inventory agent. Owner decision: cleanup is LIST ONLY; nothing below has been deleted, moved, pruned, checked out, stashed, committed or pushed. Only `git fetch origin --quiet` was run.

Rules used: SAFE-TO-DELETE = clean worktree and HEAD on origin (own branch pushed and equal, or HEAD contained in an origin/bundle/* branch or origin/master). KEEP-LOCAL-WORK = uncommitted changes or commits not on origin. ACTIVE = in use now (p4/integrate, build/wt-f102, pr-ready/b6, pr-ready/trial, bundle/*, decision-prep, scratch/*), always kept. Tmp folders cited by a record in `followups\proto-2026-12-09\` = KEEP-EVIDENCE.

Sizes are working-tree file sizes on disk (Get-ChildItem -Recurse -Force, Length sum); worktrees share the main repo object store, so removing a worktree frees roughly its listed size.

Note: the worktree set changed while this list was made (scratch/rev-074eaab disappeared; scratch/prev-* and scratch/trial2-1210 appeared). Re-run `git worktree list` before acting.

## Worktrees: SAFE-TO-DELETE (51 worktrees, about 658.9 MB)

| Path | Branch | HEAD | Last commit | Uncommitted | Branch on origin | Ahead/behind origin | HEAD contained in | Size MB |
|---|---|---|---|---|---|---|---|---|
| D:/jarvis-scratch/verify-now | (detached) | c888993 | 2026-12-10 | 0 | n/a | - | origin/bundle/platform | 11.2 |
| D:/jarvis-work/b6 | fix/b6-killswitch-cp0708 | 80c9f5c | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/killswitch-b6 | 47.5 |
| D:/jarvis-work/build/p0 | build/p0 | f81f8d6 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.9 |
| D:/jarvis-work/build/p0-a | build/p0-a | adbef0e | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.6 |
| D:/jarvis-work/build/p0-b | build/p0-b | fa296b9 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.8 |
| D:/jarvis-work/build/p1 | build/p1 | 701f096 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.1 |
| D:/jarvis-work/build/p1-a | build/p1-a | 0ffab5e | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.8 |
| D:/jarvis-work/build/p1-b | build/p1-b | ef04fea | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.9 |
| D:/jarvis-work/build/p2 | build/p2 | d29aaa2 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.7 |
| D:/jarvis-work/build/p2-a | build/p2-a | 9895ac7 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.9 |
| D:/jarvis-work/build/p2-b | build/p2-b | ea428dc | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.3 |
| D:/jarvis-work/build/p3 | build/p3 | 87ede92 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.9 |
| D:/jarvis-work/build/p3-a | build/p3-a | e710f37 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.3 |
| D:/jarvis-work/build/p3-b | build/p3-b | 16f9984 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 8.9 |
| D:/jarvis-work/build/p4 | build/p4 | 30e18d6 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 10.2 |
| D:/jarvis-work/build/p4-a | build/p4-a | 9c64503 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9 |
| D:/jarvis-work/build/p4-b | build/p4-b | 0ad95ef | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.1 |
| D:/jarvis-work/build/p5 | build/p5 | 40e738f | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 10.5 |
| D:/jarvis-work/build/p5-a | build/p5-a | 5ef7304 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.6 |
| D:/jarvis-work/build/p5-b | build/p5-b | f45ace7 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.8 |
| D:/jarvis-work/build/p6 | build/p6 | 0467e03 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 10.7 |
| D:/jarvis-work/build/p6-a | build/p6-a | f6eefd4 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 86.9 |
| D:/jarvis-work/build/p6-b | build/p6-b | 15ce894 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 9.2 |
| D:/jarvis-work/build/p7 | build/p7 | 5bebc60 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 15.6 |
| D:/jarvis-work/build/p7-fix | build/p7-fix | 96593f3 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 11.1 |
| D:/jarvis-work/build/p7-sim | build/p7-sim | 97916cf | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/platform | 10.9 |
| D:/jarvis-work/build/wt-f015 | fix/f015-objection-pending-replay | 828cb75 | 2026-12-10 | 0 | yes | 0/0 | origin/bundle/kernel-safety | 9.3 |
| D:/jarvis-work/build/wt-register | docs/register-f144-f146 | e555d80 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/docs | 8.6 |
| D:/jarvis-work/wave4-2026-12-06/wt-ci | ci/hermetic-tests | 89c125e | 2026-12-06 | 0 | yes | 0/0 | origin/bundle/tests-ci | 13.2 |
| D:/jarvis-work/wave4-2026-12-06/wt-claudemd | docs/claude-md-state-1206 | 80742f0 | 2026-12-06 | 0 | yes | 0/0 | origin/bundle/docs | 8.6 |
| D:/jarvis-work/wave4-2026-12-06/wt-fsroot | fix/test-fsroot-cross-drive | 7d45620 | 2026-12-06 | 0 | yes | 0/0 | origin/bundle/tests-ci | 13.2 |
| D:/jarvis-work/wave4-2026-12-06/wt-register | docs/findings-register-dedupe-1206 | 3a5530a | 2026-12-06 | 0 | yes | 0/0 | origin/bundle/docs | 8.6 |
| D:/jarvis-work/wave4-2026-12-06/wt-trace | fix/interpreter-trace-blind-spots | 6bf2b4b | 2026-12-06 | 0 | yes | 0/0 | - | 13.3 |
| D:/jarvis-work/wave5-2026-12-07/wt-cienv | fix/ci-env-test-preconditions | 3d1842b | 2026-12-07 | 0 | yes | 0/0 | origin/bundle/tests-ci | 9.5 |
| D:/jarvis-work/wave5-2026-12-07/wt-f109 | fix/f109-blank-audit-path | 2130c76 | 2026-12-07 | 0 | yes | 0/0 | origin/bundle/path-safety | 13.4 |
| D:/jarvis-work/wave5-2026-12-07/wt-f115-clock | fix/f115-clock-boot-deadline | c0a143e | 2026-12-10 | 0 | no | - | origin/bundle/path-safety | 13.7 |
| D:/jarvis-work/wave5-2026-12-07/wt-f144 | fix/f144-halt-state-paths-absolute | 1f18c10 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/path-safety | 13.5 |
| D:/jarvis-work/wave5-2026-12-07/wt-fix10 | fix/recovery-admission-lock-contention | bc31f02 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/recovery-lock | 13.3 |
| D:/jarvis-work/wave5-2026-12-07/wt-fix13 | deploy/extract-runbook-units | 262c500 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/platform | 13.3 |
| D:/jarvis-work/wave5-2026-12-07/wt-fix17 | fix/recovery-release-active-typed | 1d5df91 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/recovery-lock | 13.4 |
| D:/jarvis-work/wave5-2026-12-07/wt-fix9 | fix/f109-audit-db-absolute-path | 4623515 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/path-safety | 13.4 |
| D:/jarvis-work/wave5-2026-12-07/wt-halt-parent | fix/halt-parent-fail-closed | ccb1f40 | 2026-12-09 | 0 | yes | 0/0 | origin/bundle/kernel-safety | 13.3 |
| D:/jarvis-work/wave5-2026-12-07/wt-ndy | docs/notdoneyet-reconciliation-1208 | 8226e12 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/docs | 8.6 |
| D:/jarvis-work/wave5-2026-12-07/wt-pr50 | fix/b6-followup-harness-refusal | b4a6a1e | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/killswitch-b6 | 13.6 |
| D:/jarvis-work/wave5-2026-12-07/wt-regcand | docs/register-candidates-1208 | 30375f3 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/docs | 8.7 |
| D:/jarvis-work/wave5-2026-12-07/wt-regrec | docs/register-reconciliation-1207 | 407c570 | 2026-12-07 | 0 | yes | 0/0 | origin/bundle/docs | 8.7 |
| D:/jarvis-work/wave5-2026-12-07/wt-scan18 | fix/interpreter-trace-readback-taint | 380a910 | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/scanner | 13.4 |
| D:/jarvis-work/wave5-2026-12-07/wt-scanfp | fix/interpreter-trace-fp-reduction | ed744bd | 2026-12-08 | 0 | yes | 0/0 | origin/bundle/scanner | 13.3 |
| D:/jarvis-work/wave5-2026-12-07/wt-soak | scratch/ci-soak-fix10 | 40df3db | 2026-12-08 | 0 | yes | 0/0 | - | 8.6 |
| D:/jarvis-work/wave5-2026-12-07/wt-trace55 | fix/interpreter-trace-blind-spots-on-f110 | 999b809 | 2026-12-07 | 0 | yes | 0/0 | origin/bundle/scanner | 13.3 |
| D:/jarvis-work/wt-regclose | docs/register-closures-1204 | 3fdeb4c | 2026-12-05 | 0 | yes | 0/0 | origin/bundle/docs | 8.7 |

## Worktrees: KEEP-LOCAL-WORK (21 worktrees, about 214 MB)

| Path | Branch | HEAD | Last commit | Uncommitted | Branch on origin | Ahead/behind origin | HEAD contained in | Size MB |
|---|---|---|---|---|---|---|---|---|
| C:/Users/DELL/Downloads/jarvis-h0/.claude/worktrees/agent-acf179975146ff0bf | worktree-agent-acf179975146ff0bf | 84c2716 | 2026-10-17 | 5: ?? tests/test_fable_periph_capabilities_validation.py; ?? tests/test_fable_periph_interpreter_trace.py; ?? tests/test_fable_periph_path_containment.py; ?? tests/test_fable_periph_research_ssrf.py; ?? tests/test_fable_periph_scope_guard.py | no | - | origin/master (+bundles) | 7.8 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/b2-implementation | b2-implementation-worktree | 3980783 | 2026-09-08 | 5: M core/mission_runner.py; M tests/test_mission_runner.py; ?? campaigns/B2-tool-registry/HUMAN-PRINCIPAL-DEC-1.md; ?? core/tool_registry.py; ?? tests/test_tool_registry.py | no | - | origin/master (+bundles) | 7.1 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/b2-tool-registry | b2-tool-registry-worktree | 3e4ba48 | 2026-09-08 | 1: ?? campaigns/B2-tool-registry/ | no | - | origin/master (+bundles) | 3.8 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/c4-disagree-loudly | c4-disagree-loudly-worktree | d1088ba | 2026-09-08 | 1: ?? campaigns/C4-disagree-loudly/ | no | - | origin/master (+bundles) | 3.8 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/c4-implementation | c4-implementation-worktree | 359dce5 | 2026-09-09 | 4: M core/campaign_state.py; ?? campaigns/C4-disagree-loudly/HUMAN-PRINCIPAL-DEC-1.md; ?? core/objection.py; ?? tests/test_objection.py | no | - | origin/master (+bundles) | 7.2 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/cr013-event-ingress | cr013-event-ingress-worktree | 805a20a | 2026-09-05 | 4: ?? core/event_ingress.py; ?? core/event_instance.py; ?? tests/test_event_ingress.py; ?? tests/test_event_instance.py | no | - | origin/master (+bundles) | 6.6 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/cr013-event-instance | cr013-event-instance-worktree2 | 7db5fea | 2026-09-05 | 2: ?? core/event_instance.py; ?? tests/test_event_instance.py | no | - | origin/master (+bundles) | 6.5 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/cr014-resource-kind-enforcement | cr014-resource-kind-enforcement-worktree | ef46ba7 | 2026-09-05 | 3: ?? configs/operational_event_taxonomy.json; ?? core/resource_kind_constraint.py; ?? tests/test_resource_kind_constraint.py | no | - | origin/master (+bundles) | 6.7 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/cr014-taxonomy-content | cr014-taxonomy-content-worktree | ef46ba7 | 2026-09-05 | 6: ?? .pytest_tmp_cr014_final_full_regression/; ?? .pytest_tmp_cr014_full_regression/; ?? configs/operational_event_taxonomy.json; ?? core/resource_kind_constraint.py; ?? tests/test_operational_event_taxonomy_content.py; ?? tests/test_resource_kind_constraint.py | no | - | origin/master (+bundles) | 38.3 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/cr015-observation-sources | cr015-observation-sources-worktree | ac81900 | 2026-09-05 | 2: ?? core/observation_sources.py; ?? tests/test_observation_sources.py | no | - | origin/master (+bundles) | 6.9 |
| C:/Users/DELL/Downloads/jarvis-h0/.worktrees/historical-decisions | historical-decisions-worktree | 1fe16d2 | 2026-09-08 | 1: ?? campaigns/historical-decisions-retrospective/ | no | - | origin/master (+bundles) | 3.9 |
| C:/Users/DELL/Downloads/jarvis-h0-worktree-concurrency | concurrency-recovery-worktree | 075ad0a | 2026-09-05 | 12 | no | - | origin/master (+bundles) | 5.3 |
| D:/jarvis-work/f010-sync-request-timeout | fix/f010-sync-request-timeout | 9410ac7 | 2026-11-28 | 0 | yes | 1/2 | - | 12.8 |
| D:/jarvis-work/p4/computer-deprecate | feat/p4-computer-deprecate | 387dddc | 2026-12-10 | 0 | no | - | - | 13.5 |
| D:/jarvis-work/p4/containment | feat/p4-containment | 2388e38 | 2026-12-10 | 0 | no | - | - | 12.5 |
| D:/jarvis-work/p4/memory-world | feat/p4-memory-world | c2044c9 | 2026-12-10 | 0 | no | - | - | 12.5 |
| D:/jarvis-work/p4/voice-phone | feat/p4-voice-phone | 2e5deb9 | 2026-12-10 | 0 | no | - | - | 12.5 |
| D:/jarvis-work/pr-ready/sim-b6 | (detached) | e6c6d44 | 2026-12-10 | 0 | n/a | - | - | 14.7 |
| D:/jarvis-work/prep-review-2026-11-27 | prep/review-2026-11-27 | 87aaf21 | 2026-11-27 | 1: ?? _prep/ | no | - | origin/master (+bundles) | 9.2 |
| D:/jarvis-work/wave1-research | prep/wave1-research | 87aaf21 | 2026-11-27 | 1: ?? _drafts/ | no | - | origin/master (+bundles) | 8.7 |
| D:/jarvis-work/wt-combined5 | (detached) | 42e8d0b | 2026-12-06 | 0 | n/a | - | - | 13.7 |

## Worktrees: ACTIVE (12 worktrees, about 160 MB)

| Path | Branch | HEAD | Last commit | Uncommitted | Branch on origin | Ahead/behind origin | HEAD contained in | Size MB |
|---|---|---|---|---|---|---|---|---|
| D:/jarvis-work/build/wt-f102 | feat/f102-approval-broker | 89156a4 | 2026-12-10 | 0 | no | - | - | 13.5 |
| D:/jarvis-work/bundle/docs | bundle/docs | 2cbb2ff | 2026-12-10 | 0 | yes | 18/0 | - | 8.7 |
| D:/jarvis-work/bundle/kernel-safety | bundle/kernel-safety | 10de2ce | 2026-12-10 | 0 | yes | 0/0 | origin/bundle/kernel-safety | 9.6 |
| D:/jarvis-work/bundle/path-safety | bundle/path-safety | 7bada3f | 2026-12-10 | 0 | yes | 0/0 | origin/bundle/path-safety | 13.8 |
| D:/jarvis-work/bundle/platform | bundle/platform | 3b2c206 | 2026-12-10 | 0 | yes | 0/0 | origin/bundle/platform | 11.6 |
| D:/jarvis-work/bundle/scanner | bundle/scanner | 6087fc1 | 2026-12-10 | 0 | yes | 0/0 | origin/bundle/scanner | 13.4 |
| D:/jarvis-work/bundle/tests-ci | bundle/tests-ci | ed3db74 | 2026-12-10 | 0 | yes | 0/0 | origin/bundle/tests-ci | 13.3 |
| D:/jarvis-work/decision-prep | records/decision-prep-2026-11-28 | 00c232e | 2026-12-10 | 0 | yes | 33/0 | - | 17.4 |
| D:/jarvis-work/p4/integrate | feat/p4-integrate | a4763ac | 2026-12-10 | 0 | no | - | - | 17.3 |
| D:/jarvis-work/pr-ready/b6 | fix/b6-rebase-1210 | 074eaab | 2026-12-10 | 0 | no | - | - | 14.4 |
| D:/jarvis-work/pr-ready/trial | scratch/merge-trial-1210 | 7da6341 | 2026-12-10 | 0 | no | - | - | 18.3 |
| D:/jarvis-work/scratch/ci-proof-1210 | scratch/ci-proof-1210 | 234bd7f | 2026-12-10 | 0 | yes | 0/0 | - | 8.7 |
| D:/jarvis-work/scratch/prev-81 | (appeared during inventory) | 7bada3f | - | not checked | - | - | - | see scratch table |
| D:/jarvis-work/scratch/prev-82 | (appeared during inventory) | 1d5df91 | - | not checked | - | - | - | see scratch table |
| D:/jarvis-work/scratch/prev-85 | (appeared during inventory) | 6087fc1 | - | not checked | - | - | - | see scratch table |
| D:/jarvis-work/scratch/prev-86 | (appeared during inventory) | ed3db74 | - | not checked | - | - | - | see scratch table |
| D:/jarvis-work/scratch/prev-87 | (appeared during inventory) | 10de2ce | - | not checked | - | - | - | see scratch table |
| D:/jarvis-work/scratch/prev-master | (appeared during inventory) | aec1c87 | - | not checked | - | - | - | see scratch table |
| D:/jarvis-work/scratch/trial2-1210 | (appeared during inventory) | e6800cc | - | not checked | - | - | - | see scratch table |

Notes on worktrees:
- All 12 KEEP-LOCAL-WORK worktrees under `C:\Users\DELL\Downloads\jarvis-h0\.worktrees\`, `.claude\worktrees\` and `C:\Users\DELL\Downloads\jarvis-h0-worktree-concurrency` have HEAD on origin/master but hold UNCOMMITTED files (Sep-Oct campaign drafts, untracked modules, pytest tmp dirs). Their branches are local-only. Owner should decide whether those files are superseded by merged work before any removal. The concurrency worktree holds 12 untracked `.pytest_tmp_*` dirs only.
- `D:/jarvis-work/p4/{computer-deprecate,containment,memory-world,voice-phone}`: clean but local-only branches whose HEAD is on NO origin branch (commits exist only on this machine). `D:/jarvis-work/pr-ready/sim-b6` and `D:/jarvis-work/wt-combined5` are detached HEADs not on any origin branch.
- `D:/jarvis-work/f010-sync-request-timeout`: branch on origin, local is 1 ahead and 2 behind (diverged).
- ACTIVE `bundle/docs` is 18 commits ahead of origin, `decision-prep` is 33 ahead (unpushed); `build/wt-f102`, `p4/integrate`, `pr-ready/b6`, `pr-ready/trial` are local-only branches not on origin.
- `D:/jarvis-scratch/verify-now` (detached c888993, today) is clean and contained in origin/bundle/platform, so SAFE by rule; it is the 12-10 verify run tree, so confirm the verify result is recorded before removing.
- `wave5-2026-12-07/wt-f115-clock`: its branch is local-only, but HEAD is contained in origin/bundle/path-safety, so SAFE by rule. `git worktree remove` keeps the branch ref either way.
- `wave4/wt-trace` and `wave5/wt-soak`: own branch pushed and equal (not in a bundle).

## Local branches with no worktree and not on origin (KEEP, flagged) (5)

| Branch | HEAD | Last commit | HEAD contained in |
|---|---|---|---|
| a5-s6-continuous-cycle-driver | 6382436 | 2026-09-02 | origin/master |
| cr013-event-instance-worktree | 2ec3ea5 | 2026-09-05 | origin/master |
| fix/f016-campaign-state-bootstrap | 87aaf21 | 2026-11-27 | origin/master |
| reflection-tier-fix-worktree | 359dce5 | 2026-09-09 | origin/master |
| ultrareview-base | cb6261d | 2026-08-21 | origin/master |

All five point at commits already in origin/master, so no commit would be lost if they were deleted later; listed as KEEP per instruction.

## D:\jarvis-work\audit\ : SAFE-TO-DELETE (32 items, about 237.2 MB)

| Name | Type | Size MB | Cited by (proto-2026-12-09) |
|---|---|---|---|
| tmp-final-exp_fail_as_success.py | dir | 0.16 | - |
| tmp-final-exp_tier_bypass.py | dir | 0.16 | - |
| tmp-final-kernel | dir | 23.72 | - |
| tmp-final-p2 | dir | 0.24 | - |
| tmp-final-plat | dir | 15.62 | - |
| tmp-fix-p1 | dir | 10.25 | - |
| tmp-fix-p1b | dir | 33.93 | - |
| tmp-fix-p1c | dir | 6.86 | - |
| tmp-fix-p2p4 | dir | 12.48 | - |
| tmp-fix-p2p4-e2e | dir | 0.49 | - |
| tmp-fix-p2p4b | dir | 36.16 | - |
| tmp-fix-p5 | dir | 0.29 | - |
| tmp-fix-p5b | dir | 35.18 | - |
| tmp-fix-p5c | dir | 2.12 | - |
| tmp-int-f2 | dir | 2.35 | - |
| tmp-int-f3 | dir | 1.15 | - |
| tmp-int-kernel | dir | 23.72 | - |
| tmp-int-ol | dir | 0.03 | - |
| tmp-int-plat | dir | 15.39 | - |
| tmp-int-plat2 | dir | 15.4 | - |
| tmp-p4cap1-after | dir | 0 | - |
| tmp-p4cap1-before | dir | 0 | - |
| tmp-p6-after | dir | 0.21 | - |
| tmp-p6-before | dir | 0.16 | - |
| tmp-probe-AFTER-exp_fail_as_success.py | dir | 0.16 | - |
| tmp-probe-AFTER-exp_tier_bypass.py | dir | 0.16 | - |
| tmp-probe-BEFORE-exp_fail_as_success.py | dir | 0.15 | - |
| tmp-probe-BEFORE-exp_tier_bypass.py | dir | 0.16 | - |
| tmp-probe2-AFTER | dir | 0.24 | - |
| tmp-probe2-BEFORE | dir | 0.22 | - |
| probe_p4cap1-after.json | file | 0 | - |
| probe_p4cap1-before.json | file | 0 | - |

## D:\jarvis-work\audit\ : KEEP-EVIDENCE (45 items, about 142.5 MB)

| Name | Type | Size MB | Cited by (proto-2026-12-09) |
|---|---|---|---|
| tmp-crosscut | dir | 10.24 | AUDIT-CROSSCUT.md (wildcard tmp-crosscut* cited) |
| tmp-crosscut-exp | dir | 0.78 | (wildcard tmp-crosscut* cited) |
| tmp-fix-p3p6 | dir | 11.63 | FIX-P3-P6.md |
| tmp-fix-p3p6-base | dir | 9.43 | FIX-P3-P6.md |
| tmp-fix-p3p6-cli | dir | 0.12 | FIX-P3-P6.md |
| tmp-fix-p3p6-daemonapi | dir | 0.12 | FIX-P3-P6.md |
| tmp-fix-p3p6-live | dir | 0.18 | FIX-P3-P6.md |
| tmp-fix-p3p6-restart | dir | 0.12 | FIX-P3-P6.md |
| tmp-fix-p3p6b | dir | 23.69 | FIX-P3-P6.md |
| tmp-fix-p3p6c | dir | 0.95 | FIX-P3-P6.md |
| tmp-fix-p4b | dir | 11.68 | FIX-P4B.md |
| tmp-fix-p4bb | dir | 23.68 | FIX-P4B.md |
| tmp-fix-review | dir | 16.08 | FIX-REVIEW-1210.md |
| tmp-p1foundation | dir | 0.11 | AUDIT-P1-FOUNDATION.md |
| tmp-p2brain | dir | 0.54 | AUDIT-P2-BRAIN.md |
| tmp-p3 | dir | 1.14 | AUDIT-P3-BODY.md |
| tmp-p4cap1 | dir | 0 | AUDIT-P4-CAPABILITIES-1.md |
| tmp-p4cap2 | dir | 2.32 | AUDIT-P4-CAPABILITIES-2.md |
| tmp-p5tier3 | dir | 1.86 | AUDIT-P5-TIER3.md |
| tmp-p6 | dir | 2.19 | AUDIT-P6-PRODUCT.md |
| tmp-review-plat | dir | 8.5 | (wildcard tmp-review-* cited) |
| tmp-review-sim | dir | 7.13 | (wildcard tmp-review-* cited) |
| fix-p4b-after-kernel.log | file | 0 | (wildcard fix-p4b-* cited) |
| fix-p4b-after-platform.log | file | 0 | (wildcard fix-p4b-* cited) |
| fix-p4b-after-tools2.log | file | 0 | (wildcard fix-p4b-* cited) |
| fix-p4b-base-kernel.log | file | 0 | (wildcard fix-p4b-* cited) |
| fix-p4b-base-platform.log | file | 0 | (wildcard fix-p4b-* cited) |
| fix-p4b-before-newtests.log | file | 0.04 | (wildcard fix-p4b-* cited) |
| tmp-crosscut-pytest.txt | file | 0 | (wildcard tmp-crosscut* cited) |
| tmp-crosscut-sim-sub.json | file | 0 | (wildcard tmp-crosscut* cited) |
| tmp-crosscut-sim.txt | file | 0 | (wildcard tmp-crosscut* cited) |
| tmp-crosscut-trace.txt | file | 0 | (wildcard tmp-crosscut* cited) |
| tmp-fix-edit1.py | file | 0.01 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit10.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit11.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit2.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit3.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit4.py | file | 0.01 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit5.py | file | 0.01 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit6.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit7.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit8.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-edit9.py | file | 0 | (wildcard tmp-fix-edit* cited) |
| tmp-fix-msg.txt | file | 0 | FIX-P3-P6.md |
| tmp-fix-p3p6-base.tar | file | 9.93 | not cited by name; kept because sibling tmp-fix-p3p6-base is cited in FIX-P3-P6.md |

## D:\jarvis-work\scratch\ : ACTIVE (26 items, about 289.7 MB)

| Name | Type | Size MB | Cited by (proto-2026-12-09) |
|---|---|---|---|
| b6fix-probe | dir | 0.01 | - |
| b6fix-tmp | dir | 40.82 | B6-REBASE-1210.md |
| ci-proof-1210 | dir | 8.66 | - |
| f102s2-bt | dir | 39.15 | F102-S2-IMPL-1210.md |
| f102s2-mut | dir | 45.42 | F102-S2-IMPL-1210.md |
| fixp4 | dir | 67.35 | FIX-P4-REVIEW-1210.md |
| fixp4b | dir | 0 | - |
| prev-81 | dir | 8.74 | - |
| prev-82 | dir | 8.65 | - |
| prev-85 | dir | 8.71 | - |
| prev-86 | dir | 13.05 | - |
| prev-86-tmp | dir | 4.61 | - |
| prev-87 | dir | 8.65 | - |
| prev-master | dir | 13.04 | - |
| prev-master-tmp | dir | 4.66 | - |
| trial2-1210 | dir | 13.17 | PROGRESS-LOG-2026-12-10.md |
| trial2-tmp | dir | 4.98 | - |
| prev-85-trace.log | file | 0 | - |
| prev-86.log | file | 0 | - |
| prev-master-trace.log | file | 0 | - |
| prev-master.log | file | 0 | - |
| review83a-pytest.log | file | 0 | - |
| review83b-pytest.log | file | 0 | - |
| rm0bf.diff | file | 0.03 | - |
| rm324.diff | file | 0.02 | - |
| run-prev.ps1 | file | 0 | - |

Scratch evidence flags (still ACTIVE, but also cited): b6fix-tmp (B6-REBASE-1210.md), f102s2-bt and f102s2-mut (F102-S2-IMPL-1210.md), fixp4 (FIX-P4-REVIEW-1210.md), trial2-1210 (PROGRESS-LOG-2026-12-10.md).

## Totals

| Category | Count | Approx size MB |
|---|---|---|
| audit-KEEP-EVIDENCE | 45 | 142.5 |
| audit-SAFE-TO-DELETE | 32 | 237.2 |
| scratch-ACTIVE | 26 | 289.7 |
| wt-ACTIVE | 12 | 160 |
| wt-KEEP-LOCAL-WORK | 21 | 214 |
| wt-SAFE-TO-DELETE | 51 | 658.9 |
| **Reclaimable if owner approves (SAFE worktrees + SAFE audit tmp)** | 83 | 896.1 |

## Commands that WOULD remove the SAFE-TO-DELETE items

**NOT RUN. Owner approval required.** Review each line; re-check `git -C <path> status --porcelain` is empty right before running. `git worktree remove` refuses a dirty tree (do not add --force). Branch refs are not deleted by these commands.

```powershell
# NOT RUN -- owner approval required
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-scratch/verify-now"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/b6"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p0"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p0-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p0-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p1"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p1-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p1-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p2"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p2-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p2-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p3"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p3-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p3-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p4"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p4-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p4-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p5"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p5-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p5-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p6"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p6-a"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p6-b"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p7"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p7-fix"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/p7-sim"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/wt-f015"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/build/wt-register"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave4-2026-12-06/wt-ci"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave4-2026-12-06/wt-claudemd"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave4-2026-12-06/wt-fsroot"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave4-2026-12-06/wt-register"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave4-2026-12-06/wt-trace"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-cienv"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-f109"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-f115-clock"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-f144"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-fix10"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-fix13"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-fix17"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-fix9"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-halt-parent"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-ndy"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-pr50"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-regcand"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-regrec"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-scan18"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-scanfp"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-soak"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wave5-2026-12-07/wt-trace55"
git -C C:\Users\DELL\Downloads\jarvis-h0 worktree remove "D:/jarvis-work/wt-regclose"

# NOT RUN -- owner approval required (unreferenced D:\jarvis-work\audit items)
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-final-exp_fail_as_success.py" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-final-exp_tier_bypass.py" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-final-kernel" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-final-p2" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-final-plat" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p1" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p1b" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p1c" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p2p4" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p2p4-e2e" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p2p4b" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p5" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p5b" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-fix-p5c" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-int-f2" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-int-f3" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-int-kernel" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-int-ol" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-int-plat" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-int-plat2" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-p4cap1-after" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-p4cap1-before" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-p6-after" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-p6-before" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-probe-AFTER-exp_fail_as_success.py" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-probe-AFTER-exp_tier_bypass.py" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-probe-BEFORE-exp_fail_as_success.py" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-probe-BEFORE-exp_tier_bypass.py" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-probe2-AFTER" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\tmp-probe2-BEFORE" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\probe_p4cap1-after.json" -Recurse -Force -Confirm:$false
Remove-Item -LiteralPath "D:\jarvis-work\audit\probe_p4cap1-before.json" -Recurse -Force -Confirm:$false
```

## Executed 2026-12-10 (Decision 23)

Run by a Claude agent under Decision 23 (OWNER-DECISIONS-2026-12-10.md). Full command log: `D:\jarvis-work\logs-2026-12-10\cleanup-1210.log`. One `git fetch origin --quiet` at start. Each worktree re-checked immediately before removal: still in `git worktree list`, `status --porcelain` empty, HEAD in `git branch -r --contains`, no process command line referencing the path; then `git worktree remove` WITHOUT --force. Branch refs NOT deleted. `D:\jarvis-scratch\verify-now` removed only after confirming "Verification at close" is in JARVIS-SESSION-RECORD-2026-12-10.md. Audit items re-grepped (boundary-aware, recursive, excluding this list file) in proto-2026-12-09 and checked against cited wildcards (tmp-crosscut*, tmp-fix-edit*.py, tmp-review-*); each path asserted to start with `D:\jarvis-work\audit\`. `git worktree prune` run at the end. Nothing under scratch/, p4/, pr-ready/, bundle/, build/wt-f102, decision-prep, linux-runs/, logs-2026-12-10/, D:\jarvis-vm\ or the main repo tree was touched.

Counts: worktrees removed 50 of 51; audit items removed 32 of 32; skipped 1.
Disk: D: free before 182373703680 bytes (169.85 GB), after 183320002560 bytes (170.73 GB); freed 946298880 bytes (about 902.5 MB). Other agents were writing to D: concurrently, so this delta is approximate.

### Deleted worktrees

| Path | HEAD | Contained in (first match) |
|---|---|---|
| D:/jarvis-scratch/verify-now | c888993 | origin/bundle/platform |
| D:/jarvis-work/build/p0 | f81f8d6 | origin/build/p0 |
| D:/jarvis-work/build/p0-a | adbef0e | origin/build/p0 |
| D:/jarvis-work/build/p0-b | fa296b9 | origin/build/p0 |
| D:/jarvis-work/build/p1 | 701f096 | origin/build/p1 |
| D:/jarvis-work/build/p1-a | 0ffab5e | origin/build/p1 |
| D:/jarvis-work/build/p1-b | ef04fea | origin/build/p1 |
| D:/jarvis-work/build/p2 | d29aaa2 | origin/build/p2 |
| D:/jarvis-work/build/p2-a | 9895ac7 | origin/build/p2 |
| D:/jarvis-work/build/p2-b | ea428dc | origin/build/p2 |
| D:/jarvis-work/build/p3 | 87ede92 | origin/build/p3 |
| D:/jarvis-work/build/p3-a | e710f37 | origin/build/p3 |
| D:/jarvis-work/build/p3-b | 16f9984 | origin/build/p3 |
| D:/jarvis-work/build/p4 | 30e18d6 | origin/build/p4 |
| D:/jarvis-work/build/p4-a | 9c64503 | origin/build/p4 |
| D:/jarvis-work/build/p4-b | 0ad95ef | origin/build/p4 |
| D:/jarvis-work/build/p5 | 40e738f | origin/build/p5 |
| D:/jarvis-work/build/p5-a | 5ef7304 | origin/build/p5 |
| D:/jarvis-work/build/p5-b | f45ace7 | origin/build/p5 |
| D:/jarvis-work/build/p6 | 0467e03 | origin/build/p6 |
| D:/jarvis-work/build/p6-a | f6eefd4 | origin/build/p6 |
| D:/jarvis-work/build/p6-b | 15ce894 | origin/build/p6 |
| D:/jarvis-work/build/p7 | 5bebc60 | origin/build/p7 |
| D:/jarvis-work/build/p7-fix | 96593f3 | origin/build/p7 |
| D:/jarvis-work/build/p7-sim | 97916cf | origin/build/p7 |
| D:/jarvis-work/build/wt-f015 | 828cb75 | origin/bundle/kernel-safety |
| D:/jarvis-work/build/wt-register | e555d80 | origin/bundle/docs |
| D:/jarvis-work/wave4-2026-12-06/wt-ci | 89c125e | origin/bundle/tests-ci |
| D:/jarvis-work/wave4-2026-12-06/wt-claudemd | 80742f0 | origin/bundle/docs |
| D:/jarvis-work/wave4-2026-12-06/wt-fsroot | 7d45620 | origin/bundle/tests-ci |
| D:/jarvis-work/wave4-2026-12-06/wt-register | 3a5530a | origin/bundle/docs |
| D:/jarvis-work/wave4-2026-12-06/wt-trace | 6bf2b4b | origin/fix/interpreter-trace-blind-spots |
| D:/jarvis-work/wave5-2026-12-07/wt-cienv | 3d1842b | origin/bundle/tests-ci |
| D:/jarvis-work/wave5-2026-12-07/wt-f109 | 2130c76 | origin/bundle/path-safety |
| D:/jarvis-work/wave5-2026-12-07/wt-f115-clock | c0a143e | origin/bundle/path-safety |
| D:/jarvis-work/wave5-2026-12-07/wt-f144 | 1f18c10 | origin/bundle/path-safety |
| D:/jarvis-work/wave5-2026-12-07/wt-fix10 | bc31f02 | origin/bundle/recovery-lock |
| D:/jarvis-work/wave5-2026-12-07/wt-fix13 | 262c500 | origin/bundle/platform |
| D:/jarvis-work/wave5-2026-12-07/wt-fix17 | 1d5df91 | origin/bundle/recovery-lock |
| D:/jarvis-work/wave5-2026-12-07/wt-fix9 | 4623515 | origin/bundle/path-safety |
| D:/jarvis-work/wave5-2026-12-07/wt-halt-parent | ccb1f40 | origin/bundle/kernel-safety |
| D:/jarvis-work/wave5-2026-12-07/wt-ndy | 8226e12 | origin/bundle/docs |
| D:/jarvis-work/wave5-2026-12-07/wt-pr50 | b4a6a1e | origin/bundle/killswitch-b6 |
| D:/jarvis-work/wave5-2026-12-07/wt-regcand | 30375f3 | origin/bundle/docs |
| D:/jarvis-work/wave5-2026-12-07/wt-regrec | 407c570 | origin/bundle/docs |
| D:/jarvis-work/wave5-2026-12-07/wt-scan18 | 380a910 | origin/bundle/scanner |
| D:/jarvis-work/wave5-2026-12-07/wt-scanfp | ed744bd | origin/bundle/scanner |
| D:/jarvis-work/wave5-2026-12-07/wt-soak | 40df3db | origin/scratch/ci-soak-fix10 |
| D:/jarvis-work/wave5-2026-12-07/wt-trace55 | 999b809 | origin/bundle/scanner |
| D:/jarvis-work/wt-regclose | 3fdeb4c | origin/bundle/docs |

### Deleted audit tmp items

| Path | Bytes |
|---|---|
| D:\jarvis-work\audit\tmp-final-exp_fail_as_success.py | 167936 |
| D:\jarvis-work\audit\tmp-final-exp_tier_bypass.py | 167936 |
| D:\jarvis-work\audit\tmp-final-kernel | 24873545 |
| D:\jarvis-work\audit\tmp-final-p2 | 256034 |
| D:\jarvis-work\audit\tmp-final-plat | 16380867 |
| D:\jarvis-work\audit\tmp-fix-p1 | 10750781 |
| D:\jarvis-work\audit\tmp-fix-p1b | 35583284 |
| D:\jarvis-work\audit\tmp-fix-p1c | 7188480 |
| D:\jarvis-work\audit\tmp-fix-p2p4 | 13085260 |
| D:\jarvis-work\audit\tmp-fix-p2p4-e2e | 512363 |
| D:\jarvis-work\audit\tmp-fix-p2p4b | 37919738 |
| D:\jarvis-work\audit\tmp-fix-p5 | 304206 |
| D:\jarvis-work\audit\tmp-fix-p5b | 36888359 |
| D:\jarvis-work\audit\tmp-fix-p5c | 2223753 |
| D:\jarvis-work\audit\tmp-int-f2 | 2466428 |
| D:\jarvis-work\audit\tmp-int-f3 | 1204194 |
| D:\jarvis-work\audit\tmp-int-kernel | 24873364 |
| D:\jarvis-work\audit\tmp-int-ol | 32806 |
| D:\jarvis-work\audit\tmp-int-plat | 16138926 |
| D:\jarvis-work\audit\tmp-int-plat2 | 16150029 |
| D:\jarvis-work\audit\tmp-p4cap1-after | 1582 |
| D:\jarvis-work\audit\tmp-p4cap1-before | 1583 |
| D:\jarvis-work\audit\tmp-p6-after | 221819 |
| D:\jarvis-work\audit\tmp-p6-before | 167979 |
| D:\jarvis-work\audit\tmp-probe-AFTER-exp_fail_as_success.py | 167936 |
| D:\jarvis-work\audit\tmp-probe-AFTER-exp_tier_bypass.py | 167936 |
| D:\jarvis-work\audit\tmp-probe-BEFORE-exp_fail_as_success.py | 159744 |
| D:\jarvis-work\audit\tmp-probe-BEFORE-exp_tier_bypass.py | 167936 |
| D:\jarvis-work\audit\tmp-probe2-AFTER | 256034 |
| D:\jarvis-work\audit\tmp-probe2-BEFORE | 235313 |
| D:\jarvis-work\audit\probe_p4cap1-after.json | 3676 |
| D:\jarvis-work\audit\probe_p4cap1-before.json | 3457 |

### Skipped

- D:/jarvis-work/b6: git worktree remove refused: error: failed to delete 'D:/jarvis-work/b6': Directory not empty. After the failure git had already deleted the admin dir (.git/worktrees/b6), so the worktree is no longer registered (not in `git worktree list`), but D:\jarvis-work\b6 remains as an orphan folder (about 4,933 files, 44.7 MB: tracked files plus git-ignored pytest tmp dirs .b6-pytest, .pt-r3, .pt-r4, .pt-r4c). Its HEAD 80c9f5c is on origin/bundle/killswitch-b6 and branch fix/b6-killswitch-cp0708 is kept. Left in place per the no-force rule; removing the orphan folder needs a separate OK.

