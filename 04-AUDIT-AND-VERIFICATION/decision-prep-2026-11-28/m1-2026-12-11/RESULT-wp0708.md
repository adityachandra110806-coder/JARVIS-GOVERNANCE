# RESULT: WP-07 Evidence capture + WP-08 Morning Report

Status: **COMPLETE** (hermetic, Windows only; not run on Linux, full suite not run, as the brief requires)

- Branch: `m1/evidence-report` (worktree `D:\jarvis-work\m1\wp0708`)
- Commit: `35521c19d47b2139dd7ba823a5e7d248fc61d088` (one commit on top of `b74ce9a`; not pushed)
- Cites: Decision 39; AUD-1211-011, AUD-1211-022

## Files changed (paths relative to `01-CORE-ENGINE/`)

New:
- `jarvis_platform/evidence/__init__.py`
- `jarvis_platform/evidence/store.py`: schema migration, capture hand-off, `build_step_evidence`, `record_step_evidence`, `capture_task_diff`, `task_evidence`, read-only readers
- `jarvis_platform/evidence/redact.py`: new redaction helper (none existed in the repo)
- `jarvis_platform/evidence/testparse.py`: test-run detection + pytest summary parsing
- `jarvis_platform/report/__init__.py`, `__main__.py`, `morning.py`: `render`, `verify`, `Sources`, `main(argv)`
- `tests/platform/report/conftest.py`, `test_evidence_wp07.py`, `test_morning_report_wp08.py`

Edited (shared files, small marked hooks):
- `jarvis_platform/mission/engine.py` (WP-07 owns step records): `MissionStore` calls `ensure_schema`; `log_step` takes the evidence keywords; new `step_records`, `set_mission_evidence`, `mission_evidence`, `read`, `path`. `MissionEngine.run` records evidence per step and notes `context["task"]`; `_finish` captures the diff. `steps()` and `step_gates()` are unchanged.
- `jarvis_platform/tools/outcome.py`: `_note_evidence()` plus one call in `CheckedDispatcher.__call__` and one in `.recovery`, before `check_result` raises.
- `jarvis_platform/daemon/daemon.py`: `_preflight_label()`; the `started` / `api_authorized` audit rows name a replaced preflight (AUD-1211-022).

No file in `core/`, `security/` or `infrastructure/` was touched. No gate or fail-closed path changed.

## What was built

WP-07
- `mission_steps` gains `correlation_id, returncode, stdout_tail, stderr_tail, evidence_json` by `ALTER TABLE` when missing. A pre-WP-07 database keeps its rows, and an unmigrated one still reads (missing columns come back as None).
- New table `mission_evidence(mission_id, task_id, diff_json, at)` in the missions DB holds the task link and the final diff.
- Evidence is kept for success and failure. `CheckedDispatcher` hands the raw tool result to a thread-local stash before an `ok: False` result raises; the engine clears the stash before each step and collects it after, so a stale result is never attributed to a later step.
- Tails are the last 4096 UTF-8 bytes per stream; redaction runs before the cut.
- `evidence_json` holds the action, redacted command, risk tier, error, timed_out, stream lengths, redaction count and `tests` (pytest passed/failed/errors/skipped, failing test ids, summary line).
- At mission end, if `context["task"]` carries a workspace, `workspace.isolation.capture_diff` is called and the stat, patch path, head and patch sha256 are stored. If the module is missing or the call fails, `{"captured": False, "reason": ...}` is stored instead.
- Evidence bookkeeping never changes a mission outcome.

WP-08
- `render(task_id)` produces the ten sections in the required order. Line 1 is `**VERIFIED** AUDIT CHAIN: <INTACT|BROKEN|UNAVAILABLE> | FINAL MISSION STATE: <...>`, and FAILED, BUDGET_EXCEEDED, CANCELLED and not-final each get a plain bold sentence.
- Every factual line is tagged `**VERIFIED**`. Planner step descriptions appear only in a quoted `MODEL-EXPLAINED` block. A value no record holds is tagged `**NOT RECORDED**`.
- Untrusted text (goal, tool output, reasons, planner text) is forced into single-line code spans or `    | ` excerpt lines, so it cannot forge a VERIFIED line.
- `verify(task_id)` re-collects the records, re-renders, and compares the VERIFIED lines with the saved report (`<JARVIS_DATA>/reports/task-<id>.md`, or the `report=` text). It also returns missions-DB vs audit-log disagreements (status, exit code, action) and a non-intact chain. No saved report is itself a mismatch.
- CLI: `python -m jarvis_platform.report <task_id> [--out FILE] [--verify] [--report FILE] [--data-dir DIR]`. Exit codes: 0 ok, 1 mismatch, 2 no record, 64 usage. No verb was added to `jarvis_platform/__main__.py`.
- `task_id` resolves through the task link written at mission start, then a queue row id, then a mission id.

## Tests run

All from `01-CORE-ENGINE/` with `TMP`/`TEMP` set to `D:\jarvis-work\m1\pt\wp0708`.

