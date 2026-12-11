# FIX WP-06: BudgetGuard review fixes (Phase 2, Decision 45)

Date: 2026-12-10. Worktree `D:\jarvis-work\m1\wp06`, branch `m1/budget-guard`. Not pushed, not merged.
Commit: `28f593b` (on top of `4699c76`). 9 files, +749 / -67. Paths below are relative to `01-CORE-ENGINE/`.

## Findings

| # | Finding | Status |
|---|---|---|
| 1 | Watchdog hit during the final step leaves the mission DONE | FIXED |
| 2 | Guard error inside the loop leaves the mission RUNNING | FIXED |
| 3 | Model callers that are not metered | FIXED for vision and tier-3 `ProviderRoleLLM`; two callers remain named gaps (below) |
| 4 | Daemon does not pass `context["task"]` (durability / per-task limits) | DEFERRED to Phase 4 (lead), as instructed |
| 5 | `engine.py` `run()`/`_run()` collision with WP-03; shared task key | DEFERRED to Phase 4 (lead), as instructed |
| 6 | Reason rewrite bypasses the ledger final record | FIXED (read API + ledger correction) |
| 7 | More than one hook call in the engine | No change needed; note it is now three calls plus the `run()` delegation |
| 8 | Price-less provider escapes the cost limit | FIXED |
| 9 | Default limits | FIXED (2 retries, 50 steps) |
| 10 | Hook maps never cleaned up | FIXED |
| 11 | Watchdog cannot interrupt an in-process model call | FIXED (label text in `budget/guard.py` docstring) |
| 12 | Budget DB reachable from tools | DEFERRED to WP-12 (policy rule), as the review says |

## What changed

**Finding 1 (budget record is authoritative).**
- `mission/engine.py`: one new line, `self._budget_check(mid, "final")`, before the DONE return. It counts nothing.
- `budget/guard.py`: `check()` accepts the extra kind `"final"` (wall clock, tokens, cost and the latch; no step or retry counted). The contract kinds are unchanged.
- `budget/hook.py`: after the engine loop returns, the hook stops the task clock first (so the watchdog can no longer latch), then reads the record. A DONE mission with an exceeded record becomes FAILED with `BUDGET_EXCEEDED:<limit> (hit during the final step; engine reason: ...)`. This is the one place that goes around the engine's transition table (DONE to FAILED), through `store.update`.

**Finding 2.** `hook.check()` turns any non-limit guard failure into `BudgetGuardError`. `hook.run()` ends the mission FAILED with `budget guard error: <type>; mission stopped (fail closed)`. Errors that are not from the guard still propagate as before and are not relabelled.

**Finding 3.**
- `budget/usage.py`: new `CallMeter` (`before()` = budget check, `record()` = usage row), a process-wide `set_active_meter()` / `active_meter()`, and `metered_complete()`. `MeteredProvider` now uses `CallMeter`.
- `attach_budget()` installs the meter (`hook.meter`).
- `tools/batch2/vision.py` `Vision.ask`: checked before the Claude call, usage recorded after it.
- `tier3/build/llm.py` `ProviderRoleLLM`: its `complete()` call goes through `metered_complete()`.
- Outside a mission: recorded as `unattributed`, not checked. With no daemon meter in the process: a plain call.

**Finding 6.**
- The final mission reason always starts with `BUDGET_EXCEEDED:<limit of the budget row>`.
- When the engine had already written its `{mid}:final` ledger record with another cause, the hook writes a `{mid}:budget` ledger record (state, reason, limit, task id, `supersedes`).
- Read API for WP-07/08: `jarvis_platform.budget.read_budget_record(key, path=None, env=None)`. It is read-only (SQLite `mode=ro`, never creates the store), takes a task id or a mission id, and returns the `usage()` dict plus `found`, `mission_id` and `reason`. `limit_from_reason(reason)` parses the mission reason.
- `budget_tasks` gains a `mission_id` column (added with `ALTER TABLE` on an older store); `BudgetGuard.bind_mission()` fills it.

**NIT 8.** Inside a task, a provider with no configured price is charged at the table's highest prices (`PriceTable.ceiling_cost`). Outside a task the cost stays NULL.

## Things the lead should know

- **Behaviour change:** a mission whose steps all succeeded now ends FAILED when the budget row is exceeded at the end. This includes a final step that ran past the wall clock with no watchdog tick, because the `"final"` check tests the clock itself.
- **Default limits changed:** retries 3 to 2, steps 25 to 50. `RESULT-wp06.md` still shows the old values.
- **The active meter is process-wide:** the latest `attach_budget()` wins. Attribution relies on the tool running on the mission's thread, which is true for the current dispatcher.
- **A record failure outside a task is swallowed** and kept in `CallMeter.last_record_error`. Inside a task it raises (fail closed). Before this fix `MeteredProvider` raised in both cases.
- **Still unmetered (named gaps):** the sim `_PlannerAdapter`, which replaces `engine.planner` after `attach_budget` (fake LLM, no paid calls), and the `executive/agent.py` classifier/answerer (injected; no production model wiring today).
- **WP-03 merge:** the suggested resolution in review finding 5 still applies. The new `"final"` check sits inside `_run()`, so it runs inside `task_scope`.

## Tests

Environment: `$env:TMP = $env:TEMP = D:\jarvis-work\m1\pt\fix-wp06`, run from `01-CORE-ENGINE`.

1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp06\bt tests\platform\budget\test_budget_guard_wp06.py tests\platform\budget\test_budget_fixes_wp06.py tests\platform\brain\test_mission_engine_p2.py tests\platform\planner\test_planner_p2.py tests\platform\brain\test_audit_fixes_p2.py tests\platform\brain\test_review_fixes_1210.py tests\platform\daemon\test_wiring_p5.py tests\platform\daemon\test_daemon_p3.py tests\platform\api\test_api_preflight_gate_fix.py tests\platform\tier3build\test_wiring_p7.py tests\platform\tools2\test_tools2_p4.py tests\platform\tools1\test_containment_all_p7.py`
   Result: **189 passed, 3 skipped, 2 deselected, 0 failed.**
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\fix-wp06\bt2 tests\platform\sim tests\platform\tools2 tests\platform\tier3build`
   Result: **191 passed, 5 skipped, 0 failed** (148 s; the sim builds the daemon through `build_daemon`).
3. Budget folder alone (`tests\platform\budget`): 48 passed (29 existing + 19 new in `test_budget_fixes_wp06.py`).

Fails-without-fix check: the new test file was run against the committed `4699c76` tree with only the new `guard.py`, `usage.py` and `__init__.py` copied in (old `hook.py`, `engine.py`, `vision.py`, `llm.py`). Result: 12 failed, 7 passed. The 12 cover findings 1, 2, 3, 6 and NIT 10. The 7 that pass there test code that lives in the copied files (the `final` kind, read API, `limit_from_reason`, migration, NIT 8) or are controls. Against the untouched `4699c76` tree the file does not import.

One existing test was edited: `test_default_budget_and_env_and_clamp` (new default values, NIT 9).

Full suite not run (brief rule 3). No Linux run.
