STATUS: FINAL

# W-f102-s1-1210-r1: F-102 step S1 (approval protocol)

Commit: fb3c3ef4b32fb630c1ca82c816f529e5949e1ebb on feat/f102-approval-broker (base master aec1c87). Not pushed.
Ruled by: COUNCIL-f102-impl-scope-1209-r1 (S1 only). Second-person check: pending (Javed).

## Files (all under 01-CORE-ENGINE/)
- NEW security/approval_protocol.py: R1 canonical body v1 (ChallengeBody, canonical_json, strict parse_strict, build_dispatch with explicit defaults), R2 full_digest and length-prefixed framing (encode_frame, decode_frame_length, read_frame, 256 KiB cap), fixed constants (DECISION_TTL_S 900, PENDING_TTL_S 600, 8 per peer, 64 total). ProtocolError defined in the same file (no errors.py: the ruling names none). Pure stdlib; no I/O, no core/ imports.
- NEW tests/test_approval_protocol.py (32 tests).
- security/scope_guard.py: one entry appended to FORBIDDEN_RELATIVE with comment.
- security/protected_state_registry.py: one SourceArtifact PROTECTED for the same path. No RuntimeArtifact row (the store exemption belongs to S3).

## Port from the bundle/platform draft
Ported: constants, canonical_json, parse_strict, ChallengeBody, full_digest, framing. Changed: relocated, errors merged in, canonical_json now rejects non-string keys itself (json.dumps would silently stringify int keys), route_digest must be full sha256, build_dispatch added. NOT ported: Request/Decision dataclasses, verbs, challenge-id regex, errors.py, store/server/client/decide (S3/S4 scope).

## Named tests (all pass)
test_body_canonical_bytes_stable (frozen golden bytes), test_parser_rejects_duplicate_keys_nan_nonstring_keys, test_frame_cap_256k, test_body_digest_changes_on_each_field (19 parametrized cases covering every body field and each dispatch member; a guard test asserts coverage of BODY_KEYS/DISPATCH_KEYS). Extras: truncated/malformed frames, exact-keys/full-hex validation, full_digest binds each broker field, constants, stdlib-only AST check, registration lockstep.
Red-first: the registration test and a test bug failed before registration; the rest passed on first implementation, with mutation runs used to prove they bite.

## Mutations (scratch copies under D:\jarvis-scratch\f102s1-mut\, driver in session scratchpad; all KILLED)
| Mutation | Result | Killed by |
|---|---|---|
| M1 drop reasons from body | KILLED | test_body_canonical_bytes_stable |
| M2 drop gate from body | KILLED | test_body_canonical_bytes_stable |
| M3 truncate approval_content_sha256 to 16 hex | KILLED | test_body_canonical_bytes_stable |
| M4 no encode-side frame cap | KILLED | test_frame_cap_256k |
| M5 decode accepts oversized length | KILLED | test_frame_cap_256k |
| M6 duplicate keys accepted | KILLED | test_parser_rejects_... |
| M7 NaN/Infinity accepted | KILLED | test_parser_rejects_... |
| M8 non-string keys stringified | KILLED | test_parser_rejects_... |
| M9 ensure_ascii=True | KILLED | test_body_canonical_bytes_stable |
| M10 sort_keys off | KILLED | test_body_canonical_bytes_stable |
| M11 full_digest ignores boot_id | KILLED | test_full_digest_binds_every_broker_field |
| M12 full_digest ignores epoch | KILLED | test_full_digest_binds_every_broker_field |
| M13 from_dict accepts short content digest | KILLED | test_from_dict_requires_exact_keys_and_full_hex |
| M14 dispatch dropped from body | KILLED | test_body_canonical_bytes_stable |
| M15 extra body keys accepted | KILLED | test_from_dict_requires_exact_keys_and_full_hex |
Run with -x, so the first failing test is listed. The ruling's S1-applicable mutations are M1, M2, M3. The other named mutations (epoch/boot_id/expiry/spent/peer-UID/principal/service etc.) belong to S2-S5.

## Suites
- From 01-CORE-ENGINE (--basetemp=D:\jarvis-scratch\f102s1-pt): test_approval_protocol + test_protected_state_registry + test_fable_periph_scope_guard = 147 passed, 4 xfailed.
- Full suite from the worktree root (Windows): 2 failed, 2059 passed, 16 skipped, 21 deselected, 26 xfailed. The 2 failures are the known F-122 strict-XPASS pair, test_write_file_wraps_every_os_error[AUX:] and [sub/AUX:]. Nothing else fails.
- Not run: Linux suite, base-master baseline run, tools.interpreter_trace (Windows-only worker; run before review).

## Deviations
None.


## Review A fixes 2026-12-10

Review A (PASS-WITH-NITS) fixes, one commit on top of fb3c3ef (SHA below). All within S1 scope (same 4 files).
- N1: ChallengeBody validates every dispatch member strictly: executable non-empty str, model None or non-empty str, sandbox_mode non-empty str, timeout_seconds finite positive float (bool, int, str, None rejected). Validation moved into __post_init__ so direct construction and from_dict behave identically. Tests: test_from_dict_rejects_malformed_dispatch_members (24 cases, both dict and wire path).
- N2: timeout_seconds must be a float in the body; build_dispatch coerces with float(); full_digest normalizes expires_boottime to float (bool/str/None rejected). Test: test_int_and_float_timeout_cannot_produce_different_digests.
- N3: value-level rules: mission_id/step_id non-empty, <=256 chars, no control characters (the repo defines no strict step_id format: step_id_for allows any string, so no Crockford rule); effective_risk_tier 0..3; reasons non-empty list of non-empty control-free strings (<=4096); executable <=4096. Test: test_from_dict_value_level_validation (21 cases) plus accepted-values test. Judgement call: an empty reasons list is rejected because Gate 4 only asks when it has reasons; a tier below 3 is still accepted (design allows non-Tier-3 reasons).
- N4: step, dispatch and reasons are deep-frozen at construction (MappingProxyType / tuples, copied from the caller's objects); to_dict returns fresh thawed copies. Test: test_body_is_deeply_immutable_and_digest_is_stable.
- O2/N5: test_nesting_depth_limit (32 ok, 33 refused, deep dict, deep step in a body, 200000-deep parse payload).
- NIT-S1: scope_guard entry now an APPEND at the end of FORBIDDEN_RELATIVE; the configs/objectives.json line is byte-identical to master (diff vs aec1c87 is +4 lines only). The registry SourceArtifact was moved to the end of SOURCE_ARTIFACTS likewise.
- N6 carry-forward: S1 does NOT define challenge_id. S3/S4 must define a strict challenge_id format (fixed length, fixed alphabet) and S5 ingress must enforce it.

Mutations re-run (scratch copies, registration test deselected there because the copies lack core/): 33 mutations, all KILLED: the original M1-M15, O1, O2 (killed by test_nesting_depth_limit), and N1a-d, N2a-c, N3a-e, N4a-d (each killed by a named new test).
Tests: S1 + registry + scope_guard from 01-CORE-ENGINE: 198 passed, 4 xfailed.Fix commit: 45946fb8ea61c8af21081563d9c32cbc09683349. Full Windows suite: 2 failed, 2110 passed, 16 skipped, 21 deselected, 26 xfailed; the 2 failures are the known F-122 [AUX:] pair. (Note: during this single run test_real_subprocess_timeout hung on its fake-codex child; I killed that child process and the run then completed. It was not re-run separately, and it passed in the final tally.)
