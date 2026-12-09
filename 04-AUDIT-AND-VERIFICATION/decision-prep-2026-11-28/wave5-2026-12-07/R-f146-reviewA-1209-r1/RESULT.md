STATUS: FINAL - VERDICT: PASS-WITH-NITS
Reviewer: Independent Reviewer A (fresh Claude agent, no Codex). Date: 2026-12-09. Read-only on the repo.
Under review: `fix/halt-parent-fail-closed` @ `e0ca96b` (base `aec1c87`), worktree `D:\jarvis-work\wave5-2026-12-07\wt-halt-parent` (clean, HEAD = e0ca96be62f9).
Checked against: COUNCIL-halt-parent-fix-scope-1209-r1 (binding). Worker claims: W-f146-impl-1209-r1/RESULT.md.
Decision context: Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed). This review is not a decision.

## 1. Scope (ruling section 3)
- `git diff --name-status aec1c87 e0ca96b`: `M 01-CORE-ENGINE/core/safety.py`, `A 01-CORE-ENGINE/tests/test_halt_parent.py`. No other file. No existing test or fixture edited, so nothing was weakened.
- `safety.py` hunks (`-U0`), compared with the base line ranges the ruling allows:
  - `@@ -21 +21,4` module docstring item 2 (the one allowed docstring paragraph)
  - `@@ -44,0 +48` `import stat`
  - `@@ -130 +134,32` FileNotFoundError branch of `status()` (inside base :127-139)
  - `@@ -202 +237,9`, `@@ -213 +256,22`, `@@ -215,0 +280`, `@@ -219,7 +284` `enforcement_report()` (inside base :200-226)
