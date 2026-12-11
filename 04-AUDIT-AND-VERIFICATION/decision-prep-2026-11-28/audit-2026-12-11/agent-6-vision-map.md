# Agent 6: Vision v5.0 checklist mapped to code (first pass of the vision scorecard)

Auditor: agent 6 of 6 (read-only). Date: 2026-12-10.
Trees: SHIPPED = master `C:\Users\DELL\Downloads\jarvis-h0\01-CORE-ENGINE` @ aec1c87.
PENDING = 8-PR trial merge `D:\jarvis-work\audit-1211\merge8\01-CORE-ENGINE` @ a1b85e5 (adds `jarvis_platform/`, `deploy/`, root `deploy/`, `apps/desktop`, `apps/phone`, `core/safety_binding.py`, `core/f108_clock.py`, CI workflow).
Evidence level of this pass: E1 (code inspected). I ran no tests. Docstrings, BUILD-NOTES and `sim/LAST-RUN-REPORT.md` count only as E0 claims.
Path prefixes below: `S:` = SHIPPED tree, `P:` = PENDING tree, `jp/` = `P:jarvis_platform/`. A file:line in a P: path that also exists in S: means both trees have it.

Level key: L-a code exists, L-b implemented, L-c works on its own (unit tests), L-d works with the other parts (integrated wiring), L-e a user can operate it, L-f deployable.
Strictness rule: a module with no production caller is capped at L-c. A sim-only PASS counts as L-d "together, against stand-ins", never L-e.
Status key: C = COMPLETE, P = PARTIAL, NS = NOT STARTED, DEF = deferred by vision §7.3.

## 0. Ten facts that drive most rows

1. **There is no Night Shift.** I found no code for any of: BudgetGuard, Morning Report, `jarvis.policy.yaml`, a repo worktree or clone, a container sandbox, token or cost accounting, Scout/Surgeon routing. Searches covered budget, BudgetGuard, morning, night shift, policy.yaml, worktree, git clone, podman, input_tokens, usage, spend, scout and surgeon. Every hit was a different concept, such as `PlanBudget` for plan shape or BlastRadius for recovery rate.
2. **The PENDING tree has a real daemon.** `jp/daemon/daemon.py:31` JarvisDaemon does strict preflight (:138-157), audits its lifecycle to the kernel AuditLog (:85-103), latches on halt (:112-123), marks crash-left RUNNING items INTERRUPTED and does not re-run them (:203-205), and runs queued missions through MissionEngine, then MissionRunner, then the five gates (:316-346). CLI: `jp/__main__.py:181` `daemon [--api] | status | once | api`.
3. **No production path puts a task on the queue.** `MissionQueue.enqueue` (`jp/daemon/queue.py:57`) has exactly one caller: `jp/sim/scenarios.py:511`. There is no CLI or API verb to submit a task. The only intake is `/api/chat` (`jp/api/server.py:307`). It goes through `ExecutiveAgent.handle`, which runs the mission inline (`jp/executive/agent.py:129-141`) and never touches the background queue.
4. **No approver is wired.** Every tier-3 step is DENIED as "awaiting approval: no approver configured (F-102 pending)" (`jp/mission/engine.py:35,341-346`; `jp/__main__.py:126-127`). `POST /api/approvals/<id>` always returns non-2xx and never records a decision (`jp/api/server.py:444-460`). Running workspace code with `python -m pytest`, `code_run`/`app_test` and deploys are all tier 3, so in production they cannot run.
5. **There is no sandbox.** `jp/tools/_common.py:96-100` states it plainly: "NOT A FULL SANDBOX ... Real containment (namespaces/seccomp/containers) is not built." Isolation is a scratch temp dir, a scrubbed env, a dead proxy and POSIX rlimits (:109-140). A Job Object plus audit-hook containment exists only on the local branch `fix/p4-containment3` (`tools/containment.py`, `_containment_boot.py`), and it is self-labelled "NOT A SECURITY SANDBOX". The only design is `followups\proto-2026-12-09\audit-2026-12-10\OS-SANDBOX-DESIGN-1210.md`, and nothing in it is built.
6. **The KillSwitch blocks new work but does not kill running children.** It is checked before every step (`jp/mission/engine.py:272-278`) and inside `run_step`. A running subprocess dies only on its own per-command timeout. `subprocess.run(timeout=...)` kills the direct child only (`jp/tools/_common.py:164-167`; the same limit is admitted at `S:core/codex_cli_dispatcher.py:46-47`). Controller-failure coverage is deploy-only: `P:deploy/cp0708/jarvis-death-check` and `10-cp0708-interlock.conf` (OnFailure), at L-b.
7. **The H0 gates are the most mature part.** All five are wired through `S:core/mission_runner.py:646 MissionRunner.run_step` (:847), used by `S:core/route_entrypoint.py:530`. PENDING also routes the daemon through them. Gate B on the VM is the owner's official PASS (memory note). That is still not a Night Shift deployment.
8. **Model providers.** `jp/planner/factory.py:11` has `PROVIDERS = {claude, ollama, fake}`. `ClaudeProvider` (`jp/planner/providers.py:119`) reads `JARVIS_CLAUDE_MODEL`, default `claude-sonnet-5-5`, with the key from env or keyring (`jp/infra/secrets.py`). It records no token usage and no cost. SHIPPED has only `S:core/codex_cli_dispatcher.py`, which is Codex and banned by the owner rule.
9. **The capabilities layer is broad and shallow.** SHIPPED `capabilities/*` are 2026-08-21 "MMI" modules, several of which are named gaps (no mic, no vision key, no hub, no WhatsApp session). PENDING `jp/tools/batch2/*` and `jp/tier3/*` add lazily imported real backends. Every one of the 41 sim scenarios is labelled SIMULATED (`jp/sim/LAST-RUN-REPORT.md:3`).
10. **A deploy unit points at a missing module.** `P:01-CORE-ENGINE/deploy/systemd/jarvis.service:25` runs `python -m main`, and no `main` module exists. The real unit is root `P:deploy/systemd/jarvis-platform.service:23` (`python -m jarvis_platform daemon --api`).

