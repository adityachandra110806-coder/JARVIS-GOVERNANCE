# VISION SCORECARD — JARVIS Vision v5.0 vs. actual state (audit 2026-12-11)

Scope: every item in `VISION-ITEMS.md` (168 scored items + Tier 4 listed). Base mapping = `agent-6-vision-map.md` (E1, file:line for every row). This file **corrects** it with runtime evidence from `COMMAND-LOG.md` (E2 where reproduced).

Trees:
- **SHIPPED** = master `aec1c87` (what is merged today).
- **PENDING** = the 8 draft PRs **plus** the 4 local #84 fix branches = trial merge `merge12` (`b74ce9a`). This is what lands if M0 completes. (The 8 PRs alone, `merge8` `a1b85e5`, are red on Windows — 80 failed / 29 errors — so they are not a usable state by themselves.)

Status key: **C** complete · **P** partial · **NS** not started · **DEF** deferred by vision §7.3 (scored by its code status, listed separately).
Six-level key: L-a code exists · L-b implemented · L-c works alone (tests) · L-d wired together · L-e a user can operate it · L-f deployable.
Evidence: E1 inspected · E2 reproduced (this audit ran it).

---

## 1. Headline numbers

| Measure (method) | SHIPPED | PENDING | Notes |
|---|---|---|---|
| **(a) Night Shift acceptance §9, AC1–AC8** (each 0 / 0.5 / 1) | **0.5 / 8 = 6 %** | **1.0 / 8 = 13 %** | The vision's own definition of "first product proof". AC3 git-safety reproduced as **FAIL**. |
| **(b) Minimum loop §7.1, L1–L6** (0 / 0.5 / 1) | 0.5 / 6 = **8 %** | 1.0 / 6 = **17 %** | L2 repo isolation, L3 sandbox, L4 BudgetGuard, L6 Morning Report: no code at all. |
| **(c) Phase 1 commercial PH1.1–PH1.10** (C=1, P=0.5) | 2.0 / 10 = **20 %** | 4.0 / 10 = **40 %** | Only PH1.4 (H0 governance) is complete. |
| **(d) Delivery stages** (sub-bullets, C=1, P=0.5) | S1 50 % · S2 19 % · S3 25 % · S4 10 % · S5 29 % | S1 63 % · S2 38 % · S3 50 % · S4 25 % · S5 36 % | S1 = governed foundation is the most advanced stage. |
| **(e) Capability tiers** (C=1, P=0.5; Tier 4 excluded) | T1 33 % · T2 15 % · T3 25 % | T1 50 % · T2 50 % · T3 50 % | PENDING tiers are almost all **P at L-c/L-d, sim-only**. |
| Whole checklist, 168 items (C=1, P=0.5) | (10 + 61×0.5)/168 = **24 %** | (11 + 106×0.5)/168 = **38 %** | Item counts: SHIPPED 10 C / 61 P / 97 NS; PENDING 11 C / 106 P / 51 NS (stage rows re-counted 2026-12-10; agent-6 first pass had 60/98 and 104/53) |
| **Items a user can operate in production today (L-e)** | **0** | **0** | Strictest measure. On this Windows laptop the production daemon is refused (R2, exit 3); no Linux host is available to show otherwise. |

**How to read this.** The broad percentages (c–e and the 168-item total) count every PARTIAL as half, and most PENDING partials are libraries with unit tests or sim-only wiring. **The honest headline is (a): Night Shift is about 6 % done on master and about 13 % with all pending work merged.** The governance kernel (Stage 1) is the real asset: five gates complete and reproduced fail-closed.

None of these are code-volume percentages. The PENDING tree adds about 24k lines (`jarvis_platform/`, `deploy/`, `apps/`), but that moves only 1 item to COMPLETE (NS3, bounded plans).

---

## 2. Night Shift acceptance criteria (§9) — the scoring that matters most

