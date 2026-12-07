# G0 DESIGN (PAPER ONLY): F-102 / F-118 authenticated Tier-3 approval for `/route`, r1a (final copy)

STATUS: worker draft, paper only. **r1a is r1 plus required edits E1-E5 only**, as ruled ACCEPT WITH REQUIRED EDITS in `wave5-2026-12-07/COUNCIL-f102-design-review-1207-r1/RESULT.md`, which also ruled that the WAVE3:43 hold does not apply to this paper (see the closing table). Pinned to `aec1c878fde45c68620283d60f312f44b1f5aeeb` (verified as `origin/master`). Paths under `core/`, `security/`, `tests/` are relative to `01-CORE-ENGINE/`. Every `file:line` is at `aec1c87`. Nothing was edited, run or installed. Ruled by: none. Council disposition pending; Aditya may overrule; second-person check pending (Javed).

## 0. PASS CRITERIA (verbatim, for the reviewer)

PC1 states the threat precisely (who can assert approval today, with file:line at aec1c87); PC2 the mechanism binds approval to an authenticated human act the daemon/caller cannot forge (state the trust root and why the jarvis UID cannot produce it); PC3 approval binds to the exact step/plan digest, reasons (F-118) and a freshness/nonce, single-use; PC4 fail-closed on every error path, no new bypass, no weakening of existing checks; PC5 interfaces and files to change listed, protected files named as needing ruled scope; PC6 tests and evidence that would prove it, including negative tests; PC7 dependencies/holds stated honestly (F-093 hold, F-105, NTI building blocks reuse); PC8 every code claim cites aec1c87 file:line accurately.

**Scope claim, stated once.** Broker decisions cannot be forged by the `/route` caller, the `jarvis` UID or the orchestrator account, and the `/route` → F-108 path accepts only decisions the broker has spent. This is **not** a claim that the runner gate as such is unforgeable by `jarvis`: any process running as `jarvis` or the orchestrator can build `MissionRunner(approver=...)` with its own approver, reach `_ask_approval` (`core/mission_runner.py:1736-1772`) and write an audit approval row naming any actor. That injected-approver path is an F-093/F-105 residual (§8). Consent evidence therefore means a `decision_id` reconciled against the broker decision log, not an audit approval row alone. The design does **not** claim that no Tier-3 effect can happen without consent. That stronger claim needs the effect domain withheld from every identity that can skip the runner (the F-093 tool-start cutoff and F-105/O2). This narrowing is deliberate. It is how this paper avoids the F-093 dependency that stopped the CP-05 r2 design (§8).

## 1. Threat and current behaviour

**Who asserts approval today.** The approval decision, the principal and the digest are all fields of the stdin JSON payload. `main()` reads stdin (`core/route_entrypoint.py:579-581`). `run_one_step()` takes `payload.get("approval")` and builds `FixedApprover(approval["approved"], approval.get("note"), approval.get("step_id"), index, approval.get("principal"), mission_id=..., content_digest=approval.get("content_digest"))` (`core/route_entrypoint.py:516-524`). `FixedApprover.__call__` checks two things. The step ID must match `step_id_for()` (`:284-291`). The digest must equal `approval_digest(mission_id, index, step)` (`:292-294`). It then returns the stored answer and principal (`:295`). `approval_digest` is a public, unkeyed SHA-256 over mission, index and step (`:209-220`). Its own docstring says "It is not a signature: the caller remains responsible for real consent" (`:213`). Anyone who can write the payload can therefore compute a valid digest and set `"approved": true, "principal": "<any name>"`. The payload writer is the orchestrating model session following the `/route` skill, or any process that can start `python -m core.route_entrypoint`. The skill tells the model to ask a human first (`~/.claude/skills/route/SKILL.md:195-211`), but that is prose, and nothing in code checks it.

**How the runner consumes it.** A step with no declared tier counts as Tier 3 (`core/mission_runner.py:147-149`). At Gate 2, a Tier-3 step the dial cannot admit is routed to human approval when the dial still permits Tier 0 (`:985-1002`). Gate 4 builds the reason list (`:1036-1059`) and calls `_ask_approval()` (`:1060-1062`). That calls `self.approver(step, list(reasons))` (`:1736`). It checks the return shape and that the flag is exactly a bool (`:1737-1752`). It takes the returned string as `approving_principal` (`:1753-1757`) and writes an approval audit row with `actor=approving_principal` (`:1767-1772`). The principal is caller text recorded as the audit actor. The existing test codifies this. It dispatches a Tier-3 step on a supplied approval whose principal is `"route-test-operator"` (`tests/test_route_entrypoint.py:286-295`).