## 1. Core principles P1-P11

| ID | Candidate implementation | SHIPPED | PENDING | Status (S / P) | Max level | Missing for next level |
|---|---|---|---|---|---|---|
| P1 local-first | SQLite everywhere (`S:core/*`); `jp/planner/providers.py:162` OllamaProvider (localhost:11434); API bound to 127.0.0.1, LAN bind refused (`jp/api/server.py:18,564-571`) | SQLite only | + Ollama, local API | P / P | L-c (Ollama never run against a live model here) | Live Ollama E2 run; local-model path in the build pipeline |
| P2 persistent memory | `S:capabilities/product_memory.py` (MMI); `jp/memory/base.py:14` six MemoryTypes, `sqlite_store.py`; `jp/daemon/identity.py` recall at start | MMI only | wired in `build_daemon` (`jp/__main__.py:121`) | P / P | L-d (P) | Cross-project memory (DEF); provenance; consolidation |
| P3 provider independence | `jp/planner/factory.py:11-22` | Codex dispatcher only | claude/ollama/fake | NS / P | L-c | No routing, no fallback, no live test of either real provider |
| P4 user-controlled authority | `S:core/autonomy.py:73` AutonomyDial, operator-only raise (:15,102); `/api/autonomy` POST; daemon `resume(operator=True)` (`jp/daemon/daemon.py:218`) | dial | dial + API | P / P | L-d | No operator approval channel (fact 4) |
| P5 risk-based approval | Tiers in `S:core/tool_registry.py`; approver injection `S:core/mission_runner.py:235,660`; broker client `jp/approval/*`; broker on branch `feat/f102-approval-broker` (`security/approval_broker.py`, `approval_decide.py`) | hook, no approver | client, no decision verb | P / P | L-c | Merge F-102 S3, wire an approver, end-to-end test |
| P6 sandboxed by default | Best-effort only (`jp/tools/_common.py:96-170`); branch `fix/p4-containment3` containment.py | none | rlimits + env scrub | NS / NS | L-a (building blocks) | OS sandbox per design doc (L3) |
| P7 auditable actions | `S:core/audit_log.py:137` hash chain + watermark, `record_intent` :458, `verify_chain` :569; daemon lifecycle rows | yes | yes | C / C | L-d | Deployment (L-f) |
| P8 spend/resource limits | None for tokens or spend. Fragments: per-command timeout ≤120 s (`jp/tools/terminal.py:40`), `max_retries=2` (`jp/mission/engine.py:171`), `max_missions_per_tick`, recovery BlastRadius (`S:core/recovery_authorization.py:87`) | none | fragments | NS / NS | n/a | BudgetGuard (L4) |
| P9 capability vs autonomy | `S:core/tool_registry.py` tiers vs AutonomyDial; `jp/registry/registry.py` (tier never below kernel record) | yes | yes | C / C | L-d | none for this principle |
| P10 system-wide e-stop | `S:core/safety.py:88` KillSwitch, `trip` :176; `/api/halt` (`jp/api/server.py:326`); daemon latch | gates new work | + daemon/API latch, cp0708 | P / P | L-d | Child-tree kill, scheduler/background coverage, tests from G8 |
| P11 honest reporting | Convention across modules; outcome-unknown is never retried (`jp/mission/engine.py:291-301`); sim rows tagged SIMULATED; bootstrap ENFORCED/ADVISORY (`S:core/bootstrap.py:105`) | P | P | P / P | L-d | Morning Report that separates verified from model-explained |

## 2. Tier 1 (T1.1-T1.9)

| ID | Candidate | S | P | Status S/P | Level | Notes / gap |
|---|---|---|---|---|---|---|
| T1.1 conversation | `S:capabilities/voice.py` (no mic, MMI); `jp/executive/agent.py` (classifier + mission), `/api/chat`; `jp/tools/batch2/voice.py` (STT/TTS lazy, interruption best effort); desktop `apps/desktop` (Tauri, has `mock.ts`) | MMI | text chat wired | P / P | L-d text (sim); voice L-c, STUBBED in sim F05 | Multi-provider chat; no clarification loop beyond heuristic classifier |
| T1.2 app builder | `jp/tools/app_builder.py` (stdlib http.server scaffold); `jp/tier3/build/pipeline.py` | none | yes | NS / P | L-c (sim) | Web only; mobile/desktop none; tier-3 test/deploy blocked (no approver). Advanced builder DEF |
| T1.3 code edit & exec | `S:capabilities/local_dispatcher.py` + `demo_harness.py`; `jp/tools/code.py` (scratch dir write/run/fix loop); `jp/tools/terminal.py` | harness | tools wired in dispatcher | P / P | L-d (sim F14) | No controlled env (fact 5); code runs in a temp dir, not a repo copy; read-repo is cat/ls/git inside the workspace only |
| T1.4 autonomous project mode | `jp/mission/engine.py` (plan, steps, bounded revision, terminal state); `jp/tools/projects.py`; `S:core/planner.py`/`executor.py`/`coordinator.py` (A0-A5, not activated) | A-pipeline not active | engine wired | P / P | L-d | Dependencies are DAG-validated, not executed in parallel; final report = `reason` string only |
| T1.5 computer/terminal | `jp/tools/terminal.py:25-36` allowlist per tier; `tools/computer.py` on branch `fix/p4-containment3` only | none | terminal | NS / P | L-d terminal; computer branch-only L-b | Approved-apps control not merged |
| T1.6 research | `S:capabilities/research.py` (real urllib, SSRF tests `S:tests/test_fable_periph_research_ssrf.py`); `jp/tools/research.py` (injectable fetcher/summarizer) | yes | yes | P / P | L-c (S); L-d sim (P, local web simulator) | Multi-source compare/report quality unverified live |
| T1.7 productivity | `S:capabilities/scheduling.py` (schtasks) + `scheduling_demo.py` (SIMULATED); `jp/tools/batch2/scheduling.py:115 check_due` called each daemon tick (`jp/daemon/daemon.py:290-310`); `jp/tools/documents.py` (pdf/pptx/xlsx); `S:capabilities/documents.py` (PDF) | MMI | wired | P / P | L-d | Calendar = ICS import only; notifications only via bus/ambient. PH3 scope |
| T1.8 persistent memory | `jp/memory/*`; `S:core/decision_ledger.py:106`; AuditLog = ops history; `jp/mission/engine.py` MissionStore = task history | ledger/audit | + memory | P / P | L-d | Preferences/project knowledge unstructured; no cross-project memory (DEF) |
| T1.9 additional | image/video `S:capabilities/image_understanding.py`, `video_understanding.py` (OpenCV, no model), `jp/tools/batch2/vision.py` (Claude vision lazy); smart home `S:capabilities/smart_home.py` (SSDP scan only), `jp/tools/batch2/smarthome.py` (HA REST); sync `S:capabilities/cross_device_sync.py` (outside gates, per its own docstring), `jp/tools/batch2/sync.py`; security `S:capabilities/security_assistant.py`, `jp/tools/security.py`; deploy `jp/tools/deploy.py`; messaging `jp/tools/batch2/whatsapp.py` | MMI | sim | DEF (P / P) | L-c to L-d sim | All SIMULATED in sim (F02-F13) |

