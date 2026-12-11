# REVIEW: WP-07 Evidence capture + WP-08 Morning Report (wp0708)

- Reviewer: independent Opus reviewer (read-only), 2026-12-10
- Branch: `m1/evidence-report` @ `35521c1` (worktree `D:\jarvis-work\m1\wp0708`), diff base `integrate/m1-base-1210`
- Scope read: full diff (13 files, +2047/-12), BRIEF-M1 contracts, RESULT-wp0708, roadmap WP-07/WP-08, AUD-1211-011/-022, plus `core/mission_runner.py`, `core/audit_log.py`, `tools/outcome.py`, `mission/engine.py` context.

## Verdict: PASS-WITH-FIXES

The structure is sound and honest. Step rows carry the kernel correlation id, exit code, redacted tails and parsed test counts for failures as well as successes. The `CheckedDispatcher` hand-off happens before `check_result` raises, and the stash is cleared per step, so a stale result is never attributed to a later step (tested). The report keeps model text in a quoted MODEL-EXPLAINED block. Untrusted text cannot forge a VERIFIED line (tested). FAILED and BUDGET_EXCEEDED are stated plainly. The AC7 test asserts hand-known values (exit code 1, "1 passed, 1 failed", the failing id, the diff stat), so a lying renderer would fail it; it does not rely only on `verify()`. No kernel, gate, `pytest.ini` or conftest file was touched, and no gate or fail-closed path changed.

One leak path to the report needs fixing before merge (F1). The other items are should-fix or integration items.

## Findings

**F1 BLOCKING: unredacted tool error text reaches the report through the mission reason and the objection evidence.**
- Where: `report/morning.py:561`, `:656` (mission `reason`), `:554` (objection `evidence`), `:539` (step `reason`).
- Problem: the engine builds the final mission reason as `step N failed: dispatch raised: ToolFailed: <action>: tool reported failure: error=<raw tool error>` (`engine.py` `_failure_text`, `:386`; refusal/unknown variants at `:338`/`:349`). The tool error string comes from `outcome._detail()`, which copies the result's `error`/`detail`/`reason`/`message` verbatim. WP-07 redacts that text only inside `evidence_json.error`. `missions.reason` and the objection text stay raw, and `render` prints them through `code()`, which escapes but does not redact.
- Example: a tool returning `{"ok": False, "error": "auth failed for https://u:pw@host"}` or one with a `sk-...` value gets its redacted copy in the step evidence, but the raw value is printed on the "recorded final reason" line and on the Unresolved line. The test seeds the secret only in `stderr`, so it does not cover this path.
- Also printed raw, lower risk: the goal (`:351`) and the queue fields (`:357`).
- Fix:
  - Apply pattern redaction in `code()`/`prose()` for every untrusted value. Use patterns only, without the env-literal pass: the env differs between the daemon that renders and the CLI that verifies, and the env pass would cause spurious `verify()` mismatches.
  - And/or redact `reason` at write time in `MissionEngine._finish` and in the objection text.
  - Add a test with the secret in the tool's `error` key, and assert the secret is absent from `render()` output and from `missions.reason`.

**F2 SHOULD-FIX: `verify()` checks only VERIFIED lines, so a saved report's plain-language verdict can be edited undetected.**
- Where: `morning.py:717-718`.
- Problem: the bold banners (`**This task FAILED.**`, `**...BUDGET_EXCEEDED.**`), the `NOT RECORDED` lines and the MODEL-EXPLAINED block are never compared. Changing "This task FAILED." to "This task SUCCEEDED." in the saved `task-<id>.md`, or replacing the NOT RECORDED cost line with an untagged fake cost line, still gives `verify() == []`. Only the first line (VERIFIED-tagged) would catch a state change.
- Fix: compare the whole re-rendered text with the saved text, excluding only the `Generated ...` footer line. Report a diff per line, and keep the VERIFIED-line comparison for readable messages.

**F3 SHOULD-FIX: argv redaction runs per argument, so split-flag secrets are stored and printed.**
- Where: `evidence/store.py:107`.
- Verified by running `_command()`:
  - `['--password','hunter2xyz']`, `-psecretpw1` and `['-u','admin:Sup3rS3cret']` are stored unchanged.
  - Only `?api_key=` is redacted.
- Fix:
  - Redact the value that follows a flag whose name matches `_NAME` (`--password`, `--token`, `--api-key`, ...).
  - Redact `-u user:pass` / `--user`.
  - Also run the pattern pass on `" ".join(argv)` and fall back to the joined, redacted string if it changed.
  - Add the cases to `test_redaction_patterns`.

