# RESULT: B6 R1 integration dry-run (2026-12-11)

Status: DONE. 15/15 cherry-picks applied cleanly. One test fails because of how two WPs interact when stacked (P1 x WP-B). It needs a judgement call, so I left it unfixed.

Worktree: D:\jarvis-work\b6r1\integ-dry, branch b6r1/integration-dry (local only, not pushed, no merges)
Base: m1/review-fixes @ 9a3908ec009b7068f09b4ade1467cd3aad160fd6 ("CLAUDE.md: apply COUNCIL-claudemd-m1fix-r1 line rulings verbatim")
Method: `git cherry-pick -x` one commit at a time. Linear, no merge commits.
Final tip: 294d79cdd7ec425e30575b15844cfa7a9fa00476

## Cherry-picks (all clean, zero conflicts), in applied order

| # | WP | Source | New SHA | Note |
|---|---|---|---|---|
| 1 | A | f2a18966c024b570c1cad49d2e2c3e44b9e9192e | ebb47e95b3acaccc4bfa83518b0e64e385cba5ac | |
| 2 | A | 5b491b0bdf9c2fee3dd6a68f7daf77c55b23d4f6 | 3191d3c4e861ddbedbef92a50f28ede4fb58d130 | |
| 3 | P1 | e88029bb2401739c828667282d9ef3130ed631a9 | 50a4da02745a5d7351ec9c585aa3dfdc0b88f33e | |
| 4 | P1 | 2613c27fc9935631be7521271147c0e6400b8092 | 5b25d8f5c3562835cb99aaf561302850540de380 | |
| 5 | X | 5a5d7d29dd0b01f112205019db30e72e49f83ec3 | d6beee3946cf52fe25b51fb9a4bb14db10be6eef | bootstrap.py auto-merged with P1 |
| 6 | X | 0c860ffae90c3c15c7fe266926586a284a2e4480 | 6e0210ca758c2318dad650f27849b1cc7c7e7066 | bootstrap.py auto-merged |
| 7 | D | e62e78ff62bdfd6ab2f7d728396d1db648e852a5 | 09945814c0d3a9d8445bc11d3171dc90f7f0d9a0 | |
| 8 | D | 15cabe08b009dfc602fb63ca77c4e52503e49b4e | a70b9beb4533b5101da412a6b326a238177a2d77 | |
| 9 | B | 2adb399f724cae62b9fda1b12f5ccd8e3252a1ee | 498506814ef26824b59cf1e16ab0ac9db4e915d3 | |
| 10 | B | a7ffec205cab53870ec6d63cda7d0929c65cdd6e | 67a07f9120d2f3be62b5c1b475286c33870d7086 | |
| 11 | B | 70f07403206a888affa9ecf30b2d57893de51dd7 | cc6fb458570d7ca52a5421421cabbe8d37dadfb4 | |
| 12 | B | dd173092e70b934f54f480315ae2a5a8f717432d | 29cf29dfeb999a0d246358aa921fb1592dacf2c5 | REVIEW-B2 N1/N2/L3 (added per lead) |
| 13 | B | 33f5bf2840c601c95c7afcb04d6b5b2e66605d92 | 41532cc43f11eb02a35aaf31e1e49701389d4143 | F-ALIGN-3 journal lines (added per lead) |
| 14 | D | 0ecc13794b524a50151af4b111564441fdf0ee4c | bac5776d9a19db7549034d6243a4738dcca6d5ae | REVIEW-D2 N-3..N-7 (added per lead; placed at end because the stack was already past D) |
| 15 | D | c9d8d2493695a8e501f634f74cd605d14e8fda14 | 294d79cdd7ec425e30575b15844cfa7a9fa00476 | contract r2.4 / README verify (added per lead) |

WP-D and WP-B touch disjoint files, so putting the last two D commits after B has no effect. In the final recipe they go in contract position, right after 15cabe0.

Enroll script check: the blob at 294d79c (`git show HEAD:01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll`, LF) has sha256 = 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1, which matches the lead's value at c9d8d24. The working-tree copy hashes to 2327370344bf... because this worktree has core.autocrlf=true and no .gitattributes eol rule for deploy/cp0708. That is a checkout effect only. Note: deploy/state and deploy/apparmor have .gitattributes, but deploy/cp0708 does not. Anyone hashing a Windows checkout gets a different value.

## Conflict resolutions
None needed.

## Overlap analysis
- Source bases: A, P1 and X were cut from 45430f1. D and B were cut from f2a1896, which is WP-A commit 1 and comes before WP-A's 5b491b0 fix. That fix changes only tests/test_safety_layout_v2.py.
- 45430f1 is an ancestor of the base 9a3908e: 7 commits, 47 files (jarvis_platform/, root deploy/, CLAUDE.md, HARDWARE_RUNBOOK, platform tests).
- The base delta (45430f1..9a3908e) and the stack share no files. WP-B's deploy/state and deploy/apparmor and WP-D's deploy/cp0708 are under 01-CORE-ENGINE/deploy/. m1/review-fixes changed the root deploy/ (nightshift, sandbox, systemd, wsl). The stack does not touch CLAUDE.md or the runbook.
- Textual overlap inside the stack: only core/bootstrap.py (P1 vs X), and git merged it automatically. I checked the merged result by reading it. P1 adds the `role` keyword, the role table and the unknown-role blocker, plus the report keys `role`, `role_valid` and `resource_requirements`. X adds `_codex_executable`/`CODEX_DISABLED_VALUE`, `executable_security.codex` and the main() print line. The two changes touch different statements and do not interact.

