# Platform audit fixes: summary (2026-12-10)

**Result:** PR #84 (bundle/platform) moved from c888993 to **3b2c206** and was pushed. The PR is still a draft. Summary comment: https://github.com/adityachandra110806-coder/JARVIS/pull/84#issuecomment-7565990094

## What happened
1. **Audit.** 8 read-only Opus auditors (AUDIT-*.md) found the code real, not hallucinated, but every P1-P6 exit criterion was NOT MET as wired. They listed 113 candidate issues (ISSUES-BY-SEVERITY.md: 25 High, 45 Medium, 43 Low, 0 Critical). None are registered; registering is the owner's decision.
2. **Fixes.** 5 Fable 5 fixers, one per area, worked on local branches. Their reports are FIX-P1.md, FIX-P2-P4A.md, FIX-P4B.md, FIX-P3-P6.md and FIX-P5.md.
3. **Integration.** The lead merged them into fix/platform-audit-1210. There was one conflict, in `__main__.production_dispatcher`; both protections were kept (build tools plus `principal=daemon_principal()`). The lead then:
   - wired the sim like production;
   - fixed the F17 false pass;
   - updated the scenarios whose behaviour became correct (S01, S04, S07, F04, F10, F12, F17, F22; each has a written reason);
   - added the objection-log visibility (owner decision 6);
   - fixed cross-branch test fallout.
4. **Review.** An independent Opus reviewer returned PASS-WITH-FIXES with 1 Medium + 5 Low (REVIEW-FIXES-1210.md). An Opus fixer fixed all 6 (FIX-REVIEW-1210.md). The Medium was that an UNCONFIRMED WhatsApp send was retriable; it is now final and never retried.
5. **Owner decisions** are in OWNER-DECISIONS-2026-12-10.md (6 decisions; Javed's check pending).

## Verification at 3b2c206 (lead ran these, Windows)
| Check | Result |
|---|---|
| tests/platform | 687 passed, 15 skipped (base 411 / 12) |
| Hermetic kernel suite | 2034 passed, 2 failed (pre-existing F-122 AUX: XPASS(strict), identical to base): no regressions |
| Sim run-all | [SIMULATED] 41/41, safety 14/14, 0 false passes |
| interpreter_trace jarvis_platform | 0 CRITICAL, 4 HIGH (same 4 as base) |
| Kernel diff vs c888993 (core/security/infrastructure) | empty |
| Auditor probes before/after (all 4 named + exp_*, re-run on 3b2c206) | PROBES-BEFORE-AFTER.md: every reproduced bug is refused or fixed, EXCEPT code_run writing outside the workspace (sandbox deferred) |

## Exit criteria now (honest)
| Phase | Status |
|---|---|
| P1 foundation | In-process parts work and are tested. The Postgres/Redis/MinIO stack is unwired and unrun (needs Docker). Memory search is still lexical (no real embedder). |
| P2 brain | An English request is planned against the real tools, goes through the gates, and stops at "awaiting approval" for tier 3. No real LLM has run (needs an API key). No provider has been scored for real. |
| P3 body | Restart survives; preflight bypass closed; deploy files fixed. ENFORCED has not been shown on a real host (needs WSL2/server; F-093/F-094 open). |
| P4 capabilities | Bugs and tier bypasses fixed. Most capabilities have still not done a real task (backends, keys and hardware missing). No sandbox. |
| P5 Tier-3 | Approvals are bound and correct when an approver exists. Production has none until F-102, so no tier-3 flow completes for real. |
| P6 product | API honest, and halt keeps it up. Installer not buildable here (Rust, icon, backend bundling); not signed. Tauri never compiled. |

## Deferred (owner decisions, not fixed)
- Sandbox for code execution.
- Real Postgres/Redis/MinIO wiring; a real embedder; WorldModel/ambient wiring.
- F-102 approver in production.
- Phone app; GUI computer control.
- Installer bundling and signing.
- voice/self_improve wiring.
- Duplicate old capabilities\ modules.
- Platform tools in core/tool_registry.py (kernel).
- The runbook `deterministic` -> `fake` line, which goes to PR #80.
- Which of the 31 daemon scopes are really needed.
- JARVIS_CODEX_BIN/JARVIS_SYSTEMCTL_BIN preflight.
- TypeScript not compiled (no npm here).
