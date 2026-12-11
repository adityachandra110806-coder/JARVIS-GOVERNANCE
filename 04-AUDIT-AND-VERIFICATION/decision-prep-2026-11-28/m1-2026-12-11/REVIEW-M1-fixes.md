# REVIEW: M1 review-fix stack (`m1/review-fixes`, `git diff 45430f1 4c1ad15`)

- Reviewer: independent Opus reviewer. Read-only, 2026-12-11. I wrote none of this code. I made no edit, commit or checkout in the repo. I read the tree at 4c1ad15 in the clean worktree `D:\jarvis-work\m1\revfix` and used `git diff/show` against `C:\Users\DELL\Downloads\jarvis-h0`.
- Commits reviewed:
  - 48eaeb3: host/docs, from ab98226;
  - 030a9fb: Council m1-safety S1-S4, from 26c5671;
  - 4c1ad15: review fixes, from 01f0145.
- Measured against:
  - REVIEW-M1-integration-features.md (B1, B2, S1-S8, N1-N8);
  - REVIEW-M1-integration-safety.md (S1-S5, N1-N9);
  - COUNCIL-m1-hostfix-r1-RULING.md (B1 conditions 1-4, S2 CLAUDE.md text);
  - COUNCIL-m1-safety-r1-RULING.md (S1-S4 conditions);
  - RESULT-fix-host.md and RESULT-fix-platform.md.
- Nothing was run: no tests and no probes. Paths are relative to `01-CORE-ENGINE/` unless they start with `deploy/`, `02-DOCUMENTATION/` or `CLAUDE.md`. Line numbers are at 4c1ad15.

## VERDICT: PASS-WITH-FIXES (1 BLOCKING, host-acceptance only)

The safety work is sound:
- **S2 rootless gate:** cannot be bypassed on the `sandbox_test_run` path.
- **S3 HALT-aware close:** checks every scope-close git launch and registers each one.
- **S4 root-controlled registry:** implements every Council trust condition.
- **S1:** the reaper and the ledger now live only in the queue-owning daemon.
- **Weakening:** I found no weakened check.

The Council CLAUDE.md text (hostfix S2) is in place **verbatim**. I checked it mechanically: all 9 CLAUDE.md strings and the README string match exactly, including the 41-space indent on line 74, and all four LEAD comments are gone.

One BLOCKING defect: the new AC7 independent git cross-check **can never pass on a real DONE task**. The fail is safe (a false FAIL, never a false PASS), but AC7, and so "AC1-AC7 ALL PASS", is unreachable.

The POSIX-only code (the S4 trust checks and the B1 sample-path test) has **never executed**. A Linux run is required before the PR leaves draft.

Several doc lines are now stale or wrong. CLAUDE.md lines 154/155 say the engine check is "a report, not a control", which S2 made false for `sandbox_test_run`. See "Stale docs".

---

## 1. Resolution table

