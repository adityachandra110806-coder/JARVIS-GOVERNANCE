Verified against `b6r1/c-client` at `f94f0ac`. The contract at the supplied path identifies itself as **revision 2.1** in both its header and footer. The rulings below use that text. Verification was by source inspection. No files were changed and no tests were run. [Contract](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:3)

## Q1 — TRIP text validation

**RULING** — AMEND.

**REASONS** — `validate_args` rejects over-cap text, lone surrogates in either field and NUL in `by` before `_v_trip` runs. That path reaches neither the writer latch nor either durable sink. `KillSwitch.trip` itself latches first and attempts both sinks. The contract also gives conflicting TRIP lengths in its verb row and general cap list. The amendment makes 500 and 100 the normalized field limits and preserves strict request admission. [Protocol validation](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/state_protocol.py:282) · [Writer dispatch](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/state_writer.py:576) · [KillSwitch.trip](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/safety.py:440) · [Contract](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:347)

**CONDITIONS (exact text)**

Replace the opening paragraph of §3.4a with:

> The client measures every request before sending (`len(canonical(request))` and per-field limits). The writer independently enforces the 196608-byte request cap and refuses overflow with `ERR_TOO_LARGE` and no effect. The writer also independently enforces per-field validation. For every verb except `TRIP`, field overflow is refused with `ERR_TOO_LARGE` and invalid field content with `ERR_MALFORMED`.
>
> For `TRIP` only, after the local latch in §3.7, the client normalizes `reason` and `by` before encoding. The writer independently applies the same normalization to both strings after validating the original frame, peer, socket, request ID, replay status, exact ordered keys and string types. Convert valid surrogate pairs to their Unicode scalar and replace each unpaired surrogate with U+FFFD. Replace NUL in `by` with U+FFFD. Preserve NUL in `reason`. After replacement, if a field exceeds its limit, retain the first `limit - len("…[truncated]")` Unicode characters and append `…[truncated]`. The limits are 500 characters for `reason` and 100 for `by`, including the suffix and before the writer adds `jarvis-peer:`. Apply normalization only to the two field values and never use it to repair the wire frame. Once admitted, the writer calls `KillSwitch.trip` even when either field required replacement or truncation. Use §3.7 for persistence confirmation and failure reporting.

Replace the §3.4 `TRIP` row with:

| Verb | Socket | Args (exact) | Effect (owner side) | Reply `result` |
|---|---|---|---|---|
| `TRIP` | control | `{"reason":str,"by":str}` in this order. Normalize under §3.4a to at most 500 and 100 characters respectively. | `KillSwitch(_defer_status=True).trip(normalized_reason, by="jarvis-peer:"+normalized_by)` in the writer | `{"code","correlation_id","installation_id","witness":{outcome,stage,epoch,error},"database":{...}}`. `TripPersistenceError` → `ok:true` with its result. The client confirms under §3.7. |

Add to §3.3 and the §3.4 field caps, respectively:

> The two string values in an otherwise valid, canonical `TRIP` request may contain escaped lone surrogates and `by` may contain an escaped NUL. The writer normalizes those values under §3.4a.

> For `TRIP`, §3.4a defines the effective `reason` and `by` limits and how they are applied.

Add to WP-B B-T11 and WP-C C-T10, respectively:

> Exercise `StateWriter.handle` on the control path with canonical, in-cap frames that bypass client normalization. Cover overlength `reason` and `by`, escaped lone surrogates in both fields and NUL in `by`. With healthy sinks, require `TRIPPED`, verify the persisted DB and witness at the same epoch, and assert the exact normalized writer latch reason and prefixed DB `updated_by`. Cover exact-limit strings and verify that wrong types, malformed or over-cap frames, wrong socket, unauthenticated peers and replay still refuse without a trip.

> Through `SafetyReader.trip`, verify that the local latch is set before send and that overlength and malformed text is normalized to the exact expected outbound values. Exercise the existing confirmation and degraded or uncertain persistence paths.

**DISSENT/RISKS** — Truncation discards diagnostic detail, and replacement loses the original malformed characters. An oversized raw frame still cannot reach the trip handler. The `reason` is writer latch text. Both durable sinks record the halt, and the DB records the normalized `updated_by`. [Persistence path](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/safety.py:440)

## Q2 — Sweep-role census

**RULING** — APPROVE option (a), with an exception scoped to the protocol declaration.

**REASONS** — The test flags the literal at `state_protocol.py:68`. `_role` uses it to validate `SWEEP_PASS` arguments, while the separate call census pins the only explicit preflight role to `run_one_sweep`. Importing the bootstrap constant into the protocol would introduce a dependency from the writer’s protocol layer into runtime bootstrap. Writer admission independently checks the peer under §3.2(3) and CQ-3 before sweep work starts. [Protocol constant](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/state_protocol.py:68) · [P1-T11](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/tests/test_preflight_roles.py:385) · [Sweep entry point](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/reconciliation_sweep.py:143) · [Writer admission](D:/jarvis-work/b6r1/c/01-CORE-ENGINE/core/state_writer.py:788)

**CONDITIONS (exact text)**

Replace the WP-P1 T11 row and the PASS clause about the role literal with:

> P1-T11 shall keep both AST checks. The sole production call supplying any argument to `.preflight` in the census shall be `rt.preflight(role="reconciliation_sweep")` in `core/reconciliation_sweep.py::run_one_sweep`. The literal census may admit one additional occurrence, the exact module-level declaration `SWEEP_ROLE = "reconciliation_sweep"` in `core/state_protocol.py`. Scope the exception to that assignment and continue to fail on parse errors. Keep `PREFLIGHT_ROLE*` names confined to `core/bootstrap.py`. In production, permit `SWEEP_ROLE` only in the protocol declaration, its `SWEEP_PASS` schema validator and, when WP-C is added, as the fixed wire value in `StateClient.sweep_pass`. Review those uses and reject any use for preflight role selection.

Add to WP-C’s sweep entry-point requirement:

> `StateClient.sweep_pass` supplies the fixed wire role and exposes no role parameter. Its sole production caller is `core/reconciliation_sweep.py::run_one_sweep`, after its literal-role preflight returns GO. No environment, CLI, payload or retained runtime setting may select the preflight role. Preserve every §3.2(3) and §3.8 admission and publication check, including the same-UID wrong-cgroup refusal test. Land the census change under review and require P1-T1 through P1-T11 and the applicable SWEEP_PASS tests to pass.

**DISSENT/RISKS** — T11 is a static regression check with limited visibility into dynamic Python calls. Runtime admission depends on CQ-3 peer binding and the target-host proofs. The literal role, `preflight_go` and report hash can all be supplied in a request. Peer admission must therefore remain the enforcement point. [Contract §3.2](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:288) · [Contract §3.8](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:471)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).