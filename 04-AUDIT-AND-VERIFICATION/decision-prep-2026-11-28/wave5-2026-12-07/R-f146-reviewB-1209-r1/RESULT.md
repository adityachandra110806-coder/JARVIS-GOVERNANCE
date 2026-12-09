STATUS: FINAL - VERDICT: PASS-WITH-NITS
Reviewer: Independent Reviewer B (fresh Claude agent, no Codex). Date: 2026-12-09. Read-only on the worktree.
Under review: `fix/halt-parent-fail-closed` @ `ccb1f40` (fix `e0ca96b` + N1 test `ccb1f40`), base master `aec1c87`, worktree `D:\jarvis-work\wave5-2026-12-07\wt-halt-parent` (clean).
Checked against: COUNCIL-halt-parent-fix-scope-1209-r1 (binding). Decision context: Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed). This review is not a decision.
I formed the view below before I read review A. Section 6 compares the two.

## 1. Scope (ruling section 3), hunk by hunk (`git diff aec1c87 ccb1f40`)
- Files: `M 01-CORE-ENGINE/core/safety.py` (+70/-11), `A 01-CORE-ENGINE/tests/test_halt_parent.py` (+342). No other file. No existing test or fixture edited. No forbidden file touched.
- `safety.py` hunks:
  - `@@ -18,7 +18,10` module docstring item 2 (FAIL-CLOSED). This is the one allowed docstring paragraph. OK.
  - `@@ -42,6 +45,7` `import stat`. OK.
  - `@@ -127,7 +131,38` inside the `except FileNotFoundError:` branch of `status()` only. The first-stat `except OSError`, `except Exception` and `else: HALT_FILE` branches, the DB read and the latch block are unchanged. OK.
  - `@@ -199,7 +234,15` and `@@ -210,19 +253,35` inside `enforcement_report()` only. The DB stat block (base `:204-212`) is unchanged. OK.
- Not touched: `__init__`, `trip()`, `assert_running`/`permits_new_work`, the public API. The one new dict key, `halt_dir_exists`, is required by B3.

## 2. Behaviour (ruling section 4), checked by reading the code
- B1: after stat(halt) raises FNF, the code calls lstat(halt).
  - lstat succeeds -> FAIL_CLOSED with the exact detail text.
  - lstat raises any other Exception -> FAIL_CLOSED.
  - lstat raises FNF -> it stats `dirname or os.curdir`. Any Exception there -> FAIL_CLOSED with `halt directory missing or unreadable: <parent>: <exc>`. If `not S_ISDIR` -> FAIL_CLOSED with `halt directory is not a directory: <parent>`.
  - The halt-file source is cleared only when the parent is an existing directory and the entry is absent. Matches the ruling.
- B2: unchanged. Every new FAIL_CLOSED feeds `sources`, so the existing latch block latches it (test 14 confirms this).
- B3: `enforced = isabs and halt_dir_exists and not can_write`.
  - `halt_dir_exists` comes from `S_ISDIR(os.stat(parent))`; any Exception makes it False.
  - The `or "/"` fallback is gone.
  - Every existing key is kept with its old meaning.
  - The three ADVISORY verdicts start "ADVISORY ONLY" and name the cause.
- B4: the change only adds halting or not-enforced outcomes. I found no input that halted at aec1c87 and now reads armed, and no input that read not-enforced and now reads ENFORCED.

## 3. Hunt for remaining fail-open paths (by reasoning, not a probe)
- Missing parent, or a missing grandparent or deeper ancestor: stat(parent) raises -> halted.
- Parent is a regular file: POSIX raises NotADirectoryError on the first stat (existing OSError branch -> halted). On Windows, S_ISDIR -> halted.
- Dangling HALT symlink: lstat succeeds -> halted. A dangling parent symlink: stat(parent) follows it and raises FNF -> halted. A symlinked parent pointing at a real dir -> armed (the correct control).
- A trailing separator (`.../HALT/`) on a missing entry: the parent is `.../HALT` -> stat raises -> halted.
- Races: if HALT appears between stat and lstat -> halted, though the detail misleadingly says "dangling". If the parent vanishes between lstat and stat(parent) -> halted. I see no window where the intended entry exists and the result is armed.
- Residual, ruling-conformant: a blank, bare-relative or drive-relative halt path still reads ARMED in `status()`, because the parent is cwd and cwd exists. The report says not enforced (isabs). String validation belongs to #68 (F-144/F-145).
- Out of scope per the ruling (section 6): a writable grandparent can rename the halt directory (F-006 class).
- No new fail-open found.

