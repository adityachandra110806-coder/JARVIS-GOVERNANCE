#Requires -Version 5.1
<#
Offline negative checks for gate 1 (host targeting). Contacts no VM and starts no VBoxManage, ssh or tar:
inside the module scope the three executable paths are redirected to non-existent files, so a check that
leaked past its refusal would fail with a file-not-found error instead of 'REFUSED'.
Writes only a temporary state folder under D:\jarvis-work\b6-proofs\offline-tmp, removed at the end.
Run:  powershell -NoProfile -ExecutionPolicy Bypass -File D:\jarvis-work\b6-proofs\b6proof-offline-checks.ps1
#>
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'b6proof-host.ps1')
$mod = Get-Module B6Proof
$results = New-Object System.Collections.ArrayList

$exported = @($mod.ExportedFunctions.Keys | Sort-Object)
$want = @('Get-B6ProofEvidence', 'Invoke-B6Proof', 'New-B6ProofClone', 'Remove-B6ProofClone', 'Start-B6ProofClone', 'Stop-B6ProofClone')
[void]$results.Add([pscustomobject]@{ Id = 'G1-EXPORTS'; Pass = (($exported -join ',') -ceq ($want -join ',')); Observed = ($exported -join ',') })
$leaked = @('Invoke-B6Process', 'Invoke-B6VBox', 'Invoke-B6SshOp', 'Assert-B6Clone', 'Enter-B6Gate', 'Assert-B6DeletionSet' |
            Where-Object { Get-Command $_ -ErrorAction SilentlyContinue })
[void]$results.Add([pscustomobject]@{ Id = 'G1-PRIVATE-HELPERS'; Pass = ($leaked.Count -eq 0); Observed = "callable: $($leaked -join ',')" })
try { Remove-B6ProofClone -RunDir . -DisposalRecord . ; $o = 'no exception' } catch { $o = $_.Exception.Message }
[void]$results.Add([pscustomobject]@{ Id = 'G1-REMOVE-NEEDS-CONFIRMED'; Pass = ($o -like 'Pass -Confirmed*'); Observed = $o })

