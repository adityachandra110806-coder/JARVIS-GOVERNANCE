STATUS: FINAL - VERDICT: PASS-WITH-NITS

# F102-S1-REVIEW-B: independent review B of F-102 step S1 (approval protocol)

Reviewer: independent reviewer B (fresh Claude agent, no Codex). I did none of the work. I did not edit the worktree.
Under review: feat/f102-approval-broker at 45946fb (fb3c3ef + review-A fixes), base master aec1c87, worktree D:\jarvis-work\build\wt-f102 (local only).
Binding records: wave5-2026-12-07\COUNCIL-f102-impl-scope-1209-r1\RESULT.md (FINAL, S1 row + section 7), W-f102-s1-1210-r1\RESULT.md (worker), R-f102-s1-reviewA-1210-r1\RESULT.md (review A).
Scratch: D:\jarvis-work\review-f102b\{head,base} (git archive of 45946fb and aec1c87), tmp\ for basetemp. Probe and mutation drivers are in my session scratchpad (probeB.py, mutB.py, tdemo.py).
Second-person check: pending (Javed).

## 1. Verdict
PASS-WITH-NITS. S1 does its scoped step and nothing more. The four binding test names exist and pass. Every mutation in the ruling that applies to S1 (M1, M2, M3) is killed. Review A's N1-N5 and NIT-S1 are fixed. One exception: N4 (frozen body) is only partly fixed. A non-dict Mapping passed in is not copied (B-1 below). Nothing found is a bypass: every defect fails closed or is latent until S3-S5. B-1 should be fixed before S2/S5 starts building bodies from live steps. The others can go in the same pass or be carried forward.

## 2. Confirmed problems
Paths are relative to 01-CORE-ENGINE/. Line numbers are at 45946fb.

B-1 (Medium-Low; N4 only partly fixed). The deep freeze skips Mappings that are not dicts.
- Where: `security/approval_protocol.py:246` and `:249` accept any `Mapping` for `step` and `dispatch`. `_freeze` at `:164-170` copies only `dict`, list and tuple, and returns any other object unchanged (`:170`). `sset("step", _freeze(self.step))` at `:266-267` therefore keeps the caller's own object when it is a `MappingProxyType`, or when a dict contains a nested `MappingProxyType`.
- How confirmed (probeB P1, P1b, P1c): I built a body with `step=MappingProxyType(inner)` and then mutated `inner`. `body.digest()` changed. The same happens with a nested proxy inside `args`. With `dispatch=MappingProxyType(dd)`, setting `dd["executable"]="/tmp/evil"` changed `body.dispatch["executable"]` to `/tmp/evil`.
- Why it matters: the repo already passes steps around in exactly this form. `core/coordinator.py:412` builds `steps=tuple(MappingProxyType(step) for step in steps)`, which wraps the caller's dict without copying it. A body built from such a step in S2/S5 would silently follow later changes to the live step. That is the TOCTOU N4 was meant to close. It stays fail-closed only if S3 stores canonical bytes rather than the object.
- Suggested fix: in `_freeze`, treat every `Mapping` (not just `dict`) as a copy: `MappingProxyType({k: _freeze(v) for k, v in obj.items()})`. Or require a plain `dict` at construction. Add a test that uses a `MappingProxyType` step and dispatch.

B-2 (Low). `parse_strict` accepts out-of-range numbers that become Infinity.
- Where: `:126-137`. `parse_constant` catches only the literals NaN/Infinity/-Infinity. Overflowing literals go through `float()` and become inf.
- How confirmed: `parse_strict(b'{"a":1e400}')` returns `{'a': inf}`, and `parse_strict(b'[-1e400]')` returns `[-inf]` (P2/P2b).
- Context: R1 says "the parser rejects ... NaN/Infinity". `ChallengeBody.from_dict` still refuses the value later (`_check_plain`), so bodies are safe. But `read_frame` (`:366`) hands inf to any S4 request handler.
- Fix: pass `parse_float=` a function that returns `float(s)` and raises `ProtocolError` when the result is not finite. Add 1e400 and -1e400 to the parser test.

