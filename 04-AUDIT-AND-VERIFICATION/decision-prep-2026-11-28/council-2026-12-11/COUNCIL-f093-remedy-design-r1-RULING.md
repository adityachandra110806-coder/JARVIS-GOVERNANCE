### O-1 — B6 protocol and reader

**RULING:** AMEND. Use K-2’s authenticated `SAFETY_STATUS` design. Reject K-1’s world-readable DB, witness and sidecars. K-2 with the exact protocol-1 layout also needs a correction before build.

**REASONS:** Protocol 1 pins the store to `01770`. A `jarvis` process outside `store_gid` cannot traverse it to stat the protected files. ScopeGuard reports those files as unverifiable, so proxying safety status alone leaves F-093 blocked. Adding `jarvis` to the writer group would restore write access.

**CONDITIONS:** Reconcile a versioned B6 layout that lets `jarvis` stat every registered safety path while keeping the DB, witness and sidecars private to the privileged principals. A candidate is a traverse-only `01771` store with the existing `0660` DB and sidecar modes and `0640` witness mode. The current protocol-1 parser and enrollment helper would need a coordinated policy change for that layout. Keep the writer as the manifest’s sole B6 daemon identity. The reader must check protected HALT locally, validate the fixed binding and overrides, and authenticate a fresh writer response covering the existing DB, witness, epoch, binding and enforcement checks. Unavailable, stale, mismatched or unverifiable state must halt.

### O-2a — Default safety path

**RULING:** APPROVE as a relocation in R1 mode.

**REASONS:** Bootstrap always registers the data-derived default, separately from the manifest-bound DB and any explicit override. Relocating the default and all its companion paths preserves that coverage while taking the unused default out of writable `data`.

**CONDITIONS:** Register the relocated default, witness and all sidecars, plus the manifest-bound paths, anchor flags and explicit overrides. Refuse R1 enrollment or cutover if any legacy default artifact exists, including a symlink or sidecar. Existing state requires a separately authorized migration. Preserve legacy-mode registration.

### O-2b — P1 implementation hold

**RULING:** REJECT release of the hold under Decision 47 alone.

**REASONS:** Decision 47 authorizes branch implementation of the remedies and expressly reverses the Stage 5b STOP and the R1 implementation deferral. It does not expressly lift P1’s separate sequencing condition. Decision 26 credits F-092 Gate B. The reviewed records do not establish completion of the F-090 review, Council disposition and commit sequence or the remaining F-092 review and disposition required by the P1 hold.

**CONDITIONS:** Hold B1a pending evidence that those conditions are satisfied or an explicit owner decision releasing that sequence. Refresh the P1 caller census and safety-check mapping against the build commit. Keep the literal sweep role as the only caller that may proceed with a read-only workspace. Preserve the full-profile default, unknown-role refusal, every other gate and Stage 9b confinement.

### O-3 — V9 and HALT

**RULING:** REJECT under Decision 47.

**REASONS:** The prohibition on removing HALT applies to the disposable clone too. Moving HALT aside for enrollment VM step 7 has the same effect.

**CONDITIONS:** Keep HALT asserted on both systems. Record V9 as **NOT RUN** and real preflight GO and sweep heartbeat as **UNVERIFIED**. Use fixture-only tests for missing HALT and heartbeat behavior. Any later V9 requires an explicit owner exception for one named disposable clone and the applicable release procedure, including any active restart interlock. V9 remains excluded from `jarvis-kernel`. Preserve Javed’s Decision 22 assignment for the #83 P1–P4 proofs unless the owner expressly reassigns it.

### O-4 — Executable configuration

**RULING:** AMEND. Bind the real `systemctl` and retain the preflight blocker for the missing Codex binding.

**REASONS:** `Runtime.preflight()` verifies both bindings unconditionally. Decision 42 freezes Codex and F-108 on the product path. It supplies no disabled-binding configuration. A stand-in would only demonstrate binding to the stand-in.

**CONDITIONS:** Set `JARVIS_SYSTEMCTL_BIN` to the verified canonical path of the real host binary, expected to be `/usr/bin/systemctl`. With no genuine approved Codex binary available, record `INVALID_EXECUTABLE_CONFIG` as a separate blocker and withhold GO-READY. Any disabled mode needs separate protected-code approval and proof that every disabled dispatch path refuses, every enabled executable retains the full binding checks, and caller-supplied binary overrides still fail under F-105. A genuine Codex binding requires owner authorization and leaves the Decision 42 product freeze in force.

