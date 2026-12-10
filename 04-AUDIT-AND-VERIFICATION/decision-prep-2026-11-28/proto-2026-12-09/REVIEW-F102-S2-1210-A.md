# REVIEW-F102-S2-1210-A: independent adversarial review A of F-102 stage S2

Reviewer: fresh Claude agent (Opus), review A. No Codex. Read-only on the real worktree.
Date: 2026-12-10
Subject: commit `89156a4` on `feat/f102-approval-broker` (parent `80af546`), `git diff 80af546 89156a4`:
`01-CORE-ENGINE/core/mission_runner.py` (PROTECTED) and new `01-CORE-ENGINE/tests/test_mission_runner_approval_context.py`.
Scope authority: `wave5-2026-12-07/COUNCIL-f102-impl-scope-1209-r1/RESULT.md` (section 4 row 1, S2 row, section 7) and design `W-f102-design-1207-r1a/RESULT.md` section 6.
I formed my view before reading `F102-S2-IMPL-1210.md`; I read only its mutation table and open question afterwards.
Scratch: detached worktree `D:\jarvis-work\scratch\f102s2-revA` at 89156a4 (removed at the end of the review).

## Verdict: PASS-WITH-NITS

S2 does what the scope row says. Behaviour is preserved for every input I could construct. Every fail-closed path I tried ends DENIED or BLOCKED with zero dispatches. I found no path that continues to dispatch without a literal-True approval.
The findings below are Low or Info. None of them blocks S3. Findings 1 and 3 must be addressed by S4/S5 at the latest (see "Recommended carry-forward").

## Counts
- Targeted (from 01-CORE-ENGINE): `test_mission_runner_approval_context.py` + `test_mission_runner.py` + `test_route_entrypoint.py`: **286 passed**.
- Full hermetic `python -m pytest -q --ignore=tests/platform`: **2 failed, 2197 passed, 16 skipped, 21 deselected, 26 xfailed** (259.7 s). The 2 failures are the allowed F-122 pair: `test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`. This matches the implementer's 2197.
- `python -m tools.interpreter_trace .`: CRITICAL 0, HIGH 10, total 15. None of them is in `mission_runner.py`, so nothing new comes from S2.
- Mutations I ran myself: 12. Killed: 11. Survived: 1 (M7; test gap only, see finding 4).
- Probes (scratch-only tests): 5. All 5 confirm the behaviour described in the findings.

## 1. Scope check
- Files changed: only `core/mission_runner.py` and one new test file. No FORBIDDEN file is touched (autonomy, safety, bootstrap, tool_registry, f108, audit_log, pytest.ini, CI, FINDINGS). `tests/test_mission_runner.py` is unmodified and passes.
- In `mission_runner.py`:
  - `effective_risk_tier()` at :460-472, wrapping `_risk_tier` and the max rule;
  - `gate4_reasons()` at :475-503, a verbatim move of the old :1039-1058;
  - frozen `ApprovalContext` at :506-528, with exactly the design §6 fields;
  - `_ask_approval()` keyword-only `index/step_id/gate` at :1772-1782;
  - the `accepts_context is True` gate at :1828-1850;
  - the decision-id/principal audit text at :1880-1888;
  - the small helper `_approval_content_sha256()` at :446-448.
- Everything in the list above is inside section 4 row 1. The helper is part of the extraction.
- Info: the GATE 5 call site (:1170-1173) also passes `gate="G5"`, so a context approver gets a G5 context there. This is consistent with the scope's single call-site wording ("At :1736, pass context= ...") and with R7. It does not implement any G5 approval semantics, so it is not out of scope.

## 2. Behaviour preservation
Proof by reading 80af546 against 89156a4:
- `effective_risk_tier(step, a)` = `max(MissionRunner._risk_tier(step), a.risk_tier)`, or `_risk_tier(step)` when `a is None`.
  - The old inline code was `max(declared_tier, authorization.risk_tier)`, with `declared_tier = self._risk_tier(step)`.
  - `_risk_tier` is a `@staticmethod` (:1926) and no subclass overrides it (repo-wide grep). So `self._risk_tier` and `MissionRunner._risk_tier` are the same function.
  - Between :1025 and :1068, nothing touches the step (`recovery.authorize(service)` takes only the service string).
  - `validate_step` (:565-574) guarantees `risk_tier` is a plain non-negative int or absent, so a re-read gives the same value for any plain dict.
