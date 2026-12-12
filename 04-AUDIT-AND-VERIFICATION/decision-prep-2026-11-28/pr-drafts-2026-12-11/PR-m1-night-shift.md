**DRAFT - do not merge.** This PR is stacked on #84 (`bundle/platform`) and merges after it. Master stays untouched.

## Summary

This PR adds **M1 "Night Shift"**: the first version of JARVIS working unattended overnight on one approved repository, in a governed way. An operator submits a task. JARVIS works on it in an isolated git worktree, runs code and tests only inside a no-network container sandbox, and stops on HALT or when a budget runs out. In the morning it writes a verifiable Morning Report. M0 hardening items from the 2026-12-11 audit are also included.

The code was built as 10 work packages (WP-00a to WP-09) under owner Decisions 39 to 42. It was then taken through Opus reviews, fix rounds, integration, cross-wiring, host scripts and full Windows and Linux runs under Decisions 43 to 46. All of it is **implementation plus tests**. Nothing has run on the real Night Shift host yet. Unattended use requires real-host acceptance (AC1 to AC7) first.

Head: `integrate/m1-night-shift` at `ec1c093`. Base: `bundle/platform` (PR #84).

## Changes

All paths are relative to `01-CORE-ENGINE/` unless they start with `deploy/`, `CLAUDE.md`, `README.md` or `02-DOCUMENTATION/`. Each work-package branch went through one Opus review and one fix commit before integration (reviews: `D:\jarvis-work\m1\REVIEW-<wp>.md`, all **PASS-WITH-FIXES**; fixes: `FIX-<wp>.md`; independent check of the fixes: `SPOTCHECK-fixes.md`).

### M0 hardening
- **WP-00a `fix/p4-containment4-linux`** (`e2e2076`, `b8a579d`, fix `4df8364`): containment hook works on a clean Linux host. This is the same branch that the #84 update carries.
- **WP-00b `m0/test-parity`** (`307b22c`, fix `c89743b`):
  - clean-host collection with 0 errors when Pillow/cv2/numpy/playwright are absent (lazy imports; the affected sim scenarios and report test skip);
  - flaky timing tests fixed (a thread race on the shared F-115 latch; test-only fix);
  - `requirements-dev.txt` pinned.
- **WP-00c `m0/docs-quickwins`** (`7c5bdad`, `1c510c6`, `1c2d2eb`, fixes `f6092f1`, `875b14b`):
  - AUD-1211-009 (halt 500), -010 (autonomy 503), -017 (blockers shown), -019 (`core/plan_safety.py` type check, 6 lines, Decision 39), -020 and -022 (preflight waiver named in the audit row);
  - unit of record `deploy/systemd/jarvis-platform.service` with `RestartPreventExitStatus=2 3 64 78` (Decision 44); `jarvis.service` marked legacy.

### M1 Night Shift work packages
- **WP-02 task intake `m1/task-intake`** (`97d12cb`, fix `a63921d`):
  - queue columns repo/budget_json/actor; CLI `submit/list/cancel/report`; 4 `/api/tasks` routes; shared logic in `jarvis_platform/daemon/intake.py`;
  - `claim_next` claims only rows still QUEUED;
  - submit and cancel are audited first and refused if the audit write fails (503 when the audit store is None); submit is refused while halted.
- **WP-03 repo isolation `m1/repo-isolation`** (`f8497de`, fix `3034a25`):
  - each task runs in a linked worktree under `JARVIS_DATA/task_worktrees/` on branch `jarvis/night/<task>`;
  - inside a task, git is limited to status/log/diff/add/commit, and push is refused;
  - `original_fingerprint` (AC3) proves the original repo is unchanged.
- **WP-04 sandbox runner `m1/sandbox-runner`** (`0565cbe`, fix `100e11f`):
  - `jarvis_platform/sandbox/` (contract, DockerRunner, routing), `deploy/sandbox/Dockerfile` and README;
  - the container has no network, a read-only root, all capabilities dropped, `no-new-privileges` and pid/mem/cpu limits; the worktree is the only RW mount and `.git` is mounted read-only;
  - no engine, a stopped engine or a missing image means **refusal**, never a host fallback;
  - a rootful engine is reported ADVISORY (`engine_enforcement_report()`); rootless is the default (Decision 40);
  - `pytest.ini` gains one marker line (`requires_docker`; governed file).
- **WP-05 halt watcher `m1/halt-watcher`** (`cfaeeaa`, fix `7576e5e`):
  - a process registry plus a watcher that kills the task's process tree and containers on HALT;
  - timeouts kill grandchildren; the watcher fails closed;
  - uncontained `run_cmd` goes through `procs.run`, and if tracking cannot be set up nothing runs.
- **WP-06 BudgetGuard `m1/budget-guard`** (`4699c76`, fix `28f593b`):
  - `jarvis_platform/budget/` provides durable limits (minutes, retries, steps, tokens, USD) enforced outside the model;
  - defaults are 45 min / 2 retries / 50 steps / 100,000 tokens / $2.00, clamped by `JARVIS_BUDGET_MAX_*`;
  - a hit ends the task FAILED `BUDGET_EXCEEDED:<limit>`.
- **WP-07/08 evidence + Morning Report `m1/evidence-report`** (`35521c1`, fix `f4847ed`):
  - per-step evidence: correlation id, exit code, redacted 4 KB stdout/stderr tails, pytest counts;
  - the final diff is stored;
  - `python -m jarvis_platform.report <id> [--out] [--verify]` renders 10 sections and re-derives the VERIFIED lines;
  - secrets are redacted on every printed path.
- **WP-09 sandboxed test-run class `m1/sandboxed-tests`** (`4cdf9ae`, fix `1f14d29`):
  - new tool `sandbox_test_run` at tier 1, scope `proc.spawn.sandbox_test` (Decisions 41, 43);
  - allowlisted argv only (`python -m pytest`, `pytest`, `npm test`, `npm run test`, `go test`, `cargo test`), and only via the no-network container runner in the bound worktree;
  - the same argv outside the sandbox stays tier 3 and is DENIED;
  - an unbound worktree is refused. No kernel change.

### Integration (Phase 3, `RESULT-integ.md`)
- 10 `--no-ff` merges onto `integrate/m1-base-1210` (`b74ce9a`). Conflicts were resolved in `tests/platform/conftest.py`, `tests/platform/sim/test_sim_runall_p7.py`, `jarvis_platform/mission/engine.py` and `daemon/daemon.py`.
- One `run()` chain: budget hook (outermost) -> WP-03 task scope -> `_run()`. At the step boundary: set task -> **halt check** -> budget check -> dispatch.
- Integration fixes: `b1b74b7`, which is a no-behaviour change (procs resolves the sandbox module through `sys.modules`), and `9647154` and `44688d5`, which are test-only.

### Host scripts (Phase 5, `m1/host-scripts`, `d31a2fc`, `f6f3abe`, merged at `c488431`; `RESULT-host.md`)
- `deploy/wsl/New-JarvisKernelDistro.ps1` and `deploy/wsl/provision-jarvis-kernel.sh` (WSL2 `jarvis-kernel` distro; HALT always left in place).
- `deploy/nightshift/`:
  - rootless Docker install and `jarvis-rootless-docker.service`;
  - `build-sandbox-image.sh`, which refuses an unpinned base;
  - `run-acceptance.sh` (AC1 to AC7);
  - `nightshift-nightly.sh` with timer and service, enabled by no script;
  - `OWNER-CHECKLIST.md`.
- `tests/deploy_nightshift/test_nightshift_host_scripts.py` (53 tests).

### Phase 4 lanes (merged at `ec1c093`)
- **F1 wiring** (`f6426e5`, `RESULT-p4f1.md`): one task key in `jarvis_platform/task_wiring.py`, which is the queue task id or else the mission id.
  - Wired to that key: sandbox routing, `bound_task`, `procs.register(container_task=True)`, the budget kill through the real `procs.kill_task`, and the mission-end diff from `isolation.last_result()`.
  - The planner never receives `context["task"]`. `engine_enforcement_report()` is surfaced in status, `/api/state` and the audit row.
  - The end-to-end test `tests/platform/daemon/test_night_shift_e2e_m1.py` covers happy path, halt mid-run and budget mid-run.
- **F2 safety hardening** (`d782e86`, `RESULT-p4f2.md`):
  - approved-repo registry `jarvis_platform/workspace/approved_repos.py` (`JARVIS_APPROVED_REPOS` or `<JARVIS_DATA>/approved_repos.json`) with an always-deny list (JARVIS trees, HALT dir, homes, roots), checked at CLI, API and isolation;
  - copy cap of 50,000 files / 500 MiB;
  - `app_test`, `app_run` and `project_run` are sandbox-routed inside a task workspace;
  - extended host-side git hardening (filters, credential helpers, gpg, sshCommand, protocols, submodules).
- **F3 kernel deny** (`ca24a44`, `aacf8ab`, `RESULT-p4f3.md`). **Protected file `core/recovery_authorization.py` (+16/-1).**
  - Every unit whose base name, cut at the first `.`, `@` or `:`, is `jarvis` or starts with `jarvis-` is permanently FORBIDDEN for auto-recovery, regardless of `JARVIS_AUTORECOVER_SERVICES` (Decision 46; delimiter rule approved by the Council, ruling §1).
  - The rule also applies through `from_config` and `PersistentRecoveryAuthorizer`.
  - Sim F17 now needs a real `pytest X.Y` version line.
- **F4 test infra + docs** (`51f9250`, `RESULT-p4f4.md`):
  - Night Shift sections in `CLAUDE.md` and `README.md`;
  - `HARDWARE_RUNBOOK.md` Stage 4 and Stage 9 notes (no command or DEPLOY-SYNC block touched);
  - `NOT_DONE_YET.md` addendum (record only);
  - `deploy/systemd/README.md` and `deploy/sandbox/README.md` notes.

Protected or governed files touched in this PR:
- `core/recovery_authorization.py` (Decision 46);
- `core/plan_safety.py` (6 lines, AUD-1211-019, Decision 39);
- `pytest.ini` (+1 marker);
- `CLAUDE.md` (+114/-19);
- `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` and `NOT_DONE_YET.md`.

Size of the M1 work alone: `git diff --shortstat b74ce9a ec1c093` = 137 files, +22,459 / -369 (49 commits).

## Evidence

### Full suites at `ec1c093`
- **Windows: 4,615 passed, 0 failed, 84 skipped** (plus 5 xfailed and 25 deselected).
  - The run was split into 21 chunks (`Run-P6WindowsChunked.ps1`) to avoid the out-of-memory kill that stopped the first, unchunked attempt.
  - Per-chunk results: `D:\jarvis-work\m1\logs\p6w\SUMMARY.txt`, started 2026-12-11T10:54:36.
  - The chunks sum exactly: kernel 2,682 passed / 48 skipped / 5 xfailed; capabilities 316 / 6; platform tools1 465 / 10; and so on.
- **Linux: 4,485 passed, 4 failed, 187 skipped** (plus 2 xfailed and 25 deselected, 1,109.93 s).
  - Clean Ubuntu 24.04.5 clone, Python 3.12.3, pytest 9.1.1, venv runner; clone deleted afterwards.
  - Log: `D:\jarvis-work\linux-runs\p6-linux-ec1c093-b\out\integ-full.txt`, sha256 `86836d11...a56a9`, listed in `SHA256SUMS.txt` with the driver tree line `ec1c0939f997dfe28f7640d5120cba112f8b05dd`.
  - All 4 failures are Linux containment `RLIMIT_NPROC` starvation (`RuntimeError: can't start new thread` / `BlockingIOError: [Errno 11]`):
    - `tests/platform/tools1/test_containment_fixreview_p4.py::test_helper_threads_never_open_a_write_outside_the_run_dir`
    - `tests/platform/tools1/test_containment_fixreview_p4.py::test_helper_threads_never_start_a_child_process`
    - `tests/platform/tools1/test_containment_p4.py::test_whole_child_tree_killed_on_timeout`
    - `tests/platform/tools1/test_containment_review5_p4.py::test_r1_allowlisted_stdlib_work_still_runs`
  - **The separate stacked follow-up `m1/nproc-linux-fix` fixes them.** At its tree `2be407b`, the full Linux suite has 4,497 passed, 0 failed, 187 skipped (`D:\jarvis-work\linux-runs\p6-linux-nproc-fix3\out\fix2-full.txt`). See that PR.

### Full suites on the combined stack (later commits of this stack)
- **Linux at `m1/review-fixes` `5d5a40d` (top of the stack, PR 6): 4,573 passed, 0 failed, 187 skipped** (plus 2 xfailed and 25 deselected, 1,313.27 s). Clean Ubuntu 24.04.5 clone, unprivileged user, clone deleted. Log `D:\jarvis-work\linux-runs\m1-revfix-5d5a40d\out\revfix-full.txt`, sha256 `67c2234d...7a27a`, hash-verified.
- **Windows at `m1/host-pins` `45430f1`:** full chunked run, all 21 chunks rc=0, 0 failed (`D:\jarvis-work\m1\logs\stack-tip-45430f1\SUMMARY.txt`).
- **Windows full run at `5d5a40d`: NOT DONE.** The full chunked run on `4c1ad15` was stopped by the system for low memory after all chunks so far were green; only targeted Windows runs exist on `451ae27`/`5d5a40d` (see the `m1/review-fixes` PR).

### Acceptance tests (Windows, hermetic, [TEST-WAIVER] where noted)
- **AC3** repo isolation passes [TEST-WAIVER emulated B6]: the original repo fingerprint is unchanged, the commit lands only on `jarvis/night/t1`, and no hook runs; a control test proves the hooks fire without hardening (RESULT-wp03).
- **AC5** BudgetGuard passes for all 5 limits (RESULT-wp06).
- **AC6** halt passes on Windows: after trip, child and grandchild are gone in about 1 s, the daemon keeps running, the queue item is INTERRUPTED and one audit row is written (RESULT-wp05). POSIX-only variants are skipped on Windows.
- **AC7** report verify passes, including the tamper, forced-FAILED and redaction cases (RESULT-wp0708).
- **WP-09** cases (a) to (f) pass against the real MissionRunner **with a fake runner only** (RESULT-wp09).
- **End-to-end** `test_night_shift_e2e_m1.py` (RESULT-p4f1 §5) uses the real `build_daemon()`, API, queue, engine, MissionRunner, kernel gates and git, and passes the happy path, halt mid-run and budget mid-run cases. **[TEST-WAIVER]** It uses the `b6_binding` fixture, a sim preflight and a fake `SandboxRunner`: **no container was started, so container isolation is not proven by this test.**

### Branch and integration runs
- Per-merge targeted runs are in `RESULT-integ.md` §4 (final tip `484ce96`: 989 passed / 17 skipped / 3 deselected on the platform dirs, 120 passed on the kernel files touched). Logs: `D:\jarvis-work\m1\pt\integ\log-*.txt`.
- Phase 4 lane runs:
  - F2: 747 passed / 12 skipped, plus 418 passed / 10 skipped;
  - F3: 643 passed / 6 skipped on the kernel recovery files, plus 71 passed on sim;
  - F4: 120 passed / 1 skipped;
  - F1: 190 passed, plus 117 passed after its last fixes.
- Host scripts: 53 passed (`tests/deploy_nightshift`). Every script and unit is **UNVERIFIED-ON-HOST**; only dry runs, refusals and `bash -n` were executed.

### Reviews
- 10 Opus branch reviews: all PASS-WITH-FIXES; the blocking items (WP-09 unbound fallback, WP-07/08 secret leak, WP-02 audit-None, WP-04 F1 to F4) were fixed and confirmed in `SPOTCHECK-fixes.md`.
- **Opus integration reviews of `ec1c093`** (Council 8b). Two independent, read-only Opus reviews of `git diff b74ce9a ec1c093` (137 files), 2026-12-11. Neither reviewer ran the test suite.
  - **Safety and wiring** (`D:\jarvis-work\m1\REVIEW-M1-integration-safety.md`): **PASS-WITH-FIXES, no BLOCKING finding.** "No gate is weakened on the production path, no scope is widened beyond Decisions 41/43, no step can choose a binary or a mount, and no path reports a sandboxed or test success without the runner's attestation." Kernel diff confirmed to be two files only (`core/recovery_authorization.py`, Decision 46; `core/plan_safety.py`, a tightening). SHOULD-FIX:
    - S1: the standalone `api` process calls `build_daemon()`, which reaps every `jarvis.sandbox=1` container and shares the daemon's process ledger;
    - S2 (owner decision): a rootful or unverified engine is reported ADVISORY but changes nothing; tier-1 `sandbox_test_run` still runs, and the kernel's ENFORCED labels are not downgraded;
    - S3 (owner decision): host git (diff capture, worktree removal) still starts after a HALT when the task scope closes;
    - S4: `<JARVIS_DATA>/approved_repos.json` is writable by the daemon itself (self-approval of repositories);
    - S5: this tip is red on Linux without `m1/nproc-linux-fix`; the body must name the stack (done above).
    - NITs N1-N9 (among them N1 nested `project_run` budget/process key, latent; N6 `jarvis_platform` with an underscore is not denied, matching the Council text; N7 one kernel-test timing bound in `tests/test_f108_proposal.py` relaxed from `< 0.5 s` to `< 10 s`).
  - **Features, tests and docs** (`D:\jarvis-work\m1\REVIEW-M1-integration-features.md`): **PASS-WITH-FIXES, 2 BLOCKING (host-side layer only, not kernel).** "The draft PR may open, listing B1 and B2 as open BLOCKING items. It must not leave draft, and no host run should start, before both are fixed."
    - B1: the documented repository location `/srv/jarvis/data/repos/<name>` is always denied by `approved_repos` (inside `JARVIS_HOME`/`JARVIS_DATA`; probe confirmed), nothing documents how to approve a repository, and the unit's `ReadWritePaths` leave no allowed writable location;
    - B2: `lib-nightshift.sh` `ns_submit` reads the task id from merged stdout+stderr; with `PYTHONUNBUFFERED=1` a queued task is logged SUBMIT-REFUSED and runs untracked;
    - SHOULD-FIX S1-S8 (Linux red at this tip; stale CLAUDE.md lines; `report` verb data path and exit codes; API contract lacks `/api/tasks`; unredacted printed reasons; AC7 proves self-consistency only; AC4/AC5 can pass for the wrong reason; host-script tests miss B1/B2) and NITs N1-N8.
  - **Status of these findings:** none is fixed on this branch. They are addressed on the stacked draft `m1/review-fixes` (PR 6 in this stack, `5d5a40d`, base `m1/host-pins`), which carries the integration review fixes, under Council rulings `COUNCIL-m1-hostfix-r1` and `COUNCIL-m1-safety-r1`; see that PR. Until it lands, B1 and B2 stay **open BLOCKING** for this PR: it must not leave draft, and no host run (OWNER-CHECKLIST steps 7-11) may start.

## Known gaps / UNVERIFIED items
- **No real container engine has been used.** Every `requires_docker` test, including the 17 §7.2 container tests, was skipped. Sandbox isolation, `--pids-limit` and the image build are unproven. On this laptop every sandbox-routed step is refused (fail closed) until the engine exists.
- **Decision 44 unit vs rootless engine (High, suspected; Council §3 c, linked to AUD-1211-007).** The unit's `NoNewPrivileges`, `RestrictNamespaces` and `ProtectHome` will very likely stop an engine that the daemon launches. The separate `jarvis-rootless-docker.service` addresses this in design but is untested. Unattended activation is blocked while the engine is unavailable, advisory or unverified.
- **Not deployable yet.** B6 enrollment (runbook Stage 5b) and F-093/F-094 block the daemon on the host. Verified governance-state isolation and the F-094 sweep proof are prerequisites for unattended nights (Council §6).
- **No production tier-3 approver** exists. Only the narrow sandbox-only test class is pre-authorized (Decisions 41, 43); every other tier-3 step stays denied (AUD-1211-013 candidate).
- Residual items, verified only as app-level, best-effort controls:
  - threads started without a copied context see no task, so workspace tools fall back to the global workspace (AUD-1211-005 candidate);
  - `approved_repos.json` lives in daemon-writable `JARVIS_DATA` (the env-var source is stronger when the env file is root-owned);
  - git driver config is read just before each command;
  - isolation still runs git (diff capture, worktree removal) after a halt; this needs a decision;
  - after a halt kills a step, the planner is asked for one revision before the next boundary sees the halt.
- Linux/container lifecycle (HALT, timeout and controller death on the deployment layout) is unverified (AUD-1211-006 candidate). The controller-death test is Windows-only.
- Budget metering covers only the planner provider. The watchdog is an in-daemon thread (best effort). Set a spend cap on the API key as well.
- WP-06 `_stop` rewrites the mission reason without write-time redaction (report-side redaction still applies). Audit OUTCOME rows still hold unredacted stdout. The missions DB has no hash chain.
- `procs` has no unregister: one entry stays per task until `kill_task`/`kill_all`. The standalone `api` verb starts no halt watcher. The frozen `tier3/ops/infrastructure.py` still calls `subprocess.run` directly.
- HTTPS `git push` no longer has credentials (helpers off); LFS filters are off; submodules are ignored by status/diff.
- `CLAUDE.md` still has **4 `<!-- LEAD: adjust ... -->` comments** describing the state at `c488431` (registry, preflight engine check, wiring status, task key). They need updating to the merged state before this PR leaves draft. (They are removed, with Council-ruled text, in `48eaeb3` on the stacked `m1/review-fixes`.)
- Finding candidates (not new code): `core/f108_clock.py` two-step latch race (Low, deferred), and Linux containment reading all of `/usr` (Low). See Council `COUNCIL-open-items-pr-decisions-r1` §3.
- pytest on the test host is 9.1.1 (the pin is 9.2.0). The sim report file under `jarvis_platform/sim/` is stale (flagged in CLAUDE.md and README).
- Linux 4 failures at `ec1c093`: see Evidence. They are fixed only in the stacked follow-up.

## Stack / merge order
1. #83 (`bundle/killswitch-b6`), then **#84** (`bundle/platform`, with its 2026-12-11 update).
2. **This PR**: `integrate/m1-night-shift` (`ec1c093`), base `bundle/platform`.
3. `m1/pin-sandbox-base` (`4e2e808`): base image digest pin.
4. `m1/nproc-linux-fix` (`62e6fc1`): Linux `RLIMIT_NPROC` fix for the 4 Linux failures.
5. `m1/host-pins` (`45430f1`): hash-locked host venv and sandbox requirements, and `CLAUDE.md:153`.
6. `m1/review-fixes` (`5d5a40d`): fixes for the Opus integration review findings (features B1/B2 BLOCKING, safety S1-S4) under Council `COUNCIL-m1-hostfix-r1`, `COUNCIL-m1-safety-r1` and `COUNCIL-claudemd-m1fix-r1`. This PR must not leave draft without it.

Reviewer notes on the diff:
- `integrate/m1-night-shift` was built on `integrate/m1-base-1210` (`b74ce9a`), which is master plus all 8 combined PRs (#80 to #87) and the #84 follow-ups. Against `bundle/platform`, the GitHub diff therefore **also shows the content of #80, #81, #82, #83, #85, #86 and #87** (268 files / 192 commits in total, against 137 files / 49 commits of M1 work). To review only M1, use `git diff b74ce9a ec1c093`.
- `bundle/platform` is now at the #84 update `c3ad34b`, which is not an ancestor of this branch (this branch contains the earlier #84 head `3b2c206`). The `tests/platform/conftest.py` text in `c3ad34b` was made byte-identical to this branch, and local `git merge-tree --write-tree origin/bundle/platform integrate/m1-night-shift` (git 2.53) is clean (rc=0, no conflict). **However, GitHub reports this PR as CONFLICTING (`mergeStateStatus: DIRTY`)** at publication time. The two branches have three merge bases (`4df8364`, `d795003`, `ed1e487`, a criss-cross history), so GitHub's merge computation can differ from the local one. Not resolved in this push; a mechanical resolution (or a merge of `bundle/platform` into this branch) will be needed before it can merge.

## Owner decision records carried (verbatim from OWNER-DECISIONS-2026-12-10.md)
**Decision 41 (2026-12-10): D-C sandboxed unattended test runs**
APPROVE a narrow pre-authorized class: allowlisted test commands (e.g. python -m pytest) may run unattended ONLY inside the no-network container sandbox; the same command outside the sandbox stays tier 3 and DENIED, with a test proving it. Every PR touching this carries this decision record.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

**Decision 43 (2026-12-10): sandbox_test_run tier**
APPROVE WP-09 as built: the sandbox-only test action `sandbox_test_run` is registered at tier 1 (unattended at APPROVE_TO_ACT) and the scope `proc.spawn.sandbox_test` is added to DAEMON_SCOPES. No kernel change. Its safety rests on the sandbox being real (no network, worktree mount only); the tool refuses when no sandbox runner exists.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

**Decision 44 (2026-12-10): unit of record (accepted with the approved execution plan)**
The root `deploy/systemd/jarvis-platform.service` is the unit of record, with `RestartPreventExitStatus=2 3` (no restart after a refusal or halt). The runbook points at it; `jarvis.service` is marked legacy.
Decided by: Aditya (owner) 2026-12-10. Second-person check: pending (Javed)

**Decision 46 (2026-12-11): JARVIS units on the permanent recovery deny list** (protected file `core/recovery_authorization.py`)
APPROVE fixing the confirmed gap in core/recovery_authorization.py: any unit named `jarvis` or `jarvis-*` (incl. templated `jarvis-*@*`) is permanently denied for auto-recovery, regardless of JARVIS_AUTORECOVER_SERVICES, with tests (jarvis-platform.service and jarvis-interlock.service currently come back AUTO_APPROVED if pre-authorized). Protected-file change; PR carries this record.
Decided by: Aditya (owner) 2026-12-11. Second-person check: pending (Javed)

Council ruling on the delimiter (`COUNCIL-open-items-pr-decisions-r1` §1, APPROVE): permanently deny unattended auto-recovery for any unit whose base name, taken before the first `.`, `@`, or `:`, is `jarvis` or begins with `jarvis-`. Conditions: reserve these names for JARVIS, record the delimiter rule in the protected-file PR, and retain regression coverage for a timer, a templated unit, and an unrelated allowlisted unit. Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed).

**Merge-base repair (Council COUNCIL-pr89-conflict-r1, option b):** added one tree-identical merge commit `777891c` (parents `ec1c093`, `c3ad34b`; tree `65f5cb95776ca109f1db9e89bd61260ef82213b2` = `ec1c093`'s tree, no content change), pushed as a normal fast-forward. After the push GitHub reports #89 `MERGEABLE` (was `CONFLICTING`/`DIRTY`); #90-#93 remain `MERGEABLE` (status `UNSTABLE` = checks, not conflicts). The M1-only review comparison stays `git diff b74ce9a ec1c093`.

## Decision
Open one stacked draft, “M1 Night Shift,” from `integrate/m1-night-shift` (`ec1c093`) after #84. Aditya authorized Decisions 39–46.
The stack adds task intake, repo isolation, an approved-repo registry and git hardening, sandbox routing and tests, halt watching, BudgetGuard, evidence and Morning Reports, host scripts, integration wiring, and the permanent JARVIS-unit recovery deny.
Allowlisted test commands may run unattended only via the no-network sandbox at APPROVE_TO_ACT. The same command outside it remains tier 3 and denied unattended. Keep `jarvis-platform.service` as the unit of record.
Evidence at `ec1c093`: Windows 4,615 passed, 0 failed, 84 skipped. Linux 4,485 passed, 4 failed, 187 skipped. The failures are addressed by the separate NPROC follow-up.
Conditions: Link that follow-up and attach full green Windows and Linux evidence for the reviewed combined tip and the Opus integration reviews. Require real-host acceptance before unattended use. Keep draft, stacked after #84. No merge or master change.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