- Untouched (confirmed by reading the file): `__init__`, `trip()`, the DB read and the latch block in `status()`, the DB stat logic in `enforcement_report()`. No new public method. One new dict key, `halt_dir_exists`, which B3 requires.
- Forbidden files (bootstrap, scope_guard, protected_state_registry, mission_runner, autonomy, audit_log, test_h0, test_bootstrap, runbook, FINDINGS, #49/#50 files): none touched.

## 2. Behaviour (ruling section 4), checked by reading the code
- B1: the code matches the ruling line by line. lstat succeeds -> FAIL_CLOSED with the exact required detail. lstat raises a non-FNF error -> FAIL_CLOSED. lstat raises FNF -> `parent = dirname or os.curdir`. `os.stat(parent)` raises any Exception -> FAIL_CLOSED, detail `halt directory missing or unreadable: <parent>: <exc>`. `not S_ISDIR` -> FAIL_CLOSED `halt directory is not a directory: <parent>`. The halt-file source is cleared only when the parent is an existing directory.
- B2: the first-stat `except OSError` / `except Exception` / `else: HALT_FILE` branches are unchanged. The latch block is unchanged, so every new FAIL_CLOSED result latches (test 14 confirms this).
- B3: `enforced = isabs and halt_dir_exists(S_ISDIR via os.stat; any Exception -> False) and not os.access(W_OK)`. The `or "/"` fallback is gone. All existing keys are kept. The ADVISORY verdicts start with "ADVISORY ONLY" and name the cause.
- B4: the change only adds outcomes that halt. I found no input that halted at aec1c87 and now reads armed.

## 3. Hunt for remaining fail-open paths (probe `probeA.py` run on the fixed code, Windows, Py 3.12)
| Halt path | status() | report os_enforced |
|---|---|---|
| `<tmp>/nope/HALT`, `/etc/jarvis/HALT` on Windows, a trailing separator on a missing dir | halted FAIL_CLOSED | False |
| parent is a regular file (`file/HALT`); deeper (`file/x/HALT`) | halted (S_ISDIR / stat error) | False |
| relative `nodir/HALT` (missing parent) | halted | False |
| embedded NUL | halted (existing `except Exception`) | raises ValueError from `os.access` (pre-existing; see N3) |
| blank `""`, bare `HALT`, drive-relative `D:HALT` | **armed** (parent = cwd) | False |
| `<tmp>/nope/../HALT` on Windows | armed: Windows resolves `..` lexically, so the effective halt path is `<tmp>/HALT`, which an operator's touch would hit. POSIX raises ENOENT -> halted. Not a fail-open. |
- Races: if HALT appears between stat and lstat, lstat succeeds -> FAIL_CLOSED (halted, though the detail wrongly suggests a dangling link). If the parent disappears between lstat and stat(parent) -> FAIL_CLOSED. I found no race window in `status()` that yields armed while the intended halt entry exists.
- Symlinked parents: `os.stat` follows the link, so a dangling parent link -> FNF -> FAIL_CLOSED, and a link to a real dir -> armed (the correct control). I could not exercise these with real symlinks on this host (WinError 1314), so they rest on code reading plus the monkeypatched variants. The Linux run must confirm them (worker section 8 item 2).
- PermissionError and other non-FNF exceptions on the parent: caught by `except Exception` -> FAIL_CLOSED (test 5, and my mutation RA5).

## 4. Tests re-run (scratch copy `D:\jarvis-scratch\f146-revA`, made by robocopy from the worktree; safety.py SHA-256 matches the worktree's)
- `tests/test_halt_parent.py` on the fix: **15 passed, 4 skipped** (the 4 real-symlink tests, WinError 1314). This matches the worker.
- The same file against base `aec1c87` `safety.py` (swapped into a second copy `D:\jarvis-scratch\f146-revA-mut`, then restored; hash re-verified): **14 failed, 1 passed, 4 skipped**. This matches the worker's before-fix evidence, and the only pass is the armed control.

## 5. Mutations (driver `mutA.py` in my scratchpad; it mutates only `D:\jarvis-scratch\f146-revA-mut\core\safety.py` and asserted the path is not the worktree; restored: True)
| Mutation | Result | Killing tests |
|---|---|---|
| M1 lstat-success branch -> pass | KILLED | dangling_halt_symlink_fails_closed_monkeypatched |
| M2 parent check neutered (stat curdir) | KILLED | missing_parent_dir, mistyped_parent, +5 |
| M3 drop S_ISDIR | KILLED | parent_not_a_directory (monkeypatched + real_fs) |
| M6 `or "/"` + drop isabs | KILLED | report_relative_halt_not_enforced |
| M7 drop existence check in report | KILLED | report_missing_parent, report_parent_stat_error, preflight |
| M8 report stat error -> exists | KILLED | same three as M7 |
| M9 `enforced = can_write` | KILLED | report_enforced_only_for_existing_unwritable_dir, report_keeps_existing_keys |
| RA2 (mine) non-FNF lstat error fails open | KILLED | lstat_other_error_fails_closed |
| RA3 (mine) check the grandparent instead of the parent | KILLED | missing_parent_dir, mistyped_parent, +5 |
| RA4 (mine) record the detail but not the FAIL_CLOSED source | KILLED | 9 tests |
| RA5 (mine, ~M5) parent stat catches only FileNotFoundError | KILLED | parent_stat_permission_error |
| RA1 (mine) report uses "stat succeeded" instead of S_ISDIR | **SURVIVED** | none (see N1) |
I personally re-ran the ruling-required M1, M2, M6 and M7, plus M3, M8, M9 and five of my own.

## 6. Full hermetic suite (my copy, `python -m pytest -q -p no:cacheprovider --basetemp=D:\jarvis-scratch\f146-revA-pt`)
- **2 failed, 2038 passed, 20 skipped, 21 deselected, 26 xfailed (241 s)**. The only failures are `test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`, the known F-122 pair. This is identical to the worker's branch counts. Against the worker's base counts (2023 passed / 16 skipped) the difference is +15 passed / +4 skipped, which is exactly the 19 new tests.
- I did not re-run the base suite or the taint scan myself; I accept the worker's figures for those as unverified by me.

## 7. Worker claims vs reality
All claims I checked are accurate: the diff stat, the hunk list, "no existing test edited", the 19 tests (14 binding names + 3 extras), before 14F/1P/4S, after 15P/4S, M1-M3 and M6-M9 killed by the named tests, the full-suite counts, and "Deviations: none". The #49 carryover analysis (section 9) I did not verify; I read no #49 code.

## 8. Nits (non-blocking)
- N1 (test gap): no report test covers a parent that exists but is NOT a directory, so mutation RA1 (dropping S_ISDIR in `enforcement_report()`) survives. The code itself is correct per B3(ii). Suggested addition: `test_report_parent_not_a_directory_not_enforced`, which monkeypatches stat(parent) to a regular-file mode with `os.access` patched to False, and asserts `os_enforced` is False and `halt_dir_exists` is False.
- N2 (residual, ruling-conformant): a blank, bare relative or drive-relative halt path still reads **armed** in `status()`, because `parent = os.curdir` exists. The ruling prescribes `or os.curdir`, and string validation belongs to F-144/F-145 (#68). The report correctly gives not-enforced. Record in the PR body that this fix relies on #68 for that class.
- N3 (pre-existing, not a regression): `enforcement_report()` raises ValueError when the halt path contains a NUL, because `os.access` is unguarded. That is a crash, not a GO; base aec1c87 behaves the same way.
- N4: in the report, a TOCTOU window between `os.stat(parent)` and `os.access(parent)` could report ENFORCED if the directory vanished in between. This affects the self-report only and is negligible; no action needed.
- N5: `_symlink_or_skip` also skips on NotImplementedError. The ruling says "skip only if os.symlink raises OSError". This is harmless on Linux, but the Linux run must show the 4 symlink tests RUN and PASS (still open per worker section 8).
- N6: the dangling-symlink detail also fires when HALT is created between stat and lstat. The result is halted, so this is a cosmetic issue only.

## 9. Still required before leaving draft (not reviewer-A blockers)
- A Linux suite run with the 4 real-symlink tests passing, and M1/M3/M4 re-run on Linux (ruling section 5).
- Independent review B.
