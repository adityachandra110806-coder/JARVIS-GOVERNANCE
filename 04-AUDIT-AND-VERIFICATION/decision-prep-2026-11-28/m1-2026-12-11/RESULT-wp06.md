# RESULT WP-06: BudgetGuard + usage capture

Status: COMPLETE (not pushed, not merged). Date: 2026-12-10.
Findings: AUD-1211-008, AUD-1211-014. Vision: L4, AC5, G7, P8, NS7, R4, PH1.6, C4. Decision 39.

## Branch and commit
- Worktree: `D:\jarvis-work\m1\wp06`, branch `m1/budget-guard`
- Commit: `4699c76` (one commit, 8 files, +1379)

## Files changed (relative to `01-CORE-ENGINE/`)
New:
- `jarvis_platform/budget/__init__.py`
- `jarvis_platform/budget/guard.py`: `Budget`, `BudgetExceeded`, `BudgetGuard`, `default_budget()` per the contract, plus `max_budget()`, `budget_for_task()`, `reason_for()`, `BudgetGuard.finish()/exceeded()/watchdog_tick()/start_watchdog()/stop_watchdog()/add_listener()`.
- `jarvis_platform/budget/usage.py`: `PriceTable`, `MeteredProvider`.
- `jarvis_platform/budget/hook.py`: `MissionBudgetHook`, `attach_budget()`, `kill_task_via_procs()`.
- `tests/platform/budget/test_budget_guard_wp06.py` (29 tests).

Shared hot files (small, marked `WP-06`):
- `jarvis_platform/mission/engine.py` (+15): class attribute `budget = None`; `run()` now delegates to the hook when one is set and the old body is `_run()`; one `_budget_check(mid, "step")` before each step; one `_budget_check(mid, "retry")` before each re-plan.
- `jarvis_platform/__main__.py` (+6): one wiring block in `build_daemon()` calling `attach_budget(engine, rt, data)`.
- `jarvis_platform/planner/providers.py` (+25): `usage_counts()` helper; `ClaudeProvider` and `OllamaProvider` keep `last_usage` from the API response.

## Behaviour
- Store: `JARVIS_DATA/platform_budget.db` (tables `budget_tasks`, `budget_usage`).
- Limits: `wall_clock`, `steps`, `retries`, `tokens`, `cost`. Every check tests wall clock, tokens and cost; `step`/`retry` also count one unit. Once a task is BUDGET_EXCEEDED every later check raises the same limit.
- Defaults from `JARVIS_BUDGET_{MINUTES,RETRIES,STEPS,TOKENS,COST_USD}`: 45 min, 3 retries, 25 steps, 100k tokens, $2.00. Ceilings from `JARVIS_BUDGET_MAX_*`: 480 min, 10, 200, 2M tokens, $20. Unusable values keep the built-ins.
- Budget source: `context["task"]["budget"]` (dict or budget_json text; accepts `wall_clock_s`, `max_minutes`, `max_retries`, `max_steps`, `max_tokens`, `max_cost_usd`, `max_cost`) or the defaults, always clamped. Task id = `context["task"]["id"]` if present, else the mission id.
- Wall clock: `time.monotonic` inside a process; elapsed + last wall time persisted at each check and watchdog tick. After a restart the new process continues from the persisted elapsed time plus the downtime gap (never negative). A finished task's clock is paused; a requeue with the same task id keeps limits and counters.
- On a limit: mission state FAILED with reason `BUDGET_EXCEEDED:<limit>` (budget row state `BUDGET_EXCEEDED`), one AuditLog AUTHORIZATION row (`deny`, actor `budget_guard`), and `jarvis_platform.daemon.procs.kill_task` called for the task id and the mission id when that module is importable.
- Watchdog: own daemon thread (1 s) checking the wall clock of running tasks; it fires the same audit + kill path while a step is still running.
- Usage: `MeteredProvider` runs `check(task, "model_call")` before each model call and records provider, model, input/output tokens and estimated cost. Price table is configured (list prices recorded 2026-11-03, labelled "configured, not measured"); override with `JARVIS_BUDGET_PRICES_FILE` or `JARVIS_BUDGET_PRICES_JSON`.
- The model never sees or sets limits: plans/steps are never read for budget fields, and the task budget is removed from the context passed to the provider.

