**DRAFT - do not merge.** This PR is stacked on `m1/host-pins`, which is stacked on `m1/nproc-linux-fix`, `m1/pin-sandbox-base` and "M1 Night Shift" (`integrate/m1-night-shift`), which is stacked on #84. Master stays untouched.

## Summary

This PR fixes the findings of the two Opus integration reviews of the M1 Night Shift tip `ec1c093` (`REVIEW-M1-integration-safety.md`, `REVIEW-M1-integration-features.md`) and of the two Opus reviews of these fixes (`REVIEW-M1-fixes.md`, `REVIEW-M1-fixes-delta.md`), under three Council rulings:
- `COUNCIL-m1-hostfix-r1`: features B1 (Night Shift repository location `/srv/jarvis-repos/<name>`, registration in root-owned `/etc/jarvis/jarvis.env`, unit `ReadWritePaths`) and the stale CLAUDE.md lines (features S2);
- `COUNCIL-m1-safety-r1`: safety S1 (daemon-only container reaping and process ledger), S2 (tier-1 `sandbox_test_run` requires a verified rootless engine), S3 (HALT-aware scope close), S4 (root-owned approved-repo registry on POSIX);
- `COUNCIL-claudemd-m1fix-r1`: the CLAUDE.md lines made stale by the fixes themselves.

It also fixes features B2 (task id read from stdout only), the other review SHOULD-FIX items and most NITs. The undone items are listed under "Known gaps".

Head: `m1/review-fixes` at `5d5a40d` (`5d5a40d0cefe5078ae9a0a7fc9a64cac645be575`). Base: `m1/host-pins` (`45430f1`).

All of it is **implementation plus tests**. Nothing has run on the real Night Shift host or against a real container engine.

## Changes

9 commits, 47 files, +2,531 / -174 (`git diff --shortstat 45430f1 5d5a40d`), oldest first:

| SHA | What | Source record |
|---|---|---|
| `48eaeb3` | deploy/docs: Night Shift clone root `/srv/jarvis-repos`, stdout-only submit id, stricter AC4/AC5/AC7; CLAUDE.md hostfix-r1 S2 text | `RESULT-fix-host.md` (from `ab98226`) |
| `030a9fb` | platform: Council m1-safety-r1 S1-S4 (rootless gate, HALT-aware scope close, root-owned repo approvals, daemon-only reaping) | `RESULT-fix-platform.md` (from `26c5671`) |
| `4c1ad15` | platform: integration review fixes (report verb, tasks contract, redaction, NITs) | `RESULT-fix-platform.md` (from `01f0145`) |
| `c76cf42` | AC7 cross-check works after the worktree is released; hardened AC7 git; `project_run` guard test | `RESULT-fix-ac7.md` |
| `835b081` | docs: runbook, owner checklist and sandbox README match S1/S2/S3/S4 | `RESULT-fix-ac7.md` |
| `384413a` | platform: REVIEW-M1-fixes NITs 5, 6, 9, 10, 11 | `RESULT-fix-ac7.md` |
| `9a3908e` | CLAUDE.md: COUNCIL-claudemd-m1fix-r1 line rulings verbatim (separate commit) | `RESULT-fix-ac7.md` |
| `451ae27` | AC7 released path checks the report's base; intake USAGE grammar (REVIEW-M1-fixes-delta A, C, D, E) | `RESULT-fix-delta.md` |
| `5d5a40d` | test(m1): fix the 3 Linux-only test failures seen on `451ae27` (test isolation + POSIX S4 expectations); **test files only**, 2 files, +25 / -3 | `RESULT-fix-linux3.md` |

Each commit carries "Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed)." (`48eaeb3` names `COUNCIL-m1-hostfix-r1`; `9a3908e` names `COUNCIL-claudemd-m1fix-r1`).

All paths are relative to `01-CORE-ENGINE/` unless they start with `deploy/`, `CLAUDE.md` or `02-DOCUMENTATION/`. No kernel file (`core/`, `security/`, `infrastructure/`) is changed.