## 4. Re-runs (scratch copy `D:\jarvis-scratch\f146-revB`, robocopy of `01-CORE-ENGINE` at ccb1f40; safety.py SHA-256 `56143865...3033A` matches the worktree's both before and after mutation)
LOW-MEMORY LIMIT: a VM is running on this host, so I ran only the three named files, not the full suite. Linux full-suite evidence is collected separately.
- `python -m pytest -q -p no:cacheprovider --basetemp=D:\jarvis-scratch\f146-revB-pt tests/test_halt_parent.py tests/test_h0.py tests/test_bootstrap.py` -> **127 passed, 5 skipped** (Windows, Python 3.12.10).
- `tests/test_halt_parent.py` alone -> **16 passed, 4 skipped**. The 4 skips are the real-symlink tests (WinError 1314: no symlink privilege on this host).

## 5. Mutations (driver `mutate_f146.py` in my session scratchpad; it mutates only the scratch copy and restored the file, verified True plus a hash match)
| Mutation | Result | Killing tests |
|---|---|---|
| M1 lstat-success branch -> no problem | KILLED | dangling_halt_symlink_fails_closed_monkeypatched |
| M2 parent check removed | KILLED | missing_parent_dir, mistyped_parent, parent_stat_permission_error, parent_not_a_directory (+real_fs), preflight, missing_parent_latches |
| M3 drop S_ISDIR in status | KILLED | parent_not_a_directory (monkeypatched + real_fs) |
| M4 parent stat OSError -> absent | KILLED | missing_parent_dir, mistyped_parent, parent_stat_permission_error, preflight, latches |
| M5 parent stat catches only FNF | KILLED | parent_stat_permission_error |
| M6 `or "/"` + isabs dropped | KILLED | report_relative_halt_not_enforced |
| M7 drop existence check in report | KILLED | report_missing_parent, report_parent_stat_error, report_parent_not_a_directory, preflight |
| M8 report stat error -> exists | KILLED | report_missing_parent, report_parent_stat_error, preflight |
| M9 `enforced = can_write` | KILLED | report_enforced_only_for_existing_unwritable_dir, report_keeps_existing_keys |
| B1 (mine) lstat `except OSError` treated as absent | KILLED | lstat_other_error_fails_closed |
| B2 (mine) report checks `os.access(halt_file)` instead of the parent | KILLED | report_keeps_existing_keys |
| B3 (mine) problem recorded but FAIL_CLOSED not appended | KILLED | 9 tests |
| B4 (mine) parent stat falls back to cwd when the parent is missing | KILLED | 6 tests |
| RA1 (review A's survivor) report uses "stat ok" instead of S_ISDIR | KILLED (by ccb1f40) | report_parent_not_a_directory_not_enforced |
All 9 named mutations (including the required M1, M2, M6 and M7), plus 4 of my own and RA1: 14/14 killed. On Windows, M1/M3/M4 were killed by the monkeypatched variants. The real-symlink kills still need Linux.

## 6. Agreement with review A (read after sections 1-5)
- My scope, behaviour and mutation findings agree with A's.
- N1 (report not-a-dir gap): agree. It is now closed by ccb1f40, and I confirmed RA1 is killed.
- N2 (blank/relative/drive-relative halt path reads armed): agree. This is the same residual I found independently. Ruling-conformant; the PR body should state that this fix relies on #68 for that class.
- N3 (NUL in the path makes `enforcement_report()` raise ValueError): agree. Pre-existing, a crash and not a GO, out of scope.
- N4 (report TOCTOU between stat and access): agree; negligible.
- N5 (the skip also catches NotImplementedError): agree; harmless, but the Linux run must show the 4 symlink tests RUN and PASS.
- N6 (misleading "dangling" detail in the stat/lstat race): agree; cosmetic.

## 7. My additional nits (non-blocking)
- B-N1: `test_halt_parent.py` has one blank line, not two, before `test_report_enforced_only_for_existing_unwritable_dir` (PEP 8 E302; cosmetic).
- B-N2: when stat(parent) raises PermissionError, the report sets `halt_dir_exists` False, and the verdict says "does not exist or is not a directory", although the directory may exist. This is fail-safe and allowed by the ruling (B3: any stat error -> not enforced), but the key really means "established as an existing directory". Consider saying so in the PR body or a later docstring.

## 8. Blockers
None from this review. Before leaving draft (per ruling section 5), these remain outside this review:
- a Linux full hermetic suite with the 4 real-symlink tests running and passing, and M1/M3/M4 re-run there;
- the Windows full suite on ccb1f40 (review A ran it on e0ca96b; ccb1f40 adds one test only);
- the `interpreter_trace` comparison.