**F-118 (reason binding).** `FixedApprover.__call__` receives `reasons` but never reads them (`core/route_entrypoint.py:283-295`). The same approver instance answers Gate 4 and Gate 5 (`core/mission_runner.py:1060`, `:1102`). Gate 5 can add a fresh, independent reason: `"recovery guard denied: ..."` (`:1085-1087`). It then gets the same stored answer, and `_ask_approval` records those new reasons under the caller's principal (`:1766-1772`). The digest covers mission, index and step only, with no reasons and no gate (`core/route_entrypoint.py:216-218`).

**Adjacent, not merged.** Raising autonomy accepts a caller-supplied `operator=True` bool (`core/autonomy.py:102-121`) (F-020/F-049 class). The `sandbox_mode`, `model` and `timeout_seconds` values are caller-configurable through the payload (`core/route_entrypoint.py:327-335`). An approval should therefore bind them, but they are not F-102 itself. `core/tool_registry.py:27-47` records Tier 3 for `run_python` and `schedule_task` (`:29,40`) and Tier 1 for `unschedule_task` and `check_task_exists` (`:42,44`). Every other entry has `risk_tier=None`, so it adds no registry tier; a step for such an action that declares no tier falls to the Tier-3 default.

## 2. Options considered

| Option | Verdict | Reason |
|---|---|---|
| A. Signed approval tokens (operator key outside the `jarvis` UID; runner verifies) | Rejected for v1 | The H0 kernel is stdlib-only (CLAUDE.md). Stdlib has no asymmetric signatures. An HMAC token needs the verification key inside the verifier, so a `jarvis`-side verifier holding the key could mint tokens. A bearer token also needs its own spend-once store. Adding `cryptography` is a dependency decision for the owner. |
| B. Approval broker under its own UID, with a root-installed socket (the NTI halt-channel pattern) | **Recommended (transport + store)** | Decisions live in a store that `jarvis` cannot write. The runner never verifies a token itself. It asks the broker to atomically *spend* a decision for an exact digest, and authenticates the broker by kernel peer credentials. It is stdlib-only on the JARVIS side (`AF_UNIX`, `SO_PEERCRED`, `sqlite3`). |
| C. OS authentication: `sudo`/PAM prompt (optionally FIDO2 via `pam_u2f`) | **Recommended (human act)** | The human proves presence to a setuid-root OS component that JARVIS code does not contain. With caching disabled and a hardware user-presence factor, no software running as `jarvis` or as the model can produce the act. |
| D. Out-of-band TOTP | Rejected as sole root | Six digits can be relayed or phished through the same chat the model controls. Verification would need the TOTP seed in a verifier, which reduces to option B anyway. It could be an optional second factor. |
| E. Keep `FixedApprover`, add a "trusted mode" flag | Rejected | Any switch the caller can set reintroduces F-102. |

**Recommendation: B + C.** A broker owns decisions. `sudo`+PAM, with FIDO2 user presence, authenticates each human decision. The runner spends a decision by digest.

## 3. Mechanism

**Identities (new, root-provisioned).**
- `jarvis-approval`: system UID. Owns `/var/lib/jarvis-approval/` (0700) and the broker DB `approval.sqlite3`.
- `jarvis-operators`: group of individually enrolled human accounts. `jarvis`, `jarvis-state` (NTI R1) and the account that runs the model/orchestrator must **not** be members.
- `jarvis-route`: group for processes allowed to propose and spend. Includes `jarvis`, which runs the F-108 worker, and the orchestrator account.

**Endpoints.** `jarvis-approval.socket` holds `/run/jarvis-approval/` (dir root:root 0755). The sockets are:
- `request.sock`: `jarvis-approval:jarvis-route` 0660. Verbs `PROPOSE`, `STATUS`, `CONSUME`.
- `operator.sock`: `jarvis-approval:jarvis-operators` 0660. Verbs `SHOW`, `LIST`.

