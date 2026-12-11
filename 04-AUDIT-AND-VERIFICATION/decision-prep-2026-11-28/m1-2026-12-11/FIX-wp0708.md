# FIX: WP-07 Evidence capture + WP-08 Morning Report (wp0708), Phase 2

- Branch: `m1/evidence-report` (worktree `D:\jarvis-work\m1\wp0708`), not pushed
- Fix commit: `f4847edb1a47485c4bb7e059912039f02b4bcc8e` (on top of `35521c1`)
- Cites: Decision 45 (Phase 2 fixers), 44 (unit of record), 41/43 (targeted test runs only); findings F1-F7, F9-F11 of `REVIEW-wp0708.md`
- No file in `core/`, `security/` or `infrastructure/` was touched. No gate or fail-closed path was weakened.

## Findings

| ID | Status | What was done |
|---|---|---|
| F1 BLOCKING | fixed | Every untrusted value `render()` prints is pattern-redacted in `_clean()` (used by `code()` and `prose()`), in `_excerpt()` and in the command line: goal, mission reason, step reason, objection text, queue fields, planner text. Patterns only, no environment literals, so a report rendered by the daemon verifies from another shell. Also redacted at write time: the tool error detail in `tools/outcome.py` (redaction runs before the 300-char cut), the mission reason (`engine._move` / `_finish`), the step reason and the objection text (`ObjectionHook.record`). |
| F2 | fixed | `verify()` compares every non-blank line of the re-rendered report with the saved one, including the FAILED / BUDGET_EXCEEDED banner, NOT RECORDED lines, the MODEL-EXPLAINED block, headings, excerpts and line order. Only the footer's clock time is ignored, and only on a line that matches the exact footer shape. |
| F3 | fixed | New `redact.redact_argv`: the value after a secret-named flag (`--password X`, `--token X`, `--api-key X`), `name=value` of any length, `-u user:pass` / `--user=`, secret headers after `-H` / `--header`, `-p<value>` for mysql-family clients and sshpass, then a pattern pass over the joined line. Authorization (any scheme, or a long token with no scheme) and Cookie patterns were added. |
| F4 | fixed | `engine._capture_diff` checks the kill switch first. When halted it stores `{"captured": False, "reason": "not captured: system halted"}` and never calls WP-03. An unreadable kill switch counts as halted. |
| F5 | fixed | `cross_checks` pairs the k-th step row that ran with the k-th audit OUTCOME (and INTENT) row of its correlation id, by seq. Rows that did not run are not paired. A count mismatch is reported once and no pairing is guessed. |
| F6 | fixed | The report opens the audit DB through a read-only view (`mode=ro` URI plus `query_only`) that reuses the kernel's `verify_chain()` unchanged and refuses appends. It never falls back to read-write. |
| F7 | fixed | Usage comes from `BudgetGuard(<data>/platform_budget.db).usage(task_id)` behind an ImportError fallback, tried for the task id, the linked task id, the queue id and the mission id. An unseen task (state UNKNOWN, no calls) is NOT RECORDED. The BUDGET_EXCEEDED limit line comes from the budget record. `context["task"]` is kept out of the planner's revision context. |
| F8 | deferred | Phase 4 (lead): wiring `context["task"]["workspace"]` from WP-03 and the daemon passing context. |
| F9 NIT | fixed | `ensure_schema` tolerates "duplicate column" from a concurrent first open. |
| F10 NIT | fixed | BUDGET_EXCEEDED is selected only by mission state `budget_exceeded`, a reason that starts with `BUDGET_EXCEEDED`, or a budget record in that state. Free text in a reason no longer selects it. |
| F11 NIT | fixed | The line now reads "pytest summary as printed by the test run". |
| F12 NIT | deferred | Harmless memory retention; not cheap to change without touching the hand-off contract. |
| F13 | n/a | Process note for the lead. This phase used PowerShell only. |

## Tests

All from `01-CORE-ENGINE/`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\fix-wp0708`.

| Command | Result |
|---|---|
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp0708\bt tests/platform/report tests/platform/brain tests/platform/daemon tests/platform/api tests/platform/tools2/test_voice_phone_p4.py` | 292 passed, 0 failed |
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp0708\bt2 tests/platform/sim tests/platform/tools1/test_audit_fixes_p4.py tests/platform/tools2/test_tools2_audit_p4b.py tests/platform/tools2/test_tools2_p4.py` | 139 passed, 0 failed |
| New file `tests/platform/report/test_review_fixes_wp0708.py` run against an export of the unfixed commit `35521c1` | 33 of its 34 tests fail there; the one that passes is a guard test (report redaction ignores the environment) |

`tests/platform/report` now holds 63 tests (29 old, 34 new). The full suite and Linux were not run, per the brief.

One manual check, not an automated test: the real `guard.py` from `m1/budget-guard` was loaded from a scratch copy, a task was driven to BUDGET_EXCEEDED on the steps limit, and the report showed `budget limit that stopped the task, from the budget record: steps; limit max_steps = 1, used 1`. The automated F7 tests use a stand-in with the real constructor and `usage()` shape, because WP-06 is not in this worktree.

## Things the lead should know

- **Behaviour change outside the report:** the error text raised by `CheckedDispatcher` is now redacted, so the kernel audit OUTCOME row, `StepOutcome.error` and the mission reason hold `[REDACTED]` where a tool's error carried a secret. Refusal / outcome-unknown classification still reads the raw text (tested).
- **BudgetGuard is opened read-write.** It has no read-only mode, so its constructor runs its idempotent CREATE TABLE script on `platform_budget.db`. The report opens it only when the file already exists and never creates it. A read-only usage reader in WP-06 would close this.
- **Chain verification still takes the writer's checkpoint lock**, so it opens `<audit db>.checkpoint.lock` (and creates that empty file if missing). Without access the chain reads UNAVAILABLE. Reading a WAL-mode DB read-only also needs its `-shm` file to be readable.
- **The read-only audit view subclasses `core.audit_log.AuditLog`** and overrides `__init__` / `_connect` / `_append`. No kernel file changed, but a kernel change to those private names would need this view updated; the F6 test would catch it.
- **Initial planning still receives `context["task"]`.** Only the revision context drops it, as asked. If WP-03 passes a `TaskWorkspace` object, the first `planner.plan()` call sees it too; decide in Phase 4.
- **WP-06 merge point:** WP-06's `_stop` rewrites the reason through `engine.store.update`, which bypasses the write-time redaction in `_move`; the report-side redaction still covers it.
- **Redaction remains best-effort.** Over-redaction is possible: any flag whose name contains token / secret / password hides its next argument (for example `--max-tokens 4096`).
- **Verify is stricter:** a saved report from before this commit will not verify against a fresh render (label and banner lines changed). Re-render it.
