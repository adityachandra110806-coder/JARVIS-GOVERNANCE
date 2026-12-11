# REVIEW — WP-03 Repo isolation (branch `m1/repo-isolation`, commit `f8497de`)

Reviewer: independent Opus reviewer (read-only). Base: `integrate/m1-base-1210`.
Worktree: `D:\jarvis-work\m1\wp03`. All paths are relative to `01-CORE-ENGINE/`.

## Verdict: PASS-WITH-FIXES

The core is sound and the RESULT file is honest. AC3 runs through the real production chain
(`build_daemon()` -> `MissionEngine.run` -> `MissionRunner` gates -> CheckedDispatcher/ToolDispatcher
-> `terminal_exec` -> real git). It asserts the original HEAD, refs, index, tracked files, status
and hooks are unchanged, and that the commit exists only on `jarvis/night/t1`. Every git call goes
through the hardened args/env: `terminal.py` and `isolation._git`, and I found no other git call
sites in `jarvis_platform/`. The workspace hook confines every tool that uses
`_common.workspace_root()`. No gate is weakened, I found no bypass flag, and no TEST-ONLY waiver is
reachable from production. The labels are honest: "app-level, best-effort, NOT a boundary", and
"linked worktree writes objects/ref/admin data into the original .git" appears in the module
docstring, the commit message and the RESULT file.

Nothing here is BLOCKING for merging into the integration branch. Findings 2 and 3 should be fixed
before WP-02's daemon path is activated with real repositories.

## Findings

1. **SHOULD-FIX — AC3 does not test the exact AUD-1211-005 setup.**
   `tests/platform/workspace/test_repo_isolation_wp03.py:111-147`.
   - What happens on the old code: `JARVIS_WORKSPACE` is an empty non-repo dir and the pytest
     basetemp `D:\jarvis-work\m1\pt\...` is not inside a git repo (I checked). So `git add -A` fails
     with "not a git repository", the mission ends FAILED, and the test fails at line 120.
   - So it does fail on the old behaviour, but for an incidental reason. It never shows the real
     harm, which is the user's `master` moving.
   - Fix: add a variant with `JARVIS_WORKSPACE` = the user repo, the M12-AC3b scenario. On the old
     code `master` moves (the fingerprint differs); on the new code it does not. This is the direct
     proof that the task root overrides the global workspace.

2. **SHOULD-FIX (before daemon activation) — any directory is accepted as a task repo; no
   approved-repo registry and no deny list.**
   `isolation.py:192-227`; WP-02 `intake.validate_repo` only checks that the directory exists.
   - The roadmap bullet "approved-repo registry" is not built. The RESULT file discloses this.
   - Absence of a registry means everything is allowed, which runs against "absence is not
     consent".
   - Concrete risks:
     - `repo` = `JARVIS_APP` / `JARVIS_HOME` gives a JARVIS-edits-itself channel. It lands on a
       branch only, but the branch lives in its own repo.
     - `repo` = a drive root or a home dir (non-git) makes `shutil.copytree(repo, path,
       symlinks=True)` (line 215) copy the whole tree, with no size or file cap.
   - Fix now:
     - Refuse a repo that equals, contains or is inside `JARVIS_APP`, `JARVIS_HOME` or
       `JARVIS_DATA`.
     - Refuse filesystem roots and the user's home.
     - Cap copy mode (for example 50k files / 500 MB) and fail closed above the cap.
   - Leave the allowlist registry to WP-12, but make the "no registry configured" case explicit.

3. **SHOULD-FIX — tier-3 `git push` from a linked worktree can update the user's own branches.**
   `terminal.py:44` and `_check_path_args` at `terminal.py:73-83`.
   - The worktree shares refs with the original repo. A push whose destination is the local
     repository (`.` resolves inside the root and passes the path check) with a refspec to `master`
     moves the user's branch. A push to a remote does the same remotely.
   - It is tier 3 and needs human approval, but the approver sees only "git push", not "write the
     user's branch". The same applies to any future allowlisted ref-writing git verb.
   - Fix: while `active_workspace()` is set, refuse `git push`; Night Shift has no reason to push.
     At minimum, refuse any refspec whose destination is not `refs/heads/jarvis/night/<id>`.
   - Add a regression test.

