STATUS: FINAL
Ruled by: Council (delegated by Aditya)
Date: 2026-12-09

# COUNCIL-f002-f006-scope-1209-r1: implementation scope for F-002 and F-006 (P0 batch)

Fresh, read-only Claude agent (G-3 EDIT 12-04); no Codex. Aditya may overrule. Second-person check: pending (Javed).
This ruling decides SCOPE only. The decision to fix is Aditya's (approved plan 2026-12-09, Stage 2 item 5).
Paths are relative to `01-CORE-ENGINE/`; master = `aec1c87`.

## 0. Prior rulings reused and how the owner direction changes them
- F-002: RULING-COUNCIL-batchG-pr19-p0-high-r1 (FINAL) and owner decision B10 (`JARVIS-OPEN-DECISIONS-2026-11-27.md:180`) allowed evidence and planning only, "no wiring or activation". The 12-09 direction to FIX F-002 supersedes the "no wiring" part. It does NOT lift the standing owner condition at `:132`: F-015 sub-claim 2 must be fixed before ObjectionLog is wired. Both PR Decision sections must cite both decisions.
- F-006: the same batchG ruling (FINAL) holds that the overarching claim closes only on real Linux target-host evidence (B4/B5, `:37,138`). This ruling scopes the remaining CODE overclaims only. F-006 stays OPEN after them.
- The B10 integration plan draft (`wave1-2026-11-28/B10-F111-EVIDENCE-AND-INTEGRATION-PLAN-DRAFT.md` sections 2-3) is used as input, not as a decision.

## 1. F-002: current state on master
- `ObjectionLog` (`core/objection.py:170`) has no production constructor. `git grep` finds no import of `core.objection` in `core/`, `security/`, `infrastructure/` or `capabilities/`. `Runtime.__init__` (`core/bootstrap.py:40-84`) does not build it.
- The registry keeps its files UNRESOLVED (`security/protected_state_registry.py:189-199,285-288`).
- `core/objection.py` is not in `FORBIDDEN_RELATIVE` (`security/scope_guard.py:66-100`). This is the objection part of F-038.
- The prerequisites are still open:
  - F-015 sub-claim 2: a crash after the checkpoint fsync (`objection.py:250-257,305`) but before `COMMIT` (`:319`) loses the payload for good. The next append skips that sequence (`:268-272,300`).
  - F-111: two consecutive such failures leave 2 orphans. `_checkpoint_orphans` then refuses every later write (`:270-271`).
  - PR #6 (merged, `51c8f22`) fixed sub-claims 1 and 3 only.
- Open PRs:
  - No PR fixes F-002.
  - #72/#77 add `jarvis_platform/mission/objection_hook.py` (UNVERIFIED BUILD). It is not the H0 Runtime, and it TRUNCATES evidence, which breaks the "rejected, never truncated" contract (`objection.py:96-97`). It must not be relied on or extended here; flag it for the P2 verify stage.
  - #49 (draft) and #60/#65/#68 touch `bootstrap.py`, `scope_guard.py` and the registry (overlap only).

## 2. F-006: current state on master
The three 2026-09-10 sub-fixes are present. Remaining code paths that can still report ENFORCED wrongly:
- (a) `core/safety.py:202-213`: a missing or relative halt parent reads ENFORCED. This is F-146, fixed on the local branch `fix/halt-parent-fail-closed` @ `ccb1f40`. Review A PASS; review B PASS-WITH-NITS. Linux run pending. Not pushed, no PR.
- (b) No ancestor-chain check anywhere.
  - `KillSwitch` checks only the halt dir. A writable grandparent can rename `/etc/jarvis` away and put an attacker-owned directory in its place.
  - `ScopeGuard.enforcement_report()` checks the file and its immediate parent only (`security/scope_guard.py:285-297`). The runbook admits this (`HARDWARE_RUNBOOK.md:446-450`) and asks for "a separate protected-code proposal". This ruling is that scope.
- (c) `security/scope_guard.py:296` `os.path.isdir(parent)` swallows `PermissionError` and returns False. An unexaminable parent is then silently not counted. This is the same exists()-swallow class F-006 fixed elsewhere.
- (d) `KillSwitch` verdict "ENFORCED" is unqualified even when the safety-DB halt source is writable by this process (`safety.py:213-221`). Council already gave this qualification on 2026-09-10 (`FINDINGS.md:93`).
- Not an overclaim and out of scope: preflight cannot reach GO under the prescribed layout (F-093, `HARDWARE_RUNBOOK.md:452-459`). The fixes below only add ADVISORY outcomes.

