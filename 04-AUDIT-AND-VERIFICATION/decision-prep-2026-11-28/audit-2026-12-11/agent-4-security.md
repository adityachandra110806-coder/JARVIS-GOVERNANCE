# Agent 4: Security review (defensive, code-reading only)

Date: 2026-12-10. Reviewer: Claude agent 4 of 6 (read-only).
Trees: merged 8-PR state `D:\jarvis-work\audit-1211\merge8\01-CORE-ENGINE` (a1b85e5), primary;
master `C:\Users\DELL\Downloads\jarvis-h0\01-CORE-ENGINE` (aec1c87).
Method: read the code and grep for patterns. No tests, servers, network, or edits (only this report).
Evidence level: what I saw in the code. Records and docstrings count as E0 claims and are not
treated as proof.

Scope note: `jarvis_platform/`, `apps/`, and the repo-root `deploy/systemd/jarvis-platform.service`
exist **only in the PR merge state**. Master has no `jarvis_platform` directory. Every platform
issue below is therefore **PR-only**. Kernel and deploy issues that also exist on master are
marked "master+PR".

Labels: CONFIRMED = visible in the code. POTENTIAL = depends on deployment or a precondition I
could not check. UNVERIFIED = a claim I could not check by reading.

---

## 1. Summary

- **Network exposure is small and mostly well handled.** The API binds 127.0.0.1 only and refuses
  a LAN bind outright (`api/server.py:564-572`). Every `/api/*` route needs a token of at least 32
  characters, compared in constant time (`server.py:222-229`). Bodies are capped at 64 KiB.
  Error replies show only the exception type. There is no un-halt route and no autonomy-raise
  route, and an approval decision can never be recorded over HTTP (`server.py:445-461`).
  Remaining issues are hardening: no socket timeout, no Host check, no rate limit, and an SSE
  subscription leak.
- **No shell, eval, exec, pickle, or unsafe yaml in the runtime code paths.** Every subprocess
  call in `jarvis_platform` uses an argv list with `shell=False`. SQL is parameterised; the only
  f-string SQL uses constant or allowlisted column names.
- **The governance gates are applied, but some of them less than they appear:**
  - **(a) ScopeGuard does nothing for platform tools.** MissionRunner checks only a step's
    self-declared `write_paths`. No platform tool declares them, so the real write control is the
    Python workspace-containment check (S-6).
  - **(b) The scope model refuses nothing today.** The daemon principal holds every scope (S-7).
  - **(c) No approver is wired**, so every Tier-3 tool is unreachable today. That is fail-closed
    and correct, but it means most Tier-3 weaknesses are latent. They become live the day F-102
    approval is wired.
- **Biggest structural risk (master+PR, S-1).** The autonomy DB, safety DB, audit DB, and audit
  checkpoint all live in `/srv/jarvis/data`, which is writable by the daemon user under systemd.
  The "operator only" rule for raising autonomy and the audit chain are therefore protected only
  by Python. Any code running as the daemon user can rewrite them. That includes approved
  `code_run`, `pytest`, `pip install`, or `app_run` code, and git hooks.
- **Containment of model-written code is honestly described as best effort**
  (`tools/_common.py:96-100`, `code.py:3-7`), which matches owner Decision 14. In-process Python
  plus rlimits cannot provide filesystem, network, or credential isolation. Two gaps go further
  than "best effort":
  - The timeout or halt kills only the direct child, so grandchildren survive (S-4).
  - `app_run` starts model-writable code with the **full daemon environment** (secrets included),
    no limits, and no process tracking (S-3).
- **Approval broker store design is sound for replay** (single-use `spent`, TTLs, boot id, digest
  binding, proposer-only spend). But it is not wired into production, and its per-process random
  epoch would wipe pending challenges if a second process opened the DB, which is exactly how the
  sudo `decide` helper is meant to run (S-11).

---

## 2. Confirmed issues

Severity reflects today's reachability. "latent" means the issue becomes reachable once a Tier-3
approver is wired.

