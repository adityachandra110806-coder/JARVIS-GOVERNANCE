# FIX-P5 (Tier-3 flows + approval package)

Fixer: Claude agent. Date: 2026-12-10. Source audit: `AUDIT-P5-TIER3.md` (same folder).
Worktree `D:\jarvis-work\audit\wt-fix-p5`, branch `fix/platform-audit-p5`, base `c888993`.
Five local commits, nothing pushed, worktree clean. No kernel file (`core/`, `security/`,
`infrastructure/`) and no file owned by another fixer was edited. No auto-approve or
default-approve path was added. Paths are relative to `01-CORE-ENGINE/`.

## Result in one paragraph

Seven of the eight items are fixed with tests that fail on the base code and pass now. Item 4
is fixed by removal: a tool cannot read the kernel's approval record, so the reviewer field was
deleted, not sourced from it. The exit criterion "each Tier-3 flow completes with its
approvals" is still **NOT MET in production**: no approver is wired, and every approval in
these tests is a scripted callable or the test decide helper (SIMULATED). One sim scenario
(F22) now fails and needs a two-line edit that I was told not to make (see "Sim scenarios").

## Test counts (real runs, this host, Windows)

| Suite | Before (c888993) | After (14c3362) |
|---|---|---|
| `tests\platform` | 411 passed, 12 skipped, 2 deselected, 0 failed | 450 passed, 14 skipped, 2 deselected, **2 failed** |
| Hermetic (`python -m pytest -q`) | 2445 passed, 28 skipped, 23 deselected, 26 xfailed, 2 failed | 2484 passed, 30 skipped, 23 deselected, 26 xfailed, **4 failed** |

Failures after:
- `tests/platform/sim/test_sim_runall_p7.py::test_feature_scenario_passes[F22]` and
  `::test_report_is_tagged_and_lists_gaps` (the aggregate that counts F22). Caused by fix 4;
  expected; see "Sim scenarios".
- `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]`
  and `[sub/AUX:]`: failing before my changes (F-122 strict xfail).

Excluding the F22 pair there are no regressions. The 2 extra skips are new Linux-only /
symlink-permission tests.

Fail-first check: the changed and new test files were run against an unmodified export of
`c888993` in a throwaway folder (since deleted): 35 failed and 1 file failed to import
(`test_approval_kernel_p5.py`, which imports the new API). On the branch the same three folders pass
(approval 92 passed / 4 skipped; tier3build 48 passed / 5 skipped; tier3ops 26 passed).

Not run here: the Linux-only tests (real broker sockets, socket file mode, symlink cases).
They are skipped on this host and remain unverified.

## Issues

| # | Issue | Status | Commit |
|---|---|---|---|
| 1 | BrokerApprover unusable through the kernel | fixed | `5adc62c` |
| 2 | Approval does not bind what executes (app_test, deploy_local) | fixed for the build flow; residuals below | `4036c8d` |
| 3 | Coordination timeout does not stop the agent | fixed | `d42ba40` |
| 4 | infra.heal accepts planner-typed `reviewed_by` | fixed by removal | `ab831be` |
| 5 | Build flow fails at APPROVE_TO_ACT without asking | fixed | `4036c8d` |
| 6 | Challenge not bound to proposer; socket open to any local user | fixed (Linux socket path untested here) | `5adc62c` |
| 7 | `or True`; `test_overall_deadline`; no ops tests through the kernel | fixed | `4036c8d`, `d42ba40`, `ab831be` |
| 8 | Stale / overclaiming notes | fixed | `14c3362` |

### 1. BrokerApprover (`jarvis_platform/approval/client.py`)
- `BrokerApprover.__call__(step, reasons, *, context=None)` now matches the kernel call
  `approver(step, reasons)`. With no `context` it builds the challenge body with the new
  `build_context(step, reasons, binding)` from the step and reasons plus a construction-time
  `ApproverBinding(mission_id, index, route_digest, dispatch, gate)`, then sends CONSUME.