| ID | SHIPPED | PENDING | Score S / P | Evidence |
|---|---|---|---|---|
| AC1 daemon starts, accepts task, shuts down | NS: no daemon (`route_entrypoint` is one step per process) | P: lifecycle, strict preflight, durable queue, exit codes exist. **Production start refused on Windows** (R2: KillSwitch latched at build, 7 blockers, exit 3). With the test waiver it starts, ticks and stops (M12-R4). No production task intake: `enqueue` is called only from `sim/scenarios.py:511` (V3); POST `/api/tasks` = 404 (R3.6). Linux production start: NOT TESTED (no provisioned host) | 0 / 0.5 | R2, R3.6, M12-R4, V3 |
| AC2 isolation outside approved env | NS | NS: app-level workspace containment only. Code says "NOT A FULL SANDBOX" (`tools/_common.py:97`, V2). The containment3 Job Object labels itself "best-effort, NOT a security sandbox" (M12-R6) | 0 / 0 | V2, M12-R6 |
| AC3 original tree unchanged | NS | **FAIL (E2)**: unattended tier-2 `git commit` moved the workspace repo's own branch (`c51323a → f279d7f`, M12-AC3b). No copy/worktree mechanism exists (V8) | 0 / 0 | M12-AC3b, V8 |
| AC4 real task completes in sandbox | NS | NS: no sandbox. Real tasks do run (a git command was dispatched, M12-R4), but not sandboxed. Running tests (tier 3) is blocked: no approver | 0 / 0 | M12-R4 |
| AC5 limits stop execution | NS | NS: no BudgetGuard. Only per-command timeouts, plan caps (P6.1 reproduced 25-step / 3-high-risk caps) and 2 re-plans | 0 / 0 | P6.1, V8 |
| AC6 KillSwitch stops work incl. children | P: blocks new dispatch (route path, tests); children not killed | **P (E2)**: halt blocks new missions (R3.10, M12-R6 "tick after trip: halted"). **A running child kept serving after trip + tick** and died only when the daemon exited (M12-R6b). `/api/halt` returns 500 on Windows (R3.9) | 0.5 / 0.5 | R3.9, R3.10, M12-R6b |
| AC7 report matches exit codes and diffs | NS | NS: no report generator. The audit log does hold real returncode/stdout for successful steps (M12-R4); failed steps keep only reason text; no diff capture | 0 / 0 | M12-R4 |
| AC8 7 consecutive useful nights | NS | NS (NOT TESTED by definition) | 0 / 0 | — |
| **Total** | | | **0.5 / 1.0 of 8** | |

---

## 3. Minimum loop L1–L6 (§7.1)

| ID | SHIPPED | PENDING | Level reached | What is missing |
|---|---|---|---|---|
| L1 daemon entry | NS | P | L-d with test waiver; **FAIL in production on Windows (E2)**; Linux unverified | Host that passes strict preflight (Linux/WSL2); `submit` CLI/API verb feeding `MissionQueue`; per-task working dir |
| L2 approved repo prep | NS | NS | — | Worktree/clone on a dedicated branch; original read-only; AC3 test |
| L3 container sandbox | NS | NS | design doc only (OS-SANDBOX-DESIGN-1210.md); Docker absent on host | Container runner + §7.2 validation list |
| L4 external BudgetGuard | NS | NS | — | Wall-clock, retries, steps, tokens/cost, kill at limit; usage capture (`ClaudeProvider` ignores usage, V4) |
| L5 KillSwitch | P | P | L-d for new work (E2); child kill only on daemon exit (Windows, E2) | Kill the child tree on trip; scheduler/background coverage; Windows durable halt (R3.9) |
| L6 Morning Report | NS | NS | — | Generator from AuditLog + mission_steps + captured exit codes/diffs; verified vs model-explained flag |

---

## 4. Section-by-section counts (C / P / NS), corrected

Corrections to agent-6 from runtime evidence:
- AC3: was "NS"; now **FAIL (E2)**. Still scored 0.
- L1 / PH1.1 / S3 background daemon: stay P, but the level is capped at "L-d with test waiver" because **production start fails on Windows (E2)**.
- G1 KillSwitch: stays C at the kernel level, but halt over the API is broken on Windows (500) and children survive (E2).
- PENDING here means merge12. The 8 PRs alone are red on Windows.
- V2 genuine demo: sim 41/41 is [SIMULATED] and does not count.