$tmp = Join-Path $PSScriptRoot 'offline-tmp'
$inner = & $mod {
    param($Tmp)
    $out = New-Object System.Collections.ArrayList
    New-Item -ItemType Directory -Force -Path $Tmp | Out-Null
    $script:B6.VBox = Join-Path $Tmp 'NO-VBOXMANAGE.exe'
    $script:B6.Ssh = Join-Path $Tmp 'NO-SSH.exe'
    $script:B6.Tar = Join-Path $Tmp 'NO-TAR.exe'
    $script:B6.State = Join-Path $Tmp 'clone-state.json'
    $script:B6.Known = Join-Path $Tmp 'known_hosts_b6proof'
    [IO.File]::WriteAllText($script:B6.Known, '[127.0.0.1]:2224 ' + $script:B6.HostKey + "`n")
    $clone = '11111111-2222-4333-8444-555555555555'
    $other = 'aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee'
    $o = $script:B6.OrigUuid
    function Save-State([string]$Uuid, [string]$Name = 'jarvis-b6proof') {
        @{ name = $Name; uuid = $Uuid; folder = (Join-Path $Tmp 'clonefolder') } | ConvertTo-Json | Set-Content -LiteralPath $script:B6.State
    }
    function Test-Refusal([string]$Id, [scriptblock]$Body, [string]$Gate = '', [hashtable]$Flags = @{}) {
        $script:Gate = $null; $script:Flags = @{}
        if ($Gate) { $script:Gate = $Gate; $script:Flags = $Flags }
        try { & $Body; $msg = 'NO EXCEPTION (not refused)' } catch { $msg = $_.Exception.Message } finally { $script:Gate = $null; $script:Flags = @{} }
        [void]$out.Add([pscustomobject]@{ Id = $Id; Pass = ($msg -like '*REFUSED*'); Observed = $msg })
    }
    Save-State $clone
    Test-Refusal 'G1-PROCESS-NO-GATE' { Invoke-B6Process $script:B6.VBox @('list', 'vms') }
    Test-Refusal 'G1-PROCESS-NOT-ALLOWLISTED' { Invoke-B6Process 'C:\Windows\System32\cmd.exe' @('/c', 'echo') } 'proof'
    Test-Refusal 'G1-VBOX-NO-GATE' { Invoke-B6VBox @('list', 'vms') }
    Test-Refusal 'G1-VBOX-START-OFFICIAL' { Invoke-B6VBox @('startvm', $o, '--type', 'headless') } 'start' @{ isolated = $clone }
    Test-Refusal 'G1-VBOX-MODIFY-OFFICIAL' { Invoke-B6VBox @('modifyvm', $o, '--memory', '2048') } 'new'
    Test-Refusal 'G1-VBOX-MODIFY-OTHER-VM' { Invoke-B6VBox @('modifyvm', $other, '--memory', '2048') } 'new'
    Test-Refusal 'G1-VBOX-START-BEFORE-ISOLATION' { Invoke-B6VBox @('startvm', $clone, '--type', 'headless') } 'start'
    Test-Refusal 'G1-VBOX-START-WRONG-GATE' { Invoke-B6VBox @('startvm', $clone, '--type', 'headless') } 'proof' @{ isolated = $clone }
    Test-Refusal 'G1-VBOX-MODIFY-OUTSIDE-NEW' { Invoke-B6VBox @('modifyvm', $clone, '--memory', '4096') } 'proof' @{ isolated = $clone }
    Test-Refusal 'G1-VBOX-UNREGISTER-NO-EVIDENCE' { Invoke-B6VBox @('unregistervm', $clone, '--delete') } 'remove' @{ isolated = $clone; deletionset = $clone }
    Test-Refusal 'G1-VBOX-UNREGISTER-NO-DELETIONSET' { Invoke-B6VBox @('unregistervm', $clone, '--delete') } 'remove' @{ isolated = $clone; evidence = $clone }
    Test-Refusal 'G1-VBOX-CLONEVM-WITH-STATE' {
        Invoke-B6VBox @('clonevm', $o, '--snapshot', 'pre-a5-trace-1204', '--options', 'link', '--name', 'jarvis-b6proof', '--register') } 'new'
    Test-Refusal 'G1-VBOX-CLONEVM-OTHER-SNAPSHOT' {
        Invoke-B6VBox @('clonevm', $o, '--snapshot', 'other', '--options', 'link', '--name', 'jarvis-b6proof', '--register') } 'new'
    Test-Refusal 'G1-VBOX-CLONEVM-FULL-CLONE' {
        Invoke-B6VBox @('clonevm', $o, '--snapshot', 'pre-a5-trace-1204', '--name', 'jarvis-b6proof', '--register') } 'new'
    Test-Refusal 'G1-VBOX-MEDIUM-OUTSIDE-FOLDER' { Invoke-B6VBox @('showmediuminfo', 'disk', 'D:\jarvis-vm\other.vdi') } 'remove' @{ isolated = $clone }
    Test-Refusal 'G1-SSH-ARBITRARY-OP' { Invoke-B6SshOp 'shell' } 'proof' @{ isolated = $clone }
    Test-Refusal 'G1-SSH-WRONG-GATE' { Invoke-B6SshOp 'run' -Pins @{} } 'start' @{ isolated = $clone }
    Test-Refusal 'G1-SSH-BEFORE-ISOLATION' { Invoke-B6SshOp 'probe' } 'start'
    Test-Refusal 'G1-SSH-CLEANUP-BEFORE-PATHS' { Invoke-B6SshOp 'prepare' } 'proof' @{ isolated = $clone }
    Test-Refusal 'G1-SSH-UPLOAD-UNLISTED-NAME' { Invoke-B6SshOp 'upload' -Name '../x' -StdinFile $script:B6.State } 'proof' @{ isolated = $clone; prepared = $clone }
    Test-Refusal 'G1-SSH-RUN-BEFORE-UPLOAD' { Invoke-B6SshOp 'run' -Pins @{ guest = ('0' * 64); bundle = ('0' * 64); launch = ('0' * 64) } } 'proof' @{ isolated = $clone; paths = $clone; prepared = $clone }
    [IO.File]::WriteAllText($script:B6.Known, '[127.0.0.1]:2224 ssh-ed25519 AAAAOTHERKEY' + "`n")
    Test-Refusal 'G1-SSH-HOSTKEY-NOT-PINNED' { Invoke-B6SshOp 'probe' } 'start' @{ isolated = $clone }
    Test-Refusal 'G1-GUARD-OFFICIAL' { Get-B6Guard $o }
    Test-Refusal 'G1-GATE-REENTRY' { Enter-B6Gate 'start' } 'proof'
    Save-State $o
    Test-Refusal 'G1-STATE-OFFICIAL-UUID' { Read-B6State }
    Save-State $clone 'jarvis-gateb2'
    Test-Refusal 'G1-STATE-OFFICIAL-NAME' { Read-B6State }
    $names = @{ 'evidence/cmd/001-x.txt' = $true; 'evidence/' = $true; 'evidence/../x' = $false; '../x' = $false
                '/etc/passwd' = $false; 'evidence/a b' = $false; 'evidence\x' = $false; 'evidence/./x' = $false; 'other/x' = $false }
    $bad = @($names.Keys | Where-Object { (Test-B6MemberName $_) -ne $names[$_] })
    [void]$out.Add([pscustomobject]@{ Id = 'G5-ARCHIVE-MEMBER-NAMES'; Pass = ($bad.Count -eq 0); Observed = "misclassified: $($bad -join ',')" })
    $out
} $tmp
foreach ($r in $inner) { [void]$results.Add($r) }
Remove-Item -LiteralPath $tmp -Recurse -Force
$results | Format-Table -AutoSize -Wrap
$failed = @($results | Where-Object { -not $_.Pass })
Write-Host "OFFLINE HOST CHECKS: $($results.Count - $failed.Count)/$($results.Count) PASS"
if ($failed.Count) { exit 1 } else { exit 0 }
