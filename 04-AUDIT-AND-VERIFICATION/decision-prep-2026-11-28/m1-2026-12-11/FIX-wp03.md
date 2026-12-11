# FIX — WP-03 Repo isolation, Phase 2 (Decision 45)

- Worktree: `D:\jarvis-work\m1\wp03`, branch `m1/repo-isolation`
- Commit: `3034a25` (on top of `f8497de`). Not pushed, not merged.
- Paths below are relative to `01-CORE-ENGINE/`.

## Findings

| # | Finding | Status | What changed |
|---|---|---|---|
| 1 | AC3 does not test the real AUD-1211-005 setup | fixed | New `test_ac3_global_workspace_is_the_user_repo_itself` (JARVIS_WORKSPACE = the user repo) plus a control test: the same plan with no task repo moves `master`. |
| 2 | Any directory accepted as a task repo (registry, deny list, copy cap) | deferred | Left for Phase 4 by instruction. Nothing changed here; any path is still accepted. |
| 3 | Tier-3 `git push` can move the user's branches | fixed | While a task repo is in force, terminal git is limited to `status/log/diff/add/commit` (`isolation.TASK_GIT_VERBS`). `git push` is refused at every tier. `commit` is refused unless HEAD is the task's own `jarvis/night/<id>` branch. With no task active, behaviour is unchanged. |
| 4 | `original_fingerprint` gaps | fixed | Now covers `config`, `config.worktree`, `info/`, and the content of untracked and ignored files. Hooks are read from `git rev-parse --git-path hooks` (core.hooksPath, linked worktree, submodule). Bounded at 20,000 files / 256 MB per set; past that a file is compared by size + mtime and `not_fully_hashed` is True. |
| 5 | Task scope not propagated to threads | fixed for coordination, gap remains elsewhere | `tier3/coordination.py` starts the worker thread in `contextvars.copy_context()`. Any other thread started inside a task still sees the global workspace; this is stated in the module docstring. I did not add a process-wide "refuse when any task is active" rule, because it would also refuse API threads that legitimately use tools outside a task. |
| 6 | No guard against a `.git` gitlink in the task tree | fixed | `isolation.check_task_git` runs before every terminal git call in a task: git must resolve to the task directory and the expected common git dir. Tool paths with a `.git` component inside the task tree are refused in `_common.contained()` and in terminal path arguments. |
| 7 | Missing worktree raised the wrong exception type | fixed | `workspace_root()` raises `ToolError`. |
| 8 | Scope entered before the mission state is checked | partly fixed | No worktree or branch for an unknown or terminal mission. A mission that fails at planning still creates and releases a worktree and leaves an empty branch (planning stays inside the scope, to match the lead's suggested merged `run()`). |
| 9 | `diff.external` / textconv for read verbs | fixed | `--no-ext-diff --no-textconv` added for `diff`/`log`/`show`. |
| 10 | Report reads the wrong attempt of a re-queued task | fixed | `last_result("7")` returns the newest attempt (`7-r2`, ...). Results are keyed on the record's path, so different worktree roots do not mix. |
| 11 | Copy mode copies links pointing outside | fixed | A non-git source tree with a link or junction pointing outside it is refused before anything is copied. |

Not done, as instructed (Phase 4): approved-repo registry, one task key across WP-03/05/06, extra git config hardening (filters, gpg, credential helpers, sshCommand).

## Things the lead should know

- `engine.py` (+3 lines inside the WP-03 hook) and `tier3/coordination.py` (+1 import, thread start) are files I do not own. Both edits are small and marked.
- One existing test changed its expectation: `test_active_task_with_missing_worktree_fails_closed` now expects `ToolError` (NIT 7). `test_planted_hook_in_the_empty_hooks_dir_is_refused` matches "not empty" instead of "hardening", because the terminal message is now "git refused (...)".
- In a task, `cat .git` and any path argument inside a `.git` entry are refused. A commit message that is exactly a `.git` path would also be refused (arguments are not parsed per program).
- The task git check adds two or three short `git rev-parse` calls before each terminal git command in a task.
- All of this is app-level and best-effort, not a boundary. The checks run just before the command; a concurrent change in between is not excluded.

## Tests

From `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\fix-wp03`. Windows only; not run on Linux.

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp03\bt3 `
  tests\platform\workspace\test_repo_isolation_wp03.py
=> 25 passed (14 existing + 11 new)

python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp03\bt2 `
  tests\platform\workspace\test_repo_isolation_wp03.py tests\platform\tools1\test_*.py (all 11 files) `
  tests\platform\brain\test_mission_engine_p2.py tests\platform\brain\test_audit_fixes_p2.py `
  tests\platform\brain\test_real_runner_p2.py tests\platform\test_b6_test_binding_scope.py `
  tests\platform\tier3build\test_coordination_p5.py
=> 339 passed, 6 skipped, 1 deselected, 0 failed
```

The second run was made before a final docstring-only edit to `isolation.py`; the first run is after it.

**Fails-without-the-fix check:** I ran the new test file against an extracted copy of `f8497de` (git archive into the scratch dir, removed afterwards). 10 tests failed there: the nine new tests for findings 3, 4, 5, 6 and NITs 7–11, and the updated missing-worktree test. The AC3 variant and its control pass on `f8497de`, as expected: they prove the builder's original fix, not a Phase 2 change.