4. **SHOULD-FIX — `original_fingerprint` misses parts of "the original repo".**
   `isolation.py:287-324`.
   - (a) `.git/config` and `.git/info/` (`exclude`, `attributes`) are not hashed. They are shared
     with the worktree and change the user's behaviour.
   - (b) The hooks are read from `<absolute-git-dir>/hooks` (lines 318-320). That is the wrong
     place when the user sets `core.hooksPath`, and when the original is itself a linked worktree
     or a submodule (`.git` is a file and hooks live in the common dir). Use
     `git rev-parse --path-format=absolute --git-path hooks`.
   - (c) `status` runs without `--ignored`, so a new ignored file (for example `build/`) written
     into the original tree goes undetected. AC3 says "worktree files byte-identical".
   - Fix: hash `config`, `info/*` and the hooks via `--git-path hooks`, plus a full walk or
     `--ignored=matching`. Extend `test_fingerprint_detects_every_kind_of_change` to cover each one.

5. **SHOULD-FIX — the task scope is not propagated to new threads, and the fallback is silent.**
   `isolation.py:328`, `tier3/coordination.py:178`.
   - `threading.Thread` in Python 3.12 starts with an empty context. A tool reached from a
     coordination worker thread inside a task mission would get `workspace_root()` = the global
     `JARVIS_WORKSPACE`. That is not the original repo, but it is not fail-closed either.
   - (The builder's risk 6 says this "does not occur today" for MissionRunner. Coordination does
     start threads that run agent work.)
   - Fix: run the thread target via `contextvars.copy_context().run(...)` in coordination.py. Also
     add a test that a tool call in a copied context inside the scope still sees the worktree.

6. **SHOULD-FIX (defence in depth) — no explicit guard against redirecting git through a `.git`
   entry inside the task tree.**
   - `capture_diff` re-checks `--git-common-dir` (lines 238-244), which is good. Terminal git calls
     do not.
   - A `.git` gitlink file in the worktree root or a subdirectory, with the terminal `cwd` set to
     that subdirectory, would point git at another gitdir.
   - Today only an incidental rule blocks the tool path: `tier3/build/spec.py:9` `PATH_RE` requires
     a `.py|.md|.txt|.json` suffix. Tier-3 pytest code is not blocked; it is labelled best-effort.
   - Fix:
     - In task mode, refuse workspace/file paths with a `.git` component in `contained()`/`confine()`.
     - Before each terminal git call, check that `git rev-parse --git-common-dir` from `cwd` equals
       the original's common dir, and that `--show-toplevel` equals `ws.path`.

7. **NIT — a missing worktree is reported as the wrong exception type.**
   `_common.py:47-50`. `workspace_root()` raises `IsolationError` (a RuntimeError) when the worktree
   is gone. Callers and the dispatcher expect `ToolError`. The step may be classified as an ordinary
   FAILED step and re-planned, instead of a final refusal.
   - Fix: catch it in the hook and re-raise it as `ToolError("task workspace gone: refused")`.

8. **NIT — the scope is entered before the mission state is checked.**
   `engine.py:258-260`. Every `run()` with a repo context creates a worktree and a branch, including
   for an unknown or already terminal mission and for missions that fail at planning. The result is
   empty `jarvis/night/<id>` branches and `-rN` suffixes.
   - Fix: enter `task_scope` only when the record exists and is CREATED or PLANNED (or after
     planning).

9. **NIT — git config gaps for read verbs.**
   - Terminal `git diff` and `git log -p` still honour `diff.external` and textconv from repo
     config. The gap is honestly listed; the fix is cheap.
   - Fix: append `--no-ext-diff --no-textconv` for `diff`/`log`/`show`. Filters, `gpg.program`,
     `core.sshCommand` and credential helpers stay a WP-04 gap, already labelled as such.

10. **NIT — the report can read the wrong attempt for a re-queued task.**
    `isolation.py:377-387, 404`. The results are keyed on the effective task id (`7-r2`), but the
    daemon and report know only `7`. `last_result("7")` returns the first attempt.
    - Fix: record `ws.task_id` (the effective id) on the mission or queue row, or make `last_result`
      return the newest attempt.

11. **NIT — copy mode copies symlinks as links (`symlinks=True`).**
    The tools resolve real paths so writes through them are refused, and `git add` stores the link.
    But `capture_diff` and `release` operate on a tree that holds links pointing outside.
    - Fix: refuse a source tree that contains links pointing outside it, or copy with
      `symlinks=False` behind a size cap.

## Contract check (BRIEF-M1)

