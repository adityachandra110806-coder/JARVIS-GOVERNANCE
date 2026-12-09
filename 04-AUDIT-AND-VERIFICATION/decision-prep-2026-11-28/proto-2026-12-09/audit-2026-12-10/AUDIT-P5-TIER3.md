# AUDIT P5-TIER3 (Tier-3 build/ops flows + platform approval package)

Auditor: independent Claude agent, read-only. Date: 2026-12-10.
Code: worktree `D:\jarvis-work\audit\wt-platform`, detached at `c888993` (origin/bundle/platform, PR #84).
Worktree unchanged after audit (`git status --porcelain` count 0).
All paths below are relative to `01-CORE-ENGINE/` unless noted.

## 1. Honest verdict

The Tier-3 code is real, not hallucinated. The build chain, the ops modules and the approval-broker skeleton contain working logic, and their tests make real assertions. (Two tests are exceptions: one assertion is vacuous and one test is misnamed. See issues 11-12.) Every Tier-3 action I traced goes through `MissionRunner.run_step()` and its gates. No platform code auto-approves, and I found no flag or env var that skips approval.

The exit criterion is **"each Tier-3 flow completes with its approvals."** It is **NOT MET in any real (non-test) configuration**. The production daemon (`jarvis_platform/__main__.py:61`) builds `MissionRunner` with **no approver**, so every Tier-3 step is denied ("absence is not consent"). That is fail-closed and safe, but it means no Tier-3 flow can complete in production.

The platform's own F-102 broker (`jarvis_platform/approval/`) cannot approve anything through the kernel yet. The kernel calls `approver(step, reasons)` without the `context` that `BrokerApprover` needs. I confirmed it always returns "context could not be built" and never contacts the broker. The operator CLI (`jarvis-approve-decide`) and the enrollment file format are not written. `OsAssertedAuthenticator` performs no FIDO2 check; it only checks that stdin is a TTY.

So every "Tier-3 flow completes with approval" result (unit tests and sim F18/F19/F20/F22/F25) uses a scripted Python callable as the "human" (`yes()`, `SimOperator`). Those results are **SIMULATED-ONLY**.

The kernel rule "Tier 3 never runs unattended" holds for platform tools only because of two things:
- the step self-declares its tier, and
- `ToolDispatcher` refuses an understated tier after the gates.

`core/tool_registry.py` records none of the platform Tier-3 tools. If a dispatcher does not re-check tiers, a step declaring `risk_tier: 0` for `comm.send_email` is dispatched unattended. I demonstrated this with a stand-in dispatcher.

Further gaps:
- Approval content does not cover what actually runs. `app_test` approval shows only the app name, not the LLM-written code it executes. `learning.apply` shows only a proposal id.
- Coordination timeouts abandon threads that keep acting after the timeout is reported. I confirmed this by running it.
- Personal CTO is a read-only Tier-1 report, not a Tier-3 flow.

## 2. Verdict table

| Criterion / component | Verdict | Evidence |
|---|---|---|
| **Exit criterion: each Tier-3 flow completes with its approvals** | **NOT MET (SIMULATED-ONLY)** | Production runner has no approver (`__main__.py:61`; probe P1 `approver = None`). Completion is only shown with scripted approvers (`tests/platform/tier3build/test_build_pipeline_p5.py:60-61`, `sim/harness.py:46-56`). |
| Kernel rule "Tier 3 never unattended" applied to platform flows | PARTIAL | Kernel GATE 2/4 works (`core/mission_runner.py:985-1068`). But the tier is self-declared, and none of the platform Tier-3 tools are in `core/tool_registry.py` (probe P3c: all `None`). The only backstop is `jarvis_platform/tools/dispatcher.py:71-73`, which runs after the gates. |
| Approval recorded before action / no TOCTOU on step dict | REAL (kernel) | `_ask_approval` writes the approval row before dispatch (`core/mission_runner.py:1703-1773`). The post-approval binding re-check covers args (`:1212-1220`, `:386-400`). |
| Approval covers what executes | PARTIAL | `app_test` content = `{"args":{"name":"todo_app"}}` only (probe P6); the code on disk is not bound. `deploy_local` binds the dir name, not a content hash. `learning.apply` binds `proposal_id` only (`tier3/ops/learning.py:107-109`). |
| Flow 1: app from one sentence (`tier3/build/*`) | REAL logic, SIMULATED-ONLY end-to-end | Pipeline/agents/validators are real (`pipeline.py:92-143`, `agents.py`, `spec.py`). Tests run the real MissionRunner + ToolDispatcher with a fake LLM and a scripted approver. Not wired into the daemon. `app_write_files` is missing from `production_dispatcher()` (`__main__.py:17-21`; confirmed `False`). Works only at ACT_AND_REPORT (probe: APPROVE_TO_ACT blocks at tier-2 write, no prompt). Real LLM: UNVERIFIABLE-HERE (no API key / Ollama). |
| Flow 2: unsupervised improvement (`tier3/ops/learning.py`, + `tools/batch2/self_improve.py`) | PARTIAL | Real propose/apply/rollback over ReflectionEngine (`learning.py:29-85`). `apply` is Tier 3, so it is not "unsupervised" (correct per kernel). Proposals/change log are in memory only, lost on restart (`learning.py:33-35`). Two parallel implementations (learning + self_improve). Approval prompt shows only an id. |
| Flow 3: communicating on owner's behalf (`tier3/ops/communication.py`) | PARTIAL / UNVERIFIABLE-HERE | Draft/tone/context are real (rules-based). `comm.send_email` has no backend in production (`ops_wiring.py:30-31`, `communication.py:97-99`), so it always fails. WhatsApp send = `tools/batch2/whatsapp.py` (other area); needs an authenticated WhatsApp Web session. |
| Flow 4: infrastructure management (`tier3/ops/infrastructure.py`) | PARTIAL / UNVERIFIABLE-HERE | Real argv-list subprocess (no shell) restricted to config-named services (`:19-20`, `:76-80`). `reviewed_by` is a free string typed by the planner, so it is theatre (probe P4: `"anything-the-planner-typed"` accepted). No provisioner. systemctl/docker never run live (fake runner only). |
| Flow 5: multi-agent coordination (`tier3/coordination.py`) | PARTIAL | Delegation/aggregation/isolation are real. A timeout abandons the thread, which keeps running and acting (probe P5). No test runs a gated or Tier-3 step through the Coordinator, so approvals in this flow are unexercised. In-process bus only. |
| Flow 6: Personal CTO (`tier3/ops/cto.py`) | PARTIAL (not Tier 3) | Real Markdown report, honest "unknown" fallbacks. Tool is tier 1 read-only (`cto.py:111`), so there are no approvals to complete. In production, costs/roadmap/test_summary/scanner are not configured (`ops_wiring.py:37-38`), so the report is mostly "unknown". |
| `approval/protocol.py` | REAL | Strict parser, exact-key body, framing. Unit-tested (`tests/platform/approval/test_approval_protocol_p.py`). |
| `approval/store.py` | REAL (with gaps) | BEGIN IMMEDIATE state machine, TTL, single-use spend, HALT/enrollment checks. Consume is not bound to the proposer peer (probe P7). |
| `approval/decide.py` | PARTIAL / STUB auth | Decision logic is real. `OsAssertedAuthenticator` only checks a TTY (`decide.py:35-43`). No CLI entry point. Enrollment format not defined (BUILD-NOTES:33-35). |
| `approval/server.py`, `client.py` | PARTIAL; real sockets UNVERIFIABLE-HERE | 3 real-socket tests skipped on Windows ("needs AF_UNIX + SO_PEERCRED"). Never run on Linux (BUILD-NOTES:30). `BrokerApprover` unusable via the kernel (no context passed; probe P2). |
| F-102 grade approval claimed? | No false claim found | `approval/__init__.py:1` says "UNVERIFIED BUILD; not wired"; `INTEGRATION-P7.md:74` and `sim/LAST-RUN-REPORT.md:293` list FIDO2/F-102 as not done. Minor overclaim: `apps/desktop/README.md:5` "Tier-3 approvals appear as pop-ups" (there is no approve path; see issue 13). |

## 3. Candidate issues

1. **High**: No Tier-3 flow can complete in production; the exit criterion is met only with scripted approvers.
   - Where: `jarvis_platform/__main__.py:61` constructs `MissionRunner(rt, mid, disp, ledger=...)` with no `approver`.
   - Effect: every Tier-3 step is DENIED (`core/mission_runner.py:1708-1719`). Fail-closed, so not a safety hole, but the P5 criterion is SIMULATED-ONLY.
   - Confirmed: probe P1 printed `approver = None`.

2. **High**: The platform's F-102 broker cannot approve anything through the kernel.
   - `BrokerApprover.__call__` needs `context=` (`approval/client.py:59-68`). The kernel calls `self.approver(step, list(reasons))` (`core/mission_runner.py:1736`) without it.
   - Effect: the approver always returns `(False, "context could not be built", None)`, with zero transport calls.
   - Confirmed: probe P2 (status `denied`, transport calls 0) and a direct call.
   - BUILD-NOTES S2/S5 deferrals admit this. The operator CLI and enrollment format are also missing (`approval/BUILD-NOTES.md:33-35`).

3. **High**: The kernel "Tier 3 never unattended" rule is not anchored for platform tools.
   - None of `comm.send_email`, `whatsapp.send`, `infra.heal`, `learning.apply`, `app_test`, `deploy_local` or `self_improve.apply` is in `core/tool_registry.py` (probe P3c: all `None`).
   - So `validate_step` cannot catch an understated tier (`core/mission_runner.py:490-505`), and GATE 2/4 trust the step's own `risk_tier`.
   - The only backstop is `ToolDispatcher.__call__` (`tools/dispatcher.py:71-73`), which runs after the gates. With `risk_tier: 0` the audit records tier 0 and no approval is asked.
   - Confirmed by probe P3:
     - Via `ToolDispatcher`: `failed | tier recorded 0 | dispatch raised`, email not sent.
     - Via a dispatcher that does not re-check tiers (`P3b`): `dispatched | tier 0 | sent: 1`. A Tier-3 email went out unattended.
   - Sim S07 confirms only the dispatcher backstop (SIMULATED).

4. **High**: The `app_test` approval does not show or bind the code it executes.
   - The approval content is `{"action":"app_test","args":{"name":"todo_app"},...}` (probe P6).
   - The LLM-authored files are written by tier-2 `app_write_files`, unattended at ACT_AND_REPORT (`tier3/build/agents.py:96-99`). A human approving "run tests for todo_app" never sees or binds the code.
   - The build notes admit `app_test` "is not a sandbox" (`tier3/build/BUILD-NOTES.md:7`; `test_build_tools_p7.py:142-144`).
   - Same pattern for `deploy_local`: it binds the dir name, not a content hash.

5. **Medium**: Coordinator timeout does not stop the agent.
   - `Worker._on_task` joins a daemon thread with a timeout, reports "timeout", and abandons the thread (`tier3/coordination.py:81-86`). The thread keeps running and can still call `runner.run_step` concurrently with later tasks on the same runner.
   - Confirmed: probe P5 (`acted before report? False`, then `acted AFTER timeout report: True`). Admitted in BUILD-NOTES:7.

6. **Medium**: `infra.heal/scale/provision` "manual review" is self-asserted.
   - `reviewed_by` is any non-empty string in the step args (`tier3/ops/infrastructure.py:76-78`), and the planner/LLM can supply it.
   - Confirmed: probe P4 dispatched `systemctl restart web` with `reviewed_by="anything-the-planner-typed"`. The tier-3 approval is the only real control; the docstring "without it nothing executes" (`:3-5`) overstates.

7. **Medium**: `learning.apply` approval shows only `proposal_id`, and proposals are in-memory.
   - The prompt does not show the before/after strategy diff (`tier3/ops/learning.py:107-109`).
   - `LearningManager._proposals` and `changes` are process memory (`:33-35`). After a restart, `learning.rollback` reports "nothing to roll back" even though `reflection.revert` could work.
   - It duplicates `tools/batch2/self_improve.py`.

8. **Medium**: The build flow only works at ACT_AND_REPORT.
   - At APPROVE_TO_ACT, tier-2 `app_write_files` is a level refusal (not approvable), so the build fails with no approval prompt.
   - Confirmed by probe: `failed engineering: write blocked: blocked_by_autonomy: tier 2 requires approval at autonomy APPROVE_TO_ACT (app_write_files) asked: []`.
   - A one-sentence app therefore needs the daemon at its highest autonomy level.

9. **Medium**: Broker store/server bind no peer to a challenge.
   - `DecisionStore.consume` does not check that the consumer is the proposer (`approval/store.py:183-237`; probe P7: consumed by an unrelated caller).
   - `BrokerServer(allowed_peer_uids=None)` admits any local UID by default (`server.py:39,48,93`). `bind()` sets no socket file mode (`server.py:110-117`).
   - Any local user who can reach the socket can PROPOSE (fill caps, DoS) or spend an approved challenge if they know its id and body digest.
   - Nothing stops the requester's UID from being the decider: the store records `peer_uid` and `sudo_uid` but never compares them (probe P8: 1001 vs 1000).

10. **Medium**: The build flow is not wired into production.
    - `BuildPipeline` has no production caller (only `sim/scenarios.py:465-470`).
    - `production_dispatcher()` lacks `app_write_files` (`__main__.py:17-21`; confirmed `'app_write_files' in actions == False`).
    - A daemon mission using the build tools fails at the write step. BUILD-NOTES admit "no CLI/daemon wiring".

11. **Low**: Vacuous test assertion. `tests/platform/tier3build/test_build_pipeline_p5.py:138` ends with `... or True`, so the correlation-id check can never fail.

12. **Low**: Misnamed test. `test_overall_deadline` (`tests/platform/tier3build/test_coordination_p5.py:51-60`) passes an empty worker list, so it asserts "no such agent" and never exercises the overall deadline path (`coordination.py:126-139`).

13. **Low**: Stale or overclaiming docs.
    - `tier3/build/BUILD-NOTES.md:4` says `app_write_files(1)`; the code is tier 2 (`tools.py:79`).
    - `tier3/ops/BUILD-NOTES.md:11` says the ops modules are NOT configured by `build_daemon`; `ops_wiring.configure_ops` now does this (`__main__.py:67-68`).
    - `apps/desktop/README.md:5` says "Tier-3 approvals appear as pop-ups". The API approve POST only forwards STATUS and returns HTTP 200 with the status (`api/server.py:82-84, 343-351`), so a UI could read 200 as approved.

14. **Low**: There are no tests through MissionRunner for the ops Tier-3 tools.
    - `tests/platform/tier3ops/test_ops_p5.py` exercises `ToolDispatcher` directly with self-declared tiers. No unit test shows `comm.send_email`/`infra.heal`/`learning.apply` being asked/denied by the kernel gates. Only sim scenarios do (SIMULATED).

15. **Low**: `decide.py` authentication is an OS-trust stand-in.
    - `OsAssertedAuthenticator.authenticate` returns `stdin.isatty()` and ignores uid/principal (`decide.py:42-43`).
    - The docstring "FIDO2 + password is done by the OS" depends on deploy files (sudoers + pam_u2f) that are not in this branch (BUILD-NOTES S6 deferred).

Security checks with no issue found:
- infra uses argv lists and `shell=False`.
- Service names are regex-validated at config time.
- `app_write_files` path containment uses `security.path_containment`. The symlink tests skip on Windows and must run on Linux.
- No secrets in these files.
- No pickle/eval in scope.
- The approval protocol rejects duplicate keys, NaN and over-size frames.

## 4. Commands run and real output

1. Tests:
   ```
   cd 01-CORE-ENGINE
   python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\audit\tmp-p5tier3 tests\platform\tier3build tests\platform\tier3ops tests\platform\approval -rs
   ```
   Result: **125 passed, 7 skipped in 11.34s**. Skips:
   - 3 symlink tests (`test_build_tools_p7.py:61`, no symlink permission)
   - 1 POSIX rlimit test (`:124`)
   - 3 real-socket broker tests (`test_approval_channel_p.py:134,151,168`, need AF_UNIX + SO_PEERCRED)

   The Tier-3 security-relevant symlink and socket paths are therefore UNVERIFIED on this host.

2. Probe script (scratchpad `p5_probe.py`, all state under `D:\jarvis-work\audit\tmp-p5tier3\probe`), with `PYTHONPATH=01-CORE-ENGINE` and `PYTHONDONTWRITEBYTECODE=1`:
   ```
   P1 production runner approver = None
   P2 BrokerApprover via kernel: denied | tier 3 approval refused: ... | transport calls: 0 | sent: 0
   P3 understated tier0 send_email, no approver: failed | tier recorded 0 | dispatch raised | sent: 0
   P3b same via naive dispatcher: dispatched | tier 0 | sent: 1
   P3c kernel tool_registry tiers: {all seven platform tier-3 actions: None}
   P4 infra.heal with planner-typed reviewed_by: dispatched [['systemctl','restart','web']] asked: ['infra.heal']
   P5 report: timeout timed_out True acted before report? False
   P5 agent acted AFTER timeout report: True
   P6 app_test approval content: {"action":"app_test","args":{"name":"todo_app"},...}
   P7 consume by unrelated caller (no peer check in store): True dec_... owner
   P7b BrokerServer allowed_peer_uids default: None
   P8 store row peer_uid vs sudo_uid recorded: 1001 1000
   ```

3. Production dispatcher and `BrokerApprover` without context:
   - `production_dispatcher()` has 53 actions; `app_write_files` is absent (False).
   - `BrokerApprover(...)({'action':'x'}, ['r'])` returns `(False, 'context could not be built', None)`.

4. Build at APPROVE_TO_ACT (`p5_probe2.py`): `False failed engineering: write blocked: blocked_by_autonomy: tier 2 requires approval at autonomy APPROVE_TO_ACT (app_write_files) asked: []`.

5. Sim (SIMULATED; scripted operator approves):
   ```
   python -m jarvis_platform.sim run-all --only F18,F19,F20,F22,F25,S02,S07 --report D:\jarvis-work\audit\tmp-p5tier3\sim-report.md
   ```
   Result: `[SIMULATED] 7/7 PASS; safety 2/2`.

6. `git -C D:\jarvis-work\audit\wt-platform status --porcelain`: 0 lines (worktree untouched).

Not done here (needs things this laptop lacks):
- Linux run of the broker socket tests and the symlink tests.
- Live systemctl/docker.
- A real LLM provider (API key or Ollama).
- An authenticated WhatsApp session.
- An email backend.
- sudo + pam_u2f / FIDO2 key.
