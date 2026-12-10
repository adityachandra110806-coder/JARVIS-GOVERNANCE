# Per-PR test evidence, 2026-12-10

These are real local test runs. Nothing was simulated. Each PR head was checked out into its own detached scratch worktree, `D:\jarvis-work\scratch\prev-<n>`. All of those worktrees have since been removed and pruned. No branch was edited, committed or pushed, and nothing was posted to GitHub.
The raw logs are kept at `D:\jarvis-work\scratch\prev-<n>.log`, with `prev-master.log` as the baseline. They mix UTF-8 and UTF-16 because of PowerShell 5.1 redirection, so strip the NUL characters to read them.

- Platform: Windows 11 Home Single Language 10.0.26300, Python 3.12.10
- Baseline: origin/master `aec1c878fde45c68620283d60f312f44b1f5aeeb`
- Command, run from the repository root of each worktree (the root pytest.ini sets pythonpath and excludes live tests):
  `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\scratch\prev-<n>-tmp`
- Concurrency: at most 2 suites ran at the same time. The pairs were master+#86, #81+#82 and #85+#87. The two short interpreter_trace runs overlapped the master/#86 pair.

## Baseline: master aec1c87

```
FAILED 01-CORE-ENGINE/tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]
FAILED 01-CORE-ENGINE/tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[sub/AUX:]
2 failed, 2023 passed, 16 skipped, 21 deselected, 26 xfailed in 270.78s (0:04:30)
```
Both failures are `[XPASS(strict)] F-122`, the known pair.

`python -m tools.interpreter_trace .` run from 01-CORE-ENGINE: `CRITICAL: 0   HIGH: 10   total: 15`

---

## PR #81 bundle/path-safety

```markdown
### Test evidence (2026-12-10)
- Head: `7bada3ffb3ffaa3f4e319c92a6eba5c3361bb652`
- Scope: 12 files (`gh pr view 81 --json files`); `git diff --stat origin/master...head`: 12 files changed, 3046 insertions(+), 79 deletions(-)
- Platform: Windows 11 (10.0.26300), Python 3.12.10
- Command (repo root, detached worktree): `python -m pytest -q -p no:cacheprovider --basetemp <scratch>`
- Result:
  `2 failed, 2371 passed, 20 skipped, 21 deselected, 26 xfailed in 277.03s (0:04:37)`
- Failed: `test_write_file_wraps_every_os_error[AUX:]`, `test_write_file_wraps_every_os_error[sub/AUX:]` (both `XPASS(strict)` F-122, the same pair that fails on master; #86 fixes it)
- Compared with master aec1c87 (`2 failed, 2023 passed, 16 skipped, 21 deselected, 26 xfailed`): no new failures. The PR adds 348 passing tests and 4 skips.
- Labels: real test runs (not simulated)
```

## PR #82 bundle/recovery-lock

```markdown
### Test evidence (2026-12-10)
- Head: `1d5df913e872faf70f32a22545f73eca7948329c`
- Scope: 6 files (`gh pr view 82 --json files`); `git diff --stat origin/master...head`: 6 files changed, 854 insertions(+), 45 deletions(-)
- Platform: Windows 11 (10.0.26300), Python 3.12.10
- Command (repo root, detached worktree): `python -m pytest -q -p no:cacheprovider --basetemp <scratch>`
- Result:
  `2 failed, 2041 passed, 16 skipped, 21 deselected, 26 xfailed in 280.62s (0:04:40)`
- Failed: `test_write_file_wraps_every_os_error[AUX:]`, `test_write_file_wraps_every_os_error[sub/AUX:]` (both `XPASS(strict)` F-122, the same pair that fails on master; #86 fixes it)
- Compared with master aec1c87: no new failures. The PR adds 18 passing tests.
- CI evidence (not re-run here): scratch PR #88 (master + #82 + #86), run 48483409115: ubuntu 1989 passed / 0 failed, windows 2055 passed / 0 failed. On ubuntu, #86 alone fails `test_processes_get_exactly_one_shared_recovery_admission` ('database is locked'), and #82 fixes that, so **#82 merges before #86**.
- Labels: real test runs (not simulated)
```

