# REVIEW-F002-2B-1210-B: independent adversarial review B of F-002 Track 2B

- Subject: commit `d088095` on `feat/f002-track2b` (parent `a051f41` = #87 + #81 merged)
- Reviewer: Claude (fresh, review B). No Codex. Did not read REVIEW-F002-2B-1210-A.md or F002-TRACK2B-IMPL-1210.md.
- Method: read the diff and `core/objection.py` first and formed a view; then read Council scope `COUNCIL-f002-f006-scope-1209-r1/RESULT.md` section 6 and compared.
- Scratch: a detached worktree at `D:\jarvis-work\scratch\f002b-revB` (removed at the end); probes under `D:\jarvis-work\scratch\f002b-revB-probe\`; temp files under `D:\jarvis-work\scratch\f002b-revB-tmp\`. Windows 11, Python 3.12. Nothing was run on Linux.

## Verdict

**PASS WITH FINDINGS. No blocking safety defect. Fix F1 and F2 before the draft is lifted, or have the owner explicitly accept them.**

- Nothing in `d088095` weakens an existing gate or opens a fail-closed path. ScopeGuard only gains denials. Preflight `go` and `blockers` are unchanged by the new report (mutation B3 caught), and a report failure is contained (mutation R3 caught).
- The preflight report never raises a verdict.
- Record mode leaks no evidence (probes P7/P8, mutation R4 caught).
- Two Medium defects come from this commit's own code:
  - F1: the operator's `--verify` turns a deleted (broken) store into `intact`.
  - F2: every objection recording depends on the full `Runtime()`, so a corrupted audit DB or a bad env var blocks all dissent recording.
- F3 (Medium): the read-only report will read `broken` on the planned dedicated-writer host layout.
- The other findings are Low or Info: docstring overclaims, a 35 s lock delay, two surviving mutations (test gaps), and a tamper model that is inherited, not new.

## Findings

A finding marked CONFIRMED was reproduced by a run (probe output quoted). UNCONFIRMED means I found it by reading the code and did not run it.

**F1 (Medium, CONFIRMED). `--verify` turns a "broken" store into "intact".** `core/objection_entrypoint.py:209-213`. `verify()` only short-circuits on `absent`. For any other state it calls `open_objection_log()`, which runs `ObjectionLog.__init__` (`core/objection.py:176-198`): mkdir, create schema, reconcile/replay pending, create the state DB. Scenario: the attacker deletes `objections.sqlite3` and `objections.checkpoint` and leaves `objections.checkpoint.lock`. Preflight reports `broken: objection database missing`. The operator runs `--verify` to investigate. That run creates a fresh empty store and prints `{"rows": 0, "state": "intact"}` with rc 0. From then on preflight reports `intact`. Probe P4:
`P4 report before verify: broken: objection database missing` / `P4 --verify stdout: {"rows": 0, "state": "intact", ...}` / `P4 --verify rc: 0` / `P4 report after verify: intact`.
`--history` has the same write path. Both also replay a pending record, and the hash is unkeyed, so an attacker can craft that record. Fix: make `--verify` and `--history` go through the read-only path (the `objection_store_report` reader, or reuse its result) and never construct the log; or refuse when the report is `broken: ...`.

**F2 (Medium, CONFIRMED). Recording an objection depends on the health of the whole Runtime, so breaking an unrelated store blocks every objection.** `core/objection_entrypoint.py:179-194`. `_runtime()` constructs the full `Runtime()`: KillSwitch, AutonomyDial, AuditLog, ScopeGuard, RecoveryAuthorizer. That only works if the audit, safety and autonomy DBs open and every env var parses. Probe P10:
`P10 garbage audit db 4 {"error": "construction failed: DatabaseError", ...}` / `P10 bad JARVIS_BLAST_WIDTH 4 {"error": "construction failed: ValueError", ...}`.
The daemon account can write `jarvis_audit.db` (preflight requires `data_writable`), so it can block all dissent recording without touching the objection store. Under the planned B4/F-093 host model the objection store has its own writer identity, but recording would still depend on stores the daemon can corrupt. This weakens the "independent recorder" property. It does not open any action gate. Fix: resolve only `JARVIS_DATA` (through the same `_resolve_state_path` check) and build `ObjectionLog(os.path.join(data, "objections"))` directly, without building the gates. Scope section 6 does not require `Runtime()` in the entrypoint.

**F3 (Medium, CONFIRMED on Windows). The read-only preflight report fails on an intact store the reader cannot create files in, which is exactly the planned dedicated-writer host setup.** `core/objection_entrypoint.py:101-103` together with `core/objection.py:200-204`. The DB is in WAL mode. A `mode=ro` connection still needs to create `-wal`/`-shm` when they are absent. Probe P11 used an intact store with the sidecars removed and the reader denied file creation via icacls `(AD,WD)`. It returned `P11 report, dir denies create: broken: OperationalError`. Once B4/F-093 makes the directory writer-owned and the daemon a reader, preflight would report a false `broken` every time the sidecars are absent, for example after a clean close. That is a fail-safe direction, because it never shows a false `intact`. But it makes the report useless and trains operators to ignore `broken`. Not run on Linux. Expected to behave the same: SQLite read-only WAL needs the -shm to exist or be creatable.

**F4 (Low, CONFIRMED). The "never creates any of its files" claim is false: the report creates the `-wal`/`-shm` sidecars.** Docstring at `core/objection_entrypoint.py:76-78` and the scope ("It never creates the store"). Probe P1, intact store:
before `['objection_state.sqlite3','objections.checkpoint','objections.checkpoint.lock','objections.sqlite3']`, after: the same plus `objections.sqlite3-shm` and `objections.sqlite3-wal`.
Preflight therefore writes into the objection directory as the daemon identity. The sidecars are registered as PROTECTED, so nothing outside the registry is created. `test_preflight_report_broken_cases_do_not_create_files` checks only broken cases. The intact case, which is where the files get created, is untested. The store itself (directory and DB) is never created, which does meet the scope's literal wording.

**F5 (Low, CONFIRMED). The report is not lock-free: a SQLite lock delays preflight about 35 s.** `core/objection.py:202-203` (`timeout=30`) as used by `objection_store_report`. The attacker holds `PRAGMA locking_mode=EXCLUSIVE; BEGIN EXCLUSIVE; UPDATE`. Probe P5: `broken: OperationalError after 35.2s`. The verdict stays fail-safe (`broken`, no `go` change), but the docstring claim that preflight "is never delayed by an objection writer" is wrong. Fix: open the report connection with a short or zero busy timeout.

**F6 (Low/Info, CONFIRMED). `intact` means "internally consistent", not "untampered".** The row hash, watermark and checkpoint are all unkeyed SHA-256 in the same directory. Probe P3 removed the last row, fixed the head and dropped the last checkpoint line: `intact`. Probe P3b replaced a middle row's evidence with `FORGED` and recomputed the row chain, head tip and checkpoint chain: `intact`. Probe P2 deleted every file or the whole directory: `absent`, indistinguishable from "never recorded". This comes from `core/objection.py`'s design (its docstring line 26 says the host must protect the files), not from this commit. But this commit now prints `objection_log: intact` in preflight with no qualifier. Recommendation: document in the preflight line or docstring that `intact`/`absent` are not tamper-proof until B4/F-093, and do not use them as evidence of no tampering.

**F7 (Low, CONFIRMED). The claim that "route_entrypoint and mission_runner do not import it" is inaccurate.** `core/objection_entrypoint.py:10-11`. `core/route_entrypoint.py` imports `core.bootstrap`, which now imports `core.objection_entrypoint` at module top (`core/bootstrap.py:25`). Probe P9: `'core.objection' in sys.modules, 'core.objection_entrypoint' in sys.modules` -> `True True` after `import core.route_entrypoint`. Nothing on the action path calls the log, so dispatch is not delayed (the scope test `test_route_step_outcome_unaffected_by_broken_store` passes). But an import-time failure in `core/objection.py` or `core/campaign_state.py` now prevents `/route` from starting. That fails closed, and it is new coupling the docstring denies. Fix: correct the docstring, or import lazily inside `Runtime` methods.

**F8 (Low, UNCONFIRMED). Exit code 3 "refused (not recorded)" can later turn into a recorded row.** `core/objection_entrypoint.py:21`. `core/objection.py:471-478` says a `sequence=None` result may still be replayed later when a tip orphan already existed. A caller that retries on exit 3 can end up with two rows. The docstring should say "not recorded now; may be replayed".

**F9 (Low, UNCONFIRMED). Unbounded memory and time growth.** `_read_pending` reads the whole pending file (`read_bytes`). `_read_checkpoints` reads line by line, but a single line has no length bound. `_verify_all` loads every row into a list. Each record verifies the whole chain twice (O(n) per record, O(n^2) overall), and the report is O(n). Nothing rate-limits the entrypoint, and the store shares `JARVIS_DATA` with the safety and audit DBs. A caller that loops `record`, or an attacker who writes a multi-GB pending file, can slow or OOM preflight (preflight would then die, not report go) and fill the data volume. On Linux a FIFO planted at `objections.checkpoint` would block `open()` and hang preflight indefinitely. The report's `try/except` does not cover hangs. Not tested on Windows.

**F10 (Info).** The registry protects the 10 files, but not the `objections/` directory entry itself (rename or delete of the directory). In production ScopeGuard already denies any write outside `JARVIS_APP`, so this matters only if `JARVIS_DATA` is nested under the app. The real protection is host work (B4/F-093), as stated.

### Questions from the brief, answered

- **Forge, suppress, reorder or truncate objections:** with daemon-account write access to `JARVIS_DATA/objections`, yes: F6 (forge or truncate with recomputed hashes; delete-all reads `absent`). Suppression is also possible without touching the store: F2. These are all within the host-protection gap the scope defers to B4/F-093. Only F1 and F2 are made worse by this commit's own code.
- **Preflight reporting `intact` over a tampered chain:** only after coordinated recomputation (F6), or after an operator `--verify` heals a deletion (F1). A non-coordinated edit (garbage checkpoint, malformed pending, missing DB, corrupt DB) reads `broken` (P6 and the wiring tests).
- **Hang, crash, exhaustion:** preflight can be delayed about 35 s (F5, confirmed) and unboundedly with a FIFO on Linux (F9, unconfirmed). Preflight cannot be crashed by the report: every `Exception` is contained, and mutation R3 proves the test enforces this. The entrypoint bounds stdin at 64 KiB + 1 and rejects deep nesting, oversize input and NUL (P8, rc 2).
- **Evidence leaks:** none found in record mode. Errors are fixed strings or class names (P7, P7b, and mutation R4 is caught). `--verify` prints `str(exc)` from `verify_chain`, and that can include filesystem paths from OSError and sqlite messages. That is operator-only output, but it is not "class name only".
- **Writes outside JARVIS_DATA/objections:** `Path.resolve()` follows a symlinked `objections` directory, so the writer can be redirected by whoever controls `JARVIS_DATA`. That is the same trust as the existing DBs. Request fields never reach a path.
- **Registry bypass via sidecars or temp files:** the WAL/SHM sidecars of both DBs, `objections.pending` and `objections.pending.tmp` are all enumerated. Both DBs use WAL, so no `-journal` is normally produced. No gap found besides F10.
- **Preflight racing a concurrent recording:** the report reads rows, head, checkpoint and pending in separate autocommit statements with no lock. A concurrent record can therefore read as transiently `broken` (watermark mismatch, uncommitted checkpoint, or pending awaiting replay), which is documented. I found no ordering that makes a tampered store read `intact`.
- **Does anything weaken an existing gate or open a fail-closed path?** No. ScopeGuard gains 2 relative and 10 absolute entries (strictly more denial). The enforcement report can only add "unprotected" lines. The preflight `go`/`blockers` are computed before the report and do not depend on it (mutation B3 caught).
- **Does the preflight report ever raise a verdict?** No. It is never added to `blockers` and `go` never reads it. When the report raises, the exception is contained as `broken: <Class>`.

## Mutation table

Each mutation replaced one exact string in the scratch worktree, ran the listed tests, and restored the original bytes. Runner: `D:\jarvis-work\scratch\f002b-revB-probe\mutate.py`.

| # | Mutation | File | Result | Killing test |
|---|---|---|---|---|
| B1 | drop objection paths from resolver (`_under_objections` returns None) | security/protected_state_registry.py | KILLED | test_registry_objection_artifacts_protected_under_data |
| B2 | construct ObjectionLog eagerly in `Runtime.__init__` | core/bootstrap.py | KILLED | test_runtime_construction_does_not_create_store |
| B3 | `broken` becomes a preflight blocker | core/bootstrap.py | KILLED | test_preflight_objection_report_non_blocking |
| B4 | truncate oversize evidence instead of rejecting | core/objection_entrypoint.py | KILLED | test_entrypoint_rejects_oversize_evidence |
| B5 | exit 0 on refusal | core/objection_entrypoint.py | KILLED | test_entrypoint_failure_nonzero_no_evidence_echo |
| B6 | remove core/objection.py from FORBIDDEN_RELATIVE | security/scope_guard.py | KILLED | test_scope_guard_blocks_objection_sources |
| R1 | missing DB reported as `absent` | core/objection_entrypoint.py | KILLED | test_preflight_report_broken_cases_do_not_create_files |
| R2 | report reader ignores the pending file (wrong name) | core/objection_entrypoint.py | KILLED | test_registry_objection_artifacts_protected_under_data (name pin) |
| R3 | report exception escapes preflight (narrow except) | core/bootstrap.py | KILLED | test_preflight_objection_report_non_blocking |
| R4 | evidence echoed in the invalid-id error | core/objection_entrypoint.py | KILLED | test_entrypoint_invalid_input_exit_2_no_evidence_echo[bad_mission_id] |
| R5 | report opens the DB read-write instead of `mode=ro` + query_only | core/objection_entrypoint.py | **SURVIVED** (21 passed) | none: F11 |
| R6 | report passes `allow_orphan=True` (accepts an uncommitted tail checkpoint) | core/objection_entrypoint.py | **SURVIVED** (wiring + test_objection.py, 58 passed) | none: F11 |

The first two runner passes failed on a harness fault: the `--basetemp` parent was missing, and CRLF line endings broke the string match. All 12 were re-run cleanly. Worktree status was empty after every run.

**F11 (Low, CONFIRMED by mutation). Test gaps in the report.** R5: no test pins that preflight opens the DB read-only. R6: no test shows that an uncommitted tail checkpoint (attacker deletes the last DB row and fixes the head, keeping its checkpoint line) reads `broken`. With `allow_orphan=True` that case would read `intact` and every test still passes. Add both tests.

## Counts

- Targeted (worktree at d088095, from 01-CORE-ENGINE): `tests/test_objection.py tests/test_objection_durability.py tests/test_objection_wiring.py tests/test_protected_state_registry.py tests/test_h0.py`: **176 passed, 1 skipped** (98 s).
- Full hermetic run, `python -m pytest -q --ignore=tests/platform`: **2439 passed, 2 failed, 24 skipped, 21 deselected, 26 xfailed** (704 s). The 2 failures are exactly the allowed F-122 AUX pair (`test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`, XPASS(strict)).
- Mutations: 12 run (6 scope-named B1-B6, 6 own R1-R6). 10 killed, 2 survived (R5, R6).
- Probes: P1-P11 (`probes.py`, `probes2.py`, `probes3.py` in `D:\jarvis-work\scratch\f002b-revB-probe\`).
- Findings: 11. Medium 3 (F1, F2, F3), Low 6 (F4, F5, F7, F8, F9, F11), Low/Info 1 (F6), Info 1 (F10). CONFIRMED by a run: F1-F7 and F11. UNCONFIRMED: F8, F9. F10 is a code-reading note.
- Scratch worktree `D:\jarvis-work\scratch\f002b-revB` removed (`git worktree remove` + prune). The real worktree `D:\jarvis-work\build\wt-f002b` was only read.

## Differences from the scope (RESULT.md section 6)

1. Allowed files: the diff touches exactly the 6 allowed files (`git diff --stat a051f41 d088095`: bootstrap +38, objection_entrypoint +270 new, registry +93/-17, scope_guard +4, test_objection_wiring +417 new, test_protected_state_registry +8/-1). `route_entrypoint.py` and `mission_runner.py` are untouched.
2. `core/bootstrap.py` hunks: the import, `objections_dir` plus `_objection_log`, lazy cached `open_objection_log()`, the preflight `objection_log` key wrapped in try/except, and one `main` print line. All are within the allowed list, plus one small extra helper method `_objection_log_report` (not listed in the scope, but it serves the listed preflight key). It is never called by `__init__`.
3. Scope: "It never creates the store". The store is not created, but the intact-path report creates the `-wal`/`-shm` sidecars (F4), and the docstring overstates this as "never creates ... any of its files".
4. Scope: "Evidence text never appears in output or errors". Met for record mode. `--history` prints evidence by design (the scope's operator read surface).
5. Scope: "`--verify` and `--history` give the operator read surface". As implemented they are not read-only: they construct the log, which creates the store and replays pending (F1). The scope does not say read-only explicitly, but "read surface" implies it.
6. Registry: reclassified as required. 10 runtime entries: the 4 files, WAL+SHM for both DBs, pending and pending.tmp. Both sources added to SOURCE_ARTIFACTS and FORBIDDEN_RELATIVE. `test_protected_state_registry.py` changes are limited to the UNRESOLVED set and the resolver lockstep list, as allowed.
7. All 10 PASS-criteria test names in the scope exist, plus 2 extra tests (`test_preflight_report_broken_cases_do_not_create_files`, `test_entrypoint_invalid_input_exit_2_no_evidence_echo`).
8. Branch name: the scope says `fix/f002-objection-runtime-wiring`; the actual branch is `feat/f002-track2b`. Base: `a051f41` (#87 + #81). I could not check the `git merge-tree` trial against `fix/f144-halt-state-paths-absolute` (it belongs in the PR body) and did not check it here.
9. The scope does not require the entrypoint to construct the full `Runtime()`. That choice creates F2.
10. Linux runs (entrypoint, kill/replay tests) are not covered by this review.
