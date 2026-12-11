# JARVIS — Independent Audit Report (2026-12-11)

**Auditor:** Claude (lead), with 6 read-only Opus agents for code inspection. Every runtime result was produced by the lead.
**Commissioned by:** Aditya (owner).
**Mode:** read-only. No fixes; no repo, branch or config changes. The integrity proof is in §19.
**Companion files** (same folder):
- `ROADMAP-TO-VISION-2026-12-11.md`: the main deliverable;
- `VISION-SCORECARD.md`;
- `FEATURE-MATRIX.md`;
- `FINDINGS-AUD-1211.md`: AUD-1211-NNN;
- `COMMAND-LOG.md`: every command, exit code and log path;
- `agent-1…6-*.md`;
- `VISION-ITEMS.md`.

**Evidence words used here:**
- *inspected*: code read (E1);
- *executed*: a command was run;
- *reproduced*: a behaviour was shown by running it (E2);
- *unverified*: not run.

Labels: [SIMULATED] = sim harness with stand-in services; [TEST-WAIVER] = in-process with the TEST-ONLY emulated B6 binding and the sim preflight waiver. Neither counts as production evidence.

---

## 1. Executive summary

- **What exists:**
  - a strong, well-tested **governance kernel** (H0: KillSwitch, AutonomyDial, ScopeGuard, AuditLog, RecoveryAuthorizer) on master;
  - in 8 unmerged draft PRs, a **platform layer** (daemon, mission engine, queue, API, CLI, tools, sim) that routes every step through that kernel.
- **What works (reproduced):**
  - fail-closed behaviour throughout: corrupt safety DB → halted; tamper and row deletion detected; OBSERVE blocks tools; tier 3 never runs unattended; API rejects requests without a token, caps body size and survives concurrency;
  - with all pending fixes, **3663 tests pass on Windows**, but **40 fail on a clean Linux host**, mainly because the #84 containment hook breaks there (AUD-1211-036);
  - the scenario sim passes 41/41 **[SIMULATED]**;
  - under the test waiver, a queued task flows planner → gates → real command → audit log.
- **What does not work:**
  - **On this Windows laptop the production daemon refuses to start** (KillSwitch latches; the kernel needs a Linux host).
  - WSL2 cannot start (virtualization off) and Docker is absent, so no Linux runtime is available.
  - The 8 PRs **alone** are red on Windows (80 failed / 29 errors); only the unpushed #84 fix branches make them green.
  - There is no way to submit a task.
  - JARVIS **committed directly onto the original repo's branch** (AC3 FAIL).
  - **A running child survived a halt.**
  - `/api/halt` returns 500 on Windows.
- **What is missing for the first product (Night Shift):** repo isolation, container sandbox, BudgetGuard, cost capture, process-tree kill on halt, Morning Report, an unattended-test-run policy.
- **Vision progress:**
  - **Night Shift acceptance: 6 % shipped / 13 % pending.**
  - Phase 1 features: 20 % / 40 %.
  - Whole vision (partial = ½): 24 % / 38 %.
  - User-operable production features: 0.
- **Maturity:** governance kernel = high-quality prototype (L-d, E2 in parts). Platform = integrated but undeployed (L-d with test waivers). Product = not yet a product. **Not deployment-ready, not production-ready.**
- **Top 5 next actions:** see §18.

## 2. Project purpose and architecture

**Purpose:** JARVIS is a local-first, persistent AI operating system ("autonomous in operation, not in authority"). The first commercial wedge is **Night Shift**: governed, bounded background work with an evidence-backed Morning Report (Vision v5.0, `VISION-ITEMS.md`).