| Section (items) | SHIPPED C/P/NS | PENDING C/P/NS | SHIPPED % | PENDING % |
|---|---|---|---|---|
| Principles P1–P11 (11) | 2 / 6 / 3 | 2 / 7 / 2 | 45 % | 50 % |
| Tier 1 T1.1–T1.9 (9) | 0 / 6 / 3 | 0 / 9 / 0 | 33 % | 50 % |
| Tier 2 T2.1–T2.10 (10) | 0 / 3 / 7 | 0 / 10 / 0 | 15 % | 50 % |
| Tier 3 T3.1–T3.8 (8) | 0 / 4 / 4 | 0 / 8 / 0 | 25 % | 50 % |
| Night Shift workflow NS1–NS10 (10) | 1 / 2 / 7 | 2 / 4 / 4 | 20 % | 40 % |
| Morning Report MR1–MR10 (10) | 0 / 0 / 10 | 0 / 0 / 10 | 0 % | 0 % |
| Loop L1–L6 (6) | 0 / 1 / 5 | 0 / 2 / 4 | 8 % | 17 % |
| Acceptance AC1–AC8 (8) | 0 / 1 / 7 | 0 / 2 / 6 | 6 % | 13 % |
| Routing R1–R4 (4) | 0 / 1 / 3 | 0 / 3 / 1 | 13 % | 38 % |
| Policy PO1–PO3 (3) | 0 / 2 / 1 | 0 / 2 / 1 | 33 % | 33 % |
| Governance G1–G9 (9) | 5 / 3 / 1 | 5 / 3 / 1 | 72 % | 72 % |
| Architecture A1–A7 (7) | 0 / 3 / 4 | 0 / 6 / 1 | 21 % | 43 % |
| Stages S1–S5 sub-bullets (37) | 1 / 15 / 21 | 1 / 27 / 9 | 23 % | 39 % |
| Phase 1 PH1.1–PH1.10 (10) | 1 / 2 / 7 | 1 / 6 / 3 | 20 % | 40 % |
| Phase 2 + 3 bullets (18) | 0 / 10 / 8 | 0 / 15 / 3 | 28 % | 42 % |
| Commercial / validation C1–C4, V1–V4 (8) | 0 / 2 / 6 | 0 / 2 / 6 | 13 % | 13 % |
| **Total (168)** | **10 / 61 / 97** | **11 / 106 / 51** | **24 %** | **38 %** |

Tier 4 (13 research directions): all NOT STARTED, by design excluded from percentages.

---

## 5. What is COMPLETE (the 11 C items, PENDING)

G1 KillSwitch · G2 AutonomyDial · G3 ScopeGuard · G4 AuditLog · G5 RecoveryAuthorizer/BlastRadius · P7 auditable actions · P9 capability vs autonomy separation · NS5 governance checks per step · PH1.4 H0 governance · S1 five gates · NS3 bounded plan (PENDING only).

Runtime proof gathered in this audit:
- AuditLog detects payload tamper and row deletion (P6.3, P6.4).
- KillSwitch fails closed on a corrupt DB (P6.6).
- plan_safety caps hold (P6.1).
- OBSERVE blocks tool calls (M12-R5a).
- Tier 3 is never unattended: "absence is not consent" (M12-R4).
- The API requires a token (R3.1).

## 6. What is PARTIAL — most important ones for Night Shift

L1 daemon (no intake, Windows refused) · L5/AC6 KillSwitch (children survive a halt) · PH1.7 one model provider (Claude/Ollama code, never run live, no usage capture) · PH1.8 CLI (no submit/report verbs) · PH1.10 audit trail (no stdout for failures, no diffs, no step↔audit correlation id) · NS8 evidence · NS9 inspect/stop (no reject path) · P5/G9 approvals (broker only on branch `feat/f102-approval-broker`) · PO2 enforcement (best effort; S-6: ScopeGuard sees only declared write_paths) · S4 install (`deploy/wsl/*`, installer never built; `jarvis.service` runs a non-existent module).

## 7. NOT STARTED — required for Night Shift

L2 repo isolation · L3 container sandbox · L4 BudgetGuard (G7, P8, NS7) · L6 Morning Report (MR1–MR10, NS10, PH1.9) · R4 usage/cost capture (vision: "from day 1") · PO1 `jarvis.policy.yaml` · AC8 repeatability · V1 5-user validation · V2 genuine (non-simulated) demo · V4 value metrics · C1–C3 editions/licensing.

## 8. Built but deferred or not needed by the vision (stop/defer candidates)

Smart-home, WhatsApp/messaging, multi-agent + agent SDK, NL app-builder pipeline, voice loop, vision/video, cross-device sync + phone PWA + ambient presence, desktop Tauri app, infra provision/scale/heal + CTO + learning, Redis/Postgres/compose stack, the A1–A5 continuous-cycle pipeline, the Codex/F-108 dispatcher stack (Codex banned; deadline/killpg code reusable), the event taxonomy, the capabilities MMI modules. Paths are in agent-6 §16.
