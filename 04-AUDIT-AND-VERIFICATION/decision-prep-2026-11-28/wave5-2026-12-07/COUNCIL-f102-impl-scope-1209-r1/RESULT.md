STATUS: FINAL
Ruled by: Council (delegated by Aditya)
Date: 2026-12-09

# COUNCIL-f102-impl-scope-1209-r1: implementation scope for F-102 / F-118 (Gate 4)

The Council is a fresh, read-only Claude agent (G-3 EDIT 12-04). No Codex was used. Aditya may overrule this ruling. Second-person check: pending (Javed).
This ruling decides SCOPE only. Aditya decided to IMPLEMENT NOW (owner decision 2026-12-09, Phase 0 batch, `JARVIS-OPEN-DECISIONS-2026-11-27.md:509-513`). That decision reverses the 2026-12-08 "do not implement yet" (`:462`).

Design:
- `W-f102-design-1207-r1a/RESULT.md` (r1a = r1 plus E1-E5), accepted at G0 by COUNCIL-f102-design-review-1207-r1.
- Code citations are at aec1c87, which is still origin/master. Paths are relative to `01-CORE-ENGINE/`.

## 1. Owner answers bound into this scope
| Q | Answer | Effect on implementation |
|---|---|---|
| Q2 trust root | FIDO2 (`pam_u2f`, user presence) + password | The PAM snippet requires `pam_u2f` (touch) AND `pam_unix`. Password-only is NOT an accepted configuration, even temporarily. Until Aditya has the hardware key, the installed touch tests are recorded NOT TESTED. A software U2F emulator does not count. |
| Q3 Windows | always deny Tier 3 (no broker) | `BrokerApprover` on a platform without `AF_UNIX` + `SO_PEERCRED` returns `(False, "approval broker unavailable on this platform", None)`. There is no flag, env var or payload field that changes this. |
| Q4 approver | Aditya, via a separate operator account, not the model's account | `enrollment.json` example lists one principal. The installed test proves the orchestrator account is not in `jarvis-operators`. Enrollment/revocation admin = Aditya (12-08 decision). |
| Q5 TTL | 15 min | Decision TTL = 900 s of `CLOCK_BOOTTIME`, as a module constant (not configurable from env or payload). Pending TTL = 600 s; caps 8 per peer UID and 64 in total (E3). |
| Q6 deps | stdlib only | No new third-party import anywhere in `core/` or `security/`. A test asserts this. |
| Q7 RAISE | later, separate design | The broker has no RAISE, clear-HALT or dispatch verb. `core/autonomy.py` is untouched. |

## 2. §9 Q1 (hold scope): ruled
- **WAVE3:43 hold.** It does not apply to this design. COUNCIL-f102-design-review-1207-r1 §1 ruled this, and that ruling stands. The hold still covers only revisions to CP-05 r2 (the release-boundary design).
- **G5 hold overrule (owner, 2026-12-08 night, `:486`).** G5 held the daemon entry point until an F-093/F-094 remedy existed. The overrule lifts that hold for design and draft-PR implementation, and keeps "production deployment stays blocked by F-093/F-094". This changes Q1 in two ways:
  - (a) no remaining hold blocks writing, testing and reviewing F-102 code as draft PRs;
  - (b) the shared F-093/F-094 dependency still blocks production install and activation, and the overrule does not lift it.
- Installing the broker on a **disposable VM clone** for evidence is in scope (same pattern as the 12-05 B6 proofs). Never use the official VM jarvis-gateb2 or a production host.
- **Consequence for the register.**
  - F-102 stays OPEN as a "partial remedy implemented". The residual is the injected-approver path, plus tool-start without the runner (design §8, F-093/F-105).
  - F-118 may close for Gate 4 only after hermetic and installed evidence plus an owner Decision. Its Gate 5 half stays with F-132/C1.
  - Nothing in this ruling closes a finding.

## 3. Base branch
- Branch `feat/f102-approval-broker` from origin/master. No open non-draft PR touches `mission_runner.py`, `route_entrypoint.py`, `scope_guard.py` or `protected_state_registry.py`.
- Only drafts #49/#50 touch `mission_runner.py`, the registry and the route tests (`test_mission_runner.py`, `test_route_entrypoint.py`, `test_protected_state_registry.py`). Whichever lands second re-applies its registry rows and the `_ask_approval` hook. Record a conflict recipe in the PR body. Do not edit #49/#50.
- One branch, built as the steps in section 6 (one commit series per step). It may be aggregated into PR-0 as a block, but not squashed together with other fixes.

