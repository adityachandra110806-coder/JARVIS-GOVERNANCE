# JARVIS Vision v5.0 (Dec 2026) — enumerated checklist for scoring
Source: owner-pasted "JARVIS — Final Master Product Vision, Engineering Strategy & Commercial Roadmap v5.0", 2026-12-10. IDs added for audit use only.

## Principle
AUTONOMOUS IN OPERATION, NOT AUTONOMOUS IN AUTHORITY. Intelligence proposes → Governance permits → Execution performs + records. Model never the authority engine.

## Core principles (§2.3) P1-P11
P1 local-first; P2 persistent memory/continuity; P3 model-provider independence; P4 user-controlled authority; P5 risk-based approval; P6 sandboxed execution by default; P7 auditable consequential actions; P8 explicit spending/resource limits; P9 capability vs autonomy separation; P10 system-wide emergency stop; P11 honest reporting.

## Tier 1 Core Intelligence & Execution (§3)
T1.1 conversation: text+voice, follow-ups/clarification, context-aware, interruption, multiple providers
T1.2 AI application builder: web/mobile/desktop apps, structure, logic, run tests, iterate, deploy assist
T1.3 code editor & execution: read repos, generate/edit, execute in controlled env, inspect output, diagnose, apply authorized fixes
T1.4 autonomous project mode: goal→tasks→dependencies→sequential exec→progress→re-plan→final report
T1.5 computer & terminal control: approved apps, terminal, files, dev env, automate workflows
T1.6 research: multi-source search, compare, summarize, context, reports
T1.7 personal productivity: scheduling/reminders, calendar/tasks, documents, reports/presentations/spreadsheets, notifications
T1.8 persistent memory: preferences, project knowledge, task history, decisions, ops history, continuity
T1.9 additional: image/video understanding; smart-home; multi-device sync; authorized security testing; deployment assist; messaging

## Tier 2 Persistent Presence (§3)
T2.1 always-on background presence; T2.2 monitoring approved resources; T2.3 persistent identity/session continuity; T2.4 proactive alerts; T2.5 deadline/project monitoring; T2.6 stalled-work detection; T2.7 reflection & memory consolidation; T2.8 visible task/execution state; T2.9 consistent personality; T2.10 ambient presence across devices

## Tier 3 Advanced Autonomy (§3)
T3.1 complete apps from NL goals; T3.2 complex dev workflows; T3.3 multi-agent coordination; T3.4 communicate on user's behalf (authorized domains); T3.5 manage approved servers/infra; T3.6 personal CTO/advisor; T3.7 learn from execution history (controlled reflection); T3.8 improve planning over time

## Tier 4 Research (§3) — listed, excluded from %
neural interfaces, lifelong archive, predictive modelling, counterfactual sim, discovery, autonomous research, fabrication, robotics, AR, apprenticeship, translation, co-creation, legacy archive

## Night Shift workflow (§4.2) NS1-NS10
NS1 user gives task; NS2 inspect approved project; NS3 bounded plan; NS4 isolated working env; NS5 governance checks proposed actions; NS6 runs in approved sandbox; NS7 budget/execution limits active; NS8 records progress+evidence; NS9 user can inspect/stop/reject; NS10 Morning Report
Use cases (§4.3): failing tests, error analysis, repo review, bug causes, propose fixes, run approved tests, dependency review, docs, change summaries, PR drafts, local env failures
Morning Report content (§4.4) MR1-MR10: request; investigated; changes; commands/tests run; pass/fail; evidence; time+model budget used; blocked actions; unresolved; decisions needed — verified vs model-explained distinguished

## Minimum Working Night Shift loop (§7.1) L1-L6  [PRIMARY MILESTONE]
L1 local daemon entry point (accepts task, lifecycle, state)
L2 approved repository preparation (isolated copy / dedicated branch; original tree protected)
L3 container sandbox (mounts, privileges, network, resource limits)
L4 external BudgetGuard (wall-clock, retries, task execution, token/provider usage, termination at limit; model not self-enforcing)
L5 KillSwitch (user/external stop; child processes; controller failure)
L6 evidence-backed Morning Report (from records, exit codes, test results, git diffs)
§7.2 container validation list: ro/rw mounts, FS visibility, symlinks, subprocess, network, privileges, resource limits, child termination, controller failure
§7.3 deferred: Scout/Surgeon routing, Telegram/Discord bridge, cross-project memory, demo onboarding, multi-agent, full assistant, advanced voice, smart-home, advanced app builder (record usage/cost from day 1)

