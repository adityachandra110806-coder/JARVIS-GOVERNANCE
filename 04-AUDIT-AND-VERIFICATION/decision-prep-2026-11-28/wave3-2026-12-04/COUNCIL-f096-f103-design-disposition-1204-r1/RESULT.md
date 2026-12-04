F-096 RULING: (a)  
F-103 RULING: (a)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).

Each design gets **one bounded, design-only correction round and one independent review**. Accept the revised design at G0 as **design-complete with recorded residuals** if the review verifies that the named design defects are corrected, the existing safeguards carry forward, and there is no new **CONFIRMED** defect of a different kind. If a named defect survives or a different kind of confirmed defect appears, return to Council. This ruling commissions no further revision cycle. Aditya may overrule it. `JARVIS-OPEN-DECISIONS-2026-11-27.md:157–161`

### F-096 A4 D-P1

**CONFIRMED.** The r7 review identifies three design defects. The retransmission rule and healthy-sample reset regressed from r6. The normal `/route` proof also starts too late to account for writable opens before refusal. Earlier reviews moved from manager admission and F-108 success predicates through authenticated recovery, caller-grant ordering, audit ownership and restart guards. R7 closes most of that work. The three remaining design defects can be corrected on paper at the current pin. `R-f096-design-1204-r3b/RESULT.md:15–29`; `R-f096-design-1204-r4/RESULT.md:17–27`; `R-f096-design-1204-r5/RESULT.md:19–29`; `R-f096-design-1204-r6/RESULT.md:21–32`; `R-f096-design-1204-r7/RESULT.md:7–23`

**Bounded r8 scope**

1. Restore ordered closure of an already-published permit to further handoffs when handoff evidence is missing or unsealed. Keep `send=unknown`, the original attempt and marker, charges, held trial and scope fence. Specify a crash-and-retry case with zero additional handoffs. Permanent no-send still requires complete history and a permanent fence. `W-f096-design-1204-r6/RESULT.md:47–60`; `W-f096-design-1204-r7/RESULT.md:43–60`; `R-f096-design-1204-r7/RESULT.md:41`
2. Map every write-capable open before typed refusal through the real `/route` CLI, supervisor, worker and direct runner. Specify which opens are avoided and which are mediated by the authorized owner, including AuditLog and checkpoint, the F-108 journal, authorizer, ledger, keys and sidecars. Specify a real non-owner CLI proof with full preflight, effective direct-access denial and typed refusal. Retain the independent direct-executor refusal proof. `R-f096-design-1204-r7/RESULT.md:22,42`; `01-CORE-ENGINE/core/route_entrypoint.py:473–538,589–591`; `01-CORE-ENGINE/core/f108_supervision.py:204–225`
3. Restore the explicit trusted healthy-sample reset of `consecutive_unhealthy`. Specify authenticated slots with `unhealthy, unhealthy, healthy, unhealthy` and a final streak of one. Keep the separate unresolved-work restriction on clearing recovery failures. `W-f096-design-1204-r6/RESULT.md:17–19`; `W-f096-design-1204-r7/RESULT.md:19–21`; `R-f096-design-1204-r7/RESULT.md:43`

**Residuals at G0 — INSUFFICIENT EVIDENCE at `aec1c87`**

1. Actual O2 guarded handoff, durable first-send history and permanent close. `W-f096-design-1204-r7/RESULT.md:162`
2. Authoritative caller-status source, clock and conservative clock mapping, and an approved maximum grant lifetime `L` enforceable at both seams. `W-f096-design-1204-r7/RESULT.md:163`
3. A compliant effect manager and durable storage seam that order actual queue insertion, permit consumption, original job identity and signed acceptance together. `W-f096-design-1204-r7/RESULT.md:164`
4. Pinned tool-image-start enforcement wherever launch remains reachable, plus real containment and original exit and teardown evidence. `W-f096-design-1204-r7/RESULT.md:165`
5. Exact production artifacts and effective units, independent witness and signer custody, and restore controls that survive whole-guest rollback. `W-f096-design-1204-r7/RESULT.md:166`
6. Effective endpoints, identities and permissions, including the authenticated B1/P1 verifier handoff and confined sweep. `W-f096-design-1204-r7/RESULT.md:167`
7. Approved replacement audit workflow and an effective control outside rollback that excludes legacy writers. `W-f096-design-1204-r7/RESULT.md:168`

**Reopen** for a pinned feasibility return after Javed’s F-132/B3 review and a separate Council commission covering the proposed seams and artifacts. Live service mutation requires the applicable production proofs and separate owner authorization for the exact epoch and session. Exit `10` compatibility and manual breaker or quarantine clearance remain open decisions. Live unauthorized recovery and duplicate service effects remain **SUSPECTED** on this record. `W-f096-design-1204-r7/RESULT.md:3,13,158,174–177`

### F-103 CP-11

**CONFIRMED.** Reviews r1–r3 narrowed the issues from restart and missed refusal branches to protected-store access, the mutation-entry race and a single outward success rule. R4 assigns conditional store owners and completes the F-107 proof handback. Its remaining admission and delivery defects are within CP-11. The effect-owning primitive is a separate evidence gap. The r4 review correctly excludes the F-093 dependencies from its FAIL. `R-f103-cp11-design-1204-r1/RESULT.md:7–15`; `R-f103-cp11-design-1204-r2/RESULT.md:12–20`; `R-f103-cp11-design-1204-r3/RESULT.md:14–22`; `R-f103-cp11-design-1204-r4/RESULT.md:3,11–34,44`

