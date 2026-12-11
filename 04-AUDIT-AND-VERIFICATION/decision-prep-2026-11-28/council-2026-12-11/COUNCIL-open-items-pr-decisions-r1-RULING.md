## 1. Decision 46 — `jarvis.timer`

**RULING — APPROVE.** Permanently deny unattended auto-recovery for any unit whose base name, taken before the first `.`, `@`, or `:`, is `jarvis` or begins with `jarvis-`. This includes `jarvis.timer`, `jarvis.<suffix>`, and templated JARVIS units, regardless of `JARVIS_AUTORECOVER_SERVICES`.

**REASONS.** The `jarvis` unit family includes timers and interlocks that can start or supervise JARVIS. The same deny rule should apply across that family.

**CONDITIONS.** Reserve these names for JARVIS and record the delimiter rule in the protected-file PR. Retain regression coverage for a timer, a templated unit, and an unrelated allowlisted unit.

## 2. D-G — Audit findings to register

**RULING — AMEND.** Advance **AUD-1211-005, -006, -007, -013, and -015** through Decision 7 with the scopes below. Carry **-027** into the existing F-093 row as High-severity integrity evidence, with a cross-reference from F-094 where relevant to the shared remedy.

| Audit item | REASONS and disposition |
|---|---|
| **005 — Repo isolation** | Candidate for the residual workspace-isolation gap. Phase 4 wired worktrees and the approved-repo registry, but workspace tools reached from a thread without task context still fall back to the global workspace. Verify that residual on the reviewed tip and require real-host AC3 evidence. |
| **006 — Child termination** | Candidate for remaining Linux/container lifecycle coverage. WP-05 added the watcher and tree-kill mechanisms. Verify HALT, timeout, and controller-death behavior on the deployment layout before crediting closure. |
| **007 — Execution sandbox** | Candidate for the unverified rootless OS boundary. The runner exists. Verify the deployed engine, mount restrictions, no network, resource limits, and refusal when the required sandbox is unavailable. |
| **013 — Approval** | Candidate for the remaining absence of a production tier-3 approver. Decisions 41 and 43 cover the narrow sandbox-only test class. Record that mitigation and preserve tier-3 refusal elsewhere. |
| **015 — Merge parity** | Candidate for the intermediate merge state. The combined tree has Windows pass evidence, while the audit reproduced a red intermediate state. Clear the candidate if the reviewed sequential Windows/Linux trial proves the actual merge order stays green. |
| **027 — Governance state** | Add the daemon’s direct write access and its autonomy/audit integrity implications to F-093. F-094 tracks the separate sweep workspace/preflight conflict. The shared remedy must prove both state isolation and sweep operation. |
| **001, 002, 004** | Track **001** as the approved Windows-client/WSL2-runtime architecture and **002** as WP-01 host readiness. Attach **004**’s preflight contradiction to F-093 and track executable bindings in the Decision 49 host checklist. |
| **003, 008, 011** | Record the branch fixes in the audit evidence. Keep real-host task intake, live provider metering and budget enforcement, and independent Morning Report verification in acceptance. Reconsider registration if verification reveals a still-open High defect. |

**CONDITIONS.** Claude drafts the residual entries with branch and evidence references. Aditya approves the candidate list before registration, and Javed performs the second-person check. Recheck each candidate against the reviewed tip before assigning a finding number.

## 3. Four candidate findings

**RULING — APPROVE** recording all four in the candidate record with the following severities and conditions.

| Candidate | Severity | REASONS | CONDITIONS |
|---|---|---|---|
| **a. F-108 two-step latch** | **Low** | Concurrent callers can spuriously latch the process closed. The recorded review found no production caller. | Keep deferred under Decision 42. Resolve the race or enforce single-threaded use before introducing a concurrent production caller. |
| **b. Linux containment reads `/usr`** | **Low** | The distro Python prefix broadens the readable tree in the best-effort audit hook. | Disclose the Linux read scope. Validate stdlib, locale, and zoneinfo behavior on Linux if the read roots are narrowed. |
| **c. Decision 44 unit vs. rootless engine** | **High, suspected** | Namespace, privilege, and home restrictions can prevent an engine launched under the daemon unit from running. The separate rootless service addresses the layout in design. | Validate that service and the daemon’s socket access under the actual unit on a disposable Linux VM and then WSL2. Block unattended activation while the engine is unavailable, advisory, or unverified. Link to AUD-1211-007. |
| **d. Linux `RLIMIT_NPROC`** | **Medium** | Same-UID task pressure reproduced containment failures. The revised ceiling addresses the observed availability defect. | Record the fix through `2be407b` and mark verification pending until the full Linux run passes on that revision or its reviewed successor. Preserve the conditions in `COUNCIL-nproc-linux-r1`. |

**CONDITIONS.** Candidate recording assigns no permanent finding number. The fixed `RLIMIT_NPROC` issue belongs in the fix and audit evidence once verified.

## 4. WP-00c — Register updates