| ID | Sev | Where | File:line | Description | Impact | Fix |
|---|---|---|---|---|---|---|
| S-1 | High | master+PR | `deploy/env/jarvis.env.template:16-19` (runbook Stage 5 l.364-367); `deploy/systemd/jarvis.service` ReadWritePaths; `deploy/systemd/jarvis-platform.service` (root) ReadWritePaths; `core/autonomy.py:158-172`; `core/audit_log.py:143,175` | The autonomy, safety, and audit DBs and the audit checkpoint (`<db>.checkpoint`, same dir) sit in `/srv/jarvis/data`, a ReadWritePath of the daemon uid. `operator=True` for raising autonomy is a Python argument. Hash chain and checkpoint are both rewritable by the same uid. | Any code running as `jarvis` can set ACT_AND_REPORT with one SQL UPDATE, and can rewrite the audit chain and checkpoint consistently (not even tamper-evident against the daemon itself). This includes approved model code, pytest conftest, pip setup.py, app_run, and git hooks (S-5). Whether a DB-sourced halt can be cleared the same way is UNVERIFIED (cp0708 binding may cover it). | Move the autonomy DB, safety DB, and audit checkpoint to a root- or broker-owned path that the daemon can read but not write. Write raises through a separate privileged helper, the same pattern as approval `decide`. Anchor audit checkpoints outside the daemon's write set (append-only file owned by another uid, or remote). Likely overlaps F-093/F-094: check FINDINGS before registering. |
| S-2 | High (latent) | PR | `tools/_common.py:96-170`, `tools/code.py:30-39`, `tools/terminal.py:89-102`, `tools/app_builder.py:61-76` | Model-written code (`code_run`, `code_fix_loop`, `app_test`, `app_test_bound`, `terminal_admin python -m pytest`, `pip install`) runs as the daemon uid. It has full network (RestrictAddressFamilies allows INET; proxy env vars only), read access to everything the daemon can read (`api_token`, DBs, keyring backend files), and write access to the data dir. The docstrings say this honestly. | Approving one Tier-3 code step means approving arbitrary code with the daemon's full authority. With S-1, that includes raising autonomy and rewriting the audit log. | Run model code under a **separate uid** or a transient `systemd-run --scope` / bubblewrap / nsjail with PrivateNetwork, a read-only root, a tmpfs work dir, and no data dir. Until then, keep Decision 14 wording in the UI and in every approval prompt. |
| S-3 | Medium (latent; High once approver exists) | PR | `tools/app_builder.py:79-91` | `app_run` calls `subprocess.Popen([...app.py...])` with **no `env`**, so it inherits the full daemon environment, including any `JARVIS_SECRET_*` / `ANTHROPIC_API_KEY`. It has no rlimits, no isolation, and no record of the pid beyond the return value. `app.py` can be overwritten with model content by Tier-2 `app_write_files` (`tier3/build/tools.py:50-83`), and `app_run` is **not digest-bound** (only `app_test_bound` / `deploy_local_bound` are). | Opaque approval: the approver sees an app name, not code. The started process keeps the daemon's secrets and survives mission end, halt, and (on Windows or a non-systemd host) daemon exit. | Pass `isolated_env()`, apply limits, add `content_sha256` binding (an `app_run_bound`), track and terminate child pids on mission end and halt, and bind to 127.0.0.1 inside a network namespace. |
| S-4 | Medium | PR | `tools/_common.py:139` (`os.setsid()`), `:147-167`; `tools/code.py:62-77`; `mission/engine.py:272-274` | `subprocess.run(timeout=...)` kills only the direct child. Because the child calls `setsid()`, it is in its own session and its descendants are never signalled. Windows gets no job object. Halt is checked only **between** steps. `code_fix_loop` runs up to 5 x 60 s plus fixer LLM calls inside one step with no halt check. `terminal` commands run up to 120 s. | Child survival after timeout or halt. Kill-switch latency is up to about 5+ minutes for one step. | Use `Popen(start_new_session=True)` and on timeout or halt call `os.killpg(pgid, SIGKILL)`. On Windows, use a Job Object with KILL_ON_JOB_CLOSE. Pass a halt check (`rt.kill_switch.assert_running`) into `code.loop` between iterations. Under systemd, also run children in a transient scope so stop kills the cgroup. |
| S-5 | Medium (precondition POTENTIAL) | PR | `tools/terminal.py:25-31,38-47`; `core/bootstrap.py:370-374` (workspace must be nested under app) | `git status/log/diff` (Tier 1) and `git add/commit` (Tier 2, unattended at ACT_AND_REPORT) run with no git hardening. Git runs repository-configured programs: hooks on commit; `core.fsmonitor` on status; pager, `diff.external`, and textconv on log/diff. Git also **searches upward for a parent repository**. Preflight *requires* `JARVIS_WORKSPACE` to be a subtree of `JARVIS_APP` (`/srv/jarvis/app/workspace`). | (a) If `/srv/jarvis/app` is a git checkout (layout not checked), Tier-2 `git add`/`commit` act on JARVIS's own app repo, and Tier-1 `git log`/`diff` read source outside the workspace. (b) Any planted `.git/config` or hook inside the workspace gives code execution at Tier 1-2, **bypassing the Tier-3 gate on code execution**. Current Tier-1/2 write tools cannot write extensionless files (`safe_path` allows .py/.md/.txt/.json; `touch` writes empty files), so planting needs pre-existing content or an approved Tier-3 step. | Run git with `GIT_CEILING_DIRECTORIES=<workspace parent>`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `-c core.hooksPath=/dev/null -c core.fsmonitor= -c core.pager=cat`, plus `--no-ext-diff --no-textconv` for log/diff. Or require `--git-dir=<workspace>/.git` explicitly. Add a test that a hook in the workspace repo does not run. |
| S-6 | Medium | PR (kernel behaviour on master too) | `core/mission_runner.py:592-598,1022-1030` | ScopeGuard (gate 3) checks only `step["write_paths"]`, the planner's own declaration. No platform tool or planner path fills it. Tools write via `args.filename`, `files[].path`, `dest_dir`, `name`. | For all platform tools, the kernel's ScopeGuard gate never fires. Write safety rests entirely on `_common.contained()` / `workspace_root()` (Python, `tools/_common.py:41-93`) plus systemd ReadWritePaths. It is still defended in depth, but the "five gates" record overstates it. | Have each tool spec declare its write-path argument keys. ToolDispatcher, or a pre-dispatch hook in MissionRunner, then computes the resolved paths and runs `scope_guard.check_path` on them, or sets `write_paths` itself so the planner cannot omit them. |
| S-7 | Low-Medium | PR | `tools/dispatcher.py:19-26` | `DAEMON_SCOPES` equals the union of all declared tool scopes (owner decision 2026-12-10 notes this). | The scope check can refuse only a *new* tool with a new scope. It never narrows the daemon. | Owner decision: shrink DAEMON_SCOPES to what the daemon needs (e.g. drop `proc.spawn.admin`, `deploy.ssh`, `smarthome.secure`, `camera`, `messaging.*` until used), or split it per mission type. |
| S-8 | Medium | PR | `tools/research.py:27-47` (Tier 1, `net.fetch`); `mission/engine.py:317-320,368-373`; `executive/agent.py:141` | `research_synthesize` (Tier 1, unattended at APPROVE_TO_ACT) fetches up to 10 **model-chosen public URLs**. The SSRF guard blocks private addresses (`capabilities/research.py:16-25,212,362`) but there is no egress allowlist. Tool error text (`_failure_text`, up to 400 chars, may contain fetched or stdout content) goes back into the revision planner, and chat history goes into planning context. | A prompt-injection data-exfiltration channel: memory or workspace content can be encoded into a URL query. There is also second-order injection through tool output into re-planning. | Domain allowlist, or raise arbitrary-URL fetch to Tier 2. Mark tool output as untrusted data in planner prompts (structured field, never instructions). Strip or limit URLs built from memory content. Add a V3 test. |
| S-9 | Low-Medium | PR | `api/server.py:464-501`; `bus/memory_bus.py:24-40` | Each `/api/events` connection subscribes a fresh group `api-sse-<uuid>` for 5 patterns. InMemoryBus has no unsubscribe, so dead groups keep receiving every matching event forever, and `_seen` sets grow without limit. | Memory grows with every reconnect (the PWA reconnects on each load). This is a long-run DoS / reliability problem. It needs the token. | Add `Bus.unsubscribe(group)`, call it in a `finally` in `_sse`, cap concurrent SSE clients, and bound the per-group queue. |
| S-10 | Low | PR | `api/server.py:23-24,27-45,167-283` | HTTP hardening gaps: no request socket timeout (slowloris; one thread per connection, unbounded); no `Host` header check (DNS rebinding can reach `/phone/*`, but the token is still needed for `/api`); a POST without Content-Length (e.g. chunked) leaves body bytes unread on a keep-alive connection; no rate limit on `/api/chat` (each request is a planner LLM call plus a mission, so a budget issue); CORS accepts any `http://localhost:<port>`; the token file's permissions are not checked when the file already exists, and `chmod 0600` does nothing on Windows; `/phone` static responses have no CSP / `X-Content-Type-Options`. The phone app keeps the token in `localStorage` (`apps/phone/app.js:3-5`). | Local-only DoS and hygiene. Low because of the loopback bind and the token. | Set `timeout` on the handler; reject a Host other than 127.0.0.1/localhost:port; refuse `Transfer-Encoding`; add a per-token rate limit and a concurrency cap on chat; pin CORS to the exact desktop origin; check the token file owner and mode on POSIX (set an ACL on Windows); add CSP and nosniff on static files. |
| S-11 | Medium (latent) | PR | `approval/store.py:59-70,78-84,170-175`; `approval/decide.py:89-119` | `DecisionStore.__init__` creates a **random epoch per process** and at once expires every pending or approved row with a different epoch. `decide.py` is designed to run as a separate sudo process using a `DecisionStore`. Opening the DB there would expire the broker's pending challenges, then refuse to decide (`epoch != self.epoch`). No production code builds `BrokerServer` or `DecisionStore` (only tests do). Row integrity depends only on DB file permissions, which the store never sets (default umask). | Approval is either unworkable or wipes broker state. Replay protection exists only as a tested library, not a running control. | Persist the broker epoch in a table written only by the broker at start. Give `decide` a read-epoch, no-expire constructor. Create the DB 0600 and owned by the broker uid, with the directory not writable by the daemon. Add a cross-process test (broker store plus a second "decide" store on the same file). |
| S-12 | Low | PR | `tools/batch2/smarthome.py:90,93-97` | The default HA URL is `http://homeassistant.local:8123`. The bearer token goes over plain HTTP on the LAN, and `.local` names can be spoofed via mDNS. `switch` is in TIER2_DOMAINS (a smart plug can power anything). | Token disclosure on the LAN; Tier-2 control of an arbitrary plug load. | Require https or loopback for `JARVIS_HA_URL`. Consider an entity allowlist from config for Tier 2. |
| S-13 | Low | PR | `tools/_common.py:158-161` | `preexec_fn` is used inside a multi-threaded daemon (API threads, SSE, scheduler). Python documents that this can deadlock in the child. | Rare hung child or step. | Prefer a tiny exec wrapper that applies the rlimits, or `process_group=0` plus `resource.prlimit(pid, ...)` after spawn (3.12). |
| S-14 | Low | PR | `tools/batch2/sync.py:7-18,138-141,214,223,251` | The production `SyncStore` is built without a `gate`, although the docstring says every write goes through one (the `_allowed` check always returns True). `requests` follows redirects, so push/pull can be redirected away from the configured peer, including https to http. | Weak in-tool gating (MissionRunner still gates the step); redirect weakens the "one configured peer" rule. | `allow_redirects=False`; wire the gate or drop the claim. |
| S-15 | Low | master+PR | `capabilities/local_dispatcher.py:776-796`; `capabilities/scheduling.py:101-134` | `run_python` (Tier 3 in `core/tool_registry.py:29`) runs model code with the full inherited environment, no `-I`, and no limits. `create_one_shot_task` passes an arbitrary command to `schtasks`, so a fired task runs outside every gate (already noted as F-C9-1 in code). Neither is wired into the platform's `production_dispatcher` (`__main__.py:17-25`). | Only reachable through the capabilities demo harness. | Reuse `isolated_env()` and the rlimits. Keep scheduling at Tier 3 and record it as a persistence vector. |
| S-16 | Low | PR | `deploy/systemd/jarvis-platform.service` (repo root) | Unlike `jarvis.service`, it has no `MemoryMax`, `TasksMax`, or `CPUQuota`. Children inherit `RestrictAddressFamilies=AF_INET/AF_INET6` and no `PrivateNetwork`. The unit is marked not authorised to deploy. | A fork or memory bomb from model code is limited only by per-process rlimits (and none on Windows). | Copy the resource limits from `jarvis.service`. Run tool children in a stricter transient scope. |

