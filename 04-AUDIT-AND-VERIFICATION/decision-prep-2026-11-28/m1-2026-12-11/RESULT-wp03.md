# RESULT — WP-03 Repo isolation (AUD-1211-005, AUD-1211-029; vision L2, NS4, AC3, PH1.2)

Status: **DONE** (one item from the roadmap text not built: approved-repo registry; see "Not done").

- Worktree: `D:\jarvis-work\m1\wp03`
- Branch: `m1/repo-isolation`
- Commit: `f8497de` (one commit; cites Decision 39 and both AUD IDs). Not pushed.

## Files changed (relative to `01-CORE-ENGINE/`)

| File | Change |
|---|---|
| `jarvis_platform/workspace/__init__.py` | new (package marker) |
| `jarvis_platform/workspace/isolation.py` | new, 450 lines: the contract API plus the task scope |
| `jarvis_platform/tools/_common.py` | `workspace_root()`: one call to `isolation.active_task_root()` (+8 lines, marked "WP-03 hook") |
| `jarvis_platform/tools/terminal.py` | every `git` invocation goes through `_harden_git()` (+19 lines) |
| `jarvis_platform/mission/engine.py` | **hot file, not on my ownership list**: `run()` now wraps the old body (renamed `_run()`, body unchanged) in `task_scope(context, mid)` (+15 lines, marked "WP-03 hook") |
| `tests/platform/workspace/test_repo_isolation_wp03.py` | new, 14 tests |
| `tests/platform/tools1/test_audit_fixes_p4.py` | the scrubbed-env test now allows the two new fixed git variables |

## What was built

1. **Contract API** (`isolation.py`), exactly as in the brief:
   - `prepare_task_worktree(repo, task_id, root)`: `git worktree add <root>/<task_id> -b jarvis/night/<task_id> <base>` with hardened args. A non-git directory is copied to `<root>/<task_id>` and gets its own throw-away repository with a baseline commit on the same branch name.
   - `capture_diff(ws)`: returns `stat`, `patch_path`, `head` (plus `branch`, `base_commit`). The patch covers commits, uncommitted edits and new files against the base; `.jarvis_runs` is excluded. It is written to `<root>/_patches/<task_id>.patch`. A temporary index is used, so the task's own index is not touched.
   - `release(ws)`: removes the worktree and keeps the branch. In copy mode it writes the patch first, because no repository is left to hold a branch.
   - `original_fingerprint(repo)`: HEAD commit and symbolic ref, index file hash, every tracked file's hash, the status listing (catches new untracked files), the hooks directory, and all refs outside `jarvis/night/`. It runs with `GIT_OPTIONAL_LOCKS=0` so it does not refresh the index.
   - `hardened_git_args()`: `-c core.hooksPath=<JARVIS_DATA>/git_empty_hooks -c core.fsmonitor= -c core.pager=cat -c core.editor=true -c protocol.file.allow=user`. `hardened_git_env(worktree)` adds `GIT_CONFIG_NOSYSTEM=1`, `GIT_TERMINAL_PROMPT=0` and `GIT_CEILING_DIRECTORIES=<parent of worktree>`.
2. **Terminal tools**: all git commands at tiers 1–3 get those args and env. The ceiling is the parent of the workspace root.
3. **Workspace hook**: `task_scope(context, mission_id)` creates the worktree under `<JARVIS_DATA>/task_worktrees/`, sets a `ContextVar`, and on exit captures the diff, writes `<root>/_patches/<id>.json` and releases. `_common.workspace_root()` returns the task worktree while the scope is active; with no `context["task"]["repo"]` nothing changes.
4. **Additions beyond the brief** (small, each tested):
   - `core.editor=true`, so `git commit` without `-m` cannot start a repo-configured editor.
   - A re-queued task id gets `-r2`, `-r3`, … so an earlier attempt's branch is never reused.
   - `isolation.last_result(task_id)` for the report (WP-08).

## Fail-closed behaviour

- A task repo that is missing, not a string, or overlapping the worktree root fails the mission with `repo isolation failed: …`; no step runs and nothing falls back to the global workspace.
- An active task whose worktree has disappeared makes `workspace_root()` raise.
- If the empty hooks directory is not empty, every git command is refused.
- If the diff cannot be captured at the end, the worktree is kept and the error is recorded.

## Tests run

