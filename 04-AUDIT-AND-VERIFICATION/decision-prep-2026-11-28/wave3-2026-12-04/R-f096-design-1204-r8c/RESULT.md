VERDICT: PASS

Reviewer: separate fresh Claude agent (read-only), acting under G-3 EDIT 2026-12-04 (Claude-only wave; Codex unavailable). Recorded by the Director from the agent's report.

Under Council COUNCIL-f096-f103-design-disposition-1204-r1 (F-096 ruling (a)), F-096 A4 D-P1 design r8 (W-f096-design-1204-r8) is ACCEPTED at G0 as design-complete with recorded residuals. F-096 remains High / OPEN. No implementation, protected-file edit or unfreeze is authorized by this acceptance.

| Bounded item | Status | Evidence (agent) |
|---|---|---|
| 1. Ordered closure of an already-published permit when handoff evidence is missing/unsealed; crash-and-retry zero additional handoffs | Fixed | r8:21-25 (close ordered in the handoff authority; recovery starts closed; unsealed close keeps the gate blocked); traces for zero handoffs, one original handoff, crash after close before ack. Real enforcement remains residual 1 (dispatch gated only by an earlier go check, core/f108_supervision.py:171-183). |
| 2. Every write-capable open before typed refusal mapped through /route CLI, supervisor, worker, direct runner; real non-owner CLI proof; direct-executor proof kept | Fixed (design) | r8:29-52, checked against core/route_entrypoint.py:478-481,499-538,589-591,660; core/f108_supervision.py:94-101,123-160,204-225; core/bootstrap.py:52-75,88-150; core/safety.py; core/audit_log.py:151,176,355; core/f108_worker.py:46-103; core/mission_runner.py; core/recovery_executor.py:151-159. No pre-refusal open missing. |
| 3. Trusted healthy-sample reset of consecutive_unhealthy; U,U,H,U -> 1 | Fixed | r8:56-58; matches pinned infrastructure/guards.py:207-209 (Director verified: HEALTHY sets consecutive_unhealthy = 0). Readback 1,2,0,1 across fresh processes. |

Safeguards from r7 carried forward (r8 adopts r7:7-179 as normative). No new CONFIRMED defect; no material SUSPECTED defect. Residuals r8:66-72 match the Council list item for item (all INSUFFICIENT EVIDENCE at aec1c87, correctly classified as blocked).