- Any failure to build the body, transport fault, uid mismatch or broker refusal denies.
- Tests (`tests/platform/approval/test_approval_kernel_p5.py`): real `MissionRunner` + real
  `BrokerServer`/`DecisionStore` over the loopback transport. Approved challenge -> step
  dispatched, broker contacted, challenge spent, replay denied. No decision -> denied. Step
  changed after approval -> denied and challenge invalidated. Wrong binding, no binding,
  transport fault, unsupported platform -> denied.
- Limits: not wired into production. The proposer must build the body with the same
  `build_context`. The body's `effective_risk_tier` is the step's declared tier, because the
  kernel does not pass its effective tier to the approver; if the kernel raises the tier the
  digests differ and the step is denied (fail closed).

### 2. Content digest (`jarvis_platform/tier3/build/tools.py`, `agents.py`, `pipeline.py`)
- `tools/app_builder.py` and `tools/deploy.py` belong to another fixer, so the build flow now
  uses two new Tier-3 tools, `app_test_bound` and `deploy_local_bound`. Each requires
  `content_sha256` (SHA-256 over every file path and byte in the app tree) in the step args,
  so the digest is in the kernel's approval content and binding. The tool recomputes the
  digest immediately before running and refuses on any difference; a missing or malformed
  digest, or a tree containing a symlink, is refused.
- The digest comes from the result of the gated write step, is carried to the test step, and
  the tested digest is carried to the deploy step, so deploy is bound to what was tested.
- Tests: the approver sees the digest and it equals the tree on disk; code swapped in while
  the approver is "deciding" is not run (marker file never created) and not deployed.
- Residuals:
  - The approval shows a digest, not the code. A reviewer must open the app dir to read it.
  - A small window remains between the digest check and the copy made inside the unmodified
    underlying tool. `app_test_bound` re-checks after the run; `deploy_local_bound` checks the
    deployed copy when the destination is new.
  - The plain `app_test` / `deploy_local` actions in `tools/` are unchanged and unbound.

### 3. Coordination (`jarvis_platform/tier3/coordination.py`)
- `Worker.start()` wraps the agent's runner. Each task has a cancel state that is checked,
  atomically with an in-flight count, before every `run_step`. On timeout the state is
  cancelled before "timeout" is published. An action already in flight is waited for up to
  `cancel_grace` (default 5 s); if it is still running the result says so.
- Tasks still queued at the Coordinator's overall deadline are cancelled and skipped.
- Tests reproduce audit probe P5: the second action raises `TaskCancelled` and never reaches
  the runner.
- Limits: threads cannot be killed. The check covers actions made through the agent's runner
  from the task's own thread; a handler that starts its own threads is not covered.

### 4. infra review (`jarvis_platform/tier3/ops/infrastructure.py`)
- `reviewed_by` is gone from `heal` / `scale` / `provision`. A step arg that claims review
  (`reviewed_by`, `reviewer`, `approved_by`, `approver`, `approved`, `reviewed`, `approval`)
  is refused. The kernel Tier-3 approval is the only review.
- "Take the reviewer from the approval record" is not possible without a kernel change: the
  dispatcher passes a tool only its args.

### 5. Build at APPROVE_TO_ACT (`jarvis_platform/tier3/build/agents.py`)
- The kernel refuses a tier-2 step at APPROVE_TO_ACT without consulting the approver, and asks
  for tier 3. The engineering agent now re-submits the write once, declared as tier 3, when
  the refusal reason is "requires approval at autonomy". The kernel then asks its approver,
  and the approval content includes the file contents.
- No approver or a denial -> `write awaiting approval denied: ... no approver configured`.
  At OBSERVE / PROPOSE there is no retry and nothing is asked.
- To be aware of: this relies on matching the kernel's reason text.

### 6. Store and server (`jarvis_platform/approval/store.py`, `server.py`)
- `DecisionStore.consume` requires `peer_uid`; only the proposing uid can spend a challenge.
  Anyone else gets "unknown challenge" and cannot invalidate it. STATUS is bound the same way.
- The proposing uid cannot decide its own challenge.
- `BrokerServer`: `allowed_peer_uids=None` now admits only the broker's own uid (nobody where
  that cannot be read); the check is also in `handle()`. The socket is created under umask
  0177 and set to `socket_mode` (default 0600; "other" bits refused). A non-socket at the
  path is refused, not unlinked.