Command (from `01-CORE-ENGINE/`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\wp03`):

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp03\bt
  tests\platform\workspace\test_repo_isolation_wp03.py
  tests\platform\tools1\test_*.py            (all 11 files)
  tests\platform\brain\test_mission_engine_p2.py
  tests\platform\brain\test_audit_fixes_p2.py
  tests\platform\brain\test_real_runner_p2.py
  tests\platform\test_b6_test_binding_scope.py
```

Result: **321 passed, 6 skipped, 1 deselected, 0 failed** (95 s). The new file alone: 14 passed. The skips and the deselect are pre-existing ones in the other files. The full suite was not run (brief rule 4).

## Acceptance test (AC3): PASS

`test_ac3_task_commit_leaves_original_repo_untouched` runs `app_scaffold` → `terminal_exec git add -A` → `terminal_exec git commit` at ACT_AND_REPORT through `build_daemon()` (real Runtime, MissionRunner, CheckedDispatcher/ToolDispatcher, real git) with `context={"task": {"id": "t1", "repo": …}}`. It asserts:

- `original_fingerprint` before == after; `master` and HEAD unchanged; the working tree lists only `.git` and `orig.txt`.
- The new commit's parent is the old master, and `git branch -a --contains` lists only `jarvis/night/t1`.
- The hook marker file is absent (five hooks installed: pre-commit, prepare-commit-msg, commit-msg, post-commit, post-checkout).
- The global workspace is empty, the patch file exists, and the worktree is released.

A control test (`test_control_fixture_hooks_fire_without_hardening`) passed on this host: the same hooks do fire on an unhardened commit, so the "marker absent" assertion is meaningful.

The Runtime uses the TEST-ONLY emulated B6 binding (`b6_binding` fixture). This is a Windows test result, not production evidence; it was not run on Linux.

## Found and fixed during the build

`prepare_task_worktree` created the worktree root before checking that it lies outside the repo, which left an empty `wt` folder inside the user's repo on a refused call. The check now runs first; `test_prepare_refusals` covers it.

## Not done, and why

- **Approved-repo registry** (roadmap WP-03 bullet, "first slice of the policy file"): not in the build list I was given; any path in `context["task"]["repo"]` is accepted. WP-12 or WP-02 needs to add it.
- **"Original repo opened read-only"**: not enforced by the OS. Nothing in this code writes to the user's working tree, index, HEAD or hooks, but that is by design of the code, not by permissions.
- **Daemon wiring of the context**: `daemon._run_item` still calls `engine.run(mid)` without a context. WP-02 must pass `{"task": {"id": …, "repo": …}}`; until then isolation is not active in the daemon path.
- Linux run: not done (only WP-00a may use the clone runner).

## Risks and notes for the lead

1. **`engine.py` edit**: I am not listed as an owner of that file. The change is `run()` → thin wrapper + `_run()` with the old body untouched, so it should merge cleanly with the WP-05/06/07 hooks inside the body. Without it, nothing connects `context` to the tools.
2. **Not a boundary**: confinement is the tools' own path checks (app-level, best-effort). A tier-3 process that runs workspace code can still reach the original repo until WP-04's container exists.
3. **Shared `.git`**: a linked worktree writes objects, the `jarvis/night/<id>` ref and `worktrees/<id>` admin data into the original repo's `.git` directory. `capture_diff` also adds unreferenced objects there. The user's HEAD, branches, index, files and hooks are untouched (that is what the fingerprint checks).
4. **Git hardening gaps**: clean/smudge filters, `diff.external`/textconv in terminal `git diff`/`git log`, `gpg.program`, credential helpers and `core.sshCommand` are not switched off. Global (`~/.gitconfig`) config is still read, since commits need an identity.
5. **Commit identity**: commits in the worktree use the repo's or the user's git identity. If neither is set, `git commit` fails (step FAILED).
6. **Threads**: the active task is a `ContextVar`. A tool call made from a different thread than `engine.run` would see the global workspace, not the task worktree. The current MissionRunner dispatches synchronously, so this does not occur today.
7. **Planning runs inside the scope**: the worktree is created before planning, so a mission that fails at planning still creates and releases a worktree and leaves an empty `jarvis/night/<id>` branch.
8. **Branch build-up**: branches are kept by design; nothing prunes old `jarvis/night/*` branches or `_patches` files.
9. **Without `JARVIS_DATA`** (single-tool unit tests only) the empty hooks directory is a private per-process temp folder; a task scope refuses to start without `JARVIS_DATA`.
