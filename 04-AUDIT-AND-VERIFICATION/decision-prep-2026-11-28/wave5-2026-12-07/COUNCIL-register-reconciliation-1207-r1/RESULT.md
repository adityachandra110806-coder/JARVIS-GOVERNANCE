# COUNCIL-register-reconciliation-1207-r1: decision sheet

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only review. This ruling **decides nothing**. Aditya decides and may overrule each row. Second-person check pending (Javed).

Inputs: `FINDINGS.md` at `origin/master` `aec1c87` and at the head of the open register stack `origin/docs/findings-register-dedupe-1206` `3a5530a` (PR #53 on #48 on #39). Code evidence read at `aec1c87`. Rulings read: `codex-2026-11/COUNCIL-batchG-pr19-p0-high-r1`, `COUNCIL-batchH-medium-r2`, `COUNCIL-batchI-low-unclassified-r1`, `wave3-2026-12-04/COUNCIL-register-closures-1204-r1`. Allowed values (register header lines 7-8): FIXED, MITIGATED, ACCEPTED RISK, N/A, OPEN, WAITING_FOR_COUNCIL, WAITING_FOR_INDEPENDENT_REVIEW.

Mapping rule used: if any sub-claim is still unresolved, the row is OPEN and the resolved parts go in the note. CLOSED with a code, test or doc fix maps to FIXED. CLOSED with no defect maps to N/A. A limitation that was documented on purpose maps to ACCEPTED RISK.

## Table

| ID | At #53 head | Recommended | Condition | Evidence |
|---|---|---|---|---|
| F-092 | OPEN | FIXED | Effective only after Javed's recorded review and the independent implementation security review (both must cover the A5 timing evidence); UNC-009 stays open | PR #1 `b592535`; `capabilities/cross_device_sync.py:67,86-108`; `tests/test_f092_unauth_drain.py` (12 tests); register-closures-1204 §1 |
| F-113 | OPEN | FIXED | Effective after Javed's review (already ruled) | `b837670`; `capabilities/research.py:103,131,142`; R-f113-close-1203-r1 CLOSE; batchI |
| F-130 | OPEN | FIXED | Effective after Javed confirms on master (already ruled) | PR #8 `b167a2e` (`capabilities/scheduling.py`, C9 doc); batchI |
| F-114 | OPEN | FIXED (test mechanism) | Javed's check on master; keep the historical T2 failed gate and the T2/T3 holds | PR #5 `ed4ad7f`/`4d976b7`, `tests/test_f108_proposal.py:239-269`; batchH-r2 |
| F-112 | CLOSED | FIXED | None new (ruled "close after merge"; merged) | `84c2716` `tests/test_a3_bounded_execution.py:737-770`; PR #25 `791207b` `core/executor.py:15-24`; batchI |
| F-100 | FIXED | FIXED (keep) | Javed check; live timer under F-018 | `f71582f`; `infrastructure/persistent_guards.py:129,479`; `tests/test_future_heartbeat_guard.py` (10) |
| F-010 | FIXED | FIXED (keep) | Javed check; scope limited to a 5 s inactivity timeout | PR #11 `0e4e50a`; `cross_device_sync.py:42`; batchG |
| F-015 | PARTIALLY FIXED | OPEN | Sub-claim 2 must be fixed before ObjectionLog is wired | PR #6 `51c8f22`; `core/objection.py:55,346`; batchG |
| F-017 | PARTIALLY CLOSED | OPEN | NTFS ACL evidence plus an unmocked `os_enforced=True` run | register-closures-1204 §2; `security/scope_guard.py:282-307` |
| F-079 | PARTIALLY ADDRESSED | OPEN | Four exercised passes on the selected B4 host | `f29ae15`; batchI F-079 |
| F-115 | OPEN | OPEN (keep) | Owner deferral; Low; not fixed in code | `core/f108_supervision.py:220`, `core/f108_worker.py:56`; batchI |
| F-116 | OPEN | OPEN (keep) | A2 ruling on `ddc6b30`, then Javed | `8eff01d`, `ddc6b30`; batchI |
| F-126 | ACCEPTED RISK + fix pending | OPEN | ACCEPTED RISK once PR #36 merges | PR #36 not on master; batchI |
| F-029 | ACCEPTED RISK (partial) | OPEN | Principal-identity part deferred to the next approved mission_runner scope | batchI |
| F-052 | ACKNOWLEDGED, DOCUMENTED | ACCEPTED RISK | None | `core/executor.py:28-42`; HANDOVER SS193 |
| F-060 | CLOSED | FIXED (documentation) | None | `5c6c64d`; COUNCIL_RULING_pkg2-v2 |
| F-091 | CLOSED | FIXED | None | `4b099bb`; REVIEW_RESULT_F091-exec PASS |
| F-136 | CLOSED | FIXED (documentation) | Javed check | PR #15 `c65739f` |
| F-063 | CLOSED (no defect) | N/A | None | the row itself |

## Per-row reasoning

**F-092.** The drain fix is merged (`b592535` is an ancestor of `aec1c87`). It is a bounded, semaphore-limited drain that sets each read timeout from the remaining monotonic budget (`cross_device_sync.py:67,86-108`). The official VM Gate B passed 40/40 in each of five runs. The 1204 ruling holds closure for two things: Javed's recorded review and an independent implementation security review. The 1205 ruling adds that both reviews must address the A5 overruns. Recommend FIXED, effective only when both reviews are evidenced. Until then the row stays OPEN. Residuals: UNC-009 causation, the unexplained A5 overruns, and the separate BrokenPipeError observation. Production-host evidence stays under B4.

**F-113.** `b837670` starts the total timeout at fetch entry and applies it to DNS (`research.py:103,131,142`). An independent close review (R-f113-close-1203-r1) returned CLOSE. Council already ruled the closure effective after Javed's review. Residual: host scheduling and cleanup can still delay the return past the deadline.

**F-130.** PR #8 corrected the scheduling docstring, the C9 spec and the historical reports. Council ruled the closure effective after Javed confirms the correction on master. No behavior change was in scope.

**F-114.** The finding describes a test failure mechanism: two different clocks were sampled for admission and for the launcher. PR #5 (`4d976b7`) gives the test one test-owned clock. That removes the mechanism, and batchH-r2 approved this fix. Recommend FIXED, described as the test mechanism only. The historical T2 failure stays a failed gate with its cause unproven, and the T2/T3 holds keep their own disposition. Condition: Javed records his check on master.

**F-112.** The test now accepts either SUCCEEDED or the fail-closed REJECTED and checks invariants for both (`84c2716`). PR #25 corrected both executor passages. batchI ruled "close after merge", and both changes are merged, so the CLOSED cell maps directly to FIXED.

**F-100 and F-010.** These rows are already FIXED and the code confirms it: the 5 s future tolerance is at `persistent_guards.py:129,479`, and the 5 s request timeout is at `cross_device_sync.py:42`. No change is recommended. The notes should keep two scopes visible: a connection that keeps making progress can stay open past 5 s (F-010), and live timer evidence belongs to F-018 (F-100).

**F-015.** PR #6 fixed sub-claims 1 and 3: CAS exhaustion is now logged (`objection.py:346`) and invalid pointer state is reported. Sub-claim 2, the checkpoint-to-commit durability gap, is open, and the owner made its fix a precondition for production wiring. MITIGATED would understate that, so recommend OPEN, with the fixed parts listed in the note.

**F-017.** The Linux link-test self-skip sub-claim is closed, and the extended-length path sub-claim was closed earlier under CR-4. The NTFS `os.access(W_OK)` limitation and the positive `os_enforced=True` evidence are still missing: all VM preflights reported ScopeGuard advisory. Recommend OPEN, with "partially closed" in the note.

**F-079.** Coverage was added in `f29ae15` and passed under WSL2. batchI deferred closure until all four cases are exercised on the selected B4 host. Recommend OPEN. The related F-139 / PR #46 work does not close this row.

**F-115.** Not fixed in code. The parent still persists a wall-clock deadline derived from remaining monotonic time (`f108_supervision.py:220`), and the worker compares it with wall time (`f108_worker.py:56`). `ddc6b30` only added test clocks. The owner deferral stands. Record gap: the severity cell still says "Pending (Council)", but batchI recorded Low.

**F-116.** The test clocks are merged (`8eff01d`, `ddc6b30`), but batchI deferred the finding at Low pending A2's ratification or re-review of `ddc6b30`. The two historical failed Linux gates stay recorded. The severity cell has the same Low record gap as F-115.

**F-126.** The frozen-reader risk was accepted. The approved fix for the guard-store connection is PR #36, which is not on master. Recommend OPEN until PR #36 merges, then ACCEPTED RISK with the reader revisit trigger.

**F-029.** The kill-switch placement risk was accepted. The principal ambiguity (`"UNKNOWN"`) was deferred with a named trigger. Under the mapping rule the row is OPEN, and the note records the accepted part. If the owner prefers ACCEPTED RISK with a tracked deferral, that is a defensible alternative.

**F-052.** Council chose the documentation-only option. The trade-off is documented at `executor.py:28-42`, and the row itself calls it "an accepted, disclosed limitation". That maps to ACCEPTED RISK.

**F-060, F-091, F-136, F-063.** F-060, F-091 and F-136 each record a fix that landed: a docstring repair, a missing test half, and a contract reconciliation. They map to FIXED, with F-060 and F-136 marked as documentation-only. F-063 records no defect, which maps to N/A.

Other qualified values were checked and left alone because their leading value is allowed: F-011 "FIXED (bounded)", F-085 "FIXED (6 of 6...)", the "OPEN candidate" rows and F-049 WAITING_FOR_COUNCIL. A later cleanup could drop the word "candidate".

## How to apply

- All changes are record-only. Put them in one later register PR stacked on #53, after #39, #48 and #53 merge or are rebased. Change no code.
- The owner Decision is required per row or as one batch. Use the format "Decided by: Aditya (owner) <date>. Second-person check: pending (Javed)."
- For conditional rows (F-092, F-113, F-130, F-114), write the recommended value as "approved, effective on <condition>". Keep the cell at OPEN until the condition is evidenced, as the register already does for F-113 and F-130.
- Keep each prior value as dated history in its cell and add a change-log entry.
- This sheet decides nothing. Aditya decides and may overrule any row.
