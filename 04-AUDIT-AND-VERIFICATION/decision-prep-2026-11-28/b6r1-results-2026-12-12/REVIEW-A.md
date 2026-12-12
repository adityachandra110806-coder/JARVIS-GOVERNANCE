# REVIEW-A: independent read-only review of WP-A `b6r1/a-layout-v2`

- Reviewed: `git diff 45430f1 f2a18966c024b570c1cad49d2e2c3e44b9e9192e` (one commit `f2a1896`, 4 files, +1011/-14)
- Spec: CONTRACT-B6-R1 r2.1 sections 0 (R-2, R-3, R-17), 1.2, 1.4, 6 WP-A; Council CQ-1 conditions; builder report RESULT-A.md
- Method: read-only git (`diff`, `show`, `grep`) only. No tests were run by this reviewer (read-only brief). Nothing was changed.
- Reviewer: independent Opus, 2026-12-11. Not the builder.

## VERDICT: PASS-WITH-FIXES

There are no code defects that weaken a check. Protocol 1 behaviour is preserved, protocol-2 parsing fails closed, the reader role
cannot be satisfied by the daemon identity, and the latch semantics hold. The single BLOCKING item is **missing evidence**, not
code: the contract's PASS criteria ("A-T1..A-T14 pass; suite green" on Windows **and** clean Linux) are not yet met. The L and LR
tests were never run, and the full suite was not run on either OS. WP-A must not be stacked onto `b6r1/integration` until finding 1
is closed. The remaining findings are SHOULD-FIX or NIT.

## Checks requested

| # | Check | Result |
|---|---|---|
| 1 | Protocol 1 byte-for-byte unchanged | **Holds.** `MANIFEST_FIELDS` is untouched. For `protocol_version == 1` (exact int), `_manifest_fields` selects `MANIFEST_FIELDS`, so `read_record(raw, MANIFEST_FIELDS)` is the same call as before. The policy test `MANIFEST_FIELDS_BY_PROTOCOL.get(protocol) is fields` is equivalent to the old `== 1` for that list (bool is excluded by `type is int`). Path rules and the `SafetyBinding(...)` constructor arguments are unchanged; the two new trailing fields are 1/None. `store()` for protocol 1 makes the exact old `pin_directory(self.db.parent, writable_group=self.gid, mount_policy=self.mount_policy)` call (A-T14 pins it). The `pin_directory` default `store_mode=STORE_MODE[1]` = 0o1770 keeps `jarvis-death-check:58,77` and every other caller as before. Exception types on malformed input are unchanged: `_manifest_fields` performs the same `json.loads(raw.decode("ascii"))` that `read_record` performed first. The only text difference is for a manifest that was never valid protocol 1 (finding 5). |
| 2 | Protocol-2 parsing fails closed | **Holds.** The field list is selected by exact int 1/2. Anything else falls back to the protocol-1 list and is then refused (r2.1 N-r2-2, accepted). `read_record` enforces the exact field set and canonical order (so a missing, extra or reordered field is refused, and duplicate keys fail the canonical check). `reader_uid` must be `type is int`, > 0 and != `daemon_uid`. A protocol-1 record carrying `reader_uid` is refused in both positions (A-T4). A-T3 covers each case in the contract plus null, float, protocol float and protocol missing. |
| 3 | `require_reader` | **Holds.** Linux only. It requires protocol 2 and an int `reader_uid` > 0, `getresuid() == (reader_uid,)*3`, `store_gid` absent from resgid and from getgroups, and CapEff/CapPrm/CapAmb = 0, with a missing cap line refused. Its only file access is `/proc/self/status`; it never touches the store. The daemon identity cannot pass it: `reader_uid != daemon_uid` is enforced at parse time, and the daemon's resgid is `store_gid` (which `require_daemon` demands), so the group check refuses even a code-built binding with `reader_uid == uid` (see NIT 3). |
| 4 | `STORE_MODE_V2` and no literals | **Holds.** 0o1771 is defined once (`safety_binding.py:36`). `STORE_MODE[2]`, `store_mode_for(2)` and `store()` all derive from it. `pin_directory` refuses any `store_mode` that is not exactly an int in `STORE_MODE.values()`, bool included, before the platform check (r2.1 accepted). The store branch compares `mode != store_mode`. No other production 1770/1771 literal exists in `core/`. |
| 5 | `process_latch` | **Holds.** It uses the same global `_LATCH_REASON` under the same `_LATCH_LOCK`, and `KillSwitch._lock` *is* `_LATCH_LOCK` (`safety.py:345`), so lock identity is unchanged. The RLock re-entry from `trip()` (which holds `self._lock` and then calls `_latch`) still works. The latch is set once, there is no clear API, and `process_latch_reason()` reads under the lock. The new empty-reason substitution is unreachable from existing callers (NIT 4). The `safety.py` diff contains only the two new functions and the `_latch` body. `status`, `trip`, `binding_report` and `enforcement_report` are byte-identical (not in the diff). |
| 6 | `manifest_bytes` | **Holds.** It performs no filesystem writes (only `os.fspath`, `_absolute`, `canonical`, `secrets`). It emits `MANIFEST_FIELDS_V2` order, a fresh `token_hex(16)`, `witness = db + ".witness"`, `halt = ANCHOR/HALT` and `SELF_BIND`. It enforces the size cap at 4096 bytes, the same limit `Directory.read(MANIFEST, 4096)` accepts (it reads limit+1). It then runs the same `_manifest_fields` -> `read_record` -> `_manifest_binding` path as `load_binding`, so its output is by construction what `load_binding` accepts (A-T7 round-trips through the real parser). It is keyword-only and protocol 2 only. |
| 7 | Helper unchanged | **Holds.** The SHA-256 of `git show <rev>:01-CORE-ENGINE/deploy/cp0708/jarvis-safety-maintenance` is `C44A39CE63E60AA58AB564CBC1E1A49A7D50154730909457E2B9EADF1F784552` at both `45430f1` and `f2a1896` (verified by this reviewer). The file is not in the diff. `jarvis-death-check` is also not in the diff (R-17). |
| 8 | Tests prove PASS criteria | **Mostly.** The W tests are real (not tautologies): A-T1 compares against an explicitly constructed legacy binding; A-T14 records the exact `pin_directory` kwargs; A-T8 proves delegation by patching the module-level name; A-T12 W asserts the fail-closed source and detail. The `_LATCH_REASON` reset in `emulate()` (worker:77) makes the latch assertions meaningful. The Linux-only skip conditions are correct (`linux_only`: platform; `linux_root_only`: platform + euid 0; the real A-T6 additionally skips as root). Weaker spots are in findings 2 and 6. **L/LR not run (finding 1).** |
| 9 | Weakening | **None found.** Every new path refuses on unknown input. No existing check was relaxed. |

