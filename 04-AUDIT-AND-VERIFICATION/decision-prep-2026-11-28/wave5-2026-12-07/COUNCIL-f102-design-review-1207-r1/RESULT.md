# COUNCIL ruling: F-102 / F-118 G0 design r1 (W-f102-design-1207-r1)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Fresh and read-only. Code pinned at `aec1c87` = `origin/master` (paths relative to `01-CORE-ENGINE/`). Aditya may overrule. Second-person check: pending (Javed).

## 1. Threshold: does the WAVE3:43 hold apply? HOLD DOES NOT APPLY

Exact text (`wave3-2026-12-04/WAVE3-TRACKER.md:43`): "R-f102-f118-design-1204-r2: FAIL but improved; remaining defects depend on F-093 (tool-start interlock = A1; writer model = F-093 preflight). HOLD further revisions until F-093 B1/C1 results."

- **No Council ruling imposed it.** A search of every COUNCIL RESULT.md in wave2, wave3, wave4 and wave5 found no F-102 or CP-05 hold. The tracker line is a Director note summarising a reviewer verdict (`R-f102-f118-design-1204-r2/RESULT.md`). That review only *asked* Council (Q1, :34) whether CP-05 should stay paper-only. Nobody answered it.
- **Its rationale does not reach this paper.** R-r2's open defects were the tool-start interlock, the protected writer and preflight model, F-108 requester-bound submission, and restart fencing of queued admissions (:21-24). All of them follow from CP-05's claim that consent bounds the release. This paper drops that claim (§0, §8). It adds no writer under `JARVIS_DATA` and leaves the F-108 key unchanged.
- **The governing Council ruling asks for this work.** `codex-2026-11/COUNCIL-batchG-pr19-p0-high-r1/RESULT.md:209` says: "Claude prepares the defensive requirements and evidence for authenticated human consent bound to the reviewed action, with F-118 as a distinct acceptance criterion."
- The hold still covers revisions to CP-05 r2 itself.

## 2. VERDICT: ACCEPT WITH REQUIRED EDITS

Required edits (small):
- **E1 (scope wording).** §0 and §3 say the gate is "unforgeable by the `jarvis` UID". That is too broad. Any process running as `jarvis` or the orchestrator can construct `MissionRunner(approver=...)` with its own approver. That runner reaches `_ask_approval` (`mission_runner.py:1736-1772`) and writes an audit row naming any actor. Restate the guarantee: broker decisions cannot be forged, and the `/route` → F-108 path accepts only decisions the broker has spent. Put the injected-approver path in the F-093/F-105 residual. Make "consent evidence" mean a `decision_id` reconciled against the broker decision log, and add a §7 test for that reconciliation.
- **E2 (sudoers).** Delete the `NOPASSWD: !ALL` line. Add an installed test that a cached sudo timestamp from a different command does not satisfy the helper.
- **E3 (bound the broker).** Set a per-peer cap on pending challenges and give the pending TTL a number. State that any `jarvis-route` member can burn a challenge with CONSUME. That is denial of service only, with no gain in authority.
- **E4 (citation).** At `tool_registry.py:42,44`, `unschedule_task` and `check_task_exists` are Tier 1. They are not undeclared.
- **E5 (one source of truth).** Phase 1 must compute the effective tier with the same function the runner uses, not only `gate4_reasons()`.

| PC | Result | Note |
|---|---|---|
| PC0 scope | PASS* | Narrowing is honest; E1 |
| PC1 threat | PASS | 516-524, 283-295, 209-220 verified |
| PC2 trust root | PASS* | Root of trust is sudo/PAM + pam_u2f touch, no cache, separate UID for the store. Peer UID checked; socket dir not writable by `jarvis`. Broker is not root and has no raise/clear verbs (bounded). E1-E3 |
| PC3 binding | PASS | Binds full step, ordered reasons, gate, tier, dispatch config, nonce, boot_id, epoch, TTL. Spend is atomic (`BEGIN IMMEDIATE`). Propose runs before F-108 (f108_supervision.py:125-148, 222-225 verified). A crash in either phase can only deny. |
| PC4 fail-closed | PASS | Broker down, reply lost or DB ambiguous all deny; malformed reply blocks |
| PC5 files | PASS | mission_runner PROTECTED (protected_state_registry.py:136-138); route_entrypoint scoped separately |
| PC6 tests | PASS | Negative test matrix present; E1/E2 add tests |
| PC7 deps | PASS | Hold, F-105 and NTI reuse stated honestly |
| PC8 citations | PASS* | 22 checked; 21 accurate; E4 |

## 3. What acceptance means

This is a G0 paper acceptance only. It authorizes no code, test, skill, sudoers, PAM, unit, runbook or VM work, and no protected-file scope. F-102 stays OPEN as a partial remedy. F-105 and F-118 stay OPEN. F-093/F-094 stay PARKED. Aditya may overrule.

Next for Aditya: (a) accept or overrule this hold ruling; (b) answer design §9 Q2-Q6: FIDO2 vs password, Windows deny-all, enrollment roles, TTL, stdlib-only; (c) decide whether to commission an r2 with E1-E5 and then separate scope rulings for `mission_runner.py`, `route_entrypoint.py` and G6. Javed's DEC-45 review is still required.
