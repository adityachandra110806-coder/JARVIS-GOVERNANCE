# REVIEW WP-06: BudgetGuard + usage capture

Reviewer: Opus (independent, read-only). Date: 2026-12-10.
Branch `m1/budget-guard` @ `4699c76` (worktree `D:\jarvis-work\m1\wp06`), diff base `integrate/m1-base-1210`.
Scope read: the full diff (8 files, +1379), `BRIEF-M1.md`, `RESULT-wp06.md`, the roadmap WP-06 section, AUD-1211-008/-014,
and the hot-file diffs of `m1/repo-isolation` (WP-03), `m1/halt-watcher` (WP-05), `m1/evidence-report` (WP-07/08), `m1/task-intake` (WP-02).

## Verdict: PASS-WITH-FIXES

The core is sound and honestly labelled. The guard sits outside the model: limits come only from the operator task row or the
root-controlled environment, clamped to `JARVIS_BUDGET_MAX_*`. Plans and steps are never read for limits, and the task budget is
stripped from the context handed to the provider. The store is durable SQLite in `JARVIS_DATA` and refuses a temp default. A
missing row is refused (`unregistered`), and a store failure fails the mission closed. Elapsed time cannot shrink across a
restart or a backwards clock jump. The contract names and shapes match BRIEF-M1 exactly (`Budget`, `BudgetExceeded.limit`,
`BudgetGuard.start/check/record_usage/usage`, `default_budget`). It adds no bypass flag, no TEST-ONLY waiver and no kernel file
edits. Nothing is claimed as OS-enforced; the label used is "best-effort, not a boundary".

The fixes below are about outcome consistency, the coverage of model callers, and merge wiring. None of them weakens a gate.

## Findings

1. **SHOULD-FIX: watchdog hit during the final step leaves the mission DONE.**
   `budget/hook.py:101-107` (`_stop`) only rewrites FAILED missions. `engine.py:282-283` returns DONE before any further budget
   check. When the watchdog latches `wall_clock` during the last step and the step still returns DISPATCHED, the result is:
   mission DONE, queue DONE, budget row `BUDGET_EXCEEDED`, and an audit row saying "task stopped". This will be common until
   WP-05's `procs.kill_task` actually kills run_cmd children, because before that the kill is a no-op and the step finishes
   normally. The RESULT admits this (risk 4), but AC5 says "its state is BUDGET_EXCEEDED". Fix, either:
   (a) in `_stop`, when `rec.state is DONE` and a limit is latched, update the reason to
   `BUDGET_EXCEEDED:<limit> (hit during final step; engine reason: all steps completed)`, emit `mission.budget_exceeded`, and
   have the daemon or report treat a `BUDGET_EXCEEDED:` reason as not-ok; or
   (b) have the engine's budget call run at the loop top, before the `index >= len(steps)` DONE return, as a non-counting
   `wall_clock` check.
   Add a test: watchdog fires during the last step, the fake step returns DISPATCHED, and the mission must not report a clean
   DONE.

2. **SHOULD-FIX: an unexpected guard error inside the loop leaves the mission stuck in RUNNING.**
   `hook.py:123-126` catches only `BudgetExceeded`. If `guard.check()` raises something else at the step or retry boundary (an
   `sqlite3` error, for example), the error propagates out of `engine.run()`. The daemon (`daemon.py:369-371`) then marks the
   queue item FAILED, but the mission row stays RUNNING forever. This is fail-closed (no step runs) but leaves an inconsistent
   record. Fix: add `except Exception as exc:` after the `BudgetExceeded` clause. If the mission is not terminal, call
   `engine._finish(mid, FAILED, f"budget guard error: {type(exc).__name__}")`. Add a test that closes `guard._c` after `begin()`.

3. **SHOULD-FIX: model callers that are not metered (the list in RESULT risk 3 is incomplete).**
   Only the daemon planner provider is wrapped (`hook.py:143-147`). These callers are not wrapped:
   - `tools/batch2/vision.py:56-58`: `Vision.ask` calls Anthropic `messages.create` directly. `vision.describe_image` and
     `vision.describe_video` are tier-0 tools in the production dispatcher, so a mission step can make paid Claude calls that
     are neither checked nor recorded. RESULT does not mention this one.
   - `tier3/build/llm.py:44-58`: `ProviderRoleLLM` uses its own provider instance.
   - The sim `_PlannerAdapter` (`sim/harness.py:195-197`) replaces `engine.planner` after `attach_budget`, so sim missions are
     not metered.
   - `executive/agent.py` classifier/answerer: injected; no production model wiring today.

   AUD-1211-008 says "checked before every model call". Fix, either:
   - give `Vision` an optional metering hook (check `model_call` with `hook.current_task()`, then record `msg.usage`) and wire
     it in the WP-06 block of `build_daemon`; or
   - record this explicitly as a named gap in RESULT and the roadmap (WP-21), and list every unmetered caller.