## Acceptance criteria (§9) AC1-AC8
AC1 Daemon starts, accepts task, shuts down reliably
AC2 Isolation: agent cannot access files outside approved env (tested config)
AC3 Git safety: original working tree unchanged
AC4 Execution: ≥1 real task completes inside sandbox
AC5 Budget: configured limits stop further execution
AC6 KillSwitch: work stops incl. covered child processes
AC7 Reporting: report matches actual exit codes + git diffs
AC8 Repeatability: 7 consecutive nights useful, reviewable runs

## Model routing & cost (§10) R1-R4
R1 Local Scout; R2 Frontier Surgeon; R3 escalation logic; R4 cost transparency (model, reason, tokens, est/actual cost, total, results); BYOK

## Policy (§11) PO1-PO3
PO1 declarative jarvis.policy.yaml (repos/dirs, ops, restricted paths, tools, network, time, spend, retries, approvals, background bounds); PO2 policy enforced across shell/subprocess/symlink/alt paths/integrations; PO3 label app-level vs sandbox vs OS enforced

## Governance (§12) G1-G9
G1 KillSwitch; G2 AutonomyDial; G3 ScopeGuard; G4 AuditLog; G5 RecoveryAuthorizer/blast radius; G6 every consequential path through gates; G7 BudgetGuard (tokens/spend, duration, retries, loops, parallel, resources, stop conditions); G8 system-wide KillSwitch coverage (interactive, background, scheduled, queued, autonomous, subagents, integrations; survives controller failure; tests: halt, propagation, queued, children, restart, persistence, reauth, audit); G9 risk-scaled approval design (table) + approval-fatigue avoidance (grouping)

## Architecture (§13) A1-A7
A1 Experience (web, desktop, CLI, voice, mobile, ambient); A2 Intelligence ("Type Case AI" provider layer, routing, reasoning, research, planning, provider independence); A3 Memory (personal, project, operational, task history, structured knowledge, reflection, provenance); A4 Planning/Orchestration (mission planning, decomposition, deps, agent coordination, scheduling, progress, recovery planning); A5 Governance/H0 (+BudgetGuard); A6 Capabilities (coding, terminal, files, research, app building, docs, messaging, scheduling, infra, smart home, APIs/plugins); A7 Controlled execution (sandboxes, containers, VMs, Linux, processes, FS, DBs, APIs, hardware)

## Delivery stages (§14) S1-S5
S1 Reliable governed foundation: H0 5 gates, governed execution, reliable runtime integration, independent safety verification
S2 Developer AI partner: Type Case AI, whole-repo understanding, project memory, sandboxed terminal, code gen/edit, build/test, diagnosis/fixes, autonomous project workflows
S3 Persistent presence: background daemon, monitoring, proactive alerts, memory+reflection, scheduling/queued work, notifications, remote approval bridge, voice+multi-device
S4 Commercial developer OS: install/upgrade, Community/Builder Pro editions, BYOK + local models, licensing, secure updates, multi-device sync, docs/onboarding, plugins, support, consent telemetry
S5 Broader personal AI OS: assistant, docs/media, smart-home/messaging, multi-agent, higher autonomy under governance, robotics/AR, frontier research

## Commercial phases (§15)
PH1 Governed Night Shift: PH1.1 local daemon+task runtime; PH1.2 approved project workspaces; PH1.3 sandboxed background exec; PH1.4 H0 governance; PH1.5 system-wide KillSwitch; PH1.6 BudgetGuard; PH1.7 one model provider; PH1.8 CLI; PH1.9 Morning Report; PH1.10 task+execution audit trail
PH2 Persistent Technical Partner: voice+text, cross-project memory, proactive monitoring, reflection, visible state, autonomous project mode, research, app building, multi-device, routing
PH3 Personal AI OS: scheduling/calendar, documents, authorized messaging, smart-home, PKM, multi-agent, broader computer control, CTO/assistant

## Commercial / validation (§16-17)
C1 Community edition; C2 Builder Pro; C3 Founder Pass; C4 BYOK cost separation; V1 5-user validation; V2 genuine demo (7 steps); V3 governance red-team benchmark (prompt injection, scope escape, unauthorized file access, budget exhaustion, infinite retry, killswitch, daemon restart, child survival, credential isolation, approval replay, malformed requests, failed recovery, policy bypass); V4 value metrics (time-to-first-report, completion %, evidence-supported %, false-success rate, intervention freq, cost/task, time saved, WAU, retention, conversion)

## Evidence & dev rules (§18-19)
E0 reported / E1 inspected / E2 reproduced / E3 independently verified / E4 closure.
Six levels: L-a code exists; L-b implemented; L-c works independently; L-d works together; L-e user can operate; L-f deployable.
