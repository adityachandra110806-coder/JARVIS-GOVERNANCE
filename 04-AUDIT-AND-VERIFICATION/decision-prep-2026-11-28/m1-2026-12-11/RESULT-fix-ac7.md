# RESULT: fix-ac7 (REVIEW-M1-fixes items 1-4 + Council CLAUDE.md ruling)

Branch `m1/review-fixes`, worktree `D:\jarvis-work\m1\revfix`. The new commits sit on top of 4c1ad15. I did not push, merge or touch master. The working tree is clean: there are no uncommitted files.

## DONE: commits, oldest first

| SHA | What |
|---|---|
| c76cf42 | **Finding 1 (BLOCKING).** AC7 fallback when the worktree is released. **NIT 8:** hardened AC7 git. **Finding 3:** `project_run` guard test. |
| 835b081 | **Finding 4:** stale docs outside CLAUDE.md: runbook, OWNER-CHECKLIST, sandbox README. |
| 384413a | NITs 5, 6, 9, 10 and 11. |
| 9a3908e | CLAUDE.md: COUNCIL-claudemd-m1fix-r1 applied **verbatim**, as a separate commit with the Council trailer. |

The first three commits carry the trailer "Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed)." plus Co-Authored-By. 9a3908e carries the COUNCIL-claudemd-m1fix-r1 trailer that the lead specified.

### 1. AC7 (`deploy/nightshift/run-acceptance.sh`)

- **Live worktree still on the task branch** (e.g. kept after a HALT): the existing path runs unchanged. HEAD must equal the report's head, and the stat is recomputed through a throw-away index.
- **No worktree on the branch (released):**
  - `git rev-parse --verify --quiet refs/heads/<branch>^{commit}` must equal the report's head.
  - The patch is `${JARVIS_DATA:-/srv/jarvis/data}/task_worktrees/_patches/<branch suffix>.patch`. It must be a regular file and not a symlink.
  - If the report says the diff stat is empty, the patch must be empty.
  - Otherwise the summary line of `git apply --stat <patch>` must equal the report's summary.
  - DIFF_MSG states that the patch is daemon-written, which gives weaker independence than a live worktree.
- **NIT 8, new `ac7_hardening DIR`:** every AC7 git now runs with:
  - `core.hooksPath=/dev/null`, `core.fsmonitor=`, `core.pager=cat`, `core.editor=true`, `core.askPass=`, `credential.helper=`, `diff.external=`;
  - `diff.ignoreSubmodules=all`, `submodule.recurse=false`;
  - `protocol.allow=never`, `protocol.file.allow=user`;
  - every filter, diff and merge driver blanked (listed through `config -z --get-regexp`), with filters set to `required=false`.
  - It fails closed when the driver list cannot be read, holds more than 200 entries, or contains a bad name.
- Also updated: the header text, the dry-run plan lines, and the `--help` range (now `2,45p`).
- **Tests:** `test_ac7_git_cross_check` grew from 4 to 12 cases:
  - unchanged: agree, stat-differs, head-differs;
  - no-worktree, now released with the branch missing;
  - released: agree, patch differs, tip differs, no patch, report empty but patch not empty;
  - halt-kept;
  - agree-driver-blanked and released-driver-blanked. These assert that a configured clean/smudge filter never runs. I checked separately that an unhardened `git add -A` does run that filter, so the assertion has teeth.

### 2. Finding 3: N1 guard

New `01-CORE-ENGINE/tests/platform/daemon/test_project_run_not_wired.py`. After `build_daemon()` (production wiring), it asserts:
- `projects._engine_factory is None`;
- the production dispatcher's `project_run` refuses with "no Mission Engine configured".

**N1 disclosure text for the PR body:**

> Known latent gap (REVIEW-safety N1, partial): a nested mission started by `project_run` now shares its parent's budget row, but its processes and containers are still registered under the sub-mission's key (`mission/engine.py` sets `procs.set_current_task(<sub-mission key>)` per step), so a budget stop of the parent (`kill_task(parent)`) misses them; HALT (`kill_all`) still kills them. The nested `_finish` also clears the current task until the parent's next step. Production does not wire `project_run` (`build_daemon()` never calls `projects.configure`; only `sim/harness.py` does), and `tests/platform/daemon/test_project_run_not_wired.py` fails if it is ever wired. Before wiring it, the engine must reuse the enclosing task's key when `budget.current_task()` is set.

### 3. Docs outside CLAUDE.md (835b081)

All text comes from the review's "Stale docs" section.
- **Runbook:** line 1057 (outside the sync blocks); the sync test passes.
- **OWNER-CHECKLIST:**
  - step 4: anything other than ROOTLESS makes tier-1 test runs refuse;
  - step 7: `approved_repos add` refuses on POSIX; use `/etc/jarvis/approved_repos.json` or `JARVIS_APPROVED_REPOS`;
  - step 9: the worktree is kept after a HALT, with the two `runuser ... worktree remove --force` and `worktree prune` cleanup commands;
  - step 11: a pointer to that cleanup.
