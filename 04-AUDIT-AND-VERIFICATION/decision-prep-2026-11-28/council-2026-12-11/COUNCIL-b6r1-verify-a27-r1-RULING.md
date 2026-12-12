## N-1 — A27

**RULING** — AMEND §7.2 A27. Expect exit 1 from the `enroll commit` re-run. Keep C8 before state detection.

**REASONS** — §4.4 puts C8 in the common checks before any write. `cmd_commit` runs those checks before `_detect`. The active writer socket is itself a B0 finding, and a live writer process produces additional findings. `enroll verify` skips the initial C8 check, so it reaches state detection and returns exit 4 for the TRIPPED witness. [Contract §4.4](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:616) · [C8 refusal](D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:751) · [State detection](D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1182)

**CONDITIONS (exact text)** — Replace the A27 expected-result cell with:

> `code TRIPPED`, confirmed by `SAFETY_STATUS`. Sources include `database`, `witness`, `halt_file`, and `process_latch`. DB `updated_by = "jarvis-peer:proof"`. The writer journal records `TRIP` from uid `jarvis`. `enroll verify` exits 4. With the writer socket still active, the identical `enroll commit` re-run exits 1 with the prefix `REFUSED: B0 writer/activation-route inventory:` and identifies the active `jarvis-state-writer.socket`. Record the writer PID finding when the writer process is present. Nothing is written by the re-run, per §4.3.

**DISSENT/RISKS** — No dissent recorded. The `commit` result proves the C8 refusal. The `verify` result is the A27 proof that enrollment verification rejects the durable trip.

## N-2 — `verify` and Stage 12 restore

**RULING** — AMEND the contract under option (a). Run `verify` before Stage 5c and during Stage 12 only after re-establishing the same HALT-asserted, B0-clean conditions. Stage 6 follows in a separately authorized writer-only validation window.

**REASONS** — S5 verification runs both step 13 probes and the final B0 inventory. An active socket fails B0 even when it was started without enabling it. An enabled socket fails B0 even when stopped. Missing or unverifiable HALT is an exit-1 refusal at C4. At S5, a failed sole-source assertion or final B0 finding exits 4. Stage 6 requires the writer to answer `SAFETY_STATUS`, so it cannot run in the offline restore window. [Verification checks](D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1409) · [Unit inventory](D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:575) · [Contract Stage 6](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:1799)

**CONDITIONS (exact text)** — Replace the body of §4.8 with:

> `verify` is a read-only enrollment check. Run it with verified HALT asserted and every C8 (B0) process, unit and activation-route condition satisfied. Run it before Stage 5c at initial enrollment. After activation, run it only in an authorized offline maintenance window that re-establishes those conditions.
>
> Run C1–C4, C6, C7, the host-key and manifest checks, and state detection. A missing or unverifiable HALT is a C4 refusal (exit 1). A missing manifest or S0–S4 is `NOT ENROLLED` (exit 1). An unrecognized or unsafe state exits 4. At S5, run both step 13 probes and all read-only parts of step 14, including the full C8 inventory. HALT must be the sole halt source. A step 13 or 14 failure exits 4. Success prints `VERIFIED` and exits 0. Nothing is written, per §4.3.

Insert after §8.3 Stage 5b Step 4’s expected result and mirror in the enrollment README:

> Run `verify` before Stage 5c, with verified HALT asserted and all C8 (B0) conditions satisfied. After writer activation, use this check only in the authorized offline Stage 12 restore procedure.

Replace §8.8 Stage 12 instruction (4) with:

> (4) Restore requires the applicable HP authorization. Keep verified HALT asserted and the maintenance inhibit in force. Before copying back, record the existing unit activation settings, apply the stop order and stopped-writer checks in (1)–(2), and satisfy every C8 (B0) condition. Stop all C8-listed units. Where their unit-file state would fail C8, disable or mask them to an accepted state. Stop the writer socket before the writer service and keep socket activation inhibited. Resolve all remaining C8 findings before proceeding.
>
> Restore files with their exact owner and mode (`jarvis-state:jarvis-state 0600` for state files, and the B6 store as specified in Stage 5b Step 5). Compare hashes with the off-host list. With HALT and full B0 quiescence still in force, run Stage 5b Step 4 and stream its evidence off-host. Require exit 0 and `VERIFIED`, then require Stage 5b Step 5 to pass. On any failure, STOP, retain HALT and the inhibit, preserve evidence, and obtain an HP recovery decision.
>
> Run Stage 6 only after the offline checks pass and the operator explicitly authorizes a separate writer-only validation window. Keep HALT, `RESTART_BLOCK`, and the inhibit for all other units in force. Lift only the writer-specific inhibition needed to start `jarvis-state-writer.socket` without enabling it. Run Stage 6 as `jarvis` and require its HALT-asserted PASS result. At the end of the window, stop the socket before the service, verify the writer has stopped, and reapply the writer-specific inhibit. Any later restoration of recorded activation settings or release of the maintenance inhibit requires separate authorization.

**DISSENT/RISKS** — No dissent recorded. A stopped unit with `UnitFileState=enabled` or `masked-runtime` still fails the current inventory. A restore whose safety store or flags cannot satisfy S5 requires an HP recovery decision. [Unit-file state checks](D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:593) · [S5 detection](D:/jarvis-work/b6r1/d/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1130)

**Ruled by:** Council (delegated by Aditya, G-3). **Second-person check:** pending (Javed).

Static verification against contract r2.3 and commit `15cabe0`. The working copy had two pre-existing revision-label edits in the enrollment script. The Council changed no files and ran no host proof.