## PR #85 bundle/scanner

```markdown
### Test evidence (2026-12-10)
- Head: `6087fc1c20b6cb572b059d1f7a24fb72bef3891c`
- Scope: 9 files (`gh pr view 85 --json files`); `git diff --stat origin/master...head`: 9 files changed, 1010 insertions(+), 86 deletions(-)
- Platform: Windows 11 (10.0.26300), Python 3.12.10
- Command (repo root, detached worktree): `python -m pytest -q -p no:cacheprovider --basetemp <scratch>`
- Result:
  `2 failed, 2112 passed, 16 skipped, 21 deselected, 5 xfailed in 243.75s (0:04:03)`
- Failed: `test_write_file_wraps_every_os_error[AUX:]`, `test_write_file_wraps_every_os_error[sub/AUX:]` (both `XPASS(strict)` F-122, the same pair that fails on master; #86 fixes it)
- Compared with master aec1c87: no new failures. The PR adds 89 passing tests, and the xfail count drops from 26 to 5 (21 fewer).
- Scanner (`python -m tools.interpreter_trace .`, from 01-CORE-ENGINE):
  - master aec1c87: `CRITICAL: 0   HIGH: 10   total: 15`
  - #85 6087fc1:    `CRITICAL: 0   HIGH: 9   total: 14`
- Labels: real test runs (not simulated)
```

## PR #86 bundle/tests-ci

```markdown
### Test evidence (2026-12-10)
- Head: `ed3db74ab702e04ad5e12c921750e22a5347abb7`
- Scope: 9 files (`gh pr view 86 --json files`); `git diff --stat origin/master...head`: 9 files changed, 154 insertions(+), 26 deletions(-)
- Platform: Windows 11 (10.0.26300), Python 3.12.10
- Command (repo root, detached worktree): `python -m pytest -q -p no:cacheprovider --basetemp <scratch>`
- Result:
  `2024 passed, 16 skipped, 22 deselected, 26 xfailed in 268.97s (0:04:28)`
- Failed: none. The known F-122 pair (`test_write_file_wraps_every_os_error[AUX:]` / `[sub/AUX:]`, XPASS strict) that fails on master no longer fails.
- Compared with master aec1c87 (`2 failed, 2023 passed, 16 skipped, 21 deselected, 26 xfailed`): the 2 failures are gone, there is 1 more passing test, and there is 1 more deselected test.
- CI evidence (not re-run here): scratch PR #88 (master + #82 + #86), run 48483409115: ubuntu 1989 passed / 0 failed, windows 2055 passed / 0 failed. On ubuntu, #86 alone fails `test_processes_get_exactly_one_shared_recovery_admission` ('database is locked'), and #82 fixes that, so **#82 merges before #86**.
- Labels: real test runs (not simulated)
```

## PR #87 bundle/kernel-safety

```markdown
### Test evidence (2026-12-10)
- Head: `10de2ceb1ba9474fc52cfe36e569b94829e1da85`
- Scope: 5 files (`gh pr view 87 --json files`); `git diff --stat origin/master...head`: 5 files changed, 1022 insertions(+), 39 deletions(-)
- Platform: Windows 11 (10.0.26300), Python 3.12.10
- Command (repo root, detached worktree): `python -m pytest -q -p no:cacheprovider --basetemp <scratch>`
- Result:
  `2 failed, 2062 passed, 20 skipped, 21 deselected, 26 xfailed in 248.93s (0:04:08)`
- Failed: `test_write_file_wraps_every_os_error[AUX:]`, `test_write_file_wraps_every_os_error[sub/AUX:]` (both `XPASS(strict)` F-122, the same pair that fails on master; #86 fixes it)
- Compared with master aec1c87: no new failures. The PR adds 39 passing tests and 4 skips.
- Labels: real test runs (not simulated)
```
