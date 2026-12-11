# FINDINGS — audit 2026-12-11 (local IDs; NOT registered in FINDINGS.md: registering any of them is Aditya's decision)

**Confidence**
- **CONFIRMED-E2**: reproduced by a command in this audit; evidence ID in `COMMAND-LOG.md`.
- **CONFIRMED-E1**: clearly visible in code; file:line given, mostly from agent reports and spot-checked (V1–V9).
- **SUSPECTED**: plausible from code, not reproduced.
- **UNVERIFIED**: needs a host or condition not available here.

**Trees:** S = master `aec1c87`; P8 = 8 PRs (`merge8`); P = 8 PRs + #84 local fixes (`merge12`). Paths are relative to `01-CORE-ENGINE/`.

**Fields per finding:** ID · priority/severity · location · evidence · reproduce · expected · actual · impact · fix · prerequisites.

---

## A. Critical blockers

**AUD-1211-001: The production daemon cannot start on Windows** (CONFIRMED-E2)
- **Priority / severity:** P0 · Critical (for the "JARVIS on my Windows laptop" goal).
- **Location:** `core/bootstrap.py:180-239` (Runtime builds KillSwitch with B6 binding); `security/exec_verify.py:46-48`; `core/safety_binding.py` (P8/P).
- **Evidence:** R2a lists 7 blockers, including "Linux descriptor and mount checks unavailable" and FD_EXEC_UNAVAILABLE. R2b: `python -m jarvis_platform once` returns exit 3, "kill switch is halted". R4 (P8): even with the sim waiver, the daemon is halted at build. Full suite on P8: 80 failed and 29 errors from the same latch.
- **Reproduce:** In merge8 or merge12 with a scratch JARVIS_* env (recipe in agent-2 §8), run `python -m core.bootstrap preflight`, then `python -m jarvis_platform once`.
- **Expected:** The daemon starts on the target laptop, or the product states plainly that it needs a Linux host.
- **Actual:** It refuses by design. The kernel requires a Linux host with root-owned files and POSIX fd checks.
- **Impact:** Nothing in the Night Shift loop can run in production on this laptop.
- **Fix:** Decide the host. Recommended: kernel and daemon run in WSL2 (Decisions 33/34 already point there), with a Windows UI or CLI that talks to it. The alternative, a Windows-native safety binding, is a large new design.
- **Prerequisites:** AUD-1211-002 (virtualization on); owner host decision.

**AUD-1211-002: No Linux runtime host is available on the laptop** (CONFIRMED-E2)
- **Priority / severity:** P0 · Critical (environment).
- **Location:** Host configuration.
- **Evidence:** W1: `wsl -d Ubuntu-24.04` fails with "WSL2 is unable to start since virtualization is not enabled" (HCS_E_HYPERV_NOT_INSTALLED). Docker is absent (Phase 0).
- **Reproduce:** `wsl -d Ubuntu-24.04 -- uname -a`.
- **Expected:** WSL2 starts (target of Decisions 33/34; jarvis-kernel distro planned).
- **Actual:** WSL2 doesn't start, so there is no container runtime either.
- **Impact:** L1 (production daemon), L3 (container sandbox) and the B6 durable halt can't be exercised on the laptop. The VirtualBox clone runner works for tests only.
- **Fix:** The owner adds the hypervisor second boot entry (WSL2-KERNEL-DESIGN-1210.md §4), or decides on a separate Linux box. Then install Docker or Podman inside WSL2.
- **Prerequisites:** Owner action. This conflicts with VirtualBox when Hyper-V is on, hence the second boot entry.