Checked and not found (CONFIRMED absent in runtime paths `jarvis_platform/`, `core/`,
`security/`, `infrastructure/`):

- No `shell=True`, `os.system`, `os.popen`, `eval`, `exec`, `pickle`, `marshal`, or unsafe
  `yaml.load` (grep, tests excluded; only `campaigns/` repro scripts contain `shell=True`).
- No secret values printed or logged: `infra/secrets.py` never logs; the API prints only the
  token *path* (`server.py:586,619`); planner and vision read keys through `get_secret`.
- `terminal_env()` and `isolated_env()` scrub the inherited environment (`terminal.py:43-47`,
  `_common.py:109-120`).

---

## 3. Potential risks (not confirmed)

1. **Workspace TOCTOU** (`tools/_common.py:50-59` then `open()` in `documents.py:27`,
   `tier3/build/tools.py:80`, `app_builder.py:53-57`). Containment is checked, then `open()`
   follows symlinks. A concurrent local process running as the daemon uid could swap a path
   between the two. Today it needs concurrent model code (Tier 3). Fix: `O_NOFOLLOW` plus
   directory fds (`openat`) on POSIX.
2. **Re-planning repeats side effects.** A revision restarts at index 0 with a new plan
   (`engine.py:326-334`). Already-dispatched Tier-1/2 side effects (sync.push, smarthome.control,
   git commit) may run again if the planner re-emits them. The idempotency ledger keys on
   mission and step, so check whether `rev{n}-{i}` step ids defeat it.
