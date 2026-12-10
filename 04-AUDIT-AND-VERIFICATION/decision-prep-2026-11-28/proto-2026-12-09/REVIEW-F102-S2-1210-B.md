# REVIEW-F102-S2-1210-B: independent adversarial review B of F-102 stage S2

Reviewer: fresh Claude agent (Opus), review B. No Codex. Read-only on the real worktree.
Date: 2026-12-10
Subject: all of S2, `git diff 80af546 07f2139` on `feat/f102-approval-broker`: commits `89156a4` (S2) and `07f2139` (review A fixes + owner Decision 16). Files: `01-CORE-ENGINE/core/mission_runner.py` (PROTECTED) and `01-CORE-ENGINE/tests/test_mission_runner_approval_context.py`.
Scope authority: `wave5-2026-12-07/COUNCIL-f102-impl-scope-1209-r1/RESULT.md` (section 4 row 1, S2 row, section 7) and `audit-2026-12-10/OWNER-DECISIONS-2026-12-10.md` Decision 16.
Unanchored: I formed my view and ran my probes and mutations BEFORE reading `REVIEW-F102-S2-1210-A.md` or `F102-S2-IMPL-1210.md`.
Scratch: detached worktree `D:\jarvis-work\scratch\f102s2-revB` at 07f2139 (removed at the end). Line numbers below are at 07f2139.

## Verdict: PASS-WITH-FIXES

S2 is within scope, the extraction preserves behaviour, and every fail-closed path I tried ends DENIED/BLOCKED with zero dispatches. One real defect: the Decision 16 validation checks the value with `isinstance(..., str)` + `fullmatch`, but the runner then records `str(note)` and `principal_raw.strip()`. A `str` subclass passes validation on its real buffer and then substitutes different text (newlines, `;`, forged keys) into the approval audit row and the `actor` column, and the step DISPATCHES. That breaks the invariant the code comment states at :389-391 ("Only values that passed these checks are ever written into the approval audit reason"). The fix is one line per value (exact `type(x) is str`). I checked it in a copy: all tests pass and both probes are then BLOCKED.

## Counts (from 01-CORE-ENGINE, scratch worktree at 07f2139)
- Targeted: S2 test file + `tests/test_mission_runner.py` + `tests/test_route_entrypoint.py`: **323 passed** (expected 323).
- Full `python -m pytest -q --ignore=tests/platform`, run 1: **2 failed, 2234 passed, 16 skipped, 21 deselected, 26 xfailed** (331 s). The 2 failures are the allowed F-122 pair `test_fable_periph_capabilities_validation.py::test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]` (XPASS(strict)). Run 1 overlapped my mutation battery in the same worktree for about 90 s, so I re-ran it on an idle worktree (git diff vs 07f2139 clean): see run 2 below.
- Full run 2 (clean; `git diff --quiet 07f2139` exit 0 before the start, nothing else touching the worktree): **2 failed, 2234 passed, 16 skipped, 21 deselected, 26 xfailed** (278 s). The failures are the same allowed F-122 AUX pair. Matches the expected 2234.
- Scratch cleanup: the worktree was unregistered (`git worktree list` no longer shows it) and the folder was deleted, including `.revb` (probe file, mutation driver, fix-check copy). The probe classes needed to reproduce F1 are given inline in finding F1.
- Probes (scratch-only `test_revb_probes.py`): 10. 2 confirm finding 1, 1 confirms finding 2, 1 confirms finding 3, 6 pass (no defect).
- Mutations I designed and ran: 8. Killed: 8. Survived: 0.
- Fix check (copy at `.revb\fixcheck`, exact-type checks applied): probes + S2 file + `test_mission_runner.py`: 297 passed.

## 1. Scope fit
- Only `core/mission_runner.py` and the new test file change. No FORBIDDEN file is touched. `tests/test_mission_runner.py` is unmodified and passes.
- The `mission_runner.py` changes are those listed in scope section 4 row 1: `effective_risk_tier()` :471-483, `gate4_reasons()` :486-516, frozen `ApprovalContext` :519-539, `_ask_approval` keyword-only `index/step_id/gate` :1783-1793, `accepts_context is True` gate :1843-1865, decision-id audit text :1914-1923. Plus `import re` (stdlib, Q6 OK), the helper `_approval_content_sha256` :457-459, and the two Decision 16 regexes :393-394 with the checks at :1882-1900.
- Decision 16 checks go beyond the Council wording ("when the approver returns them"), but Decision 16 says explicitly that it overrules that wording. The principal check (not named in Decision 16) is a reasonable part of "valid", and it is fail-closed. Info: the PR body should say that the principal pattern is an implementer choice under Decision 16, not an owner-worded rule.

