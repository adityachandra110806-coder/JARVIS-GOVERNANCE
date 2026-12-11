## RULING

**APPROVE D-1 as a contract revision**, subject to independent re-review and the Clone A proof below.

## REASONS

At `b6r1/d-enroll` commit `e62e78f`, both enrollment children require `PRAGMA journal_mode=WAL` to return `("wal",)`, then fetch one `SELECT count(*) FROM sqlite_master` result on the same connection. P1 requires zero. Both children run `_trip_sidecars` and `_verify_open` before the transition and again after COMMIT while the connection remains open. `_trip_sidecars` requires both sidecars, verifies their file policy, checks identity continuity after COMMIT, and rejects a rollback journal. `_verify_open` requires newly observed matching descriptors on the pinned mount. [Enrollment code](/D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:811) · [Sidecar checks](/D:/jarvis-work/b6r1/d/01-CORE-ENGINE/core/safety.py:299) · [Descriptor checks](/D:/jarvis-work/b6r1/d/01-CORE-ENGINE/core/safety.py:190)

The builder’s Windows SQLite 3.49.1 probe observed that the WAL pragma returned `wal` before either sidecar appeared. The schema read caused both to appear. The revised sequence gives SQLite that opportunity before applying the live checks required by CQ-10. The existing `p1_after_wal` hook now fires after the schema read, so D-T23 needs a separate case for interruption between the pragma and the read. [Builder evidence](/D:/jarvis-work/b6r1/RESULT-D.md:15) · [P1 ordering](/D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:950) · [CQ-10](/D:/jarvis-work/council/COUNCIL-b6r1-contract-r1-RULING.md:85)

## CONDITIONS

**Exact replacement for §4.6 step 10**

> 10. P1 child (`daemon-user`). Require `require_daemon()`, pin the store, and obtain `conn, info, before = _connect_verified(current, directory)`. On that connection, require `PRAGMA journal_mode=WAL` to return `("wal",)`. Then execute `SELECT count(*) FROM sqlite_master` once and fetch its result. Require the count to be zero. Before starting the transaction, obtain `sc = safety._trip_sidecars(current, directory, {})` and run `safety._verify_open(current, directory, info, sc, before)`. Require `helper._transition(conn, current, "P1", epoch=1)` to return `(1, "PENDING", "TRIPPED")`. After COMMIT and before close, obtain `sc2 = safety._trip_sidecars(current, directory, sc)` and run `safety._verify_open(current, directory, info, sc2, before)`. Close `conn` in `finally`. Require `_read_db(current) == (1, "PENDING", "TRIPPED")` to reach S3. A pre-transaction failure gives exit 3 for a recognized state or exit 4 otherwise, by fresh state read. A failed post-COMMIT live check gives exit 4. Apply the §4.7 child-interruption rule on signal or loss of the child result.

**Exact replacement for §4.6 step 12**

> 12. ACTIVE child. Before connecting, require `current.halt_present()` and `verified_flag(anchor, "RESTART_BLOCK")`. Pin the store and obtain `conn, info, before = _connect_verified(current, directory)`. On that connection, require `PRAGMA journal_mode=WAL` to return `("wal",)`. Then execute `SELECT count(*) FROM sqlite_master` once and fetch its result. Step 12 imposes no schema-count predicate. Before starting the transaction, obtain `sc = safety._trip_sidecars(current, directory, {})` and run `safety._verify_open(current, directory, info, sc, before)`. Require `helper._transition(conn, current, "ACTIVE", epoch=1)` to return `(1, "ACTIVE", "ARMED")`. After COMMIT and before close, obtain `sc2 = safety._trip_sidecars(current, directory, sc)` and run `safety._verify_open(current, directory, info, sc2, before)`. Re-check HALT and RESTART_BLOCK. Close `conn` in `finally`. Require `_read_db(current) == (1, "ACTIVE", "ARMED")` to reach S5. Apply step 10’s failure and interruption rules. If HALT or RESTART_BLOCK fails verification after COMMIT, exit 4 with `HALT changed during enrollment`.

**Exact replacement for the §4.7 UNVERIFIED note and resolution rule**

> **UNVERIFIED until A7 on the reviewed Clone A.** On a fresh scratch DB, record which sidecars exist immediately after the successful WAL pragma and again after the schema read. Either pre-read observation is acceptable. After the read, both `-wal` and `-shm` must be present and must be regular files owned by `jarvis-state:jarvis-state`, mode `0660`, link count 1. Prove that the actual step 10 and step 12 live checks pass before the transaction and after COMMIT, while their connections are open.
>
> **Resolution rule (Council CQ-10).** If A7 shows that any specified live check or D-T23 interruption case fails, STOP, revise the contract, and obtain independent re-review. Post-close read-back, omitted descriptor checks, and relaxed file policy are prohibited as substitutes.

**Exact Clone A proof conditions**

> Independently re-review the revised contract and WP-D delta before stacking. Review and record the exact integrated commit before Clone A proof. Run A7 under the existing HP authorization and CQ-11 rules with HALT asserted throughout. Add `-s` to the existing A7 pytest command and retain the output off-host, including the commit, Python and SQLite versions, sidecar observations from `test_sidecar_facts_after_wal_switch`, and the real enrollment and verification result. The scratch sidecar probe supplies file facts. The real enrollment test must exercise the production live checks in both children.
>
> Extend D-T23 on the root-owned scratch fixture with a real SIGKILL immediately after the successful step 10 WAL pragma and before the schema read. Require exit 3 at S2 there and at the existing post-read kill point, exit 3 at S3 after P1 COMMIT, and exit 3 at S5 after ACTIVE COMMIT. For each case, record the interruption state and inventory, then require the same commit invocation to return exit 0 at the D-T11 end state and `verify` to return `VERIFIED`, with HALT present and RESTART_BLOCK verified. Require the rollback-journal fixture to return exit 4 with inventory unchanged. If proof tooling cannot be verified, record A7 as NOT RUN and the sidecar and interruption checks as UNVERIFIED.

## DISSENT/RISKS

Clone A behavior remains unverified. The reported Windows probe establishes the observed sequence on that build. The Linux scratch probe checks file facts, and the production checks provide the descriptor evidence. The current rollback-journal fixture supplies a synthetic `-journal` entry and establishes refusal of that entry. This review was read-only. No files were changed and no tests or clone proof were run. [Linux proof tests](/D:/jarvis-work/b6r1/d/01-CORE-ENGINE/tests/test_cp0708_enroll_linux.py:239)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).