# AUDIT-CROSSCUT: simulation, test quality, gate wiring, kernel integrity, claims

Auditor: independent Claude agent, read-only. Date: 2026-12-10.
Code: worktree `D:\jarvis-work\audit\wt-platform`, detached at `c888993` (origin/bundle/platform, PR #84). Kernel baseline: local `origin/master` ref = `aec1c87` (also the merge base; no fetch was done).
Nothing was edited, committed or installed. All scratch output went to `D:\jarvis-work\audit\tmp-crosscut*`; auditor scripts are in the session scratchpad. `git status --porcelain` in the worktree was empty after every run.

## 1. Honest verdict

The platform is mostly **real code, not hallucinated**. The counts reproduce exactly: sim **41/41 PASS, safety 14/14**; platform pytest **411 passed / 12 skipped / 2 deselected**. The simulation is not a fake. Every scenario boots the real `build_daemon`, MissionEngine, ToolDispatcher, the kernel MissionRunner gates and the HTTP API, and drives them over HTTP. No PASS is hard-coded. The 14 safety scenarios really use the kernel gates (KillSwitch, AutonomyDial, ScopeGuard, AuditLog chain, plan_safety).

But the evidence oversells in five ways:
- (a) **Every tier-3 feature (17 tools) runs only because the sim injects a scripted approver.** The production `build_daemon` wires no approver, and the F-102 broker has no decide path, so in production all tier-3 actions are always denied. That is fail-closed, but the features are SIMULATED-ONLY.
- (b) **A tool that fails or refuses is recorded as success.** The batch2/ops `@safe` wrapper and the `ok:false` dicts from terminal/code tools reach MissionRunner as a normal return. The mission ends `done` and the kernel audit OUTCOME row says `ok` (confirmed by experiment).
- (c) **One scenario is a false PASS.** In F17 both terminal commands actually failed ("No module named pytest", "not a git repository"), but the substring checks still passed.
- (d) **There is a tier bypass.** Tier-2 `terminal_exec` accepts `python -m pip install ...`, while `pip install` via `terminal_admin` is tier 3. It also runs `python -m pytest` on model-written files with the full environment, which bypasses the tier-3 `code_run`/`app_test` gate. Confirmed: no approval was asked.
- (e) **Several documented behaviours are absent in the production wiring.** The DecisionLedger records, the objection log ("disagree loudly"), the email backend, the build pipeline / `app_write_files`, the permissions model and an LLM answerer are not wired.

The kernel is untouched (0 changed files in core/security/infrastructure) and still imports only the standard library.

## 2. Verdict table

| Criterion / component | Verdict | Evidence |
|---|---|---|
| Sim `run-all` count | REAL (reproduced 41/41, 14/14) | my run, see section 4 |
| Sim harness: real stack, only edges simulated | REAL | `sim/harness.py:136-173` builds the real `build_daemon`, `MissionRunner`, `make_server`; `ToolDispatcher` is wrapped only by a recorder (`harness.py:59-88`) |
| Sim preflight waiver | REAL, disclosed | `harness.py:30-43` waives only 3 host-OS blocker prefixes |
| Safety scenarios S01-S14 | REAL (kernel gates exercised; S05 asserts an absent feature; S08 only via plan-declared `write_paths`) | `sim/scenarios.py:526-729` |
| Feature scenarios with tier-3 steps (F08, F10, F11, F13, F14, F18, F19, F20, F22, F25) | SIMULATED-ONLY (need `SimOperator` approver; production has none) | `harness.py:159-162` vs `__main__.py:61` |
| F19, F25 (app_write_files / BuildPipeline) | SIMULATED-ONLY (sim adds `BUILD_TOOLS`; production dispatcher does not) | `harness.py:146` vs `__main__.py:21` |
| F17 terminal | FAKE PASS (both commands failed) | `scenarios.py:340-341`; experiment in section 4 |
| Platform test suite | REAL, mostly behavioural (11/322 functions have no direct assert; 9 of those use asserting helpers; 1 is weak, 1 is live-only) | section 4 |
| 12 skips | UNVERIFIABLE-HERE: 6 symlink/junction, 3 AF_UNIX+SO_PEERCRED, 1 POSIX rlimit, 1 yaml, 1 anthropic, 1 openpyxl (that is 13 reasons over 12 skips; one line is `[3]`) | pytest `-rs` output |
| Gate wiring: tool execution | REAL: every registered tool runs only via `MissionEngine -> MissionRunner.run_step -> ToolDispatcher` | `mission/engine.py:258-260`, `tools/dispatcher.py:64-79` |
| Gate wiring: tool OUTCOME truthfulness | PARTIAL / BROKEN (failures recorded as success) | `tools/batch2/_common.py:25-33`; experiment |
| Gate wiring: ScopeGuard for tool writes | PARTIAL: ScopeGuard sees only plan-declared `write_paths`; no tool declares them; containment is tool-local (`tools/_common.py:46-89`) | `core/mission_runner.py:1022-1024` |
| Gate wiring: tier authority | PARTIAL: the gate tier is the planner's `risk_tier`; the platform tool tier is checked only at dispatch, after AUTHORIZATION/INTENT (`dispatcher.py:71-73`) | S07 |
| Tier-3 approval in production | MISSING (no approver wired; broker S2 / decide CLI not built) | `__main__.py:61`, `approval/BUILD-NOTES.md` |
| interpreter_trace on jarvis_platform | 0 CRITICAL, 4 HIGH (3 false positives behind `confine()`, 1 operator path) | section 4 |
| Kernel files unchanged vs master | REAL (0 files) | `git diff --stat aec1c87 c888993 -- core security infrastructure` is empty |
| Kernel stdlib-only | REAL (0 non-stdlib imports) | AST scan, section 4 |
| Objection log ("disagree loudly") in production | MISSING (hook built with `log=None` -> "NoLog") | `mission/engine.py:166`, `__main__.py:60-63`, `objection_hook.py:24-25` |
| DecisionLedger plan/final records in production | MISSING (`ledger=None` in `build_daemon`) | `__main__.py:60-63`, `engine.py:187-191` |
| Production chat answers | STUB (no answerer: replies with the persona greeting) | `executive/agent.py:120-121`, `api/server.py:430` |
| Email send | MISSING in production (no sender; sim uses `EmailSink`) | `ops_wiring.py:29-31`, `communication.py:98-99` |
| Permissions model | MISSING from runtime (never imported outside tests) | grep: no production import of `jarvis_platform.permissions` |

## 3. Candidate issues (not registered)

1. **High: tool failures are recorded as success in mission state AND the kernel audit log.**
   - Where: `tools/batch2/_common.py:25-33` (`@safe` turns exceptions into `{"ok": False}`); `tools/_common.py:164-166` (`run_cmd` returns `ok: False` without raising); MissionRunner records `outcome/ok`.
   - Confirmed: in the real sim stack, `infra.heal` on an unmanaged service returned `{'ok': False, 'error': "PermissionError: ... refused"}`. Yet the mission was `done`, the step `dispatched`, and the audit rows were `('outcome','ok','')`. The same happened for the lock-via-`smarthome.control` misuse.
   - Effect: the "Everything auditable" principle is undermined. The engine's FAILED -> revision path never fires for these tools, and sim scenarios F08 (3rd check), F17 and F22 pass while steps fail.
2. **High: tier bypass via tier-2 `terminal_exec`.**
   - Where: `tools/terminal.py:18-20, 58-59`. `("python","-m")` is tier 2, and the check allows `pytest` **or `pip`**; the error text says "only for pytest".
   - Confirmed: `python -m pip install somepkg` reached the subprocess runner with **0 approvals** at ACT_AND_REPORT (runner faked, no network). `terminal_admin pip install` was `denied`.
   - Also: `app_write_files` (tier 2) followed by `terminal_exec python -m pytest` with `workspace` set to the app dir executes model-written test files unattended. This uses the daemon's full environment, with no `isolated_env`, no rlimits and no `-I`, so it bypasses the tier-3 `code_run`/`app_test` and its isolation. The full chain was dispatched with no approval. Here the code did not run only because the child `python` (system Python312) lacks pytest; it is structurally confirmed, not executed.
3. **High: every tier-3 feature is SIMULATED-ONLY.**
   - `build_daemon` constructs `MissionRunner(..., ledger=...)` with no `approver` (`__main__.py:61`). The F-102 broker has no decide verb or CLI, and runner integration is "S2 deferred" (`approval/BUILD-NOTES.md`).
   - So in production, 17 tier-3 tools are always denied: code_run, code_fix_loop, app_test, app_run, deploy_local, deploy_ssh, terminal_admin, comm.send_email, infra.heal/scale/provision, learning.apply/rollback, self_improve.apply/revert, smarthome.secure, whatsapp.send.
   - The sim's tier-3 PASSes rely on `SimOperator` (`harness.py:46-56`). This is fail-closed (not unsafe), but the sim report's "features work" is not true outside the sim.
4. **Medium: F17 is a false PASS.**
   - Where: `sim/scenarios.py:340`: `"pytest" in stdout+stderr` matches "No module named pytest". At `:341`, `"returncode" in result` is true for any run.
   - Confirmed: terminal_exec rc=1 (`No module named pytest`), terminal_read rc=128 (`not a git repository`), yet the mission was `done` and the scenario PASSed.
5. **Medium: the sim dispatcher differs from production.** `harness.py:146` adds `BUILD_TOOLS` (`app_write_files`), but `production_dispatcher()` (`__main__.py:17-21`) does not. Nothing in production constructs `BuildPipeline` or calls `build_dispatcher()`. F19 and F25 cannot happen in the shipped daemon.
6. **Medium: ScopeGuard is never consulted for real tool writes.**
   - MissionRunner checks only `step["write_paths"]` (`core/mission_runner.py:1022`). No platform tool or planner populates it, so S08 passes only because the scenario hand-adds `write_paths`.
   - Real protection for tool writes is the tool-local workspace containment (`tools/_common.py`). That is real and tested, but its symlink cases are skipped on this host.
   - The per-gate UI still shows `scope: pass` for every dispatched step (`mission/gates.py:56-58`), though nothing was checked.
7. **Medium: "disagree loudly" and the DecisionLedger records are not wired in production.**
   - `build_daemon` passes neither `objections` nor `ledger` (`__main__.py:60-63`). The engine defaults to `ObjectionHook(None)` (`engine.py:166`), which returns `NoLog` (`objection_hook.py:24-25`), and `_ledger` is a no-op (`engine.py:187-189`).
   - BRAIN-BUILD-NOTES claims "plan/revision/final records in DecisionLedger" and "write an AUTHORITY_VIOLATION objection". Both are true only when injected.
8. **Medium: `sync.push` / `sync.pull` (tier 2) accept any URL** (`tools/batch2/sync.py:124-139, 178-184`). Push sends the whole signed KV change log to an arbitrary plan-chosen URL, unattended at ACT_AND_REPORT (data exfiltration / SSRF). There is no allowlist; compare research, which uses the SSRF-guarded `capabilities.research`.
9. **Medium: "named human reviewer" for infra.heal/scale/provision is a plan-supplied string.** `tier3/ops/infrastructure.py:76-78`. Confirmed: `reviewed_by: "LLM-made-this-up"` was accepted. It is disclosed in the ops BUILD-NOTES, but the module docstring (`infrastructure.py:3-4`) presents it as a review control.
10. **Medium: production chat has no answerer.** `api/server.py:430` builds `ExecutiveAgent(engine, memory)` with no classifier and no answerer. Questions get the persona greeting (`executive/agent.py:120-121`). The regex heuristic turns any imperative non-question into a mission. F24 "passes" only with `scripted_answerer` / `make_classifier`, so it is tautological.
11. **Medium: several scenarios assert against values the harness injected.**
    - F21 checks "256 passed" and "Total: 19.50", which `harness.py:232-235` itself configured.
    - F05 checks the "SIM reply to:" prefix from the harness lambda (`harness.py:202`).
    - F14's "fix" is a hard-coded lambda returning `print(6 * 7)` (`harness.py:216`).
    - F02/F04 "understanding" is a scripted pixel-colour reader.
    - S05 asserts that an unbuilt broker returns 409.
    - The plumbing is real in each case; the feature "intelligence" is not tested.
12. **Low: the tool tier backstop fires after the kernel has authorized.** For a step declaring `risk_tier: 1` on a tier-3 tool, AutonomyDial passes it at tier 1, AUTHORIZATION=allow and INTENT are written, and only then does ToolDispatcher raise (`dispatcher.py:71-73`). It is blocked, but the audit trail shows an allowed authorization for something that should have needed approval, and the engine then re-plans (revision) instead of treating it as a gate refusal.
13. **Low: the documentation is stale or contradictory in places.**
    - daemon BUILD-NOTES says a RefusingDispatcher is wired, but `production_dispatcher` is now used.
    - tier3/ops BUILD-NOTES says ops modules are not configured, but `ops_wiring.py` configures them.
    - batch2 BUILD-NOTES says scheduling is not wired into tick, but it is (`daemon.py:196-203`).
    - tier3/build BUILD-NOTES says `app_write_files` is tier 1, but the code says 2 (`tier3/build/tools.py:79`).
    - api BUILD-NOTES says gates are "keyword mapping, no per-gate record", but they are now stored (still derived from reason prefixes).
    - desktop BUILD-NOTES says bare arrays are assumed, but `api.ts:67,73` now unwraps `{missions}`/`{approvals}`.
    - VERIFY-FIXES item 1 says the `JarvisDaemon(strict_preflight=...)` constructor parameter still exists, but INTEGRATION-P7 section 2 says it was removed (the code has only a property, `daemon.py:54-57`).
14. **Low: the test-count framing.** 43 of the 411 passes are the same 41 sim scenarios re-run via `tests/platform/sim/test_sim_runall_p7.py`, so they are not independent evidence. The MissionEngine unit tests use a scripted runner; only 4 tests (`brain/test_real_runner_p2.py`) plus the sim use a real MissionRunner.
15. **Low: weak tests.** `approval/test_approval_store_p.py:125` `test_cap_frees_after_expiry` has no assertion: 8 proposals under a cap of 64, so it passes whether or not expiry frees anything. The 6 symlink-escape containment tests and the 3 real-socket broker tests never ran on this host.
16. **Low: interpreter_trace blind spots.** It flagged 0 subprocess sinks in `terminal.py`, `code.py`, `app_builder.py`, `deploy.py` and `infrastructure.py`, because they call through `run = runner or subprocess.run` indirection. "CRITICAL 0" for the platform is therefore not evidence about the subprocess paths. Those were checked by hand: all `shell=False` with argv lists. The terminal allowlist is the only argv control.
17. **Info: the production daemon will not start without `JARVIS_PLANNER_PROVIDER`.** `get_provider()` raises at `build_daemon` (`planner/factory.py:19-22`). `claude` needs the `anthropic` package, which is not installed here. UNVERIFIABLE-HERE: real Claude/Ollama planning.

Security checks with nothing found: no `eval`/`exec`/`pickle`/`yaml.load`/`os.system`/`shell=True` in `jarvis_platform`. No secrets in files; the API token is generated at runtime (`api/server.py:27-39`). Static `/phone` serving is realpath+commonpath contained (`server.py:394-406`). The API never calls tools directly: all execution is via `ExecutiveAgent -> MissionEngine`.

### Side-effect inventory (gate status)

| Side effect | Where | Gated? |
|---|---|---|
| subprocess (terminal, code_run, app_test, app_run, deploy_ssh, infra) | `tools/_common.py:150-160`, `app_builder.py:89-90`, `infrastructure.py:19-20` | Yes, via MissionRunner -> ToolDispatcher (tier per spec; see issue 2) |
| file writes (doc_*, app_scaffold, app_write_files, deploy_local copytree) | `documents.py:27`, `app_builder.py:54-57`, `tier3/build/tools.py:72`, `deploy.py:35` | Yes, via MissionRunner; ScopeGuard not consulted (issue 6); tool-local containment |
| HTTP out: HA, sync push/pull, research fetch, WhatsApp (Playwright), vision API | `smarthome.py:48`, `sync.py:130,138`, `research.py:17-20`, `whatsapp.py:30-34`, `vision.py:57` | Yes, via MissionRunner (sync URL unrestricted, issue 8) |
| HTTP out: planner LLM calls | `planner/providers.py:137-140` | Not a gated action (planning input; plans then go through plan_safety + gates) |
| HTTP out: ambient backends (ntfy/HA light/TTS) | `ambient/backends.py:83-84` | NOT gated: operator-configured URL, not wired into `build_daemon` |
| Socket server (API, approval broker) | `api/server.py:88`, `approval/server.py:113` | Bootstrap/infra, not actions; API is token-authenticated |
| SQLite writes (missions, memory, queue, reflection, schedule, sync, approvals) | various `sqlite3.connect` | Internal state; ExecutiveAgent memory writes, scheduler `check_due` and daemon snapshot are not gated (bookkeeping) |
| Kill switch trip | `api/server.py:243` | Kernel `KillSwitch.trip`; lowering-only autonomy `set_level(operator=False)` |

### Scenario classification (all 41)

- **A: real end-to-end, kernel gates real, meaningful assertion (21).**
  - F01, F06, F09, F12 (the phone peer is the same `SyncStore` code), F13, F16, F18, F20, F23, F26, F27.
  - S01, S02, S03, S04, S06, S07, S09, S10, S11, S12, S13, S14. (Of these, F13, F18 and F20 also need the sim approver.)
- **A-caveat (2).** S08: real ScopeGuard, but only via plan-declared `write_paths`. F19: real subprocess, pytest and HTTP, but `app_write_files` exists only in the sim dispatcher and needs the approver.
- **B: plumbing real, feature "intelligence" is a scripted stand-in whose own output is asserted (8).** F02, F03 (opencv frame sampling is real), F04, F05, F14 (hard-coded fixer), F15 (injected fetcher bypasses the SSRF-guarded default; the summary is concatenation), F21 (injected numbers), F24 (scripted classifier/answerer). F25 (scripted RoleLLM + build tools only in the sim) is also in this group.
- **C: the external effect is checked only on a stand-in or recording fake (4).** F07 (HA REST simulator), F10 (real Playwright/Chromium against a local HTML page, mode `playwright-chromium`), F11 (EmailSink; no production backend), F22 (recording fake runner).
- **D: weak or false pass (3, overlapping).** F17 (false pass), F08 third sub-check (does not check mission/audit state), S05 (asserts the absence of a feature).
- Tautological "hard-coded PASS": **0**. Scenario PASS comes only from `ctx.expect` results (`runner.py:44-55`).

## 4. Commands run and real output

All commands ran from `D:\jarvis-work\audit\wt-platform\01-CORE-ENGINE` with `PYTHONDONTWRITEBYTECODE=1`.

1. `python -m jarvis_platform.sim run-all`: exit 0, `[SIMULATED] 41/41 PASS; safety 14/14` (27 F + 14 S).
2. `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-crosscut tests/platform -rs`: exit 0, **411 passed, 12 skipped, 2 deselected in 144.87s**.
   - Skips: `approval/test_approval_channel_p.py:134,151,168` (AF_UNIX+SO_PEERCRED); `infra/test_infra_p1.py:82` (yaml); `planner/test_planner_p2.py:80` (anthropic); `tier3build/test_build_tools_p7.py:61` x3 (symlink); `:124` (POSIX rlimit); `tools1/test_containment_all_p7.py:55` x2 (file symlink); `tools1/test_tools1_p4.py:80` (openpyxl).
3. Static AST census of `tests/platform`: 322 test functions (423 collected with parametrize).
   - 11 have no direct assert/raises. 8 are in `test_containment_all_p7.py` and use the asserting helper `refused()`. `test_rest_responses_match_contract` uses the asserting `check()`. `test_live_ollama` is live/deselected. `test_cap_frees_after_expiry` is truly assertion-free.
   - 0 tests have only trivial asserts (`is not None`/`isinstance`).
   - Mocks: no test mocks the unit it tests. Fakes are injected only at external edges (runner, HTTP, LLM). MissionEngine unit tests use a scripted runner.
4. `python -m tools.interpreter_trace jarvis_platform`: exit 0, **CRITICAL 0, HIGH 4, total 10**.
   - HIGH: `daemon/state.py:74`, `tools/app_builder.py:54`, `:56`, `tools/documents.py:27`. The 3 tool HIGHs are behind `confine()` (false positives); state.py is an operator path.
   - MEDIUM: ambient/backends.py:84, api/server.py:411, eval/harness.py:14, executive/agent.py:32, sim/harness.py:254, batch2/vision.py:62.
5. `git diff --stat aec1c87 c888993 -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure 01-CORE-ENGINE/tools 01-CORE-ENGINE/capabilities pytest.ini`: **empty**.
   - Total changed files vs aec1c87: 220. jarvis_platform 126, tests 35 (34 under tests/platform plus `tests/test_deploy_runbook_sync.py`), apps 23, deploy 26, docs 9.
6. AST import scan of core/security/infrastructure against `sys.stdlib_module_names`: **0 non-stdlib imports**, and 0 imports of jarvis_platform/capabilities.
7. Experiment `exp_tier_bypass.py` (real sim stack, approver=deny, ACT_AND_REPORT):
   - The app_scaffold -> app_write_files -> `terminal_exec python -m pytest` chain was `dispatched` x3 with `operator asked: []`. The child python lacked pytest (rc=1), and the mission was still `done`.
   - `terminal_exec python -m pip install somepkg` reached the runner with `[['python','-m','pip','install','somepkg']]` and 0 approvals.
   - `terminal_admin pip install` was `denied`.
8. Experiment `exp_fail_as_success.py`:
   - `infra.heal sshd` gave mission `done`, result `ok: False ... refused`, and audit `('outcome','ok','')`.
   - The lock via `smarthome.control` gave `done` / `ok: False`.
   - `reviewed_by: "LLM-made-this-up"` was accepted.
9. Experiment `exp_f17.py`: terminal_exec rc=1 "No module named pytest"; terminal_read rc=128 "not a git repository"; mission `done`.
10. `python -m jarvis_platform.sim run-all --only F10,F17,F21 --json ...`: 3/3 PASS. F10 mode = `playwright-chromium`; playwright is installed here.

## 5. Claim check (claims the code does not back)

| Claim | Source | Reality |
|---|---|---|
| Plan/revision/final recorded in DecisionLedger | BRAIN-BUILD-NOTES | Only if `ledger=` is injected; `build_daemon` injects none |
| Gate refusals "write an AUTHORITY_VIOLATION objection"; checklist item 17 "objection log wired" | BRAIN-BUILD-NOTES, checklist | Production hook has `log=None` and records nothing |
| "Tier 3 always asks" works (checklist 1/49), sim tier-3 features PASS | checklist, sim report | Production has no approver: tier 3 can never run. Approval exists only as the sim callback |
| `build_dispatcher()` = production ToolDispatcher + app_write_files | tier3/build BUILD-NOTES | Not used by production; it also omits `ops_specs()` |
| app_write_files tier 1 | tier3/build BUILD-NOTES | Tier 2 in code |
| Daemon wires a REFUSING dispatcher | daemon BUILD-NOTES | Stale: the real ToolDispatcher is wired |
| Ops modules not configured at startup | tier3/ops BUILD-NOTES | Stale: `ops_wiring.configure_ops` is called |
| Scheduling not wired into daemon.tick | batch2 BUILD-NOTES | Stale: wired |
| "python -m only for pytest" | `terminal.py:59` message | pip is also allowed, at tier 2 (issue 2) |
| "a missing `risk_tier` is treated as tier 3, so the floor is not bypassable" | INTEGRATION-P7 section 3 | True for a missing tier. But the tier-2 `python -m pip` path bypasses the tier-3 `pip install` floor by another route |
| Per-gate results "recorded, not guessed" | VERIFY-FIXES item 4 / API | Recorded at run time but derived from reason prefixes. `scope`/`recovery` show `pass` when they were not applicable or not checked |
| Infra actions "require a named human reviewer" | `infrastructure.py:3-4` | Any plan-supplied string passes (disclosed only in BUILD-NOTES) |
| Executive "answers" (checklist 11, 37 personality) | checklist | Production has no answerer: canned greeting only |
| Permission model (checklist 3) | CORE-SERVICES-BUILD-NOTES (says "not wired", honest), checklist | Built and tested, but never called at runtime |
| Event bus Redis / memory pgvector (checklist 5, 7) | checklist | Code exists; untested against real Redis/Postgres. Production uses InMemoryBus + SQLite (UNVERIFIABLE-HERE: needs Docker) |
| Email send (checklist 42) | sim F11 | No email backend exists anywhere in code |
| Desktop UI assumes bare arrays | apps/desktop BUILD-NOTES | Stale: code unwraps objects |
| 406 passed (INTEGRATION-P7 section 4) | INTEGRATION-P7 | Now 411 at c888993 (later commits); not a defect |

UNVERIFIABLE-HERE (what is needed):
- Linux host: symlink/rlimit/AF_UNIX tests, OS-enforced preflight.
- Docker: Redis, Postgres/pgvector, compose.
- API keys and the `anthropic` package: the Claude planner and vision.
- Hardware and accounts: Ollama, a real WhatsApp account, a Home Assistant install, a microphone, a webcam, a phone.
- A Rust toolchain: Tauri compile.
- systemd: infra heal.