4. **SHOULD-FIX (integration): until WP-02 lands, durability across restart and per-task limits do not apply.**
   `daemon.py:367` calls `engine.run(mid)` with no context, so every mission gets the default budget keyed by a fresh mission
   id. A requeued item gets a new mission and therefore a fresh budget. WP-02's `task_context()` supplies
   `{"id": str(queue_id), "repo", "budget"}`, and its budget keys (`wall_clock_s`, `max_cost_usd`, `max_steps`) match
   `_TASK_FIELDS`, so the two branches fit together. The lead must merge WP-02 for AC5 to hold end to end. A small
   restart-durability test at integration level (queue item → interrupted → requeued → same task id → counters kept) would
   close this.

5. **SHOULD-FIX (merge): `engine.py` `run()`/`_run()` split collides head-on with WP-03.**
   WP-03 (`m1/repo-isolation`) also renames the loop to `_run()` and wraps it in `task_scope(context, mid)`. Recommended
   resolution, with the budget hook outermost:
   ```python
   def run(self, mid, context=None):
       if self.budget is None:
           return self._isolated_run(mid, context)
       return self.budget.run(self, mid, context, self._isolated_run)
   def _isolated_run(self, mid, context=None):   # WP-03 body: task_scope + IsolationError -> FAILED
       ...  return self._run(mid, context)
   ```
   With this order, `BudgetExceeded` raised in the loop passes through `task_scope.__exit__` (the worktree is released and the
   diff captured) before the hook ends the mission. Do not put isolation outside the budget hook: an isolation setup failure
   would then run outside the budget row.

   Three more insertions land right after `step = steps[index]`: WP-05 `_procs.set_current_task(mid)`, WP-07
   `_evidence.begin_capture()` and the WP-06 step check. Suggested order: budget check, then `set_current_task`, then
   `begin_capture`.

   WP-05 keys processes by mission id. The hook kills both the task id and the mission id (`hook.py:84`), so the kill reaches
   WP-05's registry.

6. **SHOULD-FIX (consistency with WP-07): the reason rewrite bypasses the ledger final record.**
   When the engine has already finished FAILED (for example "planning failed: BudgetExceeded" or "revision failed: ..."), the
   hook rewrites `missions.reason` with `store.update` (`hook.py:104`). WP-07's `_finish` has already written the
   `{mid}:final` ledger entry and captured evidence with the old reason, so the WP-08 report could show two different causes.
   Fix: have the WP-08 report take the budget cause from `BudgetGuard.usage(task)["exceeded_limit"]` or from the
   `BUDGET_EXCEEDED:` reason prefix, or write a `{mid}:budget` ledger entry in `_stop`.

7. **NIT: the brief asks for one hook call; WP-06 has two plus the `run()` delegation.**
   BRIEF rule 8 allows WP-06 one hook call. The branch has a step check (`engine.py:285`), a retry check (`engine.py:327`) and
   the `run()` delegation. All three are needed and small; the lead should simply accept the deviation.

8. **NIT: a price-less provider escapes the cost limit.**
   `usage.py:102-107` returns `None` for an unknown provider, and `guard.py:217` counts it as $0 against `max_cost_usd`. Tokens
   still bound such a provider, and only claude/ollama exist today. Fix: for an unpriced provider, refuse the call with
   `check()`, or charge it at the highest configured price.

9. **NIT: default limits can bite legitimate work or never bite.**
   - The default step budget (25) counts across re-plans, while `plan_safety` allows 25 steps per plan. A full-size plan plus
     one re-plan hits `BUDGET_EXCEEDED:steps`.
   - The default retry budget (3) is above the engine's `max_retries` (2), so the retry limit never fires by default.
   Document both, or align the defaults (for example retries 2, steps 50).

10. **NIT: the hook's maps are never cleaned up.**
    `hook.py:39-40` `_task_of` and `_mission_of` grow without bound in a long-running daemon. Pop the entries in the `finally`
    block of `run()`, after `finish()`.

11. **NIT: the watchdog cannot interrupt an in-process model call.**
    A long Claude or Ollama HTTP call (no subprocess) runs to its client timeout after the watchdog latches; the next check
    then refuses. State this in the label text, next to "a hung daemon stops the watchdog too".

12. **NIT: the budget DB is reachable from tools.**
    `platform_budget.db` lives in `JARVIS_DATA`. A tool step with write access to the data directory could edit the limits. This
    is covered by the "best-effort" label. WP-12 should add a policy rule (ScopeGuard deny on `JARVIS_DATA/platform_*.db`).

