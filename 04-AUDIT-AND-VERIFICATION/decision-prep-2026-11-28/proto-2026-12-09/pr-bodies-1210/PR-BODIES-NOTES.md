# PR-BODIES-NOTES: uncertainties and record disagreements (PR #80-#87 body drafts, 2026-12-10)

Drafted by a Claude agent from these sources: `gh pr view` for #80-#87; OWNER-DECISIONS-2026-12-10.md (decisions 1-18); JARVIS-OPEN-DECISIONS-2026-11-27.md; B6-REBASE-1210.md; REVIEW-B6-REBASE-1210-A/-B.md; REVIEW-B6-FIX-074eaab.md; FIX-P4-REVIEW-1210.md; REVIEW-FIX-P4-a4763ac.md; REVIEW-P4-1210.md; REVIEW-FIXES-1210.md; FIX-REVIEW-1210.md; FIXES-SUMMARY.md; PROGRESS-LOG-2026-12-10.md; PROTO-TRACKER.md; JARVIS-SESSION-RECORD-2026-12-10.md; JARVIS-MERGE-GUIDE-2026-12-10.md; WAVE4/WAVE5-TRACKER.md; and local `git log` of the worktrees (read-only).

Nothing on GitHub was edited. Nothing was pushed or committed.

## PRs whose Decision section contains "Decision: pending (Aditya)"
- **#80:** #48's register change (credit Gate B on F-092; F-017 partially closed) has a Council ruling only.
- **#83:**
  - (a) approving the B6 runbook enrollment steps for merge (Decision 18 says "Owner OK still needed before merge");
  - (b) the `074eaab` wording change in the protected file `core/bootstrap.py`, which Decisions 13 and 17 do not name.
- **#84:** `10a7838` edits HARDWARE_RUNBOOK.md and `jarvis.env.template` inside #84, against Decision 1's literal text.
- **#85:** #31 (F-127), #32 (runbook Stage 7 line) and #33 (F-110) have Council rulings only.

No pending item: #81, #82, #86, #87. All of their decisions are recorded, but see items 9, 11 and 12 below.

## Disagreements and uncertainties

1. **The merge guide is stale.** JARVIS-MERGE-GUIDE-2026-12-10.md:
   - treats #79 (F-146) as a separate PR and says "#79 to #86";
   - orders #86 first.

   Now #79 is inside #87, and #82 must go before #86 (CI run 48483409115). The bodies follow the lead's current plan, not the guide.

2. **#80 now contains #86.** `a805c41` merges bundle/tests-ci (#86) into bundle/docs. So:
   - #86 must merge before #80 (and #82 before #86);
   - until then, #80's diff shows 15 files instead of 7.

   The lead's plan text does not state "#86 before #80". I added it to PR-80 and PR-86.

3. **"#80 together with #84" may no longer be required.**
   - `10a7838` on feat/p4-integrate puts the identical runbook line plus the template into #84, so #84 is self-consistent.
   - The runbook-sync test exists only in #84 (from #63), so #80 alone breaks no test on master.
   - `2cbb2ff`'s message says the two PRs "merge cleanly in either order".
   - Taken literally, "together" blocks #80 for as long as #84 is DO NOT MERGE.

   I kept the plan wording and stated the facts. The lead decides.

4. **Decision 1 against `10a7838`.** Decision 1 says "the template and runbook are NOT edited in the platform PR"; the runbook fix goes to #80. `10a7838` edits both in #84. I marked this pending (Aditya) in PR-84.

5. **#83 proof requirement: records differ.**
   - #49 decision (2026-12-06): systemd proofs to be run by hand later (P1 and P3) with the owner watching.
   - 2026-12-08: B6 checklist r3 ran automatically on a disposable clone, 89/89 PASS. Aditya accepted it conditionally on 2026-12-08 and unconditionally on 2026-12-09 (after the trace triage).
   - The lead's brief and memory: "#83 needs Javed's P1-P4 VM proofs".

   It is unclear whether the 89/89 run satisfies any part of P1-P4. Also, that run was on #49 code from before the rebase. PR-83 states all three facts.

6. **B6-REBASE-1210.md section 5** still has the literal placeholder `SIM_RESULT` in its table, although the text below it says every merge succeeded with no conflict.

7. **Unknown hashes and review names, left as placeholders:**
   - the #83 runbook enrollment commit, its drafter record and its review;
   - the #84 Decision 14/15 fix commit and its review (containment fixer #2);
   - the result of the Linux clone run `b6fix-f102s2-1210` for `074eaab`.

