# JARVIS merge guide for Javed, 2026-12-10

Written for the new layout: the 47 open PRs were combined on 2026-12-10 into 8 draft PRs (#79 to #86). Every original commit is kept; the original PRs are closed as "superseded by" and their branches stay on GitHub. Nothing here has been merged. Every PR is still DRAFT. Aditya (owner) decides; you do the second-person check and the merge. All "Decision" lines in the PR bodies say "Second-person check: pending (Javed)".

Master is aec1c87. It is red on the known F-122 pair (two tests that are strict-xfail and now pass). Each PR merges cleanly onto master on its own.

## 1. Merge order (and why)

1. #86 tests and CI. It turns the F-122 xfails into regression tests, so master goes green. It also fixes test environment problems (pytest 9.2, ipv6 zone, cross-drive root) and adds the CI workflow. It touches only tests, the workflow and FINDINGS.md.
2. #81 path safety (F-109, F-144, F-145). #79 relies on its absolute-path rule for the HALT file, so it goes before #79.
3. #79 F-146 (HALT parent and dangling symlink fail closed). Two files.
4. #82 recovery lock (F-126, F-141). Self-contained (guards code and its tests).
5. #85 scanner (interpreter_trace). Self-contained (tools/ plus tests and one runbook line).
6. #80 docs, records, register. Merge it late so the register is updated once; it conflicts with #86 on FINDINGS.md (see below).
7. #83 B6 kill switch. DRAFT, DO NOT MERGE YET. Needs the VM proofs P1 to P4 (systemd) first. It is last among the mergeable ones because it conflicts with #79 and #81.
8. #84 platform build. DRAFT, UNVERIFIED BUILD, DO NOT MERGE. 219 files, no conflicts with anything, so it can wait indefinitely.

Steps 1 to 6 can be done in this order without code conflicts, except the one FINDINGS.md conflict at step 6.

## 2. Conflicts found (all 28 pairs checked with `git merge-tree --write-tree`)

Only three pairs conflict. All other 25 pairs merge cleanly.

| Pair | File | Size | How to resolve |
|---|---|---|---|
| #79 with #83 | 01-CORE-ENGINE/core/safety.py | 4 hunks | Both rewrite KillSwitch. #83 is the larger rewrite, so keep #83's structure and carry over from #79: the `halt_dir_exists` key, the advisory cause phrases, the `stat` import, no reintroduced `or "/"`, and port tests/test_halt_parent.py. #79's body says exactly this. Do it on the #83 side after #79 has merged. |
| #81 with #83 | 01-CORE-ENGINE/core/bootstrap.py | 2 hunks | #81 adds the F-109/F-144 absolute-path checks and an AuditConfigurationError block; #83 changes the same region of bootstrap. Keep both: all of #81's blocks, then #83's startup-binding changes. tests/test_bootstrap.py auto-merges. Run test_bootstrap, test_h0 and test_halt_parent afterwards. |
| #80 with #86 | 02-DOCUMENTATION/04-reports-and-reviews/FINDINGS.md | 1 hunk | Both edit the register rows (the F-129 row region). Keep both edits: take the status text from #80 (it is the register update), then re-apply #86's F-138 to F-140 rows. Documentation only. |

Because the two conflicts with #83 are both on KillSwitch/bootstrap, the cleanest plan is: merge #79 and #81 first, then have #83 rebased onto master and its conflicts resolved there (Aditya or a Claude worker prepares that, and you review the result). Do not hand-resolve in the GitHub web editor for the two code files.

## 3. Per PR

### #86 tests and CI (7 PRs)
- What: F-122 regression tests (Windows and POSIX), F-138 pytest 9.2 fake os.fstat fix, F-139 ipv6 zone test, path_containment cross-drive test, hermetic CI workflow (Ubuntu 24.04 and Windows, Python 3.12), two CI precondition fixes.
- Check: that no test was weakened, only converted or skipped for a named reason; the new skips (CI preconditions) are stated; the CI workflow stays informational (not a required check).
- Evidence: Gate B Linux VM (Ubuntu 24.04.5): master fails the POSIX test as XPASS(strict); with the combined copy the full suite showed 0 failures (1,988 passed). Windows: only the F-122 pair fails on master.
- Decisions: F-122 (Council ruling, Aditya 2026-12-03 and 2026-12-04), F-138/F-139 APPROVE (2026-12-04), CI APPROVE (2026-12-07, informational only; making it required is a separate decision for you).
- Status: ready for review.

### #81 path safety (F-109, F-144, F-145; F-115 is being added)
- What: refuse blank or relative JARVIS_AUDIT_DB, JARVIS_DATA, SAFETY_DB, AUTONOMY_DB and HALT_FILE at bootstrap, plus a preflight blocker. Protected file (core/bootstrap.py).
- Check: whitespace and drive-letter handling, that the default derived from JARVIS_DATA is also checked, and that nothing opens or creates a resource before refusing.
- Evidence: Council scope and two independent reviews per item (see followups folder, F-109 r7 design); Windows full suite only the F-122 pair; for F-115 (when added): Linux host runs 18/19 (1 harness bug) and 10/10 after a real reboot; suspend/resume (d) not run, named gap. Two test_bootstrap cases skip on Windows by design.
- Heads-up: the PR head audited today was 1f18c10 (F-144 tip); the F-115 commits 58f2f60 and c0a143e were not yet in the head. Check that the head includes F-115 before you review.
- Decisions: Aditya 2026-12-07 (F-109), 2026-12-08 (absolute path, F-144/HALT path), 2026-12-08 and 12-09 (F-115 implement; skip two Windows cases). Registering F-145 in the register is pending Aditya.

### #79 F-146 HALT parent fail closed
- What: a missing or mistyped HALT parent directory, or a dangling HALT symlink, now reads as halted and reports not-enforced instead of armed. Protected file (core/safety.py) plus tests/test_halt_parent.py.
- Check: every doubtful case halts; no `or "/"` fallback; the new `halt_dir_exists` key.
- Evidence: two reviews PASS-WITH-NITS (14/14 mutations killed); Linux disposable clone: 132 passed, real symlink tests ran.
- Decision: Aditya 2026-12-09, register F-146 High and fix it. Needs #81 first (relative HALT paths rejected there).

### #82 recovery lock (F-126, F-141)
- What: close every guard-store SQLite connection; the reservation store survives lock contention; typed release/active errors; refuse own claim row. Files under infrastructure/guards and persistent guards, not a protected path.
- Check: claim, query and release behaviour under contention; that error types are what the callers expect.
- Evidence: Council scope COUNCIL-scope-four-fixes-1208-r1 (fix 10); reviews and a CI soak run are in the followups folder (wave5-2026-12-07).
- Decisions: Aditya 2026-12-03 (F-126) and 2026-12-08 (F-141 and follow-up).

### #85 scanner (6 PRs)
- What: interpreter_trace fixes: coverage and stale-copy pruning (F-127), BOM sources and non-zero exit on incomplete scans (F-110), 21 pinned blind spots closed, fewer false positives, taint through read-back files. Plus the runbook Stage 7 line.
- Check: that the false-positive reductions cannot hide a true positive. The scan audit run today: CRITICAL 0 on every head; this head reports 9 HIGH versus 10 on master (one self-created temp-file delete no longer reported; the true subprocess HIGH next to it is kept).
- Evidence: Council rulings (batch H/I/J), two independent reviews on #59, hermetic suite green apart from F-122.
- Decisions: Aditya 2026-12-06, 2026-12-08; earlier ones by Council as delegated.

### #80 docs, records and register (15 PRs)
- What: findings register updates, runbook notes (F-021, F-032, F-080, pytest pin), F-086 and F-033 records, NOT_DONE_YET reconciliation, CLAUDE.md fixes, F-144 to F-146 registration.
- Check: wording only; the runbook pytest==9.2.0 pin needs an owner decision (merge after F-138, which is in #86); no code. Also resolve the FINDINGS.md conflict with #86.
- Evidence: Council rulings cited in the body; no tests apply.
- Decisions: each carried in the PR body (Aditya and Council as delegated).

### #83 B6 kill switch (DRAFT, DO NOT MERGE YET)
- What: KillSwitch rewrite: fail-closed admission, independent trip sinks, a process-wide latch, plus follow-up harness fixes. Protected files; 37 files.
- Check: your security review is the gate. It must also carry over #79's changes (see conflicts).
- Evidence: two independent reviews passed; Windows and Linux suites pass. Missing: the disposable-VM systemd proofs (P1 to P4, M1, H3/L3). Aditya runs them by hand from the reviewed checklist (issue #51). Do not merge until they exist.
- Decision: Aditya 2026-12-06: approve for your review, keep draft until the proofs exist.

### #84 platform build P0-P7 + deploy files (DRAFT, UNVERIFIED BUILD, DO NOT MERGE)
- What: the whole JARVIS platform build (records, specs, F-102 broker, bus and registry, brain, daemon, tools, product apps, simulation harness) and the deployment unit files. 219 files.
- Check: nothing should be merged yet. If you review: it is a build made first, verified later; the simulation harness results are SIMULATED, not real. The scanner reports 4 new HIGH sites in it, all judged false positives or low risk (details in the scanner audit RESULT.md), but app_builder.py and daemon state.py deserve a human look.
- Evidence: simulation 41/41 SIMULATED, not real-world proof.
- Decision: Aditya 2026-12-09: build all phases first, verify later. You may prefer docs-only for the deploy-file part; that is your call.
- No code conflicts with any other PR, so it can wait.

## 4. First 30 minutes

1. Open #86 and read its checks and the Linux evidence. If you agree, merge it. Master turns green.
2. Open #81, check that its head includes the F-115 commits, read the bootstrap diff, and merge if you are satisfied. Then #79.
3. If time remains, merge #82 and #85 (self-contained).
4. Leave #80 until the rest are in (one small FINDINGS.md conflict with #86; keep both sides).
5. Do not merge #83 or #84. Tell Aditya that #83 needs the VM proofs and then a rebase onto the new master.

Every merge needs your second-person check recorded in the PR Decision section.

## 5. What this guide did not do
Conflicts were found by `git merge-tree` and trial merges of the pairs; I did not run test suites on the merged results. Evidence is as named in the PR bodies; I did not re-run it.