## Contract and safety checks
- The interface matches BRIEF-M1 exactly. Extras (`finish`, `exceeded`, `watchdog_tick`, `start_watchdog`, `stop_watchdog`,
  `add_listener`, `max_budget`, `budget_for_task`, `reason_for`) are additive.
- The model is external and blind:
  - limits come only from `context["task"]["budget"]` (operator row) or env, clamped;
  - `test_plan_cannot_change_limits` and `test_model_never_sees_the_limits` assert that the limits are unchanged and that the
    prompt has no limit text;
  - the planner cannot reach `engine.budget`.
- Clamping: env values and task values are both clamped by `max_budget()`. Unusable, negative, NaN or bool values keep the
  default. Retries may be 0; other limits may not be 0.
- Durability: `start()` is idempotent and keeps limits and counters. A restart adds the wall-clock downtime gap, never a
  negative one (tested). A FINISHED task's clock pauses while it is queued (a design choice; document it).
- `check()` placement:
  - a step check before each dispatch, ahead of the kill-switch assert (a halt still wins: `test_halt_still_wins_inside_budget`);
  - a retry check before each re-plan;
  - a `model_call` check in `MeteredProvider` before the inner call, and an over-budget call is never made (tested).
- The watchdog is a daemon thread, 1 s. It latches and fires the audit and kill listener once per task, from any thread. The
  audit log uses per-thread connections, so a watchdog-thread write works (tested with the real `AuditLog`, chain intact).
- Outcome:
  - mission FAILED, reason `BUDGET_EXCEEDED:<limit>`;
  - budget row `BUDGET_EXCEEDED`;
  - one AUTHORIZATION/deny row, actor `budget_guard`.
  - No `MissionState.BUDGET_EXCEEDED`; this is defensible (the transition table belongs to other WPs) but only partly meets the
    AC5 wording, see Finding 1.
- Usage wrapper:
  - `last_usage` is reset before each call, so there is no stale carry-over after a failed call;
  - Claude cache tokens count as input at the full price, which over-estimates and is acceptable;
  - an unknown Claude model is charged the provider's maximum price, which is conservative;
  - the label "configured (list prices recorded 2026-11-03; not measured, not billing data)" is honest.
- Protected files: none touched. The hot files carry small edits marked `WP-06`. The commit cites Decision 39 and AUD-1211-008
  and -014. Decision 41 does not apply.
- Tests: the assertions are meaningful (they check the reason, the number of steps that ran, usage rows, the audit row, kill
  targets and re-check latching). No existing test was changed.

## Acceptance (AC5)
`test_ac5_each_limit_stops_the_task_and_names_the_limit` covers all five limits through the real `MissionEngine` with fake
runners and a fake clock. It is not trivially faked: the engine loop, the guard SQL, the metering and the hook are all real.
Gaps:
- the "state" is FAILED plus a reason, not a BUDGET_EXCEEDED state;
- the "report lists which limit" part depends on WP-08;
- the watchdog test uses a fake `procs` module that unblocks the step, so the real child-process kill depends on WP-05 and
  WP-04.

## Test runs (worktree `01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\rev-wp06`)
1. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp06\bt1 tests\platform\budget\test_budget_guard_wp06.py tests\platform\brain\test_mission_engine_p2.py tests\platform\planner\test_planner_p2.py tests\platform\daemon\test_wiring_p5.py tests\platform\daemon\test_daemon_p3.py`
   Result: **81 passed, 1 skipped, 2 deselected, 0 failed** (5.2 s).
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp06\bt2 tests\platform\sim`
   Result: **48 passed, 0 failed** (126.6 s). This builds the daemon through `build_daemon`, so the WP-06 wiring ran.
These results match the builder's claims for the subsets I ran.

## Integration notes for the lead
- Merge order: WP-02 (task context), then WP-05 (procs), then WP-03, then WP-06, then WP-07/08. At the WP-03 merge, resolve the
  `run()`/`_run()` collision as in Finding 5, with the budget hook outermost.
- `__main__.py` `build_daemon`: the WP-06 block goes right after the `MissionEngine(...)` construction. WP-05 and WP-04 add their
  own blocks; there is no ordering dependency, except that WP-05's procs must be importable for the kill to do anything.
- Consider having WP-05's `HaltWatcher` and the budget watchdog share one supervisor thread later. For now they are
  independent and both best-effort.
- The WP-08 report should read `BudgetGuard(JARVIS_DATA/platform_budget.db).usage(task_id)` for the limits, the usage rows and
  `exceeded_limit`.
- With WP-02 the task id is `str(queue_id)`. The queue uses AUTOINCREMENT, so ids are not reused unless the queue DB is
  recreated while `platform_budget.db` is kept. Wipe both together.