8. **REVIEW-B6-FIX-074eaab nits F-1 and F-2** (an untested `kill_switch.db_path` parameter; "permanently" in the runbook) were "sent to the runbook drafter" (PROGRESS-LOG). Whether they are fixed is unknown. PR-83 asks the lead to confirm.

9. **Council rulings against owner decisions.**
   - A3 (2026-11-27) says AI and Council rulings are not decisions.
   - G-3 (2026-11-28) makes the Council rule, delegated by Aditya; he may overrule.
   - The task rule says to record only Aditya's own decisions.

   So I marked Council-only items as pending (#48; #31, #32, #33). Where Aditya authorized the work round on 2026-12-03 (#36, #37, #39-#44), I counted that as his decision. Strictly, that authorizes the work, not the content. The lead may want those listed as pending too.

10. **#85 exit contract.** COUNCIL-f110-exit-contract-1204-r1 option (c) supersedes #33's batchH exit contract (0/1/2/3) and corrected #32's precedence text. I did not verify that the #85 head implements option (c). Check `tools/interpreter_trace.py` and the Stage 7 runbook line.

11. **#87's scope against the consolidation record.** The 2026-12-10 consolidation record lists slot 7 as "F-146 (#79, kept separate)". #87's current body says the combination was an "owner decision 2026-12-10, to keep the review queue small"; I found no record with that wording. F-002 Track 2A was added later (PROTO-TRACKER line 60). I cited the owner's 2026-12-09 "fewer, bigger, self-contained PRs" decision as the closest record. Aditya may want to confirm.

12. **#81's scope.** The consolidation record says "path safety (F-109/F-144/F-145)". F-115 was added later, under its own owner decisions of 2026-12-08 and 2026-12-09.

13. **Phone LAN decision.** Aditya said "Whatever you think is best", and the choice recorded under A3/A3a is Claude's recommendation (JARVIS_API_BIND_LAN off unless TLS). PR-84 records it as delegated, not as "Decided by: Aditya". The rule "never substitute a recommendation" may mean the lead should mark it pending instead.

14. **Scope count.** Decision 3 says 29 scopes. Claude's correction says 31 after the P1 fix, and 32 with `desktop.control`. #84's pushed comment says 31. PR-84 uses 32 and names the correction.

15. **#84's pushed comment will be stale.** The 2026-12-10 comment says "the runbook, env template and CLAUDE.md are unchanged". After `10a7838`, the runbook and the template change by one line each.

16. **CLAUDE.md against #84.** #80 (from #40/#54) keeps CLAUDE.md's statement that `JARVIS_PLANNER_PROVIDER` is not read anywhere. #84's platform code reads it. Once #84 merges, CLAUDE.md is stale.

17. **Approvals that do not carry over.** The consolidation decision asks the combined PRs to note GitHub approvals that do not carry over. `gh pr view` shows no GitHub reviews on the superseded PRs (checked #31-#79; for example, #45 and #55 have empty `reviews`). The "approved" references in memory (#45-#47, #55) are owner Decision approvals, which the bodies carry. So I added no such line.

18. **#57 adds a skip.** No owner decision is required (not a finding, not a protected file), but its original body suggested Aditya may want one. Not marked pending.

19. **WAVE5-TRACKER candidate.** `test_processes_get_exactly_one_shared_recovery_admission` "can produce ZERO winners under CI contention". #82 fixes the setup `database is locked` failure. I did not confirm that the zero-winner candidate is fully closed.

20. **The test evidence sections** carry the required placeholder line "Evidence: see PR-EVIDENCE-1210.md comment". They also carry short "already on record" lines copied from the named records, with platform labels (Windows, Linux, GitHub CI, SIMULATED). The lead may trim them if PR-EVIDENCE-1210 repeats them. None was re-run.

21. **#84's file list** from `gh pr view` was cut off at 100 files; the merge guide says 219. Part 4 adds 60 changed files (`git diff --stat origin/bundle/platform a4763ac`). Exact final counts are not stated in the body.

22. **Decision 17 allows pushes to #80, #83 and #84 only.** Editing the PR bodies of #81, #82, #85, #86 and #87 is not a push, but it is a GitHub change that no recorded decision names explicitly.

23. **PROGRESS-LOG timestamps** around 03:24-03:45 were later corrected; that entry says the real time was 03:19-03:29. I took the counts as written and used no times in the bodies.

24. **The "Part 4" commit list** in PR-84 comes from `git log` of `D:\jarvis-work\p4\integrate` (HEAD `a4763ac`). If the Decision 14 fixer adds more commits, the list must be extended.