- The non-service path is unchanged: `risk_tier = declared_tier`, one read.
- The FORBIDDEN refusal reports the same tier.
- `gate4_reasons()` is the old reason block moved character for character: same literals, same conditions (`>` on tier, `not may_act_unattended`), same 16-hex binding over `_approval_content(step, risk_tier)`. It is called with the same `(step, risk_tier, authorization)`.
- GATE 2 still reads `risk_tier`, so "Tier 3 never unattended" is untouched: `check_execution(risk_tier)` → approval or BLOCKED.
- The `validate_step` registry-conflict check, envelope widening (planner side; not in this diff), unknown or undeclared tiers (fall back to 3 in `_risk_tier`, unchanged) and autonomy levels all sit on unchanged code paths.

Tests:
- The property test covers 300 generated steps × 11 authorization shapes. It includes absent, str, float, bool, list, dict, negative and >3 tiers, plus Tier-1 registry actions. The through-runner test checks outcome.risk_tier, the context tier and the shown reasons.
- My mutations M9 and M12 (subtle drift in the reasons and the max rule) were killed.

Info (not confirmed, reasoning only): the extraction raises the number of `step.get("risk_tier")` reads per step from 1 to up to 3.
- A hostile `dict` subclass with a non-deterministic `.get` could make the reason text's "declared tier N" differ from what it was at 80af546.
- It cannot lower the gating tier below the authorizer's tier, and the non-service path is still a single read.
- Production steps are plain JSON dicts. No action needed.

## 3. Fail-closed matrix
I tried to find a path that continues. I did not find one.

| Path | Result at 89156a4 | Evidence |
|---|---|---|
| approver None | DENIED "absence is not consent", APPROVAL deny row, 0 dispatch | committed test; code unchanged :1793-1804 |
| approver raises (ConnectionRefused, Timeout, OSError, ValueError) | BLOCKED "fail-closed", no approval row, 0 dispatch | committed test |
| reply truthy-not-True (1, "approve"), wrong arity, list, non-str principal, None | MalformedApproval → BLOCKED, 0 dispatch | committed test; shape checks byte-identical :1851-1866 |
| `accepts_context` lookup raises non-AttributeError | BLOCKED, approver never called | committed test; my M2 killed |
| `accepts_context` truthy but not True (1, "yes", "True", [True]) | legacy call (no context) | committed test; my M1 killed |
| incomplete context (index/step_id/gate None) | ValueError before the approver is called → BLOCKED in run_step (unreachable from run_step: both call sites pass all three) | committed test; my M8 killed |
| step mutated during approval | BLOCKED `blocked_by_approval_binding`, 0 dispatch | committed test |
| HALT tripped during approval | SystemHalted propagates (never caught), 0 dispatch | committed test |
| approver mutates the `reasons` list | the mutation is not recorded (list copy) | my probe PASS; but no committed test (finding 4) |
| denial from a context approver | DENIED, no decision-id, reconstruct DENIED | committed test; my M4 killed |

## 4. Legacy approvers
- An approver with no `accepts_context` attribute is called `self.approver(step, list(reasons))`, once, with no kwargs (`approver_kwargs` is empty). That is identical to 80af546.
- The identity check is `is True`. Mutations M1 (`bool()`) and M6 (legacy given `context=None`) were both killed.
- One deviation: see finding 2.

## 5. Findings

**F1. Low. Audit-text structure forgeable through the decision-id note (new placement; pre-existing class). CONFIRMED.**
- Where: `core/mission_runner.py:1880-1889`.
- What I ran: a context approver approves with note `"DEC-1; approval-principal=root; approval-binding sha256=00\nOUTCOME forged"`.
- Result: the approval row's reason contains `...; approval-principal=op; approval-binding sha256=<real>; approval-decision-id=DEC-1; approval-principal=root; approval-binding sha256=00\nOUTCOME forged; approval-broker-principal=op | DEC-1; approval-principal=root; ...`.
  - `approval-principal=` appears 3 times.
  - The forged key and the embedded newline now sit inside the structured provenance region, before ` | `.
