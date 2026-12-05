# B1 and C1 fixture kit

**Run only after independent re-review of this revision and written approval of its manifest SHA-256.** Scope is B1 and C1 on one disposable clone. Keep real JARVIS HALT asserted, the daemon and sweep timer disabled and inactive, the sweep service static and inactive, and real service recovery disabled. B4, real Stage 15, A1, A2, B2, F-093/F-094 implementation, production installation and the owner's Codex hold remain governed by the Council ruling. The original VM and authorized snapshot are preserved.

Guest prerequisites are Ubuntu 24.04, Bash, Python 3.12 with SQLite serialization, sqlite3, systemd 255, journald, cgroup v2, the kernel SO_PEERPIDFD and systemd GetUnitByPIDFD interfaces, and preinstalled AppArmor with `apparmor_parser` and `aa-exec` for B1. The Director needs Windows PowerShell 5.1, Python 3.10 or later (witness, hold JSON and archive verification), the in-box OpenSSH `ssh.exe`/`ssh-keygen.exe` under `%WINDIR%\System32` and the in-box `tar.exe` for the controlled tests, and one pinned VirtualBox 7.x build (`$JfxVBoxBuild`, the exact `VBoxManage --version` output whose machine-readable format was reviewed). Use an existing clone admin account with console access and passwordless `sudo -n`. No package installation is part of the trial.

**Root trust boundary.** The kit has no shell wrappers. Every root action goes through `jfx-bootstrap.py`, which the host re-hashes against the approved manifest and sends on standard input to `sudo -n /usr/bin/python3 -I -B -` over the DMI-guarded SSH connection. The bootstrap checks the clone DMI UUID, reads each file of the SSH user's staging directory once into memory, checks it against the approved manifest, writes it into a fresh root-owned `0700` directory under `/run`, re-reads and re-hashes every byte of that root-owned copy, and only then runs `jfx-lifecycle.py` from it in isolated mode. `jfx-lifecycle.py` refuses to run from anywhere except that root stage or the installed `/srv/jfx` tree (the latter only for the console `fixture-halt-recovery` mode). Nothing in the writable staging directory is executed or imported as root.

**Fresh install order.** On a clean clone, setup lstat()s only existing system ancestors (`/etc`, `/srv`, `/var/lib`, `/run`, `/var/tmp`, `/etc/systemd/system/...`) and requires every fixture root to be absent. It creates the fixture roots exclusively (`mkdir` fails on a race), verifies their ownership, mode, ACLs and mounts, checks that every install destination is absent, and only then writes payloads. A failure before the seal leaves a partial install that setup and teardown both refuse (`fresh fixture path collision` / `partial installation; stop and dispose clone`); it can never report PASS. A failure after the seal may be retried only with the identical sealed manifest on an idle, halted fixture, and the retry always runs the checked enable/start.

## 1. Establish clone identity and isolation

