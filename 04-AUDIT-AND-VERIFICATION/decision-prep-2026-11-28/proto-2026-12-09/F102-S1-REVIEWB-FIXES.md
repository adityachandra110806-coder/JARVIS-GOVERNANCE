STATUS: FINAL - review B points fixed on feat/f102-approval-broker (LOCAL ONLY, not pushed)

# F102-S1-REVIEWB-FIXES: fixes for independent review B of F-102 step S1

Fixer: Claude agent (no Codex). Input: F102-S1-REVIEW-B.md (PASS-WITH-NITS, at 45946fb).
Scope: COUNCIL-f102-impl-scope-1209-r1 S1 row. Only two files changed: `01-CORE-ENGINE/security/approval_protocol.py` and `01-CORE-ENGINE/tests/test_approval_protocol.py`. Scope guard and registry were not touched.
Worktree: D:\jarvis-work\build\wt-f102. Commit: **80af546** (parent 45946fb). Not pushed. Master and other branches/worktrees were not touched.
Second-person check: pending (Javed).

## 1. Point by point

| Point | Result | What changed (approval_protocol.py) | Tests (fail before, pass after) |
|---|---|---|---|
| B-1 (Med-Low) non-dict Mapping not copied | FIXED 80af546 | `_freeze`/`_thaw` now copy every `collections.abc.Mapping` and every `Sequence` except str/bytes/bytearray/memoryview. `__post_init__` takes owned plain copies of `step`, `dispatch` and `reasons` once, validates those copies, and freezes those copies. Before, `dispatch` members were validated on the caller's object and then frozen from it, which left a gap between check and freeze. That is closed too. | `test_b1_mapping_proxy_step_and_dispatch_are_copied_not_aliased`: MappingProxyType step and dispatch, a nested proxy in `args`, and mutation after build; the digest does not change. `test_b1_generic_sequence_in_step_is_copied` (UserList; bytes still refused). |
| B-2 (Low) 1e400 -> inf | FIXED 80af546 | `parse_strict` gains a `parse_float=_finite_float` hook that raises ProtocolError on a non-finite result. The existing `parse_constant` keeps NaN/Infinity refused. | `test_b2_parser_rejects_overflowing_numbers`: 1e400, -1e400, nested 1E999, 1e309, and the same through `read_frame`. Finite floats still parse. |
| B-3 (Low) undigestable body constructible | FIXED 80af546 | `__post_init__` ends with `canonical_json(self.to_dict())`. | `test_b3_undigestable_body_refused_at_construction` (4 cases: surrogate in mission_id, in step, in a reason; a 5000-digit int in step). `test_b3_wire_lone_surrogate_refused_at_from_bytes`. |
| B-4 (Low) full_digest field checks | FIXED 80af546 | `nonce` must be 32 lowercase hex (`NONCE_RE`, matching R2's 128-bit `secrets` nonce, i.e. `token_hex(16)`). `boot_id`/`epoch` go through `_text` (non-empty, <= 256 chars, no C0/DEL). `expires_boottime`: `float()` OverflowError is wrapped as ProtocolError, and the value must be finite and >= 0. | `test_b4_full_digest_type_and_range_checks_raise_protocol_error` (29 cases, incl. 10**400, -1, inf, nan). `test_b4_full_digest_accepts_real_values`. Two existing tests used nonce "n"*32/"m"*32, which are not hex; they now use "a"*32/"b"*32. No assertion was weakened. |
| B-5 (Low) C1/bidi/ESC accepted | DEFERRED to S3 (as the review directs); documented and pinned | No behaviour change. Module docstring adds "S3-TODO (B-5)": the S3 renderer (approval_decide) must escape every non-printable character of the whole body, step included. | `test_b5_s3_todo_c1_bidi_currently_accepted_in_text` (U+009B, U+0085, U+202E, U+2028, U+200B). `test_b5_s3_todo_escape_sequences_in_step_currently_accepted`. These tests also assert that the docstring note is present. |
| B-6 (Nit) DEL mutant survived | FIXED 80af546 | none (test gap only) | `test_b6_del_character_rejected` (DEL in mission_id, step_id, reason and dispatch.executable). These passed before the fix by design: they exist to kill mutant B5, which is now KILLED. |
| B-7 (Nit) hash(body) TypeError | FIXED 80af546: explicitly unhashable by design | `__hash__ = None` on ChallengeBody, with a comment. Reason: `==` is dataclass value equality, under which 1 == 1.0 == True, while the digest is type-exact. A hashable body would let a set or dict key conflate bodies with different digests. Identity is `digest()`. | `test_b7_body_is_unhashable_by_design` (checks `__hash__ is None`, that hash() and {body} raise TypeError, and that two bodies are == but have different digests). Only the explicit `__hash__ is None` assertion failed before the fix. |

Carry-forward notes in review B (route_entrypoint dispatch, type-exact step numbers, N6) are not S1 changes and remain carried forward.

## 2. Before/after evidence
- Before (new tests run against 45946fb code): 37 failed, 11 passed. The 11 that passed are the DEL cases, the B-4 cases that already raised ProtocolError (inf/nan/"1000"/True/None/[1.0]), and the B-5 ESC/step pin.
- After, the targeted set from 01-CORE-ENGINE (`tests/test_approval_protocol.py tests/test_protected_state_registry.py tests/test_fable_periph_scope_guard.py`, `-p no:cacheprovider`, D: basetemp): **246 passed, 4 xfailed**. Review B had 198 passed, 4 xfailed; the difference is the 48 new tests.
- Full hermetic suite: see section 4.

## 3. Mutations (scratch export of 80af546 at D:\jarvis-work\f102-fix\mut; `pytest -x tests/test_approval_protocol.py`; source restored and checked)

| Mutation | Result (first killing test) |
|---|---|
| M1 drop reasons from body | KILLED (test_body_canonical_bytes_stable) |
| M2 drop gate from body | KILLED (test_body_canonical_bytes_stable) |
| M3 truncate approval_content_sha256 to 16 hex | KILLED (test_body_canonical_bytes_stable) |
| B4 timeout 0.0 allowed | KILLED |
| B5 DEL allowed in text | **KILLED** (test_b6_del_character_rejected), was SURVIVED |
| B6 freeze keeps lists | KILLED |
| B7 from_dict skips _check_plain | SURVIVED: equivalent mutant (review B: `__post_init__` repeats the check, and now so does the B-3 encode) |
| B8 decode cap off by one | KILLED |
| B9 no float() on expires | KILLED |
| B10 full_digest drops epoch | KILLED |
| B11 reasons sorted | KILLED |
| B12 gate allowlist loosened | KILLED |
| B13 depth limit 64 | KILLED |
| F1 `_freeze` handles only dict (B-1) | SURVIVED: equivalent mutant. `_freeze` now only ever receives the plain dict/list copy made by `_thaw`. The B-1 defence is `_thaw` plus freezing the owned copy, which F13-F16 and F2/F3 cover. |
| F2 step stored without copy | KILLED |
| F3 dispatch stored without copy | KILLED |
| F4 no parse_float hook (B-2) | KILLED |
| F5 no encode at construction (B-3) | KILLED |
| F6 nonce unchecked / F7 boot_id unchecked / F8 epoch unchecked (B-4) | KILLED / KILLED / KILLED |
| F9 negative expiry allowed / F10 overflow not wrapped (B-4) | KILLED / KILLED |
| F11 hashable again (B-7) | KILLED |
| F12 S3-TODO note removed (B-5) | KILLED |
| F13 `_thaw` handles only dict | KILLED |
| F14 `_thaw` handles only list/tuple | KILLED |
| F15 dispatch validated without owned copy | KILLED |
| F16 bytes treated as sequence | KILLED |

M1-M3 stay killed. The DEL survivor is now killed.

## 4. Full hermetic suite
Command, run once on Windows from the worktree's 01-CORE-ENGINE at 80af546: `python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\f102-fix\tmp\full`, with PYTHONDONTWRITEBYTECODE=1.

Result: **2 failed, 2158 passed, 16 skipped, 21 deselected, 26 xfailed** in 195.75 s.
- The only failures are the known F-122 base pair: `test_write_file_wraps_every_os_error[AUX:]` and `[sub/AUX:]`.
- 2158 = review B's 2110 + the 48 new tests.
- Log: D:\jarvis-work\f102-fix\full.log.

Not run: Linux. The ruling requires both platforms per step; this is still open, as it was in review B.