- At 80af546 the note appeared only after ` | `. So the new part is that free text from the approver can now forge structured keys inside the provenance region.
- Pre-existing:
  - an unsanitised principal (`"op; approval-binding sha256=..."`) could already do the same at 80af546;
  - the trailing note was already free text.
- Impact:
  - No gate reads this text.
  - The hash chain stays intact.
  - The `actor` column (= `approving_principal`) is separate and correct.
  - A future reconciler (design §7 test 11, S5) that parses `approval-decision-id=` or takes the last `approval-principal=` could be misled.
- The note comes from the approver, which is trusted code (BrokerApprover in S4), so exploiting this needs a compromised broker reply. Low.
- Fix suggestion (S4/S5, or a one-line S2 follow-up if the owner wants it): accept the decision id only if it matches a strict pattern (for example `^[A-Za-z0-9_-]{1,64}$`) and treat anything else as no decision id (see the opinion in section 6). S4's `BrokerApprover` should validate the same way.

**F2. Low/Info. A legacy approver whose attribute access raises a non-AttributeError is now BLOCKED instead of called. CONFIRMED on 89156a4 (at 80af546 no attribute is read; see diff).**
- Where: `core/mission_runner.py:1828-1831`.
- What I ran: a legacy proxy approver with `__getattr__` raising `KeyError`, and `__call__(step, reasons)` returning `(True, "ok", "legacy")`.
- Result: BLOCKED, approver never called, 0 dispatch. At 80af546 it would have been consulted and dispatched.
- This is fail-closed and deliberate (code comment :1826-1827, plus a committed test for the RuntimeError case). It deviates from "others are called exactly as today" only for pathological approvers.
- Nit: state this in the PR body as an intended narrow compatibility change.

**F3. Info (S4 obligation). A context-intended approver can silently fall back to the legacy path. CONFIRMED.**
- Where: `core/mission_runner.py:1828-1831`.
- What I ran: an approver whose `accepts_context` is a property that internally raises `AttributeError` (a bug: `self._cfg.flag` with no `_cfg`), with `__call__(step, reasons, context=None)`.
- Result: treated as legacy, called WITHOUT context (`seen == [None]`), its `True` accepted, DISPATCHED.
- This is not a bypass: an approver that says True is still the approver. But the binding the context is meant to give (S4 binds its CONSUME to the live gate/tier/content) silently disappears.
- S4 must therefore make sure that:
  - `BrokerApprover.accepts_context = True` is a plain class attribute, not a property;
  - `context` is keyword-only with no default;
  - a missing or `None` context returns `(False, ...)`;
  - a test covers all of the above.

**F4. Low (test gap, no behaviour defect). Mutation M7 survived.**
- Where: `core/mission_runner.py:1850`.
- The mutation passes `reasons` by reference instead of `list(reasons)`. All 286 targeted tests still pass.
- With that mutation, an approver could rewrite the reasons the audit row records (`reason` is built from `reasons` after the call, :1889). Current code is correct; my probe confirms the copy protects the audit text.
- Suggest adding a test: an approver clears and replaces `reasons`; assert the audit reason still contains the original lines. The guard is pre-existing, but S2 touched this exact line.

**F5. Info. Scope note.**
- The G5 site passes context `gate="G5"`. This is in scope (see section 1). Recorded so that S5 reviewers know G5 contexts exist even though Gate 5 approval semantics are out of scope (§8).