**AUD-1211-003: No way to submit a task to the daemon** (CONFIRMED-E2/E1)
- **Priority / severity:** P0 · Critical (vision AC1/NS1).
- **Location:** `jarvis_platform/daemon/queue.py:57` `enqueue`. Only caller: `jarvis_platform/sim/scenarios.py:511` (V3). `__main__.py` verbs are `daemon|status|once|api` only.
- **Evidence:** V3; R3.6: POST `/api/tasks` returns 404. `/api/chat` runs a mission inside the HTTP request and bypasses the queue (agent-2 D2).
- **Reproduce:** `python -m jarvis_platform` usage; POST `/api/tasks`.
- **Expected:** A `submit "<task>" --repo <path>` verb or API route feeding the durable queue.
- **Actual:** None.
- **Impact:** Night Shift's first step (NS1) can't happen without code.
- **Fix:** Add a CLI `submit/list/cancel/report` and API routes that call `MissionQueue.enqueue`, with the actor recorded in the audit log.
- **Prerequisites:** None.

**AUD-1211-004: Preflight may never reach GO on a correctly built host; required env vars are undocumented** (SUSPECTED / CONFIRMED-E1 for the docs part)
- **Priority / severity:** P1 · High.
- **Location:** `core/bootstrap.py` preflight (data_writable vs ScopeGuard enforcement check, agent-1 D1); `bootstrap.py:41-42,116-123` require `JARVIS_CODEX_BIN` and `JARVIS_SYSTEMCTL_BIN`, which neither CLAUDE.md nor the runbook env sets (agent-5).
- **Evidence:** agent-1 D1: the only test reaching go=True mocks both checks (`tests/test_bootstrap.py:54-75`). agent-5 §1.
- **Reproduce:** On a provisioned Linux host, run `python -m core.bootstrap preflight`.
- **Expected:** GO.
- **Actual:** UNVERIFIED (no host).
- **Impact:** Could block the first Linux deployment after AUD-1211-001/002 are solved.
- **Fix:** Separate the state data dir from ScopeGuard-protected paths. Document both executable bindings, and make them optional when Codex/systemctl are not used.
- **Prerequisites:** A Linux host (AUD-1211-002).

**AUD-1211-005: No repo isolation: unattended JARVIS commits on the original repository's branch** (CONFIRMED-E2)
- **Priority / severity:** P0 · Critical (vision AC3, L2).
- **Location:** `jarvis_platform/tools/terminal.py:39-42` (git add/commit = tier 2); `tools/_common.py:41-47` (single workspace root).
- **Evidence:** M12-AC3b: at ACT_AND_REPORT, tier-2 `git commit` moved the workspace repo's master from `c51323a` to `f279d7f`, and the mission ended DONE.
- **Reproduce:** `D:\jarvis-work\audit-1211\data\r4b.py <dir> ac3b` (TEST-WAIVER).
- **Expected:** Work happens on an isolated copy or a dedicated branch; the original tree is unchanged.
- **Actual:** JARVIS writes to the user's branch directly.
- **Impact:** The core Night Shift promise ("your working tree is protected") is not met.
- **Fix:** WP-L2: per-task `git worktree add` on a `jarvis/night/<task-id>` branch outside the user's tree; tools confined to it; diff captured at the end; an AC3 test proves the original HEAD, index and files are unchanged.
- **Prerequisites:** AUD-1211-003.

**AUD-1211-006: Halt does not stop running child processes; timeouts kill only the direct child** (CONFIRMED-E2 on Windows / CONFIRMED-E1 POSIX)
- **Priority / severity:** P0 · Critical (AC6, L5).
- **Location:** `tools/_common.py:139,147-167` (setsid; `subprocess.run(timeout)`); `mission/engine.py:272-274` (halt checked between steps only); merge12 `tools/app_builder.py:104-130` (Job Object closed only at daemon exit).
- **Evidence:** M12-R6b: child on :8799 listening before the trip, and still listening after trip + tick with the daemon running; gone only after the daemon exited. agent-4 S-4.
- **Reproduce:** `r4b.py <dir> r6` (TEST-WAIVER, SIMULATED approver).
- **Expected:** Trip terminates all covered work, including children, and survives controller failure.
- **Actual:** New work stops; existing children continue.
- **Impact:** An overnight runaway process can't be stopped by HALT.
- **Fix:** Track every spawned process in a job/cgroup per task. On trip, kill the tree (Job Object terminate on Windows; cgroup/killpg on Linux; container stop for L3). Make the halt watcher run outside the step loop. Add tests.
- **Prerequisites:** L3 container design (a container stop is the simplest tree kill).