## 3. Tier 2 (T2.1-T2.10)

| ID | Candidate | S/P | Level | Gap |
|---|---|---|---|---|
| T2.1 always-on presence | `jp/daemon/daemon.py:357 run()`; `P:deploy/systemd/jarvis-platform.service` | NS / P | L-d (not deployed, no L-f evidence) | Task intake (fact 3); hardware install |
| T2.2 monitoring approved resources | `jp/daemon/initiative.py:120 _anomalies`; `jp/tier3/ops/infrastructure.py` (health reads tier 1); `S:core/observation_sources.py` | P / P | L-c to L-d | No configured approved-resource list for the platform |
| T2.3 identity/session continuity | `jp/daemon/identity.py` (recall + greeting, `daemon.py:206-208`, remember_session :242) | NS / P | L-d | none beyond L-e trial |
| T2.4 proactive alerts | Initiative notices → `state.add_notice`, bus (`daemon.py:275-279`); `jp/ambient/backends.py` | NS / P | L-d (notices); backends L-c | No push to user outside the API/app |
| T2.5 deadline/project monitoring | `jp/daemon/initiative.py:83 _deadlines` | NS / P | L-c to L-d | Deadlines come from memory items only |
| T2.6 stalled-work detection | `jp/daemon/initiative.py:103 _stalled` (RUNNING/QUEUED age) | NS / P | L-d | Queue never fed in production (fact 3) |
| T2.7 reflection & consolidation | `jp/reflection/engine.py` (allowlisted strategies); `S:capabilities/reflection.py`; `S:core/plan_safety.py` sanitize/render lessons | P / P | L-d (strategy outcomes) | No memory consolidation |
| T2.8 visible state | `jp/daemon/state.py` snapshot; `/api/state`, `/api/missions`, `/api/audit`, `/api/events` SSE; `apps/desktop/src/App.tsx` | NS / P | L-d; desktop app L-b (untested here, has mock) | User-operable app evidence (L-e) |
| T2.9 consistent personality | `jp/executive/persona.json`, `load_persona` (`agent.py:29`) | NS / P | L-c | trivial |
| T2.10 ambient across devices | `jp/ambient/presence.py`; `apps/phone` PWA; `jp/tools/batch2/sync.py` | NS / P | L-b to L-c | DEF-adjacent (multi-device in PH2/S4) |

## 4. Tier 3 (T3.1-T3.8)

| ID | Candidate | S/P | Level | Notes |
|---|---|---|---|---|
| T3.1 apps from NL | `jp/tier3/build/pipeline.py`, `agents.py`, `spec.py`, `tools.py` (digest-bound `app_test_bound`/`deploy_local_bound`, tier 3) | NS / P | L-c (sim) | DEF (advanced app builder) |
| T3.2 complex dev workflows | MissionEngine + code/terminal tools | NS / P | L-c | Needs sandbox + approver |
| T3.3 multi-agent | `jp/tier3/coordination.py`; `jp/agents/sdk.py`, `base.py`; `S:core/coordinator.py` (sequencing, A-pipeline) | P / P | L-c | DEF |
| T3.4 communicate on behalf | `jp/tier3/ops/communication.py` (send = tier 3); `jp/tools/batch2/whatsapp.py`; `S:capabilities/messaging_whatsapp.py` (no session) | P / P | L-c (sim F10/F11) | DEF; sends blocked (no approver) |
| T3.5 manage servers/infra | `S:core/recovery_executor.py`, `recovery_authorization.py`, `persistent_recovery_authorizer.py`; `jp/tier3/ops/infrastructure.py` (provision/scale/heal tier 3) | P / P | L-c to L-d (recovery via `recovery_dispatcher`) | Not activated; docker CLI calls tier 3 |
| T3.6 personal CTO | `jp/tier3/ops/cto.py` (repo tests/scan/missions; "Costs (configured figures, not measured)" :83) | NS / P | L-c | Costs are hand-entered, not measured |
| T3.7 learn from history | `jp/reflection/engine.py`; `jp/tier3/ops/learning.py`; `jp/tools/batch2/self_improve.py` | P / P | L-d (outcome recording) | Apply is tier 3, blocked |
| T3.8 improve planning | lessons_block into planner prompt (`jp/planner/providers.py:54`); `S:core/plan_safety.py` allowlist | P / P | L-c | No measurement that planning improves |

