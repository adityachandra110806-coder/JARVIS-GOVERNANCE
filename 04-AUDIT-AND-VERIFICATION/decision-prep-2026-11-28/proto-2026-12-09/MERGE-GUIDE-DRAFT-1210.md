# JARVIS merge guide for Javed (DRAFT, 2026-12-10)

DRAFT. Written by Claude for Aditya to check before it goes to Javed. It replaces `Downloads\JARVIS-MERGE-GUIDE-2026-12-10.md`, which has wrong PR numbers (#79-#86; the real ones are #80-#87, and F-146 is in #87), the wrong first step (#86 first), and wrongly says no merged-result tests were run.

Aditya (owner) decides. Javed does the second-person check and the merge. Every "Decision" line says "Second-person check: pending (Javed)". Nothing here has been merged. Master was not touched.

## 1. Status at a glance

- Master: `aec1c87`. It fails only the known F-122 pair (two strict-xfail tests that now pass). #86 fixes that.
- 8 combined PRs, **all draft**, all against master. GitHub reports each one MERGEABLE on its own (#84: CLEAN).

| PR | Branch | Head (GitHub, read 2026-12-10) | What | Status |
|---|---|---|---|---|
| #82 | bundle/recovery-lock | 1d5df91 | recovery lock F-126/F-141 | Mergeable. Merge FIRST |
| #86 | bundle/tests-ci | ed3db74 | tests + CI workflow, F-122 | Mergeable after #82 |
| #81 | bundle/path-safety | 7bada3f | path safety F-109/F-144/F-145 + F-115 clock | Mergeable |
| #87 | bundle/kernel-safety | 10de2ce | F-146 HALT parent + F-002 Track 2A / F-015 objection durability | Mergeable after #81 |
| #85 | bundle/scanner | 6087fc1 | interpreter_trace scanner | Mergeable |
| #80 | bundle/docs | 6285d57 (fixes NOT pushed yet, see below) | docs, records, register | Mergeable after #86, once its fix is pushed |
| #84 | bundle/platform | 3b2c206 | platform build P0-P7 + deploy files | **DO NOT MERGE** (unverified build) |
| #83 | bundle/killswitch-b6 | b4a6a1e (rebase NOT pushed yet, see below) | B6 kill switch | **DO NOT MERGE YET** (needs P1-P4 VM proofs) |

**Important: three PR branches on GitHub do not yet hold the fixes this guide relies on.** The fixes exist only as local commits (checked with `git branch --contains` on 2026-12-10):
- #80: `a805c41` (FINDINGS.md conflict fix) and `2cbb2ff` (runbook planner line) are on local `bundle/docs` only.
- #83: `324fe5f`, `0bf5eda` (rebase onto #81 and #87) and `074eaab` (review fixes) are on local `fix/b6-rebase-1210` only.
- #84: the Part 4 work (`feat/p4-integrate`, incl. template fix `10a7838` and containment fix `a4763ac`) is local only. Separately, F-102 S1/S2 (`80af546`, `89156a4`) are on local `feat/f102-approval-broker` only.

Owner Decision 17 allows pushing these to the existing PR branches once full tests are green and reviews have passed. **Until they are pushed, the "no conflicts" promise in section 3 does not hold for #80 and #83.** Lead: tick here when pushed: #80 [ ] #83 [ ] #84 [ ].

## 2. Merge order (with the reason for each step)

1. **#82 recovery lock.** Must go before #86. #86 alone fails the ubuntu CI test `test_processes_get_exactly_one_shared_recovery_admission` with `database is locked` (PRAGMA journal_mode=WAL during 4-process first-time setup with no busy handler). #82 adds a bounded setup retry that fixes it. Proof: scratch PR #88 (master + #82 + #86) was green, ubuntu 1989 passed / 0 failed, windows 2055 passed / 0 failed, run 48483409115 (#88 closed, evidence posted on #86). Note: #86's own CI check still shows ubuntu red (run 48379715858) because it runs without #82. Re-run #86's checks after #82 is merged and expect green.
2. **#86 tests and CI.** Master goes green (F-122 pair converted). It also adds the CI workflow, so later PRs get CI runs.
3. **#81 path safety.** Before #87: F-146 relies on #81's absolute-path rule for the HALT file. #81's head includes the F-115 commits (`58f2f60`, `c0a143e`, checked).
4. **#87 kernel safety (F-146 + F-002 Track 2A).** After #81 for the reason above.
5. **#85 scanner.** Self-contained (tools/ + tests + one runbook line). Order relative to the others is not important; this is the order the trial used.
6. **#80 docs, records and register.** Late, so the register changes once. Its fix `a805c41` merges #86 into #80, so #80 must come after #86 (otherwise merging #80 would pull #86 in with it). The runbook line `deterministic` -> `fake` (owner Decision 1) is safe on master alone: the runbook-sync test (`tests/test_deploy_runbook_sync.py`) exists only in #84, not on master (checked with `git ls-tree`). **When #84 is eventually merged it must carry the matching template fix (`10a7838`)**; the trial proved #84 as currently pushed fails 2 runbook-sync tests against the fixed runbook (3218 passed / 2 failed), and passes once the template fix is on top.
7. **#84 platform build. DO NOT MERGE.** Unverified build; simulation results are SIMULATED, not real. The latest containment review (REVIEW-FIX-P4-a4763ac) is FAIL; a second fixer is working under owner Decision 14. When it is merged one day, it must include `10a7838`.
8. **#83 B6 kill switch, last. DO NOT MERGE YET.** Needs the P1-P4 VM systemd proofs. Its rebase branch already contains #81 (`7bada3f`) and #87 (`10de2ce`) merged in (checked: both are ancestors of `fix/b6-rebase-1210`). B6-REBASE-1210.md section 5 records a simulated order (master + #82, #86, #81, #87, #85, local bundle/docs, then the rebase branch at `0bf5eda`) where every merge had exit 0 and #83 merged with **no conflict**. Not proven: (a) that simulation's test result is left as the literal placeholder "SIM_RESULT" in the record; (b) the review-fix commit `074eaab` came after it and was not re-simulated. **Verify with the final trial.**

## 3. Conflicts

Conflicts found earlier and already resolved on the PR side (once pushed, see section 1):
- **#80 with #86, FINDINGS.md (1 hunk).** Resolved by merging #86 into #80: `a805c41`; every row F-129..F-146 appears once.
- **#83 with #81, core/bootstrap.py (2 hunks)** and **#83 with #87, core/safety.py (4 hunks).** Resolved on `fix/b6-rebase-1210`: `324fe5f` (#81) and `0bf5eda` (#87), then review fixes `074eaab`. Two independent reviews: PASS-WITH-FIXES, no lost protection (REVIEW-B6-REBASE-1210-A/-B). 50 of #81's tests and all of test_halt_parent.py had to be ported to B6's enrollment fixture; every edited assertion is listed in B6-REBASE-1210.md section 4.

If Javed follows the order above, after the pushes, he should see **no conflicts**. Do not hand-resolve code files in the GitHub web editor.

Trials so far (Windows, scratch branches, not master):
- Steps master+#82 -> +#86 -> +#81 -> ... -> +#85: green at every step (after #85: 2522 passed, 0 failed).
- 7 of 8 (#82, #86, #81, #87, #85, #80 with fixes, #84 + feat/p4-integrate): **3337 passed, 41 skipped, 0 failed** at `7da6341`. Caveat: this used `feat/p4-integrate` at `43c261f`, i.e. before the containment fix `a4763ac`; #83 was not included.

**FINAL TRIAL RESULT: <to be filled by lead>** (8-PR trial on `scratch/merge-trial2-1210`; at the time of writing only #82 was merged in it, `e6800cc`).

## 4. Per PR

Evidence for every PR: **see PR comment** (an evidence runner was producing per-PR comments while this was written; not checked by this draft). Every decision below: Second-person check pending (Javed).

### #82 recovery lock (F-126, F-141)
- What: close every guard-store SQLite connection; reservation store setup and claim survive lock contention; typed release/active errors; refuse own claim row.
- Check: behaviour under contention; error types match what callers expect; the bounded setup retry is bounded.
- Evidence: see PR comment; scratch PR #88 run 48483409115.
- Decisions: Aditya 2026-12-03 (F-126), 2026-12-08 (F-141 + follow-up).

### #86 tests and CI
- What: F-122 regression tests, F-138 (pytest 9.2 fake fstat), F-139 (ipv6 zone), cross-drive containment test, CI workflow (ubuntu-24.04 + windows, Python 3.12), CI precondition fixes.
- Check: no test weakened, only converted or skipped for a named reason; CI stays informational.
- Evidence: see PR comment; #88 green; own check red until #82 is merged (section 2).
- Decisions: F-122 (Council ruling + Aditya 2026-12-03/04), F-138/F-139 APPROVE 2026-12-04, CI APPROVE 2026-12-07 (informational only).

### #81 path safety (F-109, F-144, F-145, F-115)
- What: refuse blank or relative JARVIS_AUDIT_DB, DATA, SAFETY_DB, AUTONOMY_DB, HALT_FILE at bootstrap, before any resource; preflight blocker; F-115 boot deadline clock. Protected file core/bootstrap.py.
- Check: whitespace and drive letters; the derived default is also checked; nothing opened before refusal; two Windows skips are by design.
- Evidence: see PR comment.
- Decisions: Aditya 2026-12-07 (F-109), 2026-12-08 (absolute path / F-144), 2026-12-08 and 12-09 (F-115). F-145 registration pending Aditya.

### #87 kernel safety (F-146 + F-002 Track 2A / F-015)
- What: missing/mistyped HALT parent or dangling HALT symlink now halts and reports not-enforced; durable pending objection payload with replay (F-015 / F-111). Protected files core/safety.py, core/objection.py.
- Check: every doubtful case halts; no `or "/"`; `halt_dir_exists` key; objection replay cannot double-record.
- Evidence: see PR comment.
- Decisions: Aditya 2026-12-09 (register F-146 High and fix). Note owner **Decision 13**: in the merged B6 tree, a symlinked HALT or anchor halts FAIL_CLOSED, superseding two F-146 control expectations (this only matters once #83 lands; #87 alone keeps its own behaviour).

### #85 scanner
- What: interpreter_trace coverage, BOM handling, non-zero exit on incomplete scans, blind spots closed, fewer false positives, runbook Stage 7 line.
- Check: no false-positive reduction can hide a true positive.
- Evidence: see PR comment.
- Decisions: Aditya 2026-12-06, 2026-12-08; earlier by Council as delegated.

### #80 docs, records, register
- What: register updates, runbook notes, records, CLAUDE.md fixes, F-144-F-146 registration; plus `a805c41` (conflict fix) and `2cbb2ff` (runbook planner `deterministic` -> `fake`).
- Check: wording only, no code; the pytest pin needs F-138 (#86) first; the runbook planner line matches owner Decision 1.
- Evidence: see PR comment.
- Decisions: Decision 1 (runbook line); others as cited in the PR body.

### #84 platform build (DO NOT MERGE)
- What: platform P0-P7, deploy files; locally also Part 4 (containment, memory/world, voice/phone, computer control, deprecations) and the audit fixes.
- Check: nothing to merge. If reviewed: the containment audit hook is defence-in-depth, NOT a security boundary (Decision 14); voice.turn refused from plan steps (Decision 15); objection log ON with visible OFF (Decision 6).
- Evidence: see PR comment. Last containment review: FAIL (2 HIGH, 3 MEDIUM confirmed), fix in progress.
- Decisions: 1-10, 14, 15, 17.

### #83 B6 kill switch (DO NOT MERGE YET)
- What: KillSwitch rewrite (fail-closed admission, independent trip sinks, process-wide latch); now rebased onto #81 and #87.
- Check: security review; the rebase resolution (B6-REBASE-1210.md); the stricter symlink rule; the runbook symlink note (Stage 1).
- Known gaps: (1) Linux run of test_halt_parent / test_bootstrap / test_bootstrap_state_paths still open (the 4 real-symlink tests skip on Windows; Windows runs the emulated pin, review B F4 Medium). A Linux run was started (label b6fix-f102s2-1210); result not recorded when this was written. (2) The runbook does not describe B6 enrollment (review B F5, pre-existing in #83); following the runbook on #83 never reaches go (fail-closed). Decision 18: a draft is being written and reviewed; owner OK still needed before merge.
- Evidence: see PR comment. Rebase branch full hermetic suite (Windows): 2550 passed + only the F-122 pair (fixed by #86).
- Decisions: Aditya 2026-12-06 (approve for review, keep draft until proofs), 13, 17, 18.

## 5. Javed-only list

1. **#83 P1-P4 VM systemd proofs.** Nothing merges #83 until they exist.
2. **F-103 and F-096.** Blocked on Javed (verify final corrections against the real entry paths; questions in COUNCIL-f096-f103-design-disposition-1204-r1/RESULT.md).
3. **Every second-person check**, including on all owner Decisions 1-18 in OWNER-DECISIONS-2026-12-10.md.
4. **Whether to make CI a required check** (CI was approved 2026-12-07 as informational only).

## 6. First 30 minutes

1. Confirm the section 1 push ticks for #80 and #83 are done and the FINAL TRIAL RESULT is filled. If not, ask Aditya before merging #80.
2. Read #82, merge it. Re-run #86's CI; expect both jobs green.
3. Read #86, merge it. Master turns green.
4. Read #81 (protected bootstrap.py), merge it. Then #87 (protected safety.py, objection.py).
5. If time remains: #85, then #80.
6. Do not touch #84 or #83. Start on the #83 P1-P4 proofs when ready.

Record your second-person check in each PR's Decision section as you go.

## 7. What this guide did not verify

- I did not run any tests or trials myself. All counts are copied from PROGRESS-LOG-2026-12-10.md, B6-REBASE-1210.md and the review files.
- The final 8-PR trial had not finished; the #83 "merges cleanly" claim rests on a conflict-free simulation at `0bf5eda` whose test result was never filled in.
- I did not read the PR comments or PR bodies; evidence placeholders are unchecked.
- I did not verify which decision numbers each PR body actually cites.
- I did verify (git, 2026-12-10): PR heads; that the #80/#83/#84 fixes are local only; that #83's rebase branch contains #81 and #87 heads; that #81 contains F-115; that the runbook-sync test is only in #84; #86's current CI state.
- Who runs P1-P4 is inconsistent in the records: the old guide says Aditya runs them by hand (issue #51); the 12-06 records say Javed runs them from the reviewed checklist posted on #49. This draft follows the brief (Javed). Aditya to confirm.
