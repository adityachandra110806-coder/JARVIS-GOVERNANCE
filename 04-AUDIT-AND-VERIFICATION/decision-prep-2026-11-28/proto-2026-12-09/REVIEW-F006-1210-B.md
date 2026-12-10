# REVIEW-F006-1210-B: independent adversarial review B of F-006 Track 1

- Subject: commit 7973769 on feat/f006 (worktree D:\jarvis-work\build\wt-f006), parent 10de2ce
- Reviewer: Claude (Opus), fresh context, no Codex. Review A and F006-IMPL-1210.md were not read.
- Method: I read the diff and formed a view before reading the scope (COUNCIL-f002-f006-scope-1209-r1 RESULT.md section 4 and section 7). Mutations and probes ran in a detached scratch worktree, D:\jarvis-work\scratch\f006-revB, which was removed at the end. Host: Windows 11, Python 3.12.
- Date: 2026-12-10

## Verdict: PASS-WITH-FINDINGS

T1-T4 are implemented as the scope says.
- T4 holds by inspection. In core/safety.py, `enforced` is the old condition AND `not halt_ancestors_writable`. ScopeGuard only adds entries. The old `isdir` path counted nothing on an error, and the new one counts more.
- No new behaviour can turn a verdict from ADVISORY into ENFORCED.
- All 8 named mutations C1-C8 were killed by the named tests.
- Hunks are inside the allowed regions:
  - safety.py: one import plus `enforcement_report()`.
  - scope_guard.py: `import stat` plus the `enforcement_report()` body. FORBIDDEN_RELATIVE is untouched.
  - path_containment.py: one function added, nothing else changed, and it still imports only `os`.
  - tests: a new file plus the fixture-only edit in test_halt_parent.py. The assertions in that test are unchanged.

There are no blockers inside the scope. Two residual overclaims remain (F1, F2), and both are confirmed by running probes. They are NOT regressions: the same inputs read ENFORCED at the parent commit. But they defeat the protection the new walk claims to give, and they should be registered as follow-ups before F-006 can close.

## Findings

1. **F1: MEDIUM. CONFIRMED (Windows junction with a simulated POSIX permission model). The unresolved halt path is never walked.**
   - Where:
     - core/safety.py:243 and :248 check the halt directory through the unresolved `dirname(halt_file)`. `os.access` follows links.
     - security/path_containment.py walks only the chain of `realpath(path)` (`resolved = os.path.realpath(path)`, start of the walk).
     - status() (safety.py:133-176) reads the unresolved `self.halt_file`.
   - Scenario: JARVIS_HALT_FILE = `<daemon-writable dir>/link/HALT`, where `link` points to a root-owned `/etc/jarvis`.
     - halt_dir access: False, because it is followed through the link.
     - Resolved chain: `/etc`, `/`, both unwritable. Result: `os_enforced=True`, verdict "ENFORCED: ...".
     - The daemon then removes `link` and runs `mkdir link`. The halt file is gone from its view and status() reports armed, while the operator's HALT still exists.
   - Probe output (scratchpad probe_f006.py, P1):
     - `os_enforced = True | ancestors = [] | verdict = ENFORCED: ...`
     - `status before swap halted = True`
     - `status after swap halted = False | operator HALT still exists: True`
   - The same class applies to:
     - the safety-DB source: `db_dir` is resolved at safety.py:270;
     - ScopeGuard `forbidden_absolute`, which is resolved at construction (scope_guard.py:138) while consumers open the unresolved path.
   - Mitigation: the runbook layout uses a literal `/etc/jarvis/HALT` with no symlinks, and root sets the env file.
   - Fix suggestion: do not report ENFORCED unless `realpath(p) == abspath(p)`, or also walk the lexical (abspath) chain and check each symlink's parent.

