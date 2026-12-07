# COUNCIL scope ruling: four fixes (9, 10, 11, 13), r1 (FINAL)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Second-person check: pending (Javed).
Pin: origin/master aec1c87. Read-only work: source, records, PR diffs and CI log. No tests were run. This file replaces the earlier "PARTIAL - PAUSED" version.

**Authority.** This ruling authorizes nothing beyond the owner's approval as recorded on 2026-12-08: preparing the fixes as reviewed DRAFT PRs on non-master branches. A protected-file PR needs a Decision section in its body. Nothing merges without Javed. Aditya may overrule this ruling.

## Summary

| Fix | Verdict | Files | Base | Key constraint |
|---|---|---|---|---|
| 9 F-109 follow-up | GRANTED WITH CONDITIONS | core/bootstrap.py (PROTECTED; only `_resolve_audit_db` plus the new codes), tests/test_bootstrap.py | stack on #60 | Refuse a non-absolute path (covers `:memory:`, `file:`, relative, U+200B, BOM). A short r7 addendum must PASS independent review |
| 10 recovery-admission lock | GRANTED WITH CONDITIONS | infrastructure/guards.py, tests/test_patch.py (worker helper only), one new test file | stack on #36 | A lock error must end in a clean, typed non-admission. Never two winners. Do not lower `timeout=30` |
| 11 F-115 clock mix | NEEDS DESIGN FIRST | none yet | (later) after #60 | The accepted r5 design needs quorum/key infrastructure (owner-deferred). A clock-only design is needed, and it must include the launcher |
| 13 deployment files | GRANTED WITH CONDITIONS | new 01-CORE-ENGINE/deploy/systemd/ and deploy/env/, one new test, runbook (markers only) | master; rebase after #47 | The runbook stays the authority. A byte-for-byte sync test. Keep the `python -m main` placeholder and every do-not-enable note |

## Fix 9: reject in-memory, URI and non-absolute JARVIS_AUDIT_DB

**Facts.**
- The accepted design (wave3 W-f109-g0-1204-r7) explicitly leaves "relative-path policy, aliases, special files" out of its scope.
- The 12-07 Council scope grant (COUNCIL-protected-scope-f109-f103-f096-1207-r1) limits the bootstrap.py edit to the blank guard. This fix therefore extends both.
- rv109b results (Windows): `:memory:` failed (`.checkpoint.lock` gives Errno 22). The Linux GO result for `:memory:` is the reported finding; I did not re-run it.
- Each of `rel_audit.db`, `NUL.db`, U+200B and U+FEFF built a persisting audit DB plus its witness in the cwd, with emulated GO. That is the same cwd-dependent hazard class as F-109.
- Every caller on master uses an absolute path: runbook Stage 5 (`/srv/jarvis/data/jarvis_audit.db`), demo_harness, and the tests via tmp_path. local_dispatcher only passes the variable through.
- AuditLog connects without `uri=True`, so `file:` is a cwd-relative filename, not a URI. It is still refused.

**Ruling: require an absolute path.**
- Use `os.path.isabs(raw)`. On Windows, also require a drive or UNC prefix (`splitdrive`), because Python 3.12 counts `\x` as absolute.
- Check `:memory:` and a `file:` prefix (case-insensitive) first, with their own code, so the diagnostic is clear. Non-absolute values get a separate code. Both raise #60's `AuditConfigurationError` at the same point, before any resource is built.
- An accepted value is returned verbatim, never normalized.

**Conditions.**
1. An addendum to r7 (one page) goes in the PR record and gets an independent PASS before the PR leaves draft. It must contain:
   - the codes and messages
   - the Windows rule
   - an explicit supersession of r7's "outer-whitespace accepted verbatim" control: a leading space makes a POSIX path non-absolute, so #60's `outer_whitespace` case flips to refused
   - a decision on trailing whitespace only
   - residuals: Windows device names inside an absolute directory, and symlinked or aliased paths