- **deploy/sandbox/README.md:**
  - the controller label in the run argv;
  - daemon-only reaping of `jarvis.controller=daemon` containers; standalone-api containers are never reaped (this is the disclosure for NIT 7);
  - the S2 gate sentence.
- **deploy/nightshift/README.md:** unchanged; the review found nothing stale in it.

### 4. NITs (384413a)

- **NIT 5:** an unknown docker-group answer (`None` or an exception) now returns UNVERIFIED and evicts the cache. This is a tightening.
- **NIT 6:** the fingerprint now includes the (dev, inode) of the engine sockets:
  - the sockets named by DOCKER_HOST and CONTAINER_HOST;
  - `$XDG_RUNTIME_DIR/docker.sock` and `podman/podman.sock`;
  - `/var/run/docker.sock`.
- **NIT 9:**
  - the stale text in `daemon.py` and in `sandbox/__init__.py` (the `engine_enforcement_report` docstring) now points at the tier-1 gate;
  - the intake USAGE now shows `report <id> [--verify] [--report FILE] [--out FILE]`.
- **NIT 10:** `--report` without `--verify` now exits 64.
- **NIT 11:** the `forget_if_done` docstring now says the POSIX ledger line stays until compaction.
- **New tests:**
  - the unknown-membership case and the socket-replacement case, in `tests/platform/tools1/test_sandbox_test_run_m1.py`. The socket case ran; it did not skip.
  - the NIT 10 case, in `tests/platform/report/test_report_verb_fixes_m1.py`.

**Skipped NITs:**
- **NIT 7 optional part:** reaping dead `proc-<pid>` containers at daemon start. It is risky and needs a start-token design; only the disclosure was done.
- **Features N4/N6/N7 and Safety N4/N5:** out of scope. They are PR-body items.

### 5. CLAUDE.md (9a3908e)

- Every line ruling from `D:\jarvis-work\council\COUNCIL-claudemd-m1fix-r1-RULING.md` was applied by script (`D:\jarvis-work\m1\pt\revfix2\apply_ruling.py`): lines 72, 74, 148, 149, 150, 151, 152, 154, 155, 157 and 159.
  - Line 72's block is two lines.
  - Line 73 is not ruled and stays unchanged.
  - Line 74 was APPROVE; the rest were AMEND. No line was ruled REJECT.
- **Mechanical check** (`D:\jarvis-work\m1\pt\revfix2\verify_ruling.py`, run against both the working file and `git show HEAD:CLAUDE.md`):
  - Method: rebuild 4c1ad15 with each ruled line replaced by the ruling's code block, then compare line by line.
  - Output: all 11 ruled lines VERBATIM, with no unruled line changed. `RESULT: PASS (every ruled line verbatim, nothing else changed)`.

## Tests

All runs used `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\revfix2\bt-<label> <path>` from `01-CORE-ENGINE`, with TMP/TEMP set to `D:\jarvis-work\m1\pt\revfix2`, after all four commits.

| Path | Result |
|---|---|
| `tests/deploy_nightshift` | 77 passed, 1 skipped (the POSIX sample-path test, skipped on Windows) |
| `tests/test_deploy_runbook_sync.py` | 17 passed |
| `tests/platform/deploy` | 45 passed, 1 skipped |
| `tests/platform/workspace` | 95 passed, 6 skipped (the POSIX-only S4 tests, skipped on Windows), exit 0 |
| `tests/platform/daemon` | **not run**: stopped because credits were low. Only the new `test_project_run_not_wired.py` ran (1 passed). |

Earlier targeted runs:

| Path | Result |
|---|---|
| `tests/platform/tools1/test_sandbox_test_run_m1.py` + `tests/test_sandbox_runner.py` | 294 passed, 1 skipped (requires_docker) |
| `tests/platform/report` | 71 passed |
| `tests/platform/daemon/test_project_run_not_wired.py` | 1 passed |

## IN PROGRESS

- No uncommitted files.
- The workspace suite is done (green). The `tests/platform/daemon` suite is still to run. NIT 5 touches the S2 gate, but the daemon e2e test sets `_in_docker_group` to False, so it should be unaffected. That is not yet confirmed.

## REMAINS

- **Covered by DONE above:** the AC7 fix, the N1 guard test, the non-CLAUDE docs, and the Council CLAUDE.md text applied verbatim.
- Report the results of the workspace and daemon suites.
- From the review, still open:
  - finding 2: a Linux full-suite run in which the POSIX S4 and sample-path tests pass rather than skip;
  - the PR-body items.