## Findings

### 1. BLOCKING (evidence, no code change): Linux L/LR tests, A-T13 on Linux and "suite green" not run
- Where: `tests/test_safety_layout_v2.py`
  - L: `test_a_t5_real_walk_store_mode_emulated_owner`, `test_a_t6_require_reader_real_process`, `test_a_t12_protocol_2_killswitch_outside_daemon_uid_fails_closed`, `test_cq1_writer_store_pin_real_walk_emulated_owner`
  - LR: `test_a_t5_real_pin_directory_on_root_tree`, `test_cq1_reader_stat_succeeds_while_listing_and_reads_fail`, `test_cq1_writer_pin_succeeds_on_v2_store`, `test_cq1_scope_guard_passes_unweakened_on_v2_store`
- What is missing:
  - RESULT-A says these were "written, NOT RUN" (no Linux was available).
  - The full suite was not run on Windows either; only 15 affected files were run (907 -> 996 passed, no failures).
  - Contract 6 PASS requires "A-T1..A-T14 pass; suite green" (full `python -m pytest -q` on Windows and on clean Linux, after-failures ⊆ before-failures).
  - Three CQ-1 Council conditions (reader stat while listing and reads fail; writer pin succeeds; ScopeGuard unweakened) are proven only by these LR tests.
- Exact fix (before stacking WP-A):
  - On a clean Linux host (a VM linked clone or CI-root; never `jarvis-gateb2`), from `01-CORE-ENGINE/`, run `python3 -m pytest -q -p no:cacheprovider tests/test_safety_layout_v2.py tests/test_cp0708_interlock.py tests/test_cp0708_maintenance.py tests/test_h0.py tests/test_halt_parent.py`, once as an unprivileged user and once as root.
  - Then run the full `python -m pytest -q` at `45430f1` and at `f2a1896` on Windows and on that Linux host, recording the counts.
  - Attach the logs to RESULT-A.

### 2. SHOULD-FIX: LR refusal assertions accept any `BindingError`
- `tests/test_safety_layout_v2.py:284` (`test_a_t5_real_pin_directory_on_root_tree`, refused branch) and `:708-712` (protocol-1 pin of the v2 store in `test_cq1_writer_pin_succeeds_on_v2_store`).
- Risk: on a CI-root container, `SAME_AS_ROOT`/`SELF_BIND` mount checks, ACLs or `mount_id` can raise for unrelated reasons. A refusal row would then pass for the wrong reason. The accepted rows would catch most of this, but not every row runs in the same environment.
- Fix:
  - At `:284`: use `pytest.raises(binding.BindingError, match="expected root-owned sticky safety store")`.
  - At `:711`: write `except binding.BindingError as exc: assert "expected root-owned sticky safety store" in str(exc); return`.
  - The L variant at `:254` already matches the message.

