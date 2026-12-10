# REVIEW-F002-2B-1210-A: independent adversarial review A, F-002 Track 2B

Reviewer: fresh Claude agent (Opus), read-only on the real worktree; no Codex. Date: 2026-12-10.
Subject: `git diff a051f41 d088095` on `feat/f002-track2b` (worktree D:\jarvis-work\build\wt-f002b).
Scope applied: COUNCIL-f002-f006-scope-1209-r1 section 6 (Track 2B) and section 7; owner Decision 35.
The amendment COUNCIL-f002-f006-scope-1210-r1a-amend changes only section 5 (Track 2A, `core/objection.py` `_append_with_repair` and 2A tests). It does not apply to 2B. The 2B diff does not touch `core/objection.py`.
I did not read F002-TRACK2B-IMPL-1210.md or any other 2B review.
Scratch: detached worktree D:\jarvis-work\scratch\f002b-revA at d088095. It was removed at the end.

## Verdict: PASS-WITH-NITS

No scope requirement is broken, and every named mutation I ran was killed. F1 and F2 are docstring overclaims in a protected module, confirmed by running them. I recommend fixing their wording, and optionally F2's timeout, before the PR leaves draft. Neither is a safety regression.

## Scope check (hunk list)
`git diff --stat`: 6 files, +813/-17. `core/route_entrypoint.py` and `core/mission_runner.py` are untouched.
- `security/protected_state_registry.py` (PROTECTED):
  - module docstring;
  - `OBJECTIONS_SUBDIR` + `_under_objections`;
  - 2 `SOURCE_ARTIFACTS` entries;
  - UNRESOLVED `objection_log_checkpoint` replaced by 10 PROTECTED entries;
  - 3 `KNOWN_FILENAMES` comments.
  - All within the allowed change.
- `security/scope_guard.py` (PROTECTED): only 2 `FORBIDDEN_RELATIVE` entries. OK.
- `core/bootstrap.py` (PROTECTED):
  - one import;
  - `objections_dir` and the `_objection_log` cache attribute;
  - lazy cached `open_objection_log()`;
  - a helper `_objection_log_report()`;
  - a contained try/except in `preflight()` that never touches `blockers`;
  - the new report key;
  - one `main` print line (preflight branch only; `status` is unchanged).
  - The helper is a second method, but it serves the allowed preflight report. Within the spirit of the scope (nit F8).
- `core/objection_entrypoint.py` (new), `tests/test_objection_wiring.py` (new).
- `tests/test_protected_state_registry.py`: only the expected-set extension in `test_resolve_runtime_protected_paths_covers_every_protected_artifact` and the removal of `objection_log_checkpoint` from `test_unresolved_artifacts_are_explicit_not_silently_dropped`. Both are allowed.

## Registry completeness
- `ObjectionLog.__init__` (objection.py:179-184) opens 6 names. Both DBs use WAL (objection.py:189; campaign_state.py:124), which adds 4 sidecars. All 10 are enumerated under `JARVIS_DATA/objections` and resolved into `forbidden_absolute`.
- The test pins: registry ⊇ ObjectionLog's own path attributes, the Runtime binding, and that the on-disk files after a real recording are all enumerated. Both sources are in `SOURCE_ARTIFACTS` and `FORBIDDEN_RELATIVE`, in lockstep.
- Coverage limit: see F7.

## Laziness trace
- `open_objection_log` callers (git grep): only `core/objection_entrypoint.py` (`record`, `verify`, `history`).
- No caller in `__init__`, `status`, `preflight`, `f108_supervision`, `reconciliation_sweep`, `continuous_cycle` or `route_entrypoint`.
- Mutation B2 (eager construction) is killed.

## Preflight report (`objection_store_report`)
- Absent vs broken vs intact:
  - missing or empty directory -> `absent`;
  - directory present but DB missing -> `broken`;
  - path is a file -> `broken: cannot list store`;
  - garbage DB -> `broken: DatabaseError`;
  - pending awaiting replay -> `broken: pending objection awaiting replay` (probe P4; same verdict as `verify_chain`);
  - any exception -> `broken: <class>`;
  - the outer try in `preflight` contains even a raising helper.