## 2. Behaviour preservation of the extraction (vs 80af546)
- Read against `git diff 80af546 07f2139`: the removed GATE 4 block (old :1037-1058) is moved character for character into `gate4_reasons()`: same literals, same `>` on tier, same `not may_act_unattended` condition, same 16-hex binding over `_approval_content(step, risk_tier)`. The test oracle `_inline_gate4_reasons_at_80af546` matches the removed lines verbatim.
- `effective_risk_tier()` = `max(MissionRunner._risk_tier(step), authorization.risk_tier)` or the declared tier for `None`. At 80af546 it was `max(declared_tier, ...)` with `declared_tier = self._risk_tier(step)`. `_risk_tier` is a staticmethod. Between :1036 and :1079 only `recovery.authorize(service)` runs, and it does not receive the step. `validate_step` (:576-583) forces a non-negative plain int (or absent).
- The non-service path still assigns `risk_tier = declared_tier`. GATE 2/3/5 and the post-approval rechecks read the same variable as before.
- Legacy approvers: `self.approver(step, list(reasons), **{})` is byte-equivalent to the 80af546 call `self.approver(step, list(reasons))`. Shape checks :1866-1881 are unchanged.
- Mutations M4 and M7 (reason drift, lowered tier) were killed by the property tests.
- Residual (Info, not run): the declared tier is now read up to 3 times per step instead of once. `_is_int` admits an `int` subclass, and `int()` on one calls its own `__int__`, so a hostile in-process caller could make the "declared tier N" text drift. It cannot lower the gate tier below the authorizer's, and JSON-sourced steps are plain ints. Same point as review A section 2.

## 3. Fail-closed matrix (07f2139)
| Path | Result | Evidence |
|---|---|---|
| approver None | DENIED "absence is not consent", 0 dispatch | committed test; code unchanged |
| approver raises | BLOCKED, no approval row, 0 dispatch | committed test |
| malformed reply / truthy-not-True flag / non-str principal | MalformedApproval -> BLOCKED, 0 dispatch | committed tests |
| `accepts_context` truthy-not-True (1, "yes", ...) | legacy call, no context | committed test; my M3 killed |
| `accepts_context` via `__getattr__` returning True | context call; reply `(True, "", None)` -> BLOCKED (Decision 16) | my probe P8 |
| `accepts_context` lookup raises non-AttributeError | BLOCKED, approver never called | committed test; my M6 killed |
| `accepts_context` property raising AttributeError | silent legacy fallback, DISPATCHED with free-text note (finding 4) | my probe P9 |
| incomplete context | ValueError before the approver -> BLOCKED; unreachable from `run_step` | committed test |
| step mutated during approval | BLOCKED `blocked_by_approval_binding`, 0 dispatch | committed test |
| HALT during approval | SystemHalted propagates (by design, never converted), 0 dispatch | committed test |
| empty / invalid decision id (incl. "", whitespace, None, `\n`, trailing `\n`, 65 chars, Unicode look-alikes, int, bytes, bytearray) | BLOCKED, 0 dispatch, no approval row, constant message | committed tests; my probe P7 (bytes/bytearray); my M1, M8 killed |
| invalid principal | BLOCKED, 0 dispatch | committed tests; my M5 killed |
| **valid-buffer `str` subclass with overridden `__str__` / `strip`** | **DISPATCHED with forged audit text** | **finding 1, CONFIRMED** |