**AUD-1211-007: No execution sandbox** (CONFIRMED-E1/E2)
- **Priority / severity:** P0 · Critical (AC2, AC4, L3, P6).
- **Location:** `tools/_common.py:97` ("NOT A FULL SANDBOX"); merge12 containment labels itself "best-effort, NOT a security sandbox" (M12-R6).
- **Evidence:** V2, M12-R6, agent-4 S-2 (model-written code runs as the daemon user with network).
- **Reproduce:** Read the code; R6 output.
- **Expected:** Container with explicit mounts, no network by default, resource limits.
- **Actual:** In-process best effort only.
- **Impact:** Night Shift can't honestly claim isolation (vision §11.2 "never advertise app-level as OS-enforced").
- **Fix:** WP-L3: Docker/Podman runner (rootless where possible) with read-only base mounts, a writable worktree mount only, `--network none` default, CPU/mem/pids limits; run the §7.2 validation list as tests.
- **Prerequisites:** AUD-1211-002 (Docker on WSL2).

**AUD-1211-008: No BudgetGuard and no token/cost capture** (CONFIRMED-E1)
- **Priority / severity:** P0 · Critical (AC5, L4, G7, R4).
- **Location:** No code (V8). `planner/providers.py` has 0 references to `usage` (V4).
- **Evidence:** V4, V8. Only fragments exist: per-command timeout ≤120 s, 2 re-plans, plan caps (P6.1).
- **Reproduce:** Search the tree.
- **Expected:** An external controller enforcing wall-clock, retries, steps and tokens/cost, killing at the limit, with usage recorded from day 1.
- **Actual:** None.
- **Impact:** Unbounded spend or time is possible, against vision principle P8.
- **Fix:** WP-L4: BudgetGuard as a separate supervisor process (not the model), with a per-task budget record in SQLite, enforced at dispatch and by a watchdog. Wrap the provider to record `usage` per call.
- **Prerequisites:** AUD-1211-006 (kill mechanism).

**AUD-1211-011: No Morning Report** (CONFIRMED-E1)
- **Priority / severity:** P0 · Critical (AC7, L6, MR1–MR10, PH1.9).
- **Location:** No code (V8). Data sources: `core/audit_log.py`, `mission/engine.py` mission_steps.
- **Evidence:** V8. M12-R4 shows the audit log holds returncode and stdout for successes. Failed steps keep only reason text (agent-2 D10). There is no step↔audit correlation id.
- **Expected:** A generated report built from records.
- **Actual:** None.
- **Impact:** The primary customer-facing artifact is missing.
- **Fix:** WP-L6: store a correlation id on mission_steps; keep stdout/stderr tails and exit codes for failures too; capture the git diff at the end; render a Markdown report with VERIFIED vs MODEL-EXPLAINED sections; add a test that compares the report against the records.
- **Prerequisites:** AUD-1211-005 (diff source).