**F4 SHOULD-FIX: diff capture runs a subprocess after a HALT.**
- Where: `engine.py` `_finish`, which calls `_capture_diff` for every final state, including the `halted by kill switch` path (`:309`).
- Problem: after the kill switch trips, `capture_diff` (WP-03 git) still runs. It is read-only in intent, but running new processes after a halt goes against kill-switch semantics, and it could race WP-05's `kill_all`.
- Fix: in `_capture_diff`, if `self.rt.kill_switch` reports halted (or state is FAILED with the halt reason), store `{"captured": False, "reason": "not captured: system halted"}` without calling WP-03. Add a test.

**F5 SHOULD-FIX: the cross-check pairs every step row with the LAST audit OUTCOME for its correlation id.**
- Where: `morning.py:282-321`.
- Problem: `derive_correlation_id(mission_id, step_id)` is the same for two attempts of the same `step_id`. This happens when a revision plan reuses `"s1"`: the engine only `setdefault`s `rev<N>-<i>` ids. The failed first attempt is then compared with the second attempt's `ok` OUTCOME, giving a false RECORD INCONSISTENCY, a "records are not consistent" DECIDE line and `verify()` failures. This fails loud, not silent, but it erodes trust in the report.
- Fix: pair the k-th step row for a correlation id with the k-th OUTCOME row for that id, ordered by seq. Add a revision test with `max_retries=1` and a reused step id.

**F6 SHOULD-FIX: the report opens the audit DB read-write.**
- Where: `morning.py:170`.
- Problem: `AuditLog(db_path=...)` runs `executescript(SCHEMA)` and WAL setup on the production audit DB from an operator CLI. The DDL is idempotent, but a report tool should be read-only. The RESULT already lists this as a risk.
- Fix: either read rows through `open_readonly`, with chain verification through a read-only path if the kernel offers one, or document it explicitly in the CLI help and the HARDWARE_RUNBOOK. Do not change the kernel in this WP.

**F7 SHOULD-FIX (integration): budget usage wiring is a guess that is not in the contract.**
- Where: `morning.py:194-214`.
- Problem: the contract defines only `BudgetGuard.usage(task_id)` as a method. It defines no module-level `usage` and no no-arg constructor. The CLI (`main`) never passes `Sources.usage`. With the real WP-06 module this probably renders `NOT RECORDED ... (TypeError)`. That is honest, but it means AC7 "time/tokens/cost" is never shown.
- Fix: the lead wires `Sources(usage=BudgetGuard(<data path>).usage)` in `main()` once WP-06's constructor is known. Add one integration test after merge.

**F8 SHOULD-FIX (integration): `context["task"]` is never supplied in production.**
- Where: `daemon/daemon.py:377` calls `self.engine.run(mid)` with no context.
- Problem: in production no task link or diff is recorded until WP-02/WP-03 pass `{"task": {...,"workspace": TaskWorkspace}}`. Resolution by queue id still works through `queue.mission_id`.
- Side effect: `base_context` (including the `TaskWorkspace`) is passed to `planner.plan()` on revision (`engine.py:356`). Check that the providers' prompt/JSON serialisation tolerates a dataclass, or pass the task only to `_note_task` and strip it from the planner context.

**F9 NIT: concurrent first-open migration race.**
- Where: `store.py:45-48`.
- Problem: two processes (daemon + API) opening a pre-WP-07 DB at once can both `ALTER TABLE ADD COLUMN`. The second then fails with "duplicate column name" and `MissionStore()` raises. `gates_json` has the same pre-existing pattern.
- Fix: catch `OperationalError` containing "duplicate column" and re-read `table_info`.

**F10 NIT: BUDGET_EXCEEDED detection reads free text.**
- Where: `morning.py:269`.
- Problem: a FAILED mission whose reason (containing tool error text) mentions "budget exceeded" is labelled BUDGET_EXCEEDED. Both labels are failure states and stated plainly, so this is not unsafe.
- Fix: prefer a structured state (`budget_exceeded`) or a reason prefix that WP-06 controls, and match only `^BUDGET_EXCEEDED`.

**F11 NIT: VERIFIED test counts are what the test output printed, not proof that the tests passed.**
- Problem: the repo's own (untrusted) test code can print a fake summary line. The exit code shown next to it and the `TESTS FAILED` rule (which uses `returncode`) mitigate this.
- Fix: label the line "pytest summary as printed" and show "TESTS FAILED" whenever the exit code is non-zero (already done).

**F12 NIT: the stale stash on non-engine threads.**
- Where: `store.py:65`.
- Problem: `note_result` keeps a reference to the last raw result on any thread that calls `CheckedDispatcher` outside the engine (executive/tier3), until that thread's next `begin_capture`. This is harmless (the engine clears it first) but retains memory.
- Fix: `take_capture()` is fine. Optionally have `note_result` keep only the needed keys.

**F13 NIT (process):** the RESULT admits one edit was made through the Bash tool, against brief rule 2. The content looks fine. Recorded for the lead.

## Checks against the focus list

