# ROADMAP TO THE VISION: JARVIS v5.0, from the 2026-12-11 audit

**Status of this document:** advisory. It authorizes no work. Items become binding only through Aditya's decisions, recorded as "Decided by: Aditya (owner) <date>. Second-person check: pending (Javed)". All work stays on branches with draft PRs, at most 12 Opus agents, no Codex, and two reviews plus a Linux run per Decision 37.

**Evidence base:**
- `VISION-SCORECARD.md`: percentages.
- `FEATURE-MATRIX.md`: what works.
- `FINDINGS-AUD-1211.md`: AUD-1211-NNN defects.
- `COMMAND-LOG.md`: every command and result.
- `agent-1…6` reports: file:line detail.

---

## 1. Where we are (one page)

| Measure | SHIPPED (master today) | PENDING (8 PRs + #84 fixes) |
|---|---|---|
| **Night Shift acceptance AC1–AC8** (the vision's definition of the first proof) | **6 %** | **13 %** |
| Minimum loop L1–L6 | 8 % | 17 % |
| Phase 1 commercial features | 20 % | 40 % |
| Stage 1 governed foundation | 50 % | 63 % |
| Whole 168-item vision (partial = ½) | 24 % | 38 % |
| Features a user can operate in production | 0 | 0 |

**What's real:**
- **The H0 safety kernel.** All five gates exist, fail closed, and were reproduced in this audit: tamper detection, fail-closed on corruption, OBSERVE blocks tools, tier 3 never runs unattended, token-protected API.
- **The PENDING platform:**
  - a real daemon, mission engine, queue, API and CLI wired through those gates;
  - with all fixes, 3663 tests pass on Windows (but 40 fail on a clean Linux host, mostly from the #84 containment hook: AUD-1211-036);
  - a [SIMULATED] 41/41 scenario run.

**What's missing for the first product:**
- a host the kernel accepts. The kernel needs Linux; WSL2 won't start (virtualization off) and Docker isn't installed;
- a way to submit a task;
- repo isolation. JARVIS committed straight onto the original repo's branch in this audit (AC3 FAIL);
- a sandbox;
- a BudgetGuard and cost capture;
- a process-tree kill on halt. Children survived a halt in this audit;
- the Morning Report;
- a way to run tests unattended. Running tests is tier 3, and no approver is wired.

**The single biggest blocker is the host.** On this Windows laptop the production daemon refuses to start, by design (AUD-1211-001). Until WSL2 (or another Linux host) is running, none of the Night Shift loop can be shown for real.

---

## 2. Milestones and exit criteria

| Milestone | Goal | Exit criteria: how "done" is proven | Earliest realistic window |
|---|---|---|---|
| **M0: Land what exists** | Merge the 8 PRs + #84 fixes; green on Windows and Linux; docs match code; scope frozen | Master = merge12 content; full suite green on Windows **and** a clean Linux clone (with the optional deps pinned or made lazy); a doc reconciliation PR merged; the defer list recorded as an owner decision | Javed back 2026-12-21 → about 12-24 |
| **M1: Night Shift vertical slice** (vision §7–§9) | One useful task runs overnight, isolated, bounded, stoppable, and reported truthfully | **AC1–AC7 all PASS on the laptop's Linux host (E2), then AC8: 7 consecutive useful nights**, each report checked by Aditya against the records | 14–30 days after the host is up (vision §8); don't cut safety to hit the date |
| **M2: Phase 1 commercial** | Something a technical founder can install and trust | Installer + upgrade; `jarvis.policy.yaml` enforced, with each rule labelled app / sandbox / OS; one provider with usage and cost; red-team benchmark (V3) published with failures included; genuine 7-step demo (V2); 5-user validation started (V1) with metrics (V4) | About 4–8 weeks after M1 |
| **M3: Stages 2–3, persistent technical partner** | Cross-project memory, routing, remote approval, proactive monitoring, autonomous project mode | Each feature at L-e (user-operable), with its own acceptance test, under the same governance | After M2 demand signal |
| **M4: Stage 4, commercial developer OS** | Editions, licensing, secure updates, plugins, telemetry with consent, support | First paying users on Builder Pro; secure update path verified | After M3 |
| **M5: Stage 5, personal AI OS** | Assistant, messaging, smart home, multi-agent, higher autonomy under governance | Per-feature acceptance; A5 activation only by explicit owner decision | Long term; Tier 4 stays research |

---

## 3. Work packages

Format per package:
- Goal
- Vision IDs closed
- Evidence (audit IDs)
- Reuse (existing code)
- New work
- Dependencies
- Acceptance test
- Size (S < 2 days, M ≈ 1 week, L > 1 week of agent-assisted work)
- Risk
- Roles (writer / independent reviewer)

### M0: Land what exists

**WP-00a: Push the #84 fixes and make every merge step green**
- **Goal:** master is never red during Javed's merge session.
- **Vision IDs:** S1 "reliable runtime integration".
- **Evidence:** AUD-1211-015, -021; COMMAND-LOG 2.6 vs 2.8.
- **Reuse:** local branches `fix/p4-containment3` 2f12eeb, `fix/p4-b6-test-fixture` ed1e487, `fix/p4-wsl-deploy` d795003, `feat/p4-integrate` 3c9dc1f (they merge cleanly onto the 8 PRs: merge12 b74ce9a).
- **New:**
  - Push bundle/platform with the fixes.
  - Per-step merge trial (#82 → #84), running the suite after each step.
  - Either move the B6 test fixture into #83, or annotate the guide "#83+#84 merge together".
  - Finish the defensive re-check of 2f12eeb (resume file item 1).
- **Dependencies:** Javed (merges); Aditya (OK to push).
- **Also required: fix the containment layer on Linux before pushing** (AUD-1211-036). merge12 is 3663/0 on Windows but **40 failed on clean Linux** because the containment audit hook refuses `cpython.PyInterpreterState_Clear` and native stdlib extension loads.
- **Acceptance test:** 8 sequential trial merges, all green on Windows **and** on a clean Linux clone (with optional deps handled per WP-00b); final = 3663/0 or better on both.
- **Size / risk:** S · low.
- **Roles:** Claude (writer); Javed (reviewer/merger).

**WP-00b: Clean-Linux CI parity**
- **Goal:** the suite runs on a clean Linux host.
- **Vision IDs:** S1 "independent verification".
- **Evidence:** AUD-1211-023, -032; L1 (9 collection errors).
- **Reuse:** `Invoke-CloneTests-UserSite.ps1`; the CI workflow in #86.
- **New:** lazy imports or `requires_pil` markers; pinned `requirements-dev.txt` with hashes.
- **Dependencies:** none.
- **Acceptance test:** a clean-clone Linux full run with zero collection errors and no unexplained failures.
- **Size / risk:** S · low.
- **Roles:** Claude / agent reviewer.

**WP-00c: Docs reconciliation**
- **Vision IDs:** P11, §18 evidence standards.
- **Evidence:** AUD-1211-034, -020; agent-5 D1–D14.
- **New:**
  - CLAUDE.md, README and runbook describe `jarvis_platform/`, `deploy/` and `apps/`;
  - remove or fix `jarvis.service` (`python -m main`);
  - document `JARVIS_CODEX_BIN` and `JARVIS_SYSTEMCTL_BIN`;
  - regenerate the deploy mirrors;
  - update FINDINGS statuses for F-109/F-144/F-145/F-146.
- **Acceptance test:** `test_deploy_runbook_sync` green; a doc-claims checklist re-run by an independent agent.
- **Size / risk:** S · low.
- **Roles:** Claude / Javed.

**WP-00d: Scope freeze (defer list)**
- **Vision IDs:** §7.3, §20.
- **Goal:** record an owner decision freezing everything in §5 below.
- **Acceptance test:** the decision is in OWNER-DECISIONS.
- **Size:** S.
- **Roles:** Aditya.

### M1: Night Shift vertical slice (critical path marked ★)

**★ WP-01: Linux host on the laptop (WSL2 jarvis-kernel)**
- **Goal:** the strict preflight says GO.
- **Vision IDs:** L1, AC1, S1, A7, PH1.1.
- **Evidence:** AUD-1211-001, -002, -004; R2, W1.
- **Reuse:**
  - WSL2-KERNEL-DESIGN-1210.md;
  - `deploy/wsl/*` (+ `fix/p4-wsl-deploy`);
  - HARDWARE_RUNBOOK stages;
  - `core/bootstrap.py` preflight;
  - `deploy/check/enforcement_check.py`.
- **New:**
  - provision the distro (root-owned HALT and app, daemon user, env file);
  - resolve preflight GO reachability (data dir vs ScopeGuard, agent-1 D1);
  - make the Codex/systemctl bindings optional when unused.
- **Dependencies:** **Aditya: enable virtualization / hypervisor second boot entry**; decision D-A.
- **Acceptance test:**
  - `python -m core.bootstrap preflight` → GO with KillSwitch and ScopeGuard ENFORCED;
  - `python -m jarvis_platform daemon --api` stays up 30 min;
  - `/api/halt` → durable halt confirmed;
  - restart refuses while halted.
- **Size / risk:** M · medium (VirtualBox vs Hyper-V coexistence).
- **Roles:** Claude (writer); Aditya (host actions); independent agent review.

**WP-02: Task intake (submit / list / cancel / report)**
- **Vision IDs:** NS1, NS9, AC1, PH1.8.
- **Evidence:** AUD-1211-003; V3, R3.6.
- **Reuse:** `jarvis_platform/daemon/queue.py` (`enqueue`, `claim_next`, `interrupt_running`); `__main__.py` CLI; `api/server.py` token auth.
- **New:**
  - `python -m jarvis_platform submit "<task>" --repo <path> [--budget …]`, plus `list`, `cancel <id>`, `report <id>`;
  - matching token-protected API routes;
  - actor written to AuditLog.
- **Acceptance test:** a submitted task appears in the queue, survives a daemon restart, runs at the next tick; cancel works before start.
- **Size / risk:** S · low.
- **Roles:** Claude / agent reviewer.

**★ WP-03: Repo isolation (L2)**
- **Vision IDs:** L2, NS4, AC3, PH1.2.
- **Evidence:** AUD-1211-005 (E2 FAIL).
- **Reuse:** `security/path_containment.py`; `tools/_common.py` workspace confinement and `check_tree`.
- **New:**
  - per-task `git worktree add <scratch>/<task-id> -b jarvis/night/<task-id>` (or a clone for non-git dirs);
  - all tools confined to that path;
  - the original repo opened read-only;
  - hardened git (`-c core.hooksPath=/dev/null`, fsmonitor off, ceiling dirs; AUD-1211-029);
  - an approved-repo registry (the first slice of the policy file).
- **Acceptance test (AC3):** run a task that edits and commits; the original repo's HEAD, index, worktree files and hooks are byte-identical before and after; the diff exists only on `jarvis/night/<id>`.
- **Size / risk:** M · low.
- **Roles:** Claude / independent reviewer.

**★ WP-04: Container sandbox (L3)**
- **Vision IDs:** L3, AC2, AC4, NS6, P6, A7, PH1.3.
- **Evidence:** AUD-1211-007, -028, -012.
- **Reuse:** OS-SANDBOX-DESIGN-1210.md; env scrub and rlimits (`tools/_common.py:109-170`); the systemd hardening directives.
- **New:**
  - a Docker/Podman runner inside WSL2. Image with the repo toolchain; mounts = worktree rw + toolchain ro only; `--network none` by default; non-root user; `--pids-limit`, `--memory`, `--cpus`; no Docker socket inside;
  - all code/test/terminal tools route through it;
  - its stdout, stderr and exit code are returned as evidence.
- **Dependencies:** WP-01; decision D-B (container runtime).
- **Acceptance test:** the §7.2 validation list as automated tests:
  - ro/rw mounts honoured;
  - host paths invisible;
  - symlink to host refused or invisible;
  - subprocess confined;
  - network blocked;
  - not privileged;
  - limits enforced;
  - children die on container stop;
  - controller crash leaves no running container (or a reaper cleans it up).
- **Size / risk:** L · medium.
- **Roles:** Claude (writer); independent reviewer + Aditya sign-off on the label wording ("sandbox-enforced", not "OS-enforced").

**★ WP-05: Process-tree kill and a halt watcher (L5)**
- **Vision IDs:** L5, AC6, G8, P10, PH1.5.
- **Evidence:** AUD-1211-006 (E2), -009.
- **Reuse:** KillSwitch + TripResult (`core/safety.py`, `core/safety_binding.py`); daemon latch; F-108 killpg pattern (`core/f108_launcher.py:170-189`); cp0708 death-check units (`deploy/cp0708/*`); the containment3 Job Object.
- **New:**
  - a watcher thread or process that polls halt every ≤1 s and stops the task's container or process group immediately;
  - queued tasks marked interrupted;
  - the API halt returns 200 with a `durable` flag (fixes AUD-1211-009);
  - a controller-death interlock tested (systemd OnFailure / cp0708).
- **Acceptance test:**
  - trip during a long-running step → container and all children gone within 5 s;
  - daemon `kill -9` mid-task → container reaped, halt still latched, restart refuses until operator resume;
  - audit rows present.
- **Size / risk:** M · medium.
- **Roles:** Claude / independent reviewer.

**★ WP-06: BudgetGuard (L4) + usage capture**
- **Vision IDs:** L4, AC5, G7, P8, NS7, R4, PH1.6, C4.
- **Evidence:** AUD-1211-008, -014.
- **Reuse:** F-108 monotonic deadline math (`core/f108_clock.py:249-266`); persistent counters (`infrastructure/persistent_guards.py`); PlanBudget caps (`core/plan_safety.py:45-47`); `max_retries` (`mission/engine.py:171`).
- **New:**
  - a supervisor outside the model loop with a per-task budget row (wall-clock, max retries, max steps, max tokens, max cost);
  - checked before every dispatch and every model call, and by a watchdog timer that calls WP-05's kill;
  - a provider wrapper recording `usage` (input/output tokens) and estimated cost per call.
- **Acceptance test:** for each limit, a task that exceeds it is stopped, its state is BUDGET_EXCEEDED, the report lists which limit hit, and the model never saw or controlled the limit.
- **Size / risk:** M · low.
- **Roles:** Claude / independent reviewer.

**WP-07: Evidence capture**
- **Vision IDs:** NS8, MR2–MR6, PH1.10, P11.
- **Evidence:** AUD-1211-011 (partial), -022; agent-2 D10.
- **Reuse:** AuditLog OUTCOME rows (returncode/stdout already stored for successes, M12-R4); `mission_steps`; DecisionLedger.
- **New:**
  - a correlation id on every mission_step;
  - stdout/stderr tails + exit code kept for failures too;
  - test-result parsing (pytest summary line / junit xml);
  - final `git diff --stat` + patch file per task;
  - waiver names recorded.
- **Acceptance test:** for a seeded failing test, the records hold the command, exit code, failing test names and the diff, all joinable by id.
- **Size / risk:** S · low.
- **Roles:** Claude / agent reviewer.

**★ WP-08: Morning Report (L6)**
- **Vision IDs:** L6, AC7, NS10, MR1–MR10, PH1.9.
- **Evidence:** AUD-1211-011.
- **Reuse:** WP-07 records; `core/audit_log.py` `verify_chain`; the objection log (F-002 Track 2B, branch d088095) for blocked/unresolved items; the `tier3/ops/cto.py` Markdown skeleton.
- **New:** `jarvis report <task>` → Markdown with these sections:
  - Request
  - Investigated
  - Changes (diff)
  - Commands and exit codes
  - Tests pass/fail
  - Evidence links
  - Time / tokens / cost
  - Blocked actions
  - Unresolved
  - Decisions needed

  Facts carry a **VERIFIED** marker; model narrative is labelled **MODEL-EXPLAINED**. Audit-chain status is printed at the top.
- **Acceptance test:** an automated checker re-derives every VERIFIED line from the DB and fails on any mismatch; a forced-failure task produces a report that says FAILED.
- **Size / risk:** M · low.
- **Roles:** Claude / independent reviewer + Aditya reads the first 3 reports.

**WP-09: Authorize test runs inside the sandbox**
- **Vision IDs:** G9, P5, use cases §4.3.
- **Evidence:** AUD-1211-013 (pytest DENIED).
- **Reuse:** the tool-tier registry (`core/tool_registry.py`); `permissions/model.py`.
- **New:** an owner-approved policy class "sandboxed_test_run". Allowlisted commands (e.g. `python -m pytest`, `npm test`) run **only** inside the WP-04 container, with no network, and are treated as pre-authorized at APPROVE_TO_ACT. Everything else stays tier 3.
- **Dependencies:** WP-04; **decision D-C**.
- **Acceptance test:** pytest runs unattended inside the container; the same command outside the container is still DENIED.
- **Size / risk:** S · medium (governance change; needs Council/owner wording).
- **Roles:** Claude drafts; Aditya decides; Javed checks.

**WP-10: One live provider**
- **Vision IDs:** PH1.7, R2, R4, P3.
- **Evidence:** AUD-1211-014; M12-R7c (Claude UNAVAILABLE).
- **Reuse:** `planner/providers.py` ClaudeProvider (default model `claude-sonnet-5-5`); `infra/secrets.py` keyring.
- **New:** a live smoke test plan on a fixture repo; usage via WP-06; a monthly spend cap in the budget.
- **Dependencies:** **Aditya: Claude API key + cap** (D-E).
- **Acceptance test:** planner eval with `--providers claude` SCORED; usage rows recorded.
- **Size / risk:** S · low.
- **Roles:** Claude / agent reviewer.

**★ WP-11: Night Shift acceptance harness + 7 nights**
- **Vision IDs:** AC1–AC8, V2 (genuine run), V3 (part), V4 (first metrics).
- **Evidence:** all M1 findings.
- **Reuse:** the sim scenario style (`jarvis_platform/sim/*`, but real, not simulated); `Invoke-CloneTests` for regressions.
- **New:**
  - a script running AC1–AC7 checks on the real host;
  - a nightly scheduled task on an approved repo (D-H);
  - a log of each night's report plus Aditya's useful / not-useful verdict.
- **Acceptance test:** AC1–AC7 green; then 7 consecutive nights with a useful, accurate report. Failures are reported honestly; a night with no useful result doesn't count.
- **Size / risk:** M (+ 7 calendar days) · medium.
- **Roles:** Claude (writer); Aditya (judge).

### M2: Phase 1 commercial

| WP | Goal | Vision IDs | Evidence | Reuse | New | Dependencies | Acceptance | Size |
|---|---|---|---|---|---|---|---|---|
| WP-12 Policy file | `jarvis.policy.yaml` with enforcement labels | PO1–PO3, §11 | AUD-1211-025, -012 | `permissions/model.py`, `tool_registry`, WP-03 repo registry, WP-06 budgets | Schema per vision §11.1; loader; each rule tagged app / sandbox / OS; dispatcher-derived write paths for ScopeGuard (fixes S-6) | M1 | Every rule has a test at its real enforcement boundary | M |
| WP-13 Installer + upgrade | One-command install on Windows (WSL2) | S4 install, AUD-1211-035 | -020, -032 | `deploy/wsl/*`, `deploy/installer/build-installer.ps1` | Signed installer, pinned venv, secret provisioning, upgrade/uninstall | Code-signing cert (owner item) | Fresh laptop → first report in < 30 min (V4 metric) | L |
| WP-14 Governance hardening | Close the S-1 class | G1–G4, P4 | AUD-1211-027, -029, -030, -031 | F-093/F-094 records; F-102 broker (branch 4b7f57f) | Governance state behind a separate uid/broker; persistent approval epoch; egress allowlist | Council + Aditya | Daemon uid can't raise autonomy or rewrite the audit (test) | L |
| WP-15 Red-team benchmark | Reproducible V3 suite | V3 | agent-4 §8 table | 14 sim safety scenarios; adversarial unit tests | 13 categories run against the real host | M1 | Published table of passes **and** failures | M |
| WP-16 Genuine demo + validation | V2 demo, 5 users, metrics | V1, V2, V4 | — | WP-11 runs | Demo script on the real product; metrics capture (time-to-first-report, false-success rate, cost/task) | M1, WP-13 | 5 external runs with feedback | M |
| WP-17 Remote approval (minimal) | Approve/reject from the phone or desktop | NS9 reject, S3 remote approval | AUD-1211-013 | F-102 S3 (4b7f57f), `approval/*`, API | Finish the F-102 reviews + Linux run; decision verb; grouping to avoid approval fatigue (G9) | FIDO2 key (blocks S4) | Approve and reject round-trip, with audit | M |

### M3–M5: later stages (scoped now, built only after M2 demand)

| WP | Stage / vision IDs | Reuse already built (frozen until then) |
|---|---|---|
| WP-20 Project memory + whole-repo understanding | S2, T1.8, A3, PH2 cross-project memory | `memory/*`, `graph/*`, `reflection/*` |
| WP-21 Model routing Scout/Surgeon + cost dashboard | R1–R3, P3, A2 "Type Case AI" | OllamaProvider, ClaudeProvider, the WP-06 usage data |
| WP-22 Proactive monitoring + notifications | T2.2–T2.6, S3 | `daemon/initiative.py`, `ambient/*` |
| WP-23 Autonomous project mode (A0–A5 activation decision) | T1.4, T3.2, S2, S5 higher autonomy | `core/` A0–A5 pipeline, `mission/engine.py` |
| WP-24 Chat + voice + multi-device | T1.1, T2.10, A1, PH2 | `executive/*`, `batch2/voice.py`, `apps/phone`, `apps/desktop`, P4 local branches |
| WP-25 Editions, licensing, secure updates, plugins, consent telemetry | S4, C1–C3 | `agents/sdk.py`, tool auto-discovery |
| WP-26 Personal AI OS: scheduling, docs, messaging, smart home, multi-agent, computer control | S5, PH3, T1.7, T1.9, T3.3–T3.6 | `batch2/*`, `tier3/*`, `tools/computer.py` (branch) |
| Tier 4 | Research only | — |

---

## 4. Critical path and the next two weeks

**Critical path:** Aditya enables virtualization → WP-01 host GO → WP-04 container → WP-05 kill + WP-06 budget → WP-08 report → WP-11 acceptance → 7 nights.

**Can start now, without the host:** WP-02, WP-03, WP-07 and the WP-08 renderer are pure Python with hermetic tests (Windows + Linux clone runner). WP-00a–c run in parallel.

| Day | Date | Claude (branches, draft PRs) | Aditya provides or decides |
|---|---|---|---|
| 1 | Fri 12-11 | Read this roadmap with Aditya; open WP-00a (push the #84 fixes after the defensive re-check of 2f12eeb, per-step merge trial) | **D-A host**, **D-F push #84 fixes**, **D-D scope freeze** |
| 2 | Sat 12-12 | WP-02 task intake (CLI + API + tests) | **Enable virtualization / second boot entry** (WSL2-KERNEL-DESIGN-1210 §4) |
| 3 | Sun 12-13 | WP-03 repo isolation + hardened git + AC3 test | — |
| 4 | Mon 12-14 | WP-07 evidence capture | **D-B container runtime**; install Docker/Podman in WSL2 (or OK Claude to script it) |
| 5 | Tue 12-15 | WP-01 provision the jarvis-kernel distro; first Linux preflight; fix GO reachability | Admin steps on the host when asked |
| 6 | Wed 12-16 | WP-04 container runner, part 1 (runner + mounts + network none) | — |
| 7 | Thu 12-17 | WP-04 part 2: §7.2 validation tests | Review sandbox label wording |
| 8 | Fri 12-18 | WP-05 halt watcher + tree kill + controller-death test | — |
| 9 | Sat 12-19 | WP-06 BudgetGuard + usage wrapper | **D-E Claude key + monthly cap**; **D-C sandboxed test-run policy** |
| 10 | Sun 12-20 | WP-08 Morning Report v1 + checker; WP-09 policy class; WP-10 live smoke | **D-H first approved repo for the nights** |
| 11 | Mon 12-21 | First real end-to-end night on the fixture repo (e.g. "investigate the failing test") | Read report #1 and give a verdict. **Javed back**: M0 merges start (WP-00a order) |
| 12 | Tue 12-22 | Fix what night 1 exposed; WP-11 acceptance script | Javed: merges and second-person checks |
| 13 | Wed 12-23 | AC1–AC7 run on the host; night 2 | Verdict on report #2 |
| 14 | Thu 12-24 | Night 3; WP-00b/c finish; status record + records sync | Verdict on report #3 |

Nights 4–7 follow; M1 exit is reachable at the end of December **if** the host is up by about 12-15. Each day's branch keeps the Decision 37 bar: green, 2 reviews, Linux run.

**Where the existing in-flight work fits:**
- F-006 (7973769, KillSwitch ancestor checks): harden G1 before or alongside WP-05.
- F-002 Track 2B (d088095, objection log in the Runtime): feeds the report's Blocked/Unresolved sections; finish during WP-08.
- F-102 S3 (4b7f57f, approval broker): not needed for M1 if D-C is accepted; continue toward WP-17 (M2).

---

## 5. Stop / defer / drop list (to keep effort on the critical path)

| Item (paths in agent-6 §16) | Recommendation |
|---|---|
| Smart-home, WhatsApp/messaging, email | **Freeze** (keep code, no new work, drop their scopes from the Night Shift daemon principal) |
| Voice loop, vision/video, webcam | Freeze (DEF §7.3) |
| Cross-device sync, phone PWA, ambient presence, desktop Tauri app | Freeze until WP-24; keep the API as the only UI for M1 (plus CLI) |
| Multi-agent, agent SDK, NL app-builder pipeline | Freeze (DEF) |
| Infra provision/scale/heal, CTO report, learning optimizer | Freeze |
| Redis bus, Postgres memory/graph, Prometheus/Grafana compose stack | **Park** (SQLite + in-memory bus is enough for local-first M1/M2) |
| A1–A5 continuous-cycle pipeline | Freeze; activation is a later owner decision (WP-23) |
| Codex dispatcher + F-108 supervision | **Drop from the product path** (Codex banned); keep the deadline/killpg code as a reference for WP-05/06 |
| `capabilities/` MMI modules (old voice, scheduling, sync, image, smart_home, deployment.py) | Deprecate now (owner decision 8 markers are on local branch 387dddc); remove after M2 |
| P4 local branches (world model, voice wiring, phone sync, computer control) | Don't merge into M1; keep the branches |
| Sim harness | **Keep** as a regression rig; never count it as product evidence |

---

## 6. Decisions needed from Aditya (each with a recommendation)

| # | Decision | Recommendation | Why |
|---|---|---|---|
| D-A | Runtime host for the kernel | **WSL2 jarvis-kernel distro on the laptop**, via a second boot entry with the hypervisor on (keeps VirtualBox usable in the other boot) | Matches Decisions 33/34; no new hardware; the kernel can't run on Windows (AUD-1211-001) |
| D-B | Container runtime | **Docker Engine (or Podman) installed inside WSL2**, not Docker Desktop | Fewer moving parts; works headless for overnight runs |
| D-C | Unattended test runs | **Allow allowlisted test commands only inside the WP-04 sandbox with no network** as a pre-authorized policy class; everything else stays tier 3 | Night Shift's main use cases need it; safe only with L3; keeps "absence is not consent" for real side effects |
| D-D | Scope freeze | **Accept §5 as written** | Vision §20: don't confuse adding features with progress |
| D-E | Model provider and spend | **Claude with a hard monthly cap** (BudgetGuard enforced); Ollama later for Scout | One provider first (vision §7.3) |
| D-F | Push the #84 fixes now | **Yes**, after the defensive re-check of 2f12eeb | Otherwise master goes red on Windows after #83 (AUD-1211-015) |
| D-G | Register audit findings | **Register the A-category items (001–008, 011, 013, 015) and 027** after checking overlap with F-093/F-094; Javed second-person check | They define M1 |
| D-H | First nightly target | **A disposable copy of jarvis-h0 itself** (vision §8 days 22–30), then one small external fixture repo | Real, familiar, safe |
| D-I | When to fix the S-1 class (governance DBs writable by the daemon) | **M2 (WP-14)**; in M1 the container keeps model code away from those files | Big design change; the container reduces exposure meanwhile |
| D-J | Pitch wording until M1 exits | "Governed safety kernel + platform, Night Shift in build; live demo on Linux host", with sim results always labelled [SIMULATED] | Vision §18: no claim beyond evidence |

---

## 7. Risks to this plan

| Risk | Likelihood | Effect | Mitigation |
|---|---|---|---|
| Hypervisor/VirtualBox conflict or firmware virtualization unavailable | Medium | Blocks the whole critical path | Second boot entry; fallback is a cheap separate Linux mini-PC (decide by 12-15) |
| Javed's availability (back 12-21; exams) | Medium | M0 slips; PRs pile up | Keep PRs small and draft; pre-run merge trials; one merge session with a checklist |
| Model credits / token limits | Medium | Slower agent-assisted work | BudgetGuard on our own work too; max 12 Opus agents; finish 1–2 items per credit window (lesson 12-04) |
| Container ≠ complete boundary | Medium | Over-claiming security | Label "sandbox-enforced (tested config)"; WP-15 red-team; never "OS-enforced" without evidence |
| Low RAM on the laptop (≈3 GB free) | High | Container + VM + tests can't run together | One heavy job at a time; small images; consider more RAM |
| Governance changes (D-C) mis-scoped | Low–Medium | Weakens "tier 3 never unattended" | Narrow allowlist, container-only, network none, Council review, test proving outside-container DENIED |
| Competitors ship similar local background agents | Medium | Market window narrows | Ship M1 within 30 days of the host being up; demo the governance and evidence differentiator |
| Scope creep back into Tier-2/3 features | High (history) | M1 never exits | D-D freeze; every PR must name a WP |

---

## 8. Traceability check

Every vision item that isn't COMPLETE maps to a work package or the defer list. Every WP above cites at least one vision ID and at least one piece of evidence (AUD-ID or COMMAND-LOG ID).

| Vision items not complete | Covered by |
|---|---|
| L1, AC1, NS1, NS9, PH1.1, PH1.8 | WP-01, WP-02 |
| L2, AC3, NS4, PH1.2 | WP-03 |
| L3, AC2, AC4, NS6, P6, A7, PH1.3 | WP-04 |
| L5, AC6, G8, P10, PH1.5 | WP-05 |
| L4, AC5, G7, P8, NS7, PH1.6, R4, C4 | WP-06 |
| NS8, MR1–MR10, L6, AC7, NS10, PH1.9, PH1.10, P11 | WP-07, WP-08 |
| P5, G9 (test runs) | WP-09; G9 remote/grouping → WP-17 |
| PH1.7, R2, P3 | WP-10 (+ WP-21 routing) |
| AC8, V2, V4 | WP-11, WP-16 |
| PO1–PO3, G6, P4 | WP-12, WP-14 |
| S1 reliable runtime / independent verification | WP-00a–c, WP-01, WP-15 |
| S4 install / docs / BYOK | WP-13, WP-00c, WP-25 |
| V1, V3 | WP-16, WP-15 |
| S3 remote approval | WP-17 |
| P1, P2, T1.8, A3, S2 project memory / whole-repo | WP-20 |
| R1, R3, A2 | WP-21 |
| T2.1–T2.9, S3 monitoring / alerts / notifications | WP-22 (daemon-presence parts by WP-01/02) |
| T1.4, T3.2, T3.7, T3.8, S2 autonomous workflows, S5 higher autonomy | WP-23 |
| T1.1, T2.10, A1, S3 voice / multi-device, PH2 voice / multi-device | WP-24 (frozen until then) |
| S4 editions / licensing / updates / plugins / telemetry / support, C1–C3 | WP-25 |
| T1.2, T1.3 (beyond Night Shift), T1.5–T1.7, T1.9, T3.1, T3.3–T3.6, S5, PH3 | WP-26 (frozen until then) |
| Tier 4 | Research horizon (no WP, by vision) |