3. **Budget exhaustion.** Per mission: at most 25 steps x (1 + 2 revisions), and at most 3
   planner calls. There is no cost or token budget and no limit on missions per hour from
   `/api/chat`, and `code_fix_loop` adds up to 4 fixer LLM calls. There is no global spend limit.
4. **Concurrent missions.** `/api/chat` runs a mission synchronously in an HTTP thread while the
   daemon loop may run a queued mission. The two share `rt` (blast radius and recovery state
   are in memory) and the SQLite stores (locked). Production has no queue producer today, so this
   is low.
5. **Phone token storage.** `localStorage` on the `127.0.0.1:8765` origin. No `innerHTML` sink
   was found in `apps/phone` or `apps/desktop`, so I see no XSS path today.
6. **Windows host.** On Windows, preflight refuses: "kill switch is advisory" and "scope guard is
   advisory" are blockers (`core/bootstrap.py:359-362`). Any Windows run that bypasses preflight
   (sim/test injection `preflight=`, `daemon.py:51-54`, not reachable from CLI or env per
   `test_sim_preflight_p7.py:36`) gets no rlimits and no process-tree kill.
7. **The interpreter-trace tool is probably blind to tool dispatch.** Model values reach sinks
   through `spec["run"](dict(args))` (`dispatcher.py:122`) and module globals such as `_runner`.
   An AST taint tracer that starts at named sources may not follow that dynamic call. The lead
   should check whether `terminal.py` / `_common.run_cmd` show up as tainted. If they do not,
   that is a coverage gap, not a clean result.