| Row | RULING | REASONS and CONDITIONS |
|---|---|---|
| **F-109** | **AMEND** | Keep **OPEN** and add branch-fix evidence for rejection of blank, `:memory:`, and `file:` audit DB values. Require independent verification and the existing closure review. Preserve the separate F-107 and F-095 dispositions. |
| **F-144** | **AMEND** | Keep **OPEN** and add absolute state-path validation as branch-fix evidence. Verify explicit and derived paths, including rejection of relative and `file:` inputs. |
| **F-145** | **AMEND** | Keep **OPEN** and add the HALT path validation as branch-fix evidence. Verify that blank and relative settings cause preflight refusal. |
| **F-146** | **AMEND** | Keep **OPEN** and add the pinned-anchor checks as branch-fix evidence. Verify missing anchors and symlinked HALT files or anchors fail closed under Decision 13. |
| **F-098** | **AMEND** | Keep **OPEN** and record B6 as proposed mitigation. Verify missing, truncated, and replaced DBs and witness mismatch across restart on Linux using the reconciled enrollment and writer layout. |
| **F-099** | **AMEND** | Keep **OPEN** and record partial mitigation. `trip()` surfaces persistence failure and the API can report `durable: false`. Closure requires restart-refusal proof for the relevant sink failures, including loss of both sinks. |
| **F-002** | **APPROVE** | Update text only. The platform daemon wires the ObjectionLog on by default under Decision 6. Keep the kernel Runtime finding **OPEN** and reference the separate Track 2B branch and its review. |
| **F-057** | **AMEND** | Preserve the existing **FIXED** history. Add that the platform planner now reads `JARVIS_PLANNER_PROVIDER`, superseding the historical placeholder description for the platform. |
| **F-006** | **APPROVE** | Update evidence only. Record B6’s binding, absolute-path, and directory checks and reference the separate F-006 branch. Keep the overarching enforcement claim **OPEN** pending genuine host proof. |
| **AUD-1211-009, -010, -017, -019, -020, -022, -034** | **REJECT** registration | Record the WP-00c fixes in the audit evidence with the reviewed commits. Record **-034** as partial and retain its remaining documentation work there. |
| **Executable bindings** | **AMEND** | Record one host-readiness candidate under AUD-1211-004. Documentation exists. Provisioning and proof still need reviewed Codex-disabled behavior and full binding of real `/usr/bin/systemctl` under Decision 49. |
| **Two daemon units** | **REJECT** candidate | Decision 44 settled the unit of record. Record `deploy/systemd/jarvis-platform.service` as canonical and `jarvis.service` as legacy. Verify the runbook and deploy mirrors. |

## 5. D-H — First nightly target

**RULING — APPROVE.** Use a disposable copy of `jarvis-h0` first, then a small external fixture repo.

**REASONS.** The copy gives Aditya a familiar repository on which to judge the work and reports. The external fixture tests whether the workflow generalizes.

**CONDITIONS.** Use a separately allowlisted copy without production credentials or a writable link to the original. Verify the original’s refs and worktree are unchanged and retain the per-task evidence. Start counted nights after real-host AC1–AC7 pass. M1 exit requires seven consecutive nights with useful, accurate reports.

## 6. D-I — Timing of the S-1 remedy

**RULING — AMEND.** Build the `jarvis-state` account split and typed state writer now under Decisions 47–50. Make verified governance-state isolation and the F-094 sweep proof prerequisites for unattended M1 nights.

**REASONS.** The daemon’s access to protected state is part of the F-093 preflight conflict and creates an integrity risk under the daemon’s own identity. The task container limits task-code access. The account split addresses the daemon’s direct access.

**CONDITIONS.** Reconcile B6 enrollment with the writer and authenticated status contract before implementation. Preserve ScopeGuard, required writes through the typed interface, the full preflight default, literal sweep-role confinement, and HALT. Require independent Opus review, disposable-clone proof, then WSL2 proof. Decision 50 permits the one named disposable clone to run V9 under the release procedure. Aditya controls HALT release on the real host. F-093 and F-094 stay **OPEN** until reviewed, merged, and verified.

## 7. D-J — Investor wording

**RULING — AMEND.** Use this exact text until M1 exits.

> JARVIS is a governed safety kernel and platform. Night Shift is in development. A live demo is planned for the Linux host after host verification. Simulation results are labelled [SIMULATED].

**REASONS.** The available evidence covers implementation, tests, and simulation. Live deployment and nightly operation require separate host evidence.

**CONDITIONS.** Say a live demo has run only after a verified run on the Linux host. Credit Night Shift with M1 exit only after WP-11 acceptance.

## 8. PR Decision sections

**RULING — APPROVE** the draft records below subject to their stated conditions. **AMEND** the host lock record to require proof through the actual install and image-build entry points. **APPROVE** 8f as a template only.

**REASONS.** Each section records the scope, authority, evidence, and gates for that PR.

**CONDITIONS.** Use the sections verbatim, filling in the placeholders in 8f only when the corresponding evidence exists. The PRs stay draft under the applicable owner decisions.

### 8a. PR #84 update