## 4. Regex use
- `fullmatch`, not `match`: correct. `"abc\n"` is rejected (`match` + `$` would accept it). M1 (`match`) was killed.
- Explicit ASCII classes, no `re.IGNORECASE`, no `\w`: the Kelvin sign U+212A, dotless i U+0131, fullwidth digit U+FF11 and Arabic-Indic digit U+0661 are all rejected (probe P6).
- Bytes: `isinstance(note, str)` rejects them before the regex. The regex on bytes would raise TypeError anyway (probe P6/P7).
- Long inputs: `fullmatch` on a 10 MB string returns in about 25 µs (bounded `{1,64}`, no backtracking blow-up).
- `str` subclasses: the regex reads the real buffer, but what the runner records is not the buffer (finding 1).

## 5. Findings

**F1. Medium. Decision 16 validation is bypassed by a `str` subclass: forged text reaches the approval audit row and the `actor` column, and the step dispatches. CONFIRMED.**
- Where: `core/mission_runner.py:1887` and `:1893-1896` (validation uses `isinstance`), `:1901-1906` (`principal_raw.strip()`, `str(note)`), `:1920-1924` (recorded).
- Scenario P1: the context approver returns `(True, SneakyStr("DEC-1"), "aditya")`, where `SneakyStr.__str__` returns `"DEC-1; approval-principal=root | FORGED-REVB\nOUTCOME succeeded"`. `fullmatch` sees `"DEC-1"` and passes. `str(note)` at :1906 calls the override (`PyObject_Str` only short-circuits exact `str`). Result: DISPATCHED, 1 dispatch, and the approval row reads `...; approval-decision-id=DEC-1; approval-principal=root | FORGED-REVB\nOUTCOME succeeded; approval-broker-principal=aditya | DEC-1; approval-principal=root | FORGED-REVB\nOUTCOME succeeded`. That is a newline and a forged key inside the provenance region.
- Scenario P2: principal `SneakyStrip("aditya")` with `strip()` overridden to return `"root; FORGED-REVB"`. Result: DISPATCHED, `actor = "root; FORGED-REVB"`, and the reason contains `approval-principal=root; FORGED-REVB` and `approval-broker-principal=root; FORGED-REVB`. The approval binding is computed over the forged principal, consistently, so the post-approval binding recheck passes.
- Not affected: overriding only `__format__` (P3/P3b). Without a `__str__` override, `str()`/`strip()` return exact `str`.
- Impact: no gate reads this text, and the hash chain is intact. But the code comment (:389-391) and the implementer record claim this cannot happen, and Decision 16's checks exist exactly to defend against a regressed or compromised approver reply. A future S5 reconciler (design §7 test 11) that parses `approval-decision-id=` or reads `actor` could be misled. Real exploitation needs control of the in-process approver's return type. S4's BrokerApprover will parse JSON (exact `str`), so this is defence-in-depth, hence Medium rather than High.
- Fix (checked in a copy, 297 passed, P1/P2 then BLOCKED): use `type(note) is not str` and `type(principal_raw) is not str` in the two Decision 16 checks. Alternative: normalise first (`note = str.__str__(note)`) and validate the normalised value, so the value validated is the value recorded. Add both probes as committed tests (they also kill the mutation "isinstance instead of exact type").

**F2. Low. On the opted-in path, a context approver's REFUSAL still writes unvalidated note and principal (newlines, forged keys) into the deny row and the `actor` column. CONFIRMED (probe P4).**
- Where: :1882 (checks only when `approved_raw is True`), :1901-1930.
- Scenario: `(False, "x; approval-decision-id=DEC-FAKE\nFORGED-REVB", "root\nFORGED-REVB")` gives DENIED, 0 dispatch (correct). But the deny row has `actor = "root\nFORGED-REVB"` and the reason contains a forged `approval-decision-id=DEC-FAKE` with a newline.
- This is pre-existing behaviour for every approver, and the implementer record (:133) discloses it. It matters for S5 reconciliation, because a forged `approval-decision-id=` can now appear in a deny row from the broker path. Suggest: on the opted-in path, either validate the principal on refusals too, or record the refusal note only after ` | ` and never a principal that fails the pattern (use UNKNOWN). Fine to defer to S4/S5 with a recorded obligation.

**F3. Low/Info. A context approver may return principal `"UNKNOWN"`, which is indistinguishable from the runner's "identity unavailable" sentinel. CONFIRMED (probe P5: DISPATCHED, actor `UNKNOWN`).**
- Where: :393-394 (pattern admits it), :384.
- Suggest: reject `UNKNOWN_APPROVING_PRINCIPAL` as a context-approver principal, or make S4 enrollment forbid that name.

