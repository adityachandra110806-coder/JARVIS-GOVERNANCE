### CQ-11 — Offline proof tools

**RULING — APPROVE.** The Windows host may fetch exactly the five hash-locked pure-Python wheels for A7 and optional A28 on Clone A.

**REASONS** — Decision 11 limits downloads by the disposable NTI clone. The host fetch and offline transfer fit that limit and satisfy CQ-10’s requirement to provision the proof dependencies. The `m1/host-pins` checkout at `45430f1` contains all five pins. PR #84 has its own Stage 4 dependency requirement. [Owner Decision 11](/C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/proto-2026-12-09/audit-2026-12-10/OWNER-DECISIONS-2026-12-10.md:20) · [Prior CQ-10 ruling](/D:/jarvis-work/council/COUNCIL-b6r1-contract-r1-RULING.md) · [Contract §7](/D:/jarvis-work/blockers/CONTRACT-B6-R1.md:1213) · [Hash lock](/D:/jarvis-work/m1/nproc/deploy/wsl/requirements-jarvis-kernel.txt:31)

**CONDITIONS — Exact text**

> The Windows host may fetch one compatible pure-Python wheel each for `pytest==9.2.0`, `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, and `pygments==2.21.0`, with dependencies and source distributions disabled. Verify every wheel against its SHA-256 pin in the reviewed `deploy/wsl/requirements-jarvis-kernel.txt` before `scp` to the named disposable Clone A. Reverify the copied bytes before use. Record the lock revision, filenames, SHA-256 digests, and verification results.
>
> Keep the wheel directory root-owned and non-writable by service accounts. Use the wheels only through command-scoped `PYTHONPATH` with Clone A’s `/srv/jarvis/venv/bin/python` for A7 and optional A28. Clone A performs zero package downloads. The wheels stay outside the venv, service environments, V9 Clone B, and WSL2. If any wheel is missing, incompatible, or fails verification, record A7 and A28 as **NOT RUN** and the SQLite sidecar and interruption checks as **UNVERIFIED**. CQ-10’s prohibition on weaker proof applies. The §7 review, HP authorization, and HALT requirements apply.

### CQ-12 — Oversize post-dispatch results

**RULING — AMEND.** Permit a bounded R1 audit summary and preserve the ledger’s fingerprint of the original result.

**REASONS** — F-093 requires the completion write after the tool has run. Refusal for size alone can leave the audit outcome `UNKNOWN` and the ledger `IN_FLIGHT`. The proposed `sha256` field would contain only 32 hexadecimal characters because `payload_hash()` truncates its digest. Passing the envelope to the existing `complete()` method would also store the fingerprint of the envelope, losing the ledger’s fingerprint of the original result. [Contract §3.4a](/D:/jarvis-work/blockers/CONTRACT-B6-R1.md:342) · [`payload_hash()`](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/core/idempotency.py:92) · [Ledger completion](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/core/idempotency.py:307)

**CONDITIONS — Exact text**

> In R1 only, after dispatch, measure the canonical wire encoding of the normalized original result. At or below 131072 bytes, use the ordinary result path. Above 131072 bytes, submit a distinct, typed overflow form for OUTCOME. The writer must record `{"oversize_result": true, "bytes": n, "sha256": digest}`, where `n` is the original canonical byte length and `digest` is the full 64-character lowercase SHA-256 of those same bytes. Make the overflow form distinguishable in storage and reports from ordinary tool output that happens to contain those keys. Preserve the original outcome classification and correlation.
>
> For oversize `LEDGER_COMPLETE`, use a distinct, validated completion form that carries `idempotency.payload_hash(normalized_original_result)`. Persist that 32-character fingerprint through the existing atomic completion update and lease checks. An ordinary result object cannot select the overflow form through its keys. Preserve legacy behavior, pre-dispatch refusals, writer-side validation, and §3.9 handling of uncertain writes.
>
> For an OUTCOME error above 16384 decoded characters, retain at most 16368 characters before adding `…[truncated]`. If the canonical request still exceeds 196608 bytes because of error encoding, shorten the error prefix further to fit and retain the suffix. Preserve the error classification.
>
> Update C-T34 to cover both result writes at 131072 and 131073 canonical bytes, the audit byte count and full digest, an ordinary result with envelope-shaped keys, the original ledger fingerprint, stale-lease behavior, and long Unicode errors that exceed the encoded frame budget. Verify the audit chain and the persisted completion through the normal R1 entry points.

### DISSENT/RISKS

The audit chain protects the stored summary. Verifying its digest against the original requires an independently retained copy, and the result digest and size are client assertions. Truncation discards error detail. Wheel hash checks establish a match to the reviewed pins. The actual artifacts and VM proof results remain unverified. No files were changed, no wheels were fetched, and no proof runs were performed.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).