- It never takes the checkpoint lock, never constructs `ObjectionLog`, and never replays.
- It CAN create sidecar files (F1) and CAN be delayed by a foreign lock holder (F2).
- The design choice of running the private chain check on an instance that skips `__init__`:
  - `_verify_all` -> `_read_checkpoints` / `_read_pending` / `_classify_pending` / `_checkpoint_orphans` / `_fields` reads only `db_path`, `checkpoint_path` and `pending_path`, plus static methods. It uses no state from `__init__`.
  - If a future `objection.py` adds an attribute to that path, the reader raises AttributeError -> `broken: AttributeError`. That is fail-closed, not a false `intact`.
  - A false `intact` would need a reader file name that diverges from `ObjectionLog`'s. For example, a wrong pending name would hide a pending record staged before its checkpoint. The test pins all three names, and my mutation M7 (wrong pending name) is KILLED.
  - Residual fragility: `objection.py` is now a protected file, and any later change to its verification path must keep the reader in step. The pin test covers the names, not the logic. That is acceptable, because the logic is shared rather than copied.
  - The report does not check the pointer DB (`objection_state.sqlite3`), and neither does `verify_chain`. The semantics are the same.

## Entrypoint
- **Stdin request:**
  - JSON object with exactly the 4 keys;
  - duplicate keys refused;
  - `category` must be an exact enum NAME (case-sensitive, no padding);
  - `evidence` must be a `str`;
  - raw request capped at 64 KiB before parsing (the worst-case escaped 4096-byte evidence is about 24.6 KiB);
  - `raised_at` is not caller-controlled.
- **Evidence limit:** counted as UTF-8 BYTES, not characters. A lone surrogate (`\ud800`) raises UnicodeEncodeError, which is rejected as invalid input. `Objection.__post_init__` re-checks the limit. Oversize evidence is rejected (exit 2), never truncated (B4 killed). The exact 4096-byte value is stored whole.
- **Injection:** fields are hashed through `json.dumps(sort_keys=True)`. NUL, CR/LF and U+2028 round-trip, and the chain stays intact (probe P2, CONFIRMED). The caller cannot inject anything into the hash structure.
- **Exit codes:** 0 committed (a stale pointer still returns 0, with `pointer_current: false` and an error class name); 2 invalid input or usage; 3 refused; 4 construction failure. B5 killed.
- **Evidence echo:**
  - Record-mode errors are fixed strings or class names (M12 killed).
  - `--verify` prints `str(exc)` from `verify_chain`. Those come from checkpoint, DB-structure or OS errors, never from row evidence.
  - `--history` prints stored evidence. The scope names `--history` as "the operator read surface", so printing evidence there is the intended operator surface, not a leak. Anyone who can run the entrypoint with the env can already read the DB.
- **Concurrency:** writers serialize on the checkpoint kernel lock (30 s timeout -> TimeoutError -> exit 3). Each process builds its own `Runtime`.
- **Halt:** see F5.

## Findings
1. **F1 LOW, CONFIRMED (probe P1).** `core/objection_entrypoint.py:76-79` (docstring) and :102.
   - Claim: `objection_store_report` "never creates the store or any of its files".
   - Run: on an intact, closed store, one call to `objection_store_report` (so every preflight: route step, supervision, reconciliation) created `objections.sqlite3-wal` and `objections.sqlite3-shm` and left them behind. Before: 4 files. After: 6.
   - Why: a read-only SQLite connection to a WAL DB creates the sidecars when it can.
   - The store DIRECTORY is never created, so the scope's literal "never creates the store" holds. The files are enumerated and protected.
   - `test_preflight_report_broken_cases_do_not_create_files` only covers a garbage DB, so the case is untested.
   - Host note for B4: if the daemon can write the store directory, its preflight leaves daemon-owned sidecars next to the dedicated writer's DB.
   - Fix: correct the docstring and add an intact-store test (asserting the honest behaviour), or open the DB without creating sidecars.
2. **F2 LOW, CONFIRMED (probe P3).** `core/objection_entrypoint.py:102` reuses `ObjectionLog._connect(readonly=True)`, which sets `timeout=30` (objection.py:202-203).
   - Run: another process held `locking_mode=EXCLUSIVE` + `BEGIN EXCLUSIVE` on `objections.sqlite3`. The report took 34.2 s and then returned `broken: OperationalError`.
   - Impact: every `Runtime.preflight()` caller is delayed by that much, and `route_entrypoint.run_one_step` calls preflight on each step.
   - A cooperating ObjectionLog writer (WAL) does not cause this, so the docstring's "never delayed by an objection writer" holds only for cooperating writers.
   - The Council's "non-blocking" most naturally means "not a blocker", which holds, so this is not a scope breach.
   - Recommended: the reader opens its own `sqlite3.connect(uri, uri=True, timeout=0..1)` and reports `broken: busy`.