## 5. Night Shift workflow NS1-NS10 (§4.2)

| ID | Candidate | S/P | Level | Gap |
|---|---|---|---|---|
| NS1 user gives task | `/api/chat` → executive inline mission; `MissionQueue.enqueue` (sim-only caller) | NS / P | L-c | CLI/API "submit night task" verb feeding the queue |
| NS2 inspect approved project | `JARVIS_WORKSPACE` single root (`jp/tools/_common.py:41-47`); `terminal_read` | NS / P | L-c | Registry of approved repos; whole-repo read tools |
| NS3 bounded plan | `S:core/plan_safety.py:45-47` (25 steps / depth 15 / 3 high-risk); `jp/planner/factory.py:50 plan_with_catalog`; engine validates every revision (`engine.py:236,322`) | P / C | L-d | none for the bounding itself |
| NS4 isolated working env | None. `code_run` uses `tempfile.mkdtemp` scratch (`_common.py:143`) | NS / NS | n/a | Worktree/clone (L2) |
| NS5 governance checks | MissionRunner five gates, per step | C / C | L-d | none |
| NS6 approved sandbox | None (fact 5) | NS / NS | n/a | L3 |
| NS7 budget/execution limits | Fragments only (P8) | NS / NS | n/a | L4 |
| NS8 progress + evidence | AuditLog INTENT/AUTH/OUTCOME; `mission_steps` with `gates_json` (`engine.py:94-96,138-145`); DecisionLedger plan/final rows (`engine.py:197-201,391`); bus events | P / P | L-d | Command stdout/exit codes and diffs are not persisted as evidence: `log_step` stores status + reason only |
| NS9 inspect/stop/reject | `/api/state`, `/api/missions/<id>`, `/api/halt`; `MissionEngine.cancel` (`engine.py:245`, cannot cancel a RUNNING mission mid-step); reject = no working endpoint | NS / P | L-d inspect/stop; reject L-a | Approval/reject decision path (F-102) |
| NS10 Morning Report | None. Nearest: `jp/tier3/ops/cto.py` | NS / NS | n/a | L6 |

Use cases (§4.3): failing tests / run approved tests: `terminal_admin python -m pytest` is tier 3 and blocked. Repo review / bug causes / propose fixes: `code_fix_loop` works on scratch code only. Dependency review: `pip list/show` (tier 2). PR drafts: none (`git push` is tier 3, and nothing touches the GitHub API). Change summaries: `git diff/log` are tier 1. Docs: `doc_*` tools. Overall: **P (building blocks), no use case runs end to end in production.**

### Morning Report content MR1-MR10 (all NOT STARTED as a report; data availability shown)

| ID | Data already recorded? | Where |
|---|---|---|
| MR1 request | yes | `missions.goal` (`jp/mission/engine.py:90-93`) |
| MR2 investigated | partial | step actions in plan_json / mission_steps |
| MR3 changes | no | no diff capture |
| MR4 commands/tests run | partial | AuditLog INTENT payload; stdout not persisted |
| MR5 pass/fail | partial | step status; `run_cmd` returncode is returned (`_common.py:168`) but only reason text is stored |
| MR6 evidence | partial | audit hash chain; no artifacts |
| MR7 time + model budget | time only (created/updated_at); model usage no | n/a |
| MR8 blocked actions | yes | gate refusals + objections (`engine.py:302-311,336-340`) |
| MR9 unresolved | partial | outcome-unknown objections |
| MR10 decisions needed | partial | "awaiting approval" reason |
| verified vs model-explained flag | no | n/a |

## 6. Minimum Night Shift loop L1-L6 (PRIMARY MILESTONE)

| ID | Candidate | SHIPPED | PENDING | Branch-only | Status S/P | Level | To reach next level |
|---|---|---|---|---|---|---|---|
| L1 daemon entry | `jp/__main__.py:181`, `jp/daemon/daemon.py` | none (`route_entrypoint` is per-step subprocess, not a daemon) | lifecycle, state, strict preflight, audit | `fix/p4-*` daemon tweaks | NS / P | L-d (lifecycle); task intake L-c | Queue-feeding task verb; per-task workdir; L-e operator trial |
| L2 approved repo prep | none | none | none (single workspace root only) | none | NS / NS | n/a | Clone/worktree to a dedicated branch, original tree read-only, test that it is unchanged (AC3) |
| L3 container sandbox | none. `deploy/compose/docker-compose.yml` runs infra services (Postgres/Redis/Prometheus), not a sandbox | none | none | `fix/p4-containment3` Job Object + audit hook (not a boundary) | NS / NS | n/a (design doc only: OS-SANDBOX-DESIGN-1210.md) | Build the container runner + the §7.2 validation list |
| L4 BudgetGuard | none | none | none | none | NS / NS | n/a | External guard: wall-clock, retries, steps, tokens/cost, kill at limit |
| L5 KillSwitch | `S:core/safety.py:88`; PENDING `core/safety.py` (+630 lines: TripResult, persistence, binding report) + `core/safety_binding.py`; daemon latch; `/api/halt`; `P:deploy/cp0708/*` | gates new work | + daemon/API + controller-failure scripts | `feat/f006` ancestor-chain checks | P / P | L-d (stop new work); child kill L-a | Kill running child tree on trip; scheduler/background coverage; restart persistence tests on the Night Shift path |
| L6 Morning Report | none | none | none | none | NS / NS | n/a | Generator built from AuditLog + mission_steps + captured exit codes/diffs |