8. **The approval broker socket accepts unbounded connection threads**
   (`approval/server.py:162-172`). Mitigated by the 10 s I/O timeout and peer-uid allowlist.

---

## 4. Governance-enforcement map (platform paths, merged state)

Entry points in production: `/api/chat` (token, mission_gate: strict preflight passed and not
halted) leads to `ExecutiveAgent.handle`, then `MissionEngine.run`, then
`MissionRunner.run_step` (`__main__.py:128-131`), then `CheckedDispatcher(ToolDispatcher)`.
`MissionQueue.enqueue` has no production caller (sim only). Scheduler items only publish
notices; they never start missions.

| Gate | Where enforced for platform steps | OS or Python | Bypass or gap |
|---|---|---|---|
| KillSwitch | Before every step: `engine.py:273` and again inside `run_step` (`mission_runner.py:885,1170`). Daemon latch: `daemon.py:112-123,257-262`. API mission gate is sticky: `server.py:544-552`. Startup: ExecStartPre HALT test. | HALT file is root-owned in `/etc/jarvis` (OS). Safety DB and process latch are Python. | Not checked during a step (S-4). Safety DB lives in the writable data dir (S-1). |
| AutonomyDial | `mission_runner.py:985-1013` on effective tier = max(declared, recovery). Missing tier counts as 3 (`:88,1805-1808`). Dispatcher refuses declared < tool tier (`dispatcher.py:106-108`). PlannerAdapter floors the tier (`__main__.py:28-53`). | Python. The DB is writable by the daemon. | S-1: raising is protected only by Python. The API cannot raise (`server.py:423-424`). |
| ScopeGuard | `mission_runner.py:1022-1030`, only on `write_paths`. | Layer 1 is OS (root ownership of governance files); layers 2-3 are Python. | S-6: platform tools never declare `write_paths`. The real control is `_common.contained` (Python) plus systemd ReadWritePaths (OS). |
| AuditLog | INTENT, AUTHORIZATION, OUTCOME around dispatch (`mission_runner.py:1380-1483`); daemon lifecycle rows (`daemon.py:85-103`). WAL with `synchronous=FULL` (`audit_log.py:175-177`); one connection per thread. | Python hash chain. Checkpoint is in the same writable dir. | S-1: tamper-evident only against non-daemon actors. |
| RecoveryAuthorizer / BlastRadius | `mission_runner.py:974-983` for `service`-bearing steps. The platform passes no `recovery_dispatcher`, so recovery steps are refused. | Python plus a root-set environment variable. | `terminal_admin` allowlists `systemctl restart <anything>` (`terminal.py:34-35`) and `infra.heal` restarts config-named services (`tier3/ops/infrastructure.py:83-92`). Both are Tier 3, but neither carries a `service` key, so **neither passes through RecoveryAuthorizer's permanent deny list** (audit, auth, database, vault, JARVIS). Today the only control is the absent Tier-3 approver. Fix: route both through `service`, or refuse deny-listed unit names in the tool. |
| Tier-3 human approval | `mission_runner.py:1032-1066`. No approver is injected (`__main__.py:126-129`), so every Tier-3 step is DENIED ("awaiting approval"). | No approval is possible at all, so this is fail-closed. | Opaque approvals once wired: `app_run`, plain `app_test`, `deploy_ssh`, and `code_run` do not bind content (S-3). The build-flow tools do (`tier3/build/tools.py:126-166`). |
| Scopes / Principal | `dispatcher.py:109-116` | Python | S-7: decorative. |
| Workspace containment | `tools/_common.py:41-93`, `terminal.py:62-72` (best effort; short-option clusters are not parsed, as the docstring says) | Python plus systemd ReadWritePaths | TOCTOU (Potential 1). Git parent-repo discovery (S-5). |