## 4. Files allowed to change
Protected (FORBIDDEN_RELATIVE in `security/scope_guard.py` AND PROTECTED in `security/protected_state_registry.py`):
| File | Registry line | Allowed change | Why permitted |
|---|---|---|---|
| `core/mission_runner.py` | :136-138 | Extract pure `effective_risk_tier(step, authorization)` (wraps `_risk_tier` `:1804-1809` + the max rule `:974-983`) and `gate4_reasons(step, effective_tier, authorization)` (`:1039-1058`). Callers use them with identical output. Add a frozen `ApprovalContext`. At `:1736`, pass `context=` only to approvers with `accepts_context is True`; others are called exactly as today. Append `decision_id` + broker principal to the approval audit reason when the approver returns them. | Owner decision to implement; design §6 lists exactly this. The change is additive: every existing check (`:1737-1772`, `:1169-1196`, `:491-505`) stays byte-identical in behaviour. |
| `security/scope_guard.py` | :116 | Append the 5 new source paths (below) to FORBIDDEN_RELATIVE, with one comment each. No other line. | The guard must protect the new trust-path code. The lockstep test requires it. |
| `security/protected_state_registry.py` | :122 | Add the 5 SourceArtifacts as PROTECTED. Add RuntimeArtifact `approval_broker_store` as **EXEMPT**, with the rationale "outside JARVIS_DATA; /var/lib/jarvis-approval owned by the jarvis-approval UID 0700; OS-enforced; jarvis cannot write it", so that `test_no_undeclared_persistent_state_literals_in_repo` passes without inventing a data_dir path. | Same as above. |

Not protected, but governance-held (design §6); scope granted here:
- `core/route_entrypoint.py`: replace the FixedApprover construction (`:516-524`) with `BrokerApprover`. Add strict `approval` ingress: exactly `{"challenge_id": str}` (legacy keys, extra keys or a non-string id -> exit 3 before F-108 admission). `service` together with `approval` -> exit 3. Move `FixedApprover` and `approval_digest` out of the production path: `approval_digest` stays, because it is the `route_digest` field. FixedApprover moves to `tests/_fixed_approver.py` as a test double.
- `tests/test_route_entrypoint.py`: rewrite `:286-305`, retire `:539-565`, and change only the tests that build legacy approvals.
- `tests/test_mission_runner.py`: add tests only; existing tests must pass unmodified.

New files:
- PROTECTED, registered in the step that creates them:
  - `security/approval_protocol.py`
  - `security/approval_client.py`
  - `security/approval_broker.py`
  - `security/approval_decide.py`
  - `core/approval_propose.py`
- Not protected:
  - `tests/test_approval_protocol.py`, `tests/test_approval_broker.py`, `tests/test_approval_channel.py`, `tests/_fixed_approver.py`;
  - `deploy/approval/` (`jarvis-approval.socket`, `jarvis-approval.service`, `sudoers.d-jarvis-approval`, `pam.d-jarvis-approval.snippet`, `enrollment.example.json`, `jarvis-approve` operator CLI wrapper);
  - a new HARDWARE_RUNBOOK stage, step 6 only: text, ordered after the NTI R1 account split, marked "not for production until F-093/F-094".

FORBIDDEN:
- `core/autonomy.py`, `core/safety.py`, `core/bootstrap.py`, `core/tool_registry.py`, `core/f108_supervision.py` (the F-108 key is unchanged), `core/audit_log.py`;
- `pytest.ini`, CI files;
- `~/.claude/skills/route/SKILL.md` (G6, separate ruling);
- any #49/#50 file content;
- FINDINGS.md (status changes go in a later register PR).

## 5. Required behaviour (testable)
R1. Canonical body v1 exactly as design §4:
  - fields `v`, `kind`, `gate`, `mission_id`, `index`, `step_id`, `step`, `route_digest`, `approval_content_sha256` (full), `effective_risk_tier`, `reasons` (complete and ordered), `dispatch` (`executable`, `model`, `sandbox_mode`, `timeout_seconds`, with explicit defaults);
  - `sort_keys`, compact separators, `allow_nan=False`, `ensure_ascii=False`;
  - the parser rejects duplicate keys, NaN/Infinity and non-string keys.