**L1-L6 score: SHIPPED 0 C / 1 P / 5 NS. PENDING 0 C / 2 P / 4 NS.**

§7.2 container validation list (ro/rw mounts, FS visibility, symlinks, subprocess, network, privileges, resource limits, child termination, controller failure): **all NS** for a container. App-level analogues: symlink/traversal containment (`S:security/path_containment.py`, tests `S:tests/test_path_containment.py`, `test_fable_periph_path_containment.py`); env scrub; POSIX rlimits; systemd `ProtectSystem=strict` / `ReadWritePaths` / `MemoryMax` / `TasksMax` on the daemon unit (`P:deploy/systemd/jarvis-platform.service:30-36`).

## 7. Acceptance criteria AC1-AC8

| ID | Status S/P | Evidence / gap |
|---|---|---|
| AC1 start, accept task, shut down | NS / P | start/stop/exit codes yes (`jp/__main__.py:150,226-239`); "accept task" has no production queue path |
| AC2 isolation | NS / NS | App-level workspace containment only, and pytest/code_run can read anything the daemon user can (`_common.py:96-100`) |
| AC3 git safety | NS / NS | No repo copy; `git add/commit` run in the workspace itself (tier 2, `terminal.py:30-31`) |
| AC4 real task in sandbox | NS / NS | No sandbox |
| AC5 budget stops execution | NS / NS | No BudgetGuard |
| AC6 KillSwitch incl. children | P / P | New work stops; running children are not killed on trip |
| AC7 report matches exit codes/diffs | NS / NS | No report |
| AC8 7 nights repeatable | NS / NS | n/a |

## 8. Model routing & cost R1-R4

| ID | Candidate | S/P | Level | Notes |
|---|---|---|---|---|
| R1 local Scout | `jp/planner/providers.py:162` OllamaProvider (planner role only); `jp/tier3/build/llm.py` | NS / P | L-c | Routing itself is DEF (§7.3) |
| R2 frontier Surgeon | `jp/planner/providers.py:119` ClaudeProvider; `S:core/codex_cli_dispatcher.py` (Codex, banned by owner rule) | P / P | L-c | No E2 live run in my scope |
| R3 escalation logic | none | NS / NS | n/a | DEF |
| R4 cost transparency + BYOK | none for tokens/cost (`ClaudeProvider.complete` ignores `resp.usage`); BYOK key store `jp/infra/secrets.py` (keyring/env) | NS / P (BYOK only) | L-c BYOK | **Not deferred: §7.3 says record usage/cost from day 1** |

## 9. Policy PO1-PO3

| ID | Candidate | S/P | Notes |
|---|---|---|---|
| PO1 declarative jarvis.policy.yaml | none. Config is env vars (`P:deploy/env/jarvis.env.template`, `jarvis-platform.env.example`); `jp/permissions/model.py:85` is a code-level default-deny model | NS / NS | Building block: permissions/model.py + tool_registry tiers |
| PO2 enforced across shell/subprocess/symlink/alt paths | `S:security/path_containment.py`, `scope_guard.py:153 check_path` (Layer 3 command scan advisory); terminal no-shell allowlist + metachar refusal (`terminal.py:37,80`); `check_tree` symlink refusal (`_common.py:73`) | P / P | Path args checked only best-effort (`terminal.py:62-65` admits short-option gap) |
| PO3 label enforcement level | `S:core/bootstrap.py` ENFORCED vs ADVISORY; `P:deploy/check/enforcement_check.py`; branch containment results carry a "containment" label | P / P | Per-policy-rule labels absent (no policy file) |

## 10. Governance G1-G9

| ID | Candidate | S/P | Level | Gap |
|---|---|---|---|---|
| G1 KillSwitch | `S:core/safety.py:88` (+ PENDING rewrite, `safety_binding.py`) | C / C | L-d (VM Gate B official per owner) | L-f host gate |
| G2 AutonomyDial | `S:core/autonomy.py:73` | C / C | L-d | |
| G3 ScopeGuard | `S:security/scope_guard.py:121` | C / C | L-d | OS layer needs root-owned files on the host |
| G4 AuditLog | `S:core/audit_log.py:137` | C / C | L-d | tamper-evident, not tamper-proof |
| G5 RecoveryAuthorizer/blast | `S:core/recovery_authorization.py:87,95`; `S:infrastructure/guards.py:166 RecoveryGuard`, `persistent_guards.py` | C / C | L-c to L-d | `from_config` has no production caller |
| G6 every consequential path through gates | MissionRunner chokepoint; PENDING daemon/engine/API all route through it | P / P | L-d | Exceptions: `S:capabilities/cross_device_sync.py` outside gates (its own docstring); Scheduler `check_due` fires outside MissionRunner (publishes only); `/api/halt` direct (acceptable) |
| G7 BudgetGuard | none | NS / NS | n/a | entirely |
| G8 system-wide KillSwitch coverage | interactive (chat refused when halted, `server.py:313-317`), background loop latch, queued (`interrupt_running`), restart (`DaemonHaltedAtStart`, exit 3 not restarted), persistence (PENDING `safety.py` TripResult), audit rows | P / P | L-d partial | children, scheduled-job firing, subagents/integrations, controller failure (deploy scripts L-b), reauth |
| G9 risk-scaled approval + grouping | Tiers 0-3, tier 3 never unattended; `jp/permissions/model.py`; approval protocol `jp/approval/protocol.py`; FIDO2 broker branch-only | P / P | L-c | No approver; no grouping/approval-fatigue design in code |

## 11. Architecture A1-A7