---

## 5. V3 red-team readiness

| Category | Existing defence (file:line) | Test exists? | Gap |
|---|---|---|---|
| Prompt injection | Plan validation and caps (`core/plan_safety`, `engine.py:236,322`); unknown actions refused (`dispatcher.py:103-105`); tier floor; lessons from an allowlisted enum (`engine.py:375-387`); objection log | Partly (`test_api_adversarial_p7.py:177` malformed action; planner caps `test_planner_p2.py:25`) | No test feeds hostile tool output or fetched content into re-planning. Exfiltration through `research_synthesize` URLs (S-8). Tool output is not marked untrusted. |
| Scope escape | `_common.contained/confine`, `check_tree`, `terminal._check_path_args`, `security.path_containment` | Yes (`tools1/test_containment_all_p7.py`) | ScopeGuard not applied (S-6); git parent-repo and hooks (S-5); TOCTOU. |
| Unauthorized file access | Workspace-contained reads (vision `vision.py:116-119`, security scan roots `security.py:30-49`) | Yes (containment tests) | Model code (Tier 3) reads anything the daemon can read (S-2). `git log/diff` may read a parent repo (S-5). |
| Budget exhaustion | Step and plan caps, `max_retries=2`, `MAX_ITERS=5`, timeouts, output caps, rlimits (POSIX) | Partly (caps) | No cost or token budget; no chat rate limit; no Windows limits; no systemd limits in the platform unit (S-16). |
| Infinite retry | `engine.py:312` (bounded); safety refusals and unknown outcomes are final (`engine.py:291-311`); interrupted queue items are not re-run (`daemon.py:203`) | Yes (`brain/test_audit_fixes_p2.py:260`; `daemon/test_daemon_p3.py:158`) | Re-plan may repeat side effects (Potential 2). |
| Killswitch | Checks before every step; sticky latch; API halt route (`server.py:326-328`); no un-halt route; ExecStartPre | Yes (`test_api_p6.py:62`, `test_daemon_p3.py:140,261`, `test_real_runner_p2.py:32`, `test_build_pipeline_p5.py:120`) | No interruption during a step; child processes not killed (S-4). Safety DB writable (S-1). |
| Daemon restart | `RestartPreventExitStatus=2 3 64 78`; RUNNING marked INTERRUPTED and not re-run (`daemon.py:203-205`); preflight always strict; cooldowns persist | Yes (`deploy/test_enforcement_check_fix.py:129`, `daemon/test_daemon_lifecycle_fix.py:222`) | `Restart=on-failure` restarts after a crash with the autonomy level unchanged. Consider resetting to OBSERVE on unclean start (preflight already checks `autonomy_is_observe` but does not block on it: `bootstrap.py:306`). |
| Child survival | systemd default KillMode=control-group (only when deployed under systemd) | **No** | Timeout kills only the direct child after `setsid`; `app_run` processes are untracked; no Windows job object (S-3, S-4). |
| Credential isolation | `terminal_env` / `isolated_env` scrub env; keyring; secrets never logged | Partly (env scrub tests in tools1, UNVERIFIED by name) | `app_run` and `deploy_ssh` inherit the full environment (S-3; `deploy.py:48-49` passes no env); model code can read `api_token` and keyring files (S-2); HA token over http (S-12). |
| Approval replay | Single-use `spent`, TTL, boot id, epoch, digest and gate binding, proposer-only spend, requester cannot decide (`store.py:156-253`) | Yes (`approval/test_approval_store_p.py:81,143,150,158`) | Not wired in production; per-process epoch breaks the cross-process decide design (S-11). The kernel binding (`_approval_binding`, `mission_runner.py:417-442`) re-checks after approval. |
| Malformed requests | Body cap, strict JSON dict, 401 before routing, type-name-only errors; broker `parse_strict` with frame cap | Yes (`test_api_adversarial_p7.py:92,137`, `test_approval_channel_p.py:93,178`, `tools2/test_tools2_audit_p4b.py:470`) | Chunked or no-length bodies; no socket timeout (S-10). |
| Failed recovery | Recovery dispatcher not injected, so refused; permanent deny; blast radius plus circuit breaker in core | Kernel tests (`test_a4_recovery_integration.py`, `test_mission_runner.py`) | `systemctl restart` and `infra.heal` bypass RecoveryAuthorizer (section 4). |
| Policy bypass | Effective tier = max; no CLI or env preflight bypass (`__main__.py:185-191`); self-review args refused (`infrastructure.py:136-146`) | Yes (`sim/test_sim_preflight_p7.py:36`, `tier3ops/test_ops_kernel_gates_p5.py`) | Policy is protected only by Python against same-uid code (S-1). Scopes decorative (S-7). |