**Actual architecture (inspected, agents 1–2):**
- `core/`, `security/`, `infrastructure/`: the H0 kernel (stdlib, SQLite). `core/mission_runner.py` is the gate chokepoint. `core/bootstrap.py` builds the Runtime and runs a strict preflight. The A0–A5 pipeline exists but has no production caller.
- `jarvis_platform/` (PENDING): `__main__.py` (`daemon [--api]|status|once|api`), `daemon/` (JarvisDaemon, MissionQueue, state), `mission/` (MissionEngine → kernel MissionRunner), `planner/` (claude/ollama/fake), `tools/` (57 tools: terminal, code, app, docs, research, batch2…), `api/server.py` (127.0.0.1:8765, token), `approval/` (client; broker on a branch), `sim/`, `eval/`, plus memory/graph/reflection/world/ambient.
- `capabilities/`: 2026-08 product-tier modules (mostly demo/library code).
- `deploy/` (PENDING): systemd units, env templates, WSL scripts, cp0708 interlock, installer script; `apps/desktop` (Tauri), `apps/phone` (PWA).

**Compared with Vision §13 (7 layers):**
- Governance (layer 5): strong.
- Planning/orchestration (layer 4) and capabilities (layer 6): broad.
- Controlled execution (layer 7): **missing** (no sandbox).
- Intelligence (layer 2): providers only, no routing, no usage.
- Experience (layer 1): CLI/API only in practice.

## 3. Repository and codebase assessment

- Five-section layout. Master `aec1c87` holds `01-CORE-ENGINE` without `jarvis_platform/`. The 8 PRs add about 24k lines in 233 files (`git diff --stat`, Phase 0).
- **Quality strengths:**
  - fail-closed design everywhere;
  - no `shell=True`, `eval`/`exec`, pickle or unsafe yaml in runtime code; parameterised SQL (agent-4);
  - extensive tests (2022 on master, 3663 pending);
  - honest-gap convention in modules.
- **Weaknesses:**
  - large amounts of built-but-unused or deferred code (A0–A5, capabilities MMI, Postgres/Redis, ambient, multi-agent, app builder);
  - several features exist only on unpushed local branches;
  - the dependency on Linux-only safety primitives is undocumented as a host requirement in user-facing docs;
  - unpinned requirements;
  - docs contradict code in the merged tree (AUD-1211-034).
- **Dead or disconnected code** (inspected):
  - A0–A5 pipeline (tests only);
  - `continuous_cycle` (no caller);
  - `MissionQueue.enqueue` (sim-only caller);
  - `graph/`, `world/`, `ambient/`, Postgres/Redis backends (not used by `build_daemon`);
  - `jarvis.service` → nonexistent `main`;
  - research agent calls actions the dispatcher lacks (agent-3 D-7).
- **Taint scan** (executed): master 0 CRITICAL / 10 HIGH; merge12 0 CRITICAL / 16 HIGH. The tool says this is "evidence, not proof".

## 4. Application startup and runtime results (executed)

| Check | Result |
|---|---|
| Install / dependencies | Host has Python 3.12.10 and 13 pip packages; no new installs allowed. The kernel needs none. The platform's optional deps (anthropic SDK etc.) are absent → those providers are UNAVAILABLE |
| Config loading | Missing or invalid `JARVIS_PLANNER_PROVIDER` → clear error, exit 78; unknown verb or `--no-strict` → exit 64 (R1, PASS) |
| Kernel preflight (Windows) | 299 ms, 7 blockers, clear text, exit 1 (R2a): correctly refuses |
| Daemon start, production (Windows) | **Refused, exit 3, KillSwitch halted at build** (R2b), on merge8 and merge12 alike |
| Daemon start, production (Linux) | **NOT TESTED**: WSL2 can't start (W1); the only provisioned Linux host is the off-limits gate VM |
| Daemon lifecycle [TEST-WAIVER] | build 0.59 s, tick 0.36 s, clean stop (M12-R4) |
| Standalone API | Up in 1.4 s, RSS 4.7 MB, 127.0.0.1 only, serves status and halt only while refused (R3) |
| Database connectivity | SQLite stores created in the data dir at start (R3 data dir: memory, missions, queue, reflection, schedule DBs); kernel stores unavailable on Windows ("store not opened") |
| Background workers / scheduler | Scheduler `check_due` runs per tick (inspected). Not exercised overnight here |
| Shutdown / restart | Clean stop; after a halt, restart refuses with exit 3 (R3.10). Crash-left RUNNING items become INTERRUPTED (inspected, agent-2) |
| Dev vs prod config | One code path; strict preflight always on; the only "dev" mode is the sim's explicit test waiver |