### O-5 — AppArmor on WSL2

**RULING:** AMEND. Accept verified absence for HALT-asserted DAC evidence. Require verified enforcement before arming under this design.

**REASONS:** File ownership can establish F-093’s write and replacement boundary against `jarvis` inside WSL2. The writer’s exec confinement and denial tripwire are separate controls. The Ubuntu VM evidence does not establish either control on the Microsoft kernel.

**CONDITIONS:** Probe the actual WSL2 kernel and verify the running writer’s label from outside the unit. Record **ABSENT** or **UNVERIFIED** as the evidence warrants. Exercise stop verification independently of AppArmor, using the captured cgroup and UID scan. For an enforced profile, also verify the label scan, S-A signal reception and audit-deny tripwire. Arming without AppArmor requires a separately reviewed and owner-approved configuration. Limit WSL2 DAC claims to `jarvis` inside the distro.

### O-6 — `/srv/jarvis/safety` write paths

**RULING:** APPROVE the narrowing for the reconciled R1 deployment.

**REASONS:** Decision 24’s write grant served the old daemon-owned B6 write path. Under R1, the `jarvis-state` service performs those writes. Removing the grant from the daemon and Night Shift follows that ownership transfer.

**CONDITIONS:** Make the ownership transfer, authenticated client routing and unit changes together. Record the R1-specific amendment to Decision 24 in the draft PR and synced runbook. Verify direct writes are denied from both units, trips still confirm both durable sinks through the writer, and enrollment and maintenance use the correct identity. Preserve the #83-before-#84 merge order and the sweep’s existing `/srv/jarvis/data` write set.

### O-7 — Register candidates

**RULING:** APPROVE drafting now. Add the VM results after proof.

**REASONS:** A candidate can record the existing evidence, proposed remedy and outstanding checks. Decision 7 requires Aditya’s approval before registration and limits new audit entries to still-open HIGHs. F-094 is Medium and already has a row.

**CONDITIONS:** Draft an evidence update for F-093 and a companion note for the existing F-094 row. Distinguish the previous NTI prototype runs from remedy evidence. Record omitted steps and platform limitations. Both findings stay **OPEN** until reviewed, merged and verified.

### O-8 — Overall build disposition

**RULING:** AMEND. Proceed with the Decision 47 branch-only build after reconciling the shared B6 contract. The proposed P1-first sequence remains held under O-2b. Independent Opus design review may begin in parallel.

**REASONS:** The account split and typed writer address F-093’s actual ownership conflict. The two drafts currently specify incompatible enrollment modes and identities. The writer draft also authorizes `SWEEP_PASS` by shared UID, although the client’s preflight is meant to gate heartbeat publication.

**CONDITIONS:** Produce one reviewed contract covering manifest and layout versions, UID/GID and path ownership, enrollment and runtime verification, the writer’s safety-read protocol, maintenance and restart interlock behavior, and proof criteria while HALT is asserted. Preserve the B0–B3 refusals, crash and resume rules, and operator-attested custody and acknowledgement claims. Prove client authentication identifies the responding writer under actual socket activation. Bind `SWEEP_PASS` to an authorized sweep invocation that passed preflight. A same-UID peer calling the socket directly must be unable to publish a heartbeat, and a HALT arriving during a pass needs defined refusal and heartbeat-credit behavior.

Re-pin both designs and review the exact integrated diff. Use branch-only draft PRs carrying Decision 47, with independent Opus review and proof on a disposable linked clone before HALT-asserted WSL2 validation. Apply Decision 11’s download limit. Keep Stage 5b’s deployment STOP until the reviewed enrollment command and owner lift are recorded. Decision 47 grants no merge or activation authority.

### DISSENT / RISKS

- K-2 makes the writer a common dependency for DB and witness evidence. Writer loss must halt, and writer compromise can misreport both sources. The independent local HALT check is essential.
- A long-running writer that observes HALT can latch it for the life of the process. The runbook must account for a fresh process after any separately authorized release while preserving the latch behavior. Likewise, `RESTART_BLOCK=PRESENT` verifies a flag. Service enforcement requires its own evidence.
- The worktree is at `2be407b`, while the designs cite `5eeaab0`. The named gate files checked were unchanged between those commits. This review was read-only. No files were changed and no tests, VM proofs or host probes were run.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).