# W-notdoneyet-reconciliation-1208-r1 — NOT_DONE_YET.md reconciliation at aec1c87 (2026-12-08)

COMPLETE. This replaces the earlier "PARTIAL — PAUSED" version.

- Prepared by a Claude worker. It is non-independent and record-only; nothing in it is a decision.
- Commissioned by the owner decision of 2026-12-08: JARVIS-OPEN-DECISIONS-2026-11-27.md:393.
- Evidence comes from `git show` and `git grep` against origin/master aec1c878fde4 (equal to HEAD; working tree clean).
- I ran no pytest and no interpreter_trace in this pass. Test counts are quoted from dated records, and each is labelled with its pin.
- Prior baseline: followups\codex-free-2026-10-20\NOT-DONE-YET-RECONCILIATION-2026-10-20.md, pinned to b837670. G4 says it must be refreshed before anyone cites it for closure; this record is that refresh.
- Context: NOT_DONE_YET.md (2026-08-13) was written with no repository access (its section 0). It cites JARVIS_Canonical_Document.pdf, which is not in the repo (GOVERNANCE_MAP.md:158-164). Items that depend on canonical Parts 7, 8 or 9 cannot be closed from the repo alone.
- "DEFERRED (G4)" means: Council ruling COUNCIL-batchE-g1-g6-r1 section G4, issued under the G-3 delegation, deferred the item with a named reopen trigger. The ruling is recorded in 02-DOCUMENTATION/03-governance/PRODUCT-SCOPE-AND-LIFECYCLE-2026-11-28.md, in the G4 section. Aditya may overrule it, and the second-person check by Javed is pending. These items are counted below as STILL OPEN (formally deferred).