2. **F2: MEDIUM. CONFIRMED (mocked uid). Ownership is never consulted, only `os.access`.**
   - Where: the walk's exposure test is `os.access(current, W_OK)`, plus safety.py:248 and scope_guard.py:294/:311.
   - Scenario: the halt directory, an ancestor, a governance file, or the safety DB is owned by the daemon uid with mode r-x. `os.access` returns False, so the report says ENFORCED. On POSIX the owner can `chmod u+w` (or `setfacl`) and then rename or remove.
   - Probe P2: every directory has st_uid == euid and access is False everywhere. Results: KillSwitch `os_enforced = True`, verdict "ENFORCED: ...", and ScopeGuard `os_enforced = True`.
   - The repo's own test_real_chmod_grandparent_linux treats a 0555 directory owned by the test user as "not writable". That is exactly this gap.
   - Mitigation: the runbook makes every relevant path root-owned.
   - Fix suggestion (cheap, fail-closed): treat `st_uid == geteuid()` as exposed for the directory, its ancestors and the file.

3. **F3: LOW. Not confirmed (kernel semantics, no Linux run). Capabilities are invisible to the check.**
   - `os.access` without `effective_ids` calls access(2). That uses the real uid and clears the effective capability set for a non-root caller.
   - So a daemon with ambient CAP_DAC_OVERRIDE, CAP_FOWNER or CAP_CHOWN reads ENFORCED while it can bypass the permissions.
   - The sticky rule uses `geteuid()` while access uses the real uid. This is consistent only when they are equal.
   - Mitigation: runbook units set `CapabilityBoundingSet=` (empty). The scope lists effective-uid `os.access` as out of scope.

4. **F4: LOW. Not confirmed. ProtectSystem=strict hides problems outside the sandbox.**
   - Run inside the unit, every path outside ReadWritePaths returns EROFS, so it looks unwritable even where normal permissions would allow writes.
   - The same uid outside the sandbox (cron, ssh, `sudo -u jarvis`) could then rename an ancestor that a misconfiguration left writable, and the in-unit report would not show it.
   - Mitigation: runbook Stage 2/3 runs `sudo -u jarvis test -w` on `/`, `/srv`, `/srv/jarvis` and the app root outside the sandbox.

5. **F5: LOW. CONFIRMED. Test gaps.**
   - My mutation X2 survived: an ancestor that vanished above an existing directory was treated as safe.
   - My mutation X5 survived: an exhausted depth bound was treated as safe.
   - X3 (realpath replaced by abspath) was killed only by accident: the fake `os` in test_missing_root_counts_as_exposed has no `abspath`, so the test errored. No test exercises a symlinked or junctioned chain, which is the F1 area.
   - The two real-filesystem Linux tests were skipped here; the scope requires them to RUN on Linux.

6. **F6: LOW (process). The base differs from the scope.**
   - Scope §4 says "stack on fix/halt-parent-fail-closed @ ccb1f40" and names the branch `fix/f006-ancestor-enforcement`.
   - The actual parent is the bundle merge 10de2ce on bundle/kernel-safety, which includes ccb1f40. It adds 3 commits beyond ccb1f40 (Track 2A objection durability: protected_state_registry.py and test_objection_durability.py, +610/-28 lines), and the branch is named feat/f006.
   - A Track 1 PR cut from this base would carry 2A changes unless it is rebased.

7. **F7: INFO. Verdict wording.**
   - "the safety-DB halt source is writable by this process" is also printed when the DB is missing, when its state could not be checked, or when only an ancestor is exposed.
   - The wording is prescribed by the scope; "not OS-protected" would be more accurate.

**False-positive check against HARDWARE_RUNBOOK.md (02-DOCUMENTATION/03-governance), Stage 2/3:**
- `/`, `/srv`, `/srv/jarvis`, `/srv/jarvis/app` and `/etc/jarvis` are all root:root 755. The new ancestor walk therefore adds no entries for app files, HALT or the DBs.
- ReadWritePaths bind mounts do not change what realpath returns.
- ScopeGuard is already ADVISORY under the prescribed layout, because the jarvis-writable DBs in `/srv/jarvis/data` are in `forbidden_absolute`. That is F-093 and pre-existing. This change neither causes nor fixes it.