**AUD-1211-013: No approver wired, so every tier-3 action (including running tests) is refused** (CONFIRMED-E2)
- **Priority / severity:** P1 · High.
- **Location:** `__main__.py:126-127`; `mission/engine.py:35,341-346`; broker only on branch `feat/f102-approval-broker` 4b7f57f.
- **Evidence:** M12-R4: `python -m pytest` DENIED. R3.7: POST `/api/approvals/x` returns 409.
- **Expected:** The user can approve, or pre-approve per policy, specific test runs.
- **Actual:** Fail-closed. Correct, but the main use case ("run approved tests") can't run.
- **Impact:** Blocks Night Shift use cases 1, 2 and 6.
- **Fix:** Either reclassify "run tests inside the L3 sandbox" as a policy-approved, pre-authorized action (owner decision; it's safe only once L3 exists), or finish F-102 (broker + decision verb). The first is recommended for the Night Shift path.
- **Prerequisites:** L3; an owner decision on tiering.

## B. Bugs and functional failures

**AUD-1211-009: `/api/halt` returns 500 on Windows** (CONFIRMED-E2)
- **Priority / severity:** P2 · Medium.
- **Location:** `api/server.py:326-328`.
- **Evidence:** R3.9: `{"error": "TripPersistenceError"}`; stderr shows NO_DURABLE_HALT_CONFIRMED.
- **Reproduce:** Standalone API on Windows, then POST `/api/halt`.
- **Expected:** 200, or a clear "halted (process only; durable halt unavailable on this host)".
- **Actual:** Unhandled 500.
- **Impact:** The user's emergency-stop button looks broken (the process is in fact latched).
- **Fix:** Catch TripPersistenceError; return 200 with `durable:false` plus a warning; record it in the audit log.
- **Prerequisites:** None.

**AUD-1211-010: POST `/api/autonomy` returns 500 when the autonomy store is unavailable** (CONFIRMED-E2)
- **Priority / severity:** P3 · Low.
- **Location:** `api/server.py:415-427` (`dial.current()` raises when `rt.autonomy` is None).
- **Evidence:** R3.5.
- **Expected:** 403 or 503 with a reason.
- **Actual:** 500.
- **Fix:** Guard for an unavailable dial and return 503 "autonomy store unavailable".

**AUD-1211-015: The 8 draft PRs are red on Windows unless the unpushed #84 fixes are added** (CONFIRMED-E2)
- **Priority / severity:** P1 · High (merge plan).
- **Location:** PR #83 B6 binding with no test fixture; deploy mirror drift.
- **Evidence:** 2.6 (P8): 80 failed / 29 errors / 3252 passed. 2.8 (P): 3663 passed / 0 failed.
- **Reproduce:** Run the full suite on merge8 vs merge12.
- **Expected:** Each merge step stays green.
- **Actual:** Green only after `fix/p4-b6-test-fixture`, `feat/p4-integrate` (runbook sync) and the others land.
- **Impact:** Javed's merge order (#82…#84) leaves master red on Windows after #83 until #84 (with fixes) merges.
- **Fix:** Push the #84 fix branches before the merge session. Consider moving the B6 test fixture into #83 itself, or require Linux CI for #83. Run a per-step merge trial.
- **Prerequisites:** Javed (merges).

**AUD-1211-036: The #84 containment layer breaks on Linux; the "green" PENDING state is green on Windows only** (CONFIRMED-E2)
- **Priority / severity:** P0 · Critical (for M0).
- **Location:** branch `fix/p4-containment3` 2f12eeb: `jarvis_platform/tools/_containment_boot.py` audit hook / allowlist.
- **Evidence:** L2 (clean Ubuntu clone, Python 3.12.3).
  - merge12 = 3312 passed / **40 failed** / 9 errors.
  - Dominant error: `[JARVIS-CONTAINMENT] denied object introspection: cpython.PyInterpreterState_Clear` plus "denied native extension load". Affected: sim F02/F03/F04/F17/F19/F25, tier3build ×8, containment_p4 ×4, containment review2–5 tests.
  - On Windows the same tree is 3663/0 (2.8).
- **Reproduce:** Clone runner with spec `D:\jarvis-work\audit-1211\linux-spec-b.json`, tree merge12.
- **Expected:** Contained child processes run normally on the Linux target host (the production host per Decisions 33/34).
- **Actual:** The audit hook refuses an interpreter-teardown event and native stdlib extension loads that occur on Linux CPython, so every contained run fails.
- **Impact:** Pushing #84 as-is makes master red on Linux. The defensive re-check of 2f12eeb (resume file item 1) must include a Linux run.
- **Fix:**
  - Allow the teardown event and the Linux stdlib extension paths, using a defensive allowlist review; no new escape crafting.
  - Skip Win32-only tests on Linux (`test_computer_p4::test_input_struct_size_matches_win32` currently runs).
  - Longer term, replace in-process containment with the L3 container (WP-04).
- **Prerequisites:** none. The other merge12-only Linux failures (test_f108_proposal / test_bootstrap / test_spawn_boundary) turned out to be flaky (AUD-1211-038), not regressions.

**AUD-1211-038: Timing-sensitive tests are flaky on a slow host** (CONFIRMED-E2)
- **Priority / severity:** P2 · Medium (CI trust).
- **Location:** `tests/test_spawn_boundary_integration.py` (handoff_codes[7], cycle_uncertainty); `tests/test_bootstrap.py::test_f109_released_worker_blank_audit_orderings[deadline_first]`; `tests/test_f108_proposal.py` (failed once under full-suite load, passed in all focused runs).
- **Evidence:** L2 vs L3. Different tests fail on each run, on merge8 and merge12 alike, on a 2 GB VM.
- **Fix:** Widen or inject the clocks (the F-108 clock already exists); mark the deadline tests with a timing tolerance; run them on an idle host in CI (lesson 12-04: idle host for timing).

**AUD-1211-037: B6 KillSwitch can't verify its binding for a non-root user on any host; platform tests depend on a TEST-ONLY emulation** (CONFIRMED-E2)
- **Priority / severity:** P2 · Medium (test design; production requires provisioning anyway).
- **Evidence:** L2: merge8 on clean Linux fails 82 / 38 errors (45× `rt.autonomy` None). Windows shows the same (2.6). merge12's `tests/platform/_b6_test_binding.py` emulation fixes it in tests.
- **Fix:** Merge the fixture together with #83 (see AUD-1211-015). Document that a real host needs the root provisioning steps before the daemon can start.

**AUD-1211-016: Chat has no answerer** (CONFIRMED-E1, agent-3 D-3)
- **Priority / severity:** P3 · Low (Night Shift doesn't need chat).
- **Location:** `executive/agent.py`.
- **Evidence:** agent-3.
- **Expected:** Conversational reply.
- **Actual:** "JARVIS: At your service." for non-action messages.
- **Fix:** Defer (PH2), or show an honest "chat not configured".

**AUD-1211-017: Status reports no preflight blockers while 7 exist** (CONFIRMED-E2)
- **Priority / severity:** P3 · Low (UX).
- **Location:** `daemon/state.py` snapshot; `/api/state`.
- **Evidence:** R2c, R3.3: `preflight_blockers: []` while preflight lists 7.
- **Fix:** Populate blockers when start is refused or halted at build.

**AUD-1211-018: Terminal allowlist is POSIX-only** (CONFIRMED-E2)
- **Priority / severity:** P3 on the Linux target; P2 if Windows execution is kept.
- **Location:** `tools/terminal.py:35-46`.
- **Evidence:** M12-AC3a: `touch` fails with WinError 2.
- **Fix:** Moot once execution runs in a Linux container. Otherwise add a per-OS table.

**AUD-1211-019: plan_safety crashes on non-dict steps** (CONFIRMED-E2)
- **Priority / severity:** P3 · Low.
- **Location:** `core/plan_safety.py:99` (`s.get`).
- **Evidence:** P6.1: AttributeError instead of PlanRejected.
- **Fix:** Type-check the steps; raise PlanRejected.

**AUD-1211-020: The runbook's `jarvis.service` runs a module that doesn't exist** (CONFIRMED-E1)
- **Priority / severity:** P2 · Medium.
- **Location:** `deploy/systemd/jarvis.service:25` (`python -m main`), V1.
- **Fix:** Point the runbook at `jarvis-platform.service` (`python -m jarvis_platform daemon --api`), or delete the stale unit.

**AUD-1211-021: Master is red** (CONFIRMED-E2)
- **Priority / severity:** P2 · Medium.
- **Evidence:** 2.1: F-122 strict XPASS ×2 (already known); `test_is_within_filesystem_root` fails when the temp dir is on a different drive (2.3).
- **Fix:** Land the F-122 xfail cleanup (in the PRs); make that test drive-aware.

**AUD-1211-022: Audit log records "strict preflight passed" even when preflight was waived** (CONFIRMED-E2, test-only path)
- **Priority / severity:** P3 · Low.
- **Evidence:** M12-R4 audit row 1.
- **Fix:** Record the waiver name in the lifecycle row whenever `_preflight` is replaced.

**AUD-1211-023: Capability tests need Pillow/cv2/playwright; a clean host can't collect the suite** (CONFIRMED-E2)
- **Priority / severity:** P2 · Medium (CI / install).
- **Location:** `capabilities/local_dispatcher.py` hard imports (agent-3 D-6).
- **Evidence:** L1: 9 collection errors on clean Ubuntu (Python 3.12.3).
- **Fix:** Lazy-import optional deps and mark the tests `requires_pil`, or pin them in a dev requirements file used by CI.

## C. Missing functionality (beyond A)

**AUD-1211-014: Model usage/cost not recorded; live providers never exercised** (CONFIRMED-E1)
- **Priority / severity:** P1.
- **Location:** `planner/providers.py:119-155`.
- **Evidence:** V4; M12-R7c: Claude provider unavailable.
- **Fix:** Usage wrapper (part of WP-L4); one live smoke test once the key is provided.

**AUD-1211-025: No declarative policy file (`jarvis.policy.yaml`)** (CONFIRMED-E1)
- **Priority / severity:** P2.
- **Fix:** WP-PO1 after M1. Start with the vision §11.1 schema, mapped onto the existing `permissions/model.py` and tool tiers, with each rule labelled app / sandbox / OS enforced.

**AUD-1211-026: P4 user features exist only on local unpushed branches** (CONFIRMED-E1, agent-3)
- World model, voice wiring, phone sync, computer control, DEPRECATED markers.
- **Priority / severity:** P3 for Night Shift.
- **Fix:** Keep them out of M1 scope (vision §7.3).

## D. Security and reliability risks

**AUD-1211-027: The daemon user can write the safety, autonomy and audit DBs and the audit checkpoint** (CONFIRMED-E1, agent-4 S-1)
- **Priority / severity:** P1 · High. Present on S and P.
- **Location:** `deploy/env/jarvis.env.template:16-19`; unit ReadWritePaths; `core/autonomy.py:158-172`; `core/audit_log.py:143,175`.
- **Impact:** Code running as the daemon can raise autonomy with SQL and rewrite the audit chain consistently. The chain is tamper-evident (P6.3/4) only against partial edits.
- **Fix:** Move governance state behind a separate uid/service (broker), or root-owned with a narrow writer. Check overlap with F-093/F-094 before registering.

**AUD-1211-012: ScopeGuard never fires for platform tools; daemon principal holds all scopes** (CONFIRMED-E1, agent-4 S-6/S-7)
- **Priority / severity:** P1 · Medium.
- **Location:** `core/mission_runner.py:592-598,1022-1030`; `tools/dispatcher.py:19-26`.
- **Fix:** Have each tool declare the paths it writes (dispatcher-derived, not planner-declared) and shrink DAEMON_SCOPES. In M1 the container mount is the real boundary.

**AUD-1211-028: Model-written code runs with network and the daemon's file access** (CONFIRMED-E1, latent until approver exists; agent-4 S-2)
- **Priority / severity:** P1 · High (latent).
- **Fix:** L3 container. Note: S-3 (`app_run` inheriting secrets) is **fixed in merge12** (`app_builder.py:130` uses `isolated_env`) but is still present in P8.

**AUD-1211-029: Git runs repository-configured programs (hooks, fsmonitor, pager) at tier 1/2** (SUSPECTED, agent-4 S-5)
- **Priority / severity:** P2 · Medium.
- **Fix:** Run git with `-c core.hooksPath=/dev/null -c core.fsmonitor= -c core.pager=cat`, `GIT_CONFIG_NOSYSTEM=1`, and a ceiling directory; inside the container.

**AUD-1211-030: Prompt-injection exfiltration via tier-1 `research_synthesize`** (CONFIRMED-E1, agent-4 S-8)
- Fetches up to 10 model-chosen public URLs; tool output isn't marked untrusted on re-plan.
- **Priority / severity:** P2 · Medium.
- **Fix:** Domain allowlist from policy; no network in Night Shift by default; tag tool output as untrusted in planner prompts.

**AUD-1211-031: Approval store creates a new random epoch per process** (CONFIRMED-E1, latent; agent-4 S-11)
- **Impact:** A separate `decide` process would expire pending challenges.
- **Priority / severity:** P2 (latent).
- **Fix:** A persistent installation epoch. Address it in the F-102 work.

**AUD-1211-032: Dependencies are completely unpinned** (CONFIRMED-E1, agent-4/agent-3)
- **Location:** `capabilities/requirements.txt`, `jarvis_platform/requirements.txt`.
- **Priority / severity:** P2.
- **Fix:** Pin with hashes; a lock file for the daemon venv.

**AUD-1211-033: API hardening gaps** (CONFIRMED-E1, agent-4 S-9/S-10)
- SSE subscriptions never removed (memory growth); no socket timeout; no Host check; no rate limit on chat.
- **Priority / severity:** P3.
- **Fix:** Unsubscribe on disconnect; socket timeout; Host allowlist; simple rate limit.

## E. User-experience problems

- AUD-1211-009 (HALT button 500)
- AUD-1211-017 (blockers hidden in status)
- AUD-1211-016 (canned chat reply)

**AUD-1211-034: Docs contradict the merged code** (CONFIRMED-E1, agent-5)
- In at least 6 places, CLAUDE.md in the merged tree says "no daemon entry point", "PLANNER_PROVIDER read nowhere", "units only text in runbook", and so on. README and the runbook never mention `jarvis_platform/`, `apps/` or `deploy/`. The deploy env example claims the fake planner ends "planning failed", which contradicts M12-R5b.
- **Priority / severity:** P2.
- **Fix:** A post-merge doc reconciliation PR (agent-5 D1–D14).

**AUD-1211-035: No user install path** (CONFIRMED-E1, agent-3)
- No working installer, no upgrade/uninstall, no secret provisioning; WSL scripts never run.
- **Priority / severity:** P1 for the investor pitch / M2.
- **Fix:** WP-INSTALL in M2.

## F. Performance

**AUD-1211-024: AuditLog append ≈29 ms; may slow as history grows** (CONFIRMED-E2 for the rate; SUSPECTED for the growth, agent-1 S1)
- **Evidence:** P6.2: 400 appends in 11.47 s.
- **Fix:** Measure at 10k/100k rows; if append re-reads history, keep a running tip hash.

Other measurements (no problem found):
- API p50 2.2 ms / p95 3.7 ms (R3.8).
- 10 concurrent requests OK (P6.7).
- Daemon build 0.59 s, tick 0.36 s (M12-R4).
- API idle RSS 4.7 MB (R3).
- Windows full suite: master 244 s, P 635 s.

## G. Quick wins (each S-sized, no design needed)

1. Push the #84 fix branches and re-order or annotate the merge guide so master never sits red on Windows (AUD-1211-015).
2. Catch TripPersistenceError in `/api/halt` (AUD-1211-009); guard `/api/autonomy` (AUD-1211-010).
3. Show preflight blockers in the status snapshot (AUD-1211-017).
4. Fix or remove `jarvis.service` `python -m main` (AUD-1211-020).
5. Type-check plan steps (AUD-1211-019).
6. Record the waiver name in the lifecycle audit row (AUD-1211-022).
7. Lazy-import Pillow/cv2 in `local_dispatcher.py` (AUD-1211-023).
8. Add usage capture in ClaudeProvider (part of AUD-1211-014): about 10 lines, and it starts the "cost from day 1" record.
9. Harden git invocations with `-c core.hooksPath=…` (AUD-1211-029).
10. Pin requirements (AUD-1211-032).

## Not reproduced / UNVERIFIED list (needs a host or owner input)

- Production daemon on Linux.
- B6 durable halt on Linux.
- Preflight GO on a correct host.
- Container behaviour (no Docker).
- Live Claude/Ollama planning.
- Voice / vision / smart-home / WhatsApp / phone sync.
- Seven-night repeatability.
- Desktop app.
- Approval broker (branch only).
- Controller-failure (cp0708) behaviour.
