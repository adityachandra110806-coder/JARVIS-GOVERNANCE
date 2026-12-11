# Agent 2: platform layer audit (jarvis_platform, 8-PR integration merge)

Auditor: agent-2 (read-only). Date: 2026-12-10.
Tree: `D:\jarvis-work\audit-1211\merge8` at detached `a1b85e5` ("audit-trial merge PR#84"; PRs #82,#86,#81,#87,#85,#80,#83,#84).
Path prefix: unless stated otherwise, `P/` = `01-CORE-ENGINE\jarvis_platform\`, `K/` = `01-CORE-ENGINE\` (kernel), `DEP/` = repo-root `deploy\`.
Evidence: everything below is E1 (code inspected) unless marked E0 (a claim I have not checked) or UNVERIFIED. I ran no tests, sims or daemons. The only commands I ran were side-effect-free `python -c` imports (the tool catalog listing) and read-only git.

---

## 1. Summary

- **What exists.** The platform is a real, coherent orchestration layer of about 9.5k lines. `build_daemon()` (`P/__main__.py:99-143`) wires these together: the kernel `Runtime`, `MissionEngine`, the kernel `MissionRunner` (all five H0 gates, called for real and not reimplemented), a durable SQLite queue, SQLite mission/memory/reflection/schedule stores, an in-memory bus, and a scoped `ToolDispatcher` with 57 tools.
- **Gate integration is genuine.** `P/mission/gates.py` only labels which gate refused, based on MissionRunner's reason prefixes (`gates.py:1-13, 23-35`). Every step goes through `core.mission_runner.MissionRunner.run_step` (`__main__.py:129`, `engine.py:274`).
- **Blocker 1 (CONFIRMED, E1): the production daemon cannot start on Windows.** Strict preflight has no bypass. Its blockers include `executable configuration: FD_EXEC_UNAVAILABLE` (`K/security/exec_verify.py:46-48`, which is POSIX only) and "kill switch / scope guard is advisory" (`K/core/bootstrap.py:353-362`). Only the sim waives these, in-process (`P/sim/harness.py:28-43, 160`). On Linux the daemon also needs root-verifiable `JARVIS_CODEX_BIN` and `JARVIS_SYSTEMCTL_BIN` executables (`bootstrap.py:200-201, 312-318`).
- **Blocker 2 (CONFIRMED): there is no way to submit a task to the daemon's queue.** `MissionQueue.enqueue` (`P/daemon/queue.py:57`) has no production caller, no CLI verb and no API route. The only task path is `POST /api/chat`, which runs the whole mission synchronously inside the HTTP request thread and bypasses the queue (`P/api/server.py:307-323`, `P/executive/agent.py:129-154`).
- **Blocker 3 (CONFIRMED): an unattended run can never run tests.** `python -m pytest`, `app_test` and `code_run` are tier 3. No approver is wired (`__main__.py:126-131`), so every tier-3 step is DENIED. The default autonomy is OBSERVE, which blocks every tool (`K/core/autonomy.py:44, 97, 168`). No operator CLI exists to raise it, and the API refuses to raise it (`server.py:423-424`).
- **Night Shift gaps (CONFIRMED by grep, E1).** There is no repo isolation (worktree/copy/branch), no container sandbox, no BudgetGuard (wall-clock, tokens, cost), no child-process termination on halt, and no Morning Report.
- **Evidence that does exist.** Successful tool results, including stdout and returncode, are written to kernel audit OUTCOME rows. Failures keep only `returncode=N`; stdout/stderr are deliberately dropped (`P/tools/outcome.py:76-88`). Mission steps are not linked to their audit correlation ids (`P/mission/engine.py:138-145, 282`).
- **Reusable for Night Shift:** daemon loop + queue + state, MissionEngine, CheckedDispatcher/outcome classification, ToolDispatcher scope model, terminal allowlist pattern, path containment, plan_with_catalog tier floors, API skeleton (token, localhost-only, halt).
- **Defer/not relevant:** tier3 build/coordination/ops, batch2 tools (voice, smart-home, WhatsApp, sync, vision), ambient, graph, the PG/Redis/MinIO compose stack, and the Linux approval broker (vision §7.3 defers the remote approval bridge).
- **Level reached.** L-d (wired into production) for daemon/engine/gates/dispatcher. L-e (user-operable) is NOT reached on Windows. L-f (deployable) is not reached: the unit files themselves say "NOT AUTHORIZED" (`DEP/systemd/jarvis-platform.service:1-2`).

---

## 2. Entry points and exact run commands

All commands run from `D:\jarvis-work\audit-1211\merge8\01-CORE-ENGINE` (the kernel packages `core`, `security` and `capabilities` must be importable).

| Command | Source | What it does | Exit codes |
|---|---|---|---|
| `python -m jarvis_platform` (= `status`) | `P/__main__.py:181-201` | Prints `$JARVIS_DATA/daemon_state.json`, or `{"phase":"not running"}` | 0 running/api-only; 1 not running/other; 2 refused; 3 halted (`:167-178`) |
| `python -m jarvis_platform daemon [--api]` | `:213-220` | `build_daemon()` then `run()`: signal handlers, `start()` (halt check + strict preflight + crash recovery), then tick every 1 s. `--api` serves the HTTP API in a thread of the same process and keeps idling after a halt | 0; 1 exception; 2 preflight refused; 3 halted at start; 64 usage; 78 config |
| `python -m jarvis_platform once` | `:221-225` | `start()`, one `tick()`, `stop()`, prints the tick JSON | same |
| `python -m jarvis_platform api` | `:206-208` -> `P/api/server.py:610-627` | Standalone API with its own `build_daemon()`. Runs the same preflight via `authorize_missions()`. If refused it still serves status/halt, and chat answers 503. Separate process, so the in-memory bus does NOT see a daemon's events | 0 |
| `python -m jarvis_platform.sim run-all [--report f.md] [--json f.json] [--only ids] [--workdir d]` | `P/sim/__main__.py`, `P/sim/runner.py` main | Boots the production wiring on temp dirs. Simulated pieces: planner (scripted), approver (`SimOperator`), outside services, and a **waived** preflight. Autonomy forced to ACT_AND_REPORT (`harness.py:95,163`) | 0 if no FAIL else 1 |
| `python -m jarvis_platform.eval [--providers fake,claude,ollama] [--out dir] [--suite f]` | `P/eval/__main__.py`, `P/eval/harness.py:94-115` | Plan-validity scoring of providers on `eval/suites.json` (3 toy tasks). No execution | 0; 2 unknown provider; 3 a provider not fully scored |
| Approval broker | `P/approval/server.py` (library class `BrokerServer`, no `__main__`) | Unix socket, Linux only (`:26-27, 48-49`). There is no CLI to start it | n/a |
| `python -m core.bootstrap preflight|status` | `K/core/bootstrap.py:397-449` | Kernel go/no-go. Shows the same blockers the daemon will refuse on | 1 on construction failure |

Unknown flags are refused, and `--no-strict` is explicitly refused (`__main__.py:185-191`). There is no subcommand to enqueue, cancel or requeue a task, to raise autonomy, or to clear a halt.

### Configuration (environment variables actually read)

- **Planner** (`P/planner/factory.py:11-22`, `__main__.py:153-164`):
  - `JARVIS_PLANNER_PROVIDER` is **required**: `claude | ollama | fake`. Unset or unknown means exit 78 before anything starts. The runbook value `deterministic` gives exit 78 (`DEP/env/jarvis-platform.env.example:5-8`).
  - `claude`: `JARVIS_CLAUDE_MODEL` (default `claude-sonnet-5-5`, `providers.py:123`). Key comes from `ANTHROPIC_API_KEY`, else keyring/`JARVIS_SECRET_ANTHROPIC_API_KEY` (`providers.py:133-141`, `P/infra/secrets.py`). A missing SDK or key is not detected at start: the provider is built lazily, so each mission fails at planning with `planning failed: ProviderUnavailable` (`engine.py:236-241`). On this host the `anthropic` package is **not installed** (checked with `importlib.util.find_spec`).
  - `ollama`: `JARVIS_OLLAMA_MODEL` (default `llama3.1`), `JARVIS_OLLAMA_URL` (default `http://127.0.0.1:11434`), 120 s timeout. Unreachable means the same `ProviderUnavailable` at plan time.
  - `fake`: offline, deterministic (`providers.py:101-116`). See defect D9.
- **Kernel** (`K/core/bootstrap.py:186-204, 273-277`): `JARVIS_HOME` (default `/srv/jarvis`), `JARVIS_DATA`, `JARVIS_APP`, `JARVIS_WORKSPACE` (must be a strict subtree of APP, `:370-374`), `JARVIS_HALT_FILE` (default `/etc/jarvis/HALT`), `JARVIS_SAFETY_DB`, `JARVIS_AUTONOMY_DB`, `JARVIS_AUDIT_DB` (absolute path), `JARVIS_CODEX_BIN`, `JARVIS_SYSTEMCTL_BIN`, `JARVIS_AUTORECOVER_SERVICES`, `JARVIS_BLAST_WIDTH`, `JARVIS_BLAST_TOTAL`.
- **Platform:**
  - `JARVIS_OBJECTION_LOG` (default ON; `0/off` disables, `__main__.py:61-84`)
  - `JARVIS_API_PORT` (default 8765)
  - `JARVIS_API_BIND_LAN` (any non-0 value means refusal, `server.py:564-572`)
  - `JARVIS_APPROVAL_SOCKET` and `JARVIS_APPROVAL_OPERATOR_SOCKET` (POSIX only, `server.py:151-164`)
  - `JARVIS_OPS_SYSTEMD` and `JARVIS_OPS_DOCKER` (`P/ops_wiring.py:33-34`)
- **Unused by production:** `P/infra/config.py` `Settings.from_env` (`JARVIS_PG_DSN`, `JARVIS_REDIS_URL`, `JARVIS_MINIO_*`, `JARVIS_LOG_LEVEL`) has no caller in `jarvis_platform` (grep).
- **Data files** created under `$JARVIS_DATA` (`__main__.py:121-133`, `server.py:27-45`): `platform_memory.db`, `platform_queue.db`, `platform_reflection.db`, `platform_missions.db`, `platform_schedule.db`, `objections/`, `daemon_state.json`, `initiative_cooldowns.json`, `api_token` (mode 0600; on Windows the mode is advisory).
- **Deploy:**
  - `DEP/systemd/jarvis-platform.service` runs `/srv/jarvis/venv/bin/python -m jarvis_platform daemon --api` with `EnvironmentFile=/etc/jarvis/jarvis.env` plus optional `/etc/jarvis/jarvis-platform.env`, and `RestartPreventExitStatus=2 3 64 78`. The header says "NOT AUTHORIZED for deployment: F-093/F-094".
  - `01-CORE-ENGINE\deploy\systemd\jarvis.service` still has the placeholder `ExecStart=... python -m main`.
  - `DEP/compose/docker-compose.yml` starts postgres/redis/minio/prometheus/grafana, which nothing in `build_daemon` uses.
  - `DEP/wsl/` bootstraps a WSL venv, which is a plausible Linux host path on the Windows laptop (UNVERIFIED).

---

## 3. HTTP route table (`P/api/server.py`)

- **Bind:** `127.0.0.1:8765` (`:18, 564-572`). LAN bind is refused outright.
- **Auth:** header `X-Jarvis-Token`, compared with `hmac.compare_digest`. It fails closed when the configured token is shorter than 32 characters (`:222-229`). The token comes from `$JARVIS_DATA/api_token`, created on first run.
- **Request handling:** body limit 64 KiB (`:20, 240`). CORS is allowed only for tauri/localhost origins (`:23-24`). Every `/api/*` route requires the token; the check happens before routing (`:272-276`).

| Method | Path | Auth | Behaviour |
|---|---|---|---|
| GET | `/phone[/...]` | **none** | Static files from repo `apps/phone` if that directory exists (`:270-271, 504-527`). Path-contained via realpath/commonpath |
| OPTIONS | any | none | 204 + CORS (`:255-259`) |
| GET | `/api/state` | token | Daemon phase, halted, missions_blocked, preflight_blockers, objection_log, autonomy, current mission, queue counts/head, notices (`:350-364`) |
| GET | `/api/missions` | token | All missions from MissionStore (`:366-376`) |
| GET | `/api/missions/{id}` | token | Mission + steps + per-gate results (`:378-391`) |
| GET | `/api/audit?limit=1..500` | token | Raw kernel `audit_log` rows, without payload_json (`:392-398`) |
| GET | `/api/autonomy` | token | Current level |
| GET | `/api/approvals` | token | Broker LIST/SHOW if configured. On Windows it always returns `{"approvals":[],"broker":false}` (`:431-443`) |
| GET | `/api/memory?q=` | token | Searches all memory types in namespace `executive` (`:400-413`) |
| GET | `/api/events` | token | SSE stream of bus events `mission.*`, `gate.*`, `notice.*`, `schedule.due`, `initiative.notice` (`:22, 464-501`) |
| POST | `/api/chat` `{"message"}` | token | 503 if `mission_refusal()` is set (not started, halted, stopped). Otherwise `ExecutiveAgent.handle`: a heuristic verb classifier turns imperative text into a mission, which is **created and run to completion synchronously in this request** (`:307-323`) |
| POST | `/api/autonomy` `{"level"}` | token | Lowering only. Raising returns 403 "operator path not built" (`:415-429`) |
| POST | `/api/halt` | token | `kill_switch.trip(...)`. Persistent; no un-halt endpoint (`:326-328`) |
| POST | `/api/approvals/{id}` | token | Never decides. 409 "broker required", or 501 + STATUS (`:445-461`) |

There is no route to enqueue a task, cancel a mission or queue item, requeue, list the queue, or fetch tool outputs or diffs.

---

## 4. Subpackage inventory

Status key: REAL = does real work in production wiring; LIB = real code but not wired into `build_daemon`; SIM = simulation/test-only; STUB = placeholder. Wiring: "BD" = constructed or reached by `build_daemon()` or `production_dispatcher()`. The test directories are under `K/tests/platform/`.

| Subpackage | What it is | Status | Wired | Tests | Night Shift verdict |
|---|---|---|---|---|---|
| `__main__.py` | CLI, `build_daemon`, planner adapter, objection hook | REAL | entry | `daemon/`, `brain/test_review_fixes_1210.py` | REUSE WITH FIXES (add submit/cancel/report verbs; dev-host mode decision) |
| `daemon/` | `JarvisDaemon` loop, `MissionQueue` (SQLite), `DaemonState` snapshot, `InitiativeEngine` (deadline/stall/anomaly notices), `Identity` | REAL | BD | `daemon/test_daemon_p3.py`, `test_daemon_lifecycle_fix.py`, `test_wiring_p5.py`, `test_objection_log_visibility.py` | REUSE WITH FIXES (L1 core) |
| `mission/` | `MissionEngine` state machine + `MissionStore` (SQLite); `gates.py` labels gates from runner reasons; objection hook | REAL; calls the kernel MissionRunner | BD | `brain/test_mission_engine_p2.py`, `test_real_runner_p2.py`, `test_audit_fixes_p2.py` | REUSE WITH FIXES (persist correlation ids/results; wall-clock budget) |
| `planner/` | providers `claude`/`ollama`/`fake`; `plan_with_catalog` (tool catalog, tier floor, plan_safety caps); `decomposer` | REAL (decomposer LIB: no caller) | BD | `planner/test_planner_p2.py` | REUSE WITH FIXES (token/cost capture; budget) |
| `tools/` | `ToolDispatcher` (scoped principal), `CheckedDispatcher`, `terminal`, `code`, `app_builder`, `deploy`, `documents`, `research`, `security`, `projects`, `memory_recall`, `_common` containment + best-effort isolation | REAL | BD | `tools1/*`, `core/test_dispatcher_scopes_p1.py` | terminal/_common/outcome/dispatcher: REUSE WITH FIXES; app_builder/deploy/documents: NOT RELEVANT |
| `tools/batch2/` | scheduling, self_improve, smarthome, sync, vision, voice, whatsapp | REAL code; mostly unconfigured in BD (only scheduling is configured, `__main__.py:132-134`) | BD (catalog) | `tools2/*` | DEFER (§7.3), except scheduling (possible later) |
| `tier3/ops` | learning, communication, infrastructure, CTO report | REAL, configured by `ops_wiring.py` | BD | `tier3ops/*` | DEFER (cto.report is adjacent to the Morning Report but is not run evidence) |
| `tier3/build` | NL to app pipeline, build agents, `app_write_files`, digest-bound `app_test_bound`/`deploy_local_bound` | tools REAL in BD; pipeline/agents LIB | partial | `tier3build/*` | DEFER (app builder); the tree_digest approval-binding idea is reusable |
| `tier3/coordination.py` | multi-agent coordinator over the bus | LIB | no | `tier3build/test_coordination_p5.py` | DEFER (multi-agent) |
| `agents/` | `BaseAgent`, `SDKAgent`, `SoftwareEngineeringAgent`, `ResearchAgent` | LIB. `SoftwareEngineeringAgent` uses actions `read_file`/`write_file`/`run_python` (`agents/software_engineering.py:13`) that are **not** in the production catalog | no | `brain/test_executive_agents_p2.py` | NOT RELEVANT as-is |
| `executive/` | chat persona, heuristic mission classifier, memory of turns | REAL (API only) | via `build_api_context` | `brain/test_executive_agents_p2.py` | REUSE WITH FIXES (should enqueue, not run inline) |
| `api/` | localhost HTTP + SSE | REAL | `daemon --api`, `api` | `api/*` (5 files) | REUSE WITH FIXES (submit/cancel/report routes) |
| `approval/` | F-102 Unix-socket broker, store, protocol, client | LIB, Linux only, no decision verb | read-only hooks only | `approval/*` | DEFER for Night Shift v1; needed later for tier-3 |
| `bus/` | `InMemoryBus` (BD), `RedisBus` (LIB) | REAL / LIB | BD (memory) | `core/test_bus_p1.py` | REUSE AS-IS (memory bus) |
| `memory/` | 6 memory types; `SQLiteMemory` (BD) with hash embedder; `pg_store` LIB | REAL / LIB | BD | `core/test_memory_graph_world_p1.py` | REUSE AS-IS (task history); cross-project memory DEFER |
| `reflection/` | outcome to allowlisted strategy lessons | REAL, but lessons never reach the planner (no `lessons_block` passed: `daemon.py:324`, `executive/agent.py:141`) | BD | `brain/test_reflection_p2.py` | DEFER |
| `registry/`, `permissions/` | tier-floored tool registry; Principal scopes | REAL | BD (via dispatcher) | `core/test_registry_permissions_p1.py` | REUSE AS-IS |
| `world/` | world entity model from bus | REAL, empty in practice | BD | p1 tests | NOT RELEVANT |
| `graph/` | SQLite/PG graph stores | LIB, orphaned | no | p1 tests | NOT RELEVANT |
| `ambient/` | light/voice/notify presence backends | LIB, orphaned | no | `ambient/test_ambient_p3.py` | DEFER |
| `infra/` | `Settings`, health, metrics, logging, secrets | `secrets` used by providers; rest orphaned | partial | `infra/test_infra_p1.py` | secrets REUSE; rest NOT RELEVANT |
| `eval/` | planner-validity harness | REAL standalone | no | via planner tests | NOT RELEVANT for v1 (later for R1-R4) |
| `sim/` | in-process world with simulated planner, approver, services and preflight waiver | SIM | no | `sim/test_sim_*` | test asset only. Its pass count (E0 "41/41") does **not** show production operability |

Production tool catalog (from `production_dispatcher()`; tier and scopes): 57 actions. The ones relevant to Night Shift:

| Tool | Tier | What it can do |
|---|---|---|
| `terminal_read` | 1 | ls, pwd, cat, echo, git status/log/diff |
| `terminal_exec` | 2 | pip list/show, git add/commit, mkdir, touch |
| `terminal_admin` | 3 | git push, pip install, `python -m pytest`, systemctl |
| `code_write` | 1 | syntax check only |
| `code_run`, `code_fix_loop` | 3 | run model-authored code |
| `app_write_files` | 2 | write files into a scaffolded app dir |
| `memory_recall` | 0 | read memory |
| `cto.report` | 1 | CTO markdown report |

**There is no general file read/edit/patch tool for a repo.** `cat` is tier 1. Writes are possible only into `app_scaffold` dirs.

---

## 5. End-to-end trace, with break points

1. **User submits a task.**
   - CLI: no submit verb exists. **BREAK B1.**
   - API: `POST /api/chat` -> `ExecutiveAgent.handle` (`executive/agent.py:110-127`). A heuristic regex decides "mission" (`:25-26, 46-51`). The mission runs inline (`:141`), so no queue is involved.
   - Queue: `MissionQueue.enqueue` exists (`daemon/queue.py:57`) but nothing in production calls it (grep: only `sim/scenarios.py:511`).
2. **Daemon pickup.** `JarvisDaemon.tick` -> `queue.claim_next` -> `_run_item` -> `engine.create` + `engine.run` (`daemon.py:263-269, 316-346`). The halt check runs per tick (`:257-262`). This path is reachable only for items inserted directly into `platform_queue.db`.
3. **Daemon start.** `start()` -> `_check_start` -> `rt.preflight()` with no bypass (`daemon.py:138-157, 194-216`). On Windows this refuses (D1). **BREAK B0 (host).**
4. **Planner.** `_PlannerAdapter.plan` -> `plan_with_catalog`, using the real dispatcher catalog and tier floors (`__main__.py:48-53`, `factory.py:50-86`), then `validate_plan_graph` (`engine.py:236-237`).
   - Providers: claude (SDK not installed here, so `ProviderUnavailable`), ollama (needs a local server), fake (offline).
   - Nothing records usage or cost (`providers.py:145-154` discards `resp.usage`).
5. **Mission engine.** States CREATED -> PLANNED -> RUNNING -> REVISING -> DONE|FAILED (`engine.py:43-61`).
   - `kill_switch.assert_running` runs before every step (`:272-274`).
   - Gate refusals are final. Safety refusals and "outcome unknown" results are final.
   - Ordinary FAILED steps are re-planned, at most `max_retries=2` (`:171, 312-335`).
6. **Gates.** `runner.run_step` = `K/core/mission_runner.py:847`, the real kernel:
   - kill switch
   - recovery deny list
   - autonomy on the effective tier (`:985-1013`)
   - scope (`:1015-1030`)
   - tier-3 human approval: no approver means DENIED "no approver configured; absence is not consent" (`:1704-1715`)
   - idempotency ledger
   - audit INTENT/AUTHORIZATION/OUTCOME (`:1380-1385, 1462, 1483`)
   
   `P/mission/gates.py` only labels the result (`gates.py:40-66`). **BREAK B2:** the default autonomy OBSERVE blocks every tool (`autonomy.py:97, 168-169`), and no operator CLI exists to raise it.
7. **Execution.** `CheckedDispatcher(ToolDispatcher)` (`__main__.py:119`):
   - Scope check against the bound `DAEMON_SCOPES` (`dispatcher.py:19-31, 99-122`).
   - The tool runs in-process; subprocess via `run_cmd` (`tools/_common.py:147-170`).
   - Workspace containment uses `security.path_containment` (`_common.py:41-93`).
   - "Isolation" is a scrubbed environment plus POSIX rlimits, and only for `code_*` / `app_test` (`_common.py:96-140`). Terminal commands get only a scrubbed environment (`terminal.py:43-47, 102`).
   - **BREAK B3:** test execution is tier 3 and gets DENIED with no approver.
8. **Persistence.**
   - MissionStore keeps state, plan, and per step: idx, step_id, status, reason, gates (`engine.py:85-164`).
   - Audit log keeps the OUTCOME payload with the full tool result on success (`K/core/audit_log.py` `record_outcome`).
   - Memory gets an EPISODIC "goal/state/ok" line, chat path only (`executive/agent.py:151-152`).
   - Reflection gets strategy outcomes.
   - **BREAK B4:** mission steps do not store the audit correlation id or the result (`engine.py:282`), and failure stdout/stderr is dropped (`outcome.py:76-88`).
9. **Reporting.** Chat reply text, `/api/missions/{id}`, `/api/audit`, SSE. **BREAK B5:** no Morning Report builder, no git-diff capture, no summary of commands run.

---

## 6. Night Shift capability table

### Vision §7.1 L1-L6

| Item | Status | Found where | Missing |
|---|---|---|---|
| L1 local daemon entry (accepts task, lifecycle, state) | **PARTIAL** (L-a..L-d; not L-e on Windows) | Lifecycle, signals, halt latch, crash recovery of queue rows to INTERRUPTED (`daemon.py:194-216, 357-376`); durable queue (`queue.py`); JSON state snapshot + `status` (`state.py:72-77`, `__main__.py:192-201`); API | Task submission (B1); Windows start (D1); mission-level recovery of chat-run missions (D11); cancel |
| L2 approved repo preparation (isolated copy/branch, original protected) | **NOT IMPLEMENTED** | Only: a single `JARVIS_WORKSPACE` root with path containment (`_common.py:24-93`); `app_test` copies the app to scratch before running (`app_builder.py:61-76`) | Approved-repo list; worktree/clone/branch creation; original-tree immutability check |
| L3 container sandbox | **NOT IMPLEMENTED** | Code says so itself: "NOT A FULL SANDBOX ... Real containment ... is not built" (`_common.py:96-100`, `code.py:3-8`). Windows gets no limits (`_common.py:123-126`). systemd hardening in the unit (`DEP/systemd/jarvis-platform.service`, Linux only, undeployed). Docker is not on this host's PATH (`where.exe`) | Any container/VM backend; network isolation; mounts; validation list §7.2 |
| L4 external BudgetGuard | **NOT IMPLEMENTED** | Fragments only: per-command timeouts (terminal ≤120 s `terminal.py:40,50-54`; code ≤60 s `code.py:42-46`); plan caps 25 steps / 3 high-risk (`core.plan_safety`); `max_retries=2` revisions (`engine.py:171`); Claude `max_tokens=2048` per call (`providers.py:122`) | Mission wall-clock, total retries, token/cost metering, termination at limit, enforcement outside the model loop |
| L5 KillSwitch (user/external stop, child processes, controller failure) | **PARTIAL** | Halt checked at start, every tick, before every step (`daemon.py:141-145, 257-262`; `engine.py:272-274`); `/api/halt` trips (`server.py:326-328`); sticky latch, operator-only resume (`daemon.py:112-123, 218-226`); chat refused after halt (`server.py:544-552`); systemd `ExecStartPre` HALT refusal | Termination of an in-flight subprocess or its children (D5); `app_run` Popen survives everything (`app_builder.py:89-91`); no watchdog for controller failure outside systemd |
| L6 evidence-backed Morning Report | **NOT IMPLEMENTED** | Raw evidence: audit OUTCOME rows (success results incl. returncode/stdout), MissionStore steps + gate results, `/api/missions/{id}`; `cto.report` (repo/cost markdown, `tier3/ops/cto.py`) is not run evidence | Report generator; git diff capture; command/test list; budget used; verified vs model-explained labelling; mission-to-audit join (D10) |

### Vision §9 AC1-AC8

| AC | Status | Notes |
|---|---|---|
| AC1 daemon starts, accepts task, shuts down | **FAIL on Windows / UNVERIFIED on Linux** | Start refused on Windows (D1). There is no task acceptance path except chat (D2). Shutdown: SIGINT/SIGTERM sets a stop event; an in-flight mission runs to completion first (`daemon.py:228-229, 263-269`) |
| AC2 isolation: no access outside approved env | **PARTIAL (app-level only)** | Path containment for file tools and terminal path arguments (`terminal.py:62-72`, best effort, "short-option cluster not detected"). Spawned code can read anything the daemon user can read (`_common.py:96-100`). See D8 (git config/hooks) |
| AC3 git safety: original tree unchanged | **NOT IMPLEMENTED** | No isolated copy. `terminal_exec git commit` acts directly in the workspace (`terminal.py:29-32`) |
| AC4 ≥1 real task completes in sandbox | **NOT MET** | No sandbox. Unattended, only tier ≤2 tools can run, so no test execution |
| AC5 budget stops execution | **NOT IMPLEMENTED** | See L4 |
| AC6 KillSwitch stops work incl. children | **PARTIAL** | Between-step only; no child kill (D5) |
| AC7 report matches exit codes + diffs | **NOT IMPLEMENTED** | Exit codes exist in audit (success payload; failure as `returncode=N` in the error); no diffs |
| AC8 7 consecutive useful nights | **NOT MET** | Prerequisites missing |

---

## 7. Defects

### CONFIRMED (E1, from reading code)

**D1. The production daemon cannot start on Windows; on Linux it needs Codex and systemctl binaries.**
- Evidence:
  - Strict preflight with no bypass (`P/__main__.py:99-100`, `P/daemon/daemon.py:51-54, 146-157`).
  - The kernel adds blockers for `executable configuration` (`K/core/bootstrap.py:312-318, 353-354`). `ExecutableBinding._open` raises `FD_EXEC_UNAVAILABLE` whenever `os.name != "posix"` (`K/security/exec_verify.py:46-48`), and for any non-absolute or unset path (`:49-52`).
  - The kill-switch binding uses `O_DIRECTORY`/`O_NOFOLLOW`/`dir_fd`/`geteuid` (`K/core/safety_binding.py:262-275, 378-393`).
  - The sim must waive exactly these blockers to boot (`P/sim/harness.py:28-43, 155-160`).
- Impact: L1/AC1 is impossible on the owner's Windows laptop. On Linux, a Codex binary is a hard start dependency even though the platform never uses it.
- Fix: owner decision on either (a) running on a Linux host (VM/WSL, cf. `DEP/wsl/`), or (b) an explicit, audited, labelled "ADVISORY dev host" mode (vision PO3 asks for this kind of labelling). Make the codex/systemctl binding required only when a dispatcher that uses them is wired.

**D2. No task-submission path into the queue.**
- Evidence: `enqueue` has no production caller (`daemon/queue.py:57`; grep). There is no CLI verb (`__main__.py:186`) and no API route (`server.py:285-332`). Chat runs missions inline in the HTTP thread (`server.py:319`, `executive/agent.py:141`).
- Impact: the daemon loop is idle in production. Chat missions bypass the queue, so they get no INTERRUPTED recovery and no priority, and they block the HTTP client for the whole mission.
- Fix: add a `submit` CLI verb and `POST /api/tasks` that only call `enqueue`. Have the executive enqueue instead of running inline.

**D3. Tier-3 steps can never run: no approver is wired, and the broker is Linux-only with no decision verb.**
- Evidence: `__main__.py:126-131`. pytest is tier 3 (`tools/terminal.py:33-35, 111`); `code_run`/`code_fix_loop`/`app_test` are tier 3 (`code.py:83-86`, `app_builder.py:97-100`). The approval POST is always non-2xx (`server.py:445-461`). Broker: `approval/server.py:1-4, 26-27, 48-49`.
- Impact: Night Shift cannot "run approved tests" (§4.3) unattended. Missions end `awaiting approval: no approver configured (F-102 pending)` (`engine.py:341-346`).
- Fix: for v1, a sandboxed test runner whose tier is justified by the container (L3) plus a pre-approved policy. That needs an owner decision; the kernel says tier 3 is never unattended.

**D4. Default autonomy is OBSERVE, which blocks every tool, and there is no operator path to raise it.**
- Evidence: `K/core/autonomy.py:44, 54, 89-97, 168-169`. The API refuses raises (`server.py:423-424`). There is no CLI; only an in-process `set_level(..., operator=True)` (the sim does this, `harness.py:163`). Tier 2 needs ACT_AND_REPORT (`autonomy.py:65-66`, "ACT_AND_REPORT stops at Tier 2").
- Impact: with a fresh data dir, every mission fails at step 0 with `blocked_by_autonomy`.
- Fix: an operator-only CLI (`python -m core.autonomy raise --level ...` run as the operator account), audited.

**D5. Halt does not terminate running work or child processes.**
- Evidence:
  - The kill switch is checked only between steps (`engine.py:272-274`; runner re-check before dispatch).
  - `run_cmd` uses `subprocess.run(..., timeout)`, which kills only the direct child. On POSIX the isolate path calls `setsid`, but the process group is never killed (`_common.py:139, 147-170`). Windows has no job object.
  - `app_run` starts a detached `Popen` that is never tracked (`app_builder.py:79-91`).
  - Daemon stop waits for the in-flight mission.
- Impact: AC6 and vision G8 ("children", "survives controller failure") are not met.
- Fix: a process supervisor (POSIX process group / Windows Job Object; ideally the container) that the halt path kills; track `app_run` pids.

**D6. No BudgetGuard.**
- Evidence: no wall-clock or token/cost code (grep for `usage|budget|deadline|wall` in `P/` finds only plan caps and initiative deadlines). Claude usage is discarded (`providers.py:145-154`).
- Impact: L4/AC5/G7/R4 are not met.
- Fix: an external guard around `MissionEngine.run` (deadline + retry/step counters + metered provider wrapper), enforced in the controller rather than by the model.

**D7. No repo isolation.**
- Evidence: one shared workspace root (`_common.py:32-47`); no worktree/clone code (grep). `git add`/`git commit` run in place (`terminal.py:29-32`).
- Impact: L2/AC3 are not met.
- Fix: a "prepare approved repo" step that clones or creates a worktree into a per-mission workspace subdir, and records the original HEAD and status hash for the AC3 check.

**D9. The env example misdescribes the `fake` provider.**
- Claim: `DEP/env/jarvis-platform.env.example:10-11` says fake means "every mission ends 'planning failed'".
- Code: `FakeProvider` plans the first 3 catalog tools in sorted order (`providers.py:110-116`, with `factory.py:70-74` passing the catalog as `tools`). In production these are `app_run`, `app_scaffold`, `app_test`, which form a valid plan. The mission therefore fails at step 0 at a **gate**: `blocked_by_autonomy` at OBSERVE, or DENIED "no approver" at ACT_AND_REPORT. It does not fail at planning.
- Impact: the operator is misled about what a "healthy" fake run looks like.
- Fix: correct the doc, or make the fake provider plan zero steps. Runtime confirmation: recipe R5.

**D10. Morning-report evidence is not joinable.**
- Evidence: `MissionStore.log_step` stores no `correlation_id` or result (`engine.py:138-145`; call at `:282`), although `StepOutcome` carries both (`K/core/mission_runner.py:614-623`). Failure stdout/stderr is deliberately excluded (`outcome.py:76-88`).
- Impact: a Morning Report cannot cite exact command output per step without heuristic audit joins. Test-failure output is lost.
- Fix: persist `correlation_id`, plus a bounded or redacted result/stderr artifact per step (file under `JARVIS_DATA/evidence/`, hash in the store).

**D11. Chat-run missions left RUNNING or REVISING at a crash are never reconciled, and cancel is unreachable.**
- Evidence: `start()` only interrupts queue rows (`daemon.py:203-205`). MissionStore has no recovery. `MissionEngine.cancel` (`engine.py:245-249`) and `MissionQueue.cancel` (`queue.py:98-103`) have no API/CLI caller.
- Impact: NS9 ("user can inspect/stop/reject") is limited to a global HALT.
- Fix: recovery sweep at start, plus cancel routes.

**D12. Several catalog tools are unconfigured in production, and reflection lessons are never used.**
- Evidence: `project_run` refuses with "no Mission Engine configured" (`tools/projects.py:18-19`; `build_daemon` never calls `projects.configure`). The `code_fix_loop` fixer is `None` (`code.py:20, 74-75`). `lessons_block` is never put in the planner context (`daemon.py:324`, `executive/agent.py:141`; `providers.py:157` reads it).
- Impact: the planner is offered tools that always fail, which wastes the retry budget. The reflection loop is open.
- Fix: drop unconfigured tools from the catalog at build time, or configure them.

**D13. Infrastructure scope creep and orphans.**
- Evidence: `infra/config.py` `Settings`, `graph/`, `bus/redis_bus.py`, `memory/pg_store.py`, `ambient/` and the compose stack are not used by `build_daemon` (grep). `P/requirements.txt` lists psycopg, redis, minio, prometheus_client, pgvector, playwright, faster-whisper and others.
- Impact: install surface and maintenance cost with no Night Shift value.
- Fix: split requirements into a core set (stdlib + optional anthropic) and an extras set.

**D14. The terminal allowlist assumes POSIX programs.**
- Evidence: `ls`, `pwd`, `cat`, `echo`, `touch`, `mkdir` (`terminal.py:25-32`) are not executables on Windows. `subprocess.run` raises `FileNotFoundError`, which is not a `ToolError` and therefore not caught by `CheckedDispatcher` (`outcome.py:121-128`). It becomes a retriable FAILED and triggers re-planning.
- Impact: minor on Linux. On Windows, wasted revisions.
- Fix: map `FileNotFoundError` to a refusal, or provide per-OS tables.

### SUSPECTED (by reading; not run)

**D8. Git in the workspace can execute workspace-controlled code at tier 1/2.**
- `terminal_read` allows `git status`/`log`/`diff` (tier 1) and `terminal_exec` allows `git commit` (tier 2), run with cwd = workspace and an inherited PATH (`terminal.py:25-32, 97-102`).
- Git honours repo-local configuration and hooks, for example `core.fsmonitor`, diff/textconv drivers, and `.git/hooks/pre-commit`. A repo placed in the workspace could therefore run arbitrary commands at tier 1/2.
- This is the same reasoning the module uses to raise pytest to tier 3 (`terminal.py:6-10`).
- Not exercised. I deliberately did not build an exploit.
- Fix: run git with a hardened config (`-c core.hooksPath=` pointing at an empty directory, `-c core.fsmonitor=false`, `GIT_CONFIG_NOSYSTEM=1`, no external diff), or treat git as tier 3 until a container exists.

**D15. `daemon --api` serves chat in the API thread while the daemon thread ticks.** Concurrent missions are possible (one from chat, one from the queue once D2 is fixed). Kernel stores use thread-local connections (`K/core/audit_log.py:174-190`) and platform stores use RLocks, so this is probably safe. Concurrency is unbounded, though, which matters for vision G7 "parallel" limits. UNVERIFIED.

**D16. The documented systemd path is internally inconsistent.** `01-CORE-ENGINE\deploy\systemd\jarvis.service` has `ExecStart ... python -m main` as a placeholder, while `DEP/systemd/jarvis-platform.service` runs `jarvis_platform daemon --api`. The runbook's `JARVIS_PLANNER_PROVIDER=deterministic` produces exit 78 unless the override env file is installed (documented at `DEP/systemd/jarvis-platform.service:12-15`). Informational.

---

## 8. Runtime test recipes for the lead

Common setup (fresh PowerShell). Each recipe uses its own throwaway directory, because a trip writes a persistent halt into its data dir.

```powershell
$CE = 'D:\jarvis-work\audit-1211\merge8\01-CORE-ENGINE'
function New-JarvisEnv([string]$name) {
  $d = "D:\jarvis-work\audit-1211\data\$name"
  New-Item -ItemType Directory -Force "$d\app\workspace","$d\app\core","$d\data","$d\halt" | Out-Null
  Set-Content -Encoding ascii "$d\app\core\safety.py" "# stand-in governance file"   # as sim/harness.py:117-119
  $env:JARVIS_HOME=$d; $env:JARVIS_APP="$d\app"; $env:JARVIS_WORKSPACE="$d\app\workspace"
  $env:JARVIS_DATA="$d\data"; $env:JARVIS_HALT_FILE="$d\halt\HALT"
  $env:JARVIS_SAFETY_DB="$d\data\jarvis_safety.db"; $env:JARVIS_AUTONOMY_DB="$d\data\jarvis_autonomy.db"
  $env:JARVIS_AUDIT_DB="$d\data\jarvis_audit.db"; $env:JARVIS_AUTORECOVER_SERVICES=''
  $env:JARVIS_PLANNER_PROVIDER='fake'; $env:PYTHONDONTWRITEBYTECODE='1'
  return $d
}
Set-Location $CE
```

**R1. CLI argument and config refusals (no data needed).**
```powershell
$env:JARVIS_PLANNER_PROVIDER=''; python -m jarvis_platform once; $LASTEXITCODE        # expect "config error: JARVIS_PLANNER_PROVIDER is unset..." / 78
$env:JARVIS_PLANNER_PROVIDER='deterministic'; python -m jarvis_platform once; $LASTEXITCODE   # 78
python -m jarvis_platform bogus; $LASTEXITCODE                                         # usage / 64
python -m jarvis_platform daemon --no-strict; $LASTEXITCODE                            # "refused: --no-strict was removed" + usage / 64
```

**R2. The production daemon on Windows is refused by strict preflight (checks D1).**
```powershell
$d = New-JarvisEnv 'r2'
python -m core.bootstrap preflight                    # expect BLOCKERS incl. "executable configuration: FD_EXEC_UNAVAILABLE", "kill switch is advisory", "scope guard is advisory"
python -m jarvis_platform once; $LASTEXITCODE         # expect "refused: preflight blockers: ..." / 2
python -m jarvis_platform status; $LASTEXITCODE       # snapshot phase "refused" / 2
```
Record the full blocker list. Any blocker *beyond* the three host-OS prefixes waived by `sim_preflight` is a new finding.

**R3. Standalone API: auth, refusal and halt (checks D2, §3).**
```powershell
$d = New-JarvisEnv 'r3'
$p = Start-Process python -ArgumentList '-m','jarvis_platform','api' -WorkingDirectory $CE -PassThru -NoNewWindow -RedirectStandardOutput "$d\api.out"
Start-Sleep 3; Get-Content "$d\api.out"               # expect "refused: preflight blockers: ..." and "jarvis api on 127.0.0.1:8765"
$tok = (Get-Content "$d\data\api_token").Trim(); $h = @{ 'X-Jarvis-Token' = $tok }
try { Invoke-RestMethod http://127.0.0.1:8765/api/state } catch { $_.Exception.Response.StatusCode }   # 401 Unauthorized
Invoke-RestMethod -Headers $h http://127.0.0.1:8765/api/state | ConvertTo-Json -Depth 5                 # daemon "refused", missions_blocked text, preflight_blockers list, autonomy OBSERVE
try { Invoke-RestMethod -Method Post -Headers $h -ContentType 'application/json' -Body '{"message":"fix the failing tests"}' http://127.0.0.1:8765/api/chat } catch { $_.Exception.Response.StatusCode }  # 503
try { Invoke-RestMethod -Method Post -Headers $h -ContentType 'application/json' -Body '{"level":"ACT_AND_REPORT"}' http://127.0.0.1:8765/api/autonomy } catch { $_.Exception.Response.StatusCode }   # 403
try { Invoke-RestMethod -Method Post -Headers $h http://127.0.0.1:8765/api/tasks } catch { $_.Exception.Response.StatusCode }   # 404 (no submit route)
Invoke-RestMethod -Method Post -Headers $h http://127.0.0.1:8765/api/halt              # {"halted": true}
Stop-Process -Id $p.Id
python -m jarvis_platform once; $LASTEXITCODE         # expect "refused: kill switch is halted..." / 3
```

**R4. In-process chain queue -> planner -> MissionRunner gates -> real subprocess -> audit, with a TEST-ONLY preflight waiver (checks B2/B3/B4, D3, D10).** Save as `D:\jarvis-work\audit-1211\data\r4.py` and run `python -I D:\jarvis-work\audit-1211\data\r4.py D:\jarvis-work\audit-1211\data\r4` from any directory. It sets `sys.path` itself.
```python
import json, os, subprocess, sys
CE = r"D:\jarvis-work\audit-1211\merge8\01-CORE-ENGINE"; sys.path.insert(0, CE)
d = sys.argv[1]; app = os.path.join(d, "app"); ws = os.path.join(app, "workspace"); data = os.path.join(d, "data")
for p in (os.path.join(app, "core"), ws, data, os.path.join(d, "halt")): os.makedirs(p, exist_ok=True)
open(os.path.join(app, "core", "safety.py"), "w").write("# stand-in\n")
os.environ.update({"JARVIS_HOME": d, "JARVIS_APP": app, "JARVIS_WORKSPACE": ws, "JARVIS_DATA": data,
  "JARVIS_HALT_FILE": os.path.join(d, "halt", "HALT"), "JARVIS_SAFETY_DB": os.path.join(data, "jarvis_safety.db"),
  "JARVIS_AUTONOMY_DB": os.path.join(data, "jarvis_autonomy.db"), "JARVIS_AUDIT_DB": os.path.join(data, "jarvis_audit.db"),
  "JARVIS_AUTORECOVER_SERVICES": "", "JARVIS_PLANNER_PROVIDER": "fake"})
subprocess.run(["git", "init", "-q", ws], check=True)
from core.autonomy import AutonomyLevel
from jarvis_platform.__main__ import build_daemon, _PlannerAdapter
from jarvis_platform.planner.providers import FakeProvider
from jarvis_platform.sim.harness import sim_preflight          # TEST-ONLY waiver of the 3 host-OS blockers
dmn = build_daemon()
dmn._preflight = lambda: sim_preflight(dmn.rt)
if os.environ.get("R4_KEEP_OBSERVE") != "1":
    dmn.rt.autonomy.set_level(AutonomyLevel.ACT_AND_REPORT, by="audit-operator", operator=True)
if os.environ.get("R4_DEFAULT_FAKE") != "1":
    plan = {"goal": "probe", "steps": [
        {"step_id": "s0", "action": "terminal_read", "args": {"argv": ["git", "status"]}},
        {"step_id": "s1", "action": "terminal_admin", "args": {"argv": ["python", "-m", "pytest", "-q"]}}]}
    dmn.engine.planner = _PlannerAdapter(FakeProvider(plan=plan), dmn.engine.planner.dispatcher)
dmn.start()
qid = dmn.queue.enqueue("night shift probe")
res = dmn.tick(); print("TICK", json.dumps(res, default=str))
mid = res["ran"][0]["mission_id"]; rec = dmn.engine.store.get(mid)
print("MISSION", rec.state.value, "|", rec.reason); print("STEPS", dmn.engine.store.steps(mid))
print("QUEUE", dmn.queue.get(qid).state, dmn.queue.get(qid).reason)
for r in dmn.rt.audit.conn.execute("SELECT seq,phase,tool,decision,substr(reason,1,120),substr(payload_json,1,200) FROM audit_log ORDER BY seq"): print("AUDIT", r)
dmn.stop()
```
Expected (my prediction, E1):
- s0 `dispatched`. An audit OUTCOME row with payload `{"result": {"ok": true, "returncode": 0, "stdout": "On branch ..."}}`.
- s1 `denied`, reason starting "tier 3 approval refused: no approver configured; absence is not consent".
- MISSION `failed` with reason starting `awaiting approval: no approver configured (F-102 pending); step 1 was not run`. QUEUE `FAILED`.
- STEPS rows contain **no correlation id** (D10).

**R5. Variants of R4 (checks D4, D9).**
- `$env:R4_KEEP_OBSERVE='1'` with a new dir `r5a`: expect s0 `blocked`, `blocked_by_autonomy: OBSERVE forbids tool calls (terminal_read)`.
- `$env:R4_DEFAULT_FAKE='1'` (unset `R4_KEEP_OBSERVE`) with dir `r5b`: expect the plan to be `app_run, app_scaffold, app_test`; step 0 `app_run` denied for no approver; the mission does NOT end "planning failed". This contradicts `DEP/env/jarvis-platform.env.example:10-11`.

**R6. Halt during or after a step does not kill a child process (checks D5).** In R4, replace the plan with:
- step 0: `app_scaffold` with `{"name":"probeapp","description":"x"}`
- step 1: `app_run` with `{"name":"probeapp","port":8799}`

and give the runner an approver by adding, after `build_daemon()`:
```python
from core.idempotency import IdempotencyLedger; from core.mission_runner import MissionRunner, ledger_path
from jarvis_platform.sim.harness import SimOperator
dmn.engine.runner_factory = lambda mid: MissionRunner(dmn.rt, mid, dmn.engine.planner.dispatcher, ledger=IdempotencyLedger(ledger_path(dmn.rt)), approver=SimOperator("approve"))
```
After `tick()`, call `dmn.rt.kill_switch.trip("audit r6", by="audit")` and then `dmn.tick()`. In PowerShell: `Get-NetTCPConnection -LocalPort 8799 -State Listen` should still list a listener (the child survived the halt). Clean up with `Stop-Process -Id (Get-NetTCPConnection -LocalPort 8799 -State Listen).OwningProcess`. This only demonstrates that nothing tracks children; it is not an escape.

**R7. Sim and eval (for completeness; they do not show production operability).**
```powershell
python -m jarvis_platform.sim run-all --report D:\jarvis-work\audit-1211\data\sim.md --workdir D:\jarvis-work\audit-1211\data\simw; $LASTEXITCODE
python -m jarvis_platform.eval --providers fake --out D:\jarvis-work\audit-1211\data\eval; $LASTEXITCODE          # expect 0, tool_correctness < 1.00
python -m jarvis_platform.eval --providers fake,claude --out D:\jarvis-work\audit-1211\data\eval2; $LASTEXITCODE  # expect 3, "NOT SCORED: claude is UNAVAILABLE" (anthropic SDK missing)
```
Check the sim report's `sim_waived_blockers` and confirm the approver is SIMULATED (`harness.py:46-56`).

---

## 9. Reusability verdicts for Night Shift (one line each)

- **REUSE AS-IS:** `bus/memory_bus`, `registry/`, `permissions/`, `memory/sqlite_store` (task history), `tools/outcome.py` (`CheckedDispatcher`), `mission/gates.py`, `security.path_containment` usage in `tools/_common.py`.
- **REUSE WITH FIXES:**
  - `__main__.py`: submit/cancel/report verbs; host-mode decision.
  - `daemon/`: mission recovery, cancel, concurrency bound.
  - `mission/engine.py`: correlation ids/evidence, wall-clock budget hook.
  - `planner/`: metered provider, budget.
  - `tools/terminal.py`: hardened git, Windows table, container execution backend.
  - `tools/dispatcher.py`: drop unconfigured tools.
  - `api/server.py`: task routes, report route.
  - `executive/`: enqueue instead of running inline.
- **NOT RELEVANT:** `graph/`, `world/`, `infra/{config,health,metrics,logging_setup}`, `agents/` (as-is), `tools/{app_builder,deploy,documents,security}`, `eval/` (until R1-R4 routing work).
- **DEFER (vision §7.3):** `approval/` (remote approval bridge), `tier3/coordination` + `agents/sdk` (multi-agent), `tier3/build` (app builder), `tools/batch2/*` (voice, smart-home, WhatsApp, sync, vision), `ambient/`, `reflection/` cross-session lessons, `tier3/ops`, `bus/redis_bus`, `memory/pg_store`, the compose stack.

*End of report. Status: complete for the assigned scope. Nothing was executed except side-effect-free introspection.*
