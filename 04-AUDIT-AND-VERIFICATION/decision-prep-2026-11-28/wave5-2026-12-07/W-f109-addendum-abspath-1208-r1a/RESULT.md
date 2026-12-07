# F-109 r7 addendum A1: JARVIS_AUDIT_DB must be absolute (r1a)

Author: worker (Claude). Final copy: r1 plus exactly edits E1-E4 required by `wave5-2026-12-07/COUNCIL-f109-addendum-review-1208-r1` (ACCEPT WITH REQUIRED EDITS). That ruling also places the default-path check within scope, and the PR Decision section must state that behaviour change in plain words. Authority: owner Aditya APPROVE 2026-12-08 ("JARVIS_AUDIT_DB must be an absolute path"; outer whitespace refused); Council fix-9 ruling `wave5-2026-12-07/COUNCIL-scope-four-fixes-1208-r1`. Amends `wave3-2026-12-04/W-f109-g0-1204-r7` (R-f109-g0-1204-r7) as implemented by PR #60 (`origin/fix/f109-blank-audit-path` @ 2130c76). Paths relative to `01-CORE-ENGINE/`. Nothing here was run except a Python 3.12.10 `ntpath`/`posixpath` truth table.

## PASS criteria for the reviewer

1. The rule (section 1) is exact per OS, decides device/`\\?\` prefixes, and provably covers `:memory:`, `file:`, relative, U+200B, BOM, `C:rel`, `\rooted`.
2. Leading/trailing whitespace is refused; interior spaces accepted; accepted values pass verbatim.
3. Codes and messages are fixed strings; exit codes stay r7's (bootstrap 1, route/sweep 2, released worker 9).
4. Refusal stays inside `_resolve_audit_db`, before both executable bindings and every resource constructor.
5. Superseded r7 text is quoted; flipped #60 tests are named; the new test table includes every rv109b probe case.
6. Compatibility and out-of-scope residuals are stated, with no widening to other variables or files.

## 1. Rule (applies to the effective value, including the absent-key default)

In `_resolve_audit_db`, in this order:

| Step | Condition | Code |
|---|---|---|
| a | `not raw.strip()` (unchanged) | `AUDIT_DB_BLANK` |
| b | `s = raw.strip().casefold()`; `s == ":memory:"` or `s.startswith("file:")` | `AUDIT_DB_MEMORY_OR_URI` |
| c | `raw != raw.strip()` (Python `str.isspace` set, same classifier as step a) | `AUDIT_DB_NOT_ABSOLUTE` |
| d | not `_is_absolute(raw)` | `AUDIT_DB_NOT_ABSOLUTE` |
| e | otherwise `return raw` (verbatim, no normalization) | none |

`_is_absolute(raw, pathmod=os.path)` (E4): the path flavour is injectable. Production calls `_is_absolute(raw)`, so the platform's own `os.path` is used. The Windows branch runs only when `pathmod is ntpath`, and every other module takes the POSIX branch. Tests call `_is_absolute(v, ntpath)` and `_is_absolute(v, posixpath)` directly, so both flavours run on any OS. POSIX branch: `pathmod.isabs(raw)` (leading `/`). Windows branch: `ntpath.isabs(raw)` **and** `drive = ntpath.splitdrive(raw)[0]` is either a letter drive (`^[A-Za-z]:$`) or a UNC share whose separator-normalized form `\\server\share` has two nonempty parts; **and** `raw.replace("/", "\\")` does not start with `\\?\` or `\\.\`.

Decision on `\\?\` / `\\.\`: refuse both. `\\.\` addresses devices (`\\.\NUL`, `\\.\PhysicalDrive0`), not files. `\\?\` skips Win32 normalization, so the spelling can differ from the file that ScopeGuard compares. No caller uses either, and the target OS is Ubuntu. Failing closed costs nothing.

Coverage: steps b and d cover the same values, so b only gives a clearer diagnostic. Measured: `:memory:`, `file:/abs`, `FILE:x`, `rel.db`, `./a.db`, `\u200b`, `\ufeff/abs` and `" /abs"` give `isabs` False on both OSes. On Windows, `C:rel.db` is `isabs` False, `\rooted.db` has an empty drive, `\\server` has no share, and `\\?\C:\x`, `\\.\NUL` and `\\?\UNC\...` hit the prefix ban. `"/abs "` is `isabs` True, so step c is required for trailing whitespace. Python 3.12 `ntpath.isabs("\\x")` is True, which is why the drive test exists.

Absent key: the data-derived default goes through the same check. If `JARVIS_DATA` is relative, the audit path is refused. On Windows the built-in `/srv/jarvis/...` default (rooted but drive-relative) is refused. This only checks the path AuditLog will open. It does not validate `JARVIS_DATA` itself.

## 2. Codes, messages, callers

- `AUDIT_DB_BLANK` / `JARVIS_AUDIT_DB must be nonblank` (unchanged)
- `AUDIT_DB_MEMORY_OR_URI` / `JARVIS_AUDIT_DB must be a filesystem path, not ':memory:' or a 'file:' URI`
- `AUDIT_DB_NOT_ABSOLUTE` / `JARVIS_AUDIT_DB must be an absolute path with no leading or trailing whitespace`

All three raise #60's `AuditConfigurationError(code, message)`. The existing catches are generic over `exc.code`/`exc.message`: bootstrap `STARTUP BLOCKED [<code>]: <message>` exit 1 with no HALT claim; `f108_supervision.supervise` and `reconciliation_sweep.main` print the r7 JSON shapes with the new code, exit 2; a released worker still maps the exception to uncertainty, giving route exit 9. So `f108_supervision.py`/`reconciliation_sweep.py` need no edit unless a test proves otherwise. No change to `audit_log.py`, `security/*`, route_entrypoint, worker or runbook.

## 3. r7 text superseded

- "Relative-path policy, aliases, special files and other configuration validation remain outside this scope." -> relative paths, `:memory:` and `file:` are now in scope. Aliases and other special files stay out (section 6).
- "Assert exact `AuditLog` and protected inventory arguments, including a nonblank spelling with outer whitespace." -> outer whitespace is now refused (`AUDIT_DB_NOT_ABSOLUTE`). Verbatim assertion is kept for absolute spellings, including interior spaces.
- Still in force: "Use whitespace classification solely for rejection. Forward accepted spellings verbatim ...", and every other r7 oracle.

## 4. Tests

Flips: `test_f109_accepted_audit_db_reaches_auditlog_and_inventory_verbatim[outer_whitespace]` moves to the refused table. Replace it with an `interior_space` spelling (`<tmp>/dir with space/a.db`). Unchanged: every `BLANK_VALUES` test, `test_f109_absent_audit_db_uses_data_derived_default`, and the `[absolute]` case. Constructor order after the guard is unchanged.

Required refused cases (exact code; zero spy constructor calls; zero files in cwd and data dir; bootstrap `main` returns 1 with no "halted:" line; supervise/sweep return the typed object; fresh-child spy run on both OSes):

| Value | Code | OS |
|---|---|---|
| `\u00a0`, `\u3000`, `\x1c`, `\n` (rv109b nbsp, ideo, x1c, nl; not in `BLANK_VALUES`) | BLANK. Step a refuses each: `str.strip()` removes all four, so `not raw.strip()` is True and steps b-d never run | both |
| `:memory:`, `:MEMORY:`, `FILE:x`, `file:/abs`, ` file:x` | MEMORY_OR_URI | both |
| `rel.db`, `rel_audit.db`, `./a.db`, `.`, `./`, `nul`, `NUL`, `NUL.db`, `CON`, `\u200b`, `\ufeff`, `\ufeff<abs>` | NOT_ABSOLUTE | both |
| `" "+<abs>`, `<abs>+"\t "`, `<abs>+" "` | NOT_ABSOLUTE | both |
| absent key with `JARVIS_DATA="reldata"` | NOT_ABSOLUTE | both |
| `C:rel.db`, `\rooted.db`, `/srv/x.db`, `\\server`, `\\?\<abs>`, `\\.\NUL`, `//./NUL` | NOT_ABSOLUTE | Windows (fresh-child run); the pure `_is_absolute(v, ntpath)` check runs on any OS (E4) |
| Not refused by this rule; left to AuditLog or residual (E2): `/dev/null` (Linux), `<data>`, `<data>/`, `<data>/nope/a.db` | none. The value is absolute, so `_resolve_audit_db` returns it verbatim (assert exactly that). What happens next is AuditLog's generic construction outcome (rv109b datadir, datadir_sep, nonexist_dir: `OperationalError`), or the section 6 residual for `/dev/null`. This addendum does not assert a refusal for these | both, except `/dev/null` (Linux only) |

Accepted (verbatim to AuditLog and inventory, witness/lock derived from the spelling): absolute override; interior space; absent key with absolute `JARVIS_DATA`; Windows `\\server\share\a.db` (`_is_absolute(v, ntpath)` unit test, no I/O, runs on any OS per E4).

## 5. Compatibility

All master callers already pass absolute paths: runbook Stage 5 `JARVIS_AUDIT_DB=/srv/jarvis/data/jarvis_audit.db` (HARDWARE_RUNBOOK.md:367), `capabilities/demo_harness.py:70` (root from `tempfile.mkdtemp`), and every test fixture via `tmp_path` (test_bootstrap, test_route_entrypoint, test_reconciliation_scheduler, test_mission_runner, test_continuous_cycle, test_a4_recovery_integration, test_codex_cli_dispatcher). `local_dispatcher.py:212` only passes the variable through. FakeRuntime tests don't touch the guard.

## 6. Out of scope / residuals

- `JARVIS_SAFETY_DB`, `JARVIS_AUTONOMY_DB` and `JARVIS_DATA` have the same cwd-relative hazard (rv109b `a.db`/`s.db` were created with relative configs too). Register this as a **separate finding candidate**. No widening here.
- Windows device names inside an absolute directory (`C:\x\NUL.db`, `C:\x\CON`), symlinked, hardlinked or aliased absolute paths, 8.3 short names, trailing dots, and invisible non-whitespace trailing characters (`<abs>\u200b`) are all accepted by this rule.
- The Linux `:memory:` GO result is only **emulated** on Windows (rv109b `mem_emul.py`). It was not re-run on Linux. The rule refuses it on both OSes regardless.
- Absolute POSIX special files (`/dev/null`, FIFOs, other device nodes) pass the rule. Their behaviour under AuditLog is a residual (E3).
- The existence or kind of the target (a missing directory, or a directory path) is still left to AuditLog's generic construction failure.

## Edits applied (E1-E4)

| Edit | Where | Change |
|---|---|---|
| E1 | Section 4, refused table | Added `./`, `nul` and `NUL` as NOT_ABSOLUTE on both OSes (rv109b dotslash, devnul_lc, devnul_uc). Added a BLANK row for `\u00a0`, `\u3000`, `\x1c` and `\n`: step a (`str.strip()`) refuses each with AUDIT_DB_BLANK |
| E2 | Section 4, table | New row, not refused by this rule: `/dev/null` (Linux), `<data>`, `<data>/`, `<data>/nope/a.db`. Each is returned verbatim, then left to AuditLog or a residual |
| E3 | Section 6 | Added absolute POSIX special files (`/dev/null`, FIFOs) as a residual |
| E4 | Sections 1 and 4 | `_is_absolute(raw, pathmod=os.path)`: an injectable path module (`ntpath` or `posixpath`), so the Windows rule, including `\\server\share`, can be unit-tested on any OS |
