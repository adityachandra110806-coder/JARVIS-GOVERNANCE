# COUNCIL-f144-halt-fix-scope-1208-r1 -- FINAL

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only; no Codex. Aditya may overrule. F-145 (HALT) registration is separate and needs Aditya's Decision; the fix proceeds under his conditional approval of 2026-12-08.

## Verdict: GRANTED WITH CONDITIONS (one draft PR: F-144 + HALT path)

## Checks (read from origin/fix/f109-audit-db-absolute-path = #65)
- `_is_absolute` (bootstrap.py:61) and `_resolve_audit_db` (:83) exist; refusal happens before `ExecutableBinding` (:111). Callers already catch `AuditConfigurationError`: `main()` (:238, exit 1), `reconciliation_sweep.py:185`, `f108_supervision.py:208`, `route_entrypoint.py` (exit 2 via #60/#65).
- Every Runtime fixture that sets JARVIS_DATA/AUDIT_DB also sets JARVIS_HALT_FILE (demo_harness, a4, codex_cli, continuous_cycle, mission_runner, reconciliation_scheduler, route_entrypoint); test_bootstrap.py has 21 Runtime() calls and only 3 HALT mentions, so check it.
- #49 rewrites the same lines (safety_db/halt_override -> None, defaults moved into KillSwitch, `_defer_status`). A textual conflict is certain.

## SCOPE
- Edit only `01-CORE-ENGINE/core/bootstrap.py` (PROTECTED): new constants and one helper `_resolve_state_path(name, value, prefix)` next to `_resolve_audit_db`; `Runtime.__init__` (validation only); `Runtime.preflight()` (one check). `_is_absolute`, `_resolve_audit_db`, `main()` are unchanged.
- Tests: a new `01-CORE-ENGINE/tests/test_bootstrap_state_paths.py`. Fixture-only edits elsewhere only if a test fails for lack of an absolute HALT path; list each one.
- Forbidden: safety.py, autonomy.py, audit_log.py, scope_guard.py, protected_state_registry.py, mission_runner.py, route_entrypoint.py, reconciliation_sweep.py, f108_supervision.py, runbook, #65's existing tests.

## DESIGN
- New `StateConfigurationError(AuditConfigurationError)`. It is a subclass, so all callers and exit codes (route 2, sweep 2, CLI 1 `STARTUP BLOCKED [code]`) work with no caller edits.
- Codes `{DATA,SAFETY_DB,AUTONOMY_DB,HALT_FILE}_{BLANK,MEMORY_OR_URI,NOT_ABSOLUTE}`. Use #65's order: blank/whitespace-only, then `:memory:`/`file:` (casefold), then outer whitespace, then NUL (code NOT_ABSOLUTE), then `_is_absolute`. Validate the EFFECTIVE value, so derived defaults (HOME->DATA->DBs, HALT default) are covered. Accepted values are returned verbatim.
- Order: `_resolve_audit_db` first (keeps #65's codes and tests), then DATA, SAFETY_DB, AUTONOMY_DB, HALT_FILE. All of it runs before ExecutableBinding and before any constructor.
- Preflight blocker: the construction refusal IS the primary blocker, because preflight then prints STARTUP BLOCKED, NO-GO, exit 1. Also add a check `state_paths_absolute` in `preflight()` that re-tests the stored effective paths, with the blocker text "state path not absolute: <VAR>". This is defense in depth that survives a #49 rebase. Test it by mutating an attribute after construction.
- Windows: `/srv/...` and `/etc/jarvis/HALT` defaults are refused on Windows, the same as #65's audit default. This is acceptable; prove POSIX acceptance with `_is_absolute(v, posixpath)`.

## BASE
Stack on #65. Merge after #65. Whichever of #49 and this PR lands second must re-apply validation to the effective values. Do not edit #49 here. Note that #49 already touches bootstrap.py, which conflicts with the earlier Council intent.

## PASS CRITERIA
1. Refused table per variable: `''` (where settable), `' '`, `:memory:`, `FILE:x.db`, `file:x.db`, `rel.db`, `HALT`, `./HALT`, ` /abs` and `/abs ` (outer whitespace), a value with NUL; derived cases: relative HOME with DATA unset, relative DATA with DBs unset. Each case asserts its code.
2. Accepted controls, verbatim: tmp absolute paths, and the default POSIX values under posixpath.
3. No resource touched: constructors of KillSwitch, AutonomyDial, AuditLog, ScopeGuard, ExecutableBinding are patched to count, the count is 0, and no file is created in cwd or tmp.
4. Cross-cwd subprocess test: a relative JARVIS_HALT_FILE gives exit 1 `[HALT_FILE_NOT_ABSOLUTE]` in two cwds. An absolute halt file that exists gives halted=True in both cwds.
5. Mutation check: remove each check and its named test fails; record this.
6. Full suite green except the F-122 pair; #65 tests unchanged and green.