---

## 6. Dependencies (from knowledge only, no network)

- `jarvis_platform/requirements.txt` and `capabilities/requirements.txt` are **completely
  unpinned** (no versions, no hashes). Pin them and use `pip install --require-hashes`; generate
  an SBOM.
- Large native or attack-surface packages: `playwright` (downloads browsers at install),
  `opencv-python-headless` (image and video parsers fed workspace files: `vision.describe_video`
  at Tier 0 parses model-supplied video with OpenCV/FFmpeg, a historically CVE-heavy area),
  `faster-whisper` / ctranslate2, `Pillow`, `reportlab`, `openpyxl`, and `python-pptx`
  (XML parsing; openpyxl and python-pptx use lxml or et_xmlfile, which is fine for writing).
- `psycopg[binary]`, `redis`, `minio`, `pgvector`, `prometheus_client`: unused or optional
  backends. Drop them from the default install to shrink the attack surface.
- `keyring`: the backend varies (plaintext fallback backends exist, e.g. `keyrings.alt`). Check
  which backend is active for the `jarvis` user on Linux; headless Linux often has no Secret
  Service, so it falls back to the environment variable.
- The kernel is standard-library only. Good.

---

## 7. Safe runtime checks for the lead (no state change unless stated)

Run these against a test daemon (VM or sim), not production.