| ID | Candidate | S/P | Level |
|---|---|---|---|
| A1 Experience | CLI `jp/__main__.py`; HTTP API `jp/api/server.py`; desktop `apps/desktop` (Tauri+React); phone `apps/phone` PWA; voice batch2 | NS / P | CLI/API L-d; apps L-b; voice L-c |
| A2 Intelligence ("Type Case AI") | `jp/planner/*`; no module named Type Case; no routing | NS / P | L-c |
| A3 Memory | `jp/memory/*` (sqlite + pg), `jp/graph/*` (knowledge graph), reflection, DecisionLedger, AuditLog | P / P | L-d (sqlite); pg L-b |
| A4 Planning/Orchestration | MissionEngine, planner factory, `tier3/coordination.py`, Scheduler; `S:` A0-A5 pipeline (not activated) | P / P | L-d |
| A5 Governance/H0 + BudgetGuard | H0 complete; BudgetGuard missing | P / P | L-d |
| A6 Capabilities | `jp/tools/*` (~26 actions: terminal_read/exec/admin, code_write/run/fix_loop, app_scaffold/test/run, deploy_local/ssh, doc_pdf/pptx/xlsx, research_synthesize, security_scan, memory_recall, project_run, provision/scale/heal, ...) + batch2 | P / P | L-d sim |
| A7 Controlled execution | subprocess without shell + rlimits; no containers/VMs/sandboxes | NS / NS | n/a for sandboxed execution |

## 12. Delivery stages S1-S5 (per sub-bullet)

| Stage / sub-bullet | S | P | Note |
|---|---|---|---|
| S1 H0 five gates | C | C | L-d |
| S1 governed execution | P | P | Gated, but no approver and no sandbox |
| S1 reliable runtime integration | NS | P | Daemon wires the kernel (L-d), unmerged, not deployed |
| S1 independent safety verification | P | P | VM Gate B official; many AI reviews; P6/P7 human reviewer still held |
| S2 Type Case AI | NS | P | providers only |
| S2 whole-repo understanding | NS | NS | no indexer/repo map |
| S2 project memory | NS | P | generic memory, not per project |
| S2 sandboxed terminal | NS | NS | allowlisted terminal, unsandboxed |
| S2 code gen/edit | P | P | scratch-dir code tools |
| S2 build/test | NS | P | pytest tier 3, blocked |
| S2 diagnosis/fixes | P | P | `code_fix_loop` |
| S2 autonomous project workflows | P | P | MissionEngine |
| S3 background daemon | NS | P | L-d |
| S3 monitoring | P | P | initiative/observation |
| S3 proactive alerts | NS | P | notices |
| S3 memory + reflection | P | P | |
| S3 scheduling/queued work | P | P | Scheduler fires; queue unfed |
| S3 notifications | NS | P | ambient backends L-c |
| S3 remote approval bridge | NS | P | client only; broker branch-only; Telegram/Discord DEF |
| S3 voice + multi-device | P | P | MMI/sim; DEF (advanced voice) |
| S4 install/upgrade | NS | P | `P:deploy/installer/build-installer.ps1`, `deploy/wsl/*` L-b; no upgrade path |
| S4 Community/Builder Pro editions | NS | NS | |
| S4 BYOK + local models | NS | P | secrets + Ollama |
| S4 licensing | NS | NS | |
| S4 secure updates | NS | NS | |
| S4 multi-device sync | P | P | HMAC sync L-c |
| S4 docs/onboarding | P | P | READMEs; demo onboarding DEF |
| S4 plugins | NS | P | `jp/agents/sdk.py`, tool auto-discovery (`jp/tools/dispatcher.py` discover_tools) |
| S4 support | NS | NS | |
| S4 consent telemetry | NS | NS | `jp/infra/metrics.py` local Prometheus no-op fallback only |
| S5 assistant | P | P | |
| S5 docs/media | P | P | |
| S5 smart-home/messaging | P | P | sim; DEF |
| S5 multi-agent | NS | P | DEF |
| S5 higher autonomy under governance | P | P | A5 pipeline built, explicitly NOT activated (`S:core/continuous_cycle.py` docstring) |
| S5 robotics/AR | NS | NS | |
| S5 frontier research | NS | NS | |

## 13. Commercial phases PH1-PH3

| ID | S | P | Level | Note |
|---|---|---|---|---|
| PH1.1 daemon + task runtime | NS | P | L-d | no task intake |
| PH1.2 approved project workspaces | NS | P | L-c | one `JARVIS_WORKSPACE` root, no per-project approval |
| PH1.3 sandboxed background exec | NS | NS | n/a | |
| PH1.4 H0 governance | C | C | L-d | |
| PH1.5 system-wide KillSwitch | P | P | L-d partial | see G8 |
| PH1.6 BudgetGuard | NS | NS | n/a | |
| PH1.7 one model provider | NS (Codex only, banned) | P | L-c | ClaudeProvider, no usage capture |
| PH1.8 CLI | NS | P | L-d | daemon/status/once/api; no submit/report verbs |
| PH1.9 Morning Report | NS | NS | n/a | |
| PH1.10 task+execution audit trail | P | P | L-d | AuditLog + mission_steps; no stdout/diff evidence |
| PH2 voice+text | P | P | L-c/L-d | |
| PH2 cross-project memory | NS | NS | | DEF |
| PH2 proactive monitoring | P | P | L-d | |
| PH2 reflection | P | P | L-d | |
| PH2 visible state | NS | P | L-d | |
| PH2 autonomous project mode | P | P | L-d | |
| PH2 research | P | P | L-c | |
| PH2 app building | NS | P | L-c | DEF (advanced) |
| PH2 multi-device | P | P | L-c | |
| PH2 routing | NS | NS | | DEF |
| PH3 scheduling/calendar | P | P | L-d | |
| PH3 documents | P | P | L-d | |
| PH3 authorized messaging | P | P | L-c | DEF |
| PH3 smart-home | P | P | L-c | DEF |
| PH3 PKM | NS | P | L-c | memory + graph |
| PH3 multi-agent | NS | P | L-c | DEF |
| PH3 broader computer control | NS | NS (branch `fix/p4-containment3` computer.py) | L-b | |
| PH3 CTO/assistant | NS | P | L-c | |