R2. The broker adds `nonce` (128-bit, `secrets`), `boot_id`, `epoch` and `expires_boottime`. The stored digest is SHA-256(body + broker fields). Frames are length-prefixed with a 256 KiB cap. Malformed input -> `ERR` and no state change.
R3. States: `pending` -> `approved` | `denied` | `expired` | `invalidated`; `approved` -> `spent` | `expired` | `invalidated`. `spent`, `denied`, `expired` and `invalidated` are terminal.
  - `CONSUME` runs in one `BEGIN IMMEDIATE`. It succeeds only if: approved, current epoch, current boot_id, `now < expires`, digest equal, enrollment generation live, and HALT absent (read through `KillSwitch` semantics; any HALT read error -> deny).
  - A digest mismatch -> `invalidated`.
  - At start, the broker expires every earlier-epoch `pending`/`approved` challenge.
R4. Decisions are written only by `approval_decide.py`:
  - the principal comes from `SUDO_UID` -> enrollment (never from input);
  - the helper re-renders the stored challenge from its own DB read;
  - only the exact typed `APPROVE <first 8 hex>` approves, and anything else denies;
  - it records principal, generation, SUDO_UID, tty, boot_id and decision time, and appends to the decision log.
R5. `BrokerApprover`:
  - recomputes the body from the live step, live reasons and live context through the SAME functions as R6;
  - checks `SO_PEERCRED.uid == jarvis-approval`;
  - timeouts: 5 s connect, 10 s reply;
  - every transport fault -> `(False, reason, None)`; an unclassifiable reply shape -> `MalformedApproval` (BLOCKED);
  - it is never constructed with a caller-supplied principal.
R6. `approval_propose` (Phase 1) calls `mission_runner.effective_risk_tier` and `gate4_reasons` (single source; no copies). It never creates an F-108 attempt and never dispatches.
R7. Gate 5 never spends a G4 challenge (the `gate` field is in the digest). Steps with a `service` key plus `approval` are refused at ingress.
R8. With no `approval`, behaviour is unchanged ("absence is not consent", `:1708-1719`). In-process test approvers without `accepts_context` behave exactly as today.

## 6. Implementation steps (each finishable by one worker)
| Step | Content | Platform |
|---|---|---|
| S1 | `security/approval_protocol.py` (R1, R2 framing, strict parser) + `tests/test_approval_protocol.py` + register the file (scope_guard + registry lockstep). | Hermetic, Windows + Linux |
| S2 | `mission_runner.py` extraction + `ApprovalContext` + decision_id audit text (section 4 row 1) + mission_runner tests, including the single-source property test (design §7 test 10). | Hermetic, both |
| S3 | `security/approval_broker.py` store/state machine with injected clock, boot_id and epoch providers (R3, caps, TTLs) + `security/approval_decide.py` with an injected enrollment/SUDO_UID/tty source (R4) + `tests/test_approval_broker.py` + registration. The concurrency race test on a real SQLite file runs on both platforms. | Hermetic, both |
| S4 | Broker socket server (AF_UNIX, SO_PEERCRED, 256 KiB frames) + `security/approval_client.py` `BrokerApprover` (R5) behind an injectable transport + registration. The real-socket tests are `skipif(not linux)` and MUST run on Linux. | Hermetic + **Linux required** |
| S5 | `core/approval_propose.py` + `route_entrypoint.py` wiring (strict ingress, service refusal, FixedApprover -> `tests/_fixed_approver.py`) + `tests/test_approval_channel.py` (design §7 tests 1-11) + route test rewrites + registration of approval_propose. | Hermetic, both; Linux end-to-end with a real broker socket |
| S6 | `deploy/approval/*` + runbook stage text + **installed evidence on a disposable Linux VM clone** (design §7 "Installed" list: as `jarvis`, as an enrolled operator, as the orchestrator; cached-timestamp test (E2); kill broker mid-CONSUME/mid-decide; reboot; DB snapshot restore). Record raw transcripts, unit files, `getent`, DB rows and sha256s. FIDO2 touch rows are NOT TESTED until the key exists. | **Linux VM clone only** |

Order: S1 -> S2 -> S3 -> S4 -> S5 -> S6. Each step ends green and reviewed before the next starts. Max 2 agents at once.

