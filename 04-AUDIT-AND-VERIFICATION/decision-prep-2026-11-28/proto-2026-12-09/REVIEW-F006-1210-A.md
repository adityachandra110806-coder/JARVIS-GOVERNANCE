# REVIEW-F006-1210-A: independent adversarial review A of F-006 (Track 1)

- Reviewer: Claude (Opus 5.5), fresh review A. No Codex. Did not read F006-IMPL-1210.md or any other review before forming this view.
- Subject: `git diff 10de2ce 7973769` on `feat/f006`.
- Scope: COUNCIL-f002-f006-scope-1209-r1 RESULT.md section 4 (T1-T4) and section 7. Owner Decision 35 (2026-12-10).
- Scratch: detached worktree `D:\jarvis-work\scratch\f006-revA` @ 7973769. Removed at the end. Real worktree not touched.
- Host: Windows 11, Python 3.12. No Linux was available: WSL2 refuses to start because virtualization is off (HCS_E_HYPERV_NOT_INSTALLED).

## Verdict: PASS-WITH-NITS

The change does what T1-T4 ask. It is fail-closed, and it can only lower `os_enforced` and the verdict. All 8 named mutations I ran were killed, along with 5 of my own 8. There is one real residual gap, but the scope's own T1 definition causes it (it walks the realpath chain only). It is not a regression: the base reports the same false ENFORCED. Route it to Council as a follow-up. Do not block this PR on it.

Condition outside this review: section 4 requires the real chmod and sticky tests to RUN on Linux, and I could not run them (they skip on Windows). Review B or the implementer's Linux run must supply that evidence before the draft is lifted.

## Scope fit / change list

`git diff --stat 10de2ce 7973769`: 5 files, +608/-5.

| File | Hunks | In allowed region? |
|---|---|---|
| security/path_containment.py | 1 hunk: appends `ancestor_write_exposure()` at end of file (:96-186). No existing function changed. | YES |
| core/safety.py | (a) import `from security import path_containment` (:54); (b) body of `enforcement_report()` only. `status()`, `trip()`, `__init__` untouched. | YES |
| security/scope_guard.py | (a) `import stat` (:52); (b) `enforcement_report()` body only (:296-318). `FORBIDDEN_RELATIVE` untouched. `path_containment` was already imported. | YES |
| tests/test_enforcement_ancestors.py | new | YES |
| tests/test_halt_parent.py | fixture-only: the `_patch_access` set in `test_report_enforced_only_for_existing_unwritable_dir` now covers the realpath ancestors. The assertions are unchanged. | YES |

No forbidden file was touched: bootstrap, registry, runbook, FINDINGS, test_h0.py, and the #49/#50 files are all untouched. The `path_containment` import rule holds (only `os`; S_ISVTX is spelled `0o1000`). `test_path_containment.py` passes.

Process nits on the base and branch name:
- The diff is based on `10de2ce`, a bundle merge of `ccb1f40` with Track 2A (`828cb75`), not on `ccb1f40` itself. The F-006 commit has `ccb1f40` as an ancestor, so the stacking intent is met. But a PR from `feat/f006` to master would carry the 2A commits unless 2A merges first.
- The branch is named `feat/f006`, not the ruled `fix/f006-ancestor-enforcement`.

## Correctness notes (by review question)