## 14. Commercial / validation C1-C4, V1-V4

| ID | S | P | Note |
|---|---|---|---|
| C1 Community edition | NS | NS | |
| C2 Builder Pro | NS | NS | |
| C3 Founder Pass | NS | NS | |
| C4 BYOK cost separation | NS | NS | key storage only, no cost metering |
| V1 5-user validation | NS | NS | |
| V2 genuine 7-step demo | P (`S:capabilities/demo_harness.py`) | P (`jp/sim/*`, all SIMULATED) | Not genuine by the vision's definition |
| V3 governance red-team benchmark | P | P | Many adversarial unit tests + 14 sim safety scenarios; not organised as the 13-item benchmark; child survival / budget exhaustion / credential isolation not testable without L3/L4 |
| V4 value metrics | NS | NS | `jp/eval/harness.py` scores planner tool choice on 3 toy tasks (`eval/suites.json`) |

## 15. First-cut counts (C / P / NS; DEF items counted as their code status, and listed separately)

| Section (items) | SHIPPED C/P/NS | PENDING C/P/NS |
|---|---|---|
| P1-P11 (11) | 2 / 6 / 3 | 2 / 7 / 2 |
| T1.1-T1.9 (9) | 0 / 6 / 3 | 0 / 9 / 0 |
| T2.1-T2.10 (10) | 0 / 3 / 7 | 0 / 10 / 0 |
| T3.1-T3.8 (8) | 0 / 4 / 4 | 0 / 8 / 0 |
| NS1-NS10 (10) | 1 / 2 / 7 | 2 / 4 / 4 |
| MR1-MR10 (10) | 0 / 0 / 10 | 0 / 0 / 10 |
| L1-L6 (6) | 0 / 1 / 5 | 0 / 2 / 4 |
| AC1-AC8 (8) | 0 / 1 / 7 | 0 / 2 / 6 |
| R1-R4 (4) | 0 / 1 / 3 | 0 / 3 / 1 |
| PO1-PO3 (3) | 0 / 2 / 1 | 0 / 2 / 1 |
| G1-G9 (9) | 5 / 3 / 1 | 5 / 3 / 1 |
| A1-A7 (7) | 0 / 3 / 4 | 0 / 6 / 1 |
| S1-S5 sub-bullets (37) | 1 / 14 / 22 | 1 / 25 / 11 |
| PH1.1-PH1.10 (10) | 1 / 2 / 7 | 1 / 6 / 3 |
| PH2 (10) + PH3 (8) bullets (18) | 0 / 10 / 8 | 0 / 15 / 3 |
| C1-C4, V1-V4 (8) | 0 / 2 / 6 | 0 / 2 / 6 |
| **Total (168)** | **10 / 60 / 98** | **11 / 104 / 53** |

The C count is almost entirely H0: G1-G5, P7, P9, NS5, PH1.4 and S1-gates, plus NS3 in PENDING. Moving from SHIPPED to PENDING turns NS into P in bulk; it creates no new C. The **primary milestone L1-L6 has no C in either tree.**

## 16. (a) Stop / defer list: built work the vision defers (§7.3) or does not need for PH1

| Built work | Path(s) | Vision status |
|---|---|---|
| Smart-home (SSDP scan, HA REST, lock tier-3 logic) | `S:capabilities/smart_home.py`; `jp/tools/batch2/smarthome.py` | DEF (§7.3 smart-home) |
| WhatsApp / communication agent / email draft-send | `S:capabilities/messaging_whatsapp.py`; `jp/tools/batch2/whatsapp.py`; `jp/tier3/ops/communication.py` | DEF (messaging; PH3) |
| Multi-agent coordination, agent SDK, build agents | `jp/tier3/coordination.py`; `jp/agents/*`; `jp/tier3/build/agents.py` | DEF (multi-agent) |
| NL-to-app build pipeline, app scaffold | `jp/tier3/build/*`; `jp/tools/app_builder.py` | DEF (advanced app builder) |
| Voice loop, STT/TTS backends, voice MMI | `jp/tools/batch2/voice.py`; `S:capabilities/voice.py` | DEF (advanced voice) |
| Vision / webcam / video | `jp/tools/batch2/vision.py`; `S:capabilities/image_understanding.py`, `video_understanding.py` | not in PH1 (full assistant DEF) |
| Cross-device sync, phone PWA, ambient presence | `jp/tools/batch2/sync.py`; `S:capabilities/cross_device_sync*.py`; `apps/phone`; `jp/ambient/*` | DEF (multi-device is PH2/S4) |
| Desktop Tauri app | `apps/desktop` | not in PH1 (CLI is PH1.8) |
| Infra agent provision/scale/heal, CTO report, learning/strategy optimizer | `jp/tier3/ops/infrastructure.py`, `cto.py`, `learning.py`; `jp/tools/batch2/self_improve.py` | PH2/PH3 |
| Redis bus, Postgres memory/graph, Grafana/Prometheus compose stack | `jp/bus/redis_bus.py`; `jp/memory/pg_store.py`; `jp/graph/pg_graph.py`; `deploy/compose/*` | not needed for PH1 local-first (SQLite + InMemoryBus already used by `build_daemon`) |
| A1-A5 continuous-cycle pipeline (decision ledger, objective selector, A5 gate, planner/executor/coordinator, streaks, campaign state) | `S:core/objective_selector.py`, `a5_gate.py`, `continuous_cycle.py`, `eligibility_streak.py`, `campaign_*.py`, `reconciliation_sweep.py` | Not in the PH1 loop; "higher autonomy" is S5. Keep frozen, do not extend |
| F-108 Codex supervision stack + Codex dispatcher | `S:core/f108_*.py`, `core/codex_cli_dispatcher.py`, `route_entrypoint.py` | Codex banned (owner rule 12-08); the subprocess/deadline code can be reused for L4/L5 |
| Event taxonomy/ingress/instances | `S:core/event_*.py`, `configs/operational_event_taxonomy.json` | Not wired to the pipeline; not PH1 |
| Scheduling MMI (schtasks) + demo | `S:capabilities/scheduling.py`, `scheduling_demo.py` | superseded by `jp/tools/batch2/scheduling.py`; PH3 |
| Sim harness (41 SIMULATED scenarios) | `jp/sim/*` | Useful as a test rig, but does not count toward V2 "genuine demo" |

