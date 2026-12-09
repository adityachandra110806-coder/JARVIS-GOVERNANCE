# Independent review: platform audit fixes, 2026-12-10

- Branch `fix/platform-audit-1210`, HEAD `7527a42`, worktree `D:\jarvis-work\audit\wt-integrate`, base `c888993`.
- Reviewer: Claude (independent agent; did none of the fix work). Read-only: nothing edited, committed or pushed. No VM touched, no network.
- Paths below are relative to `01-CORE-ENGINE\` unless they start with `deploy\` or `apps\`.

## Verdict: PASS-WITH-FIXES

The integration does what the FIX reports say for every High and Medium they mark fixed. I found no weakened safety check, no auto-approve path and no kernel change. One Medium issue is real: an UNCONFIRMED WhatsApp send can be re-sent by automatic revision. Two owner-decision details are only partly met (the app does not show the objection log status; the standalone `api` process writes no "objection log OFF" audit row). The rest are Low.

## Confirmed problems

| # | Sev | File:line | What | How confirmed | Suggested fix |
|---|---|---|---|---|---|
| 1 | Medium | `jarvis_platform/tools/outcome.py:64-71` with `jarvis_platform/tools/batch2/whatsapp.py:147-151`, `jarvis_platform/mission/engine.py:301-309` | An UNCONFIRMED WhatsApp send (`ok: False`, error "UNCONFIRMED: ... check the chat before retrying (a retry may send it twice)") becomes a **retriable** `ToolFailed`. The text contains no refusal marker. The Mission Engine therefore re-plans automatically, up to `max_retries=2`, and a new plan can include `whatsapp.send` again. This is the double send that owner decision 5 is meant to prevent. `@safe` (`batch2/_common.py`) also turns any exception raised after Enter (in `deliver()` polling or `ctx.close()`) into a retriable `ok: False`. Today this is **latent in production**: tier 3 needs an approver and none is wired, so each re-send would need a fresh human approval. In the sim (scripted approver) it is live. | Probe `scratchpad\probe_wa.py`: the tool returns `{'ok': False, 'error': 'UNCONFIRMED: ...', 'delivery': 'UNCONFIRMED'}`; `check_result` raises `ToolFailed: whatsapp.send: tool reported failure: ...`; `is_non_retriable(...)` is `False`. | Make any non-idempotent send whose outcome is unknown final. For example: `check_result` treats `delivery == "UNCONFIRMED"` (or a generic `"retriable": False` key) as non-retriable (a `ToolSafetyRefused`-like class, or a new `ToolOutcomeUnknown` added to `NON_RETRIABLE_ERRORS`). Add an engine test where the WhatsApp sender returns UNCONFIRMED once, the approver approves everything, and the send happens exactly once. |
| 2 | Low (owner-decision gap) | `apps/desktop/src/App.tsx:57`, `apps/phone/app.js:16-17`, `apps/contract/api-contract.json:53-58` | Owner decision 6 says "status **and the app** show 'objection log: OFF (reason)'". The API now returns `objection_log` (`api/server.py` `_state`, `daemon/state.py:66`), but neither app renders it. The desktop app shows only HALTED/RUNNING/OFFLINE; the phone app picks only daemon/halted/autonomy/current_mission/queue. The contract does not list `objection_log`. | Grep of `apps\` for `objection`: no match. Read both render sites. | Add `objection_log` to the contract and show it in both apps (for example a pill that turns red on "OFF ..."). |
| 3 | Low | `jarvis_platform/daemon/daemon.py` `authorize_missions()` (about line 159-170) versus `start()` (about line 184-190) | The standalone `python -m jarvis_platform api` process can run missions through `/api/chat`. Its daemon object is built by the same `build_daemon()`, so it has the same objection hook. But only `start()` writes the `objection_log_off` AuditLog row; `authorize_missions()` does not. With the log off, a standalone API process runs missions without the required audit row. (Status still shows it.) | Code reading of both methods. | Write the same `_audit("objection_log_off", "info", ...)` in `authorize_missions()`. |
| 4 | Low | `jarvis_platform/tools/dispatcher.py:128-133` | `build_production_daemon()` (public, exported in `tools/__init__.py`) builds `discover_tools() + ops_specs()` **without** the build tools. `__main__.production_dispatcher()` now includes them. Two "production" wirings disagree. Not unsafe: both get the principal and are wrapped by CheckedDispatcher in `build_daemon`. | Code reading; grep shows no in-repo caller other than the export. | Make it call `production_dispatcher()`. |
| 5 | Low | `jarvis_platform/sim/scenarios.py` F17, second goal | `state(m2) == "failed"` for `git status` outside a repository passes for **any** failure, including a refusal at planning or dispatch. The old check that a read-tier command was actually dispatched is gone. Not a loosening of a safety check, but this check can no longer tell "ran and failed" from "never ran". | Read the scenario. | Also assert `s.disp.of("terminal_read")` has one call with `result.returncode == 128` (or init a git repo and assert success). |
| 6 | Low (cosmetic) | `jarvis_platform/tier3/build/tools.py:13` | The module docstring contains a literal TAB: `(\tree_digest)` was written in a non-raw string, so `\t` became a tab. | Select-String for a tab character found line 13. | Write `tree_digest` (no backslash). |

Residuals that the FIX reports already list as deferred are not repeated above: no sandbox for code_run/app_run, `git commit`/`git add` hooks and filters at tier 2, unbound plain `app_test`/`deploy_local` still registered at tier 3, no approver wired (F-102), no kernel-recorded tiers for platform tools, Postgres/Redis/MinIO unused, word-hash "semantic" memory, dead World Model.

## UNCONFIRMED (could not prove either way)

- WhatsApp `deliver()` evidence logic (`whatsapp.py`, `OUT_SEL` bubble count before vs after). WhatsApp Web virtualises the message list, so a count can drop or stay level when older bubbles unload, and that would give false UNCONFIRMED results. It has only been run against fakes and the sim page, as the module itself says.
- Tauri `read_token` (`apps/desktop/src-tauri/src/main.rs`): it reads correctly, but it was never compiled here (no Rust toolchain).
- The broker's Linux socket path (umask, 0600, `SO_PEERCRED`) and the systemd unit: not run on Linux/systemd here.
- `RestartPreventExitStatus` handling with `daemon --api` plus hold-on-halt and SIGTERM. I read the code but did not run it under systemd.

## Claims verified as true

Kernel and integration:
- **Kernel untouched.** `git diff c888993 HEAD -- 01-CORE-ENGINE/core 01-CORE-ENGINE/security 01-CORE-ENGINE/infrastructure` is empty. `deploy\env\jarvis.env.template`, `02-DOCUMENTATION\` (the runbook) and `CLAUDE.md` are also unchanged (owner decision 1).
- **Conflict resolution is correct.** `__main__.production_dispatcher()` = `ToolDispatcher(discover_tools() + ops_specs() + list(build_tools), principal=daemon_principal())`. Both the build tools and the construction-bound principal are kept.
- **`build_daemon` composes correctly:**
  - The scoped ToolDispatcher is wrapped in `CheckedDispatcher`.
  - The same wrapped dispatcher feeds both `MissionRunner` and `_PlannerAdapter(get_provider(), disp)`.
  - `tool_catalog()` walks `.inner` to reach the specs.
  - A tool with no usable tier is catalogued as tier 3.
  - The objection hook is passed to the engine, and `state.objection_log` is set.
  - No approver is wired, and there is no default approval anywhere.

H0, ok=False recorded as success (fixed):
- `outcome.check_result` raises only when `ok is False`.
- Refusals become `ToolSafetyRefused` and are final; other failures become `ToolFailed` and are retriable.
- The engine finishes FAILED on `ToolRefused`/`ToolSafetyRefused`/`ToolError` without re-planning, and records an objection.
- `CheckedDispatcher` re-raises dispatcher refusals and never swallows them.

H4, H5, H6 (fixed):
- `planner/factory.py` `plan_with_catalog` always sets `ctx["tools"]`, so `plan_and_validate`'s allowlist check always runs. Unknown actions are refused.
- The high-risk set is tier >= 3, and the cap is enforced.
- `risk_tier = max(declared, registered)`; a non-integer tier is refused. Revisions go through the same adapter.
- The `ToolDispatcher` tier backstop is still in place.

H1, H3, M38 (fixed):
- API approval POST never returns 2xx: 409 without a broker, 501 with `decision_recorded: false`. The decision body is never forwarded.
- LIST/SHOW go to the operator socket and STATUS to the request socket. A failed LIST returns `broker:false` plus an error, not an empty list.

H2, M37 (fixed):
- `BrokerApprover.__call__(step, reasons, *, context=None)` matches the kernel's call signature. It rebuilds the body from the step plus a construction-time `ApproverBinding`, and every failure denies.
- The broker admits only its own euid by default. The socket is 0600, created under umask 0177, and a non-socket file at the path is refused.
- STATUS/CONSUME are bound to the proposer's uid, and the requester cannot decide its own challenge.

H7, M36 (fixed for the build flow):
- `app_test_bound`/`deploy_local_bound` (tier 3) require `content_sha256` in the step args, so the digest is part of what is approved.
- The tree digest is recomputed before (and, for test, after) the run, and symlinks or special files are refused.
- `act_or_request_approval` only raises the declared tier to 3 after the kernel's "requires approval at autonomy" refusal. I checked against `core/autonomy.py:168-175` and `core/mission_runner.py:1000`: OBSERVE/PROPOSE produce different text and are never retried. Raising a tier is not a bypass.

H8 (fixed):
- `/api/chat` is refused (503) unless `d.mission_refusal()` is None. That needs `_started` or `_authorized`, no latch and no halt, and it fails closed if the gate raises.
- The standalone `api` runs the same `_check_start()` (halt plus strict preflight) and does not touch queue rows.
- In-API halt latch is sticky. `/api/chat` is the only route that creates missions.

H9, H10 (fixed by tier):
- `("python","-m")` moved from EXEC (tier 2) to ADMIN (tier 3). `python -m pip` is refused at every tier.
- pytest runs as `sys.executable -I -m pytest -p no:cacheprovider`, and every terminal command gets the allowlisted `terminal_env()`.

H12, owner decision 4 (fixed):
- `smarthome.required_tier` gives tier 2 only when the service domain and every target entity domain are in {light, switch, fan, media_player, input_boolean} and the service is not in `TIER3_SERVICES`.
- Area/device/floor/label or unknown target keys are tier 3. A call with no target raises.
- `smarthome.control` refuses any call that needs tier 3.

H13, H14 (fixed):
- `repeat_s` must be between 60 s and 10 years; the next due time is computed arithmetically.
- A bad row is marked failed, recorded in `last_errors` and published, and the other rows still fire.
- The daemon tick reports `scheduler_error`.

H15, M27, owner decision 5 (fixed, fake-tested only):
- Headed by default; headless pointed at `*.whatsapp.com` is refused; a headed browser on Linux with no DISPLAY is refused.
- Only the exact string `"SENT"` gives ok; anything else gives `ok: False` with the "check the chat before retrying" text. Problem 1 above is about what the engine does next.

H17, H18, H19 (H17 and H18 fixed, H19 deferred):
- The unit's `ReadWritePaths` now includes the workspace; `EnvironmentFile=-/etc/jarvis/jarvis-platform.env` is loaded after `jarvis.env`; `RestartPreventExitStatus=2 3 64 78`.
- `deploy/check/enforcement_check.py` parses the real `core/bootstrap.py:191-203` output format. I checked the `[ok  ] name = True` lines, the check names, `BLOCKERS:`, `Preflight passed.` and `halted:` against the source. It no longer trusts the bare words ENFORCED or NOT ENFORCED.
- H19 (CODEX/SYSTEMCTL bin) is listed as deferred.

H16, owner decision 1 (fixed by workaround):
- `deploy/env/jarvis-platform.env.example` sets `JARVIS_PLANNER_PROVIDER=fake`; the template and runbook are untouched.
- An unknown provider exits 78 with a clear message (`__main__.planner_config_error`).

H20 (fixed):
- `ProviderUnavailable` exists, and the eval harness has UNAVAILABLE/PARTIAL statuses and a non-zero exit (I read the code; I did not run a real provider).

Medium issues:
- **M1, owner decision 3.** `DAEMON_SCOPES` is an explicit frozenset (31 names). `ToolDispatcher` refuses any tool whose registry `required_scopes` are not all held by the construction-bound principal; with no principal, every scoped tool is refused. The principal is never read from the step.
- **M2, M3.** Permissions normalise the resource (NFKC, strip, casefold; whitespace or control characters give a deny). Invalid tiers are denied.
- **M10, owner decision 6.**
  - The log is ON by default in `<data>/objections`; `JARVIS_OBJECTION_LOG=0/off/false/no/disabled` turns it off.
  - When it cannot be opened, status reads `OFF (could not open the log: <Exc>)`, never a silent fallback.
  - The daemon writes an AuditLog row at `start()` when it is off. It records only and never blocks.
  - Probe `scratchpad\probe_obj.py`: default `ON`; off gives `OFF (disabled by JARVIS_OBJECTION_LOG)`; a bad dir gives `OFF (could not open the log: FileExistsError)`.
  - Problems 2 and 3 above are the gaps.
- **M12.** The original context is merged into revision context, and refusals are not re-planned.
- **M18.** Lifecycle rows go through `audit.record_authorization`; the daemon refuses to start if the start row cannot be written.
- **M26.** Single-file scan works, and the `GITHUB_TOKEN` pattern was added.
- **M28, M29.** Sync goes only to the configured peer (https, or loopback http only by explicit code flag); future timestamps more than 300 s ahead are rejected; an empty key is refused.
- **M32.** `vision.look` is tier 3.
- **M33.** Coordinator timeout cancels before reporting; `_CancellableRunner` refuses `run_step` after cancel; pending tasks are skipped late.
- **M34.** Self-asserted `reviewed_by`/approver keys are refused with PermissionError, which is classed as a refusal.
- **M39, M40.** `hold_on_halt` keeps the API up after a halt, and phase stays "halted".
- **M44, M45.** The sim is now wired like production: principal, CheckedDispatcher, catalog-checked planner and chat mission gate. The scripted approver is still sim-only, which is expected.

No weakened checks (item 2):
- I found no refusal turned into an allow, no tier lowered, and no check removed or made skippable.
- Tiers only went up: `python -m` 2->3, `vision.look` 2->3, smart-home allowlist.
- The removed `reviewed_by` requirement is replaced by an outright refusal plus the kernel's tier-3 approval; it was never a real control.
- Broad `except Exception` additions: `BrokerApprover` (denies), `_missions_blocked` (refuses), `build_objection_hook` (visible OFF), scheduler row isolation (marks failed and reports), `make_approval_hooks` SHOW (row still listed without detail). All fail closed or are visible.

No approval bypass (item 3):
- No production approver, no default-approve.
- New env vars (`JARVIS_OBJECTION_LOG`, `JARVIS_APPROVAL_OPERATOR_SOCKET`, `JARVIS_SYNC_PEER_URL`) cannot approve anything.
- A step arg can only raise a tier: the floor is `max()`, and `act_or_request_approval` sets the tier to 3.

Sim edits (item 6):
- F04, F17, F22, S01, S04 and S07 each changed because the behaviour became correct, and each is stronger or equivalent: F22 adds two negative checks, S07 now checks the operator was asked and the dispatcher was never reached, F17 adds a negative pip check.
- F10 support: the sim page now draws an outgoing bubble, and the fallback sender returns SENT.
- Only the F17 second goal is weak (problem 5).

New tests (item 7):
- No `or True`. `assert True` appears only as the body of a generated workspace test file.
- Skips are platform-conditional (PowerShell, POSIX sh, symlink permission).
- The removed assertions were the old vacuous ones (`or True`), behaviour that intentionally changed (fake 200 approval, `reviewed_by` heal, push to any URL), or newline-only diffs.

Test runs (from `01-CORE-ENGINE`, basetemp under `D:\jarvis-work\audit\tmp-review-*`):
- `tests/platform/sim`: **48 passed**.
- `tests/platform --ignore=tests/platform/sim`: **629 passed, 15 skipped, 2 deselected**.
- Total 677 passed / 15 skipped, which matches the integrate commit's claim.
- (A first run errored only because I pointed basetemp at a parent directory that did not exist yet.)
- The kernel suite was not run, by instruction.

## Not verified

- Anything against real services: Claude/Ollama planner, WhatsApp Web, Home Assistant, Redis, Linux broker sockets, systemd, WSL scripts, the installer, the Tauri build.
- The full hermetic kernel suite on this HEAD (not run, to avoid clashing with the parallel run).
- `deploy\installer\build-installer.ps1`, `deploy\wsl\bootstrap-in-wsl.sh`, `deploy\compose\up.ps1/up.sh`, `bus\redis_bus.py`: diffs skimmed or not read in detail.