## Summary table (all 30)
| Item | Title | Verdict | Evidence (aec1c87) | Finding / decision link |
|---|---|---|---|---|
| A-1 | Two phase-numbering schemes | PARTIALLY RESOLVED | CLAUDE.md:7 "H0 (Hardening Phase 0)" naming; HANDOVER.md:62-65 states that the schemes differ. No mapping is recorded anywhere, and the repo has no Part 7 | none |
| A-2 | Volume I specs unwritten | STILL OPEN, DEFERRED (G4) | No Volume I file. core/identity.py:29,177 only quotes "Volume I" | G4 (Volume I bullet) |
| A-3 | Fixed subsystems built before their specs | STILL OPEN, DEFERRED (G4, with A-2) | After-the-fact contracts exist (A5_CONTRACT.md, the C*-1.0 specs), but none is a ratified Volume I spec | G4 |
| A-4 | Part 9 open decisions not closed | STILL OPEN, DEFERRED (G4); cannot be verified in-repo | The canonical PDF is absent (GOVERNANCE_MAP.md:158-164) | G4 (Part 9 bullet) |
| A-5 | Decisions Log missing v1.5 decisions | PARTIALLY RESOLVED | RETROSPECTIVE-DECISIONS.md:1-5 was merged as an evidence record per owner decision F8 (2026-11-28). The original decisions, dates, approvers and rationales stay OPEN (:17, :61-70) | F8 (owner, Javed check pending) |
| B-1 | Event Bus | CONFIRMED as CLAUDE.md states (revised, not built) | No publish/subscribe or dead-letter code exists. core/event_ingress.py:95 is a validation intake, not a bus. The Event Bus spec is also deferred by G4 | G4 |
| B-2 | Tool/Agent Registry | CONFIRMED, with a caveat | core/tool_registry.py:27 (MappingProxyType); mission_runner.py:132,463. There are no per-tool permission scopes and no agent registry | none |
| B-3 | Audit log immutability | CONFIRMED (tamper-evident) | audit_log.py:137, :203 (sha256), :602-607 (watermark). Retention policy not checked | F-107 High (audit wedge), F-106 |
| B-4 | ID scheme / "IDs never change" | PARTIALLY RESOLVED | core/identity.py has the STRICT/LEGACY/SEALED modes. test_identity.py has 3 tests and none asserts the never-change invariant. evidence.py:118 rule_id is now caller-supplied, which makes the keyword-derived collision concern moot | F-024; candidate F-119 |
| B-5 | Permission model unspecified | STILL OPEN as a spec, DEFERRED (G4) | Mechanisms exist (tool_registry tiers, AuthorityEnvelope planner.py:67, ScopeGuard), but there is no written spec | G4 |
| B-6 | World Model absent | STILL OPEN; not formally deferred | 0 hits for "world model" in any .py file. G4 does not name it | none (gap: no deferral record) |
| C-1 | Kill switch | CONFIRMED, with a caveat | safety.py:88 (KillSwitch), :176 (trip). OS enforcement still needs a root-owned HALT on a real host | F-006 P0 (enforcement overclaim) |
| C-2 | Autonomy dial | CONFIRMED | autonomy.py:44 OBSERVE, :54 fail-closed, :73 AutonomyDial | none |
| C-3 | Daemon recovery vs Tier 3 | CONFIRMED (designed); not activated | recovery_authorization.py:65 PERMANENT_DENY, :95, :118 environment variable; guards.py:59 breaker. Activation is held by G3/G5 | F-093, F-094, F-132, F-135 cand. |
| C-4 | "Disagree loudly" | PARTIALLY RESOLVED; OWNER DECISION PENDING | ObjectionLog( is constructed only in tests/test_objection.py:45,102,455,465. No production importer | F-002 P0, F-015, F-111; B10 WAITING |
| C-5 | Self-scope-expansion test | MOSTLY CONFIRMED (correction below) | test_h0.py:424 (services.yaml), :503 symlink, :514 hardlink; planner.py:80-84 frozenset; tool_registry.py:27 frozen. However, plan_safety.py:174 ALLOWED_STRATEGIES is a mutable set, and there is no rule-priority-ceiling test | F-025 (fixed by PR #27) |
| D-1 | Test counts don't reconcile | RESOLVED (superseded by real runs) | Counts now come from real runs. b837670 Windows: 1664 passed / 14 skipped (October record) | none |
| D-2 | No full-suite result | RESOLVED, with a caveat | Full-suite results are now reported. aec1c87 Linux, unpatched: 1964 passed / 4 failed, all timing failures (wave3 W-f092-a5-diagnosis RESULT.md:14). I found no clean green full run at aec1c87 | F-087, F-112, F-116 cand. (timing flakes) |
| D-3 | "Same 13 failures" | SUPERSEDED | The baseline is described in RETROSPECTIVE-DECISIONS.md section 6 (:53); suite results are reported per run | none |
| D-4 | Compilation offered as test evidence | SUPERSEDED (moot) | Refers to the pre-repo Phase 4 report; current evidence is pytest runs | none |
| D-5 | No coverage; author-written tests | PARTIALLY RESOLVED | 87.1% coverage measured at 84c2716 (unreviewed tracer). Neither pytest.ini has a coverage floor (no fail_under). Council/Codex cross-review exists | F-055 (untested branches) |
| E-1 | Patch modules not integrated | PARTIALLY RESOLVED | Defects 1-6 addressed in code: evidence.py:2,103 control arm; guards.py:45-48 probe_error; plan_safety.py:109 acyclic; idempotency.py:20; F-025 lessons. Defect 7 is not: PlannerBreaker (plan_safety.py:269) has test-only callers (test_patch.py:574) | none |
| E-2 | Tool-registry passthrough grep | PARTIALLY RESOLVED | The tools/interpreter_trace.py tracer and the frozen registry exist. The October run found 0 CRITICAL / 10 HIGH, not triaged. The tracer's own known defects limit its value as proof | F-011 High, F-070, F-077, F-078, F-110, F-127 cand. |
| E-3 | Live-test markers | RESOLVED | 01-CORE-ENGINE/pytest.ini and root pytest.ini: `live` marker and addopts -m "not live"; 23 marks in 7 files | none |
| F-1 | Phase 0 infrastructure | STILL OPEN | The backup layout is only planned (HARDWARE_RUNBOOK.md:76,146). The Gate B VM is a test host; B4 has selected no production host. The daemon entry is a placeholder (runbook :533,:565-567) | B4; G5 |
| F-2 | Local inference non-operational | STILL OPEN | "ollama" appears only in test strings (test_patch.py:566-582). JARVIS_PLANNER_PROVIDER is read nowhere. planner.py makes no model calls | F-057 |
| G-1 | SQLite vs PostgreSQL | PARTIALLY RESOLVED | The variance is recorded by G4 (PRODUCT-SCOPE G4, first bullet) and RETROSPECTIVE :13-17. Rationale and approver are unknown; there is no migration path, only a reopen trigger | G4 |
| G-2 | Bespoke monitoring vs Reuse | STILL OPEN, DEFERRED (G4) | Prometheus/Alertmanager appear only in audit.sh and NOT_DONE_YET.md | G4 (Monitoring bullet) |
| H-1 | Memory types | CONFIRMED (revised) | product_memory.py:21,27 is a single `memory` table; there is no working, semantic or preference memory | G4 (Part 9: memory per type) |
| I-1 | Evaluation harness | CONFIRMED (revised) | 0 hits for scorer/benchmark/harness. reflection.py:81 is a self-improvement trial loop, not a provider-scoring harness | none |

## Counts
The 21 unreconciled items:

| Verdict | Count | Items |
|---|---|---|
| RESOLVED | 3 | D-1, D-2, E-3 |
| SUPERSEDED | 2 | D-3, D-4 |
| PARTIALLY RESOLVED | 8 | A-1, A-5, B-4, C-4, D-5, E-1, E-2, G-1 |
| STILL OPEN, formally DEFERRED by G4 | 5 | A-2, A-3, A-4, B-5, G-2 |
| STILL OPEN, not deferred | 3 | B-6, F-1, F-2 |
| Total | 21 | |

C-4 also carries an OWNER DECISION PENDING flag (B10).

The 9 previously reconciled items: all 9 confirmed. Two need wording corrections (C-5, B-2) and four need caveats (C-1, C-3, B-3, B-1). Overall across 30: 3 resolved, 2 superseded, 8 partial, 8 still open (5 of them deferred), and 9 confirmed as CLAUDE.md states (5 resolved, 4 revised).

## Per-item notes (the 21)
- **A-1** ("Two incompatible phase-numbering schemes... record the mapping in Part 7"). The H-for-hardening naming the audit suggested is in use, and HANDOVER.md:62-65 discloses the collision. No mapping table exists and no Part 7 exists in the repo, so PARTIAL. A one-paragraph mapping note would close the in-repo half.
- **A-2** ("Volume I is entirely unwritten"). Still unwritten. G4 deferred it until Aditya supplies the canonical requirements or approves a replacement baseline.
- **A-3** ("reverse-engineer the five specs... ratify them"). Not done. It follows A-2 and is deferred with it. The capability contracts are partial after-the-fact specs, not Volume I.
- **A-4** ("Part 9 open decisions never closed"). G4 deferred all five Part 9 items individually. It cannot be verified because Part 9 is not in the repo.
- **A-5** ("Decisions Log has no v1.5 entries"). An evidence record for all six topics is now merged (RETROSPECTIVE-DECISIONS.md, corrected per F8, 2026-11-28). It records facts and leaves the original decisions, approvers and rationales OPEN, so PARTIAL. This updates the October "drafted, not merged" verdict.
- **B-4** ("No documented format... no test asserting the invariant"). The format is documented in code and CLAUDE.md. There is still no invariant test, so PARTIAL. The rule_id-collision risk is moot in current code (rule_id is caller-supplied, evidence.py:118). Related: F-024 (open), F-119 candidate (a trailing newline is accepted). A small "IDs never change" test is still a valid proposal.
- **B-5** ("Permission model never specified"). Enforcement mechanisms exist, but there is no spec with resources, scopes, roles and delegation. Deferred by G4 as a Volume I item.
- **B-6** ("World Model absent... should be explicitly deferred in Part 9"). Absent, and G4 does not name it, so it is neither built nor formally deferred. Recommend that the owner or Council add an explicit deferral.
- **C-4** ("no channel by which JARVIS registers an objection"). core/objection.py is implemented and tested, but it has no production importer, so it is built and not wired: PARTIAL. Activation is decision B10 (WAITING), finding F-002 (P0), with preconditions F-111 and F-015 sub-claim 2 (to be fixed before wiring, open decisions :132).
- **D-1** (counts don't reconcile). The pre-repo report arithmetic is moot. Current counts come from command output.
- **D-2** (no full-suite result). Full runs are reported per pin. The caveat: the most recent full run at aec1c87 on Linux was not green (1964 passed / 4 failed, timing-sensitive tests under load), and the latest Windows record I found is on the B6 branch, not master (2073 passed / 2 failed; wave3 W-b6-killswitch-impl-1204-r3b RESULT.md:28). A green baseline at the master pin should be re-established before preflight.
- **D-3** ("same 13 failures"). Superseded by per-run reporting. The historical baseline is described in RETROSPECTIVE section 6.
- **D-4** (compilation as evidence). Moot.
- **D-5** (no coverage; author-written tests). Coverage is measured but has no enforced floor. Independent review exists, but most tests are still written by the implementing agent. PARTIAL.
- **E-1** (patch not integrated; 7 defects). All four modules are present.
  - Defects 1-6 have code counterparts.
  - Defect 7 (planner fallback) is not live: PlannerBreaker has no production caller (CLAUDE.md, HANDOVER.md:12088).
  - core/evidence.py's only non-test consumer is the demo reflection loop (G1 row 17).
  - PARTIAL.
- **E-2** (passthrough grep never performed). The tooling exists, and the frozen registry plus validate_step bound declared tiers. The tracer's 10 HIGH sinks (October run) were never triaged, and the tracer has a High false-negative finding (F-011). PARTIAL. I did not rerun the tracer in this pass, to keep the pass write-free.
- **E-3** (markers). Done in both pytest.ini files.
- **F-1** (Phase 0 stack, backups). There is no production host (B4 pending) and no NAS/VPN/off-site backup. The backup paths exist only in the runbook. The Stage 9 daemon entry is a placeholder (G5).
- **F-2** (local inference). Absent. The deterministic planner makes no network calls, so the conflict described in F-2 does not yet occur in practice. JARVIS_PLANNER_PROVIDER is documented but read nowhere (F-057).
- **G-1** (SQLite undeclared). It is now declared as a variance (G4) and in the retrospective. The original rationale is unknown and no migration path is written; there is a reopen trigger. PARTIAL.
- **G-2** (monitoring build vs buy). G4 deferred it until B4 selects a host and the operator documents the requirements.

## Re-check of the 9 already-reconciled items
- **C-1 confirmed.** Caveat: OS enforcement depends on the host. F-006 (P0): enforcement_report can overclaim.
- **C-2 confirmed.**
- **C-3 confirmed as a design.** It is not activated: G3/G5 hold it, F-093/F-094 block preflight and the heartbeat, and F-132 and candidate F-135 are open.
- **B-3 confirmed.** The log is tamper-evident. F-107 (High) can wedge audit availability. NOT_DONE_YET's retention-policy point was not checked.
- **C-5 correction.** CLAUDE.md lists C-5 as "confirmed resolved". Sub-invariants 1, 3 and 4 are covered. For sub-invariant 2, ALLOWED_STRATEGIES (plan_safety.py:174) is a mutable module-level set, not a frozenset. For sub-invariant 5 (rule-priority ceiling), there is no test; evidence.py:185 only caps unproven confidence. Better wording: "largely resolved".
- **B-2 caveat.** The registry gives action-to-tier lookups only. There are no per-tool permission scopes or capability declarations, and no agent registry.
- **H-1, I-1 confirmed.**
- **B-1 confirmed.** core/event_ingress.py is a validation intake, not a bus. The Event Bus spec is formally deferred by G4.

## Proposed replacement text for CLAUDE.md "Status and Known Gaps" (the reconciliation bullets)
> These modules are delivered but **not yet integrated** into the Phase 4 build. `NOT_DONE_YET.md` is a 30-item audit dated 2026-08-13, written without repository access and citing a canonical document that is not in this repo. Two reconciliations exist: 2026-09-08 (9 items, commit `d1088ba`) and 2026-12-08 (the remaining 21 items, against `aec1c87`; record `followups/wave5-2026-12-07/W-notdoneyet-reconciliation-1208-r1/RESULT.md`). Council ruling G4 (2026-11-28, `PRODUCT-SCOPE-AND-LIFECYCLE-2026-11-28.md`) formally deferred several items with reopen triggers.
>
> - **Resolved by code inspection (5):**
>   - C-1 kill switch (`core/safety.py`; OS enforcement needs a root-owned HALT; see F-006)
>   - C-2 autonomy dial (`core/autonomy.py`)
>   - C-3 recovery vs Tier 3 (pre-authorized environment list, permanent deny, blast radius; designed, not activated)
>   - B-3 audit immutability (hash chain plus watermark; tamper-*evident*, not tamper-*proof*; see F-107)
>   - C-5 self-scope expansion, largely: ScopeGuard governance-file write/symlink/hardlink blocking, frozen tool registry, `frozenset` authority snapshots. `ALLOWED_STRATEGIES` is still a mutable set and there is no rule-priority-ceiling test.
> - **Revised, not fully resolved (4):**
>   - H-1: one additional memory type, in `capabilities/product_memory.py`
>   - I-1: no provider-scoring harness; `capabilities/reflection.py` is adjacent
>   - B-1: no Event Bus; superseded in practice by the Dispatcher/Coordinator/DecisionLedger design; the spec is deferred by G4
>   - B-2: `core/tool_registry.py` gives action-to-tier lookups, without per-tool permission scopes
> - **Resolved or superseded since (5):** D-1, D-2 (full-suite results are now reported per pin; the latest aec1c87 Linux run had timing failures), E-3 (live markers), D-3 and D-4 (moot).
> - **Partially resolved (8):**
>   - A-1: H0 naming, but no recorded mapping
>   - A-5: the retrospective evidence record is merged, but the original decisions are unknown
>   - B-4: no "IDs never change" test
>   - C-4: `core/objection.py` is built and reviewed but not wired; F-002, activation decision B10
>   - D-5: coverage measured, but no floor
>   - E-1: defect 7, `PlannerBreaker`, has no production caller
>   - E-2: the tracer exists, but its HIGH sinks are untriaged; F-011
>   - G-1: SQLite is recorded as a variance by G4, with no migration path
> - **Still open (8):**
>   - Deferred by G4 (5): A-2, A-3, A-4 (Volume I and Part 9), B-5 (permission-model spec), G-2 (monitoring build vs reuse)
>   - Not deferred (3): B-6 (World Model; no deferral recorded), F-1 (Phase 0 infrastructure and backups; no production host), F-2 (local inference; `JARVIS_PLANNER_PROVIDER` unread, F-057)

## Proposed header note for NOT_DONE_YET.md (insert after the title; record-only)
> **Reconciliation 2026-12-08 (record only; this report's verdicts below are NOT edited).** This report is dated 2026-08-13 and was written without repository access. It was reconciled against `aec1c87` on 2026-12-08: 9 items had been reconciled earlier (2026-09-08), and the other 21 now are. Across the 30 items, against current code:
> - 5 resolved and 4 revised, per the 2026-09-08 pass (re-confirmed, with caveats on C-1, C-3, B-3, C-5)
> - 3 resolved (D-1, D-2, E-3)
> - 2 superseded (D-3, D-4)
> - 8 partially resolved (A-1, A-5, B-4, C-4, D-5, E-1, E-2, G-1)
> - 8 still open: A-2, A-3, A-4, B-5 and G-2 are formally deferred by Council ruling G4 of 2026-11-28; B-6, F-1 and F-2 are open with no deferral
>
> See CLAUDE.md "Status and Known Gaps" and the record `followups/wave5-2026-12-07/W-notdoneyet-reconciliation-1208-r1/RESULT.md`. No decision is made by this note.

## Limits of this pass
- No test or tracer was run. D-2's caveat relies on dated records, not a fresh run.
- B-3's retention-policy point was not checked.
- The canonical PDF is absent, so the A-items rest on NOT_DONE_YET's own quotations.
- The proposed text changes to CLAUDE.md and NOT_DONE_YET.md need the normal docs PR route. That route is part of the 2026-12-08 owner decision's scope ("record plus docs PR"), with a Codex review and Javed's check.