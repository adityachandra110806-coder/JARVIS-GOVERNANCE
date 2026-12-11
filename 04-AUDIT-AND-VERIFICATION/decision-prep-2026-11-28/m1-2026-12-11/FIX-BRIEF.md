# FIX BRIEF — Phase 2 Fable fixers (Decision 45)

You fix the Opus review findings for ONE builder branch, in that branch's existing worktree. All rules in `D:\jarvis-work\m1\BRIEF-M1.md` still apply. Read that brief again, plus `D:\jarvis-work\m1\REVIEW-<wp>.md` (your findings) and `D:\jarvis-work\m1\RESULT-<wp>.md`.

**Rules**
1. **What to fix:** fix the findings named in your prompt (BLOCKING + SHOULD-FIX, and NITs if cheap). Do NOT do the items your prompt says are "left for Phase 4". The lead does those at integration.
2. **Where to work:** commit on your own branch only. No push, merge or rebase.
   - PowerShell only.
   - Commit messages go in a file and are committed with `git commit -F`.
   - Cite Decision 45 (plus 41/43 for test-run policy, 44 for the unit of record) and the review finding IDs.
3. **Tests:** every fix gets a test that fails without the fix. Run targeted tests only, with `--basetemp D:\jarvis-work\m1\pt\fix-<wp>` and TMP/TEMP set to the same dir. Keep `tests/platform/...` paths together on one command line. Never the full suite.
4. **Reading other branches:** you may read them read-only with `git -C C:\Users\DELL\Downloads\jarvis-h0 show <branch>:<path>`, to align with the real API of another WP. Do not merge them.
5. **Safety:** never weaken a gate, fail-closed or "absence is not consent". No waivers in production. Honest labels. No escape crafting.
6. **When done:** write `D:\jarvis-work\m1\FIX-<wp>.md` with the commit SHAs, each finding → fixed / deferred (why), tests run (command + counts). Final message: 8 lines max plus the path.