**F4. Info (S4 obligation; same as review A F3). An `accepts_context` property that raises AttributeError silently falls back to the legacy path. CONFIRMED (probe P9: no context passed, free-text note, DISPATCHED).**
- It is still the approver saying True, so this is not a bypass. But Decision 16 and the context binding silently do not apply. S4 must make `BrokerApprover.accepts_context = True` a plain class attribute, make `context` keyword-only with no default, and test both.

**F5. Info. Pre-existing echo of a rejected value.** The flag check at :1873-1876 still puts `{approved_raw!r}` (arbitrary `__repr__`) into the BLOCKED audit reason, for context approvers too. The new Decision 16 messages are constant text (good). Not an S2 regression.

## 6. TOCTOU between validation and recording
- Within `_ask_approval`, the values are local and the step is not re-read between validation (:1882-1900) and recording (:1925). For exact `str` there is no gap (immutable). The only gap is the type-dispatch gap of F1 (validate the buffer, record the `__str__`/`strip` result).
- The step can change during the approver call. The approval binding is computed over `approval_content` captured BEFORE the call (:1807), and the post-approval recheck (:1292-1301) compares it with the live step, so a mutation is BLOCKED (committed test).

## 7. Mutation table (mine; scratch worktree; tests = S2 file + `test_mission_runner.py`, `-x`; file restored after each, `git status` clean)
| # | Mutation | Verdict | First killing test |
|---|---|---|---|
| M1 | `_DECISION_ID_RE.match` instead of `fullmatch` | KILLED | test_context_approval_with_malformed_decision_id_is_denied[newline] |
| M2 | ApprovalContext `effective_risk_tier` = declared tier (scope-named stale tier) | KILLED | test_context_carries_the_effective_tier_not_the_declared_one |
| M3 | `bool(accepts_context)` instead of `is True` | KILLED | test_only_the_literal_true_opts_into_context[1] |
| M4 | `gate4_reasons` override note on `>=` | KILLED | test_gate4_reasons_identical_to_inline |
| M5 | principal validation disabled | KILLED | test_context_approval_with_malformed_principal_is_denied[none] |
| M6 | flag-lookup `except Exception` (errors -> legacy) | KILLED | test_accepts_context_attribute_error_other_than_missing_blocks |
| M7 | `effective_risk_tier` returns the authorizer tier (can lower) | KILLED | test_effective_tier_single_source_property |
| M8 | decision-id check only for non-empty notes (pre-Decision-16 wording) | KILLED | test_context_approval_without_decision_id_is_denied[] |
| (gap) | `isinstance` instead of exact type: this is the shipped code, and no committed test fails on it | n/a | probes P1/P2 would kill the fixed version's revert |

## 8. Disagreements with review A
1. Review A F1's proposed check, `DECISION_ID_RE.fullmatch(note.strip())`, would have been weaker (strip-then-match, and `.strip()` is overridable). The implementer correctly did not strip. But neither review A nor the implementer considered `str` subclasses, so the "values that passed are the values recorded" property review A wanted is not yet true (my F1). I rate this Medium, not Low.
2. Review A's verdict was PASS-WITH-NITS on 89156a4. On 07f2139 I give PASS-WITH-FIXES because of F1. The F1 defect sits in the Decision 16 code that 07f2139 added.
3. Agree with review A on: behaviour preservation (including the multiple-read Info), F2 (legacy proxy raising non-AttributeError -> BLOCKED is intended and narrow; it should be stated in the PR body), F3 (= my F4, S4 obligation), F5 (G5 context in scope). Review A's F4 test gap (M7 reasons by reference) is closed in 07f2139 (`test_approver_mutating_reasons_does_not_change_the_audit_record`).
4. Review A did not raise the refusal-path forging on the broker path (my F2) or the UNKNOWN sentinel (my F3). Both are Low.

## 9. Required before S3/S4 relies on S2
- Fix F1 (exact type check or normalise-then-validate) and add P1/P2 as committed tests. Then re-run the targeted 323(+2) and the full suite.
- Record F2, F3 and F4 as S4/S5 obligations in the PR body.