3. **F3 NIT, CONFIRMED.** `core/objection_entrypoint.py:10-11` says `route_entrypoint.py` and `mission_runner.py` "do not import it".
   - Run: `import core.route_entrypoint` puts `core.objection_entrypoint` and `core.objection` in `sys.modules` (True True), through `core.bootstrap`. `mission_runner` alone: False.
   - Direct imports are absent, as claimed, but the dispatch process now loads both modules.
   - Coupling: an import-time error in either protected module now stops `/route`, supervision and reconciliation.
   - Reword ("not imported directly; loaded transitively via core.bootstrap"), or make the bootstrap import lazy.
4. **F4 NIT, CONFIRMED (M10 survived).** The entity-type and strip check in `history()` (objection_entrypoint.py:227-228) is not pinned by any test.
   - Harmless: the history filter is read-only equality.
   - Optional: add `--history cor_existing_1` -> exit 2.
5. **F5 INFO.** The entrypoint never consults the KillSwitch, so recording works while halted.
   - The scope does not require a halt refusal.
   - Recording is not an action, and a dissent log that still records during a halt is arguably the right behaviour.
   - State this explicitly in the PR body so it is a recorded choice, not an omission.
6. **F6 INFO.** Deleting or emptying the whole `objections/` directory reads as `absent` (never used), not `broken`.
   - This is inherent without an external witness.
   - Disclose it with the B4 / F-093 / F-107 host-protection note.
7. **F7 NIT.** Protection is an exact-file enumeration (ScopeGuard `forbidden_absolute` is an exact-match set).
   - Not protected: the `objections/` directory itself and transient names such as `*-journal` (which may appear while the DB is first created, before WAL is set).
   - Mitigated: `JARVIS_DATA` lies outside the workspace, so the ScopeGuard escape check already denies these writes. This is the same pattern as the existing entries.
8. **F8 NIT (process).**
   - The branch is named `feat/f002-track2b`; the scope says `fix/f002-objection-runtime-wiring`.
   - bootstrap adds the extra helper `_objection_log_report` (see the scope check).
   - Still owed in the PR body: the `git merge-tree` trial against `fix/f144-halt-state-paths-absolute`, the Linux run of the entrypoint and kill/replay tests, and the decision record.

## Mutation table (run set: tests/test_objection_wiring.py + tests/test_protected_state_registry.py, `-x`)
| ID | Mutation | Result | Killing test |
|---|---|---|---|
| B1 | resolver skips `objection*` artifacts | KILLED | test_registry_objection_artifacts_protected_under_data |
| B2 | `open_objection_log()` in `__init__` | KILLED | test_runtime_construction_does_not_create_store |
| B3 | `broken` becomes a preflight blocker | KILLED | test_preflight_objection_report_non_blocking |
| B4 | truncate oversize evidence | KILLED | test_entrypoint_rejects_oversize_evidence |
| B5 | exit 0 on refusal | KILLED | test_entrypoint_failure_nonzero_no_evidence_echo |
| B6 | drop `core/objection.py` from FORBIDDEN_RELATIVE | KILLED | test_scope_guard_blocks_objection_sources |
| M7 | reader pending filename diverges | KILLED | test_registry_objection_artifacts_protected_under_data |
| M8 | report skips the chain check | KILLED | test_preflight_objection_report_non_blocking |
| M9 | DB-missing reported `absent` | KILLED | test_preflight_report_broken_cases_do_not_create_files |
| M10 | history drops the entity check | SURVIVED | none (F4) |
| M11 | report constructs ObjectionLog (lock + create) | KILLED | test_preflight_report_broken_cases_do_not_create_files |
| M12 | evidence echoed in an invalid-input error | KILLED | test_entrypoint_invalid_input_exit_2_no_evidence_echo[bad_mission_id] |

After each mutation the file was restored from saved bytes, and `git status` was clean (only the untracked `_rev/`).

## Counts (Windows, Python 3.12, scratch worktree at d088095)
- Targeted: test_objection_wiring + test_protected_state_registry + test_objection + test_objection_durability = **91 passed**.
- Full `python -m pytest -q --ignore=tests/platform`: **2 failed, 2439 passed, 24 skipped, 21 deselected, 26 xfailed** (627.9 s).
  - The 2 failures are exactly the F-122 `[AUX:]` / `[sub/AUX:]` strict-XPASS pair.
- `python -m tools.interpreter_trace .`: output identical at a051f41 and d088095 (5 CRITICAL / 11 HIGH lines both). No new findings.
- Probes P1-P4 were scripts under the scratch worktree; P3 measured 34.2 s.
- Not run here: Linux. Section 6 requires the entrypoint and kill/replay tests on Linux; that is still owed.
