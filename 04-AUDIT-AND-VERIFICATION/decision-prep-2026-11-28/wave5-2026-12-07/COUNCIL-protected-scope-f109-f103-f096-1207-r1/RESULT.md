# COUNCIL ruling: protected-file implementation scope for F-109, F-103, F-096 (r1)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Second-person check: pending (Javed).
Pin: origin/master aec1c87. Read-only source, records and PR review. No tests were run.

**Authority.** This ruling authorizes nothing until Aditya records his Decision. Any implementation lands only as a DRAFT PR on a non-master branch, and nothing merges without Javed. Aditya may overrule this ruling. G0 acceptance never granted implementation authority, and this ruling grants it only for F-109.

## Accepted designs (verified)

- **F-109**: `wave3-2026-12-04/W-f109-g0-1204-r7/RESULT.md`. The acceptance record is `R-f109-g0-1204-r7`: "VERDICT: PASS ... R7 passes the bounded F-109 G0 design review at verified HEAD aec1c878... Batch G still requires Javed's review of the exact proposal and explicit Council approval for the protected bootstrap edit."
- **F-103**: `W-f103-cp11-design-1204-r5`. The acceptance record is `R-f103-cp11-design-1204-r5`: "VERDICT: PASS. Accept F-103 CP-11 r5 at G0 as design-complete with recorded residuals... The PASS grants no implementation, protected-file edit, unfreeze..."
- **F-096**: `W-f096-design-1204-r8`, which incorporates r7:7-179 as normative text. The acceptance record is `R-f096-design-1204-r8c`: "F-096 A4 D-P1 design r8 ... is ACCEPTED at G0 as design-complete with recorded residuals... No implementation, protected-file edit or unfreeze is authorized."
- **Prior ruling**: `wave1-2026-11-28/RULING-COUNCIL-batchG-pr19-p0-high-r1.md:252-263` (F-109) says: "Javed reviews the exact proposal. Return for protected core/bootstrap.py approval. Any AuditLog edit also requires an explicit B6 reopening."

## Rulings

| Finding | Accepted design | Verdict | Files | Blockers |
|---|---|---|---|---|
| F-109 | W-f109-g0-1204-r7 (four-file candidate B) | **SCOPE GRANTED WITH CONDITIONS** | MAY change: `core/bootstrap.py` (**PROTECTED**; limited to the typed config exception, the early blank-audit-path guard before any Runtime resource construction, and the typed bootstrap CLI diagnostic), `core/f108_supervision.py` (catch only around fresh parent Runtime construction), `core/reconciliation_sweep.py` (catch only around sweep CLI Runtime construction), `tests/test_bootstrap.py` (add tests only). MUST NOT touch: `core/audit_log.py`, `core/safety.py`, `security/*`, `core/route_entrypoint.py`, the worker, launcher, continuous cycle, `tests/test_f108_proposal.py`, deploy assets, the runbook, or the route numeric-input contract. | Javed has not yet reviewed the proposal (Batch G). It is therefore converted to a **merge precondition**: the draft PR serves as the "exact proposal" for his review after 12-21. Textual conflict with #49 (same bootstrap.py regions 34-84 and main()). |
| F-103 | W-f103-cp11-design-1204-r5 (r4 allowlist) | **NOT YET** | None granted. | The design's own reopen gate is unmet: a pinned deny-capable entry primitive, a reviewed F-108 containment interface, and Council acceptance of the F-093 dependency (F-093 is PARKED). AuditLog is staged behind Javed's B3 report, F-107 reviews, B7 and DEC-13. The design also needs Javed's answers (Council 1204 Q3-Q4). |
| F-096 | W-f096-design-1204-r8 (on top of r7) | **NOT YET** | None granted. | The design's reopen gate is unmet: Javed's F-132/B3 review plus a separate Council feasibility commission (transport, effect manager, status authority, clock). Seven G0 residuals remain open. #36 (guards.py) and #49 overlap. |

## F-109 pass criteria (implementation review)

1. Every r7 oracle passes. A blank `JARVIS_AUDIT_DB` produces the exact `AUDIT_DB_BLANK` refusal with exit 2 before resources, preflight or validation. Configured/blank pairs give identical results for each malformed input, with zero attempt-store access and zero dispatch. A missing value falls back to the data-derived default. Accepted values (including an outer-whitespace control) reach AuditLog and the protected inventory verbatim. The bootstrap diagnostic returns 1 without claiming HALT state. The hermetic deadline-first case exits with worker exit 9. Spies are installed in each fresh child.
2. Supplied Runtime instances keep their bindings and normal preflight. All preflight checks are retained.
3. The hermetic suite is green except for known pre-existing failures, each listed by name.
4. No check is weakened. Fail-closed behaviour is preserved. The diff stays within the named regions.
5. Linux real-process and OS pre-start proofs are separate scopes and are not credited here.

## Order

- **F-109**: branch `fix/f109-blank-audit-path` from aec1c87 as a standalone draft. Rebase it onto whichever of #49 (B6) or F-109 is authorized to land first, then re-verify the combined immutable tree (r7 option A).
- **F-103**: wait for F-093 acceptance, the entry primitive, containment and Javed. No branch.
- **F-096**: wait for Javed's F-132/B3 review and a Council feasibility commission. No branch. F-096 comes after F-109 and #49 because it also touches bootstrap.py.