## Tests run
Environment: `$env:TMP = $env:TEMP = D:\jarvis-work\m1\pt\wp06`, run from `01-CORE-ENGINE`.

1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp06\bt tests\platform\budget\test_budget_guard_wp06.py tests\platform\brain\test_mission_engine_p2.py tests\platform\planner\test_planner_p2.py tests\platform\brain\test_audit_fixes_p2.py tests\platform\brain\test_review_fixes_1210.py tests\platform\daemon\test_wiring_p5.py tests\platform\daemon\test_daemon_p3.py tests\platform\api\test_api_preflight_gate_fix.py`
   Result: 118 passed, 1 skipped, 2 deselected, 0 failed. (New file alone: 29 passed.)
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\wp06\bt2 tests\platform\sim`
   Result: 48 passed, 0 failed (the sim builds the daemon through `build_daemon`, so the new wiring ran there).

Full suite not run (brief rule 4). No Linux run.

## Acceptance test (AC5)
PASS on Windows, hermetic: `test_ac5_each_limit_stops_the_task_and_names_the_limit` (5 cases: steps, retries, tokens, cost, wall_clock). Each asserts the task stops, the reason starts with `BUDGET_EXCEEDED:<limit>`, usage rows exist, one audit row is written and kill is called.
Also covered: watchdog firing during a long step with a fake `daemon.procs`; restart persistence of elapsed time; a plan that tries to set budget fields is ignored; the Claude prompt contains no limit; cost from the price table; Claude and Ollama usage capture with fake responses.

## Not done, and why
- No `BUDGET_EXCEEDED` value added to `MissionState`: the mission ends FAILED with the reason `BUDGET_EXCEEDED:<limit>`. Adding an enum state would change the transition table and the daemon's outcome mapping, which other WPs own. The budget row itself carries state `BUDGET_EXCEEDED`.
- The daemon does not yet pass `context["task"]` to `engine.run()` (WP-02 work). Until then every mission runs under the default budget, keyed by mission id.
- Not integrated with WP-05's `HaltWatcher`; `procs.py` is not in this worktree. Own watchdog thread used; `kill_task` is called through a guarded import. Tested against a fake `procs` module only.
- No monthly spend cap (roadmap puts that in WP-10).
- No live Claude call (no network, no key).

## Risks / things for the lead and reviewers
1. App-level control, "best-effort, not a boundary". The supervisor is a thread in the daemon process, not a separate process as AUD-1211-008's fix text suggests. A hung daemon process stops the watchdog too.
2. Task id for `kill_task`: the hook calls it with the task id and the mission id because WP-05's registration key is unknown here. Confirm at integration.
3. Only the planner provider built in `build_daemon` is metered. Other model callers (tier3 build `RoleLLM`, executive agent, sim providers that replace `engine.planner`) are not wrapped; model calls made outside a mission run are recorded as `unattributed` and not checked.
4. A watchdog hit during the last step of a mission that still returns DONE leaves the mission DONE (audit row and kill still happen).
5. Cost is an estimate from configured list prices; cache tokens are counted as input at the full input price. Providers with no configured price record `cost_usd = NULL` (reported as `calls_without_cost`) and do not count against the cost limit.
6. Token limits are checked before a call, so one call can overshoot the limit; the task stops at the next check.
7. Default step budget (25) counts steps across re-plans; the engine's own `max_retries` (2) is lower than the default retry budget (3), so the retry limit only bites when a task sets a lower one.
8. Merge: `engine.py` `run()` was split into `run()` + `_run()`; WP-05/WP-07 edits inside the loop should merge by line, but check the hunk around `def run`.
9. `last_usage` on a provider is per-instance, not per-thread; concurrent calls on one provider object could misattribute tokens.
