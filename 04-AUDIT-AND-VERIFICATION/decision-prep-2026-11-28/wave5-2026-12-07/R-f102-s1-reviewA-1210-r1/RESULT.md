STATUS: FINAL - VERDICT: PASS-WITH-NITS

# R-f102-s1-reviewA-1210-r1: independent review A of F-102 step S1 (approval protocol)

Reviewer: independent reviewer A (fresh Claude agent, no Codex). Read-only on the worktree.
Under review: D:\jarvis-work\build\wt-f102, feat/f102-approval-broker, fb3c3ef on master aec1c87.
Binding: COUNCIL-f102-impl-scope-1209-r1 (S1 only), W-f102-design-1207-r1a section 4. Worker report: W-f102-s1-1210-r1.
Second-person check: pending (Javed).

## 1. Scope
- Diff touches exactly 4 files: NEW security/approval_protocol.py, NEW tests/test_approval_protocol.py, security/scope_guard.py (+1 FORBIDDEN_RELATIVE entry), security/protected_state_registry.py (+1 PROTECTED SourceArtifact). Ruled location and name. No forbidden file touched.
- Lockstep registration is correct; test_protected_state_registry.py is green.
- Store EXEMPT row deferred to S3 (the step that creates the store). Acceptable.
- NIT-S1: the ruling says "append ... No other line". The entry is inserted before `configs/objectives.json`, not appended, and that existing line lost one space of comment alignment (whitespace-only edit to a line outside the ruled change). Cosmetic, but restore the original line byte-for-byte.

## 2. Protocol strictness
Good:
- Canonical JSON: sort_keys, compact separators, allow_nan=False, ensure_ascii=False. `_check_plain` refuses non-string keys (json.dumps would silently stringify them), non-finite floats, tuples and other types, depth > 32. Lone surrogates are refused (encode is inside the try).
- Parser: duplicate keys (nested too), NaN/Infinity/-Infinity, invalid UTF-8, trailing data, BOM all -> ProtocolError.
- Body: exact key set, exact dispatch key set, bool-is-not-int guard, v == 1, kind fixed, gate in {G4, G5}, index >= 0, route_digest and approval_content_sha256 full 64 lowercase hex with \A..\Z anchors, reasons a list of str (order, duplicates and text all bound; 5 reason cases tested).
- Digest: full SHA-256 over canonical bytes; golden bytes frozen. full_digest binds body_sha256, nonce, boot_id, epoch, expires_boottime (each tested). Constants 900/600/8/64 are module constants, not read from env.
- Framing: 4-byte big-endian length, 1..262144, length checked before any payload read (test asserts only 4 bytes requested), truncation fails closed, short reads reassembled.
- Stdlib only: enforced by an AST test that also forbids os/socket/sqlite3/subprocess in this module.
- No decision fields and no free-text input into decisions exist in this module.

Findings (my probes, D:\jarvis-scratch\f102s1-revA, probe script in session scratchpad):
- N1 (fix before S3 uses from_dict at PROPOSE ingress): dispatch MEMBER types are not validated. ChallengeBody.from_dict ACCEPTS executable=5, executable="", timeout_seconds="600", timeout_seconds=True, sandbox_mode=["x"], model={"a":1}. This contradicts "rejects every wrong-typed field" and R2 "malformed input -> ERR and no state change": once S3 stores PROPOSE bodies, a malformed body would create a pending row. Not a bypass today: a consume recomputes from the live dispatcher, so the digest cannot match (fail-closed). Fix: executable non-empty str; model None or str; sandbox_mode str (ideally the CodexCliDispatcher allowlist); timeout_seconds float, finite, > 0, not bool. Add tests.
- N2: canonical int/float ambiguity for timeout_seconds. 600 and 600.0 give different digests. build_dispatcher coerces with float(); build_dispatch does not. If S4/S5 ever build the body from raw config on one side and the coerced value on the other, every Tier-3 approval fails (fail-closed, but a liveness trap). Coerce or require float in build_dispatch; same note for expires_boottime in full_digest (SQLite round-trip in S3).
- N3: other identity fields only type-checked: mission_id "", step_id "" or "hello world\n", effective_risk_tier -7 / 0 / 10**30, reasons [], step {} all accepted. All are inside the digest, so not exploitable, but a G4 body with tier < 3 or empty reasons is meaningless. Consider step_id = Crockford format (core/identity), tier >= 3 for G4, non-empty reasons.
- N4: ChallengeBody is frozen but holds the caller's mutable step/dispatch dicts; mutating the step after construction changes body.digest() (probed: digest changed). S4/S5 must compute once or the class should deep-copy on construction.
- N5: the 32-level depth limit is untested (my mutation O2 survives).
- N6: challenge_id format is not defined in S1 (worker deliberately did not port the regex). The ruling's S1 row does not name it, so not a scope defect, but S3/S4 must define a strict challenge_id format (fixed length, fixed alphabet) and S5 ingress must enforce it; record as a carry-forward.
- Replay/reuse at protocol level: bound by nonce/boot_id/epoch/expiry in full_digest and gate in the body (G4 cannot be spent as G5). Single-use itself is S3. Nothing missing for S1.

## 3. Runs (scratch copy D:\jarvis-scratch\f102s1-revA\, git archive of fb3c3ef and aec1c87)
- tests/test_approval_protocol.py + tests/test_protected_state_registry.py + tests/test_fable_periph_scope_guard.py: 147 passed, 4 xfailed (matches the worker). The four named S1 tests exist and pass.
- Mutations (driver mutA.py, pytest -x on test_approval_protocol.py; original restored):
| Mutation | Result |
|---|---|
| W-M1 drop reasons from body | KILLED (canonical_bytes_stable) |
| W-M2 drop gate from body | KILLED (canonical_bytes_stable) |
| W-M3 truncate approval_content_sha256 to 16 hex | KILLED (canonical_bytes_stable) |
| W-M6 duplicate keys accepted | KILLED (parser_rejects...) |
| W-M7 NaN accepted | KILLED (parser_rejects...) |
| W-M11 full_digest ignores boot_id | KILLED (full_digest_binds...) |
| O1 bool accepted as int | KILLED |
| O2 depth limit removed | SURVIVED (N5) |
| O3 sha256 regex not end-anchored | KILLED |
| O4 zero-length frame accepted | KILLED |
| O5 truncated frame tolerated | KILLED |
| O6 full_digest ignores nonce | KILLED |
| O7 negative index accepted | KILLED |
| O8 dispatch key set unchecked | KILLED |
| O9 ensure_ascii=True | KILLED |
| O10 gate allowlist removed | KILLED |
- interpreter_trace on both copies: identical 80-line output, CRITICAL 0, HIGH 10, total 15; no finding mentions approval_protocol. Delta: none.
- Not run (per brief): full suite, Linux.

## 4. Verdict
PASS-WITH-NITS. S1 meets the ruling's named tests and the applicable mutations (M1-M3) are killed. N1 is a real strictness gap against R2 and must be fixed (with tests) before S3 consumes from_dict; N2 and N4 should be fixed in the same pass; N3, N5, NIT-S1 are small; N6 is a carry-forward to S3/S4/S5.