- Behaviour changes other owners should know:
  - A deployment where daemon and broker are different accounts must pass
    `allowed_peer_uids` and a group `socket_mode`.
  - `api/server.py` forwards STATUS for the UI; it now only answers for challenges proposed by
    the API process's own uid.
  - The self-decision refusal and owner-only defaults are stricter than the F-102 build;
    F-102's owner should confirm them.
- Linux-only test for the socket mode exists but has not run.

### 7. Tests
- `test_build_pipeline_p5.py`: `or True` removed; the bus is polled once and every event must
  carry the build's correlation id.
- `test_overall_deadline` now hits the deadline with a real worker and checks the task is not
  run later. The old assertion moved to `test_no_such_agent_without_workers`.
- New `tests/platform/tier3ops/test_ops_kernel_gates_p5.py`: `comm.send_email`, `infra.heal`,
  `learning.apply` through the real `MissionRunner`: deny approver -> denied, nothing done;
  no approver -> denied; scripted approver -> runs. Test names and the approver principal say
  SIMULATED. One test pins the understated-tier case: no approval is asked and only
  `ToolDispatcher` stops it (audit issue 3, kernel-owned, deferred).

### 8. Docs
- `tier3/build/BUILD-NOTES.md`: `app_write_files` is tier 2; bound tools, APPROVE_TO_ACT
  behaviour, cancellation and residuals described.
- `tier3/ops/BUILD-NOTES.md`: ops modules are configured by `ops_wiring.configure_ops`;
  `reviewed_by` removed; production has no approver.
- `approval/BUILD-NOTES.md`: section for the 2026-12-10 fixes.
- `apps/desktop/README.md`: no longer implies approvals can be given from the UI; a 200 from
  the approve call is a status, not an approval.

## Sim scenarios (not edited, per instruction)

| Id | What changes | Why the new behaviour is correct | Exact edit needed |
|---|---|---|---|
| F22 | Fails at "configured service restarted (fake runner)". The mission still ends `done`, but `infra.heal` returns `ok: False`. | The scenario passes `reviewed_by: "sim-reviewer"` in step args. That is the self-asserted review the audit flagged; it is now refused. | `jarvis_platform/sim/scenarios.py` lines 435-436: change the args to `{"service": "sim-web"}` and `{"service": "sshd"}`. Optionally rename the scenario from "(tier 3, reviewed)" to "(tier 3, approved)". I expect F22 to pass with this edit; I did not run it. |
| F25 | Still passes. The pipeline now asks approval for `app_test_bound` / `deploy_local_bound` instead of `app_test` / `deploy_local`. | Same steps, now digest-bound. | None. |

`test_report_is_tagged_and_lists_gaps` fails only because it counts F22.

## Deferred (not attempted)

- Wiring an approver into production `build_daemon` (audit issue 1).
- `jarvis-approve-decide` operator command, enrollment file format, real FIDO2 (F-102).
- Registering platform tools in `core/tool_registry.py` (kernel; audit issue 3).
- Email backend; live WhatsApp, systemctl, docker.
- `learning.apply` approval content and persistence (audit issue 7; not in my brief).
- Wiring the build flow into the daemon; `app_write_files` in `production_dispatcher()`
  (audit issue 10; `__main__.py` is another fixer's).
- Digest binding for the plain `app_test` / `deploy_local` in `tools/`.
- Linux runs of the socket, socket-mode and symlink tests.

## Commits (local only, branch `fix/platform-audit-p5`)

```
5adc62c fix(approval): BrokerApprover works via the kernel approver(step, reasons) call; bind challenges to the proposing peer; owner-only broker socket
4036c8d fix(tier3/build): bind test/deploy approvals to a content digest; request approval for the write at APPROVE_TO_ACT
d42ba40 fix(tier3/coordination): cooperative cancellation so a timed-out agent cannot act after timeout is reported
ab831be fix(tier3/ops): infra tools refuse self-asserted review; ops Tier-3 tools tested through the kernel gates
14c3362 docs(platform): correct stale and overclaiming Tier-3 / approval notes
```

19 files changed, 1187 insertions, 91 deletions.