## 3. ONE worker task or split: SPLIT, into three PRs in two tracks
- Track 1 = F-006 (one worker).
- Track 2 = F-002, in two stacked PRs: 2A durability, then 2B wiring.
- Reasons for the split:
  - The domains are different.
  - 2B has a hard prerequisite, 2A (the owner condition).
  - Combining them would put four protected files and a storage-format change in one review.
- File overlap between the tracks is only `security/scope_guard.py`, in different hunks: Track 1 changes the `enforcement_report()` body; 2B changes the `FORBIDDEN_RELATIVE` tuple.
- Track 1 and 2A share no file, so they may run in parallel (at most 2 agents).
- 2B starts after 2A is reviewed. Whichever of 2B and Track 1 merges second rebases.

## 4. Track 1: F-006 residual overclaims
**Base:** stack on `fix/halt-parent-fail-closed` @ `ccb1f40`. There is textual overlap: both rewrite `KillSwitch.enforcement_report()`. Push the F-146 branch first, per the push rule, once its Linux run is green. If F-146 changes, rebase. Branch: `fix/f006-ancestor-enforcement`.

**Allowed files:**
| File | Protected? | Allowed change |
|---|---|---|
| `security/path_containment.py` | YES (FORBIDDEN_RELATIVE) | ADD one function `ancestor_write_exposure(path) -> list[str]` (shared primitive, avoids a new registered module). No existing function changes. |
| `core/safety.py` | YES | `enforcement_report()` only, plus one import. Nothing in `status()`, `trip()`, `__init__`. |
| `security/scope_guard.py` | YES | `enforcement_report()` only, plus one import. `FORBIDDEN_RELATIVE` untouched. |
| `tests/test_enforcement_ancestors.py` | new | All new tests. |
| `tests/test_halt_parent.py`, `tests/test_fable_periph_scope_guard.py`, `tests/test_h0.py` | no | Fixture-only: extend an `os.access`/`os.stat` patch to cover ancestors where a positive-control test breaks (known: `test_report_enforced_only_for_existing_unwritable_dir`). Never weaken an assertion. List every edit in the PR body. Avoid `test_h0.py` if possible (#49/#50/#57 conflict). |

Protected edits are justified by the owner FIX decision (2026-12-09). They are additive: they only add ADVISORY outcomes. PR body Decision: "Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed)."

**Forbidden:** `core/bootstrap.py`, the registry, `FORBIDDEN_RELATIVE`, the runbook, `FINDINGS.md`, any #49/#50 file.

**Required behaviour:**
- T1. `ancestor_write_exposure(p)`:
  - Walk from `dirname(realpath(p))`'s parent up to the filesystem or drive root. Start from the first existing ancestor if intermediate directories are missing.
  - An ancestor is exposed when `os.access(a, W_OK)` is True. Exception: on POSIX, when `S_ISVTX` is set on `a` and `lstat(child).st_uid != os.geteuid()` and `a` is not owned by euid.
  - Any stat or lstat error on an ancestor or child counts as exposed ("cannot verify").
  - The walk must terminate on `/`, `C:\`, UNC paths and `\\?\` paths.
- T2. ScopeGuard:
  - Replace `os.path.isdir(parent)` with `os.stat` + `S_ISDIR`. A stat error other than FileNotFoundError is listed as "cannot verify" and makes the result not enforced.
  - A missing parent walks up to its first existing ancestor.
  - Each exposed ancestor is listed as `"<dir>/ (ancestor writable - parent can be replaced)"`.
  - Existing keys and messages are kept.
- T3. KillSwitch:
  - `os_enforced` additionally requires an empty `ancestor_write_exposure(halt_file)`.
  - Add the keys `halt_ancestors_writable: list` and `safety_db_source_enforced: bool`. The bool is True only if the DB exists, is not writable, and its parent and ancestors are not exposed.
  - When `os_enforced` is True but the DB source is not enforced, the verdict reads "ENFORCED (halt file only): ... the safety-DB halt source is writable by this process and is advisory."
  - `os_enforced` keeps its halt-channel meaning (the daemon must write the DB to trip).
- T4. Fail-closed only. No input reported not-enforced at `ccb1f40` may become enforced.

**PASS criteria.** Tests in `tests/test_enforcement_ancestors.py` (names binding): `test_sg_parent_stat_permission_error_not_enforced`, `test_sg_writable_grandparent_not_enforced`, `test_sg_missing_parent_writable_ancestor_not_enforced`, `test_sg_sticky_ancestor_foreign_child_ok` (monkeypatched mode and uid), `test_sg_sticky_ancestor_own_child_exposed`, `test_ancestor_stat_error_not_enforced`, `test_ks_writable_halt_grandparent_not_enforced`, `test_ks_db_source_disclosed_when_db_writable`, `test_positive_control_all_unwritable_enforced` (both guards), `test_walk_terminates_at_roots` (POSIX root, drive root, UNC, `\\?\`), `test_real_chmod_grandparent_linux` and `test_real_sticky_tmp_linux` (skip only if not POSIX or euid 0; both MUST run on Linux).

Mutations (each killed by a named test; record each result in the PR body): C1 restore `os.path.isdir`; C2 immediate parent only; C3 skip the missing-ancestor walk; C4 sticky always safe; C5 ignore sticky (the false-positive control must fail); C6 KillSwitch ignores ancestors; C7 drop the DB disclosure; C8 ancestor stat error treated as safe.

Suite: the full hermetic suite on Windows and on Linux.
- Allowed failures: the base master failure list only.
- Windows known: the F-122 `[AUX:]` pair, `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error`.
- Linux known: the F-122 POSIX XPASS (#38) and, on pytest 9.2 only, F-138 (#45).
- `python -m tools.interpreter_trace .`: no new CRITICAL/HIGH.

**Linux:** WSL2, the CI workflow, or a disposable VM clone. Never `jarvis-gateb2`. Run as non-root. The real chmod and sticky tests must RUN there. Target-host proof (B4) is NOT part of this PR.

**Out of scope:** F-093 layout remedy; effective-uid `os.access`; runbook text (follow-up doc PR); closing F-006 (stays OPEN until B4 evidence).

## 5. Track 2A: F-015 sub-claim 2 + F-111 durability (prerequisite for wiring)
**Base:** master `aec1c87`. There is no overlap with any open PR (none touches `objection.py` or `test_objection.py`). Branch: `fix/f015-objection-pending-replay`.

**Allowed files:**
| File | Protected? | Allowed change |
|---|---|---|
| `core/objection.py` | no (protection comes in 2B) | `_append`, the open/replay path, and new private helpers. Public API, categories, `MAX_EVIDENCE_BYTES` and the hash formats stay unchanged. |
| `security/protected_state_registry.py` | YES | Declare the new pending filename(s) in the objection filename list (`:285-288`) and the UNRESOLVED rationale only. |
| `tests/test_objection_durability.py` | new | All new tests. `tests/test_objection.py` must pass UNEDITED. |

**Required behaviour.** Design = B10 draft option 1, "durable pending payload with idempotent replay":
- D1. Under the append and checkpoint locks, and BEFORE the checkpoint append, durably stage `{seq, previous, row_hash, canonical fields}`: temp file, fsync, `os.replace`, then a directory fsync on POSIX.
- D2. Open and every append first reconcile any pending record:
  - If it matches the witness tip and the row is absent, commit that same seq.
  - If the row is present, clear pending without a duplicate.
  - If there is no witness entry yet, publish it, then commit.
  - Then repair a stale pointer through the CAS.
  - Clear pending only after `COMMIT`.
- D3. A mismatched, malformed or conflicting pending record is an integrity refusal: `verify_chain` reports not intact, nothing is written, and the pending file is never auto-deleted.
- D4. Two or more consecutive crashes never wedge the log, and every accepted payload appears exactly once.
- D5. Legacy hash-only orphans keep today's semantics: one is reported then skipped; two or more is still "rollback". Rollback, truncation and replacement detection are unchanged.
- D6. Recording stays a diagnostic; no new exception escapes `raise_objection`.

**PASS criteria.** Tests (kills use a real subprocess, as in the B10 draft harness, on BOTH OSes): `test_kill_after_pending_before_checkpoint_recovers_once`, `test_kill_after_checkpoint_before_commit_recovers_same_seq`, `test_kill_after_commit_before_pointer_repairs_pointer`, `test_two_consecutive_kills_do_not_wedge` (F-111), `test_kill_during_replay_is_idempotent`, `test_pending_mismatch_refuses_integrity`, `test_legacy_single_orphan_still_skipped`, `test_legacy_double_orphan_still_rollback`, `test_pending_durable_before_checkpoint_order` (spy on fsync, replace and checkpoint-write order), `test_truncation_and_replacement_detection_preserved`.

Mutations: A1 skip replay on open; A2 replay without the row-present check (duplicate); A3 stage pending after the checkpoint; A4 clear pending before `COMMIT`; A5 accept a mismatched pending record; A6 relax `len(pending) > 1`.

Suite and trace as in section 4. The registry drift scanner (`discover_undeclared_persistent_state_literals`) must be clean.

**Linux:** the real SIGKILL tests and the `fcntl` lock path must RUN on Linux (same hosts as section 4).

**Out of scope:** wiring, payload-bearing witness (option 2), confidentiality of the pending file, F-107.

## 6. Track 2B: wire ObjectionLog into the production Runtime (F-002)
**Base:** stack on 2A (hard dependency). It overlaps `bootstrap.py` with #60 -> #65 -> #68. Do not stack on #68. Instead:
- confine the `bootstrap.py` hunks to the places listed below;
- put a `git merge-tree` trial merge against `fix/f144-halt-state-paths-absolute` in the PR body;
- rebase after #68 merges.

Branch: `fix/f002-objection-runtime-wiring`.

**Allowed files:**
| File | Protected? | Allowed change |
|---|---|---|
| `security/protected_state_registry.py` | YES | Reclassify `objection_log_checkpoint` UNRESOLVED -> PROTECTED with `resolve=` under `JARVIS_DATA/objections/`. Enumerate the 4 files, the SQLite `-wal`/`-shm` sidecars of both DBs, and the 2A pending file(s). Add `core/objection.py` and `core/objection_entrypoint.py` to `SOURCE_ARTIFACTS`. |
| `security/scope_guard.py` | YES | Add those two sources to `FORBIDDEN_RELATIVE` only. |
| `core/bootstrap.py` | YES | One import, the `objections_dir` attribute, and a LAZY `open_objection_log()` method (cached; never called by `__init__`, status, supervision or reconciliation). Preflight adds a non-blocking `objection_log` report key: `absent` / `intact` / `broken: <reason>`. It never creates the store, never adds a blocker, and `main` prints one line for it. |
| `core/objection_entrypoint.py` | new (protected by this PR) | A process independent of dispatch. Stdin JSON `{mission_id, correlation_id, category (enum NAME), evidence}` -> `raise_objection` -> stdout JSON `{sequence, pointer_current, error}`. Exit 0 when committed; distinct non-zero codes for invalid input, refusal and construction failure. Oversize evidence is rejected, never truncated. Evidence text never appears in output or errors. `--verify` and `--history <mission_id>` give the operator read surface. |
| `tests/test_objection_wiring.py` | new | All new tests. |
| `tests/test_protected_state_registry.py` | no | Only assertions that hard-code objection as UNRESOLVED, and the lockstep lists. List them. |

`core/route_entrypoint.py` and `core/mission_runner.py` are FORBIDDEN. The objection docstring requires a caller independent of dispatch, and recording must not delay an action. Updating the `/route` skill to call the new entrypoint is outside the repo and needs a separate owner OK.

**PASS criteria.** Tests: `test_registry_objection_artifacts_protected_under_data`, `test_runtime_forbidden_absolute_blocks_each_objection_path`, `test_runtime_construction_does_not_create_store`, `test_entrypoint_records_and_reports`, `test_entrypoint_failure_nonzero_no_evidence_echo`, `test_entrypoint_rejects_oversize_evidence`, `test_entrypoint_history_and_verify`, `test_route_step_outcome_unaffected_by_broken_store` (corrupted store; `run_one_step` with an injected runtime gives the same outcome), `test_preflight_objection_report_non_blocking` (absent, intact, broken; `go` unchanged), `test_scope_guard_blocks_objection_sources`; the lockstep and drift tests green.

Mutations: B1 drop the objection paths from the resolver; B2 construct eagerly in `__init__`; B3 make broken a preflight blocker; B4 truncate evidence; B5 exit 0 on failure; B6 remove `core/objection.py` from `FORBIDDEN_RELATIVE`.

Suite and trace as in section 4.

**Linux:** the entrypoint and the kill or replay tests on Linux. The dedicated writer identity and OS protection of `JARVIS_DATA/objections/` are host work (B4 / F-093) and NOT part of this PR.

**Out of scope:**
- making objection integrity a preflight blocker (owner decision);
- the skill change;
- `core/campaign_state.py` protection (rest of F-038);
- the #72/#77 hook;
- closing F-002. After 2B the register PR records "wired in code; host activation pending B4/F-093".

## 7. Reviews (all three PRs)
- TWO independent fresh Claude reviews per PR (no Codex), each given this ruling verbatim.
- Each reviewer:
  - re-runs at least 4 of the named mutations personally;
  - confirms with `git diff --stat` plus a hunk list that no protected-file line outside the allowed region changed;
  - for 2A, reads the kill-test harness to confirm the kills are real processes.
- Both reviews must PASS before draft is lifted. Javed merges.

## 8. Port rule for #49
#49 rewrites `safety.py`, `scope_guard.py`, the registry and `bootstrap.py`. Whichever lands second must carry T1-T4 and the 2B registry/`FORBIDDEN_RELATIVE` entries into it. Do not edit #49 here.