B-3 (Low). A body can be constructed that cannot be digested.
- Where: `__post_init__` (`:213-268`) never runs the canonical encoder.
- How confirmed: lone surrogates (via the wire with `"\ud800"`, or directly in `mission_id`) and ints with more than 4300 digits in `step` both build a valid `ChallengeBody`. Calling `.digest()` then raises `ProtocolError` (P3, P3c, P8).
- Impact: fails closed, but "validated at construction" is not fully true.
- Fix: call `canonical_json(self.to_dict())` once at the end of `__post_init__`, or reject surrogates in `_text`.

B-4 (Low). `full_digest` does not type-check the broker fields, and can raise an exception that is not a `ProtocolError`.
- Where: `:311-329`. `nonce`, `boot_id` and `epoch` accept any JSON value: `nonce=None`, `nonce=5` and `epoch=["e"]` all digest (P6/P6b).
- `expires_boottime=10**400` raises `OverflowError` at `float()` (`:327`), not `ProtocolError` (P6c). This breaks the module's contract that every error is a `ProtocolError` (`:67`). An S3 broker that catches only `ProtocolError` would crash instead of answering ERR.
- Fix: require `nonce` to be 32 lowercase hex, and `boot_id`/`epoch` to be non-empty bounded control-free str via `_text`. Wrap the `float()` conversion, or bound `expires_boottime` (finite, >= 0).

B-5 (Low; carry-forward to S3, approval_decide rendering). The "no control characters" check is narrower than its docstring.
- `_text` (`:181-188`) rejects only C0 and DEL. It accepts:
  - C1 controls, including U+009B (8-bit CSI) and U+0085;
  - bidi override U+202E;
  - U+2028;
  - zero-width U+200B (P4).
- `step` content is not filtered at all: ESC sequences such as `"\x1b[2J\x1b[1A"` in `args` are accepted (P5).
- The digest still binds the exact bytes, so this is not a digest weakness. It is a display-spoofing risk once S3 shows the challenge to the operator.
- Fix: either widen `_text` (reject Unicode categories Cc and Cf, plus Zl/Zp), or make S3's renderer escape every non-printable character of the whole body (step included). Record this explicitly in the S3 brief.

B-6 (Nit; test gap). Mutation B5 survived: removing `or ord(ch) == 0x7F` from `_text` (`:186`) passes all 83 tests. Add a DEL (`"\x7f"`) case to `test_from_dict_value_level_validation`.

B-7 (Nit). `hash(body)` raises `TypeError` (unhashable field) (P9). This is harmless unless S3 puts bodies in sets or uses them as dict keys. Either set `eq=True, unsafe_hash=False` explicitly or document it.

Carry-forward notes (not S1 defects):
- `route_entrypoint.build_dispatcher` (`core/route_entrypoint.py:332-334`) accepts `timeout_seconds` as a string (`float("600")`) and `model=""`. S5 should build `dispatch` from the constructed dispatcher's attributes, not from raw config. Otherwise `model=""` gives a permanent `ProtocolError` and every Tier-3 approval is denied. That fails closed but blocks every approval.
- Numbers inside `step` stay type-exact: `1` and `1.0` digest differently, and so do `0.0` and `-0.0` (P7). This is correct for strict binding, given that both sides re-derive the body from the same Python objects. S5 must not round-trip `step` through any other encoder.
- N6 (challenge_id format) stays carried forward to S3/S4/S5, as review A and the worker recorded.

## 3. Verified claims
- **Scope.** `git diff --stat aec1c87..45946fb` shows exactly 4 files:
  - NEW `security/approval_protocol.py`;
  - NEW `tests/test_approval_protocol.py`;
  - `security/scope_guard.py`: +4 lines, appended at the end of FORBIDDEN_RELATIVE (`:101-104`); the `configs/objectives.json` lines are untouched;
  - `security/protected_state_registry.py`: +4 lines, appended at the end of SOURCE_ARTIFACTS (`:143-146`).
  No forbidden file is touched. NIT-S1 is fixed.
- **Purity / no bypass.**
  - Imports are only hashlib, json, re, struct, dataclasses, types and typing (`:20-26`).
  - No `os`, no environ access, no flags, no I/O, no `core/` import.
  - The constants 900/600/8/64 are literals (`:31-34`).
  - No approve or decision path exists in this module, so there is nothing to auto-approve.
  - A diff scan found no secrets or personal data. The commit author line carries the git identity, which is normal.