## Test results (Windows, one target at a time, --basetemp on D:)
Environment note: the default pytest temp dir C:\Users\DELL\AppData\Local\Temp\pytest-of-DELL returns Access denied in this session. The first test_bootstrap run gave 166 tmp_path setup errors. With --basetemp D:\jarvis-work\b6r1\btN all of them passed. This is not a code problem.

| Target | Result | Tip tested |
|---|---|---|
| tests/test_bootstrap.py | 231 passed, 3 skipped | cc6fb45 |
| tests/test_preflight_roles.py | **1 FAILED**, 85 passed | 29cf29d |
| tests/test_codex_disabled.py | 50 passed, 1 skipped | 29cf29d |
| tests/test_safety_layout_v2.py | 89 passed, 27 skipped | 29cf29d |
| tests/test_cp0708_enroll.py | 200 passed, 1 skipped (29cf29d); re-run 200 passed, 1 skipped | 294d79c |
| tests/test_state_writer.py | 108 passed, 1 skipped (29cf29d); re-run 112 passed, 1 skipped | 41532cc |
| tests/test_state_protocol.py + test_apparmor_profile_static.py | 46 passed | 41532cc |
| tests/test_deploy_runbook_sync.py | 17 passed | 29cf29d |
| tests/deploy_nightshift | 77 passed, 1 skipped | 29cf29d |
| tests/platform/deploy | 45 passed, 1 skipped | 29cf29d |
| tests/platform/daemon | 173 passed, 5 skipped | 29cf29d |

The later commits (dd17309, 33f5bf2: state_writer only; 0ecc137, c9d8d24: cp0708 only) were re-tested against their own targets. The other targets don't import those files.

## Interaction found (P1 x WP-B): needs a decision, not fixed
Failing test: tests/test_preflight_roles.py::test_t11_sweep_role_literal_and_constant_appear_only_where_expected (from P1's REVIEW-P1 finding-1 fix, 2613c27).
- The test allows the string literal "reconciliation_sweep" only in core/bootstrap.py and core/reconciliation_sweep.py.
- WP-B adds core/state_protocol.py:68 `SWEEP_ROLE = "reconciliation_sweep"`, used at :272 to check the role field of a state-writer SWEEP_PASS request. This is a different concept (a state-writer protocol field, not a preflight role) that happens to use the same string. The literal set found was {'core/bootstrap.py', 'core/reconciliation_sweep.py', 'core/state_protocol.py'}.
- Cause: stacking only. Neither branch fails on its own; state_protocol.py does not exist on P1's branch. It is not a pre-existing failure.
- Options (owner or Council to choose; reviewer sign-off needed because it touches a review-fix guard):
  (a) In P1's test, add core/state_protocol.py to the allowed literal set, with a comment that it is the SWEEP_PASS wire field and not a preflight role. The `PREFLIGHT_ROLE*` constant-name check is unaffected. Small change, but it widens a guard a reviewer asked for.
  (b) In WP-B, import bootstrap's PREFLIGHT_ROLE_RECONCILIATION_SWEEP. This trips the constant-name half of the same test and couples state_protocol to bootstrap. Not recommended.
  (c) Narrow P1's test to literals that reach preflight() or partial/getattr of it. More precise, but a larger change to a reviewed test.
  My recommendation: (a), as a separate small commit placed right after the last WP-B commit, with the rationale in the message.

## Recommended final stacking recipe (when C and E land)
1. Base: the then-current tip of m1/review-fixes. Record its SHA.
2. `git cherry-pick -x`, in this order:
   - A: f2a1896, 5b491b0
   - P1: e88029b, 2613c27
   - X: 5a5d7d2, 0c860ff
   - D: e62e78f, 15cabe0, 0ecc137, c9d8d24
   - B: 2adb399, a7ffec2, 70f0740, dd17309, 33f5bf2 (plus any newer WP-B commits)
   - The P1 x B census fix (option (a)), once approved.
   - Then C and E in contract order. Watch for: core/bootstrap.py (P1 and X already merged there); any new production literal "reconciliation_sweep" or name starting `PREFLIGHT_ROLE` (this trips the P1 census tests); 01-CORE-ENGINE/deploy/ vs the root deploy/.
3. After each WP, run the targeted list plus test_apparmor_profile_static.py. Re-run tests/test_preflight_roles.py after every WP that adds production .py files.
4. On this host, pass --basetemp on D:. Check the enroll hash on the git blob, not on the working-tree file.
