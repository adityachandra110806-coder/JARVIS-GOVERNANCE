# COUNCIL review: F-109 r7 addendum A1 (absolute JARVIS_AUDIT_DB), r1

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Second-person check: pending (Javed).
Under review: `wave5-2026-12-07/W-f109-addendum-abspath-1208-r1/RESULT.md`. Pins: `origin/fix/f109-blank-audit-path` (#60), r7 RESULT, fix-9 scope ruling, `D:\jarvis-scratch\wave5\rv109b` (driver.py, linux_driver.py, results*.jsonl). Read-only. No tests run. No Codex used.

## VERDICT: ACCEPT WITH REQUIRED EDITS

### 1. Default-path check (widening question)
It is within scope. **No separate owner decision is needed.**
- r7 defines F-109 over "the effective audit path". The fix-9 pass criteria already say "the absolute default ... still reach AuditLog". The check stays inside `_resolve_audit_db`. It does not validate JARVIS_DATA for any other use: the safety and autonomy DBs stay unvalidated (out of scope).
- If the default were exempt, a relative JARVIS_DATA would recreate the cwd-relative audit DB that this fix closes.
- Caller impact: none found. Every `Runtime()` fixture sets an absolute JARVIS_AUDIT_DB (test_bootstrap, route_entrypoint, mission_runner, continuous_cycle, a4, codex_cli_dispatcher, reconciliation_scheduler, local_dispatcher). demo_harness sets it explicitly. The absent-key test uses an absolute tmp JARVIS_DATA. The route subprocess tests either inherit the env fixture or exit 3 before `Runtime()`. There is no workflow file on master or on #60.
- **The PR Decision section must state this behaviour change in plain words.** Aditya may overrule.

### 2. Windows rule
Accept. Refusing `\\?\` and `\\.\` is justified. Those prefixes appear only in ScopeGuard, path-containment and dispatcher tests, never as an audit DB value.

### 3. Order, codes, exits, location
Correct. In particular, ` file:x` gives MEMORY_OR_URI and BOM/U+200B give NOT_ABSOLUTE. Exit codes are unchanged. The refusal happens before any binding or resource. Accepted values pass through verbatim.

### 4. Supersession and tests
The r7 quotes are verbatim (r7 lines 16 and 75). The test flips are named correctly. Gaps against pass criterion 5 are listed under required edits.

### 5. Out of scope
Honest. One residual is missing (edit E3).

## Required edits
- **E1.** Add these to the refused table as NOT_ABSOLUTE on both OSes: `./`, `nul`, `NUL` (rv109b dotslash, devnul_lc, devnul_uc). Add an AUDIT_DB_BLANK ordering row for `\u00a0`, `\u3000`, `\x1c`, `\n` (rv109b nbsp/ideo/x1c/nl; `BLANK_VALUES` lacks them).
- **E2.** Add a row "not refused by this rule; left to AuditLog or residual" listing these: `/dev/null` (Linux), `<data>`, `<data>/`, `<data>/nope/a.db`.
- **E3.** Section 6 residuals: add absolute POSIX special files (`/dev/null`, FIFOs).
- **E4.** Make `_is_absolute` testable for both flavours, for example with an injectable `nt` flag or path module. Otherwise the `\\server\share` unit test runs on Windows only. Say which.

Authorizes only the draft code PR under the existing 2026-12-08 approval. Nothing merges without Javed.