## 5. End-to-end user testing results

A real user on this laptop can:
- run the CLI and get clear refusals;
- start the standalone API and read status with the token;
- press HALT (which errors with 500, though the process is already halted).

They **cannot** submit a task (no route; 404) or run a mission (503 while halted). In the test-waiver journey (M12-R4/R5/AC3/R6):
- **submit:** enqueue in-process;
- **plan → gates:** real `git status` dispatched, audited with exit code and stdout;
- **tier-3 test run:** DENIED (no approver);
- **OBSERVE:** blocks everything;
- **tier-2 commit:** lands on the original branch;
- **halt:** stops new work, but not a running child.

Usability problems:
- the status snapshot hides the blockers (`preflight_blockers: []`);
- the chat reply is canned;
- error 500s appear on halt and autonomy;
- no UI is served by the standalone API (GET / → 404).

The desktop and phone apps were not tested (not built; the phone page isn't installed).

## 6. Feature-by-feature functional assessment

See `FEATURE-MATRIX.md` (about 50 rows, each with procedure, actual result and evidence ID).

Counts:
- **Kernel features:** mostly PASS.
- **Platform path:**
  - PASS only under [TEST-WAIVER] or [SIMULATED];
  - FAIL in production on Windows;
  - NOT TESTED on Linux.
- **Night Shift features** (isolation, sandbox, budget, report): NOT IMPLEMENTED.
- **Tier-1/2 capabilities** (voice, vision, smart home, messaging, sync): NOT TESTED (hardware, keys or network needed) or deferred.

## 7. Integration and workflow results

- Queue → planner → MissionEngine → MissionRunner (5 gates) → dispatcher → real subprocess → AuditLog works as one chain [TEST-WAIVER] (M12-R4).
- **Integration gaps:**
  - no production intake;
  - no approver;
  - mission steps lack an audit correlation id;
  - failed-step output is discarded (agent-2 D10);
  - reflection lessons don't reach the planner (agent-2 D12);
  - the platform ScopeGuard sees no write paths (S-6).
- The 8 PRs integrate cleanly as git merges (no conflicts) but fail together on Windows until the #84 fix branches are added (2.6 vs 2.8). That is the clearest case of "parts pass, the whole fails".
- External integrations (Claude, Ollama, Home Assistant, WhatsApp, web research): NOT TESTED (no keys or network by audit rule).

## 8. Automated verification results

| Command (cwd = tree's `01-CORE-ENGINE`) | Environment | Exit | Passed / failed / skipped / other | Notes |
|---|---|---|---|---|
| `python -m pytest -q -p no:cacheprovider --basetemp …` master | Win 11, Py 3.12.10 | 1 | 2022 / **3** / 16 skipped, 21 deselected, 26 xfailed (244 s) | 2× F-122 XPASS(strict) (known); 1× drive-dependent test, passes with temp on C: (2.3) |
| same, merge8 (8 PRs) | Windows | 1 | 3252 / **80** / 43 skipped, 24 deselected, 5 xfailed, **29 errors** (571 s) | B6 KillSwitch latch on non-Linux; 3× runbook-sync drift |
| same, merge12 (8 PRs + #84 fixes) | Windows | **0** | **3663 / 0** / 47 skipped, 25 deselected, 5 xfailed (635 s) | Reproducible clean state for M0 |
| clean Linux clone, full suite, all 3 trees | Ubuntu, Py 3.12.3, pytest 9.1.1, 2 GB | 2 | 0 run; **9 collection errors** (PIL ×8, playwright) | Capabilities tests need non-stdlib deps (AUD-1211-023) |
| clean Linux clone, `--continue-on-collection-errors` | same | 1 ×3 | master 1741/3/9E; merge8 2975/82/38E; merge12 3312/40/9E | §8a |
| `python -m tools.interpreter_trace .` | Windows | 0 | master 0 CRIT / 10 HIGH; merge12 0 CRIT / 16 HIGH | |
| `python -m jarvis_platform.sim run-all` (merge12) | Windows | 0 | [SIMULATED] 41/41, safety 14/14 (109 s) | |
| `python -m jarvis_platform.eval --providers fake` / `fake,claude` | Windows | 0 / 3 | validity 1.00, tool correctness 0.00 / claude NOT SCORED | |
| ruff, mypy, pip-audit, coverage | — | NOT RUN | tools not installed; installing not authorized | |
| Type checks / build / migrations / performance suite | — | NOT RUN | no build step; SQLite schemas created at runtime; no perf suite | |

### 8a. Linux results (clean clone, `--continue-on-collection-errors`)

| Tree | Exit | Passed / failed / skipped / other | Cause of failures |
|---|---|---|---|
| master | 1 | 1741 / 3 / 59 skipped, 12 deselected, 23 xfailed, **9 errors** (254 s) | All from missing PIL/cv2/playwright on a clean host (AUD-1211-023). No kernel failures |
| merge8 (8 PRs) | 1 | 2975 / **82** / 76 skipped, 15 deselected, 2 xfailed, **38 errors** (595 s) | B6 binding unverifiable for a non-root user (45× `rt.autonomy` None). Same pattern as Windows (AUD-1211-037) |
| merge12 (8 PRs + #84 fixes) | 1 | 3312 / **40** / 116 skipped, 16 deselected, 2 xfailed, 9 errors (791 s) | **#84 containment hook breaks on Linux**: `denied object introspection: cpython.PyInterpreterState_Clear`, "denied native extension load" (AUD-1211-036); plus PIL errors; plus flaky timing tests |
| Focused rerun ×3 (bootstrap / f108 / spawn_boundary) | 1 | merge8 264/1; merge12 263/2 then 264/1 | Different tests fail each run, merge8 included → flaky timing (AUD-1211-038) |

**Conclusion:** no tree is green on a clean Linux host. The PENDING state is green on Windows only. Making M0 green on Linux needs three things: the containment fix (AUD-1211-036), lazy or pinned optional deps (AUD-1211-023), and timing-test hardening (AUD-1211-038). Logs: `D:\jarvis-work\linux-runs\audit1211b\out`, `...\audit1211c\out` (sha256 verified by the runner; clones deleted; base VM untouched).

## 9. Edge cases and failure recovery (executed in scratch)

| Injection | Result |
|---|---|
| Missing or invalid config | Clear error, no start (R1) |
| Malformed plans (11 cases) | 9 cleanly rejected; non-dict steps crash with AttributeError (P6.1, AUD-1211-019) |
| Payload tamper in the audit DB | Detected at seq 5 (P6.3) |
| Audit row deletion | Detected via watermark (P6.4) |
| Byte-corrupted audit DB | Raises "malformed": fails loudly (P6.5) |
| Garbage safety DB | KillSwitch halted, fail-closed (P6.6) |
| Unauthorized / bad-token requests | 401 (R3.1) |
| Malformed JSON, 100 KB body | 400 / 400 (R3.4) |
| 10 concurrent reads, 10 concurrent chats | 200 ×10, 503 ×10, API alive (P6.7) |
| Halt mid-run | New work stops; **running child survives until daemon exit** (M12-R6b) |
| Restart after halt | Refused, exit 3 (R3.10) |
| Side-effecting step with an unknown outcome | Escalated, never silently re-run (M12-AC3a) |
| Database unavailable / network loss / external API down / expired sessions | NOT TESTED (no external services; no sessions in the design) |

## 10. Security and reliability assessment

- **Genuinely enforced at runtime** (reproduced):
  - token auth with constant-time compare;
  - 127.0.0.1 bind, with LAN bind refused (inspected + R3);
  - body cap;
  - no un-halt or autonomy-raise route over HTTP;
  - tier 3 never unattended;
  - OBSERVE blocks tools;
  - fail-closed kill switch;
  - tamper-evident audit.
- **Advisory, not enforced (on this host):** KillSwitch and ScopeGuard report ADVISORY on Windows (R2a); OS enforcement requires root-owned files on Linux and was not testable here.
- **Confirmed weaknesses (code-level, agent-4, spot-checked):**
  - S-1 governance DBs writable by the daemon user (High, master + PRs; AUD-1211-027);
  - S-6 ScopeGuard sees only planner-declared paths;
  - S-4 child processes survive halt and timeout (**reproduced**);
  - S-5 git runs repo-configured programs;
  - S-8 tier-1 research fetch can carry data out;
  - S-11 approval epoch;
  - unpinned dependencies;
  - API hardening gaps (SSE leak, no socket timeout).
  - S-3 (`app_run` inheriting secrets) is fixed in merge12 but present in the 8 PRs alone.
- **Potential risks (not confirmed):** see agent-4 §3. The vision's red-team list (V3) is partly covered by unit tests and 14 sim safety scenarios; categories needing a sandbox or budget (child survival, budget exhaustion, credential isolation) can't pass until L3/L4 exist.
- **Secrets:** never logged (inspected). API token file 43 chars, created in the data dir (R3).
- **Auditability:** strong (hash chain + watermark + checkpoint); evidence for reports is incomplete (no diffs; failed-step output dropped).

## 11. Performance and resource assessment (measured)

| Metric | Value |
|---|---|
| Kernel preflight | 299 ms (R2a) |
| Daemon build / tick [TEST-WAIVER] | 0.59 s / 0.36 s (M12-R4) |
| API cold start, RSS | 1.4 s, 4.7 MB (R3) |
| GET `/api/state` ×100 | p50 2.2 ms, p95 3.7 ms, max 6.4 ms (R3.8) |
| 10 concurrent GETs | 111–162 ms each, including PowerShell job overhead (P6.7) |
| AuditLog append | ≈29 ms per row up to 400 rows (P6.2); growth at large sizes untested (suspected, AUD-1211-024) |
| Test suites, Windows | master 244 s; merge8 571 s; merge12 635 s |
| Sim run-all | 109 s |
| Host | 15.7 GB RAM, about 2.3–2.9 GB free during the audit; C: 8.8 GB free |

No memory-leak test was run except the inspected SSE subscription leak (S-9). Scalability is not a concern at single-user scale. The laptop's free RAM is the practical constraint for container + VM + tests.

## 12. Documentation discrepancies (agent-5, spot-checked)

- Master docs are mostly accurate. Missing: `JARVIS_CODEX_BIN` and `JARVIS_SYSTEMCTL_BIN` are required by preflight but undocumented.
- **Merged-tree CLAUDE.md contradicts code in 6+ places:**
  - "no daemon entry point";
  - "PLANNER_PROVIDER read nowhere";
  - "units only text in runbook";
  - "three halt sources";
  - "World Model/Event Bus absent";
  - no mention of `jarvis_platform/`, `apps/`, `deploy/`.
- **Deploy and runbook issues:**
  - deploy mirrors drift from the runbook (3 failing sync tests in merge8; fixed in merge12);
  - `jarvis.service` → `python -m main` (nonexistent);
  - the platform unit is missing from the runbook;
  - the env example's "planning failed" claim is wrong (M12-R5b).
- **Records:**
  - FINDINGS.md lags the code: F-109, F-144, F-145, F-146 fixed but OPEN;
  - open counts: master 81 open (2 P0 / 19 High), merged 70 open (2 P0 / 18 High).
  - "H0 cert FROZEN" exists only off-repo; in-repo records say NOT CERTIFIED.
  - HANDOVER stopped at SS389 (2026-10-04).
  - `sim/LAST-RUN-REPORT.md` predates the 12-10 fixes.
- **Milestones not achieved:**
  - no live autonomous daemon operation;
  - no certified deployment;
  - A5 only §6 authorized (accurately documented).

## 13. Critical blockers and bugs

**Critical (A):**
- AUD-1211-001 daemon refused on Windows;
- -002 no Linux host;
- -003 no task intake;
- -005 no repo isolation (AC3 FAIL);
- -006 children survive halt;
- -007 no sandbox;
- -008 no BudgetGuard / cost capture;
- -011 no Morning Report;
- -013 no approver (test runs blocked);
- -004 preflight GO reachability (suspected).

**Bugs (B):**
- -036 containment hook breaks on Linux (P0 for M0);
- -037 B6 needs a test-only emulation;
- -038 flaky timing tests;
- -009 `/api/halt` 500;
- -010 `/api/autonomy` 500;
- -015 8 PRs red without the #84 fixes;
- -016 canned chat;
- -017 hidden blockers;
- -018 POSIX-only terminal table;
- -019 plan_safety crash;
- -020 `jarvis.service` bad module;
- -021 master red;
- -022 waiver not recorded;
- -023 clean-host test collection.

Full detail with all 10 fields: `FINDINGS-AUD-1211.md`.

## 14. Missing functionality

Night Shift:
- L2 repo isolation;
- L3 container sandbox;
- L4 BudgetGuard;
- L6 Morning Report;
- R4 usage/cost capture;
- PO1 policy file;
- task intake;
- approval path;
- installer/upgrade;
- genuine demo;
- validation with users;
- value metrics;
- editions and licensing.

Built but unwired: A0–A5, graph, world, ambient, Postgres/Redis backends, P4 features (local branches only).

## 15. User experience issues

Users face these problems today:
- the HALT button returns 500;
- status shows no blockers while the daemon is refused;
- the chat gives a canned reply;
- there is no UI from the standalone API;
- there is no install path;
- refusal messages are clear, but they don't tell a Windows user that a Linux host is required.

## 16. Quick wins

Ten S-sized items, listed in `FINDINGS-AUD-1211.md` §G:
1. Push the #84 fixes;
2. Handle halt/autonomy errors;
3. Show blockers;
4. Fix `jarvis.service`;
5. Type-check plan steps;
6. Record waivers;
7. Lazy-import optional deps;
8. Capture provider usage;
9. Harden git;
10. Pin requirements.

## 17. Prioritized remediation roadmap

→ **`ROADMAP-TO-VISION-2026-12-11.md`**:
- milestones M0–M5 with exit criteria;
- work packages WP-00a…WP-26, each with reuse paths, acceptance test, size and roles;
- the critical path;
- a day-by-day plan for 12-11…12-24;
- the stop/defer list;
- decisions D-A…D-J with recommendations;
- risks;
- traceability.

## 18. Overall maturity and completion assessment

| Question | Answer |
|---|---|
| Implemented | H0 kernel (complete, tested); platform daemon/engine/API/tools (pending PRs); broad capability libraries |
| Actually tested here | Kernel fail-closed paths (E2); API auth/limits/concurrency (E2); in-process chain [TEST-WAIVER] (E2); sim [SIMULATED]; Windows suites |
| Works end to end (production) | **Nothing** on this laptop: the daemon is refused. Linux production: unverified |
| Works only in isolated tests or waiver | Mission chain, approvals logic, sim scenarios, capability modules |
| Partially functional | KillSwitch (no child kill), audit trail (no diffs or failure output), CLI/API (no submit), providers (never live) |
| Broken | Production start on Windows; `/api/halt` and `/api/autonomy` on Windows; 8 PRs without the #84 fixes; `jarvis.service` |
| Missing | Night Shift L2/L3/L4/L6, cost, policy, installer, report |
| Not verified | Linux production daemon, B6 durable halt, preflight GO, containers, live models, all hardware/key integrations, 7-night reliability |
| Technical maturity | Kernel: strong prototype. Platform: integrated prototype. Product: pre-alpha |
| Deployment readiness | **Not ready** (no host, no installer, preflight unproven on a real host) |
| Production readiness | **Not ready** |
| Major architectural risks | (1) Linux-only safety kernel vs a Windows-laptop product goal; (2) no execution boundary, so all safety rests on Python gates; (3) governance state writable by the daemon user (S-1); (4) feature breadth far ahead of the core loop |
| **Progress vs. stated objectives** | **Night Shift (the vision's first milestone): about 6 % shipped, about 13 % with all pending work.** Whole vision: about 24 % / 38 % counting partial as half. **Not** a measure of code written: the pending 24k lines move only one vision item to complete |

**Five most important next actions:**
1. **Host decision and enable virtualization** (D-A; WP-01). Nothing in Night Shift can be demonstrated without a Linux host.
2. **Push the #84 fixes and run a per-step merge trial before Javed's return** (WP-00a). Otherwise master goes red on Windows after #83.
3. **Build repo isolation and task intake now** (WP-03, WP-02). Both are host-independent; they fix AC3 and AC1.
4. **Container sandbox + process-tree kill + BudgetGuard** (WP-04/05/06), once the host is up.
5. **Evidence capture + Morning Report with a verifier** (WP-07/08), then the 7-night acceptance run (WP-11).

## 19. Audit integrity proof

Checked at the end of the audit (2026-12-10, after removing the throwaway worktrees):

| Check | Phase 0 snapshot | End of audit | Result |
|---|---|---|---|
| 15 refs (master, 6 bundles, fix/b6-rebase-1210, 4 #84 branches, f102/f006/f002 branches) | `logs\phase0-refs.txt` | `logs\final-refs.txt` | **identical** |
| `git status --porcelain` (real repo) | `?? rel.db` | `?? rel.db` | **identical** |
| Index (`git ls-files -s`) | `logs\phase0-index.txt` | `logs\final-index.txt` | **identical** (file hash equal) |
| `rel.db` SHA-256 | `98791D5DDA39A798…` | `98791D5DDA39A798…` | **identical** |
| Throwaway worktrees `merge8`, `merge12` | created detached (no branch) | `git worktree remove --force` + `prune`: gone | **removed** (`b6fix-probe3` left untouched as instructed) |
| Linux clones `jarvis-lnx-audit1211`, `-b`, `-c` | created by the runner | deleted by the runner; `VBoxManage list vms` shows 0 | **removed**; jarvis-cleanbase and jarvis-gateb2 never started or modified |
| Probe servers (ports 8765, 8799) | — | not listening | **stopped** |
| Scratch `D:\jarvis-work\audit-1211` | — | 146 MB → 0.3 MB (logs, probe scripts, eval/sim reports kept as evidence) | **cleaned** |

**Writes made by this audit:**
- the reports folder `followups\audit-2026-12-11\`;
- the scratch area;
- the Linux runner's own folders `D:\jarvis-work\linux-runs\audit1211{,b,c}`;
- one memory pointer file plus its index line.

**What was not done:** no commits, pushes, merges, branch or config changes, pip installs, network calls, or use of keys. The detached trial-merge commits are unreferenced objects that git will garbage-collect.

---

## Appendix: Vision gap analysis (summary; full detail in `VISION-SCORECARD.md`)

| Area | SHIPPED | PENDING | Main gap |
|---|---|---|---|
| Night Shift AC1–AC8 | 6 % | 13 % | L2, L3, L4, L6 absent; AC3 FAIL; AC6 partial |
| Loop L1–L6 | 8 % | 17 % | as above |
| Phase 1 PH1.1–1.10 | 20 % | 40 % | sandbox, BudgetGuard, Morning Report, live provider |
| Stage 1 foundation | 50 % | 63 % | runtime integration on a real host; independent verification |
| Stage 2 developer partner | 19 % | 38 % | whole-repo understanding, sandboxed terminal |
| Stage 3 persistent presence | 25 % | 50 % | all partial; remote approval branch-only |
| Stage 4 commercial OS | 10 % | 25 % | editions, licensing, updates, telemetry |
| Stage 5 personal AI OS | 29 % | 36 % | deferred by vision |
| Tiers 1 / 2 / 3 | 33 / 15 / 25 % | 50 / 50 / 50 % | mostly library/sim level (L-c/L-d), none L-e |
| Governance G1–G9 | 72 % | 72 % | BudgetGuard (G7); child-kill coverage (G8); approvals (G9) |
| Whole checklist (168) | 24 % | 38 % | — |
| User-operable in production | 0 | 0 | host + intake |

**Completely implemented (11):** G1–G5, P7, P9, NS5, PH1.4, S1-gates; NS3 (pending).

**Partially implemented (pending, 106):** e.g. L1, L5, PH1.7, PH1.8, PH1.10, all Tier-1/2/3 capabilities.

**Not started (pending, 51):** e.g. L2, L3, L4, L6, MR1–MR10, PO1, R3, AC8, V1, V4, C1–C3, licensing, secure updates, whole-repo understanding.