- **Migration safety:** OK. Idempotent `ALTER ... ADD COLUMN` per missing column, the new table uses IF NOT EXISTS, and an unmigrated DB reads (missing columns become NULL). Old 7-column inserts still work against a migrated DB. Tested (`test_old_database_gains_the_columns_and_keeps_its_rows`). Concurrency NIT in F9.
- **Evidence before raise:** OK. `_note_evidence` runs before `check_result`, in both `__call__` and `.recovery`, and never raises. A tool that raises has error text only (tested). `begin_capture` is called before the kill-switch check, so the halt path records no stale data.
- **Redaction:** tails are redacted before the cut and the failure mode is fail-closed (`[REDACTION FAILED: text withheld]`). The label is honest ("best-effort pattern redaction, not a guarantee"). Gaps: F1 (report path), F3 (argv), and keyring secrets, which are not in the env-literal pass. The kernel AuditLog still stores full unredacted stdout for successes; that is pre-existing and not printed by the report.
- **VERIFIED derived from DB; verify() not a tautology:** each VERIFIED line renders stored values. `verify()` uses the same renderer, so it catches DB-vs-saved-report drift and missions-DB-vs-audit disagreement (`cross_checks`, an independent store), not renderer bugs. The tamper tests (7 parametrised cases, the pre-render exit-code tamper, the audit tamper giving BROKEN, the patch hash) give it teeth. The coverage gap is F2.
- **MODEL-EXPLAINED separated:** OK. `> `-quoted, escaped by `prose()`, never tagged, and the test asserts it.
- **FAILED / BUDGET_EXCEEDED plain:** OK. Banner line plus bold sentence plus a DECIDE line. Tested, though budget is tested only through a synthetic mission row and injected usage.
- **AC7 would fail if the report lied:** yes, through the literal expected strings. The stand-ins are the tool bodies, the planner and WP-03's `capture_diff`. The kernel Runtime/MissionRunner/AuditLog/CheckedDispatcher are real.
- **Contracts:** `mission_steps` columns, `record_step_evidence`, `task_evidence(task_id) -> dict`, `render(task_id) -> str`, `verify(task_id) -> list[str]` and `python -m jarvis_platform.report <task_id>` all match. The extra keyword arguments (`sources=`, `save=`, `report=`) are additive. WP-03: `TaskWorkspace(**5 fields)` and `capture_diff -> {"stat","patch_path","head"}` match the BRIEF. WP-06: see F7. No CLI verb was added to `__main__.py` (correct per rule 8).
- **AUD-1211-022:** OK. `_preflight_label()` names the injected callable. Production (`_preflight is None`) still says "strict preflight passed". Tested.
- **Protected files:** none in `core/`, `security/` or `infrastructure/`. The commit cites Decision 39 and AUD-1211-011/-022.

## Test runs (from `01-CORE-ENGINE/`, `TMP`/`TEMP` = `D:\jarvis-work\m1\pt\rev-wp0708`)

| Command | Result |
|---|---|
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp0708\bt tests/platform/report tests/platform/daemon` | 95 passed, 0 failed |
| `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\rev-wp0708\bt2 tests/platform/brain tests/platform/api/test_api_contract_p7.py tests/platform/tools2/test_voice_phone_p4.py` | 99 passed, 0 failed |
| `python -I -c` probe of `evidence.store._command` (no files written) | confirmed the F3 gaps |

The full suite and Linux runs were not run, per the brief.

## Integration notes for the lead

1. **`mission/engine.py` `run()` step block (about lines 296-325)** is where WP-05 (halt watcher) and WP-06 (budget check) add their hooks.
   - Keep `_evidence.begin_capture()` immediately before the step's `try`.
   - Keep `take_capture()` / `record_step_evidence` immediately after `run_step`.
   - A WP-06 `BudgetExceeded` raised inside the `try` currently becomes `runner error: BudgetExceeded` with NO step row. The report then classifies the mission as BUDGET_EXCEEDED through the reason text. A structured `MissionState.BUDGET_EXCEEDED` would be cleaner (F10).
2. **`MissionStore.log_step`** gained keyword-only arguments. Positional callers are unaffected.
3. **WP-02 / WP-03** must pass `context={"task": {"task_id": <queue id>, "workspace": TaskWorkspace}}` into `engine.run`, from `daemon.py:377`. Then check planner-context serialisation (F8).
4. **WP-06:** wire `Sources(usage=...)` in `report.morning.main` (F7). Make the budget-exceeded state structured (F10).
5. **WP-05:** F4 (no diff capture after halt) interacts with `HaltWatcher.kill_all`.
6. **Thread-local hand-off:** this assumes dispatch runs on the engine thread. That holds today: `core/mission_runner.py` creates no threads. Anyone moving dispatch to a worker or sandbox thread must carry the stash along.