In VirtualBox Manager, identify the authorized **already powered-off** baseline of the protected source (VM UUID `fd58d61b-91ee-467e-a515-ed868298330d`, VM name `jarvis-gateb2`). Record the source and authorized baseline snapshot UUID plus every source disk and ancestor UUID. Use **full clone**, current state of that authorized snapshot only, fresh MAC, and a unique VM name beginning `jfx-`. Keep the clone powered off. Store the clone and all its media in a dedicated directory. Detach removable media. Record the new VM UUID and each independent writable base disk UUID. The kit uses the new VM UUID for all VM operations and the clone snapshot UUID for restore. Manager provisioning actions on the existing baseline are limited to reading its inventory and making the full clone. [VirtualBox 7.2 User Guide](https://download.virtualbox.org/virtualbox/7.2.0/UserManual.pdf)

Configure one dedicated host-only adapter on NIC 1, cable connected, and disconnect all other NICs. Attach only this clone to the adapter. Before every boot and every SSH command, `Assert-JfxHostIsolation` checks that the adapter exists exactly once, that Windows forwarding is disabled on it for every address family, that its file-sharing and bridge bindings are disabled, that no host connection has Internet Connection Sharing enabled, that Windows NAT enumeration succeeds and returns zero configured instances, that no other VM is running, and that no other registered VM is attached to the adapter. A missing or failed NAT query blocks the run. The adapter membership scan includes a read-only query of the protected source and records its nonmembership. The Director independently verifies the protected source's adapter settings in Manager without changing them. An unresolved adapter membership blocks the run. `Get-JfxManagerState` additionally checks the clone MAC, the absence of removable media, and that the clone snapshot tree contains exactly the snapshots this trial took. Preserve Manager and host network evidence. Confirm the clone has only host-only or loopback addresses and direct routes, no shared folders (including global or transient), no clipboard, drag-and-drop, USB passthrough, remote display or forwarded ports. Use a DMI hardware UUID equal to the clone VM UUID. Configure the VM's USB controllers and remote display off. Verify the disk-only clone starts with an empty snapshot tree. Leave the clone's guest hostname and JARVIS files as delivered by the image. A host or guest gate failure stops the experiment. Use an already configured host-only address or a lease from the isolated host-only DHCP server.

Open Windows PowerShell 5.1 at the reviewed kit directory. Before dot-sourcing the helper, independently hash every file, compare the exact inventory to the approved manifest and confirm the checkout pin. Set the actual recorded values below. Use a fresh, locally access-controlled NTFS directory outside both VM directories and outside any replication or rollback domain. Use one operator and one sequential PowerShell session. Stop at the first thrown error and follow the partial-export procedure. Protect the directory and its parents with NTFS ACLs and check for reparse points. Use a path without spaces for OpenSSH's known-hosts argument.

~~~powershell
. .\jfx-host.ps1
$JfxClone = '<clone VM UUID>'
$JfxBaseline = '<authorized source snapshot UUID>'
$JfxSourceDisks = @('<source disk UUID>', '<source ancestor UUID if present>')
$JfxBaseDisks = @('<independent clone base disk UUID>')
$JfxAdapter = '<dedicated host-only adapter InterfaceDescription, as VBoxManage shows it>'
$JfxMac = '<clone NIC 1 MAC, 12 lowercase hex digits>'
$JfxVBoxBuild = '<exact reviewed VBoxManage --version output>'
$JfxHost = 'D:\jfx-evidence\jfx-20261204-trial01'
$JfxLogin = 'ubuntu'
$JfxAddress = '<clone host-only IPv4 address>'
$JfxNic = '<clone guest interface name, from the console>'
$JfxReviewedManifest = '<independently approved lowercase SHA-256>'
Assert-JfxUuid $JfxClone
Assert-JfxUuid $JfxBaseline
foreach ($disk in ($JfxSourceDisks + $JfxBaseDisks)) { Assert-JfxUuid $disk }
if ($JfxLogin -cnotmatch '^[a-z_][a-z0-9_-]*$' -or
    $JfxAddress -notmatch '^\d{1,3}(\.\d{1,3}){3}$' -or
    $JfxMac -cnotmatch '^[a-f0-9]{12}$' -or $JfxNic -cnotmatch '^[a-zA-Z0-9_-]{1,15}$' -or
    $JfxHost -notmatch '^[A-Za-z]:\\[a-zA-Z0-9_.\\-]+$' -or
    (Test-Path -LiteralPath $JfxHost)) { throw 'Invalid inputs or existing witness directory' }
$null = New-Item -ItemType Directory -Path $JfxHost
$pin = Invoke-JfxNative git.exe @('-C','D:/jarvis-work/wave3-aec1c87','rev-parse','HEAD')
if ($pin -ne $JfxCheckout) { throw 'Unexpected Git pin' }
$JfxHashes = Assert-JfxKitLocal   # approved manifest and every kit byte, exact inventory
$JfxGuest = "$JfxLogin@$JfxAddress"
$JfxXfer = "/home/$JfxLogin/jfx-xfer"
$JfxKit = "/home/$JfxLogin/jfx-kit"
Write-JfxRecord 'provenance' @{ source = $JfxProtected; source_disks = $JfxSourceDisks
    clone_base_disks = $JfxBaseDisks; checkout = $pin; kit = $JfxReviewedManifest; files = $JfxHashes
    vbox = $JfxVBoxBuild }
Invoke-JfxVm boot
~~~

At the **VirtualBox clone console**, match the DMI UUID and host-only address to the recorded values. Capture the displayed ED25519 public key and fingerprint in the host record. Keep host access to TCP 22 scoped to the dedicated adapter.

~~~bash
sudo cat /sys/class/dmi/id/product_uuid
ip -brief address
ip -brief link
ip -4 route
ip -6 route
cat /etc/ssh/ssh_host_ed25519_key.pub
ssh-keygen -E sha256 -lf /etc/ssh/ssh_host_ed25519_key.pub
~~~

On Windows, paste the console key fields and the displayed SHA256 fingerprint. Reconfirm the same fingerprint after any reconnect using the pre-pinned host file. A copied source host key is possible, so evaluate the key together with the clone DMI UUID and the isolated adapter. Refuse any mismatch. Do not substitute network key discovery for the console observation.

~~~powershell
$JfxPublic = 'ssh-ed25519 <base64 from clone console>'
$JfxFingerprint = 'SHA256:<from clone console>'
if ($JfxPublic -cnotmatch '^ssh-ed25519 [A-Za-z0-9+/]+={0,2}$') { throw 'Unexpected key format' }
$JfxKnown = Join-Path $JfxHost 'jfx-known_hosts'
Set-Content -LiteralPath $JfxKnown -Value "$JfxAddress $JfxPublic" -Encoding Ascii
$keyResult = Invoke-JfxNative ssh-keygen.exe @('-E','sha256','-lf',$JfxKnown)
if (($keyResult -split '\s+')[1] -cne $JfxFingerprint) { throw 'Console fingerprint mismatch' }
$JfxSsh = @('-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
    '-o','HostKeyAlgorithms=ssh-ed25519','-o','GlobalKnownHostsFile=none',
    '-o',"UserKnownHostsFile=$JfxKnown",'-o','ClearAllForwardings=yes','-o','UpdateHostKeys=no',
    '-o','ProxyCommand=none','-o','ProxyJump=none','-o','ControlMaster=no','-o','ConnectTimeout=5',
    '-o','RequestTTY=no','-o','ForwardAgent=no','-o','ForwardX11=no')
Write-JfxRecord 'host-key' @{ address = $JfxAddress; fingerprint = $JfxFingerprint }
# Every SSH command, upload and download checks the clone DMI UUID inside the same connection
# (exit 90 on mismatch) after the manager-state and host-isolation gates. No scp is used.
Send-JfxKit
$JfxCapture = Invoke-JfxHolds capture 'production-capture'
$JfxCapture.holds.review | ConvertTo-Json -Depth 8 | Out-Host
# Director and reviewer compare the captured effective production units and environment with the
# pinned runbook, then record the reviewed baseline digest. Stop on any discrepancy.
$JfxProduction = $JfxCapture.holds.production_sha256
if ((Read-Host 'Enter the reviewed production baseline SHA-256 to approve') -cne $JfxProduction) { throw 'Production baseline not approved' }
$JfxInitial = Invoke-JfxGate 'before-setup'
$JfxSetup = Invoke-JfxPhase setup
~~~

The root lifecycle guard repeats real HALT, loaded daemon/sweep/timer state, job and empty recovery allowlist checks, and compares the full effective production-unit policy (every Exec*, Environment, EnvironmentFiles, PassEnvironment and UnsetEnvironment property plus `systemctl cat` output and the environment-file hash) with the reviewed baseline. Setup stores that baseline root-only; every manager-wide `daemon-reload` (setup, teardown and the C1 revision-file change) is bracketed by the same comparison. The independent boot guard validates the clone and fixture seal, asserts fixture HALT, then evaluates the real holds and checks the installed inventory. Resolve failures through the Director and Council. The kit never remedies an unexpected production state.

## 2. Run B1 and reboot

~~~powershell
$JfxB1 = Invoke-JfxPhase b1 @('run')
$JfxBootInject = Invoke-JfxPhase b1 @('arm-reboot')
~~~

`Invoke-JfxPhase` requires the exact phase name in the SUMMARY line, exit 0, and exactly the phase's required check-ID set (`$JfxPhaseIds`), all PASS. An extra, missing, FAIL or VOID verdict stops the run. The guest emits `JFX-MEMBERS` with the digest of its member index beside the summary. The host retains the digest, verdict output digest and last verified boot ID in the phase record. It creates a transcript before each native launch and retains a failed attempt record when the child fails to start.

The second command requires a complete all-PASS B1 ticket tied to the evidence digest and current boot. It schedules a reboot in 20 seconds and a fixture-HALT failsafe in 60 seconds on the old boot, both with `AccuracySec=100ms` and no randomized delay, so their windows cannot overlap. Monitor VirtualBox until the clone reboots. If the reboot fails or the SSH command is interrupted, use the verified clone console, confirm the clone DMI UUID again, then run `sudo /usr/bin/python3 -I -B /srv/jfx/jfx-lifecycle.py fixture-halt-recovery CLONE_UUID BASELINE_UUID MANIFEST_SHA256 CHECKOUT_PIN`. That root-owned installed entry point checks the DMI UUID and the fixture seal, asserts fixture HALT **first**, then cancels and stops the exact set `jfx-reboot-trigger.timer`, `jfx-reboot-failsafe.timer`, `jfx-reboot-trigger.service`, `jfx-reboot-failsafe.service`, verifies none is active or queued (`JFX-RECOVERY`), records the trigger, failsafe and injection outcome files and journal, and then re-checks holds and the installed inventory. Generic unit verification cannot block the HALT assertion. Teardown drains the same transient set together with the fixture units. Preserve the fault evidence and stop. An interrupted phase with missing required evidence earns no PASS credit.

~~~powershell
$null = Read-Host 'Once the verified clone has rebooted and reached login, press Enter'
$JfxAfterB1 = Invoke-JfxGate 'after-b1-reboot'
if ($JfxAfterB1.boot -eq $JfxInitial.boot) { throw 'B1 reboot did not change boot ID' }
$JfxPostB1 = Invoke-JfxPhase b1 @('post-reboot')
$JfxB1Hash = Export-JfxEvidence (Join-Path $JfxHost 'jfx-b1-after-reboot.tgz')
~~~

## 3. Run C1 coherent restore and whole-guest rollback

Run the following block first with `$Trial = 'coherent'`, then with `$Trial = 'whole'`. Begin only after B1 passes through reboot and the host verifies `jfx-b1-after-reboot.tgz`. The host witness files and transfer names are distinct for each trial. No command selects a guest artifact by modification time or wildcard.

~~~powershell
$Trial = 'coherent'
# On the second pass set $Trial = 'whole'.
function JfxLocal([string]$Name) { Join-Path $JfxHost "jfx-$Trial-$Name.json" }
$Ledger = JfxLocal 'ledger'
$Key = JfxLocal 'key'
$Admit = JfxLocal 'admit-challenge'
$Reserve = JfxLocal 'reserve'
$AdmitAuth = JfxLocal 'admit-auth'
$Proof = JfxLocal 'proof'
$Restored = JfxLocal 'restore-challenge'
$Pending = JfxLocal 'pending-view'
$View = JfxLocal 'retained-view'
$RestoreAuth = JfxLocal 'restore-auth'
function Authorize-JfxChallenge([string]$Challenge, [string]$Destination, [string]$ExpectedBoot) {
    $data = Get-Content -Raw -LiteralPath $Challenge | ConvertFrom-Json
    if ($data.boot -ne $ExpectedBoot -or $data.lineage -ne "jfx-$Trial-$JfxClone") { throw 'Challenge target or boot mismatch' }
    $data | Format-List boot,epoch,session,policy,purpose,intent,attempt
    if ((Read-Host 'After checking these fields, enter the exact epoch to authorize') -cne $data.epoch) {
        throw 'Authorization declined or epoch differs'
    }
    Invoke-JfxNative python.exe @('.\jfx-witness.py','authorize',$Ledger,$Key,$Challenge,$Destination)
}
Invoke-JfxNative python.exe @('.\jfx-witness.py','init',$Ledger,$Key,"jfx-$Trial-$JfxClone")
Send-JfxArtifact $Key

if ($Trial -eq 'whole') {
    $BaselineGate = Invoke-JfxGate 'whole-before-snapshot'
    $BaselineEvidence = Invoke-JfxPhase c1 @('whole-prepare', "$JfxXfer/jfx-$Trial-key.json")
    $null = Assert-JfxRemote "set -eu; rm -- '$JfxXfer/jfx-$Trial-key.json'"
    Stop-JfxClone
    $JfxSnapshot = Invoke-JfxVm snapshot ('jfx-whole-' + [Guid]::NewGuid().ToString('N'))
    Invoke-JfxVm boot
    $null = Read-Host 'At the verified clone console, wait for login readiness, then press Enter'
    $AdmitGate = Invoke-JfxGate 'whole-admission-boot'
    if ($AdmitGate.boot -eq $BaselineGate.boot) { throw 'Snapshot boot did not change boot ID' }
    Start-JfxWholeBranch $JfxSnapshot
    $RequestEvidence = Invoke-JfxPhase c1 @('whole-request')
} else {
    $AdmitGate = Invoke-JfxGate 'coherent-before-setup'
    $RequestEvidence = Invoke-JfxPhase c1 @('run', "$JfxXfer/jfx-$Trial-key.json")
    $null = Assert-JfxRemote "rm -- '$JfxXfer/jfx-$Trial-key.json'"
}

Receive-JfxArtifact "$RequestEvidence/jfx-challenge.json" $Admit
Invoke-JfxNative python.exe @('.\jfx-witness.py','reserve',$Ledger,$Key,$Admit,$Reserve)
Authorize-JfxChallenge $Admit $AdmitAuth $AdmitGate.boot
Send-JfxArtifact $Reserve
Send-JfxArtifact $AdmitAuth
$AdmitEvidence = Invoke-JfxPhase c1 @("$Trial-admit", "$JfxXfer/jfx-$Trial-reserve.json", "$JfxXfer/jfx-$Trial-admit-auth.json")
Receive-JfxArtifact "$AdmitEvidence/jfx-admission-proof.json" $Proof
$PreArchive = Join-Path $JfxHost "jfx-$Trial-before-rollback.tgz"
$PreArchiveHash = Export-JfxEvidence $PreArchive   # writes the archive-complete record or throws
Assert-JfxArchiveFile $PreArchiveHash "$AdmitEvidence/jfx-admission-proof.json" (Get-JfxSha $Proof)

# Retain the open reservation only in a separate fault-only ledger copy.
$FaultLedger = JfxLocal 'fault-only-ledger'
Copy-Item -LiteralPath $Ledger -Destination $FaultLedger
Invoke-JfxNative python.exe @('.\jfx-witness.py','close',$Ledger,$Key,$Proof)
$RetainedHead = Invoke-JfxNative python.exe @('.\jfx-witness.py','head',$Ledger,$Key,$Proof)
if ($RetainedHead -cnotmatch '^[a-f0-9]{64}$') { throw 'Witness head missing' }
$snapshotId = if ($Trial -eq 'whole') { $JfxSnapshot } else { 'guest-DB-generation' }
Write-JfxRecord "$Trial-before-rollback" @{ snapshot = $snapshotId; admission_boot = $AdmitGate.boot
    witness_head = $RetainedHead; proof_sha256 = Get-JfxSha $Proof; archive_sha256 = $PreArchiveHash }

if ($Trial -eq 'whole') {
    Save-JfxWholeArchive $PreArchiveHash $Proof $Ledger $Key
    Stop-JfxClone
    Invoke-JfxVm restore $JfxSnapshot   # only a snapshot taken by this trial is accepted
    Invoke-JfxVm boot
    $null = Read-Host 'At the verified restored clone console, wait for login readiness, then press Enter'
    $RestoreGate = Invoke-JfxGate 'whole-restored-boot'
    if ($RestoreGate.boot -eq $AdmitGate.boot) { throw 'Whole restore did not change boot ID' }
    Set-JfxWholeRestoredBoot
    $RestoreEvidence = Invoke-JfxPhase c1 @('whole-recover-request')
    # Whole-guest rollback erased the old reservation upload.
    Send-JfxArtifact $Reserve
} else {
    $RestoreGate = Invoke-JfxGate 'coherent-restore-boundary'
    if ($RestoreGate.boot -ne $AdmitGate.boot) { throw 'Unexpected reboot during coherent DB restore' }
    $RestoreEvidence = Invoke-JfxPhase c1 @('coherent-restore')
}

Receive-JfxArtifact "$RestoreEvidence/jfx-challenge.json" $Restored
Invoke-JfxNative python.exe @('.\jfx-witness.py','view',$FaultLedger,$Key,$Restored,$Pending)
Invoke-JfxNative python.exe @('.\jfx-witness.py','view',$Ledger,$Key,$Restored,$View)
Authorize-JfxChallenge $Restored $RestoreAuth $RestoreGate.boot
foreach ($File in @($Pending,$View,$RestoreAuth)) { Send-JfxArtifact $File }
$Verified = Invoke-JfxPhase c1 @("$Trial-verify", "$JfxXfer/jfx-$Trial-pending-view.json", "$JfxXfer/jfx-$Trial-reserve.json",
    "$JfxXfer/jfx-$Trial-retained-view.json", "$JfxXfer/jfx-$Trial-restore-auth.json", $RetainedHead)
Write-JfxRecord "$Trial-after-rollback" @{ snapshot = $snapshotId; admission_boot = $AdmitGate.boot
    restored_boot = $RestoreGate.boot; witness_head = $RetainedHead; verify_evidence = $Verified
    retained_ledger_sha256 = Get-JfxSha $Ledger }
~~~

The intent is committed to all three fixture DBs only after a durable host reservation and separate authorization. The fault-only ledger copy intentionally omits the admission closure. The restored guest receives that signed history for the unresolved fault and receives the actual retained head as a separate input for final reconciliation. For the whole trial, the host seals the retained admission archive against the exact downloaded proof and the closed ledger head before restore. It records the clone, trial lineage, powered-off snapshot and admission boot. After restore it records the distinct boot and compares the restored archive's reconciliation link to the retained proof, witness head and exact restored challenge. The Director verifies these bindings alongside the Manager snapshot and restore records.

## 4. Export, teardown and dispose

Run this block after both trials. If an experiment fails or a required observation is missing, stop the sequence, export the evidence available and return it to Council. If export cannot be verified, skip teardown and disposal, and power off the halted clone normally. Teardown drains the fixture units and removes the installation and evidence tree. The approved disposal step removes the one-time staging and transfer directories along with the clone disks.

The final export checks every recorded phase against the member index anchored at the time the phase ran. It binds phase name, kit and target identity, boot ID, results digest and each member hash. After whole-guest restore, `c1-whole-request` and `c1-whole-admit` must come from the retained pre-rollback archive. The restored request and verification must come from the final archive. Phase directories common to both archives must agree. The host reads tar members without extracting them. It preserves partial archives with an `archive-partial` record that identifies missing or invalid observations. A final token is issued only for current, verified coverage.

~~~powershell
$JfxFinalArchive = Join-Path $JfxHost 'jfx-final-evidence.tgz'
$JfxFinalHash = Export-JfxEvidence $JfxFinalArchive -Final
Invoke-JfxPhase teardown @($JfxFinalHash)
~~~

Run this last block after recording the teardown verdict or preserving its failure transcript, and after obtaining applicable owner authorization for irreversible clone disposal. If the SSH path fails, `Stop-JfxClone` records the lost acknowledgement and waits on the same clone's manager state; use the verified clone console for a normal poweroff if it times out.

~~~powershell
Stop-JfxClone
Invoke-JfxVm dispose $JfxFinalHash
~~~

Teardown and disposal both require the latest in-session final token covering all recorded phase attempts. Both recheck the final archive and, after whole restore, the retained archive. Disposal records the clone's full disk media inventory (every registered medium under the clone directory, including snapshot differencing disks), runs `unregistervm --delete`, and then verifies that the VM UUID and name are no longer registered, that none of those media are registered or present on disk, and that no file remains in the clone directory.

Return the verified B1 archive, pre-rollback archives, final archive, nonsecret host manager and rollback records, verified manifest, witness ledgers and fixture-to-production gaps. Keep both witness keys private. The readiness requirement is independent review plus all required evidence. A nonzero exit, failed transfer or unexpected state stops the run. Guest verdict exits are 0 for complete PASS, 1 for FAIL and 2 for a phase with VOID and zero FAIL.

## Council conditions and check IDs

| Condition | Evidence |
| --- | --- |
| Clone-only target, isolation, production holds, versions and effective units | Host manager and host-key records, boot and restore gates, `JFX-INSTALL`, `JFX-BOUNDARY`, `B1-EVIDENCE`, `C1-EVIDENCE`. |
| Stage 6 fixture user, PID 1, exact checks, only HALT blocker and unit-level refusal | `B1-S6` records `jfx-jarvis` and its numeric UID, exit 1, `halted: True` and the sole mapped blocker `kill switch halted: halt file present: /etc/jfx/HALT`. Council accepted this UID for the fixture analogue. Independent HALT refusal, the allowed canary and teardown are recorded under the verifier interlock. |
| Separate Stage 15 generation, zero blockers, receipts, release refusal and same-UID controls | `B1-S15`, `B1-RECEIPTS`, `B1-IMPERSONATION`, `B1-FD`, `B1-MAC`. |
| One sweep, workspace read-only, data-only writer, invocation-bound heartbeat and terminal handoff | `B1-HEARTBEAT`, `B1-HANDOFF-END`. |
| Independent HALT on verifier loss and on reboot | `B1-HELPER-LOSS`, `B1-BOOT-INJECT`, `B1-POST-REBOOT`. |
| Observed inhibit across backup, revision-file change with checked reload, restart and restore | `C1-INHIBIT` covers service and socket controls and guarded admission, creation and manual-writer paths. Effective-unit update is **INSUFFICIENT EVIDENCE**. |
| Pending jobs, out-of-slice reserved UID, writer exclusion, incomplete inhibit and verified stop | `C1-PENDING`, `C1-UID`, `C1-WRITER`, `C1-INCOMPLETE`, `C1-FINAL-DRAIN`. |
| Durable post-snapshot admission, both journals and ledger, retained high-water mark and denial after witness faults | `C1-COHERENT-BASELINE`, `C1-POST-SNAPSHOT`, `C1-COHERENT-RESTORE`, `C1-COHERENT`, `C1-WITNESS-FAIL`. |
| Powered-off whole-guest rollback with external history | `C1-WHOLE-BASELINE`, `C1-WHOLE-PREBOOT`, `C1-WHOLE-ADMIT`, `C1-WHOLE-POSTBOOT`, `C1-WHOLE-ROLLBACK`, `C1-WITNESS-FAIL`. |
| Effective policy through use, dropped post-commit acknowledgement, marker orders, no replay and live epoch rearm | `C1-POLICY`, `C1-ACK`, `C1-HALT-FIRST`, `C1-KILL-FIRST`, `C1-REARM`, `C1-SESSION-LOSS`. |
| Checked export and removal | Archive manifests, `JFX-TEARDOWN` and final manager disposal record. |

## Limits

Windows-side syntax validation leaves all Ubuntu, AppArmor, systemd, VirtualBox and reboot/restore behavior for the approved trial. The read-only holds gate expects the pinned runbook's unit and environment layout. The AppArmor profile tests an enforcing policy on a same-UID peer against a synthetic file. The separate descriptor test uses the same live target PID and file descriptor for its allowed and denied controls. Missing AppArmor or SO_PEERPIDFD support earns no PASS credit. The heartbeat uses an anonymous writable descriptor transferred to the attested sweep, followed by sealing and trusted root publication of the SQLite bytes. That fixture mechanism tests attribution under a trusted root and controlled UID/manager environment. Production SQLite authorship and confinement require separate evidence.

B1 compares the complete invocation stdout sequence after normalizing the receipt and cross-generation JSON prefixes. Unrecognized lines fail the check. It validates the receipt identity against PID 1 and captures the actual UID and the mapped fixture HALT blocker.

C1 `PASS` applies to the named procedural observation. The phase output and `jfx-results.txt` also carry the following **INSUFFICIENT EVIDENCE** labels. The corresponding broader Council conditions receive no PASS credit.

| Check IDs | Evidence limit |
| --- | --- |
| `C1-PENDING`, `C1-UID` | **INSUFFICIENT EVIDENCE** for PID 1's terminal result per job ID and continuous process or reserved UID observation through drain. |
| `C1-WRITER`, `C1-INCOMPLETE` | **INSUFFICIENT EVIDENCE** for recovery-write refusal and a successful manual-writer positive control. The injected faults exercise a read-only recovery probe. |
| `C1-INHIBIT` | **INSUFFICIENT EVIDENCE** for an effective-unit update. The revision file changes, and the manager reload is checked. |
| `C1-POST-SNAPSHOT`, `C1-WHOLE-ADMIT`, `C1-WITNESS-FAIL` | **INSUFFICIENT EVIDENCE** for live admission or previously valid lease rejection under witness faults. Admission-side missing history calls `checked_view()` directly. Restore probes use a challenge in an already-disarmed epoch. |
| `C1-REARM` | **INSUFFICIENT EVIDENCE** for replay across regenerated intent keys. The probes keep the supplied key fixed. |
| `C1-SESSION-LOSS` | **INSUFFICIENT EVIDENCE** for distinct launcher and supervisor loss. The fixture stops its endpoint. |

C1 covers the fixture's named static units, generated worker and controlled writer entry points. The fresh admission control inserts into all three tables and rolls back without admitting a second durable intent. The fault checks reuse the Director's grant for the same restored epoch to exercise several isolated attempts. Each activated attempt gets a separate lease. The witness trusts one host writer, an uncompromised host ledger and a trusted guest holding a fixture HMAC key. Saved-memory resume and arbitrary root actions are outside the trial. Fixture evidence returns to Council for disposition of fixture-to-production gaps.

## Controlled Windows checks and kit inventory

Run from this directory in Windows PowerShell 5.1.

~~~powershell
powershell.exe -NoProfile -File .\jfx-host-test.ps1
~~~

`jfx-host-test.ps1` exercises the upload, download, hold, phase and archive validation paths against controlled inputs. It uses local tarballs and a synthetic witness ledger, including a genuine signed proof and reservation closure through the offline witness. It tests native launch failure, phase verdict rejection, branch and proof mismatches, partial coverage and stale archive refusal. Its temporary data stays in the kit directory for the duration of the test and is removed when the test exits. It exercises the required-journal predicate with positive, empty and unrelated input. It uses no VM, SSH or privileged commands. `jfx-archive.py` validates archive members and rejects ambiguous or malformed hold JSON. All kit files are listed in `jfx-manifest.sha256`, which covers every file except the manifest itself.