```markdown
## Decision
Update draft PR #84 with `feat/p4-integrate`, `fix/p4-containment3`, `fix/p4-b6-test-fixture`, and `fix/p4-wsl-deploy`, including the reviewed Linux containment follow-up from `fix/p4-containment4-linux`.
Aditya authorized the update in Decisions 24, 33, 34, 39, 42 and 45 to restore integration parity and address WSL2 deployment gaps. The B6 fixture is test/simulation only. The Python audit hook is defense in depth.
Conditions: Before push, attach passing Opus review and green Windows and clean-Linux evidence for the exact #84 candidate. Record the sequential merge trial and preserve #83 before #84. Keep #84 draft and leave master untouched.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).
```

### 8b. M1 Night Shift

```markdown
## Decision
Open one stacked draft, “M1 Night Shift,” from `integrate/m1-night-shift` (`ec1c093`) after #84. Aditya authorized Decisions 39–46.
The stack adds task intake, repo isolation, an approved-repo registry and git hardening, sandbox routing and tests, halt watching, BudgetGuard, evidence and Morning Reports, host scripts, integration wiring, and the permanent JARVIS-unit recovery deny.
Allowlisted test commands may run unattended only via the no-network sandbox at APPROVE_TO_ACT. The same command outside it remains tier 3 and denied unattended. Keep `jarvis-platform.service` as the unit of record.
Evidence at `ec1c093`: Windows 4,615 passed, 0 failed, 84 skipped. Linux 4,485 passed, 4 failed, 187 skipped. The failures are addressed by the separate NPROC follow-up.
Conditions: Link that follow-up and attach full green Windows and Linux evidence for the reviewed combined tip and the Opus integration reviews. Require real-host acceptance before unattended use. Keep draft, stacked after #84. No merge or master change.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).
```

### 8c. Sandbox base-image pin

```markdown
## Decision
Approve `m1/pin-sandbox-base` (`4e2e808`) as a draft follow-up under Decisions 40 and 45. Pin `python:3.12-slim` by digest in `deploy/sandbox/Dockerfile` to make the base image reproducible.
Conditions: Independently verify the registry index and target Linux manifest, record the resolved digest, and prove a clean build on the supported Linux engine. Keep dependency hash locking in its linked follow-up. Keep draft.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).
```

### 8d. Linux NPROC fix

```markdown
## Decision
Approve the Linux containment fix on `m1/nproc-linux-fix` through `2be407b`, subject to `COUNCIL-nproc-linux-r1`. The old flat `RLIMIT_NPROC` value caused thread and fork failures under same-real-UID load.
Set a pre-fork real-UID task estimate plus the configured allowance, clamped by the inherited hard limit, with conservative fallback. Document it as a best-effort UID ceiling. WP-04 supplies the separate container task cap.
Conditions: Before draft push, attach independent review and a green full Linux run on the revised tip. Retain the unprivileged same-UID pressure regression through the normal spawn path and the one-snapshot smoke test. Keep draft.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).
```

### 8e. Host and sandbox requirement locks

```markdown
## Decision
Approve a draft follow-up under Decisions 39 and 45 to hash-lock `deploy/wsl/requirements-jarvis-kernel.txt` (`anthropic==2.19.0`, `pytest==9.2.0`, and transitive dependencies) and the separate sandbox pytest toolchain (`pytest==8.3.4` and transitive dependencies).
This pins the artifacts that provision the host venv and build the sandbox image.
Conditions: Record artifact provenance and supported targets. Prove a clean hash-enforced install through the WSL provisioner and a clean sandbox build through the pinned Dockerfile. Verify an incorrect hash causes refusal. Keep draft pending Opus review and target evidence.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).
```

### 8f. B6 enrollment, F-093/F-094, and Codex-disabled mode — template

```markdown
## Decision
Scope for this draft: [protected files and exact change]. Authority: Aditya, Decisions [applicable subset of 47–50]. Reason: [specific blocker and evidence].
Apply the reviewed B6 enrollment and `jarvis-state` writer contract where in scope. Preserve HALT and ScopeGuard. P1 permits a read-only workspace for the literal sweep role only, with the full profile as default and unknown roles refused.
Where Codex-disabled mode is in scope, every Codex dispatch path refuses, caller binary overrides fail, and real `/usr/bin/systemctl` retains full binding checks.
Evidence and conditions: [independent Opus review, disposable-clone and WSL2 proofs, controls and remaining gaps]. Lift Stage 5b only after enrollment review. V9 may use only the Decision 50 named disposable clone under the release procedure. Aditya controls real-host HALT release.
Keep draft. F-093/F-094 stay OPEN until reviewed, merged, and verified.
Ruled by: Council (delegated by Aditya, 2026-12-11). Second-person check: pending (Javed).
```

## DISSENT / RISKS

- Javed’s second-person check is pending. Decisions about residual audit scope are subject to the exact-tip review and sequential merge trial.
- The `2be407b` Linux runner log showed the test driver launched. I found no final suite summary for that revision. Same-UID contention can still change the headroom after the snapshot.
- The rootless engine, B6 enrollment and writer layout, WSL provisioning lock, and sandbox build still need the specified deployment evidence. I reviewed the local records and code without running those proofs. The host and sandbox lock changes were visible as working-tree changes.

Ruled by: Council (delegated by Aditya, 2026-12-11, G-3). Second-person check: pending (Javed).