**Bounded r5 scope**

1. Define timely delivery at the actual synchronous `record_*` and F-108 interfaces. State the outcome when the slot publishes before `D` and the API response crosses `D`, what caller-status loss means, and which I/O the waiter can abandon. Specify P12 at the slot-to-response boundary and P11/P14 with stalled supervisor I/O. Require capture of the actual response or its loss, restart disposition, and the next append and admission decisions. `W-f103-cp11-design-1204-r4/RESULT.md:24–30,45,82–86`; `R-f103-cp11-design-1204-r4/RESULT.md:22`
2. Order F-108 admission against a fresh, authoritative CP-11 hold and generation at the state owner. Cover attempt-store effects, secret creation and persistence, `requested` insertion and commit, and launcher consumption. Specify a post-preflight hold from peer failure or unresolved OPEN. Require zero positive effects when the hold wins before entry and original-attempt accounting when an effect entered first. `W-f103-cp11-design-1204-r4/RESULT.md:34–45,60`; `R-f103-cp11-design-1204-r4/RESULT.md:20`
3. Carry the effect-owning entry contract forward as an explicit fail-closed gate. Each affected positive path stays refused until a pinned primitive demonstrates indivisible entry against expiry and the applicable hold. Carry reviewed F-108 containment as a distinct prerequisite for healthy P14. The round requires the contract and proof criteria on paper. `W-f103-cp11-design-1204-r4/RESULT.md:32–45,82,86`; `R-f103-cp11-design-1204-r4/RESULT.md:13,15,30,44`

**Residuals at G0 — INSUFFICIENT EVIDENCE at `aec1c87`**

- Deny-capable effect-owning entry primitive, independently attributable caller publication across crashes, and reviewed F-108 containment for healthy P14. `R-f103-cp11-design-1204-r4/RESULT.md:13,15,44`
- Effective lock and witness isolation, fresh authenticated peer views, physical ACK durability, independent archive administration and restore, and a supported full-prefix size under contention. The 50,000-row record does not establish 20-second support. The standalone B32-2 ruling remains unverified, including the custody and legacy-prefix terms to carry into B7. `R-f103-cp11-design-1204-r4/RESULT.md:44,48`; `W-f103-cp11-design-1204-r4/RESULT.md:131,137`
- F-093 production protected-state startup for real H06/P11C/P14, authenticated preflight and handoff, tool-image cutoff and authoritative status-loss closure, and disarmed restart and coherent restore with replay exclusion. F-094’s confined sweep retains its separate P1 gates. B1/C1 provide fixture evidence only. `W-f103-cp11-design-1204-r4/RESULT.md:114–120`; `R-f103-cp11-design-1204-r4/RESULT.md:28–34`

**Reopen** the affected proof or implementation scope when a pinned entry mechanism and reviewed containment interface are available and Council has accepted the relevant F-093 dependency for that scope. AuditLog remains staged behind Javed’s B3 report, separate F-107 A/B v5, C v3 and D1 reviews, integrated disposition and ratification, applicable B7 disposition, and distinct bounded DEC-13 exact-patch authority. Resolve or expressly restate B32-2 before B7 disposition. Aditya remains the sole human recovery signer under D2-a. `R-f103-cp11-design-1204-r4/RESULT.md:39–49`; `W-f103-cp11-design-1204-r4/RESULT.md:137–141`

### Authority and questions for Javed

G0 accepts the reviewed paper design as the baseline for a later scoped return. Both findings stay open. This ruling grants **no implementation, no protected-file edit, no unfreeze, and no new fixture, privileged install, deployment or activation authority**. F-093/F-094 stay parked, real HALT stays asserted, the daemon stays disabled and unstarted, service recovery stays disabled, B4 stays deferred, and real Stage 15 stays blocked. The existing PR #1/F-092 Gate B credit and B1/C1 fixture scope remain as recorded. This ruling used a read-only source and records review. No tests or host proofs were run. `JARVIS-OPEN-DECISIONS-2026-11-27.md:302–308`

1. **F-096:** Can you verify all three r8 corrections against the real entry paths, especially zero retransmission after a published permit loses handoff history and typed refusal through the non-owner CLI?
2. **F-096:** Which transport, effect manager, status authority and clock should the feasibility return assess? Who can independently attest witness continuity, restore exclusion and B1 interlock ownership? Is exit `10` compatible with existing callers, and who should review manual clearance? `W-f096-design-1204-r7/RESULT.md:174–177`
3. **F-103:** Can you verify the actual-response and hold-before-admission criteria, and identify a candidate entry primitive and F-108 containment interface for a pinned return? `R-f103-cp11-design-1204-r4/RESULT.md:15,20–22,44`
4. **F-103:** Can you recover the authoritative B32-2 record and identify the exact integrated F-107/B7 evidence and protected interfaces that need to come back to Council? `R-f103-cp11-design-1204-r4/RESULT.md:39–50`