## RULING

**DENY the AI-only confirmation for diagnostic enrollment.** The owner’s permission to copy and verify `prepare.out` authorizes that work. Commit still requires the human custodian’s dated confirmation of the archived bytes. No supported diagnostic enrollment mode or alternative authorized path was found for the live census and A17–A27 rehearsal.

**APPROVE `-CustodianWaitMinutes 600` for formal Clone A and Clone B.** It sets a ten-hour pre-commit wait, subject to the applicable HP authorization.

## REASONS

- `jarvis-safety-enroll commit` requires 64 lowercase hexadecimal characters for `--custodian-confirmation-sha256` and records the supplied value in its evidence. It does not read the confirmation file or authenticate who attested. Contract §4.6 and CQ-10 require the digest of an actual off-host custodian confirmation recorded before commit. The proposed file expressly disclaims that attestation. [Enrollment checks](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1320), [Commit evidence](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1499), [Contract §4.6](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:741), [CQ-10](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:1382)
- The enrollment CLI exposes only `prepare`, `commit`, and `verify`. The writer’s exit-78 startup checks cover the listeners, protocol-2 binding, daemon identity, and store layout. Those checks alone do not establish completed enrollment. The prior ruling requires the real writer and authorized enrollment state for the census and rehearsal. [Enrollment CLI](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll:1679), [Writer startup checks](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/core/state_writer.py:1222), [AppArmor ruling](D:/jarvis-work/council/COUNCIL-b6r1-a14-apparmor-r1-RULING.md:17)
- Both formal drivers use `CustodianWaitMinutes` to set the polling deadline. A timeout stops the run before commit and invokes teardown. Clone B’s wait occurs at V9-0, before the Decision 50 HALT release at V9-3. [Clone A wait](D:/jarvis-work/b6r1/vmproof/Invoke-B6R1-CloneA.ps1:85), [Clone B wait](D:/jarvis-work/b6r1/vmproof/Invoke-B6R1-CloneB-V9.ps1:85), [Contract §7.3](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:1475)

## CONDITIONS

> For `jarvis-b6r1-diag-261212`, capture `prepare` output on the off-host controller. Claude may copy `prepare.out` to the owner’s USB drive and verify the copy’s SHA-256. Before commit, the human owner-custodian must verify the archived bytes against that run’s `prepare.out` and record the `prepare.out` SHA-256, archive location, custodian identity or role, and UTC date and time. Supply the SHA-256 of that dated confirmation record to `commit`. If confirmation is unavailable, stop before commit and record the dependent census and rehearsal as `NOT RUN`.
>
> Keep HALT asserted from Stage 2 through diagnostic teardown. Use complain mode for the census and enforce mode for the A17–A27 rehearsal as previously ruled. Label every diagnostic result `DIAGNOSTIC - not proof evidence`. Start formal Clone A at A0 on a fresh linked clone with fresh enrollment and its own owner-custodian confirmation. Require a separate confirmation for Clone B’s own `prepare.out`.
>
> Formal Clone A and Clone B may use `-CustodianWaitMinutes 600` within the applicable HP authorization. Keep HALT asserted throughout the wait. If the wait expires or the authorization ceases to apply, stop before commit, preserve the evidence off-host, and follow the applicable teardown procedure. Clone B’s HALT release remains confined to V9-3 under Decision 50.

## DISSENT/RISKS

The drivers look for the expected `prepare.out` hash text in the confirmation file, then hash the file. A `RECORDED` result establishes that the driver accepted and hashed a file. The custody record must establish who confirmed the archived bytes and when. This ruling is based on read-only inspection. [Diagnostic driver](D:/jarvis-work/b6r1/vmproof/Invoke-B6R1-Diag.ps1:85), [Clone A driver](D:/jarvis-work/b6r1/vmproof/Invoke-B6R1-CloneA.ps1:96), [Clone B driver](D:/jarvis-work/b6r1/vmproof/Invoke-B6R1-CloneB-V9.ps1:93)

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed). No files changed.