| Contract item | Status |
|---|---|
| `TaskWorkspace(task_id, path, branch, base_commit, original_repo)` frozen | OK, exact |
| `prepare_task_worktree(repo_path, task_id, root)`, branch `jarvis/night/<task_id>` | OK. Root/repo overlap is checked before anything is created. Copy mode for non-git dirs |
| `capture_diff(ws) -> {"stat","patch_path","head"}` | OK, adds `branch` and `base_commit`. Uses a temporary index, `--no-ext-diff --no-textconv` |
| `release(ws)` | OK. Idempotent, keeps the branch, writes the patch first in copy mode |
| `hardened_git_args()` | OK: hooksPath = empty dir (planted hook -> refused), `core.fsmonitor=`, `core.pager=cat`, `core.editor=true`, `protocol.file.allow=user` |
| `original_fingerprint(repo_path)` HEAD / index / tracked files / hooks | OK, plus status and refs; `GIT_OPTIONAL_LOCKS=0`. Gaps in finding 4 |
| `_common.run_cmd` workspace-resolution hook | Placed in `workspace_root()` rather than `run_cmd`. That is the better spot: it covers file/app/doc/terminal/containment roots. One marked block |

## Test runs (all from `01-CORE-ENGINE/`, TMP/TEMP = `D:\jarvis-work\m1\pt\rev-wp03`)

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp03\bt `
  tests\platform\workspace\test_repo_isolation_wp03.py tests\platform\tools1\test_audit_fixes_p4.py
=> 38 passed, 0 skipped (the hook-control test ran and passed, so "marker absent" is meaningful)

python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp03\bt2 `
  tests\platform\brain\test_mission_engine_p2.py tests\platform\brain\test_audit_fixes_p2.py `
  tests\platform\test_b6_test_binding_scope.py
=> 39 passed
```

- The existing test change (`test_audit_fixes_p4.py:67-70`) only allows the two new fixed-value git
  variables in the scrubbed env, and the secret assertion is kept. Justified.
- AC3 relies on the TEST-ONLY `b6_binding` fixture. It is test-scoped and labelled as such.
- Windows only. Not run on Linux.

## Integration notes for the lead

- **engine.py vs WP-06:** a textual conflict. Both branches rename the old body to `_run(self, mid,
  context)` and rewrite `run()`. Suggested merged `run()`, with isolation outermost so the diff is
  still captured and the worktree released when the budget stops a mission:
  ```python
  def run(self, mid, context=None):
      from jarvis_platform.workspace.isolation import IsolationError, task_scope
      try:
          with task_scope(context, mid):
              if self.budget is None:
                  return self._run(mid, context)
              return self.budget.run(self, mid, context, self._run)
      except IsolationError as exc:
          rec = self.store.get(mid)
          if rec is None or rec.state in TERMINAL:
              raise
          return self._finish(mid, MissionState.FAILED, f"repo isolation failed: {exc}"[:500])
  ```
- **WP-06 and WP-05:** WP-06's `_budget_check` calls and WP-05's `_procs.set_current_task(mid)`
  sit inside `_run`'s loop. They do not collide with WP-03.
- **Three different "current task" mechanisms:**
  - WP-03: a `ContextVar` keyed on `context["task"]["id"]`, effective id possibly `-rN`.
  - WP-05: `set_current_task(mid)`, keyed on the mission id.
  - WP-06: a thread-local `tid`.
  - Pick one key (suggestion: the queue task id plus the mission id) and one mechanism (a ContextVar,
    copied into worker threads). Otherwise kill, budget and report will disagree on which task a
    child belongs to.
- **WP-02 wiring:** WP-02's `daemon._run_item` passes `{"task": {"id": str(item.id), "repo": ...,
  "budget": ...}}`, which matches `task_repo_of` / `_task_id_of`. After merge, isolation is live in
  the daemon path. A task with a budget but no repo gives `repo=None`, and isolation is then a no-op.
  Fix finding 2 before that path is used on real repositories.
- **WP-04:** route git through the container later. `hardened_git_args()` / `hardened_git_env()`
  are reusable, and the ceiling should then be the in-container worktree path.
- **WP-09:** `is_sandboxed_test_run` requires "workdir is the task worktree". Use
  `isolation.active_workspace().path` for that check, not `workspace_root()`, because the latter
  falls back to the global workspace when no task is active.
- **WP-08:** `isolation.last_result(task_id)` exists. Mind finding 10 (effective id).
