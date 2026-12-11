# FEATURE MATRIX — audit 2026-12-11

Result key:
- **PASS**: tested here with the expected result.
- **PARTIAL**: works in part.
- **FAIL**: tested and failed.
- **NOT TESTED**: could not be tested here (reason given).
- **NOT IMPLEMENTED**: no functional code.
- **UNVERIFIED**: code read only, never run.

Labels:
- **[TEST-WAIVER]**: run in-process with the TEST-ONLY emulated B6 binding and the sim preflight waiver. Not production evidence.
- **[SIMULATED]**: sim harness with stand-in services.

Tree: S = master `aec1c87`; P = merge12 `b74ce9a` (8 PRs + #84 local fixes) unless noted; P8 = merge8 (8 PRs only). Evidence IDs refer to `COMMAND-LOG.md`.

## A. Governance kernel (H0)

| Feature | Files | Expected | Procedure | Actual | Result | Evidence | Open defects |
|---|---|---|---|---|---|---|---|
| KillSwitch fail-closed | `core/safety.py` | Any read error → HALTED | KillSwitch on a garbage safety DB | halted=True, PROCESS_LATCH + FAIL_CLOSED | PASS | P6.6 | — |
| KillSwitch blocks new work | `core/safety.py`, `jarvis_platform/daemon/daemon.py` | After trip, no new missions | Trip, then tick / `once` | tick → `halted: true, ran: []`; `once` → exit 3 | PASS | M12-R6, R3.10 | — |
| KillSwitch stops running children | `tools/app_builder.py`, `_common.py` | Trip stops covered children | `app_run` child on :8799, trip, tick | Child still listening while the daemon runs; killed only at daemon exit (Job Object) | PARTIAL | M12-R6b | AUD-1211-006 |
| HALT via API on Windows | `api/server.py:326` | `{"halted": true}` | POST `/api/halt` | 500 TripPersistenceError (NO_DURABLE_HALT_CONFIRMED) | FAIL | R3.9 | AUD-1211-009 |
| Durable HALT on Linux (B6) | `core/safety.py`, `core/safety_binding.py` | Root-verified binding | — | Needs a provisioned Linux host (root-owned files); only jarvis-gateb2 qualifies (off-limits) | NOT TESTED | W1 | — |
| AutonomyDial: OBSERVE blocks tools | `core/autonomy.py` | Tool call blocked | M12-R5a | "OBSERVE forbids tool calls" | PASS [TEST-WAIVER] | M12-R5a | — |
| Autonomy raise via API refused | `api/server.py:415-427` | 403 | POST `/api/autonomy` ACT_AND_REPORT | 500 (store unavailable on Windows) | FAIL (wrong error; still refuses) | R3.5 | AUD-1211-010 |
| Tier-3 never unattended | `core/mission_runner.py` | Denied without an approver | M12-R4 s1 `python -m pytest` | DENIED "absence is not consent" | PASS [TEST-WAIVER] | M12-R4 | — |
| ScopeGuard for platform tools | `core/mission_runner.py:592-598` | Writes checked | Code read | Checks only declared `write_paths`; no platform tool declares them | UNVERIFIED (gap confirmed by code) | agent-4 S-6 | AUD-1211-012 |
| AuditLog hash chain | `core/audit_log.py` | Tamper and deletion detected | SQL update; row delete; byte corruption | Detected / detected / raises | PASS | P6.3–P6.5 | — |
| AuditLog append cost | `core/audit_log.py` | Fast enough for nightly runs | 400 appends | 11.47 s (≈29 ms each) at ≤400 rows | PARTIAL (growth with size untested) | P6.2 | AUD-1211-024 |
| Plan safety caps | `core/plan_safety.py` | Reject unbounded/cyclic plans | 11 malformed/valid plans | 9 rejected, valid accepted, **non-dict steps crash** | PARTIAL | P6.1 | AUD-1211-019 |
| Preflight (Windows) | `core/bootstrap.py` | Go/no-go with clear blockers | `python -m core.bootstrap preflight` | 7 blockers, clear text, exit 1, 299 ms | PASS (correctly refuses) | R2a | — |
| Preflight go=True on a real host | `core/bootstrap.py` | GO on a correct host | — | agent-1 D1: may be unreachable (data dir must be writable and non-writable); needs a Linux host | NOT TESTED / suspected FAIL | agent-1 | AUD-1211-004 |
| Recovery authorizer + blast radius | `core/recovery_authorization.py`, `infrastructure/guards.py` | Bounded recovery | Unit suites (S Windows: in the 2022 pass) | Tests pass | PASS (unit level) | 2.1 | — |

## B. Platform / Night Shift path (PENDING only)

| Feature | Files | Expected | Procedure | Actual | Result | Evidence | Defects |
|---|---|---|---|---|---|---|---|
| CLI verbs and config refusals | `jarvis_platform/__main__.py` | Clear errors, documented exit codes | R1a–e | 78/78/64/64/1 with clear text | PASS | R1 | — |
| Daemon start (production) on Windows | `__main__.py:99-143`, `core/bootstrap.py` | Starts | `python -m jarvis_platform once` | "refused: kill switch is halted", exit 3 | FAIL | R2b | AUD-1211-001 |
| Daemon start (production) on Linux | same | Starts on a provisioned host | — | No host available (WSL2 off; gate VM off-limits) | NOT TESTED | W1 | AUD-1211-002 |
| Daemon lifecycle (start, tick, stop) | `daemon/daemon.py` | Works | M12-R4 | build 0.59 s, tick 0.36 s, clean stop | PASS [TEST-WAIVER] | M12-R4 | — |
| Task submission (CLI/API → queue) | `daemon/queue.py:57` | User can queue a task | grep callers; POST `/api/tasks` | Only caller is the sim; 404 | NOT IMPLEMENTED | V3, R3.6 | AUD-1211-003 |
| Chat intake `/api/chat` | `api/server.py:307`, `executive/agent.py` | Runs a mission or answers | POST when halted; agent-3 read | 503 when halted (correct); no answerer: replies "At your service." (agent-3 D-3) | PARTIAL | R3.4, agent-3 | AUD-1211-016 |
| Mission engine → gates → real command | `mission/engine.py`, `core/mission_runner.py` | Gated dispatch, audited | M12-R4 | Real `git status` dispatched; returncode + stdout in audit | PASS [TEST-WAIVER] | M12-R4 | — |
| Repo isolation / git safety | — | Original tree untouched | M12-AC3b tier-2 git commit | Workspace branch moved `c51323a → f279d7f` | FAIL / NOT IMPLEMENTED | M12-AC3b | AUD-1211-005 |
| Terminal tools on Windows | `tools/terminal.py:35-46` | Allowlisted commands run | `touch` via terminal_exec | WinError 2 (POSIX-only table) | FAIL (on Windows) | M12-AC3a | AUD-1211-018 |
| Sandbox / container | — | Isolated execution | — | None; Docker absent; app-level best effort only | NOT IMPLEMENTED | V2, M12-R6 | AUD-1211-007 |
| BudgetGuard | — | Limits stop execution | grep | No code | NOT IMPLEMENTED | V8 | AUD-1211-008 |
| Morning Report | — | Report from evidence | grep | No code; data partly in the audit log | NOT IMPLEMENTED | V8 | AUD-1211-011 |
| Approver / approval broker | `approval/*`; branch `feat/f102-approval-broker` | Human approves tier 3 | POST `/api/approvals/x` | 409; nothing wired; broker only on branch | NOT IMPLEMENTED (in PENDING) | R3.7 | AUD-1211-013 |
| Planner, offline `fake` provider | `planner/providers.py` | Plans | eval fake | validity 1.00, tool correctness 0.00 | PARTIAL | M12-R7b | — |
| Planner, Claude / Ollama | `planner/providers.py:119,162` | Real plans | eval fake,claude | "claude is UNAVAILABLE" (no SDK/key) | NOT TESTED | M12-R7c | AUD-1211-014 (no usage capture) |
| API auth and size limits | `api/server.py:20,229,240` | 401 without token; 400 on oversize | R3.1, R3.4 | 401 / 401 / 400 | PASS | R3 | — |
| API concurrency | `api/server.py` | Stays up | 10 parallel GET + 10 parallel POST | 10×200, 10×503, alive | PASS | P6.7 | — |
| API latency | | | 100 × GET `/api/state` | p50 2.2 ms, p95 3.7 ms | PASS | R3.8 | — |
| Status snapshot accuracy | `daemon/state.py` | Shows blockers | `status`, GET `/api/state` | `preflight_blockers: []` while 7 blockers exist | FAIL (misleading) | R2c, R3.3 | AUD-1211-017 |
| Sim harness | `jarvis_platform/sim/*` | Scenario coverage | `sim run-all` | 41/41, safety 14/14 in 109 s | PASS [SIMULATED] | M12-R7a | Not production evidence |
| Same sim on the 8 PRs alone (P8) | | | full suite P8 | sim tests fail (B6 latch on Windows) | FAIL | 2.6 | AUD-1211-001 |

## C. Capabilities and Tier-1/2 features

| Feature | Files | Result | Evidence / reason |
|---|---|---|---|
| Voice (STT/TTS) | `capabilities/voice.py`, `tools/batch2/voice.py` | NOT TESTED | No microphone capture path; sim STUBBED (agent-3). Vision DEF |
| Image/video understanding | `capabilities/image_understanding.py`, `tools/batch2/vision.py` | NOT TESTED | Needs Pillow/cv2 (Linux host lacks them, L1) and a vision API key |
| Research (multi-source) | `capabilities/research.py`, `tools/research.py` | UNVERIFIED (unit tests pass) / NOT TESTED live | No network allowed; agent-3 D-7/D-8: agent calls missing actions; "synthesis" concatenates |
| Documents (PDF/PPTX/XLSX) | `tools/documents.py` | UNVERIFIED (unit tests pass) | agent-3 D-10: PDF fallback drops text after page 1 |
| Scheduling | `tools/batch2/scheduling.py` | PARTIAL | Wired into the daemon tick; capabilities/scheduling uses schtasks (S-15) |
| Smart home | `tools/batch2/smarthome.py` | NOT TESTED | No hub; DEF |
| WhatsApp / messaging | `tools/batch2/whatsapp.py` | NOT TESTED | No session; DEF |
| Multi-device sync / phone PWA | `tools/batch2/sync.py`, `apps/phone` | NOT TESTED | API binds 127.0.0.1 only; phone page path not installed (agent-3 D-4) |
| Desktop app | `apps/desktop` | NOT TESTED | Not built; contains `mock.ts` |
| Memory / reflection | `memory/sqlite_store.py`, `reflection/engine.py` | PARTIAL | DBs created at start (R3 data dir); lessons never reach the planner (agent-2 D12) |
| App builder / tier-3 build | `tier3/build/*` | PARTIAL [SIMULATED] | Runs with the sim approver only (M12-R6 scaffold); DEF |

## D. Install, deploy, verification

| Feature | Result | Evidence |
|---|---|---|
| Hermetic suite, master, Windows | FAIL (3 failed / 2022 passed; 2 = known F-122 strict XPASS; 1 environmental) | 2.1–2.3 |
| Hermetic suite, 8 PRs, Windows | FAIL (80 failed / 29 errors / 3252 passed) | 2.6 |
| Hermetic suite, 8 PRs + #84 fixes, Windows | **PASS (3663 passed, 0 failed)** | 2.8 |
| Hermetic suite on clean Linux (continue past collection errors) | FAIL on all trees. Master 1741 passed / 3 failed / 9 errors (all from missing PIL/cv2/playwright). 8 PRs 2975 / 82 / 38 errors (B6 binding unverifiable for non-root). 8 PRs + #84 fixes 3312 / **40** / 9 errors (containment hook breaks on Linux, AUD-1211-036) | L1, L2 |
| Deploy units / runbook sync (P8) | FAIL (3 tests); fixed in merge12 | 2.6, 2.8 |
| `deploy/systemd/jarvis.service` | FAIL: runs `python -m main`, which does not exist | V1 |
| WSL2 install path | NOT TESTED (virtualization off: HCS_E_HYPERV_NOT_INSTALLED) | W1 |
| Windows installer / signing | NOT IMPLEMENTED (desktop-only installer script, never built, unsigned) | agent-3 |
| Taint scan | 0 CRITICAL; master 10 HIGH, merge12 16 HIGH | 2.5, 2.9 |
| Lint / type / dependency audit | NOT RUN (ruff, mypy, pip-audit not installed; installing not authorized) | Phase 0 |
