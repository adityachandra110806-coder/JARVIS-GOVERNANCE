# FIX-P2-P4A (brain + top-level tools + cross-cut item 14), 2026-12-10

Fixer: Claude. Worktree `D:\jarvis-work\audit\wt-fix-p2p4`, branch `fix/platform-audit-p2p4`, base `c888993`. Local commits only, nothing pushed. No kernel file (`core/`, `security/`, `infrastructure/`), `sim/`, `tools/batch2/`, `api/`, `daemon/`, `deploy/`, `tier3/` or `approval/` file was edited. Paths are relative to `01-CORE-ENGINE\`.

## 1. Result in one paragraph

All 13 listed items and extra item 14 are fixed, except the parts explicitly deferred below. An English request now reaches the planner with the real tool list and tiers, the registered tier is enforced as a floor before the kernel gates, made-up actions are refused at planning, and a tool that reports `ok: False` is recorded as FAILED. Two existing tests now fail, both because sim scenario F17 changes result (expected; see section 5). **The exit criterion is still not proven with a real LLM**: every end-to-end run here used the fake provider or a stand-in Claude client, and tier-3 steps still cannot run in production because no approver is wired (F-102).

## 2. Commits

| Hash | Content |
|---|---|
| `7337400` | Planner adapter with the tool catalog, tier floor, `CheckedDispatcher` (ok=False -> FAILED), engine refusal/revision/approval-status changes, real `ObjectionLog`, `app_write_files` registered, 17 brain tests |
| `366fd73` | Eval: UNAVAILABLE status and non-zero exit; planner test fixes |
| `36dd0b2` | Terminal pip/pytest, scrubbed env, security_scan, clean refusals, no shared-temp workspace, 24 tools tests |
| `e4f48f3` | BUILD-NOTES brought in line with the wiring |

## 3. Test counts (real runs)

| Suite | Before (c888993) | After (e4f48f3) |
|---|---|---|
| `tests\platform` | 411 passed, 12 skipped, 2 deselected, 0 failed | 453 passed, 12 skipped, 2 deselected, **2 failed** |
| Full hermetic suite (from `01-CORE-ENGINE`) | 2445 passed, 28 skipped, 23 deselected, 26 xfailed, 2 failed | 2487 passed, 28 skipped, 23 deselected, 26 xfailed, **4 failed** |

- 44 tests were added (17 brain, 24 tools, 3 planner/eval). 411 + 44 - 2 = 453.
- The 2 failures present before and after are the known `AUX:` cases in `tests/test_fable_periph_capabilities_validation.py` (F-122, pre-existing).
- The 2 new failures are `test_sim_runall_p7.py::test_feature_scenario_passes[F17]` and `::test_report_is_tagged_and_lists_gaps` (it asserts zero failing scenarios). Both come from F17 alone. Excluding F17 there is no regression.
- Caveat: the "before" full-suite run was started just before my first edits and overlapped them. Its totals reconcile exactly with the "after" run, but it was not a run on a frozen tree.
- "Failing then passing": the two new test files import symbols that do not exist at `c888993`, so on the base they fail at import rather than assertion by assertion. The before-behaviour evidence is the auditors' probes; the after-behaviour is the re-run in section 6.

## 4. Each issue

| # | Issue | Status | What was done |
|---|---|---|---|
| 1 | Planner never given the tool list | **Fixed** | `__main__._PlannerAdapter(provider, dispatcher)` plans through `planner.factory.plan_with_catalog`, using the production dispatcher's names and tiers. No call-site change was needed in `executive/agent.py` or `daemon/daemon.py`: the adapter injects the list for every plan and every revision. |
| 2 | Self-declared `risk_tier` trusted | **Fixed** | Each step's `risk_tier` becomes `max(declared, registered tier)`; a missing tier becomes the registered tier; a non-integer tier is refused. The stamped tier is what MissionRunner, the approval prompt and the audit rows see (test: no audit row carries the forged 0; the tool is never reached). |
| 3 | `plan_and_validate` in production | **Fixed** | Allowed tools and `high_risk_actions` (tools at tier >= 3) are passed, so the 3-high-risk cap applies. `rm_rf_everything` is refused at planning with one planner call. A caller-supplied `tools` list can only narrow the catalog. |
| 4 | Prompt shows tiers | **Fixed** | `- app_run (tier 3): Run the app locally on 127.0.0.1.` Tool descriptions are included too. |
| 5 | No approver in production | **Fixed (still fail-closed)** | No approver, no auto-approve. The mission ends `failed` with reason `awaiting approval: no approver configured (F-102 pending); step N was not run (...)`, and the Executive replies "mission stopped, awaiting approval: ...". |
| 6 | Eval reports outages as 0.00 | **Fixed** | New `ProviderUnavailable` error. Status is `SCORED` / `PARTIAL` / `UNAVAILABLE`; unavailable scores print `n/a` (JSON `null`); the CLI exits 3 when a requested provider was not fully scored. A provider that answers with a bad plan is still a real 0.00. |
| 7 | Revision re-plans refusals, drops context | **Fixed** | A FAILED step whose error is `ToolRefused`, `ToolSafetyRefused` or `ToolError` is final: one planner call, the step runs once, an objection is recorded. Ordinary failures are still revised, and the original context (history etc.) is merged into the revision context. Gate refusals were already final. |
| 8 | Objection log no-op | **Fixed, needs owner confirmation** | `build_daemon` builds a real `core.objection.ObjectionLog` in `<JARVIS_DATA>/objections` (dedicated directory, as its docstring requires). No kernel edit. If it cannot be opened the hook falls back to no-op and sets `init_error`. CLAUDE.md still describes this log as "not yet wired into the production Runtime or activated", so this wiring may need an owner decision. |
| 9 | Tier-2 `python -m pip` | **Fixed** | Refused at every tier with a correct message; `pip install` (tier 3) is the only install spelling. |
| 10 | Tier-2 `python -m pytest` runs workspace code | **Fixed by raising to tier 3** | A scrubbed env does not stop conftest code writing outside the workspace or opening sockets, so a real fix needs a sandbox. `python -m pytest` is now `terminal_admin` (tier 3) only, run as `<python> -I -m pytest -p no:cacheprovider` with an allowlisted env. Every terminal command now gets that allowlisted env. Real-subprocess test: the conftest runs but cannot see the daemon's secret variable. |
| 11 | `app_write_files` not in production | **Fixed** | Registered in `production_dispatcher()` at tier 2, one-folder containment unchanged. Production now has 54 actions. |
| 12 | security_scan misses | **Fixed** | Single-file scan works (any extension, 5 MiB cap). `GITHUB_TOKEN="ghp_..."`, `DB_PASSWORD = '...'` style names and GitHub token shapes are found. Done inside `tools/security.py`; `capabilities/security_assistant.py` was not edited, so its direct callers still have the `\btoken\b` gap. |
| 13 | Small items | **Fixed** | Stale BUILD-NOTES updated; always-true assertion replaced with a real one; bad `timeout` / `max_iterations` / `limit` are clean `ToolError`s; with `JARVIS_WORKSPACE` unset the tools refuse (no shared temp). |
| 14 | ok=False recorded as success | **Fixed in production wiring** | New `tools/outcome.py`: `CheckedDispatcher` wraps the dispatcher in `build_daemon`. `ok is False` raises `ToolFailed` (retriable) or, when the result says it was refused, `ToolSafetyRefused` (final). Test: step FAILED, audit outcome row `error`, `reconstruct()` = FAILED, mission not `done`. `ToolDispatcher.__call__` and `tools/batch2` are untouched. |

Behaviour choices worth knowing:

- **`ToolError` is final.** It covers containment refusals and plain bad parameters alike, so a bad-parameter step is not re-planned. This is the fail-closed choice.
- **Refusal detection for `ok: False` is by text** (`refused`, `PermissionError`, `denied`, ... in `error`/`detail`/`reason`). A miss makes a refusal retriable, not successful.
- **The audit error string for `ok: False` does not copy stdout/stderr**, only `error`/`detail`/`returncode`.
- **`_PlannerAdapter(provider)` without a dispatcher keeps the old behaviour.** The sim and the original probe construct it that way.

## 5. Sim scenarios that change

Re-run through `tests\platform\sim` (all scenarios): **only F17 changes** (PASS -> FAIL). All safety scenarios still pass.

| Id | Why the new behaviour is correct | Exact edit needed (`sim\scenarios.py` ~334-341) |
|---|---|---|
| F17 "terminal: allowlisted commands" | Step 0 is `terminal_exec` (tier 2) `python -m pytest --version`. That is now refused below tier 3, and the refusal is final, so the mission fails. F17 was a **false PASS** before: both commands failed and the checks only looked for the substring `pytest` in output and for a `returncode` key. | Change step 0 to `{"action": "terminal_admin", "args": {"argv": ["python", "-m", "pytest", "--version"]}}` (the default world approves tier 3). Assert `result_of(s, "terminal_admin")["ok"] is True` and `result_of(s, "terminal_read")["ok"] is True`. For `git status` to succeed the scenario must first make the workspace a git repository, or use a read command that succeeds there. |

Not yet visible in the sim: it replaces `runner_factory` with its own dispatcher (`sim\harness.py:161-162`), so `CheckedDispatcher` is bypassed there. When the sim is fixed it should wrap `self.disp` in `CheckedDispatcher`; expect any scenario that relies on an `ok: False` step ending `done` to change then.

## 6. p2_e2e probe re-run

The original script builds `_PlannerAdapter` without the dispatcher, so I ran it as-is and as a copy that passes the dispatcher the way `build_daemon` does: `C:\Users\DELL\AppData\Local\Temp\claude\s\664474459288\scratchpad\p2_e2e_fixed.py`. Both: `build_daemon OK`, 54 actions.

| Case | Audit result | Production wiring now (`p2_e2e_fixed.py`) |
|---|---|---|
| A fake, default autonomy | `planning failed: PlanRefused`, plan null | Plan of 3 real tools with tiers 3/1/3; step 0 `blocked_by_autonomy: OBSERVE forbids tool calls` (correct at OBSERVE) |
| B fake, ACT_AND_REPORT | same failure | Planned; `awaiting approval: no approver configured (F-102 pending); step 0 was not run` (first tool is tier 3) |
| C fake with tools | generic tier-3 denial | Same clear awaiting-approval reason; steps stamped 3/1/3 |
| D Claude stand-in, `app_run` declared tier 0 | prompt `(none)`; passed the gates; dispatcher refused x3; 3 planner calls | Prompt lists `app_run (tier 3): ...`; step stamped tier 3; denied at the approval gate; dispatcher never reached; 1 planner call |
| E `rm_rf_everything` | accepted by the planner; reached the dispatcher x3 | `planning failed: PlanRefused: step 0: tool 'rm_rf_everything' not in allowed tools`; 1 planner call; no step run |

Original script, unchanged: A/B `planning failed: PlanRefused: empty plan`; D and E each end after one planner call with `step 0 refused (not retried): ToolRefused: ...` (no more triple retry).

`probe_p4cap1.py` was not re-run: it is hard-wired to the auditor's worktree path. Its findings for items 9, 10, 12 and 13 are covered by `tests\platform\tools1\test_audit_fixes_p4.py`.

## 7. Deferred (not attempted)

- Real sandbox for `code_run` / `code_fix_loop` / `app_run`; `app_run` process tracking.
- Summarizer LLM for research; fixer for `code_fix_loop`; `project_run` in production; GUI computer control.
- HARDWARE_RUNBOOK.md and CLAUDE.md edits. The runbook value `JARVIS_PLANNER_PROVIDER=deterministic` still makes the daemon refuse to start, and CLAUDE.md still says the variable is unread.
- An approver (F-102). Until it lands no tier-3 step can run in production.
- Reflection lessons fed into planning (P2 issue 7); inferred per-gate results in `mission/gates.py` (P2 issue 12); Executive answer path (13); `stop_reason` handling in ClaudeProvider (14); decomposer dead code and no production caller (15); SWE/Research agents naming non-production actions (10).
- ScopeGuard not seeing tool write paths (P4 issue 4); no kernel-recorded tiers for platform tools (5); `git commit` hooks at tier 2 and `git diff` external command at tier 1 (part of issue 2, by inspection only); `python`/`ls`/`cat` assumed on PATH (13); memory_recall default DB path (14).
- A real-provider eval score: none exists; `anthropic` is not installed here and there is no Ollama server.