### 3. NIT: `require_reader` has no explicit `reader_uid != uid` refusal
- `core/safety_binding.py:493-495`.
- Today the daemon identity is excluded twice: at parse time (`_manifest_binding`) and by the store-group check. A `SafetyBinding` built in code with `reader_uid == uid` and a process with that uid but a non-store gid would still pass. That process is not the daemon (the daemon must have gid == `store_gid`), so this is defence in depth only.
- Fix: extend the protocol guard with `or self.reader_uid == self.uid`, keeping the "reader role requires protocol 2" error, and add a row to `test_a_t6_require_reader_requires_protocol_2`. Mirror the change in `emulate_reader.reader_ok` (`tests/_cp0708_service_worker.py`).

### 4. NIT: `process_latch` reason normalisation is a small semantic addition to an "additive only" file
- `core/safety.py:112-123`.
- Every existing caller passes a non-empty str:
  - `__init__` passes an f-string.
  - `trip` passes `reason or "trip requested"`.
  - `status` passes `"; ".join(details)`, and `sources` non-empty implies `details` non-empty because `add()` always appends.
- So the substitution is unreachable from KillSwitch, and stricter for future callers (deviation 6, accepted by the lead). No fix is needed. Record it in the PR Decision section as a deliberate deviation from "no other line changes".

### 5. NIT: refusal text changed for a never-valid manifest shape
- `core/safety_binding.py:566-574` and `:68`.
- A manifest with `protocol_version: 2` and the 8 protocol-1 fields used to fail with "invalid manifest policy". It now fails in `read_record` with "unexpected record fields". It is still a `BindingError`, still refused, and was never an admissible protocol-1 manifest. No fix is needed. Mention it in RESULT-A under deviations for completeness.

### 6. NIT: the CQ-1 W spy is weak on the `os.open` side
- `tests/test_safety_layout_v2.py:590-621`.
- Under `emulate()`, `test_pin` never `os.open`s a directory, so `assert store not in opens` is nearly vacuous. The `pins` assertion carries the test, and it is sound because `store()` resolves the module-global `pin_directory` at call time.
- The test exercises only WP-A primitives. The real "reader never opens the store" proof is WP-C's C-T29 together with the LR `test_cq1_reader_stat_...`.
- Fix (optional): add a comment saying so, so that no one later cites this W test as the CQ-1 proof.

### 7. NIT: `require_reader` duplicates the capability parser and adds a test seam
- `core/safety_binding.py:500-509` and `_proc_self_status()`.
- The contract asked for the "same parser as `:446-455`". The parser is copied (so `require_daemon` stays byte-identical) and reads through a module function seam, while `require_daemon` keeps a literal path. Malformed hex raises `ValueError`, not `BindingError`, as in `require_daemon`; both are caught by every caller's `except Exception`, so the result is fail-closed.
- Fix: none required now. If a later WP touches `require_daemon`, factor out a shared `_require_no_caps(path, label)`.

### 8. NIT: A-T10 couples to another test function's signature
- `tests/test_safety_layout_v2.py:505-522`.
- It calls `test_cp0708_maintenance.test_maintenance_boundaries_keep_fresh_process_halted(tmp_path, monkeypatch, maintenance, operation)` directly. This is allowed by the contract (no edit of that file), and `seen == [2]` proves the protocol-2 substitution took effect. If that test's signature changes, A-T10 breaks loudly, not silently. Acceptable.

## Diff-scope confirmation
- The files changed are exactly the four WP-A files. `deploy/cp0708/*` is unchanged.
- The `core/safety.py` hunks contain only `process_latch`, `process_latch_reason` and the `_latch` body.
- In `tests/_cp0708_service_worker.py`, the protocol-1 manifest literal is unchanged (`1000, 1000`), and the defaults `protocol=1` and `reader_uid=None` keep every existing caller as before.

## Summary
- Path: `D:\jarvis-work\b6r1\REVIEW-A.md`
- Verdict: **PASS-WITH-FIXES**
- BLOCKING: **#1 only.** Run the L and LR tests and A-T13 on clean Linux, and the full suite on Windows and Linux, before WP-A is stacked. This is evidence, not a code change.
- SHOULD-FIX: #2 (match the refusal message in the LR tests).
- NIT: #3-#8.
