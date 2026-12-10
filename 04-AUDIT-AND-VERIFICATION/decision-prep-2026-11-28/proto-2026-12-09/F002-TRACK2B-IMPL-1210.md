STATUS: IMPLEMENTED ON A LOCAL BRANCH. NOT REVIEWED, NOT RUN ON LINUX, NOT PUSHED.
Date: 2026-12-10
Author: Claude agent (Opus), no Codex
Authority: owner decision 35 (OWNER-DECISIONS-2026-12-10.md): "Start both now per the FINAL Council scope COUNCIL-f002-f006-scope-1209-r1, on local branches only, each with 2 independent reviews and a Linux run. Pushing needs a fresh owner OK."
Scope: COUNCIL-f002-f006-scope-1209-r1 section 6 (STATUS: FINAL, 2026-12-09), at followups\wave5-2026-12-07\COUNCIL-f002-f006-scope-1209-r1\RESULT.md. The amendment 1210-r1a-amend changes section 5 (Track 2A) only. It does not change 2B.
Decision line for the PR body: "Decided by: Aditya (owner) 2026-12-10 (decision 35). Second-person check: pending (Javed)." The PR body must also cite B10 and the `:132` condition (scope section 0).

# F-002 Track 2B: implementation record

## 1. Branch, base and the #81 trial merge
- Worktree `D:\jarvis-work\build\wt-f002b`, branch `feat/f002-track2b` (local only). The scope names the branch `fix/f002-objection-runtime-wiring`; the caller's brief named `feat/f002-track2b`. Rename when pushing if the owner wants the scope's name.
- Base: `origin/bundle/kernel-safety` @ `10de2ce` (#87, which already has Track 2A: `4ce0adb` + `828cb75`).
- Trial merge: `git merge --no-edit origin/bundle/path-safety` (#81 @ `7bada3f`). **No conflicts.** Merge commit `a051f41`, 12 files, +3046/-79, `core/bootstrap.py` +169 included. Nothing was hand-resolved.
- #81 already contains `1f18c10` (f144). So the scope's "`git merge-tree` against `fix/f144-halt-state-paths-absolute`" is covered. I also ran `git merge-tree --write-tree a051f41 origin/fix/f144-halt-state-paths-absolute`: clean (tree `4c7679ae`). `HEAD` against `origin/bundle/kernel-safety` is clean too (tree `d98984ca`).
- Implementation commit: **`d088095`** "F-002 Track 2B: wire ObjectionLog into the production Runtime (Council scope 1209-r1; owner decision 35)".

## 2. Scope table (section 6) and how each item was done
| Scope item | Done | Where |
|---|---|---|
| Registry: `objection_log_checkpoint` UNRESOLVED -> PROTECTED, `resolve=` under `JARVIS_DATA/objections/` | yes | `security/protected_state_registry.py:206-257` (new `OBJECTIONS_SUBDIR` + `_under_objections` at `:78-86`) |
| Enumerate the 4 files, the `-wal`/`-shm` of both DBs, and the 2A pending file(s) | yes, 10 artifacts | checkpoint, checkpoint.lock, objections.sqlite3 (+`-wal`, `-shm`), objection_state.sqlite3 (+`-wal`, `-shm`), objections.pending, objections.pending.tmp |
| `core/objection.py` and `core/objection_entrypoint.py` added to `SOURCE_ARTIFACTS` | yes | `protected_state_registry.py:153-159` |
| `FORBIDDEN_RELATIVE` gets both sources, nothing else | yes | `security/scope_guard.py:101-104` (one hunk) |
| bootstrap: one import | yes | `core/bootstrap.py:25` `from core.objection_entrypoint import ObjectionLog, objection_store_report` |
| bootstrap: `objections_dir` attribute | yes | `core/bootstrap.py:186-189` (`os.path.join(data, "objections")`, plus `_objection_log = None`) |
| bootstrap: LAZY cached `open_objection_log()`, never called by `__init__`/status/supervision/reconciliation | yes | `core/bootstrap.py:225-249` (also not called by preflight) |
| preflight: non-blocking `objection_log` key `absent` / `intact` / `broken: <reason>`; never creates the store; never a blocker; `main` prints one line | yes | `core/bootstrap.py:328-333` (computed after blockers, exceptions contained), `:348` (report key), `:387` (one `main` line) |
| `core/objection_entrypoint.py`: stdin JSON -> `raise_objection` -> stdout `{sequence, pointer_current, error}`; exit 0 committed; distinct non-zero codes; oversize rejected, never truncated; no evidence in output/errors; `--verify`, `--history <mission_id>` | yes | new file, 270 lines. Exit codes: 0 committed, 2 invalid input, 3 refused, 4 construction failure |
| `tests/test_objection_wiring.py` | yes | new file, 21 tests (all 10 binding names present) |
| `tests/test_protected_state_registry.py`: only hard-coded UNRESOLVED + lockstep lists | yes, 2 hunks | `:69-75` (the 10 objection paths added to the expected resolver set); `:82` (`"objection_log_checkpoint"` removed from the expected UNRESOLVED ids) |
| `core/route_entrypoint.py`, `core/mission_runner.py` FORBIDDEN | untouched | |

### Protected-file hunk list (`git diff a051f41 d088095 -U0`)
- `core/bootstrap.py`: `@@ -24,0 +25` import; `@@ -184,0 +186,4` objections_dir; `@@ -219,0 +225,25` open_objection_log + `_objection_log_report`; `@@ -297,0 +328,6` preflight report computation; `@@ -311,0 +348` report key; `@@ -349,0 +387` main line.
- `security/protected_state_registry.py`: `@@ -16,2 +16,3` module docstring (see 7.2); `@@ -76,0 +78,9` `OBJECTIONS_SUBDIR`/`_under_objections`; `@@ -142,0 +153,7` SOURCE_ARTIFACTS; `@@ -188,0 +206,52` / `@@ -190,11 +259,3` the reclassification; `@@ -286/-288/-290` three `KNOWN_FILENAMES` comments, UNRESOLVED -> PROTECTED (see 7.2).
- `security/scope_guard.py`: `@@ -100,0 +101,4` FORBIDDEN_RELATIVE only.

## 3. Design notes
- **The preflight report is read-only and lock-free.** Preflight runs on every `/route` step (`run_one_step`) and every reconciliation sweep. If it built `ObjectionLog`, it would create the store, take the checkpoint lock (30 s timeout) and fsync. It could also replay a pending record. All of that could delay an action and would break "never creates the store". So `objection_store_report(dir)` lists the directory and returns `absent` when the directory is missing or empty. Otherwise it checks the chain with ObjectionLog's own `_connect(readonly=True)` + `_verified_rows()` on an instance made with `ObjectionLog.__new__`, so no constructor runs. That instance gets only `db_path`, `checkpoint_path` and `pending_path`. A test pins these three to what `ObjectionLog.__init__` derives. Reasons are fixed module strings (only for an exact `ValueError`) or exception class names.
- The helper lives in `core/objection_entrypoint.py`, not in bootstrap, so bootstrap keeps to "one import" and its hunks stay small (#49/#60-#68 overlap). The entrypoint imports `core.bootstrap.Runtime` lazily inside functions, so there is no import cycle.
- **The entrypoint builds `Runtime()` and calls `rt.open_objection_log()`.** This uses one source of truth for the store path, as `route_entrypoint` does. Construction failure (including F-109/F-144 typed refusals) gives exit 4.
- `--verify` and `--history` report `absent` / an empty list without creating the store. On a present store they open the log, which runs ObjectionLog's documented open-time reconcile.
- Input hardening in the entrypoint:
  - the exact key set is required;
  - duplicate JSON keys are refused;
  - stdin is capped at 64 KiB;
  - strict UTF-8;
  - the category must be an exact enum NAME;
  - evidence is checked as a `str`, UTF-8-encodable and <= 4096 bytes before the `Objection` is built;
  - `Objection` validation errors become one fixed message.

## 4. Tests (`tests/test_objection_wiring.py`, 21 tests)
Binding names (all present):
- `test_registry_objection_artifacts_protected_under_data`:
  - the 10 paths that ObjectionLog itself opens are all in `resolve_runtime_protected_paths`;
  - every objection artifact is PROTECTED under `JARVIS_DATA/objections`;
  - none is left UNRESOLVED;
  - `Runtime().objections_dir` matches;
  - the reader paths equal ObjectionLog's;
  - after a real recording, every file on disk is in the enumerated set.
- `test_runtime_forbidden_absolute_blocks_each_objection_path`: each of the 10 paths raises "protected runtime state", not merely "escapes the workspace".
- `test_runtime_construction_does_not_create_store`: `Runtime()`, `preflight()`, `status()`, `main(["status"])` and `main(["preflight"])` create nothing. `open_objection_log()` creates the store and is cached.
- `test_entrypoint_records_and_reports`: real subprocess; exit 0; `{"sequence":1,"pointer_current":true,"error":null}`; one line; sentinel evidence absent from stdout and stderr; a second record gives seq 2; history, verify and current are correct.
- `test_entrypoint_failure_nonzero_no_evidence_echo`:
  - refusal on a tampered store: exit 3;
  - construction failure from a blank `JARVIS_AUDIT_DB`: exit 4, `AuditConfigurationError`;
  - construction failure when the store path is a file: exit 4;
  - invalid input: exit 2;
  - usage error: exit 2;
  - no evidence echoed in any of these.
- `test_entrypoint_rejects_oversize_evidence`: 4097 ASCII bytes and 4097 multibyte bytes both give exit 2, and no store is created. Exactly 4096 bytes is stored whole.
- `test_entrypoint_history_and_verify`:
  - absent: verify and history report it and do not create the store;
  - intact: rows=2;
  - history filters by mission and shows the evidence;
  - an invalid mission id gives exit 2;
  - after checkpoint truncation, verify reports `{"state":"broken","reason":"checkpoint truncation detected"}` with exit 3, and history gives exit 3.
- `test_route_step_outcome_unaffected_by_broken_store`: two Runtimes with nominal gates, one with an absent store and one with a corrupted store. `run_one_step` gives an identical outcome (dispatched, index, step_id, status, reason, risk_tier, result, error, next_index). `go` is True and there are no blockers in both.
- `test_preflight_objection_report_non_blocking`:
  - absent, empty directory, intact and broken all give `go` True and empty blockers, with identical `checks`;
  - an exception in the report is contained as `broken: RuntimeError`;
  - `main` prints exactly one `objection_log:` line.
- `test_scope_guard_blocks_objection_sources`: both sources are in FORBIDDEN_RELATIVE and SOURCE_ARTIFACTS, and blocked as "governance file" in relative and absolute form.

Extra tests:
- `test_entrypoint_invalid_input_exit_2_no_evidence_echo`: 10 parametrized cases.
- `test_preflight_report_broken_cases_do_not_create_files`: a missing DB gives "broken: objection database missing" and no file is created; a corrupt DB gives "broken: DatabaseError"; a store path that is a file gives "broken: cannot list store".

Lockstep and drift tests are green: `test_source_artifacts_match_forbidden_relative_exactly`, `test_resolve_runtime_protected_paths_covers_every_protected_artifact`, `test_no_undeclared_persistent_state_literals_in_repo`. `tests/test_fable_periph_scope_guard.py` gains 8 parametrized cases automatically: 2 new FORBIDDEN entries x 2 tests x absent/present.

## 5. Mutations
- Scratch copy: `D:\jarvis-work\scratch\f002b-mut\01-CORE-ENGINE`.
- Driver: `C:\Users\DELL\AppData\Local\Temp\claude\s\396285455286\scratchpad\mutate_f002b.py`. Each anchor is checked to occur exactly once, and the file is restored after each run.
- Run set: `tests/test_objection_wiring.py` + `tests/test_protected_state_registry.py`, `-x`.
- Log: `D:\jarvis-work\scratch\f002b-mut\mutations.txt`.

| Mutation | Result | First killing test |
|---|---|---|
| B1 drop objection paths from the resolver | KILLED | test_registry_objection_artifacts_protected_under_data |
| B2 construct eagerly in `__init__` | KILLED | test_runtime_construction_does_not_create_store |
| B3 broken is a preflight blocker | KILLED | test_preflight_objection_report_non_blocking |
| B4 truncate evidence | KILLED | test_entrypoint_rejects_oversize_evidence |
| B5a exit 0 on refusal | KILLED | test_entrypoint_failure_nonzero_no_evidence_echo |
| B5b exit 0 on construction failure | KILLED | test_entrypoint_failure_nonzero_no_evidence_echo |
| B5c exit 0 on invalid input | KILLED | test_entrypoint_invalid_input_exit_2_no_evidence_echo[not_json] |
| B6 remove `core/objection.py` from FORBIDDEN_RELATIVE | KILLED | test_scope_guard_blocks_objection_sources |
| X1 preflight report opens the log (creates the store) | KILLED | test_runtime_construction_does_not_create_store |
| X2 evidence echoed in an input error | KILLED | test_entrypoint_invalid_input_exit_2_no_evidence_echo[bad_mission_id] |
| X3 a missing DB reported as absent | KILLED | test_preflight_report_broken_cases_do_not_create_files |

All 11 were KILLED (6 scope mutations, with B5 run as 3 variants, plus 3 extra).

## 6. Exact counts (Windows, from `01-CORE-ENGINE`, `python -m pytest -q --ignore=tests/platform`)
- Baseline at merge base `a051f41` (a `git archive` snapshot, basetemp `D:\jarvis-work\scratch\f002b\base`): **2 failed, 2410 passed, 24 skipped, 21 deselected, 26 xfailed** (411 s). The failures are the F-122 pair `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`.
- After `d088095`'s changes (basetemp `D:\jarvis-work\scratch\f002b\full`): **2 failed, 2439 passed, 24 skipped, 21 deselected, 26 xfailed** (683 s). The same 2 F-122 AUX failures and nothing else.
- Delta: +29 passes = 21 new tests + 8 automatic parametrized FORBIDDEN cases. Confirmed by diffing `--collect-only` lists (2462 -> 2491).
- Focused re-run after the final edit: wiring + registry + test_objection (unedited) + test_objection_durability + test_bootstrap + test_fable_periph_scope_guard = 424 passed, 3 skipped, 4 xfailed.
- `python -m tools.interpreter_trace .`: before and after both show CRITICAL 0, HIGH 10, total 15 (identical). No new findings.
- Invisible-Unicode scan of the 6 changed files: the test file had one literal U+00E9, now replaced with the `\u00e9` escape. The new files are pure ASCII. `scope_guard.py` has 3 pre-existing U+2014 characters in `enforcement_report()` (not in my hunk; that is F-006's region), and I left them alone.
- Logs: `D:\jarvis-work\scratch\f002b\baseline.txt`, `full.txt`, `trace_base.txt`, `trace_new.txt`, `co_base.txt`, `co_new.txt`.

## 7. Overlap with F-006 (`feat/f006`, `D:\jarvis-work\build\wt-f006`, read only, uncommitted at the time)
- F-006 changes `core/safety.py`, `security/path_containment.py`, `security/scope_guard.py` (hunks `@@ -49` import and `@@ -293` `enforcement_report()`) and `tests/test_halt_parent.py`.
- 2B changes `scope_guard.py` at `@@ -100` (the `FORBIDDEN_RELATIVE` tuple) only. **No shared function and no shared hunk**, as scope section 3 predicted. Expect a textual auto-merge.
- One semantic interaction: F-006's ancestor walk in `ScopeGuard.enforcement_report()` will also run over the 10 new objection paths in `forbidden_absolute`. This can only add ADVISORY outcomes (fail-closed). A missing store directory walks up to `JARVIS_DATA`, which the daemon must be able to write (`data_writable` check). So once both land, a host with a missing `objections/` directory may get a "parent can be replaced" entry from F-006's missing-parent walk. That is accurate, and it is part of the F-093 layout problem, not a regression. Whichever merges second should re-run both suites.
- F-006 is based on `10de2ce` without #81. 2B includes #81.

## 8. Open questions / disclosures for the reviewers and the owner
1. **Protected-store writability.** Once the store exists and is writable by the daemon user, `ScopeGuard.enforcement_report()` lists those files as writable, which makes the scope guard ADVISORY and adds a preflight blocker. This is the same situation as the existing safety, audit and autonomy DBs in `forbidden_absolute`. The dedicated writer identity and OS protection of `JARVIS_DATA/objections/` are B4/F-093 host work, as the scope says. An absent store adds nothing to the report. Preflight itself never creates the store.
2. **Text outside the strictly listed registry region:**
   - the module docstring example (`:16-18`) and three `KNOWN_FILENAMES` comments were changed from "UNRESOLVED (F-002)" to "PROTECTED", because they would otherwise be false;
   - the `decision_ledger` rationale still says "Same rationale as objection_log_checkpoint". It is now stale, and I left it to stay in scope. Fix it in a doc follow-up or allow it here.
3. **`-journal` sidecars.** Both objection DBs run in WAL mode, so SQLite rollback `-journal` files are not enumerated (the scope did not list them). Add them if reviewers want them.
4. **The preflight report reads ObjectionLog private methods** (`_connect`, `_verified_rows`) on a constructor-less instance, because `core/objection.py` is not an allowed 2B file. The paths are pinned by a test. A later change to objection.py could add a public read-only verifier.
5. **A recording in progress may read as `broken:` in preflight**, because the read is lock-free (for example, a checkpoint written but not yet committed, or a pending record awaiting replay). This is report-only and never blocks.
6. **`--history` prints stored evidence** (the operator read surface). The "never in output" rule is applied to record mode and to all errors. Confirm that this reading is right.
7. **The entrypoint builds the full `Runtime()`** (safety, autonomy and audit DBs) before recording. A future dedicated objection-writer identity without write access to those DBs would get exit 4. That is a B4/F-093 design point.
8. The scope requires `open_objection_log()` never to be called by preflight. It is not: preflight uses the lock-free reader.
9. **#49 port rule (scope section 8):** whichever of #49 and 2B lands second must carry the registry and `FORBIDDEN_RELATIVE` entries.

## 9. Still owed (not done here)
- Two independent fresh Claude reviews, given 1209-r1 (and the r1a amendment) verbatim. Each re-runs at least 4 mutations and checks the hunk list above.
- The Linux run: the entrypoint tests and the 2A kill/replay tests on WSL2, CI or a disposable VM clone (never `jarvis-gateb2`), as non-root.
- A fresh owner OK before any push. F-002 stays OPEN. The register line should read "wired in code; host activation pending B4/F-093".