- **Canonical encoding.**
  - `sort_keys`, `(",", ":")`, `allow_nan=False` and `ensure_ascii=False` (`:103-106`).
  - Non-string keys, tuples, other types, non-finite floats and depth > 32 are refused before `json.dumps` (`:72-96`).
  - Golden bytes are frozen in the tests. Key order of nested dicts does not change the bytes.
  - Non-canonical wire input (whitespace, indent) parses to the same body and digest (P12). That is acceptable because digests are always recomputed.
- **Float canonicalization (review A N2).**
  - `timeout_seconds` must be a float, finite and > 0 (`:255-260`); an int 600 is refused.
  - `build_dispatch` coerces to float (`:158-160`).
  - `full_digest` normalizes `expires_boottime` to float (`:327`); an int 1000 and a float 1000.0 give the same digest.
- **Strict dispatch members (N1).** `executable` and `sandbox_mode` must be non-empty str; `model` must be None or non-empty str (`:251-254`). The 24-case test covers both the dict path and the wire path.
- **Value-level checks (N3).**
  - ids are non-empty, at most 256 chars and free of C0 characters;
  - tier must be between 0 and 3;
  - reasons must be a non-empty list of strings.
- **Frozen body (N4)** for plain dict/list input: the caller's mutations have no effect, `to_dict` hands out copies, and the containers are read-only. The exception is B-1.
- **Depth (N5):** a test exists and kills the depth mutation (my B13).
- **Framing:**
  - 4-byte big-endian length, accepted range 1..262144;
  - the length is validated before any payload byte is read;
  - truncation raises an error and short reads are reassembled.
- **Tests run** from the worktree's 01-CORE-ENGINE with `-p no:cacheprovider`, a D: basetemp and PYTHONDONTWRITEBYTECODE=1:
  - Command: `tests/test_approval_protocol.py tests/test_protected_state_registry.py tests/test_fable_periph_scope_guard.py`.
  - Result: **198 passed, 4 xfailed** (0.85 s). This matches the worker's report.
  - `git status` in the worktree stayed clean.
- **Mutations I re-ran myself** (scratch copy of 45946fb, `pytest -x tests/test_approval_protocol.py`, original restored):

| Mutation | Result |
|---|---|
| M1 drop reasons from body | KILLED (canonical_bytes_stable) |
| M2 drop gate from body | KILLED (canonical_bytes_stable) |
| M3 truncate approval_content_sha256 to 16 hex | KILLED (canonical_bytes_stable) |
| B4 timeout 0.0 allowed | KILLED |
| B5 DEL allowed in text | SURVIVED (B-6) |
| B6 freeze keeps lists | KILLED |
| B7 from_dict skips `_check_plain` | SURVIVED. Equivalent mutant: `__post_init__` repeats the check. Not a gap. |
| B8 decode cap off by one | KILLED |
| B9 no float() on expires | KILLED |
| B10 full_digest drops epoch | KILLED |
| B11 reasons sorted (order-insensitive) | KILLED |
| B12 gate allowlist loosened | KILLED |
| B13 depth limit 64 | KILLED |

- **`tools.interpreter_trace .`** on both exports: identical summary, CRITICAL 0, HIGH 10, total 15. Delta: none.
- **Full hermetic suite (Windows, HEAD export, from the repo root):** fails only the base-list F-122 pair. See section 6.

## 4. The ~30 s `test_real_subprocess_timeout_raises_timeout_expired_not_generic_error`
Finding: this is pre-existing on master, S1 did not cause it, and it is a real Windows bug. The timeout is not honoured promptly when the executable spawns grandchildren.

- **Measured.** I ran the test alone on clean `git archive` exports:

| Export | Call time | Wall time |
|---|---|---|
| aec1c87 (base) | 30.14 s | 30.6 s |
| 45946fb (head) | 30.13 s | 30.9 s |

  S1 touches neither `core/codex_cli_dispatcher.py` nor the test file.