## 7. PASS CRITERIA
Tests (per step, names binding; design §7 numbering):
- S1: `test_body_canonical_bytes_stable`, `test_parser_rejects_duplicate_keys_nan_nonstring_keys`, `test_frame_cap_256k`, `test_body_digest_changes_on_each_field` (one parametrized case per field).
- S2: `test_effective_tier_single_source_property` (generated steps, with and without `risk_tier`, non-int, Tier-1 registry actions), `test_gate4_reasons_identical_to_inline`, `test_legacy_approver_called_without_context`, `test_context_approver_receives_context`, `test_decision_id_in_audit_reason`. All existing mission_runner tests pass unmodified.
- S3: expiry at TTL equality (deny at `now == expires`), boot_id change, epoch change on restart, revoked generation, caps (9th per peer -> `ERR busy`, 65th total), replay -> `already spent`, concurrent consume (exactly one wins), digest mismatch -> `invalidated`, HALT present -> deny, HALT unreadable -> deny, decide: principal only from enrollment, a wrong confirmation denies.
- S4: missing socket, wrong peer UID, connect/reply timeout, truncated, oversized and non-JSON replies -> DENIED or BLOCKED, with zero dispatch; `test_windows_always_denies` (forces the no-AF_UNIX path on every OS).
- S5:
  - positive end-to-end: exactly one dispatch; the audit actor is the enrollment principal and the reason includes decision_id;
  - the legacy payload (the exact old object) -> exit 3 and zero dispatch;
  - mutation-after-approval matrix (args, nested args, action, risk_tier, side_effect_free, write_paths, index, mission, sandbox_mode, model, timeout, executable) -> DENIED + `invalidated` + zero dispatch;
  - reason drift and G4-as-G5 -> DENIED;
  - service+approval -> exit 3;
  - no approval -> the existing denial;
  - decision_id reconciliation (design §7 test 11);
  - `test_no_third_party_imports_in_approval_modules`.
- Every test counts real dispatcher invocations through the existing fake Codex binary.

Mutations. Each must be killed; record each one per step:
- drop the reasons from the body;
- drop `gate` from the body;
- truncate `approval_content_sha256` to 16 hex;
- skip the epoch check;
- skip the boot_id check;
- `<=` instead of `<` on expiry;
- skip the generation check;
- skip the HALT check;
- do not mark `spent`;
- do not mark `invalidated` on mismatch;
- skip the peer-UID check;
- take the principal from the request;
- accept extra keys in `approval`;
- allow service+approval;
- make `BrokerApprover` return True on a transport error;
- in S2, call the context approver with a stale `effective_tier`;
- in S5, let `approval_propose` copy the reason logic instead of importing it (the property test must catch any divergence introduced into the copy).

Suite:
- After every step, the full hermetic suite on Windows AND Linux.
- Run base master first; the branch may fail only the base list:
  - Windows: the F-122 pair `tests/test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error`;
  - Linux: `test_write_file_through_a_regular_file_raises_the_dispatcher_error` (F-122 POSIX) and, on pytest 9.2, `tests/test_a3_bounded_execution.py::test_hardlink_check_and_write_are_bound_to_the_same_descriptor` (F-138).
- `test_protected_state_registry.py` is green at every step.
- `python -m tools.interpreter_trace .`: no new CRITICAL; any new HIGH is triaged in the PR body.

Reviews:
- TWO independent reviews per step S1-S5 (fresh Claude agents; no Codex), each given this section verbatim. Each reviewer re-runs at least three of the step's mutations personally.
- S6: two reviews of the evidence package. Reviewers check transcripts against hashes; claims without a transcript = FAIL.
- Then one final whole-branch review against design r1a §§3-5 before the branch leaves draft.
- The PR body carries the Decision section: "Decided by: Aditya (owner) 2026-12-09. Second-person check: pending (Javed)." Javed merges. Draft until then.

## 8. Out of scope
- The RAISE path (Q7).
- Gate 5 / service-step approval (F-132/C1).
- R2 authenticated preflight / per-invocation binding.
- Binding the executable by file identity (F-105).
- The tool-start cutoff (F-093).
- The `/route` SKILL.md change (G6; until it lands, Tier-3 `/route` steps are simply denied, which is fail-closed).
- Production install or activation.
- The official VM.
- Closing F-102, F-105 or F-118.
- `cryptography` or signed tokens.
- CP-05 r2 revisions.
- Making `route_entrypoint.py` PROTECTED. Recommended, but that is a separate registry decision for Aditya.