## Mutation table (scratch worktree; tests = new file + test_halt_parent + test_h0 + test_fable_periph_scope_guard, -x)

| ID | Mutation | Result | Killing test |
|---|---|---|---|
| C1 | restore os.path.isdir(parent) | KILLED | test_sg_parent_stat_permission_error_not_enforced |
| C2 | immediate parent only (no SG walk) | KILLED | test_sg_writable_grandparent_not_enforced |
| C3 | stop the walk at the first missing dir | KILLED | test_sg_missing_parent_writable_ancestor_not_enforced |
| C4 | sticky always safe | KILLED | test_sg_sticky_ancestor_own_child_exposed[child_owner] |
| C5 | ignore sticky | KILLED | test_sg_sticky_ancestor_foreign_child_ok |
| C6 | KillSwitch ignores ancestors | KILLED | test_ancestor_stat_error_not_enforced |
| C7 | drop DB disclosure | KILLED | test_ks_db_source_disclosed_when_db_writable[db_file] |
| C8 | ancestor stat error treated as safe | KILLED | test_ancestor_stat_error_not_enforced |
| X1 | sticky: drop the dir-owner clause | KILLED | test_sg_sticky_ancestor_own_child_exposed[sticky_dir_owner] |
| X2 | vanished ancestor above an existing one treated as safe | SURVIVED | none |
| X3 | realpath -> abspath | KILLED (incidental AttributeError) | test_missing_root_counts_as_exposed |
| X4 | DB source ignores db_dir writability | KILLED | test_ks_db_source_disclosed_when_db_writable[db_dir] |
| X5 | depth bound exhausted treated as safe | SURVIVED | none |

13 mutations: 11 killed (1 of them incidental), 2 survived. Every file was restored byte-for-byte after each run, and git status showed only the untracked `_scratch/` directory.

Note: the first mutation pass gave 13 "ERROR" results because the basetemp parent directory was missing. I discarded that pass and re-ran it; the table above comes from the re-run.

## Counts

- Targeted run (test_enforcement_ancestors, test_halt_parent, test_h0, test_fable_periph_scope_guard): 222 passed, 7 skipped, 4 xfailed. The new file alone: 20 passed, 2 skipped (the two Linux-only real-filesystem tests).
- Full `python -m pytest -q --ignore=tests/platform`: 2 failed, 2082 passed, 22 skipped, 21 deselected, 26 xfailed in 575.88s. The only failures are the F-122 `[AUX:]` and `[sub/AUX:]` XPASS(strict) pair, which is allowed.
- `python -m tools.interpreter_trace .`: CRITICAL 0, HIGH 10, total 15. None of them is in a changed file (the HIGHs are in capabilities/* and core/executor.py).
- Probes: P1 (junction swap) and P2 (owned r-x) confirmed. P3 checked how the walk ends at the root: `C:\HALT` gives []; `\\?\C:\x\HALT` gives ['\\\\?\\C:\\'] because Windows `os.access` reports every directory as writable. Every Windows layout is therefore ADVISORY, which is the intended result.

## Where I differ from the scope

- The scope defines the walk on the realpath chain only (T1). Threat-wise, the unresolved (lexical) chain matters as much, because KillSwitch reads the unresolved path (F1). The scope does not address this.
- The scope's exposure test is `os.access` only. Ownership by the daemon uid (it can chmod) is not covered (F2). I recommend adding `st_uid == euid` to "exposed", or recording this residual explicitly before F-006 closes.
- The scope says "stack on ccb1f40"; the commit stacks on a bundle that also contains 2A (F6).
- The scope's mutation list does not cover the vanished-ancestor or depth-bound branches (X2 and X5 survive), and no test covers a symlinked chain (X3 was killed only incidentally).
- I agree with the scope that effective-uid `os.access` is out of scope (F3), and with keeping `os_enforced` to its halt-channel meaning.