2. No edits to core/audit_log.py, security/*, route_entrypoint, the worker, or the runbook. The f108_supervision and reconciliation_sweep catches from #60 already cover the new codes, so no change there unless a test proves otherwise.
3. Do not widen to JARVIS_SAFETY_DB, JARVIS_AUTONOMY_DB or JARVIS_DATA. Register a separate finding candidate for the same class there.

**Pass criteria.**
- These are refused with the exact code, zero constructor calls, zero files created in the cwd or data dir, `main` returning 1 with no HALT claim, and supervise/sweep returning the typed refusal: `:memory:`, `FILE:x`, `file:/abs`, `rel.db`, `./a.db`, U+200B, BOM, `C:rel` (Windows) and `\rooted` (Windows).
- The absolute default and an absolute override still reach AuditLog and the inventory verbatim.
- Fresh-child spy tests run on both OSes.
- Every r7 oracle not superseded by the addendum still passes.
- The hermetic suite is green, with known failures named.

## Fix 10: recovery-admission robustness

**Facts.**
- CI run 47880292139 failed identically on ubuntu-24.04 and windows-latest: one process got `OperationalError: database is locked` and three got `BrokenBarrierError`.
- The BrokenBarrierError results mean the failing process never reached `barrier.wait`. Inferred cause: the error is in pre-barrier setup (`RecoveryGuard(...)` constructing `RecoveryReservationStore`, which runs `PRAGMA journal_mode=WAL` plus `executescript` DDL from four fresh processes), or in `may_recover`. It is not in `claim()`. The implementer must confirm this from a captured traceback.
- `claim()` is a single autocommit conditional UPSERT. The exactly-one rule is sound and must stay unchanged.
- #36 (F-126) rewrites the same four `with self._connect()` sites to `closing(...)`.

**Design constraints.**
- Make store setup contention-safe:
  - run the DDL inside `BEGIN IMMEDIATE` so the busy handler applies
  - the WAL switch is idempotent, with a bounded retry only on SQLITE_BUSY or LOCKED
  - when the deadline expires, raise a typed error. Guard construction then fails closed: no guard, no recovery.
- `claim()` uses explicit `BEGIN IMMEDIATE`/COMMIT around the unchanged UPSERT. A residual busy or locked error becomes a typed non-admission (for example a `RecoveryAdmissionUnavailable` subclass of `RecoveryInFlight`) and is never treated as a win.
- If a COMMIT outcome is ambiguous, do not claim again. Any lease that was possibly written expires on its own (state this as fail-closed).
- Do not lower `timeout=30`. Do not catch broad exceptions.
- Forbidden: persistent_guards.py (if the same pattern exists there, report it as a separate scope), mission_runner.py, recovery_authorization.py, security/*.

**Pass criteria.**
- Reproduce the failure first and record it.
- Fresh-DB setup with 8 or more processes: zero errors.
- The existing 12x4 test passes unweakened. The worker helper may only call `barrier.abort()` and report setup errors distinctly.
- Stress test of 200 trials: never two winners.
- Negative test: an exclusive lock held past the timeout gives every contender a typed denial, zero winners, and no escaped exception.
- Green on both OSes in at least 20 consecutive CI runs.
- #36's closure tests stay green.

## Fix 11: F-115 deadline clock mix

**Facts.**
- f108_supervision.py:220 publishes `time.time() + remaining-monotonic`.
- The worker polls wall time (f108_worker.py:56). The launcher also checks the stored wall deadline (f108_launcher.py:120-164), and the request missed this.
- The only accepted design is sol-wave W-f115-g0-design-r5 (R-f115-g0-r5-84c2716: PASS). Its section 3 recommends a quorum-backed release authority, with "candidate B alone insufficient".
- batchI (wave1) records the owner's DEFER at Low "until Aditya decides to invest in quorum/key infrastructure".

**Ruling: NEEDS DESIGN FIRST.** A bounded clock-domain-only G0 (a subset of r5 sections 2 and 4) must contain:
1. Aditya's explicit statement on whether the 12-08 approval ends the batchI deferral or authorizes an interim step.
2. One process-comparable, non-civil clock for the parent, the launcher (pre-spawn and after-spawn checks) and the worker. Use Linux CLOCK_BOOTTIME or the selected Windows adapter, with rounding down to the tick.
3. The stored fields (clock ID, boot ID, integer start and duration) and checked integer arithmetic.
4. Fail-closed handling of clock-read failure or a boot change.
5. Migration: stop the service, never convert legacy `deadline_wall` rows, and hold them as `uncertain`.
6. An explicit list of what stays open: release authority, clone/restore and dual-active.
7. Coordination with #60, which edits supervise().
8. Tests with injected forward and backward wall-clock steps.

## Fix 13: deployment files out of the runbook

**Facts.**
- The runbook is a governance document (GOVERNANCE_MAP:138; CONTRIBUTING section 10). Its banner blocks deployment under F-093/F-094 and grants no authority. It is not in FORBIDDEN_RELATIVE or CONTRIBUTING section 6.
- Stage 9 has jarvis.service with the `ExecStart=... python -m main` placeholder and "do not enable".
- Stage 9b has the sweep service and timer. Stage 5 has jarvis.env.
- Polkit already lives in protected campaigns/H0-recovery-privilege/policy/50-jarvis-recovery.rules, with F046-POLKIT markers in the runbook.
- Draft #49 adds deploy/cp0708/ (the halt-alert unit). #47 edits Stage 4 only.

**Ruling.**
- The runbook stays authoritative. The files are verbatim extracts:
  - deploy/systemd/jarvis.service
  - deploy/systemd/jarvis-reconciliation-sweep.service and .timer (names exactly as in the runbook)
  - deploy/env/jarvis.env.template
- Each file carries a fixed header: extracted from HARDWARE_RUNBOOK Stage N; do not install, enable or start; F-093/F-094; placeholder ExecStart (G5 hold).
- Add marker pairs to the runbook (the F046 pattern). Add a hermetic test that compares each marked block byte-for-byte with the file body after the header. The test also checks the existing polkit block against the campaigns file, read-only.
- Exclude:
  - an installer script or any `systemctl enable`
  - any edit to unit content, [Install] sections or the placeholder
  - the Stage 10 dummy unit and Stage 12 drop-ins
  - the halt-alert units (they wait for #49)
  - moving or copying the polkit rule
- Docs-only is the acceptable fallback if Javed prefers it. The value of this fix is drift detection only. It does not make deployment any closer.

**Pass criteria.**
- The sync test fails when one byte changes in either copy, and also when a marker is missing.
- No runbook prose changes other than the markers.
- `systemd-analyze verify` is optional and must not be required in CI.
- The hermetic suite is green.