### Council COUNCIL-m1-hostfix-r1 B1: Night Shift clone root (`48eaeb3`; `RESULT-fix-host.md`)
- Condition 1: `deploy/wsl/provision-jarvis-kernel.sh` (step 3, before the step-8 `systemd-analyze verify`) and `deploy/wsl/bootstrap-in-wsl.sh` create `/srv/jarvis-repos` (`install -d -o jarvis -g jarvis -m 0750`). OWNER-CHECKLIST step 7 and the runbook Stage 9 note carry the three ruling commands verbatim.
- Condition 2: OWNER-CHECKLIST step 7 sets `JARVIS_APPROVED_REPOS=/srv/jarvis-repos/approved-repo` in `/etc/jarvis/jarvis.env` and `NIGHTSHIFT_REPO=/srv/jarvis-repos/approved-repo` in `nightshift.conf`, then runs the root approval check (`approved_repos check`, exit 0 and `approved: ...`). `nightshift.conf.example` uses the new path.
- Condition 3 (**Decision 44 unit-of-record change**): `deploy/systemd/jarvis-platform.service` has exactly `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock /srv/jarvis-repos` (the non-R1 variant). The runbook Stage 9 UNIT-OF-RECORD block is re-copied byte for byte; the exact-line assertion in `tests/test_deploy_runbook_sync.py` and three platform tests are updated. The nightly unit is unchanged (no clone root; asserted by a test). The F-093 R1 variant is deferred to the R1 integration, as the ruling allows.
- Condition 4: dry-run assertions use the new sample path; new tests prove the new root clears the deny list, a clone is refused before exact registration and accepted after, and the old location stays denied even when registered. The literal-`/srv` sample-path test is POSIX only.

### Council COUNCIL-m1-hostfix-r1 S2 and COUNCIL-claudemd-m1fix-r1: CLAUDE.md (`48eaeb3`, `9a3908e`)
- `48eaeb3`: CLAUDE.md lines 74, 146, 148, 150, 155, 157, 158, 159 and the `deploy/nightshift/README.md` opening paragraph carry the hostfix-r1 text verbatim; all four `<!-- LEAD: adjust ... -->` comments are removed.
- `9a3908e`: CLAUDE.md lines 72, 74, 148, 149, 150, 151, 152, 154, 155, 157 and 159 carry the claudemd-m1fix-r1 text verbatim, as a separate commit. Mechanical check by the fixer and independently by the delta reviewer: 266 = 266 lines, 0 differences, no unruled line changed, no CR, no BOM.

### Council COUNCIL-m1-safety-r1 (`030a9fb`; `RESULT-fix-platform.md`)
- **S2 (APPROVE (a)):** `jarvis_platform/sandbox/__init__.py` `verify_runner_rootless(runner)` asks the runner's own `engine_security()`, so the endpoint checked is the endpoint used. `tools/sandbox_test.py` refuses before the workdir is resolved or the runner is called unless the answer is `ROOTLESS` with `ok=True`; `ADVISORY`, `UNVERIFIED`, `NO_ENGINE`, `CHECK_FAILED`, a missing or raising checker all refuse. A positive answer is cached per endpoint fingerprint for at most 300 s. Bound-worktree mount, `network=False`, result attestation and tier-3 `terminal_admin` are unchanged. Tests launch no container and no host process.
- **S3 (AMEND):** `workspace/isolation.py` `task_scope(..., halted=)`; the engine passes its fail-closed `_halted`. HALT is checked before capture, before release and before every scope-close git launch. Each scope-close git is registered with `procs` (own session on POSIX), so the halt watcher can kill it. On HALT the record says `captured:false`, `reason:"not captured: system halted"`, `released:false`, and the worktree is kept for the operator. No automatic release of kept worktrees (the Council said operator cleanup).
- **S4 (AMEND):** on POSIX the only file source is `/etc/jarvis/approved_repos.json`, accepted only as a regular, single-link, `root:root` `0644` file in root-owned directories the daemon cannot write (groups and ACLs included), re-checked with `O_NOFOLLOW` + `fstat` before reading. Missing, unsafe or invalid = zero approvals. `<JARVIS_DATA>/approved_repos.json` is ignored on POSIX; `approved_repos add|remove` refuse there. `JARVIS_APPROVED_REPOS`, the always-deny list and the pre-worktree re-check are unchanged. Windows keeps the data file, labelled `ADVISORY (Windows development)`.
- **S1 (APPROVE):** `build_daemon()` no longer reaps or configures a ledger; `JarvisDaemon.start()` takes the controller role, configures the ledger and reaps only containers labelled `jarvis.controller=daemon`. A standalone `api` process labels its containers `proc-<pid>`, reaps nothing and keeps no ledger.
- Also in `030a9fb`: safety N2 (any repo-check exception becomes `IsolationError`) and features S5's stored queue-reason redaction.

