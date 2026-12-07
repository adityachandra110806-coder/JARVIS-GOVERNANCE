# COUNCIL-notdoneyet-reconciliation-review-1208-r1

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Aditya may overrule. Second-person check: pending (Javed).
Reviewed: followups\wave5-2026-12-07\W-notdoneyet-reconciliation-1208-r1\RESULT.md. Read-only, against aec1c87 and origin/docs/claude-md-state-1206 (PR #54).

## VERDICT: ACCEPT WITH REQUIRED EDITS

## Checks
1. Spot-verified 18 citations at aec1c87; all accurate: tool_registry.py:27 MappingProxyType; safety.py:88 KillSwitch, :176 trip; autonomy.py:44/:54 (fail-closed OBSERVE)/:73; recovery_authorization.py:65 PERMANENT_DENY, :118 env-var docstring; guards.py:45-48 PROBE_ERROR, :59 HALF_OPEN; audit_log.py:137, :203 sha256, :602-607 watermark; plan_safety.py:174 ALLOWED_STRATEGIES is a mutable Set (C-5 caveat holds), :269 PlannerBreaker with test-only callers (test_patch.py:574,586); planner.py:67, frozenset snapshots :84-85; evidence.py:118; event_ingress.py:95; product_memory.py single `memory` table; ObjectionLog( only in tests/test_objection.py:45,102,455,465 (C-4 built-not-wired = PARTIAL, correct); test_h0.py:424/503/514; mission_runner.py:132,463; test_identity.py 3 tests; 0 .py hits for world model, fail_under, JARVIS_PLANNER_PROVIDER; ollama only in tests; both pytest.ini have the live marker + addopts. Minor: E-3 "23 marks in 7 files" - I count 22 marker lines in 7 files; non-blocking, say "in 7 files".
2. Counts verified: 3+2+8+8 = 21; 21+5+4 = 30. Re-checks justified (C-5 "largely resolved"; caveats B-1, B-2, C-1, C-3, B-3).
3. G4 citations verified: JARVIS-OPEN-DECISIONS-2026-11-27.md:205 "G4: APPROVE option 3"; COUNCIL-batchE-g1-g6-r1 (followups\codex-2026-11) RESULT.md :75/:134; PRODUCT-SCOPE-AND-LIFECYCLE-2026-11-28.md:62 (Volume I incl. Permission Model + Event Bus; five Part 9 items incl. memory per type; Monitoring; SQLite variance).
4. B-6: confirmed. G4 names Volume I, Part 9 (Volume I completion, Mission Engine data model, memory per type, Tool SDK, Agent SDK) and monitoring; World Model is not among them. No deferral exists.

## Required edits
- E1 (E-2 correction). Table, per-item note and CLAUDE.md bullet: replace "10 HIGH, not triaged" / "never triaged" with: "The 10 HIGH sinks were triaged off-repo twice: INTERPRETER-TRACE-HIGH-TRIAGE-2026-10-20.md (non-independent, b837670) and R-trace-high-retriage-1207-r1 (independent, 2026-12-07, PR #55 tree 6bf2b4b on aec1c87): all 10 verdicts agree; 2 are real by design but gated (run_python, schtasks: Tier 3, human approval, F-008 opt-in), the rest constrained or false positives; no flagged file is reachable from the production /route path. Residual: voice '-'-prefix argument caveat (candidate). E-2 stays PARTIAL because of tracer false negatives (F-011)." Do NOT write "none exploitable": #1 and #6 are real code-execution sinks, gated.
- E2. Proposed text must replace only #54's intro paragraph and three bullets; #54's "No daemon entry point exists" paragraph and the closing runbook paragraph stay unchanged.
- E3. Do not cite the off-repo followups path as if it were in the repo (repo is public); name it as an off-repo governance record.
- E4. G4 references add "(Council under G-3; Aditya may overrule; Javed check pending)".
- E5. NOT_DONE_YET header: caveat list becomes "C-5 now largely resolved; caveats on C-1, C-3, B-3, B-1, B-2".

## FINAL text: CLAUDE.md "Status and Known Gaps" (replaces #54's intro paragraph and its three bullets only)

These modules are delivered but **not yet integrated** into the Phase 4 build. `NOT_DONE_YET.md` is a 30-item audit dated 2026-08-13, written without repository access and citing a canonical document that is not in this repo. It has been reconciled twice against code: 2026-09-08 (9 items, commit `d1088ba`) and 2026-12-08 (the remaining 21 items, against `aec1c87`; off-repo governance record W-notdoneyet-reconciliation-1208-r1, Council-reviewed). Council ruling G4 (2026-11-28, `PRODUCT-SCOPE-AND-LIFECYCLE-2026-11-28.md`; ruled under the G-3 delegation, Aditya may overrule, second-person check pending) formally deferred several items with reopen triggers.

- **Resolved by code inspection (5):**
  - C-1 kill switch (`core/safety.py`; real OS enforcement needs a root-owned HALT on the host; see F-006)
  - C-2 autonomy dial (`core/autonomy.py`)
  - C-3 recovery vs Tier 3 (root-controlled pre-authorized environment list, permanent deny list, blast radius; designed, not activated)
  - B-3 audit immutability (SHA-256 hash chain plus watermark; tamper-*evident*, not tamper-*proof*; see F-107)
  - C-5 self-scope expansion, largely: `ScopeGuard` governance-file write/symlink/hardlink blocking, frozen `core/tool_registry.py`, construction-time `frozenset` snapshots in `core/planner.py`'s `AuthorityEnvelope`. `core/plan_safety.py`'s `ALLOWED_STRATEGIES` is still a mutable set, and there is no rule-priority-ceiling test.
- **Revised, not fully resolved (4):**
  - H-1: one additional, product-layer memory type (`capabilities/product_memory.py`); still short of all six
  - I-1: no multi-provider scoring harness; `capabilities/reflection.py` is an adjacent self-improvement loop
  - B-1: no Event Bus; superseded in practice by the Dispatcher/Coordinator/DecisionLedger design; the spec is deferred by G4
  - B-2: `core/tool_registry.py` is a shared, frozen action-to-risk-tier lookup (undeclared tiers left explicit; `validate_step()` rejects conflicts), with no per-tool permission scopes and no agent registry
- **Resolved or superseded since (5):** D-1 (counts now come from real runs), D-2 (full-suite results are reported per pin; the latest recorded `aec1c87` Linux full run had 4 timing-sensitive failures, so a green master baseline must be re-established), E-3 (`live` marker and `addopts` in both `pytest.ini` files), D-3 and D-4 (moot).
- **Partially resolved (8):**
  - A-1: H0 naming in use and the collision disclosed, but no recorded phase mapping
  - A-5: retrospective evidence record merged; the original decisions, approvers and rationales remain unknown
  - B-4: identity modes exist, but no "IDs never change" test
  - C-4: `core/objection.py` is built and reviewed, but nothing outside tests constructs it; not wired into the production `Runtime` (F-002; activation decision B10 pending)
  - D-5: coverage measured, but no enforced floor
  - E-1: patch defects 1-6 addressed; defect 7, `PlannerBreaker`, has no production caller
  - E-2: `tools/interpreter_trace.py` exists; its 10 HIGH sinks were triaged off-repo (2026-10-20, and independently 2026-12-07): two are real by design but gated (Tier 3, human approval, opt-in), the rest constrained or false positives, none on the production `/route` path; the tracer itself has known false negatives (F-011)
  - G-1: SQLite recorded as the current single-host variance by G4 (original rationale unknown); no migration path, only a reopen trigger
- **Still open (8):**
  - Deferred by G4 (5): A-2, A-3, A-4 (Volume I specifications and Part 9 decisions), B-5 (permission-model spec), G-2 (monitoring build vs reuse)
  - Not deferred (3): B-6 (World Model; absent, no deferral recorded), F-1 (Phase 0 infrastructure and backups; no production host selected), F-2 (local inference; `JARVIS_PLANNER_PROVIDER` is read nowhere, F-057)

## FINAL text: NOT_DONE_YET.md header note (insert after the title)

> **Reconciliation 2026-12-08 (record only; the verdicts below are NOT edited).** This report is dated 2026-08-13 and was written without repository access. Nine items were reconciled against code on 2026-09-08; the other 21 were reconciled against `aec1c87` on 2026-12-08. Across the 30 items, against current code:
> - 5 resolved and 4 revised per the 2026-09-08 pass (re-confirmed 2026-12-08; C-5 is now "largely resolved"; caveats on C-1, C-3, B-3, B-1, B-2)
> - 3 resolved (D-1, D-2, E-3)
> - 2 superseded (D-3, D-4)
> - 8 partially resolved (A-1, A-5, B-4, C-4, D-5, E-1, E-2, G-1)
> - 8 still open: A-2, A-3, A-4, B-5 and G-2 are formally deferred by Council ruling G4 of 2026-11-28 (Aditya may overrule); B-6, F-1 and F-2 are open with no deferral
>
> See CLAUDE.md "Status and Known Gaps". No decision is made by this note.

## Process
Applying this is a record-only docs change (CLAUDE.md stacked on PR #54, plus NOT_DONE_YET.md): no code, no protected file; it needs no owner Decision section unless Aditya wants one, and goes through the normal docs PR route (Codex review, Javed check). Whether to defer B-6 (World Model) is an owner/Council decision; this ruling does not make it.
