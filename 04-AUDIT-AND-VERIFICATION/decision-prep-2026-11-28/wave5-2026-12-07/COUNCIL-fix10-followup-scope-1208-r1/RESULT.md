# COUNCIL-fix10-followup-scope-1208-r1 -- FINAL

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only; no Codex. Inputs: PR #64 diff (origin/fix/recovery-admission-lock-contention, bc31f02, stacked on #36 b0220fd), FIX10-WORKER-REPORT.md, FIX10-REVIEW-A-PARTIAL.md, FIX10-REVIEW-B-PARTIAL.md. Aditya may overrule.

## Verdict: GRANTED WITH CONDITIONS

## Scope (exact files)
- `01-CORE-ENGINE/infrastructure/guards.py` (release(), active(), may_recover()).
- `01-CORE-ENGINE/infrastructure/persistent_guards.py` (begin_attempt Phase-1 failure path only).
- Tests: extend `01-CORE-ENGINE/tests/test_recovery_admission_contention.py`; may add one new test file for persistent_guards. No other test edits except a helper in test_patch.py if strictly needed.
- Protection check: neither guards.py nor persistent_guards.py is in `security/scope_guard.py` FORBIDDEN_RELATIVE or a `SourceArtifact(... PROTECTED)` entry in `security/protected_state_registry.py` (the registry only imports `RECOVERY_CLAIM_STATE_FILENAME` from persistent_guards; that constant and the claim-db filename must NOT change). No protected file is in scope. `core/mission_runner.py` (protected) must not be touched.

## Design constraints
1. release(): UPDATE is owner-scoped and idempotent, so a bounded retry on contention only (same `_is_contention`, same deadline/backoff shape as setup, bounded by `busy_timeout_seconds`) is allowed. On deadline: raise typed `RecoveryStoreUnavailable` (or a new subclass of it, e.g. `RecoveryReleaseUnavailable`). Never swallow; never drop or rewrite another owner's lease; non-contention errors pass through unchanged. Existing try/finally token-clearing in both end_attempt() methods stays as is (the lease then expires; disclose this in the docstring, including that persistent end_attempt has already made the claim row terminal, so the sweep cannot release it early).
2. active(): contention raises typed `RecoveryAdmissionUnavailable`; may_recover() catches only that type and returns DENY ("recovery admission store unavailable"), i.e. fail-closed as in-flight. No retry needed. Non-contention errors unchanged.
3. persistent_guards begin_attempt: catch ONLY `RecoveryAdmissionUnavailable` from claim(); close the own row via the existing `_terminate_own_claim(resource_key, "refused")` path (same best-effort CAS semantics), then re-raise the same exception. Before terminating, confirm the lease is not held under this claim_id (`_current_owner(...) != claim_id`); if that read fails or matches, leave the row `pending` for the sweep. Unknown/raw errors: no change (row stays pending).
4. No change to the UPSERT, lease length, `busy_timeout_seconds` (30), setup code, or the F-126 connection count.

## Pass criteria
- Contention tests (EXCLUSIVE lock held past a shortened timeout): release() raises the typed error after bounded retry and the row is unchanged; release succeeds when the lock clears inside the window; active() contention -> may_recover() DENY, no raw OperationalError.
- persistent: typed denial -> own claim row `terminal`/outcome `refused`, no lease row for claim_id; raw OperationalError -> row stays `pending`; lease-held-by-claim_id case -> row stays `pending`.
- 200x8 test still exactly 1 winner, 0 errors; full hermetic suite green except the known F-122 pair; timeout default still 30.0.

## Base
Stack on #64 (origin/fix/recovery-admission-lock-contention). Merge order #36 -> #64 -> this.
