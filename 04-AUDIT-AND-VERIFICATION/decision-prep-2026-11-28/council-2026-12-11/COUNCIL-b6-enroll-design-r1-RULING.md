### Q1

**RULING — APPROVE.**  
**REASONS** — Re-entering the canonical INTENT hash binds the operator’s acknowledgement to those exact bytes. The off-host custodian’s confirmation is separate evidence.  
**CONDITIONS** — For the disposable P1 proof, archive the exact manifest and INTENT off-host and record custodian confirmation before `commit`. Label the acknowledgement as operator-attested. A signed receipt can wait for a separate decision on real-host use. [CP-07/08 ceremony gates](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/deploy/cp0708/README.md:90)

### Q2

**RULING — APPROVE off-host only.**  
**REASONS** — The off-host archive preserves evidence independently of the enrolled host. A second on-host copy would add protected state to the ceremony.  
**CONDITIONS** — Capture prepare and commit output on the off-host controller. Keep the existing `INSTALLED` tombstone and required safety records. The CLI and runbook must avoid creating an on-host evidence log.

### Q3

**RULING — REJECT VM proof step 7.**  
**REASONS** — Moving HALT aside makes the protected flag absent. Decision 47 gives no disposable-clone exception.  
**CONDITIONS** — Use T4 with a hermetic fixture initialized without HALT. Keep the real flag asserted throughout the VM proof. Replace step 12’s attempted HALT deletion with a non-mutating permission check under the daemon identity. Align T10 with T15 by proving enrollment through the DB and witness read-backs and fresh status showing HALT as the sole source. [VM proof](/D:/jarvis-work/blockers/DESIGN-B6-ENROLLMENT.md:435)

### Q4

**RULING — AMEND.**  
**REASONS** — Decision 47 authorizes the new command’s disposable-clone proof. Decision 22 assigns the broader #83 P1–P4 systemd proofs to Javed.  
**CONDITIONS** — An Opus agent may run the amended enrollment proof on a disposable linked clone of `jarvis-cleanbase` after independent review of the exact candidate and recorded HP authorization. Javed runs the #83 checklist and retains the second-person check. [Decision 22](/C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/proto-2026-12-09/audit-2026-12-10/OWNER-DECISIONS-2026-12-10.md:60)

### Q5

**RULING — APPROVE.**  
**REASONS** — The disposable VM establishes the candidate’s behavior there. `jarvis-kernel` is a real host under Decision 34 and needs its own evidence.  
**CONDITIONS** — Keep the Stage 5b STOP and VM-only guard. After the clone passes, run the authorized read-only WSL2 checks. Any write-bearing `jarvis-kernel` proof requires explicit host-specific authorization and human execution with HALT asserted. General real-host use requires a passing target-host proof, independent review, and a recorded owner lift. [Decisions 34 and 47](/C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/proto-2026-12-09/audit-2026-12-10/OWNER-DECISIONS-2026-12-10.md:104)

### Q6

**RULING — AMEND to defer §7.3.**  
**REASONS** — The root-executed helpers warrant protection. Adding them changes two protected enforcement records and is outside the enrollment candidate’s four-file scope.  
**CONDITIONS** — Bring the `FORBIDDEN_RELATIVE` and `SOURCE_ARTIFACTS` additions back together in a separately authorized change. For this proof, verify the exact candidate bytes and root-controlled execution paths. [Design §7.3](/D:/jarvis-work/blockers/DESIGN-B6-ENROLLMENT.md:607)

### Q7

**RULING — AMEND.**  
**REASONS** — Decision 47 authorizes a branch build. The draft leaves SQLite verification and interruption guarantees unresolved, and its unchanged Step 1 rejects state that `commit` is meant to resume.  
**CONDITIONS** — Apply Q1–Q6 and revise the design before building.

- Require the SQLite descriptor, sidecar and policy checks at the appropriate write boundaries. Remove the fallback that substitutes post-close read-back for failed live verification. Prove the `verify` and refusal paths preserve state under the deployed SQLite build. [Runtime SQLite checks](/D:/jarvis-work/m1/nproc/01-CORE-ENGINE/core/safety.py:243)
- Make S0–S5 exact and require matching `INSTALLED` bytes in S1–S5. Reserve exit 3 for recognized resumable states and exit 4 for unknown or unsafe states. Reconcile the retained freshness check, WAL interruption cases and temporary-file handling with that contract. [Design state table](/D:/jarvis-work/blockers/DESIGN-B6-ENROLLMENT.md:312)
- Require HP confirmation of continuous custody and quiescence of every writer and activation route. Complete executable-path checks before privileged helper loading. Carry Decision 47 in the draft PR and require independent Opus review of both the amended design and the exact build. Scope ends at the draft PR and the authorized proofs. [Decision 47](/C:/Users/DELL/Downloads/jarvis-audit-2026-09-25/followups/proto-2026-12-09/audit-2026-12-10/OWNER-DECISIONS-2026-12-10.md:155)

### DISSENT / RISKS

The writer inventory is a point-in-time observation. Custody depends on the human record. Coordinated DB and witness rollback remains a known residual. `RESTART_BLOCK` service enforcement is unverified, and F-093/F-094 remain open. This ruling is based on read-only inspection. No files were changed, and no tests or host proofs were run.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).