- **Resolution and root handling:** The walk uses `realpath(path)` and starts at `dirname(dirname(resolved))`. If the parent is already the root (`/HALT`), it returns []. It terminates on a `dirname` fixed point, and `test_walk_terminates_at_roots` covers `/`, `C:\`, UNC and `\\?\`. The 4096 bound appends "cannot verify".
- **Missing chain:** Missing bottom directories are skipped until the first existing one. In a writable sticky first-existing ancestor, `lstat(child)` raises FileNotFoundError, so it counts as exposed. That is correct, because anyone can create the missing child there. A missing root counts as exposed.
- **Sticky semantics:** Exposed unless `S_ISVTX`, child uid != euid, and dir uid != euid. This matches T1. If euid is 0, both conditions fail, so the ancestor counts as exposed (correct: root ignores sticky). A non-root process with CAP_FOWNER would be misjudged as sticky-safe. That is a negligible nit for an unprivileged daemon.
- **Ownership vs writability:** `os.access` uses the real uid while the sticky rule uses euid. The ruling marks effective-uid `os.access` out of scope.
- **Windows:** `geteuid` is absent, so the sticky rule is off. `os.access(dir, W_OK)` is True for almost every directory, so Windows reports list ancestors and read ADVISORY. That is fail-closed and matches reality: Windows cannot prove this layout.
- **Fail closed:** A stat error, an lstat error on the child, an access exception, an ancestor that vanished, a missing root, and the depth bound are each exposed. In KillSwitch, a DB stat or realpath error leaves `db_source_enforced=False`. In ScopeGuard, a stat error other than FileNotFoundError adds a "cannot verify" entry. If `ancestor_write_exposure` itself raised, the report would raise rather than overclaim.
- **T4 (lower only):** KillSwitch `enforced` gains one more conjunct. The plain "ENFORCED:" verdict now also requires `db_source_enforced`. ScopeGuard's `unprotected` list only grows: the S_ISDIR change behaves exactly like `isdir` when no exception is raised, and an exception now adds an entry where before it silently did not. The base-vs-new probe below showed no input becoming enforced.
- **"ENFORCED (halt file only)":** This appears only when `enforced` is True, so it is never shown when the halt path itself is not enforced. The consumer key `os_enforced` keeps its meaning (see N2 for wording).
- **ScopeGuard messages:** The existing keys and the "parent writable" message are kept. New entries use `"<dir>/ (ancestor writable - parent can be replaced)"` and `"<parent>/ (cannot verify write-protection: <exc>)"`.

## Findings

1. **MEDIUM: CONFIRMED (simulated layout, real junction, real exploit steps). Symlinked or junctioned directory component in a writable lexical directory is not examined.**
   - Location: `security/path_containment.py:130` (walk over `realpath` only), `core/safety.py:243` (lexical `halt_dir` check follows the link), `security/scope_guard.py:296/315` (same pattern).
   - Scenario: halt file `<userhome>/link/HALT`, where `link` is a symlink or junction to a root-owned, unwritable directory whose real ancestors are all unwritable, and `<userhome>` is writable by the daemon.
     - `os.access(halt_dir)` follows the link and returns False.
     - The walk checks only the real chain, so it returns [].
     - The report gives `os_enforced: True` and verdict "ENFORCED (halt file only): this process cannot create or remove the halt file ...".
     - The process then removed `link`, created its own directory there, and created and removed `HALT` freely.
   - Probe: `probe_symlink.py`, `os.access` patched only to deny the real chain. The directory junction was created with `mklink /J` because symlink privilege is not held.
   - Not a regression: the same probe against base `10de2ce` reports `os_enforced: True` with "ENFORCED: this process cannot create or remove the halt file".
   - Cause: the spec. T1 says to walk from `dirname(realpath(p))`, which is exactly what was built.
   - Answer to the implementer's question, "symlinked /etc/jarvis with writable /etc": yes, it is a real gap. A non-symlinked `/etc/jarvis` with writable `/etc` IS detected, because `/etc` is on the real chain. The symlink hides it.
   - Severity:
     - In the literal `/etc` case, a daemon that can write `/etc` is already close to root, so that instance is Low.
     - The general case is Medium: any link on the configured path that sits in a daemon-writable directory, for example a halt path set through a convenience link in the service home. It is exactly the F-006 overclaim class, and F-006 stays OPEN.
     - The default `/etc/jarvis/HALT` layout with a root-owned `/etc` is not affected.
   - Suggested follow-up (Council, outside this scope): also walk the lexical `abspath` chain. For every component that `lstat` shows is a symlink, require that the directory containing it is unwritable and not exposed. Alternatively, treat any symlink on the lexical path as "cannot verify".

2. **LOW: CONFIRMED by mutation. Three fail-closed branches have no test.** Each of these mutations survived the 5 relevant test files (243 passed):
   - R2: an ancestor that vanished above an existing one is treated as safe (`path_containment.py:149`).
   - R4: an `os.access` exception is treated as not writable (`:160`).
   - R8: reaching the depth bound returns without "cannot verify" (`:185`).
   All three are hard to reach in practice (a race, an `access` that raises, more than 4096 components), so this is a test-gap nit. Small monkeypatch tests would close it.

3. **NIT (N2): the verdict wording is slightly over-specific.** `core/safety.py:293-295` says "the safety-DB halt source is writable by this process". `db_source_enforced` is also False when the DB file is unwritable but its directory or an ancestor is writable (effectively writable, so fair), when the DB stat fails, or when the realpath fails. Those last two are "could not be verified", not "writable". Suggest "is writable by this process or could not be verified, and is advisory".

4. **NIT: base and branch name** (see Scope fit). The PR body should state that the diff base `10de2ce` includes 2A, or rebase onto `ccb1f40` before opening.

5. **INFO: the Linux real tests did not run in this review.** `test_real_chmod_grandparent_linux` and `test_real_sticky_tmp_linux` skip on Windows (correctly marked: skipped only if not POSIX or euid 0). Section 4 requires them to RUN on Linux, so that evidence must come from elsewhere.

## Mutation table (all run by me in the scratch worktree; restore verified by an empty `git status` afterwards)

Test set: test_enforcement_ancestors, test_halt_parent, test_h0, test_fable_periph_scope_guard, test_path_containment (`-x`).

| ID | Mutation | Result | Killing test |
|---|---|---|---|
| C1 | ScopeGuard: restore `os.path.isdir(parent)` | KILLED | test_sg_parent_stat_permission_error_not_enforced |
| C4 | sticky always safe | KILLED | test_sg_sticky_ancestor_own_child_exposed[child_owner] |
| C6 | KillSwitch ignores ancestors | KILLED | test_ancestor_stat_error_not_enforced (first under -x) |
| C7 | drop the DB disclosure (`if enforced:`) | KILLED | test_ks_db_source_disclosed_when_db_writable[db_file] |
| C8 | ancestor stat error treated as safe | KILLED | test_ancestor_stat_error_not_enforced |
| R1 | missing root not exposed | KILLED | test_missing_root_counts_as_exposed |
| R2 | vanished higher ancestor treated as safe | SURVIVED | (none; Finding 2) |
| R3 | sticky rule ignores dir owner | KILLED | test_sg_sticky_ancestor_own_child_exposed[sticky_dir_owner] |
| R4 | `os.access` exception treated as not writable | SURVIVED | (none; Finding 2) |
| R5 | DB source ignores ancestor exposure | KILLED | test_ks_db_source_disclosed_when_db_writable[db_ancestor] |
| R6 | DB directory writability ignored | KILLED | test_ks_db_source_disclosed_when_db_writable[db_dir] |
| R7 | ScopeGuard drops the "cannot verify" entry | KILLED | test_sg_parent_stat_permission_error_not_enforced |
| R8 | depth bound returns without "cannot verify" | SURVIVED | (none; Finding 2) |

Named mutations run: 5 (C1, C4, C6, C7, C8); the minimum is 4. Own mutations: 8. Killed: 10 of 13.

## Test runs (Windows, from 01-CORE-ENGINE, scratch worktree @ 7973769)

- Targeted (test_enforcement_ancestors, test_halt_parent, test_h0, test_fable_periph_scope_guard, test_path_containment): **243 passed, 7 skipped, 4 xfailed**.
- Full `python -m pytest -q --ignore=tests/platform`: **2 failed, 2082 passed, 22 skipped, 21 deselected, 26 xfailed** (559 s). The only failures are the known F-122 `[AUX:]` and `[sub/AUX:]` strict-XPASS pair.
- `python -m tools.interpreter_trace .`: CRITICAL 0, HIGH 10. None of the HIGH findings are in a changed file; all are pre-existing capabilities/executor sites.

## Counts

- Findings: 1 Medium (spec gap, not a regression), 1 Low (test gap), 2 Nits, 1 Info.
- Blocking for this PR: none. Required before the draft is lifted: the Linux real-test evidence (Info 5).