`/run/jarvis-approval/` is not writable by `jarvis`, so `jarvis` cannot plant a fake broker socket. Clients also check `SO_PEERCRED.uid == jarvis-approval` before trusting a reply. Like the NTI halt socket (`W-f093-notoolimage-proposal-1206-r2a/RESULT.md:185`), the socket is held by PID 1. Each request is one length-prefixed canonical JSON message, capped at 256 KiB. Anything malformed gets `ERR` and changes no state. **Bounds:** at most 8 `pending` challenges per peer UID (by `SO_PEERCRED`) and 64 in total; `PROPOSE` beyond either cap returns `ERR busy` and stores nothing. A `pending` challenge expires 10 minutes of `CLOCK_BOOTTIME` after `PROPOSE` if undecided.

**The human act (trust root).** Decisions are **not** a socket verb. They are written only by `/usr/local/sbin/jarvis-approve-decide` (root-owned, run as `jarvis-approval`), reachable only through this sudoers rule:

```
%jarvis-operators ALL=(jarvis-approval) /usr/local/sbin/jarvis-approve-decide
Defaults!/usr/local/sbin/jarvis-approve-decide timestamp_timeout=0, use_pty, !env_keep
```

The rule has no `NOPASSWD` (r1's `NOPASSWD: !ALL` line is removed). `timestamp_timeout=0` means one authentication per decision. The PAM stack for `sudo` (`/etc/pam.d/sudo` include, owner choice in §9) requires `pam_u2f` with user presence (a physical touch), plus the account password. The helper takes the operator UID from `SUDO_UID`, which setuid sudo sets and the invoking user cannot override. It maps that UID to an enrolled principal in root-owned `/etc/jarvis-approval/enrollment.json` (UID, principal name, generation). It never takes a name from input.

**Operator flow.** In a login session separate from the model's session:
1. `jarvis-approve list` reads pending challenges over `operator.sock`.
2. `jarvis-approve show <id>` renders the broker's stored challenge: the exact step JSON (escaped), mission, index, step ID, effective tier, gate, every ordered reason, the bound dispatch configuration, expiry and the full digest.
3. `sudo -u jarvis-approval jarvis-approve-decide <id>` authenticates (touch + password). The helper re-renders the same stored challenge from its own DB read, then asks the operator to type `APPROVE <first 8 hex of digest>` or `DENY`. Anything else is a denial. Retyping the digest prefix ties the confirmation to what was displayed, rather than to a reflexive "y".
4. The helper commits `approved` or `denied` with principal, enrollment generation, `SUDO_UID`, tty, boot ID and `CLOCK_BOOTTIME` decision time, then appends to a root-readable decision log.

**Why `jarvis` (and the model) cannot produce a broker decision.** (This is about broker decisions only; the injected-approver path is the residual in §0 and §8.)
- (a) `jarvis` is not in `jarvis-operators`, so sudo refuses it, and it cannot connect to `operator.sock` (kernel permission check).
- (b) It cannot write the broker DB or its directory (owner `jarvis-approval`, 0700).
- (c) It cannot spoof the broker (directory not writable, and the peer-UID check).
- (d) Even an enrolled operator account needs a fresh physical touch per decision, which software cannot produce.
- (e) The decision's principal comes from enrollment, never from a payload.

The trust assumptions are root, the kernel, sudo/PAM/`pam_u2f`, and the installed broker and helper code. Root can forge a decision (same trust boundary as NTI).

**Runner flow (two phases, outside and inside F-108).**
- **Phase 1, propose (no F-108 attempt, no dispatch).** The skill runs a new non-dispatching entry, `python -m core.approval_propose`, with the same `mission_id`, `index`, `step` and `dispatcher` object it will later submit. It computes the challenge body (§4) using the **same** pure functions the runner uses, then sends `PROPOSE`. The broker adds a 128-bit nonce, `boot_id`, epoch and expiry, stores the challenge as `pending`, and returns `challenge_id` and the full challenge digest. It runs before F-108 for a reason: F-108 allows one attempt per `(mission, step_id, step payload)` intent (`core/f108_supervision.py:125-127,142-148`). A "submit, get pending, resubmit" flow would hit `escalated` (`:222-225`).
- **Human decides** (above). The skill shows the operator the `challenge_id` and waits. It does **not** relay the human's chat answer anywhere.
- **Phase 2, governed submit.** The payload carries `"approval": {"challenge_id": "<id>"}` and nothing else. A reference confers nothing by itself. Inside the F-108 worker, `run_one_step()` builds a `BrokerApprover(challenge_id, mission_id, index, dispatch_config)` in place of `FixedApprover`. At Gate 4, `_ask_approval` calls it with the new context (§6). It recomputes the challenge body from the live step, live reasons and live context, then sends `CONSUME(challenge_id, body_digest, gate="G4")`. In one `BEGIN IMMEDIATE` transaction the broker checks that the state is `approved`, the epoch and `boot_id` are current, it is not expired, the stored body digest equals the submitted one, the enrollment generation is still live and HALT is absent. It then sets `spent` and returns `(True, decision_id, principal)`. Otherwise it returns `(False, reason, None)`. A digest mismatch moves the challenge to `invalidated`. Consequently any `jarvis-route` member that learns a `challenge_id` can burn it with a mismatching `CONSUME`. That is denial of service only: it can never spend a decision for different content or gain authority.
- The runner then continues exactly as today. It runs the `_approval_binding` capture (`core/mission_runner.py:1759-1761`), the post-approval kill-switch and autonomy rechecks (`:1169-1196`), and the rest of the gate chain unchanged.

## 4. Binding: digest, reasons, nonce, single use

**Challenge body (v1)**, canonical JSON with the existing convention: `sort_keys=True, separators=(",",":"), allow_nan=False` (`core/route_entrypoint.py:216-218`), plus `ensure_ascii=False`. Ingress parsing rejects duplicate keys, NaN and Infinity, and non-string keys. Fields:
- `v`, `kind="route-approval"`, and `gate` (`"G4"`; `"G5"` is reserved, see below).
- `mission_id`, `index`, `step_id` (`step_id_for()`), and the full `step`.
- `route_digest`: the existing `approval_digest()` (`:209-220`), kept as a public reference.
- `approval_content_sha256`: the **full** SHA-256 of `_approval_content(step, risk_tier)` (`core/mission_runner.py:386-400`). This covers action, service, write paths, args, effective tier, `side_effect_free`, verifier and `dependencies_healthy`. Today's reason line carries only a 16-hex prefix (`:1058`).
- `effective_risk_tier`.
- `reasons`: the **complete ordered list** exactly as passed to the approver (`:1039-1058`), duplicates and text included.
- `dispatch`: `{executable: rt.codex_executable, model, sandbox_mode, timeout_seconds}` as resolved by `build_dispatcher` (`core/route_entrypoint.py:327-335`), with defaults made explicit.

The broker adds `nonce`, `boot_id`, `epoch` and `expires_boottime`. The stored digest is SHA-256 over the body plus these broker fields. `CONSUME` sends the recomputed body digest, and the broker recomputes the full digest from its stored broker fields.

**Reasons (F-118).** The reasons are inside the digest, so any change makes `CONSUME` fail: a different tier, an added authorization reason, or a changed content binding. This includes order and text. Phase 1 must produce the identical vector and the identical effective tier. To guarantee that, two pure functions are extracted from the runner and called by both `run_step` and `approval_propose`, so there is no second copy that can drift: (1) `effective_risk_tier(step, authorization)`, which wraps the runner's existing declared-tier function `MissionRunner._risk_tier` (`core/mission_runner.py:1804-1809`, used at `:940`) and the max-with-authorizer rule (`:974-983`); in the first slice `authorization` is always `None`, so the result is `_risk_tier(step)`; (2) `gate4_reasons(step, effective_tier, authorization)` for the reason construction (`:1039-1058`). `approval_content_sha256` is computed from the same `effective_risk_tier` result. **Gate 5 never reuses a Gate 4 decision.** A Gate 5 call carries `gate="G5"`, so the digest differs. A spent challenge cannot be spent twice. The first slice refuses any step with a `service` key at Phase 2 ingress (as r2 did), so Gate 5 approval cannot occur. Any future service scope needs a separately proposed and spent G5 challenge, under F-132/C1.

**Freshness and single use.**
- The decision TTL is 15 minutes of `CLOCK_BOOTTIME` from decision time (owner may shorten). A pending TTL also applies.
- `boot_id` mismatch makes a challenge expired.
- At broker start, a new `epoch` is generated and every `pending` or `approved` challenge from an earlier epoch is marked `expired`. Approval never survives a broker restart or reboot.
- `spent` is terminal. A second `CONSUME`, even with the right digest and even from the same worker, returns `already spent`.
- If dispatch later fails or is refused, the approval stays spent and a new challenge is needed. Under F-108's one-attempt rule, a retry also needs a new mission or step, which is the current behaviour.
- Revoking an enrollment bumps the generation, which invalidates all unspent decisions by that principal.

## 5. Failure modes (all fail closed)

| Condition | Result |
|---|---|
| No `approval`, or `null` | Unchanged: "absence is not consent" denial (`core/mission_runner.py:1708-1719`). |
| Legacy object (`approved`, `principal`, `note`, `content_digest`, `step_id`), extra keys, or a non-string `challenge_id` | Exit 3 before F-108 admission. Zero dispatch. |
| Broker socket missing, permission denied, timeout (5 s connect, 10 s reply), peer UID wrong, reply malformed or oversized | `BrokerApprover` returns `(False, "<reason>", None)`, giving DENIED. A reply shape it cannot classify raises `MalformedApproval` and the step is BLOCKED (existing path). |
| `pending`, `denied`, `expired`, `invalidated`, `spent`, unknown ID, revoked generation, HALT present | DENIED with the broker's reason. No state is promoted. |
| Digest mismatch (changed step, args, tier, reasons, dispatch config, index, mission or gate) | DENIED. The challenge becomes `invalidated`, so a known ID can be burned but never redirected. |
| Broker commits `spent` but the reply is lost | Runner DENIES (no reply means no consent). The challenge is spent and is never re-spendable. This is safe-side loss. |
| Broker DB write fails or is ambiguous | No `OK` is sent. Runner DENIES. The broker keeps the challenge non-spendable until it reconciles (it marks `invalidated` on restart, through the epoch rule). |
| Clock rollback, suspend | `CLOCK_BOOTTIME` plus `boot_id` cannot extend a TTL. |
| HALT tripped after `CONSUME` | The existing post-approval `assert_running` recheck stops the step (`core/mission_runner.py:1169-1171`). |
| Phase 1 run on a host with no broker (e.g. Windows dev) | Fails, so Tier-3 cannot be approved. Every Tier-3 `/route` step is denied there (§9 Q3). |

**No new bypass and no weakening.** The runner change is additive. Every existing check stays: the step-ID and digest semantics now live inside the broker digest, the bool-only flag and shape checks (`:1737-1752`), the binding recheck, the post-approval rechecks, `validate_step`'s registry-conflict check (`:491-505`), and executable-override refusal (`core/route_entrypoint.py:305-314`). `FixedApprover` is removed from the governed path. In-process approvers injected by tests are unaffected, and production entrypoints never construct them. The broker can only refuse or spend. It has no verb that raises autonomy, clears HALT or dispatches.

## 6. Files and interfaces (each change needs a ruled scope)

**Protected (registered `Classification.PROTECTED`):**
- `core/mission_runner.py` (`security/protected_state_registry.py:136-138`).
  - Extract `gate4_reasons()`.
  - Pass an `ApprovalContext(mission_id, index, step_id, correlation_id, gate, effective_risk_tier, approval_content_sha256)` keyword argument to approvers that declare `accepts_context = True`. Others are called exactly as today, at `:1736`.
  - Record `decision_id` and the broker principal in the approval audit reason.
- `security/protected_state_registry.py` and `security/scope_guard.py`: register the new source and installed artifacts below.
- `core/tool_registry.py`: no change.
- `core/autonomy.py`: no change.

**Governance-held, not in the registry at `aec1c87`:** `core/route_entrypoint.py`. It needs its own ruling.
- Replace `FixedApprover` construction (`:516-524`) with `BrokerApprover`.
- Strict `approval` shape at ingress.
- Refuse `service` together with `approval`.
- Retire `FixedApprover`, or keep it only as a test double outside the production module.
- The owner's standing authorization excludes protected-file remediation for F-102/F-118 (`codex-2026-11/COUNCIL-batchD-javed-review-inputs-r1/RESULT.md:48`), so every row here needs fresh, explicit scope.

**New source (to register PROTECTED):**
- `security/approval_protocol.py`: canonical body, digest, message framing.
- `security/approval_client.py`: `BrokerApprover`, socket and peer-credential checks.
- `security/approval_broker.py`: daemon.
- `security/approval_decide.py`: sudo helper body.
- `core/approval_propose.py`: Phase 1 CLI.
- Stdlib only.

**New install artifacts:**
- `deploy/approval/jarvis-approval.socket` and `.service`.
- `deploy/approval/sudoers.d-jarvis-approval`.
- PAM snippet.
- `/etc/jarvis-approval/enrollment.json` (root 0644).
- `/var/lib/jarvis-approval/` (`jarvis-approval` 0700).
- `/run/jarvis-approval/`.
- `HARDWARE_RUNBOOK.md`: a new stage, ordered after the NTI R1 account split.

**G6:** `~/.claude/skills/route/SKILL.md:195-211` changes to Phase 1 then console then Phase 2. It needs its own G6 ruling and hash record.

**Tests (governed):** `tests/test_route_entrypoint.py` (rewrite `:286-305`, retire `:539-565`), `tests/test_mission_runner.py`, new `tests/test_approval_channel.py`.

## 7. Tests and evidence

**Hermetic (Windows and Linux; fake broker behind an injected transport, since stdlib `AF_UNIX` is unavailable on Windows).** Every test counts real dispatcher invocations with the existing fake Codex binary.
1. Positive: propose, operator approves (fake), consume. Exactly one dispatch. Audit actor is the enrollment principal and the reason contains `decision_id`.
2. Legacy payload (the exact object at `tests/test_route_entrypoint.py:286-295`) gives exit 3 and zero dispatch. The same holds for `principal` or `approved` alongside `challenge_id`.
3. Mutation matrix after approval: args, nested args, action, `risk_tier`, `side_effect_free`, `write_paths`, index, mission, `sandbox_mode`, model, timeout, executable. Each gives DENIED, zero dispatch and the challenge `invalidated`.
4. Reason drift (F-118): the same step under a different effective tier, or an extra reason, gives DENIED. A G4 challenge consumed as G5 gives DENIED.
5. Replay: a second `CONSUME` gives DENIED. Two concurrent workers consume one ID: exactly one succeeds (thread race against a real SQLite broker store on Linux).
6. Expiry at TTL equality, `boot_id` change, broker epoch change, revoked generation: all DENIED.
7. Transport faults: missing socket, timeout, wrong peer UID, truncated, oversized and non-JSON replies. All give DENIED or BLOCKED with zero dispatch.
8. HALT present at `CONSUME` gives DENIED. HALT tripped between `CONSUME` and dispatch: the existing recheck refuses.
9. `service` key with `approval` gives exit 3. No approval at all gives the existing denial (`tests/test_route_entrypoint.py:272`).
10. Single-source check: a property test over generated steps (with and without `risk_tier`, including non-int and Tier-1 registry actions) asserts that `approval_propose`'s effective tier and body equal the runner's recomputed ones.

**Installed (Linux VM clone; NOT authorized here).**
- As `jarvis`: sudo to the helper fails; connecting to `operator.sock` fails; writing the DB or directory fails; creating a socket in `/run/jarvis-approval/` fails; a fake-broker test with the wrong peer UID is rejected.
- As an enrolled operator: a decision without a touch fails; a second decision without re-touching fails (`timestamp_timeout=0`); a sudo timestamp cached by authenticating for a **different** command (e.g. `sudo -v` or `sudo true` just before) does not let the operator run the approval helper without fresh authentication (E2); with `SUDO_UID` tampering attempts, the principal comes only from enrollment.
- As the orchestrator account: it cannot decide.
- Kill the broker mid-`CONSUME` and mid-decide, reboot, restore the DB from a snapshot: no approval revives (restore produces a stale epoch and `boot_id`).
- Record raw command transcripts, unit files, `getent` output and DB rows.

## 8. Dependencies, holds, and what is NOT authorized

**The hold, stated honestly.** `wave3-2026-12-04/WAVE3-TRACKER.md:43` records: "HOLD further revisions until F-093 B1/C1 results". The basis was R-r2's finding that CP-05 r2's remaining defects depend on the F-093 tool-start interlock and the writer/preflight model (`R-f102-f118-design-1204-r2/RESULT.md:21-30,34`). Those results do not exist. The B1/C1 kit failed its final review and was parked on 12-05 (`WAVE3-TRACKER.md:119`; `COUNCIL-f093-b1c1-kit-disposition-1205-r1/RESULT.md:5`). The 12-06 NTI paper produces no B1/C1 results. It is diagnostic-only and states that the tool-start cutoff "stays open for every operational profile" (`W-f093-notoolimage-proposal-1206-r2a/RESULT.md:25`). **So the hold's condition is unmet, and it still applies to revising the CP-05 r2 full-release design.** It cannot be met while the kit stays parked.

This paper is a narrower, separate G0. It claims approval authenticity at the runner, not release-boundary consent. It avoids each held dependency:
- No tool-start interlock claim.
- No new writer under `JARVIS_DATA` (the broker store is separate), so it does not touch the F-093 writability/ScopeGuard conflict.
- No change to F-108 submission or deduplication. Phase 1 runs outside F-108. Restart handling comes from broker epoch expiry, not queued-admission fencing.

Whether this paper falls under the hold is for Council to rule (§9 Q1). This worker does not decide it.

**NTI building blocks reused (G0 acceptance only):**
- R1 account split: `jarvis-approval` follows the same pattern as `jarvis-state`. A deployment that has R1 also keeps `jarvis-state` out of `jarvis-operators`.
- R3 halt-channel transport pattern: PID 1-held socket, peer credentials, small fixed verb set, nothing that clears or raises.
- R2 authenticated preflight (PID 1 InvocationID attribution) is **not needed** for v1. It is the path to binding `CONSUME` to one specific F-108 worker invocation, rather than to any `jarvis` process, and is deferred.

**F-105 / O2.** Executable bindings stay as at the pin (`core/route_entrypoint.py:305-314,329,347`). The challenge binds `rt.codex_executable` by path. Binding by verified file identity waits on F-105's deployment boundary.

**Residual (stated).** Any identity that can run the tool without the runner (today including `jarvis` and possibly the orchestrator account) can still cause effects without consent. The same identities can also build `MissionRunner(approver=...)` with their own approver and write an audit approval row with any actor (`core/mission_runner.py:1736-1772`); this design does not prevent that, and such a row is not consent evidence unless its `decision_id` reconciles with the broker decision log (§7 test 11). Both are F-093/F-105 residuals. F-102 should stay OPEN with this design recorded as a partial remedy until F-093/F-105 provide the release boundary and the installed evidence in §7 exists. F-118 can close for Gate 4 on hermetic and installed evidence. Its Gate 5 half stays with F-132/C1.

**NOT authorized by this paper:** any code, test, skill, unit, sudoers, PAM or runbook edit; protected-file edits; account creation or privileged install; any VM experiment; activation; closing F-102, F-105 or F-118; unparking F-093/F-094 or the B1/C1 kit; any change to G5, B4 or Stage 15 holds.

## 9. Open questions for the owner (and Council)

1. **Hold scope (Council):** Is this narrower runner-level design outside the WAVE3:43 hold, which concerned CP-05 r2's release-boundary dependencies? Or must it also wait?
2. **Trust root:** FIDO2 touch via `pam_u2f` plus password (recommended; needs a hardware key and an OS package), or password-only sudo (weaker: a model that sees the password typed in its own session could reuse it)?
3. **Windows dev:** Accept that Tier-3 `/route` steps are always denied on Windows (no broker)? This design offers no caller-settable fallback.
4. **Enrollment:** Who are the initial approver and the separate enrollment and revocation administrator? Recommended: Aditya as approver through a named operator account that is not the account running the model.
5. **TTL:** Is 15 minutes acceptable, or shorter?
6. **Dependency:** Is stdlib-only acceptable here (no signatures, spend-by-broker), or would the owner prefer adding `cryptography` for offline-verifiable signed decisions later?
7. **Autonomy raise (F-020/F-049):** Should the same broker later host the operator-only `RAISE` path? That would be a separate design.

## Edits applied (E1-E5)

| Edit | Where |
|---|---|
| E1 guarantee narrowed to broker decisions and the /route to F-108 path; injected-approver audit rows named as F-093/F-105 residual; consent evidence = decision_id reconciled with broker log, plus test | §0 scope claim, §3 heading note, §7 test 11, §8 residual |
| E2 `NOPASSWD: !ALL` sudoers line removed; installed test that a cached timestamp from another command does not satisfy the helper | §3 sudoers block and note, §7 installed tests |
| E3 pending cap 8 per peer UID / 64 total, pending TTL 10 min, CONSUME burn stated as DoS only | §3 endpoints and runner flow, §7 test 12 |
| E4 tool_registry.py:42,44 are Tier 1, not undeclared | §1 adjacent paragraph |
| E5 Phase 1 uses the runner's effective-tier function (`MissionRunner._risk_tier`, mission_runner.py:1804-1809 with :974-983) | §4 reasons paragraph, §7 test 10 |