## 17. (b) Reusable building blocks for L1-L6

| Loop item | Reuse | Path |
|---|---|---|
| L1 daemon | JarvisDaemon lifecycle, strict preflight, audit rows, crash recovery, halt latch; MissionQueue (SQLite, claim_next/interrupt_running); DaemonState snapshot; CLI exit codes; systemd unit | `jp/daemon/daemon.py`, `queue.py:38,72`, `state.py`; `jp/__main__.py`; `P:deploy/systemd/jarvis-platform.service` |
| L1 execution | MissionEngine (states, bounded revision, refusal-is-final, outcome-unknown); MissionRunner gate chokepoint; ToolDispatcher with principal-bound scopes; CheckedDispatcher (ok=False → FAILED) | `jp/mission/engine.py`; `S:core/mission_runner.py:646,847`; `jp/tools/dispatcher.py`; `jp/tools/outcome.py` |
| L2 repo prep | Component-aware containment primitive; workspace root confinement; `check_tree` symlink-escape refusal; ScopeGuard governance-file protection | `S:security/path_containment.py`; `jp/tools/_common.py:41-93`; `S:security/scope_guard.py` |
| L3 sandbox | Env scrub (`terminal_env`, `isolated_env`), rlimits + setsid, no-shell argv allowlist; branch Job Object + audit-hook layer (defence-in-depth); systemd hardening directives; design doc | `jp/tools/terminal.py:43-47`; `jp/tools/_common.py:109-170`; branch `fix/p4-containment3:01-CORE-ENGINE/jarvis_platform/tools/containment.py`; `followups\proto-2026-12-09\audit-2026-12-10\OS-SANDBOX-DESIGN-1210.md` |
| L4 BudgetGuard | Monotonic deadline math (F-108 clock), route deadline supervision, killpg on timeout; BlastRadius/RecoveryGuard rate-limit + persistent counters (pattern for durable budgets); PlanBudget caps; per-command timeout cap | `P:core/f108_clock.py:249-266`; `S:core/f108_supervision.py:262-322`; `S:core/f108_launcher.py:170-189`; `S:core/recovery_authorization.py:87`; `S:infrastructure/persistent_guards.py`; `S:core/plan_safety.py:45-47` |
| L5 KillSwitch | KillSwitch (three OR-ed sources, trip-only, persistence/TripResult in PENDING); daemon latch + `interrupt_running`; `/api/halt`; restart refusal exit 3; cp0708 death-check/OnFailure; process-group kill pattern | `S:core/safety.py:88,163,176` (PENDING version + `core/safety_binding.py`); `jp/daemon/daemon.py:105-123`; `P:deploy/cp0708/*`; `S:core/f108_launcher.py:40,170` |
| L6 Morning Report | AuditLog rows + `verify_chain`; `mission_steps` with gates_json; DecisionLedger plan/final; objections (blocked/unresolved); CTO report Markdown skeleton; `run_cmd` returncode/stdout | `S:core/audit_log.py:458,569`; `jp/mission/engine.py:94-157`; `S:core/decision_ledger.py:106`; `S:core/objection.py:170`; `jp/tier3/ops/cto.py:71`; `jp/tools/_common.py:147-170` |
| Cost capture (R4) | ClaudeProvider single call site, where `resp.usage` can be read | `jp/planner/providers.py:146-155` |

## 18. Relevant local branches (named only, read-only inspection)

| Branch @ sha | Adds | Vision items touched |
|---|---|---|
| `feat/f102-approval-broker` @ 4b7f57f | `security/approval_broker.py` (682), `approval_decide.py` (350), `approval_protocol.py` (428), mission_runner approval binding (+243) | P5, G9, NS9, S3 remote approval (L-b to L-c) |
| `feat/f006` @ 7973769 | safety.py ancestor-chain checks, path_containment (+93), enforcement-report disclosure | G1, PO3, L5 |
| `feat/f002-track2b` @ d088095 | `core/objection_entrypoint.py`, ObjectionLog into the production Runtime, bootstrap (+207) | P11, MR8/MR9 data |
| `fix/p4-containment3` @ 2f12eeb | `tools/containment.py` (393), `_containment_boot.py` (1029), `tools/computer.py` (418, Windows desktop control, tier 3), `world/feed.py`, memory base (+152) | P6/L3 building block (not a boundary), T1.5, PH3 computer control |
| `fix/p4-b6-test-fixture` @ ed1e487 | TEST-ONLY emulated B6 binding | test infra only |
| `fix/p4-wsl-deploy` @ d795003 | WSL2 deploy gaps, `copy-api-token.ps1`, `wsl.conf.template` | S4 install, L-f path on Windows |
| `feat/p4-integrate` @ 3c9dc1f | earlier PR#84 state (containment hook rounds 1-2) | superseded by containment3 |

## 19. Caveats

- Levels are E1 guesses from reading code. I ran no tests, so "L-c" means "has unit tests in tree", not "I saw them pass".
- I did not open `apps/desktop` source beyond the stat. `mock.ts` exists, so desktop is at most L-b until checked.
- Counts are first-cut. PARTIAL is broad: many PENDING P rows are L-c, sim-only.