- **Mechanism.** The test fixture `fake_codex_bin` (`tests/test_codex_cli_dispatcher.py:98-116`) wraps the fake in a `.cmd` shim on Windows. `cmd.exe` is the direct child and it starts `python fake_codex.py` as a grandchild. On `TRIGGER_TIMEOUT` the grandchild sleeps 30 s (`:62-63`). The dispatcher calls `executable.run(..., capture_output=True, timeout=1.0)` (`core/codex_cli_dispatcher.py:247-255`, via `tests/cp13_test_support.py:14-15` -> `subprocess.run`).

  In CPython 3.12.10, `subprocess.run` on timeout calls `process.kill()`. Then, **on Windows only**, it calls `process.communicate()` with no timeout to collect output. On POSIX it only calls `wait()`. `kill()` ends `cmd.exe` but not the grandchild, which inherited the stdout/stderr pipe handles. So `communicate()` blocks until the grandchild exits and the pipes reach EOF: 1 s timeout + ~29 s left of the sleep = ~30 s.
- **Standalone demo** (tdemo.py, timeout=1.0):

| Case | Result |
|---|---|
| direct python child, capture_output | TimeoutExpired after 1.0 s |
| .cmd shim -> python grandchild (sleep 12), capture_output | TimeoutExpired after 12.1 s |
| same shim, no capture | 1.0 s |
| shim with sleep 6 | 6.1 s |

  The delay always equals the grandchild's remaining lifetime.
- **"Once hung."** If the grandchild never exits (or is stuck), `subprocess.run` blocks forever and the 1 s timeout means nothing. The worker's run on 12-10 hung exactly this way until they killed the fake-codex child. I could not reproduce an indefinite hang with the 30 s sleep. The mechanism fully explains one, but not why that particular run took longer than 30 s.
- **Is it a real bug?** Yes, on Windows.
  - A real `codex` on Windows is normally an npm `.cmd` shim that starts `node`. Any grandchild that holds the pipes stops a Codex dispatch from honouring `timeout_seconds`. The caller (MissionRunner/route) blocks until the tool tree exits.
  - The module docstring (`core/codex_cli_dispatcher.py:45-54`) records grandchildren as "may be orphaned", NOT VERIFIED / DEFERRED. It understates the Windows effect: the caller does not just leave an orphan, it stops returning at all.
  - On Linux (production target), `subprocess.run` does `kill()` + `wait()` without draining the pipes, so the direct child's timeout should be honoured and grandchildren orphaned as documented. NOT VERIFIED here (no Linux run, and no VM per the brief). The `JARVIS_F108_WORKER` `managed_run` path (`:242-245`) was not examined.
  - The test asserts only the exception type, not how long it took, so it passes while the timeout is broken.
- **Suggested fix** (separate finding, outside S1):
  - On Windows, run the child in a Job Object with KILL_ON_JOB_CLOSE, or use `CREATE_NEW_PROCESS_GROUP` plus `taskkill /T /F /PID`, then a bounded `communicate(timeout=...)`.
  - Or avoid `subprocess.run` and manage `Popen` yourself with a bounded drain after killing the tree.
  - Add `assert elapsed < timeout + 5` to this test.
  - Register it as a new finding, or as an addendum to the existing grandchild-cleanup limitation. Note that `/route` on this Windows host is affected.

## 5. Not verified
- FIDO2 / pam_u2f, the broker, the socket, SO_PEERCRED, state machine, decide: all S3-S6, not present in S1. Hardware touch is NOT TESTED (no key).
- The Linux hermetic suite and the S1 tests on Linux. The ruling requires both platforms per step; no Linux run was made here.
- Linux timeout behaviour of the Codex dispatcher (section 4).
- Base-master full-suite baseline: I did not run it myself. I relied on the ruling's base list.

## 6. Full hermetic suite (Windows, HEAD export 45946fb, repo root, `python -m pytest -q -p no:cacheprovider`)
Result: **2 failed, 2110 passed, 16 skipped, 21 deselected, 26 xfailed** in 211 s. This matches the worker's tally exactly.
- The only 2 failures are the known F-122 Windows pair, which is on the ruling's base list:
  - `test_write_file_wraps_every_os_error[AUX:]`
  - `test_write_file_wraps_every_os_error[sub/AUX:]`
- No other failures. The Codex timeout test passed in this run, taking its usual ~30 s.
- Log: D:\jarvis-work\review-f102b\full-head.log.