| Command | Result |
|---|---|
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp0708\bt tests/platform/report tests/platform/brain tests/platform/daemon tests/platform/api tests/platform/tools2/test_voice_phone_p4.py` | 258 passed, 0 failed |
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp0708\bt tests/platform/sim tests/platform/tools1/test_audit_fixes_p4.py` | 72 passed, 0 failed |

The new directory `tests/platform/report` holds 29 tests, all passing. The other directories were run because they exercise the three edited files.

## Acceptance-test status

| Requirement | Test | Status |
|---|---|---|
| AC7: passing + failing step + diff; report has correct exit codes, test counts and diff stat; `verify() == []` | `test_ac7_report_matches_the_records_and_verifies` | PASS |
| WP-07: command, exit code, failing test names and diff, joinable by id | `test_wp07_acceptance_failing_test_records_join_by_id` | PASS |
| Tampering a DB value makes `verify()` report a mismatch | `test_tampered_missions_db_value_is_a_mismatch` (7 cases), `test_exit_code_tamper_is_caught_even_in_a_fresh_report`, `test_tampered_audit_row_breaks_the_chain_and_the_report_says_so`, `test_changed_patch_file_and_missing_report_are_mismatches` | PASS |
| Forced-failure mission report says FAILED | `test_forced_failure_mission_report_says_failed` | PASS |
| Redaction of a fake secret in stdout | `test_fake_secret_in_output_is_redacted_everywhere_it_is_stored`, `test_redaction_patterns`, `test_tail_is_bounded_and_redaction_runs_before_the_cut` | PASS |
| BUDGET_EXCEEDED stated plainly | `test_budget_exceeded_is_stated_plainly` | PASS |
| Migration safety | `test_old_database_gains_the_columns_and_keeps_its_rows` | PASS |
| Forged VERIFIED lines from tool/planner text | `test_tool_output_and_planner_text_cannot_forge_verified_lines` | PASS |
| AUD-1211-022 waiver named | `test_lifecycle_audit_row_names_a_preflight_waiver` | PASS |

These ran with a real kernel `Runtime`, real `MissionRunner`, real `CheckedDispatcher` + `ToolDispatcher` and a real `AuditLog` on temp DBs. Tool bodies, the planner and the WP-03 workspace module are stand-ins.

## Not done, and why

- **WP-03 and WP-06 are not in this worktree.** Diff capture is tested against a stand-in module that follows the brief's contract; budget usage is tested through an injected `Sources.usage`. Neither is tested against the real modules.
- **Budget wiring is a guess.** Without an injected provider the report tries `jarvis_platform.budget.guard.usage(task_id)`, then `BudgetGuard().usage(task_id)`. If WP-06's constructor needs arguments, the report prints `NOT RECORDED ... (budget records unavailable (TypeError))` until the lead wires it. That is a visible gap in the report, not a crash.
- **`context["task"]` shape is assumed**: a dict or object with `task_id` (or `id`) and `workspace` (a `TaskWorkspace` or a dict of its five fields). If WP-02/03 pass something else, the diff and task link are silently skipped, and the report then says "no diff was recorded".
- **BUDGET_EXCEEDED detection is by convention**: mission state `budget_exceeded`, or state `failed` with a reason matching `budget exceeded` / `BudgetExceeded`. WP-06 must use one of these.
- **junit XML parsing was not built.** Only pytest summary lines are parsed; `npm test`, `go test` and `cargo test` are recorded as a test run with `parsed: False`.
- **A runner exception still writes no step row.** The `runner error` path in `engine.run` is unchanged; the mission reason shows it in the report.
- Not run: the full suite, any Linux run, any live test.

## Risks

- **Redaction is best-effort pattern matching, not a guarantee.** A secret in an unrecognised shape is stored and shown.
- **The kernel AuditLog still stores full, unredacted stdout in OUTCOME rows for successful steps.** That is existing kernel behaviour and was not changed. The report never prints audit payloads.
- **The missions DB has no hash chain.** `verify()` catches a change made after the report was saved, or one that disagrees with the audit log. It cannot catch a record that was wrong when written, or an edit to a field the audit log does not hold (for example a failed step's stdout tail) made before the first render.
- **The report CLI opens the audit DB read-write.** `AuditLog()` and `verify_chain()` need the checkpoint lock. Run as a user without that access, the top line says `AUDIT CHAIN: UNAVAILABLE` and `verify()` reports it.
- **`render()` writes a copy under `<JARVIS_DATA>/reports/` by default.** If that directory is not writable the copy is skipped silently, and `verify(task_id)` then reports "no saved report".
- **The evidence hand-off is thread-local.** It assumes the dispatcher runs on the engine's thread, which is true today. A dispatcher moved to another thread would lose failure output (rows would still be written, with error text only).
- **Merge points for the lead:** `engine.run`'s step block (WP-05/06 add hooks nearby) and `MissionStore.log_step`'s signature (new keyword-only arguments; positional callers are unaffected).
- **Process note:** one early edit (the `engine.py` / `outcome.py` patch) was applied through the Bash tool, against brief rule 2. It completed normally, and everything after used PowerShell.