## 6. Opinion on the implementer's open question (empty note from an opted-in approver)
My opinion: **deny** (fail closed). The owner decides.
1. An approver that sets `accepts_context is True` is, by construction, the authenticated-broker path. A positive answer from that path with no decision id cannot be reconciled with the broker's decision log, and that reconciliation is the whole point of recording it (design §7 test 11; S5 pass criterion "the reason includes decision_id").
2. "Absence is not consent" is this module's own principle: an unprovable approval on the strong path should not dispatch.
3. Defense in depth: if an S4 regression makes `BrokerApprover` return True without a decision id, the runner check catches it. The cost on the honest path is zero, because the broker always has an id.
4. It combines naturally with F1. One check, `accepts_context and approved and not DECISION_ID_RE.fullmatch(note.strip())`, raises `MalformedApproval` (BLOCKED, no approval row), which reuses an existing fail-closed path. The same reasoning suggests also refusing a context approval whose principal is None (it is recorded as `<unknown>`), since design §7 test 1 requires the enrollment principal as the actor.

Argument for accept (the current code):
- The scope text says "when the approver returns them", and a runner-side deny is a behaviour change to a PROTECTED file beyond that text.
- If the owner prefers the strict reading, the obligation must be pinned in S4 instead: `BrokerApprover` returns True only with a validated decision id and a principal, with a test, and an S5 end-to-end assertion.
Either way, the property must be tested somewhere before S5 closes.

## 7. Mutation table (run by me, scratch copy `_mutcopy`, tests = the 3 targeted files with `-x`)
The first battery run was invalid: the basetemp parent was missing, so every run errored at setup. I discarded it, confirmed an unmutated baseline of 286 passed, then re-ran the battery. The results below are from the re-run.

| # | Mutation | Verdict | Killing test |
|---|---|---|---|
| M1 | `accepts_context = bool(...)` instead of `is True` | KILLED | test_only_the_literal_true_opts_into_context[1] |
| M2 | `except Exception` instead of `except AttributeError` on the flag read (lookup errors → legacy) | KILLED | test_accepts_context_attribute_error_other_than_missing_blocks |
| M3 | context `gate` hard-coded `"G4"` (G5 site gets G4) | KILLED | test_gate5_context_says_g5 |
| M4 | decision id recorded on denial too (drop `approved and`) | KILLED | test_context_approver_denial_denies |
| M5 | context digest computed over the DECLARED tier | KILLED | test_context_carries_the_effective_tier_not_the_declared_one |
| M6 | every approver gets `context=None` (legacy given a kwarg) | KILLED | test_gate4_reasons_are_what_the_approver_is_shown |
| M7 | `reasons` passed by reference, not `list(reasons)` | **SURVIVED** | none (finding 4) |
| M8 | incomplete context fails OPEN (downgrade to legacy call) | KILLED | test_incomplete_context_raises_before_the_approver_is_called[index] |
| M9 | override note on `>=` instead of `>` | KILLED | test_gate4_reasons_identical_to_inline |
| M10 | decision id recorded for legacy approvers too | KILLED | test_legacy_approver_called_without_context |
| M11 | context `effective_risk_tier` = declared tier (scope-named stale-tier mutation) | KILLED | test_context_carries_the_effective_tier_not_the_declared_one |
| M12 | `effective_risk_tier` skips the authorizer when declared >= 2 | KILLED | test_effective_tier_single_source_property |

M2, M3, M5, M6, M7, M8 (the fail-open variant), M9, M10 and M12 differ from the implementer's 13. The scope-named S2 mutation (stale effective_tier, M11 and M5) is killed.

## 8. Probes run (scratch-only `tests/test_revA_probes.py`, deleted with the scratch worktree)
- test_probe_note_injection: confirms F1 (3 occurrences of `approval-principal=`; newline kept).
- test_probe_empty_note_context_approve: a context approver with note `"  "` and principal None → DISPATCHED; no decision id; actor `<unknown>`. This confirms the open-question behaviour.
- test_probe_legacy_getattr_keyerror: confirms F2 (BLOCKED, 0 calls).
- test_probe_accepts_context_true_but_context_default_none: confirms F3.
- test_probe_reasons_mutation_by_approver_not_recorded: PASS (current code correct; F4 is a test gap only).

## Recommended carry-forward
- S4: F3 obligations, and decision-id/principal validation in `BrokerApprover` (F1).
- Owner: decide the section 6 question (runner deny vs S4-only).
- Optional S2 nit commit: F4 test; F2 note in the PR body.
