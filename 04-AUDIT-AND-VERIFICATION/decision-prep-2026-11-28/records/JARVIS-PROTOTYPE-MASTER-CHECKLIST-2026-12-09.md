# JARVIS prototype master checklist (2026-12-09)

**Sources:**
- Aditya's vision (the pasted tier specification);
- the canonical document c:\Users\DELL\Documents\JARVIS_Canonical_Document.pdf (sha256 2b54fe76...c4cf);
- owner decisions recorded in JARVIS-OPEN-DECISIONS-2026-11-27.md (2026-12-08/09).

**Status:** planning only. Nothing has started until Aditya says "go".

**Key decisions:**
- Demo everything promised.
- Claude API planner, plus an optional local model.
- Windows installer built only after Javed merges.
- Real-foundation stack.
- Fewer, bigger PRs.
- At most 2 Claude agents.
- Codex returns around 2026-12-11.
- A cloud Linux box and another coding agent are under consideration.
- WhatsApp sending, smart-home control and the lessons feed are approved.
- G5 hold lifted.

## 1. Foundation: AI-OS core (canonical Parts 1, 5, 8)
1. Trust/Approval Engine with tiers 0-3. Tier 3 (send, spend, deploy, delete) always asks. The kernel exists.
2. Identity system: stable IDs. Exists; extend.
3. Permission model: resources, scopes, actions, roles.
4. Audit & approval log. Exists.
5. Event Bus (Redis Streams or NATS).
6. Agent Registry / Tool Registry with permission scopes.
7. Memory, all 6 types: working, episodic, semantic, procedural, project, preference (Postgres + pgvector).
8. Knowledge graph.
9. World Model.
10. Docker Compose stack plus monitoring.

## 2. Brain (canonical 5.2, Phase 2)
11. Executive Agent.
12. Planner: Claude API plus an optional local model, then plan_safety, then the gates.
13. Task Decomposer.
14. Mission Engine.
15. Specialized agents: Software Engineering and Research first.
16. Reflection Engine live (allowlisted lessons, before/after logged).
17. "Disagree loudly" (objection log wired; F-002).

## 3. Tier 1: 16 core features
18. Voice assistant (live conversation).
19. App builder.
20. Code editor & executor loop.
21. Autonomous project mode.
22. WhatsApp messaging (Playwright; autonomous sends confirmed).
23. Computer/terminal control (sandboxed, tier-gated).
24. Internet research (multi-source synthesis).
25. Deployment.
26. Memory (auto-recall).
27. Scheduling (actually fires).
28. Document generation (reports, slides, spreadsheets, PDF).
29. Image/video understanding (Claude vision plus webcam).
30. Smart-home control (Home Assistant VM demo plus a real device, gated).
31. Multi-device sync (laptop plus phone, inside the gates).
32. Security assistant (authorized use only).
33. Reflection self-improvement.

## 4. Tier 2: feels alive
34. Continuous background presence (G5 daemon).
35. Persistent identity.
36. Initiative.
37. Consistent personality and voice.
38. Visible internal state.
39. Ambient presence (voice, light, phone).

## 5. Tier 3: demo slices, always gated
40. Full app from one sentence (requirement, architect, engineers, tests, deploy).
41. Unsupervised improvement (logged, reviewable, reversible).
42. Communicate on your behalf (tier 3).
43. Server/cloud management (tightest review).
44. Multi-agent coordination.
45. Personal CTO.

## 6. Tier 4
46. The quiet feature (trusted off) = the kill switch. DONE (B6 89/89).
47. Everything else: vision and roadmap only.

## 7. Non-negotiable principles (must hold everywhere)
48. Scope over omniscience.
49. Approval scales with stakes.
50. Disagree loudly, never override.
51. Everything auditable.
52. Capability and autonomy are separate dials.
53. Proposes scope, never grants it.
54. "Feels alive" is engineering.

## 8. Delivery
55. Tauri desktop app (chat/voice, live gates, audit, autonomy dial, kill switch, approvals).
56. Signed Windows installer, built from main after Javed merges.
57. Phone access.
58. Demo script plus backup video.
59. One-pager plus deck (after 2026-12-21).

## 9. Housekeeping
60. Stage A leftovers: NTI experiments, F-115, F-144 registration, B-6 deferral, answer sheets for Javed, merge-guide refresh, register hygiene, scanner audit.
61. Javed reviews and merges everything.
62. Production server deployment (blocked by F-093/F-094).

## 10. Added on re-check: canonical document
63. Phase 0 infrastructure, Professional tier: home server, GPU workstation, NAS RAID, WireGuard VPN, encrypted off-site backup.
64. Local-first rule (the Claude API is the owner's exception; the local-model path is kept).
65. Rest of the stack: TypeScript UI/API, MinIO, Prometheus + Grafana, structured logging.
66. Volume I specs: Identity, Permission, Trust & Approval, Audit log, Event Bus.
67. Part 9 decisions: Mission Engine data model and state machine; first 3 tools before a Tool SDK; first 3 agents before an Agent SDK.
68. Engineering philosophy as a working rule (stable interfaces, rule of three, frozen identities, persist intent, Fixed/Emerging/Disposable labels).
69. Tier 3 sub-agents from 5.7:
    - Requirement Interpreter, Software Architect, Testing and Deployment agents;
    - Learning Manager and Strategy Optimizer;
    - Communication Agent, Relationship Manager and Tone Analyzer;
    - Infrastructure Agent, Cloud Manager and Health Monitor.
70. Evaluation harness (multi-provider scoring; NOT_DONE_YET I-1).

## 11. Added on re-check: project state
71. Fix or disclose the open findings: 81 open, including 2 P0 and 19 High (F-002, F-006, F-102 approval authentication, F-096, F-103, F-105, F-107, F-132, F-098/F-099, F-118, F-144/F-145...). The demo's safety claims must not rest on unfixed weaknesses.
72. Windows safety is advisory, not OS-enforced. Run the core in WSL2/Linux on the laptop, or disclose dev mode.
73. Aditya's pending decisions: F-145; the mistyped-HALT-folder candidate; triage of #49's 2 new HIGH findings; the F-102 questions.
74. Secrets handling: API key, WhatsApp session and Home Assistant token in the OS keychain, never in the repo or logs.
75. WhatsApp terms-of-service risk: use a spare number.
76. Green master plus required CI after the merges; branch protection stays on.
77. Backups and protection: backup bundle refresh, VeraCrypt pen drive, VBS/HVCI back on after #45-#47.
78. Demo privacy: demo data and accounts only.