| Item | Where resolved (commit, file:line) | Adequate |
|---|---|---|
| Features **B1** (repo location, registration, ReadWritePaths) | 48eaeb3: `deploy/nightshift/nightshift.conf.example:7-15`, `OWNER-CHECKLIST.md:131-179`, `deploy/systemd/jarvis-platform.service:50-55`, runbook :967-994 | yes |
| Council B1 cond. 1 (provision `/srv/jarvis-repos` jarvis:jarvis 0750 before the unit is verified; three commands) | `deploy/wsl/provision-jarvis-kernel.sh:234-237` (step 3, before the step-8 verify), `deploy/wsl/bootstrap-in-wsl.sh:106-108`, `OWNER-CHECKLIST.md:139-143` (verbatim), runbook :977-981 (`sudo` prefixed) | yes |
| Council B1 cond. 2 (`nano /etc/jarvis/jarvis.env`, `JARVIS_APPROVED_REPOS`, `NIGHTSHIFT_REPO`, root check exit 0 + `approved:`) | `OWNER-CHECKLIST.md:145-179` (check block verbatim); `approved_repos.py` `main` `check` exits 0 or 2 | yes |
| Council B1 cond. 3 (non-R1 ReadWritePaths exact, Decision 44 record, Stage 9 byte copy, sync assertion, clone root kept out of nightly) | `jarvis-platform.service:55` exact string; runbook :889-965 block + note :967; `tests/test_deploy_runbook_sync.py`; nightly-unit test | yes. The R1 variant is deferred to the R1 integration, as the ruling allows. |
| Council B1 cond. 4 (dry-run asserts, POSIX sample path clears the deny list, refused before / accepted after exact registration, old path denied even when registered) | `tests/deploy_nightshift/test_nightshift_host_scripts.py` (`test_clone_under_the_new_root...`, `test_documented_sample_path...`) | yes in code; **the POSIX one has never run** (finding 2) |
| Council hostfix **S2** (CLAUDE.md lines 74/146/148/150/155/157/158/159 + README opening, verbatim; remove LEAD comments) | 48eaeb3: `CLAUDE.md:74,146,148,150,155,157,158,159`; `deploy/nightshift/README.md:3` | yes (verbatim, checked mechanically) |
| Features **B2** (stdout-only id) | `deploy/nightshift/lib-nightshift.sh:154-169` | yes |
| Features S1 / Safety S5 (PR body: Linux red at ec1c093, stack/merge order) | Not code; PR-body item | open: check at PR time |
| Features S2 (CLAUDE.md stale) | Council text applied | yes for the ruled lines. Newly stale lines: see "Stale docs". |
| Features S3 (`report` verb data path / exit codes / `--verify`) | 4c1ad15: `jarvis_platform/daemon/intake.py:358-365,432-455`; `evidence/store.py:335-341`; `report/morning.py:904-955` | yes |
| Features S4 (contract lists task routes + guard test) | `apps/contract/api-contract.json`; `tests/platform/api/test_api_contract_tasks_s4.py` | yes |
| Features S5 (redaction outside the report) | `intake.py` `task_view`, `_line`, `_report`, `redact_text` (fail closed); `daemon/daemon.py:587` (stored reason) | yes |
| Features S6 (verify the root-owned copy; independent git check; owner re-verify) | `nightshift-nightly.sh:215-216`; `run-acceptance.sh:126-157,254-265`; `OWNER-CHECKLIST.md:228-238` | **no**: the git half can never pass (finding 1) |
| Features S7 (AC4 task label; AC5 structured lines) | `lib-nightshift.sh:126-142`; `run-acceptance.sh:66-69,270-291` | yes |
| Features S8 (tests for B1/B2) | `test_ns_submit_reads_the_id_from_stdout_only` (6 cases), refusal test, AC7 test | yes for B2. The AC7 test misses the released-worktree case (finding 1). |
| Features N1 (build-sandbox wording) | `deploy/nightshift/build-sandbox-image.sh:9-10,66-68` | yes |
| Features N2 (silent clamp) | `intake.py` `budget_ceiling_notes` (stderr note, `budget_notes` view field, contract) | yes |
| Features N3 ("tests passed" with no exit code) | `morning.py:598-605` | yes |
| Features N4, N6, N7 | not done | acceptable (NITs); list them in the PR body |
| Features N5 (`--out` OSError; `--out` with `--verify`) | `morning.py:924-928,946-953` | yes |
| Features N8 (`interrupt_running` cap) | `daemon/queue.py:170-172` | yes |
| Council safety **S1** (reaper + ledger only in `JarvisDaemon.start()`; API free of both; scoped reaping) | 030a9fb: `__main__.py:158-175`; `daemon/daemon.py:44-51,366,396-417`; `sandbox/docker.py` `CONTROLLER_LABEL_KEY` + `reap_orphans(controller=)`; `sandbox/__init__.py:324-363`; `api/server.py:900` (ledger None) | yes (NIT 7) |
| Council safety **S2** (verified ROOTLESS for the runner's endpoint; refuse everything else; cache invalidation; keep mount / no-network / attestation / tier 3; PR disclosure; tests without a launch) | `sandbox/__init__.py:148-246`; `tools/sandbox_test.py:128-147,220`; `tests/platform/tools1/test_sandbox_test_run_m1.py:824-960` | yes (code). The PR-body disclosure is still open. NITs 5 and 6. |
| Council safety **S3** (HALT check before capture, before release, at each git launch; record fields; keep the worktree; track an in-flight git; tests on entry and between) | 030a9fb: `workspace/isolation.py:224-283,297-302,760-823,826-856`; `mission/engine.py:321-323`; `daemon/procs.py:227-240`; `tests/platform/workspace/test_scope_close_halt_s3.py` | yes |
| Council safety **S4** (root:root 0644 regular single-link file, root-controlled parents, no daemon write via groups/ACL, opened-file recheck, zero approvals when unsafe, report problems, env still honoured, deny list + recheck kept, POSIX updates operator-only, Windows ADVISORY, tests) | 030a9fb: `workspace/approved_repos.py:169-344,380-387,398-424,451-461,521`; `tests/platform/workspace/test_approved_repos_s4.py` | yes in code; **the POSIX tests have never run** (finding 2) |
| Safety N1 (nested `project_run` budget/process key) | partial: `budget/hook.py:175-190` (budget row shared); process key not done | acceptable as latent only with disclosure + a guard test (finding 3) |
| Safety N2 (non-RepoRefused exception) | `isolation.py:384-388` | yes |
| Safety N3 (budget row owner) | `budget/guard.py:259-261,291-294,339-370`; `budget/hook.py:79-83`; `intake.task_context` | yes. A tightening, and the planner never sees `context["task"]`. |
| Safety N4, N5 | not done | acceptable (NITs) |
| Safety N6, N7 | PR-body items | open: check at PR time |
| Safety N8 (unattested `ok`) | `evidence/store.py:151-154`; `morning.py:556-560` | yes |

---

## 2. Checks requested

**(2) S2 cannot be bypassed.**
- `run_sandboxed_test` resolves the runner and calls `_require_rootless(runner)` (`tools/sandbox_test.py:220`) before `_task_workdir` and before any `runner.run`.
- The result counts only when `status == "ROOTLESS"` and `ok is True`. A missing checker, an exception, or a result that is not a dict all count as CHECK_FAILED, and the run refuses.
- `verify_runner_rootless` asks the **same runner object** (`runner.engine_security()`, a read-only `info` call through that runner's own `_engine`), so the endpoint checked is the endpoint used.
- `rootless` must be literally `True`. `None` gives UNVERIFIED and `False` gives ADVISORY.
- Docker-group membership always gives ADVISORY and evicts the cache entry.
- **Cache:**
  - The key covers: `id(runner)`, the engine kind and path, the CLI binary's stat identity, and 12 endpoint environment variables (DOCKER_HOST/CONTEXT/CONFIG/TLS/CERT, CONTAINER_HOST/CONNECTION, CONTAINERS_CONF/REGISTRIES_CONF, XDG_RUNTIME_DIR/CONFIG_HOME, HOME). It also covers the stat of `config.json`.
  - A hit also requires `hit[0] is runner` and an age under 300 s.
  - The fingerprint is re-taken after the probe, and a change gives CHECK_FAILED.
  - `reset_runner_cache()` clears it.
- No path reaches the runner without the gate.

**(3) S3 HALT-aware close.**
- Every host git in isolation goes through `_launch` (`isolation.py:277`), including the hardened-args driver listing at :159. The only other direct process call in the module is `_launch`'s own `subprocess.run` fallback, which is used when no close is active.
- While a close is active (`_CLEANUP` set, `isolation.py:832`), `_git` checks HALT before even building the hardened args (:297-299), and `_guarded_git` checks again before `Popen` (:247-249).
- Each git is registered with `procs.register("<task>.scope-close", pid)`, gets `start_new_session` on POSIX, and is dropped by `forget_if_done`.
  - While halted, `register()` kills it at once (`procs.py:223-224`).
  - `kill_all()` reaches it (`procs.py:361-371`).
  - A registration failure kills it and fails closed.
- **Evidence semantics:**
  - HALT on entry or during capture: `captured:false`, `reason:"not captured: system halted"`, `released:false`, `kept_for_operator`, plus the cleanup commands.
  - Capture done, then HALT: the evidence is kept, with "release skipped" or "release interrupted".
  - A git killed mid-run is recorded as the HALT.
- The engine passes its fail-closed `_halted` (`engine.py:554-559`).
- The copy-mode `rmtree` starts no process and is gated by the "before release" check.

**(4) S4 trust checks: all present.**
- File: `lstat` regular, not a link; uid 0 (`_unsafe_node`); gid 0; mode exactly 0644; `st_nlink == 1`; no ACL xattr; not `access(W_OK)`.
- Every directory from `/` down: a real directory, uid 0, not world-writable, group-write only by a root group the daemon is not in (`getgroups` plus egid/gid), no `system.posix_acl_*` (an unknown answer is unsafe), not `access(W_OK)`.
- Opened file: `O_NOFOLLOW|O_NONBLOCK`, then `fstat` for the same dev/inode, regular, uid/gid 0, 0644, one link, and a size cap.
- `add`/`remove` refuse on POSIX (`approved_repos.py:455-461`).
- `JARVIS_APPROVED_REPOS` is still merged (:377-379).
- `<JARVIS_DATA>/approved_repos.json` is ignored on POSIX and reported (:380-385).
- `check()` order: usable directory, then the deny list, then the registry (:398-424).
- `prepare_task_worktree` re-checks, and now turns any exception into a refusal.
- `stop_at` and the trust overrides are only test arguments. The production call passes none.

**(5) S1 reaping.**
- `build_daemon()` no longer reaps or configures a ledger.
- `JarvisDaemon.start()` calls `_take_controller_role()` before `_reap_leftovers()`. That sets the ledger and the controller id `daemon`, and reaps only `jarvis.controller=daemon`.
- The standalone `api` gets the default `proc-<pid>` label and `configure_ledger(None)` (`api/server.py:900`).
- No production caller uses `startup_reap(None)`, the label-wide form.

**(6) B2 and AC strictness.**
- `ns_submit` sends stderr to a temp file, takes the id from the last **stdout** line, and requires `rc == 0` plus `^[0-9]{1,12}$`. `NS_TASK_ID` is reset first.
- AC4 counts only polls that see `label=jarvis.sandbox=1` **and** `label=jarvis.task=<id>`.
- AC5 compares the report's first line exactly and requires the anchored budget-record regex. The free-text grep is gone.
- AC7 verifies the root-owned copy, but its git half is broken (finding 1).
- `code()` collapses whitespace, and the script normalises the same way, so the summary comparison itself is correct.

**(8) Weakening: none found.**
- **Existing tests changed:**
  - `test_halt_watcher_wp05` now asserts the ledger is *handed* to the daemon, not configured at build time.
  - `test_sandbox_runner` gains the controller label.
  - Four `test_approved_repos_p4f2` data-file tests are pinned to the Windows behaviour; their POSIX equivalents are in `test_approved_repos_s4`.
  - `test_task_intake_wp02` gains `created_at`.
  - The e2e halt test replaces "calc/app.py in report" with "not captured: system halted", which is the Council-ordered behaviour; the changes stay recoverable in the kept worktree.
- No assertion was dropped without a stronger or equal replacement.
- The S1 reaper is narrower by Council design.

**(9) Partial N1.** See finding 3. It is acceptable as a latent gap only with disclosure plus a guard test.

---

## 3. Findings

### 1. BLOCKING: AC7's git cross-check always FAILs for a real DONE task, because the worktree has already been released

- **Evidence:**
  - `run-acceptance.sh:139-141` finds the task worktree with `git worktree list --porcelain` and returns FAIL "no worktree of $REPO is on $branch" when there is none.
  - On a normal (non-halted) close, `workspace/isolation.py:803` calls `release(ws)`, which runs `git worktree remove --force` and `git worktree prune` (:483-487).
  - The e2e test asserts exactly that (`tests/platform/daemon/test_night_shift_e2e_m1.py:311`: `diff["captured"] is True and diff["released"] is True`; and `:247`: the worktree directory is gone).
  - RESULT-fix-host.md:106 ("nothing in production calls `isolation.release`") is wrong: `_close_scope` calls it.
  - The AC7 bash test (`test_ac7_git_cross_check`) always builds a live worktree, so it cannot see this.
- **Effect:**
  - AC7 is FAIL on every real run, so "AC1-AC7 ALL PASS" (OWNER-CHECKLIST step 9) and the timer gate in step 10 are unreachable.
  - It fails safe: never a false PASS.
- **Fix** (in `report_diff_check`, keep the current worktree path when one exists):
  1. When no worktree is on `$branch`, fall back:
     - `tip=$(ns_as_jarvis git -c safe.directory="$REPO" -C "$REPO" rev-parse --verify "refs/heads/$branch^{commit}")`. FAIL unless `"$tip" = "$head"` (the report's head is the commit the branch must point at).
     - `patch="$JARVIS_DATA/task_worktrees/_patches/${branch#jarvis/night/}.patch"`. This is `capture_diff`'s output (`isolation.py:451,466`); the suffix `-rN` is part of both the branch and the file name.
     - If `want` is empty, require `[ ! -s "$patch" ]`.
     - Otherwise `got=$(ns_as_jarvis git -C "$REPO" apply --stat "$patch" | sed '/^[[:space:]]*$/d' | tail -n 1 | tr -s ' \t' ' ' | sed 's/^ //; s/ $//')` and compare it with `want`.
     - Record in `DIFF_MSG` that uncommitted edits were checked through the saved patch, which is daemon-written: weaker independence than the live worktree.
  2. Add a fourth worktree case to `test_ac7_git_cross_check` ("worktree released, branch and patch present") and a mismatching-patch case.
  3. Correct the AC7 text to match: the header (`run-acceptance.sh:25-29`), the dry-run plan line `:223`, and the RESULT note.

### 2. SHOULD-FIX (before the PR leaves draft): the POSIX-only safety code has never executed

- **Evidence:**
  - RESULT-fix-platform.md: "The POSIX-only S4 tests were skipped here. They need a Linux run"; "No full-suite run".
  - RESULT-fix-host.md: the sample-path test skipped on Windows.
  - LOGBOOK-M1.md:434: only a Windows full run on 4c1ad15 was started. No Linux run exists for any of the three commits.
- **Effect:**
  - `trusted_file_problem` / `_read_trusted_posix` (listxattr errno handling, the `/`-down directory walk, `getgroups`, the `access(2)` path), the POSIX `start_new_session` + killpg path of `_guarded_git`, and the ledger entries it writes have zero execution evidence on the target OS.
  - These paths fail closed, so a bug costs availability, not safety. For example, every file could be reported "ACLs cannot be checked" and approve nothing.
  - Even so, Council S4 explicitly required the tests.
- **Fix:**
  - Run the full hermetic suite in the Linux clone on the stack tip (with `m1/nproc-linux-fix`), as for 2be407b.
  - Require 0 failed, and that `test_approved_repos_s4.py` and the sample-path test report **passed, not skipped**.
  - Cite the run id in the PR body. Do not mark the PR ready before that.

### 3. SHOULD-FIX (disclosure + guard): partial N1 leaves a latent process-key gap

- **Evidence:**
  - `budget/hook.py:175-190` now runs a nested mission on the parent's budget row. That part is good.
  - But the nested engine still sets `procs.set_current_task(self._keys.get(sub_mid, sub_mid))` per step (`mission/engine.py:361`), so nested processes and containers register under `sub_mid`.
  - A budget stop calls `kill_task(parent)`, which misses them. Only the HALT path (`kill_all`) still reaches them.
  - The nested `_finish` also clears the current task (`engine.py:564`) until the parent's next step re-sets it.
- **Why it is acceptable only conditionally:**
  - Production `build_daemon()` never calls `projects.configure`, so `project_run` refuses; only `sim/harness.py` wires it.
  - No test pins that fact. Grep shows no test asserting that `build_daemon()` leaves `projects` unconfigured.
- **Fix:**
  1. Add `tests/platform/daemon/test_project_run_not_wired.py`. It asserts that after `build_daemon()` the `project_run` tool refuses as "not configured", so wiring it later fails a test and forces this gap to be closed.
  2. State the gap in the PR body ("nested project_run processes are keyed on the sub-mission; budget-stop kills miss them; HALT still kills them; production does not wire project_run").
  3. Before anyone wires it, make the engine reuse the enclosing key (`self._keys[sub_mid] = <parent key>` when `budget.current_task()` is set).

### 4. SHOULD-FIX: docs now contradict the code (S2/S3/S4/report changes)

The details are in "Stale docs" below.

- The two worst are `CLAUDE.md:154` and `CLAUDE.md:155`. Both still describe the engine check as report-only, and neither mentions that `sandbox_test_run` now refuses on any engine that is not verified rootless.
- `CLAUDE.md:148` ("2 refused") now conflicts with `report`'s exit 2 ("no mission record yet").
- CLAUDE.md edits need a Council ruling.

### 5. NIT: S2 treats "cannot tell docker-group membership" (`None`) as not-member

- `sandbox/__init__.py:205-213`. The endpoint probe still decides, which is acceptable.
- Add a comment saying this is deliberate, or surface `None` in the refusal detail.

### 6. NIT: the S2 fingerprint does not include the engine socket's identity

- A different engine bound to the same `DOCKER_HOST`/`CONTAINER_HOST` socket path inside the 300 s TTL would inherit the cached ROOTLESS.
- Only a process that can already replace that socket could do it, so the risk is low.
- Fix: in `endpoint_fingerprint`, add `_file_identity(<unix socket path parsed from DOCKER_HOST / CONTAINER_HOST, else the default rootless socket>)`.

### 7. NIT: S1 leaves standalone-API containers without a reaper

- A hard-killed `api` process's still-running containers (label `jarvis.controller=proc-<pid>`) are never removed.
- Containers that started before the label existed are never reaped either.
- Fix: disclose it in `deploy/sandbox/README.md` (see Stale docs). Optionally, at daemon start, reap `proc-<pid>` labels whose pid is dead (start-token check).

### 8. NIT: AC7's host git is not hardened

- `run-acceptance.sh:145-149` runs `git add -A` as jarvis over model-written files without `isolation`'s `-c` hardening.
- Fix: add `-c core.hooksPath=/dev/null -c core.fsmonitor=false -c protocol.allow=never` and list-and-blank the filter drivers, or compute the stat through `jarvis_platform.workspace.isolation`. With the finding-1 fallback this mostly becomes moot.

### 9. NIT: code text that is now stale

- `daemon/daemon.py:239-240` (`_sandbox_engine`: "it blocks nothing") and `sandbox/__init__.py:283` ("a report, not a control"): add "(tier-1 `sandbox_test_run` has its own gate: `verify_runner_rootless`)".
- `daemon/intake.py:39` USAGE: `report <id>` becomes `report <id> [--verify] [--report FILE] [--out FILE]`.

### 10. NIT: `morning.main` ignores `--report` without `--verify`

- `morning.py:915-916,942`. Same class as N5.
- Fix: refuse with 64 (`opts.get("report") and not opts["verify"]`).

### 11. NIT: `forget_if_done` drops the in-memory entry but not the POSIX ledger line

- Each scope-close git leaves a ledger line until compaction. This is harmless, because start tokens prevent killing a reused pid.
- Mention it in the procs docstring.

---

## Stale docs (exact proposed replacements; CLAUDE.md text needs a Council ruling, so it is text only)

### CLAUDE.md

**Line 72**. Current: `python -m jarvis_platform report <id>    # the Morning Report (Markdown) for one task`

Replace with these two lines:
```
python -m jarvis_platform report <id> [--verify] [--report FILE] [--out FILE]
                                         # the Morning Report for one task from JARVIS_DATA; exit 0 ok, 1 MISMATCH or unknown task, 2 no mission record yet (e.g. QUEUED), 64 usage
```

**Line 74** (Council-approved; still true for `--verify`, but incomplete). Replace with:
```
                                         # exit 0 match, 1 MISMATCH (including a missing saved report), 64 usage (including --out with --verify) or unreadable --report file
```

**Line 148** (Council-approved). Replace the sentence "Platform exit codes are 0 ok, 1 failed, 2 refused, 3 halted, 64 usage and 78 configuration." with:

"Platform exit codes are 0 ok, 1 failed, 2 refused, 3 halted, 64 usage and 78 configuration, except `report`, which returns the report module's codes (0 ok, 1 MISMATCH or unknown task, 2 no mission record yet, 64 usage) and accepts `--verify`, `--report FILE` and `--out FILE`."

After "...changes nothing when the audit row cannot be written.", insert:

"A limit above its configured ceiling is accepted but clamped; `submit` says so on stderr and the task view shows it in `budget_notes`."

**Line 149** (Morning Report). After "...a missing saved report is itself a mismatch.", insert:

"`--out` and `--verify` are exclusive (exit 64); an unreadable `--report` or unwritable `--out` is exit 64; rendering a task with no mission record is exit 2. The `python -m jarvis_platform report <id>` verb takes the same flags except `--data-dir`, and reads `JARVIS_DATA` with `core.bootstrap`'s audit DB."

**Line 150** (Council-approved; true but incomplete). Append:

"On POSIX the only other approval source is a root-edited `/etc/jarvis/approved_repos.json` (`{"repos": ["/abs/path"]}`). It counts only as a regular file, `root:root`, mode `0644`, one link, in root-owned directories the daemon cannot write (groups and ACLs included). An unsafe or invalid file approves nothing and is reported. `<JARVIS_DATA>/approved_repos.json` is ignored on POSIX, and `python -m jarvis_platform.workspace.approved_repos add|remove` refuses there; on Windows that data file remains the ADVISORY development registry. `approved_repos check <path>` prints `approved: <path>` and exits 0, otherwise it prints the reason and exits 2."

**Line 151** (Repository isolation). Append:

"Scope-close git processes are HALT-checked and registered with the process registry. After a HALT no scope-close git starts: the diff is recorded as `not captured: system halted` (or, if capture finished first, the release as skipped or interrupted), and the worktree is kept for the operator to remove after HALT is cleared (`git -C <repo> worktree remove --force <path>; git -C <repo> worktree prune`)."

**Line 152** (Budgets). Replace "`submit --max-minutes/--max-cost/--max-steps` set a task's own limits within those ceilings." with:

"`submit --max-minutes/--max-cost/--max-steps` set a task's own limits; a value above its ceiling is clamped to it, and `submit` and the task view say so. A budget row is bound to its queue row (`created_at`): after a queue reset a reused id is refused."

**Line 154** (Sandboxed test-run class). Replace "The same argv with no sandbox runner is DENIED." with:

"The same argv with no sandbox runner is DENIED. `sandbox_test_run` also refuses, before anything starts, unless `jarvis_platform.sandbox.verify_runner_rootless` reports `ROOTLESS` for the endpoint the runner will use (Council COUNCIL-m1-safety-r1 S2). `ADVISORY`, `UNVERIFIED`, `NO_ENGINE` and a failed check all refuse; a positive answer is cached per endpoint for at most 300 s."

**Line 155** (Rootful engine; its second half is Council-approved). Replace "It is a report, not a control." with:

"It is a report, not a control, with one exception: tier-1 `sandbox_test_run` requires a verified rootless engine (see the test-run class above). Neither changes the kernel's `ENFORCED` labels."

**Line 157** (Halt; Council-approved last sentence kept). Insert before "Label: best-effort":

"Only the queue-owning daemon (`JarvisDaemon.start()`) configures the process ledger and removes leftover containers, and only those labelled `jarvis.controller=daemon`; a standalone `api` process reaps nothing and keeps no ledger."

### 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md

**Line 1057** (not in a sync block). Current: `>   This is a report, not a control.`

Replace with: `>   This is a report, not a control, except that tier-1 `sandbox_test_run` refuses unless the runner's engine is verified rootless (Council COUNCIL-m1-safety-r1 S2).`

### deploy/nightshift/OWNER-CHECKLIST.md

**After line 179** (step 7), add:

"Do not use `approved_repos add` on the host: it refuses on POSIX. The only other approval source is a root-edited `/etc/jarvis/approved_repos.json` (root:root 0644, root-owned directories); a daemon-writable `<JARVIS_DATA>/approved_repos.json` is ignored."

**After line 92** (step 4 engine check), add:

"Anything other than `ROOTLESS` also makes every tier-1 sandboxed test run refuse (Council S2)."

**After line 205** (step 9), add:

"After AC6 (and after any night that ends in a HALT) the task worktree under `/srv/jarvis/data/task_worktrees/<id>` is kept for you. Once HALT is cleared, remove it as root: `runuser -u jarvis -- git -C /srv/jarvis-repos/approved-repo worktree remove --force <path>` then `... worktree prune`."

Also add one sentence to step 11 pointing to that cleanup.

### deploy/sandbox/README.md

**Line 112**. Replace `--label jarvis.sandbox=1 --label jarvis.task=<task_id>` with `--label jarvis.sandbox=1 --label jarvis.task=<task_id> --label jarvis.controller=<daemon|proc-PID>`.

**Lines 135-137**. Replace "Daemon start: every container with `jarvis.sandbox=1` is removed (reaper for a crashed controller; assumes one daemon per engine)." with:

"Daemon start (the queue-owning daemon only): every container labelled `jarvis.sandbox=1` and `jarvis.controller=daemon` is removed (leftovers of a crashed daemon). Containers started by a standalone `api` process carry `jarvis.controller=proc-<pid>` and are never reaped by the daemon. One queue-owning daemon per engine (Council COUNCIL-m1-safety-r1 S1)."

**After line 50**, add:

"Separately, tier-1 `sandbox_test_run` refuses unless `jarvis_platform.sandbox.verify_runner_rootless(runner)` returns `ROOTLESS` for the endpoint that runner uses (Council S2)."

### deploy/nightshift/run-acceptance.sh (comment text, with finding 1)

- **Lines 25-29 and 223:** describe the fallback (branch tip plus saved patch when the worktree was released).

### deploy/nightshift/README.md

- No further staleness. The Council opening paragraph is accurate.

---

## Summary

- File: `D:\jarvis-work\m1\REVIEW-M1-fixes.md`
- VERDICT: **PASS-WITH-FIXES**
- BLOCKING:
  1. **Finding 1:** AC7's independent git cross-check (`run-acceptance.sh:139-141`) needs a live task worktree, but `_close_scope` releases it on every normal close (`isolation.py:803`; e2e asserts `released is True`). AC7, and so "AC1-AC7 ALL PASS", can never pass. Fall back to the branch tip plus the saved `_patches/<id>.patch` (`git apply --stat`), and add a test case for it.
- Before leaving draft: finding 2 (a Linux run showing the POSIX S4 and sample-path tests passed, not skipped); finding 3 (N1 disclosure plus a guard test); finding 4 (the stale docs above, with a Council ruling for CLAUDE.md); the PR-body items (Linux stack, the S2 Decision with the ENFORCED-label disclosure, NIT disclosures).