### Other review fixes
- **Features B2** (`48eaeb3`): `deploy/nightshift/lib-nightshift.sh` `ns_submit` sends stderr to a temp file and takes the id from the last stdout line only (`rc == 0` and `^[0-9]{1,12}$`). Test: 3 stub orders x `PYTHONUNBUFFERED` set/unset.
- **Features S3** (`4c1ad15`): `python -m jarvis_platform report <id>` delegates to `morning.main` with JARVIS_DATA and `core.bootstrap`'s audit DB; exit 0 / 1 / 2 (no mission record yet) / 64. `evidence/store.py` defaults to `/srv/jarvis/data`.
- **Features S4** (`4c1ad15`): `apps/contract/api-contract.json` lists the four `/api/tasks` routes with their codes; a guard test fails when any server route is missing from the contract.
- **Features S5** (`4c1ad15`, `030a9fb`): reasons and goals printed by the task view, `list` and `report` fallback are redacted (fail closed); the daemon redacts the queue reason before storing it.
- **Features S6/S7** (`48eaeb3`, `c76cf42`): AC7 verifies the root-owned report copy and cross-checks it with git; after a normal close (worktree released) it checks the branch tip against the report's head and the saved `_patches/<id>.patch` summary (fixes REVIEW-M1-fixes BLOCKING 1). AC7 git runs hardened (hooks, fsmonitor, pager, credential helpers, protocols off; filter/diff/merge drivers blanked). AC4 counts only containers labelled with this task; AC5 matches the structured first line and the budget-record line.
- **Safety N3** (`4c1ad15`): a budget row is bound to its queue row's `created_at`; a reused id after a queue reset is refused.
- **Safety N8** (`4c1ad15`): a tool result with `sandboxed` not True is recorded as not attested and not counted as a sandboxed run.
- **NITs:** features N1, N2 (clamp is reported), N3, N5, N8; REVIEW-M1-fixes NITs 5 (unknown docker-group membership = UNVERIFIED), 6 (engine socket identity in the cache fingerprint), 9, 10 (`--report` without `--verify` = 64), 11.
- **Safety N1 (partial)** (`4c1ad15`, `c76cf42`): a nested `project_run` mission now shares the parent's budget row; guard test `tests/platform/daemon/test_project_run_not_wired.py` fails if production ever wires `project_run`.
- **Docs outside CLAUDE.md** (`835b081`): runbook line 1057 (outside the sync blocks), OWNER-CHECKLIST steps 4, 7, 9, 11, `deploy/sandbox/README.md`.

### Delta-review fixes (`451ae27`; `RESULT-fix-delta.md`)
- **A:** the released-path AC7 now requires the report's base to be a commit and an ancestor of the branch tip, and (for a non-empty patch) that the saved patch applies to that base (`git read-tree "$base"` + `git apply --cached --check` on a throw-away index). The message carries the committed-only shortstat and says plainly: "The patch and the summary come from the same daemon capture; this checks consistency with the reported base and head, not an independent recomputation".
- **C:** intake and `morning.py` USAGE read `report <id> [--out FILE | --verify [--report FILE]]`.
- **D:** new AC7 variants `released-empty-agree`, `released-patch-symlink`, `released-wrong-base`, `released-patch-not-applicable`, `released-bad-branch`.
- **E:** hardening comment names the subset used; branch name validated as `^jarvis/night/[A-Za-z0-9][A-Za-z0-9_-]{0,63}$` before the patch path is built; data default `${JARVIS_DATA:-${JARVIS_HOME:-/srv/jarvis}/data}`.

### Linux test-only fixes (`5d5a40d`; `RESULT-fix-linux3.md`)
No production code changed. Files: `tests/platform/daemon/test_controller_reap_s1.py`, `tests/platform/workspace/test_approved_repos_p4f2.py`.
- `test_controller_reap_s1.py::test_standalone_api_construction_and_authorization_reap_nothing` (order-dependent on Linux): the `world` fixture now sets the process-global `sandbox._controller` to the fresh-process default `proc-<pid>` (monkeypatch restores it) and asserts the starting value is not `daemon`. The test's assertion is unchanged. The earlier test that leaks `daemon` was not identified.
- `test_approved_repos_p4f2.py::test_no_registry_approves_nothing` and `::test_relative_entries_are_ignored`: on POSIX the S4 trust walk correctly reports the `/etc/jarvis` stand-in under world-writable `/tmp` as unsafe (fail closed). Rather than pin `ar.POSIX=False` (which would stop testing the POSIX path), a helper `without_standin_trust_problem()` allows at most that one exact problem line on POSIX and returns the rest; the no-registry test still requires no other problem, and the relative-entries test now requires exactly one remaining problem containing "not an absolute path" (slightly stricter). `5d5a40d` has not had its own Opus review.