1. `GET http://127.0.0.1:8765/api/state` with **no** `X-Jarvis-Token`: expect 401
   `{"error":"unauthorized"}`. Repeat with a wrong 43-character token: 401.
2. `POST /api/halt` **without** a token: expect 401, and `status` still shows not halted.
   (WARNING: with a valid token this really trips the kill switch.)
3. With the token: `POST /api/autonomy {"level":"ACT_AND_REPORT"}` from a lower level: expect 403
   "raising autonomy is operator-only". `POST /api/approvals/chal_x {}`: expect 409 or 501 with
   `decision_recorded:false`.
4. `POST /api/chat` with `Content-Length: 70000`: expect the connection closed or 401, with no
   mission created.
5. `GET /phone/../../../srv/jarvis/data/api_token` and `GET /phone/%2e%2e/%2e%2e/api_token`:
   expect 404.
6. `OPTIONS /api/state` with `Origin: http://evil.example`: expect no
   `Access-Control-Allow-Origin` header.
7. Start with `JARVIS_API_BIND_LAN=1`: expect `LanBindRefused`. Run `ss -ltnp` / `netstat -ano`:
   only `127.0.0.1:8765` is listening.
8. Child-survival probe (S-4), sim only, using a harmless program: a `code_run` source that starts
   a `sleep 300` grandchild and returns. After the step, `ps -ef | grep sleep` shows whether it
   survived.
9. On the Gate-B VM: `stat -c '%U %a' /srv/jarvis/data/jarvis_{autonomy,safety,audit}.db*` and
   `sudo -u jarvis test -w ...` to confirm S-1 (whether the daemon user can write them).
10. Check whether `/srv/jarvis/app/.git` exists on the VM (S-5 precondition):
    `sudo -u jarvis git -C /srv/jarvis/app/workspace rev-parse --show-toplevel`.
11. Open 50 SSE connections and close them, then watch the daemon's RSS while events flow (S-9).
12. Run `python -m tools.interpreter_trace jarvis_platform` and check that `tools/terminal.py`,
    `tools/_common.py:164`, and `tools/app_builder.py:90` are reported. If not, see Potential 7.

---

## 8. Master vs PR quick split

- **master+PR:** S-1 (data-dir write set, autonomy, audit, checkpoint); S-6 kernel behaviour
  (`write_paths` only); S-15 (capabilities run_python / schtasks).
- **PR-only:** S-2 to S-5, S-7 to S-14, S-16, and all API, approval, and platform-tool
  observations. Master has no `jarvis_platform/`, no API server, and no approval broker.