## Evidence

### Reviews
- `D:\jarvis-work\m1\REVIEW-M1-fixes.md` (Opus, read-only, `git diff 45430f1 4c1ad15`): **PASS-WITH-FIXES, 1 BLOCKING** (AC7's git cross-check could never pass on a real DONE task because the worktree is released; fail-safe). "The safety work is sound": S2 cannot be bypassed on the `sandbox_test_run` path; S3 checks and registers every scope-close git; S4 implements every Council trust condition; S1 reaper and ledger live only in the queue-owning daemon; no weakened check found. Council CLAUDE.md text verbatim. Before leaving draft: finding 2 (Linux run with POSIX S4 and sample-path tests **passed, not skipped**), finding 3 (N1 disclosure and guard test), finding 4 (stale docs).
- `D:\jarvis-work\m1\REVIEW-M1-fixes-delta.md` (Opus, read-only, `git diff 4c1ad15 9a3908e`): **PASS-WITH-FIXES, 0 BLOCKING.** BLOCKING 1 resolved; CLAUDE.md verbatim (266 = 266); guard test real; no weakening. SHOULD-FIX A (released-path AC7 does not check the report's base commit: it checks consistency between the daemon's report and the daemon's own patch, not independent truth), B (disclose that tier-1 `sandbox_test_run` always refuses on Windows), F (run `tests/platform/daemon` and the Linux suite before ready). NITs C, D, E.

### Windows (targeted, from the fixer RESULT files)
- `RESULT-fix-ac7.md` (after `c76cf42`..`9a3908e`): `tests/deploy_nightshift` 77 passed, 1 skipped (POSIX sample-path test); `tests/test_deploy_runbook_sync.py` 17 passed; `tests/platform/deploy` 45 passed, 1 skipped; `tests/platform/workspace` 95 passed, 6 skipped (POSIX-only S4 tests); `tests/platform/tools1/test_sandbox_test_run_m1.py` + `tests/test_sandbox_runner.py` 294 passed, 1 skipped; `tests/platform/report` 71 passed; `tests/platform/daemon/test_project_run_not_wired.py` 1 passed. `tests/platform/daemon` as a whole was **not run** by that fixer.
- `RESULT-fix-platform.md` (on `m1/fix-platform` alone): 1004 passed / 23 skipped / 7 failed, the 7 then fixed and re-run (113 passed); 317 passed / 1 skipped / 3 failed (the stack-dependent ReadWritePaths tests, which pass once `48eaeb3` is stacked); sim 76 passed; p4world 12 passed.
- `RESULT-fix-host.md` (on `m1/fix-host` alone): 139 passed, 2 skipped, 3 failed (same 3 stack-dependent tests).
- `RESULT-fix-delta.md` (after `451ae27`): AC7 tests 16 passed, 1 skipped (`released-patch-symlink`: no symlink privilege on Windows); `tests/deploy_nightshift tests/test_deploy_runbook_sync.py` 98 passed, 2 skipped; **`tests/platform/daemon` 173 passed, 5 skipped** (POSIX process-group tests), which answers delta finding F on Windows; `tests/platform/workspace tests/platform/report` 166 passed, 6 skipped. No failures.
- `RESULT-fix-linux3.md` (after `5d5a40d`): the two changed test files 44 passed, 2 skipped; `tests/platform/daemon` + `tests/platform/workspace` 268 passed, 11 skipped, 0 failed.
- Full Windows chunked run on `4c1ad15` (`D:\jarvis-work\m1\logs\revfix-4c1ad15\SUMMARY.txt`): every chunk that ran was rc=0 (kernel 2,698 passed / 49 skipped / 5 xfailed; capabilities 316 / 6; platform top, ambient, api, approval, brain, budget, core, daemon 173 / 5, deploy, infra, p4world, planner, report, sim, tier3build, tier3ops), then the run was **stopped by the system for low memory** before the `tools1`, `tools2` and `workspace` chunks (LOGBOOK-M1 15:50). Not restarted.
- **Full Windows run on the final tip (`5d5a40d`): NOT DONE.** (For the base: a full Windows chunked run on `m1/host-pins` `45430f1` had all 21 chunks rc=0, 0 failed: `D:\jarvis-work\m1\logs\stack-tip-45430f1\SUMMARY.txt`.)

### Linux (full hermetic suite, clean clone)
Clean linked clone of jarvis-cleanbase, Ubuntu 24.04.5 LTS, Python 3.12.3, pytest 9.1.1, venv runner (`Invoke-CloneTests-Venv2.ps1`), unprivileged user `jarvisadmin`; clones deleted, guest output hashes verified.
- **Full suite at `5d5a40d` (this tip): 4,573 passed, 0 failed, 187 skipped, 25 deselected, 2 xfailed** (1,313.27 s, `exit=0`). Log: `D:\jarvis-work\linux-runs\m1-revfix-5d5a40d\out\revfix-full.txt`, sha256 `67c2234d5ee28f8ef38108b2d07a38adf678507991cd7abde3392137d920a27a` (listed in `SHA256SUMS.txt` and `guest-SHA256SUMS`; runner.log "hash verification PASS for 2 guest output files"; driver tree line `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575`; clone `jarvis-lnx-m1-revfix-5d5a40d` deleted). **Linux is green on this tip.**
- The S4 POSIX and B1 sample-path proof below comes from the targeted `-v -rA` run at `451ae27` (`D:\jarvis-work\m1\RESULT-m1-linux.md`). `5d5a40d` changes only the two test files named above, neither of which is `test_approved_repos_s4.py` or the sample-path test.

Earlier run, kept for the record (source `D:\jarvis-work\m1\RESULT-m1-linux.md`):
- **Full suite at `451ae27`: 3 failed, 4,570 passed, 187 skipped, 25 deselected, 2 xfailed** (1,125.07 s; `D:\jarvis-work\linux-runs\m1-revfix-451ae27\out\revfix-full.txt`, sha256 `65ffd58771f2d8ba5f4b9d5f268e060795c9515d9d5e8aef850ad011f2cc7e3f`). The failures (all fixed in `5d5a40d`, see above):
  - `tests/platform/daemon/test_controller_reap_s1.py::test_standalone_api_construction_and_authorization_reap_nothing` (`assert 'daemon' != 'daemon'`): order-dependent; it passes when run alone (targeted run below). The process-global sandbox controller id is left at `daemon` by an earlier test.
  - `tests/platform/workspace/test_approved_repos_p4f2.py::test_no_registry_approves_nothing` and `::test_relative_entries_are_ignored`: reproduce alone. These two tests are not pinned to `ar.POSIX=False`, and their `/etc/jarvis` stand-in is under world-writable `/tmp`, so the S4 POSIX trust check adds "registry file ... is unsafe (directory /tmp is world-writable): ignored, it approves nothing". Approvals stay zero (fail closed); the tests fail on the extra problem line.
  - All three were test-side defects; fixed in `5d5a40d` and the full Linux suite re-run green (above).
- **Targeted `-v -rA` run at `451ae27`** (`revfix-targeted.txt`, sha256 `64f15e79bff6dddd2ea7f9c38a07ac7ec4c93725507d4b56c985fe3d7da99702`): 2 failed (the two p4f2 tests above), 128 passed, 8 skipped (no PowerShell in the guest). **All 9 `test_approved_repos_s4.py` tests PASSED, including the 4 POSIX-only trust checks; the B1 sample-path test `test_documented_sample_path_clears_the_deny_list_and_the_old_one_does_not` PASSED** (not skipped); all 17 AC7 variants (including `released-patch-symlink`, skipped on Windows) and the 6 B2 `ns_submit` cases PASSED; all 3 S1 reaper tests PASSED.

## Known gaps / UNVERIFIED items
- **Full Windows run on the final tip `5d5a40d`: NOT DONE** (targeted Windows runs only; the full run on `4c1ad15` was stopped for low memory, see Evidence). `451ae27` and `5d5a40d` have not had their own Opus review (the delta review covered `9a3908e`).
- **Behaviour change on Windows (REVIEW-M1-fixes NIT 5, disclosed per REVIEW-M1-fixes-delta finding B).** NIT 5 makes the S2 sandbox gate (`jarvis_platform/sandbox/__init__.py`) return UNVERIFIED whenever docker-group membership is anything other than a definite "not a member". On Windows there is no `grp` module, so `_in_docker_group` returns `None`. As a result, **on Windows docker-group membership cannot be determined, so tier-1 sandboxed test runs (`sandbox_test_run`) always refuse (UNVERIFIED)**. That includes a rootless Podman Machine. This is fail-safe and intended to stay that way: the Windows `docker-users` group is rootful-equivalent and is not checked. Linux behaviour is unchanged. A host with no `docker` group still gets `False`, so rootless Podman on Linux still verifies. The code is not relaxed. Any relaxation for Windows needs its own Council ruling.
- **Safety N1 is only partly fixed.** Known latent gap (REVIEW-safety N1, partial): a nested mission started by `project_run` now shares its parent's budget row, but its processes and containers are still registered under the sub-mission's key (`mission/engine.py` sets `procs.set_current_task(<sub-mission key>)` per step), so a budget stop of the parent (`kill_task(parent)`) misses them; HALT (`kill_all`) still kills them. The nested `_finish` also clears the current task until the parent's next step. Production does not wire `project_run` (`build_daemon()` never calls `projects.configure`; only `sim/harness.py` does), and `tests/platform/daemon/test_project_run_not_wired.py` fails if it is ever wired. Before wiring it, the engine must reuse the enclosing task's key when `budget.current_task()` is set.
- **The platform engine check does not downgrade the kernel's `ENFORCED` labels.** `core/bootstrap.py` is unchanged; `core.bootstrap` preflight still omits the engine check, so its labels can miss a rootful or unverifiable engine. Wiring the engine check into preflight remains a deployment gate.
- **Undone NITs** (listed, not fixed): features N4 (test counts are as printed by the test run), N6 (refused cancels, halted API submit and halted CLI submit are not audited), N7 (`requires_docker` skips silently; consider `JARVIS_REQUIRE_DOCKER=1`); safety N4 (engine CLI found through PATH), N5 (nested `.git` directories in the worktree not reported); NIT 7 optional part (dead `proc-<pid>` containers of a hard-killed standalone `api` are never reaped; disclosed in `deploy/sandbox/README.md`).
- AC7's released-worktree path checks consistency with the reported base and head, not an independent recomputation: the patch and the summary come from the same daemon capture, and the daemon (jarvis uid) can write everything that path reads (REVIEW-M1-fixes-delta section 1). The live-worktree path (kept after a HALT) still recomputes the stat itself.
- S1 limit: two queue-owning daemons on one engine would share the `daemon` controller label (one-daemon-per-engine design).
- S3: worktrees kept after a HALT stay on disk until the operator removes them (OWNER-CHECKLIST step 9 cleanup commands).
- **No real container engine has been used.** Every `requires_docker` test skipped. All host scripts and units remain **UNVERIFIED-ON-HOST**; only dry runs and stubbed bash and git tests ran.
- Not deployable. B6 enrollment (runbook Stage 5b), F-093/F-094, HALT, the engine-preflight gate and real-host acceptance (AC1-AC8) still govern deployment.

## Stack / merge order
1. #83 (`bundle/killswitch-b6`), then #84 (`bundle/platform`, with its 2026-12-11 update).
2. `integrate/m1-night-shift` ("M1 Night Shift", `ec1c093`).
3. `m1/pin-sandbox-base` (`4e2e808`).
4. `m1/nproc-linux-fix` (`62e6fc1`).
5. `m1/host-pins` (`45430f1`).
6. **This PR**: `m1/review-fixes` (`5d5a40d`), base `m1/host-pins`.

This PR closes the BLOCKING items B1 and B2 that the features review set for "M1 Night Shift". The M1 PR must not leave draft without this PR on top. To review only these fixes, use `git diff 45430f1 5d5a40d`.

Note: the Decision section below is kept verbatim as ruled. Its "3 test-side failures to fix first" refers to `451ae27`; they are fixed in `5d5a40d`, where the full Linux suite has 0 failed (see Evidence).

## Decision
### COUNCIL-m1-hostfix-r1 (B1 repository location; S2 CLAUDE.md)
Scope for this draft: Night Shift clone root `/srv/jarvis-repos/<name>` (provisioning, OWNER-CHECKLIST step 7, `nightshift.conf.example`), `JARVIS_APPROVED_REPOS` in root-owned `/etc/jarvis/jarvis.env`, the Decision 44 unit-of-record change adding `/srv/jarvis-repos` to `ReadWritePaths` of `deploy/systemd/jarvis-platform.service` with the Stage 9 block copied byte for byte, and CLAUDE.md lines 74, 146, 148, 150, 155, 157, 158, 159 plus the `deploy/nightshift/README.md` opening paragraph. Authority: Aditya, Decisions 39-46 (Decision 44 unit of record). Reason: REVIEW-M1-integration-features B1 (documented path always denied; no approval documented; no writable location) and S2 (stale CLAUDE.md lines).
RULING: AMEND. The ruled text and commands are applied verbatim. The clone root stays out of the nightly and state-writer units; the sandbox keeps its single writable worktree mount and read-only `.git` overlay. On F-093 R1 integration, use the ruling's R1 `ReadWritePaths` variant.
Evidence and conditions: REVIEW-M1-fixes confirms conditions 1-4 and the CLAUDE.md text (verbatim, checked mechanically); the POSIX sample-path test PASSED (not skipped) on Linux at `451ae27`; the full Linux suite there has 3 test-side failures to fix first (see Evidence). Scripts and units remain UNVERIFIED-ON-HOST.
Keep draft. (The ruling's note that B2 remained open referred to the tip it reviewed; B2 is fixed in `48eaeb3`.) F-093/F-094, HALT, the engine-preflight gate and real-host acceptance still govern deployment.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

### COUNCIL-m1-safety-r1 (S1-S4)
Scope for this draft: platform code only (`jarvis_platform/sandbox`, `tools/sandbox_test.py`, `workspace/isolation.py`, `workspace/approved_repos.py`, `mission/engine.py`, `daemon/`, `api/server.py`); no kernel file. Authority: Aditya, Decisions 40, 41, 43 and 45. Reason: REVIEW-M1-integration-safety S1-S4.
S2 APPROVE (a): tier-1 `sandbox_test_run` refuses unless the engine endpoint the selected runner will use is verified `ROOTLESS`; `ADVISORY`, `UNVERIFIED`, `NO_ENGINE` and a failed check refuse; cached verification is invalidated when the engine or endpoint changes. **The platform advisory does not downgrade the kernel's `ENFORCED` labels.** On Windows the docker-group answer is unknown, so tier-1 sandboxed test runs always refuse (UNVERIFIED). S3 AMEND: scope close is HALT-aware; after a HALT no scope-close git starts, the record says `not captured: system halted`, and the worktree is kept for operator cleanup. S4 AMEND: on POSIX the optional registry file is `/etc/jarvis/approved_repos.json`, root:root 0644 in root-controlled directories; unsafe or invalid = zero approvals; `JARVIS_APPROVED_REPOS` still honoured; Windows behaviour labelled ADVISORY. S1 APPROVE: container reaping and the process ledger only in the queue-owning `JarvisDaemon.start()`, scoped to `jarvis.controller=daemon`.
Evidence and conditions: REVIEW-M1-fixes: S2 cannot be bypassed, S3 and S4 implement every Council condition, S1 correct, no weakened check. The POSIX S4 trust tests PASSED (not skipped) on Linux at `451ae27`; the full Linux suite there has 3 test-side failures to fix first (see Evidence). Rootless engine and systemd validation remain pending.
Keep draft.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

### COUNCIL-claudemd-m1fix-r1 (CLAUDE.md lines made stale by the fixes)
Scope for this draft: CLAUDE.md lines 72, 74, 148, 149, 150, 151, 152, 154, 155, 157 and 159, the repository's Claude Code instruction file, as one separate commit (`9a3908e`). Authority: Aditya, Decisions 39-46. Reason: REVIEW-M1-fixes finding 4 (CLAUDE.md lines 148, 154, 155 and others contradicted the S2/S3/S4/report changes).
RULING: line 74 APPROVE; lines 72, 148, 149, 150, 151, 152, 154, 155, 157, 159 AMEND. Applied verbatim; no unruled line changed (266 = 266 lines, 0 differences).
Evidence and conditions: mechanical check by the fixer and independently by REVIEW-M1-fixes-delta. The ruling's dissent notes (AC7 released-worktree path, missing Linux evidence for the POSIX tests, shared `daemon` controller label) are addressed or disclosed in this body.
Keep draft.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
