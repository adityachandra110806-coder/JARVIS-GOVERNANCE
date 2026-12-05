#Requires -Version 5.1
<#
B6 (KillSwitch CP-07/08) disposable-VM proof kit, host side. Windows PowerShell 5.1.

Dot-source this file. It builds a private module and exports ONLY the six lifecycle functions:
    New-B6ProofClone, Start-B6ProofClone, Invoke-B6Proof, Get-B6ProofEvidence, Stop-B6ProofClone,
    Remove-B6ProofClone
Every helper (process, VBoxManage, SSH) is module-private, and each refuses to act unless the lifecycle
gate it belongs to is active:
  * Invoke-B6Process runs only VBoxManage, ssh.exe or tar.exe, and only inside a gate.
  * Invoke-B6VBox allows read-only inventory; the exact linked clonevm only in 'new' before a clone is
    recorded; modifyvm/storageattach only in 'new'; startvm only in 'start' after this gate verified
    isolation; controlvm only in 'stop'; unregistervm only in 'remove' after isolation, verified evidence
    and a verified deletion set. Every clone command must target the recorded clone UUID.
  * Invoke-B6SshOp builds one of seven fixed commands (no caller-supplied command text), each bound to its
    gate and to the recorded clone, and each prefixed with the DMI UUID guard.
The proof run may end with the clone retained and powered off. Removal is optional and needs the owner's
written disposal authorization.
#>
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'

$b6ProofModule = New-Module -Name B6Proof -ArgumentList $PSScriptRoot, $PSCommandPath -ScriptBlock {
param([string]$KitRoot, [string]$HostScriptPath)
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'

$script:B6 = @{
    VBox        = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
    Ssh         = 'C:\Windows\System32\OpenSSH\ssh.exe'
    Tar         = 'C:\Windows\System32\tar.exe'
    OrigName    = 'jarvis-gateb2'
    OrigUuid    = 'fd58d61b-91ee-467e-a515-ed868298330d'
    Snapshot    = 'pre-a5-trace-1204'
    CloneName   = 'jarvis-b6proof'
    Port        = 2224
    MemoryMb    = 2048
    NatRule     = 'b6ssh,tcp,127.0.0.1,2224,,22'
    HostKey     = 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAINPe+H0P6rjU+80JRd6mf1FzYdVMuL4MrSoQ5ZZSrsLL'
    Key         = 'D:\jarvis-vm\access\id_ed25519'
    KnownSrc    = 'D:\jarvis-vm\access\known_hosts'
    Known       = 'D:\jarvis-vm\access\known_hosts_b6proof'
    User        = 'jarvisadmin'
    Bundle      = 'D:\jarvis-vm\gateb\jarvis-b6-9a65035.bundle'
    BundleName  = 'jarvis-b6-9a65035.bundle'
    BundleSha   = '33aee42f677910562d91fa754e511114f543fd7690f47809ca66a55c7561f99e'
    Commit      = '9a6503544fdc80ebad997e6019c3ea1da48e8fc8'
    Guest       = Join-Path $KitRoot 'b6proof-guest.py'
    HostScript  = $HostScriptPath
    KitSums     = Join-Path $KitRoot 'kit.sha256'
    Runs        = Join-Path $KitRoot 'runs'
    State       = Join-Path (Join-Path $KitRoot 'runs') 'clone-state.json'
    Ledger      = Join-Path (Join-Path $KitRoot 'runs') 'ledger.jsonl'
}
$script:UuidPattern = '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
$script:UuidAny = '[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
$script:Gate = $null
$script:Flags = @{}

function Enter-B6Gate([string]$Name) {
    if ($script:Gate) { throw "REFUSED: lifecycle gate '$($script:Gate)' is already active" }
    $script:Gate = $Name
    $script:Flags = @{}
}

function Exit-B6Gate {
    $script:Gate = $null
    $script:Flags = @{}
}

function Test-B6IsOriginal([string]$Text) {
    return ($Text.ToLowerInvariant().Contains($script:B6.OrigUuid) -or
            $Text.ToLowerInvariant().Contains($script:B6.OrigName.ToLowerInvariant()))
}

function ConvertTo-B6ArgString([string[]]$Arguments) {
    $quoted = foreach ($a in $Arguments) {
        if ($a -eq '') { '""' }
        elseif ($a -notmatch '[\s"]') { $a }
        else {
            $s = [regex]::Replace($a, '(\\*)"', '$1$1\"')
            $s = [regex]::Replace($s, '(\\+)$', '$1$1')
            '"' + $s + '"'
        }
    }
    return ($quoted -join ' ')
}

function Invoke-B6Process([string]$File, [string[]]$Arguments, [string]$StdinFile = '', [string]$StdoutFile = '',
                          [int]$TimeoutSec = 600) {
    if (-not $script:Gate) { throw 'REFUSED: no lifecycle gate active' }
    if (@($script:B6.VBox, $script:B6.Ssh, $script:B6.Tar) -cnotcontains $File) { throw "REFUSED: executable not allowlisted: $File" }
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $File
    $psi.Arguments = ConvertTo-B6ArgString $Arguments
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.RedirectStandardInput = $true
    $process = [System.Diagnostics.Process]::Start($psi)
    $errTask = $process.StandardError.ReadToEndAsync()
    if ($StdoutFile) {
        $sink = New-Object IO.FileStream($StdoutFile, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Read)
    } else { $sink = New-Object IO.MemoryStream }
    try {
        $copy = $process.StandardOutput.BaseStream.CopyToAsync($sink)
        if ($StdinFile) {
            $in = [IO.File]::OpenRead($StdinFile)
            try { $in.CopyTo($process.StandardInput.BaseStream) } finally { $in.Dispose() }
        }
        $process.StandardInput.Close()
        if (-not $process.WaitForExit($TimeoutSec * 1000)) { $process.Kill(); throw "timeout after $TimeoutSec s: $File" }
        $copy.Wait()
        $process.WaitForExit()
        $text = if ($StdoutFile) { '' } else { [Text.Encoding]::UTF8.GetString($sink.ToArray()) }
    } finally { $sink.Dispose() }
    return [pscustomobject]@{ Exit = $process.ExitCode; Out = $text; Err = $errTask.Result }
}

function Read-B6State {
    if (-not (Test-Path -LiteralPath $script:B6.State)) { throw 'No clone recorded (runs\clone-state.json missing)' }
    $s = Get-Content -LiteralPath $script:B6.State -Raw | ConvertFrom-Json
    if ($s.uuid -notmatch $script:UuidPattern -or $s.name -cne $script:B6.CloneName -or (Test-B6IsOriginal $s.uuid)) {
        throw 'REFUSED: recorded clone state is not the disposable clone'
    }
    return $s
}

function Test-B6NoReparse([string]$Path) {
    # The path and every existing ancestor must be real (no junction, symlink or other reparse point).
    $p = [IO.Path]::GetFullPath($Path)
    while ($p) {
        if (Test-Path -LiteralPath $p) {
            if ((Get-Item -LiteralPath $p -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { return $false }
        }
        $parent = [IO.Path]::GetDirectoryName($p)
        if ($parent -eq $p) { break }
        $p = $parent
    }
    return $true
}

function Test-B6InFolder([string]$Path, [string]$Folder) {
    if (-not $Folder -or -not $Path -or $Path -match '\.\.') { return $false }
    $full = [IO.Path]::GetFullPath($Path)
    $prefix = [IO.Path]::GetFullPath($Folder).TrimEnd('\') + '\'
    return ($full.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase) -and (Test-B6NoReparse $full))
}

function Invoke-B6VBox([string[]]$Arguments) {
    if (-not $script:Gate) { throw 'REFUSED: no lifecycle gate active' }
    $o = $script:B6.OrigUuid
    $joined = $Arguments -join "`n"
    $readSource = @((@('showvminfo', $o, '--machinereadable') -join "`n"), (@('snapshot', $o, 'list', '--machinereadable') -join "`n"))
    $cloneSource = @('clonevm', $o, '--snapshot', $script:B6.Snapshot, '--options', 'link', '--name',
                     $script:B6.CloneName, '--register') -join "`n"
    if ($joined -ceq "list`nvms" -or $readSource -ccontains $joined) {
        # read-only inventory
    } elseif ($joined -ceq $cloneSource) {
        if ($script:Gate -cne 'new' -or (Test-Path -LiteralPath $script:B6.State)) {
            throw 'REFUSED: clonevm only inside New-B6ProofClone before any clone is recorded'
        }
    } elseif ($Arguments.Count -eq 3 -and $Arguments[0] -ceq 'showmediuminfo' -and $Arguments[1] -ceq 'disk') {
        $s = Read-B6State
        if (-not (Test-B6InFolder $Arguments[2] ([string]$s.folder)) -or (Test-B6IsOriginal $Arguments[2])) {
            throw "REFUSED: showmediuminfo outside the clone folder: $($Arguments[2])"
        }
    } else {
        $s = Read-B6State
        $uuids = @($Arguments | ForEach-Object { [regex]::Matches($_, $script:UuidAny) } | ForEach-Object { $_.Value.ToLowerInvariant() })
        if ($Arguments.Count -lt 2 -or $Arguments[1] -cne $s.uuid -or @($uuids | Where-Object { $_ -ne $s.uuid }).Count -or
            @($Arguments | Where-Object { Test-B6IsOriginal $_ }).Count) {
            throw "REFUSED: VBoxManage may target only the recorded clone $($s.uuid): $($Arguments -join ' ')"
        }
        $g = $script:Gate
        $ok = switch -CaseSensitive ($Arguments[0]) {
            'showvminfo'    { $Arguments.Count -eq 3 -and $Arguments[2] -ceq '--machinereadable' }
            'modifyvm'      { $g -ceq 'new' }
            'storageattach' { $g -ceq 'new' }
            'startvm'       { $g -ceq 'start' -and $script:Flags['isolated'] -ceq $s.uuid -and
                              $joined -ceq (@('startvm', $s.uuid, '--type', 'headless') -join "`n") }
            'controlvm'     { $g -ceq 'stop' -and $script:Flags['isolated'] -ceq $s.uuid -and $Arguments.Count -eq 3 -and
                              @('acpipowerbutton', 'poweroff') -ccontains $Arguments[2] }
            'unregistervm'  { $g -ceq 'remove' -and $script:Flags['isolated'] -ceq $s.uuid -and
                              $script:Flags['evidence'] -ceq $s.uuid -and $script:Flags['deletionset'] -ceq $s.uuid -and
                              $joined -ceq (@('unregistervm', $s.uuid, '--delete') -join "`n") }
            default         { $false }
        }
        if (-not $ok) { throw "REFUSED: '$($Arguments[0])' is not permitted in gate '$g'" }
    }
    $r = Invoke-B6Process $script:B6.VBox $Arguments
    if ($r.Exit -ne 0) { throw "VBoxManage $($Arguments -join ' ') failed ($($r.Exit)): $($r.Err)" }
    return $r.Out
}

function Get-B6VmInfo([string]$Uuid) {
    $info = @{}
    foreach ($line in ((Invoke-B6VBox @('showvminfo', $Uuid, '--machinereadable')) -split "`r?`n")) {
        if ($line -match '^"?([^"=]+)"?="?(.*?)"?$') { $info[$Matches[1]] = $Matches[2] }
    }
    return $info
}

function Get-B6Rules($Info) {
    # Callers wrap the result in @(): a single rule would otherwise arrive as a scalar string.
    $Info.Keys | Where-Object { $_ -match '^Forwarding\(\d+\)$' } | ForEach-Object { $Info[$_] }
}

function Get-B6Attachments($Info) {
    $names = @($Info.Keys | Where-Object { $_ -match '^storagecontrollername\d+$' } | ForEach-Object { $Info[$_] })
    foreach ($ctl in $names) {
        foreach ($key in @($Info.Keys)) {
            if ($key -match ('^' + [regex]::Escape($ctl) + '-(\d+)-(\d+)$')) {
                [pscustomobject]@{ Controller = $ctl; Port = $Matches[1]; Device = $Matches[2]; Value = $Info[$key] }
            }
        }
    }
}

function Test-B6ExclusiveDisk([string]$Path, [string]$Uuid) {
    $m = Invoke-B6VBox @('showmediuminfo', 'disk', $Path)
    $inUse = [regex]::Match($m, '(?m)^In use by VMs:\s*(.*)$').Groups[1].Value
    $users = @([regex]::Matches($inUse, $script:UuidAny) | ForEach-Object { $_.Value.ToLowerInvariant() })
    $parent = [regex]::Match($m, '(?m)^Parent UUID:\s*(\S+)').Groups[1].Value
    $children = [regex]::Match($m, '(?m)^Child UUIDs:\s*(\S+)').Groups[1].Value
    return ($users.Count -eq 1 -and $users[0] -ceq $Uuid -and $parent -match $script:UuidPattern -and -not $children)
}

function Assert-B6Isolation($Info, $State) {
    $problems = @()
    if ($Info['nic1'] -ne 'nat') { $problems += "nic1=$($Info['nic1'])" }
    foreach ($n in 2..8) { if ($Info.ContainsKey("nic$n") -and $Info["nic$n"] -ne 'none') { $problems += "nic$n=$($Info["nic$n"])" } }
    $rules = @(Get-B6Rules $Info)
    if ($rules.Count -ne 1 -or $rules[0] -cne $script:B6.NatRule) { $problems += "nat rules=$($rules -join ';')" }
    foreach ($key in @($Info.Keys)) {
        if ($key -match '^SharedFolder|^USBFilter|^USBAttach|^SnapshotName') { $problems += "$key=$($Info[$key])" }
        if ($key -match 'HostPCI' -and @('', 'none') -notcontains $Info[$key]) { $problems += "$key=$($Info[$key])" }
        if ($key -match '^(usb|ehci|xhci|vrde)$' -and $Info[$key] -ne 'off') { $problems += "$key=$($Info[$key])" }
        if ($key -match '^(uart|lpt)\d+$' -and $Info[$key] -ne 'off') { $problems += "$key=$($Info[$key])" }
    }
    foreach ($key in 'clipboard', 'draganddrop') {
        if ($Info.ContainsKey($key) -and $Info[$key] -ne 'disabled') { $problems += "$key=$($Info[$key])" }
    }
    if ($Info['memory'] -ne [string]$script:B6.MemoryMb) { $problems += "memory=$($Info['memory'])" }
    $disks = 0
    foreach ($a in @(Get-B6Attachments $Info)) {
        if (@('none', 'emptydrive') -contains $a.Value) { continue }
        if (-not (Test-B6InFolder $a.Value ([string]$State.folder))) { $problems += "attachment outside clone folder: $($a.Value)"; continue }
        $disks++
        if (-not (Test-B6ExclusiveDisk $a.Value $State.uuid)) { $problems += "disk not an exclusive clone-owned differencing image: $($a.Value)" }
    }
    if ($disks -lt 1) { $problems += 'no clone-owned disk attached' }
    if ($problems.Count) { throw "REFUSED: clone isolation check failed: $($problems -join '; ')" }
}

function Assert-B6Clone([string]$RequiredState = '') {
    $s = Read-B6State
    $info = Get-B6VmInfo $s.uuid
    if ($info['UUID'] -ne $s.uuid -or $info['name'] -cne $script:B6.CloneName -or $info['hardwareuuid'] -ne $s.uuid -or
        (Split-Path -Parent ([string]$info['CfgFile'])) -ne [string]$s.folder -or
        (Test-B6IsOriginal $info['UUID']) -or (Test-B6IsOriginal $info['name'])) {
        throw 'REFUSED: VirtualBox identity of the recorded clone does not match'
    }
    $orig = Get-B6VmInfo $script:B6.OrigUuid
    if ($orig['VMState'] -ne 'poweroff') { throw "REFUSED: original VM is not powered off ($($orig['VMState']))" }
    if ((Split-Path -Parent ([string]$orig['CfgFile'])) -eq [string]$s.folder) { throw 'REFUSED: clone folder is the original folder' }
    Assert-B6Isolation $info $s
    if ($RequiredState -and $info['VMState'] -ne $RequiredState) { throw "Clone state is $($info['VMState']), expected $RequiredState" }
    $script:Flags['isolated'] = $s.uuid
    return $s
}

function Assert-B6PortFree {
    if (@(Get-NetTCPConnection -LocalPort $script:B6.Port -ErrorAction SilentlyContinue).Count) {
        throw "Host port $($script:B6.Port) is already in use"
    }
}

function Get-B6Sha256([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }

function Assert-B6Pins {
    $pins = @{}
    foreach ($line in (Get-Content -LiteralPath $script:B6.KitSums)) {
        if ($line -match '^([0-9a-f]{64})  (\S+)$') { $pins[$Matches[2]] = $Matches[1] }
    }
    foreach ($c in @(@($script:B6.Guest, 'b6proof-guest.py'), @($script:B6.HostScript, 'b6proof-host.ps1'))) {
        if (-not $pins.ContainsKey($c[1]) -or (Get-B6Sha256 $c[0]) -ne $pins[$c[1]]) { throw "REFUSED: $($c[1]) differs from kit.sha256" }
    }
    if ((Get-B6Sha256 $script:B6.Bundle) -ne $script:B6.BundleSha) { throw 'REFUSED: bundle differs from the approved SHA-256' }
    return $pins['b6proof-guest.py']
}

function Assert-B6KnownHosts {
    $want = '[127.0.0.1]:2224 ' + $script:B6.HostKey
    if (-not (Test-Path -LiteralPath $script:B6.Known) -or (Get-Content -LiteralPath $script:B6.Known -Raw).Trim() -cne $want) {
        throw 'REFUSED: known_hosts_b6proof is not exactly the pinned host key'
    }
}

function Get-B6Guard([string]$Uuid) {
    if ($Uuid -notmatch $script:UuidPattern -or (Test-B6IsOriginal $Uuid)) { throw 'REFUSED: guard UUID' }
    return 'u=$(sudo -n /usr/bin/cat /sys/class/dmi/id/product_uuid) || exit 97; case $u in ' + $Uuid +
           ') ;; *) echo DMI_MISMATCH $u >&2; exit 97;; esac; '
}

# Unprivileged, write-free resolution of every guest write target (run before upload cleanup or staging).
$script:PathsCheck = @'
set -u; bad(){ echo "PATHS_BAD $*"; exit 93; }
for t in strace setfacl getfacl setpriv git findmnt sha256sum nft; do command -v "$t" >/dev/null || bad "missing tool $t"; done
for p in /root /srv /srv/jarvis /srv/jarvis/app /srv/jarvis/data /etc /etc/jarvis /etc/systemd/system /usr/local /usr/local/libexec /usr/local/lib /var/lib /var/log "$HOME"; do
  [ -e "$p" ] || continue
  [ "$(readlink -f -- "$p")" = "$p" ] || bad "link in $p"
  m=$(findmnt -n -o TARGET -T "$p"); f=$(findmnt -n -o FSTYPE -T "$p")
  [ "$m" = / ] || bad "$p on mount $m"
  case "$f" in ext4|xfs|btrfs) ;; *) bad "$p on $f";; esac
done
[ ! -L "$HOME/b6proof-in" ] || bad "upload dir is a link"
findmnt -rn -o TARGET | grep -Eq "^(/srv|/etc/jarvis|/etc/systemd/system|/usr/local|/var/lib/jarvis-interlock|/root|$HOME)/" && bad "nested mount below a write target"
findmnt -rn -o FSTYPE | grep -Eq '^(vboxsf|nfs|nfs4|cifs|smb3|smbfs|9p|virtiofs|sshfs|davfs|ceph|glusterfs|fuse.*)$' && bad "host or network filesystem"
[ "$(findmnt -n -o FSTYPE -T /run)" = tmpfs ] || bad "/run not tmpfs"
echo PATHS_OK
'@

function Invoke-B6SshOp([string]$Op, [string]$Name = '', [string]$StdinFile = '', [string]$StdoutFile = '',
                        [int]$TimeoutSec = 600, [hashtable]$Pins = $null) {
    $gates = @{ probe = 'start'; paths = 'proof'; prepare = 'proof'; upload = 'proof'; run = 'proof'
                fetch = 'evidence'; 'remote-sha' = 'evidence' }
    if (-not $gates.ContainsKey($Op)) { throw "REFUSED: unknown SSH operation '$Op'" }
    if ($script:Gate -cne $gates[$Op]) { throw "REFUSED: SSH '$Op' outside gate '$($gates[$Op])'" }
    $s = Read-B6State
    if ($script:Flags['isolated'] -cne $s.uuid) { throw 'REFUSED: SSH before clone isolation was verified in this gate' }
    Assert-B6KnownHosts
    $uploads = @('b6proof-guest.py', $script:B6.BundleName, 'launch.json')
    switch -CaseSensitive ($Op) {
        'probe'   { $cmd = 'echo DMI_OK' }
        'paths'   { $cmd = "bash -s <<'B6EOF'`n" + $script:PathsCheck.Replace("`r", '') + "`nB6EOF" }
        'prepare' {
            if ($script:Flags['paths'] -cne $s.uuid) { throw 'REFUSED: upload cleanup before the write-target check' }
            $cmd = 'rm -rf -- ~/b6proof-in && mkdir -m 0700 ~/b6proof-in && echo PREP_OK'
        }
        'upload'  {
            if ($script:Flags['prepared'] -cne $s.uuid -or $uploads -cnotcontains $Name -or -not $StdinFile) { throw 'REFUSED: upload' }
            $cmd = 'cat > ~/b6proof-in/' + $Name + ' && sha256sum ~/b6proof-in/' + $Name
        }
        'run'     {
            if ($script:Flags['uploaded'] -cne $s.uuid -or $null -eq $Pins) { throw 'REFUSED: run before verified uploads' }
            foreach ($k in 'guest', 'bundle', 'launch') { if ($Pins[$k] -notmatch '^[0-9a-f]{64}$') { throw 'REFUSED: pin' } }
            $sums = 'printf ''%s  %s\n'' ' + $Pins.guest + ' DIR/b6proof-guest.py ' + $Pins.bundle + ' DIR/' + $script:B6.BundleName +
                    ' ' + $Pins.launch + ' DIR/launch.json'
            $cmd = $sums.Replace('DIR', '$HOME/b6proof-in') + ' | sha256sum -c --strict - && ' +
                   'sudo -n install -d -o root -g root -m 0700 /root/b6proof-in && ' +
                   'sudo -n install -o root -g root -m 0600 ~/b6proof-in/b6proof-guest.py ~/b6proof-in/' + $script:B6.BundleName +
                   ' ~/b6proof-in/launch.json /root/b6proof-in/ && ' +
                   $sums.Replace('DIR', '/root/b6proof-in') + ' | sudo -n sha256sum -c --strict - && ' +
                   'sudo -n /usr/bin/python3 -I -B /root/b6proof-in/b6proof-guest.py root 2>&1'
        }
        'fetch'       { $cmd = 'sudo -n cat /root/b6proof-evidence.tar.gz' }
        'remote-sha'  { $cmd = 'sudo -n sha256sum /root/b6proof-evidence.tar.gz' }
    }
    $sshArgs = @('-i', $script:B6.Key, '-p', [string]$script:B6.Port, '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
                 '-o', "UserKnownHostsFile=$($script:B6.Known)", '-o', 'HostKeyAlgorithms=ssh-ed25519', '-o', 'IdentitiesOnly=yes',
                 '-o', 'ConnectTimeout=15', '-o', 'ServerAliveInterval=30', "$($script:B6.User)@127.0.0.1",
                 ((Get-B6Guard $s.uuid) + $cmd))
    return Invoke-B6Process $script:B6.Ssh $sshArgs $StdinFile $StdoutFile $TimeoutSec
}

function Test-B6MemberName([string]$Name) {
    return ($Name -cmatch '^evidence(/[A-Za-z0-9._-]+)*/?$' -and $Name -notmatch '(^|/)\.\.?(/|$)')
}

function Test-B6Archive([string]$Tar) {
    $list = Invoke-B6Process $script:B6.Tar @('-tzf', $Tar)
    $verb = Invoke-B6Process $script:B6.Tar @('-tvzf', $Tar)
    $names = @($list.Out -split "`r?`n" | Where-Object { $_ })
    $verbose = @($verb.Out -split "`r?`n" | Where-Object { $_ })
    if ($list.Exit -ne 0 -or $verb.Exit -ne 0 -or $verbose.Count -ne $names.Count -or $names.Count -lt 2) { throw 'REFUSED: tar listing failed' }
    foreach ($n in $names) { if (-not (Test-B6MemberName $n)) { throw "REFUSED: unsafe archive member name: $n" } }
    foreach ($v in $verbose) {
        if (@('-', 'd') -notcontains $v.Substring(0, 1) -or $v -match ' -> | link to ') { throw "REFUSED: archive member not a plain file or directory: $v" }
    }
}

function Test-B6EvidenceTree([string]$Root) {
    $rootFull = [IO.Path]::GetFullPath($Root).TrimEnd('\') + '\'
    if (-not (Test-B6NoReparse $Root)) { throw 'REFUSED: evidence root is a reparse point' }
    if (@(Get-ChildItem -LiteralPath $Root -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count) {
        throw 'REFUSED: evidence tree contains a link or reparse point'
    }
    $listed = @{}
    foreach ($line in (Get-Content -LiteralPath (Join-Path $Root 'SHA256SUMS'))) {
        if ($line -notmatch '^([0-9a-f]{64})  (.+)$' -or -not (Test-B6MemberName ('evidence/' + $Matches[2]))) { throw "REFUSED: bad SHA256SUMS line: $line" }
        $hash = $Matches[1]
        $file = [IO.Path]::GetFullPath((Join-Path $Root ($Matches[2] -replace '/', '\')))
        if (-not $file.StartsWith($rootFull, [StringComparison]::OrdinalIgnoreCase)) { throw "REFUSED: path escape: $line" }
        if ((Get-B6Sha256 $file) -ne $hash) { throw "Evidence file hash mismatch: $line" }
        $listed[$file] = $true
    }
    $extra = @(Get-ChildItem -LiteralPath $Root -Recurse -File -Force | Where-Object { $_.Name -ne 'SHA256SUMS' -and -not $listed[$_.FullName] })
    if ($extra.Count) { throw "REFUSED: files not covered by SHA256SUMS: $($extra.FullName -join ', ')" }
    return $listed.Count
}

function Get-B6Ledger([string]$RunId) {
    if (-not (Test-Path -LiteralPath $script:B6.Ledger)) { throw 'REFUSED: no launcher ledger' }
    $hits = @(Get-Content -LiteralPath $script:B6.Ledger | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.run_id -ceq $RunId })
    if ($hits.Count -ne 1) { throw "REFUSED: run $RunId not recorded exactly once in the launcher ledger" }
    return $hits[0]
}

function Get-B6RunRecord([string]$RunDir, $State) {
    $run = Get-Content -LiteralPath (Join-Path $RunDir 'run.json') -Raw | ConvertFrom-Json
    $led = Get-B6Ledger ([string]$run.run_id)
    if ($run.clone_uuid -ne $State.uuid -or $led.clone_uuid -ne $State.uuid -or $led.run_dir -ne $RunDir) {
        throw 'REFUSED: run record is not bound to this clone and launcher ledger entry'
    }
    if ($run.evidence_sha256 -notmatch '^[0-9a-f]{64}$') { throw 'Run log has no EVIDENCE_SHA256 line' }
    return $run
}

function Assert-B6DeletionSet($State) {
    # Everything unregistervm --delete may remove must be inside the clone folder and owned by the clone only.
    $folder = [IO.Path]::GetFullPath([string]$State.folder)
    if (-not (Test-B6NoReparse $folder)) { throw 'REFUSED: clone folder path contains a reparse point' }
    $info = Get-B6VmInfo $State.uuid
    $attached = @{}
    foreach ($a in @(Get-B6Attachments $info)) {
        if (@('none', 'emptydrive') -contains $a.Value) { continue }
        if (-not (Test-B6InFolder $a.Value $folder) -or -not (Test-B6ExclusiveDisk $a.Value $State.uuid)) {
            throw "REFUSED: deletion set includes a medium that is not exclusively clone-owned: $($a.Value)"
        }
        $attached[[IO.Path]::GetFullPath($a.Value)] = $true
    }
    $name = [regex]::Escape($script:B6.CloneName)
    foreach ($f in @(Get-ChildItem -LiteralPath $folder -Recurse -Force -File)) {
        $rel = $f.FullName.Substring($folder.TrimEnd('\').Length + 1)
        $allowed = ($rel -cmatch "^$name\.vbox(-prev)?$") -or ($rel -cmatch '^Logs\\[A-Za-z0-9._-]+$') -or
                   ($attached.ContainsKey($f.FullName) -and $rel -match '^Snapshots\\\{[0-9a-f-]{36}\}\.(vdi|vmdk|vhd)$')
        if (-not $allowed -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "REFUSED: unexpected file in the clone folder: $rel" }
    }
    $script:Flags['deletionset'] = $State.uuid
}

# ------------------------------------------------------------------ exported lifecycle functions

function New-B6ProofClone {
    Enter-B6Gate 'new'
    try {
        if (Test-Path -LiteralPath $script:B6.State) { throw 'A clone is already recorded' }
        New-Item -ItemType Directory -Force -Path $script:B6.Runs | Out-Null
        Assert-B6PortFree
        $vms = Invoke-B6VBox @('list', 'vms')
        if ($vms -match ('"' + [regex]::Escape($script:B6.CloneName) + '"')) { throw "A VM named $($script:B6.CloneName) already exists" }
        $orig = Get-B6VmInfo $script:B6.OrigUuid
        if ($orig['name'] -cne $script:B6.OrigName -or $orig['VMState'] -ne 'poweroff') { throw 'Original VM is not the expected powered-off VM' }
        $snaps = Invoke-B6VBox @('snapshot', $script:B6.OrigUuid, 'list', '--machinereadable')
        if (@([regex]::Matches($snaps, '(?m)^SnapshotName[-\d]*="' + [regex]::Escape($script:B6.Snapshot) + '"\r?$')).Count -ne 1) {
            throw "Snapshot $($script:B6.Snapshot) not found exactly once"
        }
        $src = @(Get-Content -LiteralPath $script:B6.KnownSrc | Where-Object { $_.StartsWith('[127.0.0.1]:2222 ') })
        if ($src.Count -ne 1 -or $src[0].Trim() -cne ('[127.0.0.1]:2222 ' + $script:B6.HostKey)) { throw 'REFUSED: source host key differs from the pin' }
        Invoke-B6VBox @('clonevm', $script:B6.OrigUuid, '--snapshot', $script:B6.Snapshot, '--options', 'link', '--name',
                        $script:B6.CloneName, '--register') | Out-Null
        $found = @([regex]::Matches((Invoke-B6VBox @('list', 'vms')), '(?m)^"' + [regex]::Escape($script:B6.CloneName) + '" \{([0-9a-f-]{36})\}\r?$'))
        if ($found.Count -ne 1) { throw 'Clone not found exactly once after clonevm' }
        $uuid = $found[0].Groups[1].Value
        if ($uuid -notmatch $script:UuidPattern -or (Test-B6IsOriginal $uuid)) { throw 'Clone UUID check failed' }
        $state = @{ name = $script:B6.CloneName; uuid = $uuid; folder = ''; source_snapshot = $script:B6.Snapshot; created = (Get-Date).ToString('o') }
        $state | ConvertTo-Json | Set-Content -LiteralPath $script:B6.State -Encoding ASCII
        $info = Get-B6VmInfo $uuid
        if ($info['name'] -cne $script:B6.CloneName -or $info['UUID'] -ne $uuid -or $info['nic1'] -ne 'nat') { throw 'Clone identity or nic1 check failed' }
        $state.folder = Split-Path -Parent ([string]$info['CfgFile'])
        $state | ConvertTo-Json | Set-Content -LiteralPath $script:B6.State -Encoding ASCII
        Invoke-B6VBox @('modifyvm', $uuid, '--memory', [string]$script:B6.MemoryMb, '--clipboard-mode', 'disabled',
                        '--drag-and-drop', 'disabled', '--vrde', 'off', '--usb-ohci', 'off', '--usb-ehci', 'off', '--usb-xhci', 'off') | Out-Null
        foreach ($rule in @(Get-B6Rules $info)) { Invoke-B6VBox @('modifyvm', $uuid, '--natpf1', 'delete', ($rule -split ',')[0]) | Out-Null }
        Invoke-B6VBox @('modifyvm', $uuid, '--natpf1', $script:B6.NatRule) | Out-Null
        foreach ($a in @(Get-B6Attachments $info)) {
            if ($a.Value -match '\.iso$') {
                Invoke-B6VBox @('storageattach', $uuid, '--storagectl', $a.Controller, '--port', $a.Port, '--device', $a.Device,
                                '--type', 'dvddrive', '--medium', 'emptydrive') | Out-Null
            }
        }
        $pinned = '[127.0.0.1]:2224 ' + $script:B6.HostKey
        if (Test-Path -LiteralPath $script:B6.Known) { Assert-B6KnownHosts }
        else { [IO.File]::WriteAllText($script:B6.Known, $pinned + "`n", (New-Object Text.ASCIIEncoding)) }
        $s = Assert-B6Clone 'poweroff'
        Write-Host "Clone recorded: $($s.uuid) in $($s.folder) (linked from $($script:B6.Snapshot); isolation verified)"
        return $s.uuid
    } finally { Exit-B6Gate }
}

function Start-B6ProofClone {
    Enter-B6Gate 'start'
    try {
        $s = Assert-B6Clone 'poweroff'
        Assert-B6PortFree
        Invoke-B6VBox @('startvm', $s.uuid, '--type', 'headless') | Out-Null
        $deadline = (Get-Date).AddSeconds(300)
        while ((Get-Date) -lt $deadline) {
            Start-Sleep -Seconds 10
            $r = Invoke-B6SshOp 'probe' -TimeoutSec 60
            if ($r.Exit -eq 0 -and $r.Out.Trim() -ceq 'DMI_OK') { Write-Host "Clone up; DMI UUID = $($s.uuid)"; return }
            if ($r.Exit -eq 97) { throw "REFUSED: guest DMI UUID differs from the clone: $($r.Err)" }
        }
        throw 'Clone did not answer SSH with a matching DMI UUID within 300 s'
    } finally { Exit-B6Gate }
}

function Stop-B6ProofClone {
    Enter-B6Gate 'stop'
    try {
        $s = Assert-B6Clone 'running'
        Invoke-B6VBox @('controlvm', $s.uuid, 'acpipowerbutton') | Out-Null
        $deadline = (Get-Date).AddSeconds(180)
        while ((Get-Date) -lt $deadline) {
            Start-Sleep -Seconds 5
            if ((Get-B6VmInfo $s.uuid)['VMState'] -eq 'poweroff') { Write-Host 'Clone powered off (retained)'; return }
        }
        Invoke-B6VBox @('controlvm', $s.uuid, 'poweroff') | Out-Null
        Write-Host 'Clone powered off (hard; retained)'
    } finally { Exit-B6Gate }
}

function Invoke-B6Proof {
    Enter-B6Gate 'proof'
    try {
        $guestSha = Assert-B6Pins
        $s = Assert-B6Clone 'running'
        $runId = [guid]::NewGuid().ToString('N')
        $runDir = Join-Path $script:B6.Runs ('run-' + (Get-Date).ToString('yyyyMMdd-HHmmss') + '-' + $runId.Substring(0, 8))
        New-Item -ItemType Directory -Path $runDir | Out-Null
        $runDir = (Resolve-Path -LiteralPath $runDir).Path
        $launch = Join-Path $runDir 'launch.json'
        $launchText = '{"run_id":"' + $runId + '","clone_uuid":"' + $s.uuid + '","guest_sha256":"' + $guestSha +
                      '","bundle_sha256":"' + $script:B6.BundleSha + '","commit":"' + $script:B6.Commit + '"}' + "`n"
        [IO.File]::WriteAllText($launch, $launchText, (New-Object Text.ASCIIEncoding))
        $pins = @{ guest = $guestSha; bundle = $script:B6.BundleSha; launch = (Get-B6Sha256 $launch) }
        Add-Content -LiteralPath $script:B6.Ledger -Encoding ASCII -Value ((@{ run_id = $runId; clone_uuid = $s.uuid; run_dir = $runDir
            guest_sha256 = $guestSha; launch_sha256 = $pins.launch; started = (Get-Date).ToString('o') } | ConvertTo-Json -Compress))
        $p = Invoke-B6SshOp 'paths'
        if ($p.Exit -ne 0 -or $p.Out.Trim() -cne 'PATHS_OK') { throw "REFUSED: guest write targets not safe ($($p.Exit)): $($p.Out) $($p.Err)" }
        $script:Flags['paths'] = $s.uuid
        $prep = Invoke-B6SshOp 'prepare'
        if ($prep.Exit -ne 0 -or $prep.Out.Trim() -cne 'PREP_OK') { throw "Upload directory preparation failed: $($prep.Err)" }
        $script:Flags['prepared'] = $s.uuid
        foreach ($u in @(@($script:B6.Guest, 'b6proof-guest.py', $pins.guest), @($script:B6.Bundle, $script:B6.BundleName, $pins.bundle),
                         @($launch, 'launch.json', $pins.launch))) {
            $up = Invoke-B6SshOp 'upload' -Name $u[1] -StdinFile $u[0]
            if ($up.Exit -ne 0 -or $up.Out -notmatch ('^' + $u[2] + ' ')) { throw "Upload of $($u[1]) failed or differs from the pin" }
        }
        $script:Flags['uploaded'] = $s.uuid
        $log = Join-Path $runDir 'guest-run.log'
        Write-Host "Running proofs (run $runId) on clone $($s.uuid); live log: $log"
        $r = Invoke-B6SshOp 'run' -StdoutFile $log -TimeoutSec 3600 -Pins $pins
        $text = [string](Get-Content -LiteralPath $log -Raw)
        $m = [regex]::Match($text, '(?m)^EVIDENCE_SHA256 ([0-9a-f]{64})\s*$')
        $idLine = [regex]::IsMatch($text, '(?m)^RUN_ID ' + $runId + ' CLONE ' + $s.uuid + '\s*$')
        @{ run_id = $runId; clone_uuid = $s.uuid; guest_sha256 = $guestSha; bundle_sha256 = $script:B6.BundleSha
           commit = $script:B6.Commit; launch_sha256 = $pins.launch; guest_exit = $r.Exit; ssh_stderr = $r.Err
           run_id_logged = $idLine; evidence_sha256 = $(if ($m.Success -and $idLine) { $m.Groups[1].Value } else { '' })
           finished = (Get-Date).ToString('o') } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $runDir 'run.json') -Encoding ASCII
        Write-Host "Guest exit $($r.Exit) (0 all PASS, 1 some FAIL, 2 setup error, 93/94/95/97 refused)"
        return $runDir
    } finally { Exit-B6Gate }
}

function Get-B6ProofEvidence([Parameter(Mandatory = $true)][string]$RunDir) {
    Enter-B6Gate 'evidence'
    try {
        $s = Assert-B6Clone 'running'
        $RunDir = (Resolve-Path -LiteralPath $RunDir).Path
        $run = Get-B6RunRecord $RunDir $s
        $tar = Join-Path $RunDir 'b6proof-evidence.tar.gz'
        $dl = Invoke-B6SshOp 'fetch' -StdoutFile $tar -TimeoutSec 600
        if ($dl.Exit -ne 0) { throw "Download failed ($($dl.Exit)): $($dl.Err)" }
        $remote = Invoke-B6SshOp 'remote-sha'
        $local = Get-B6Sha256 $tar
        if ($local -ne $run.evidence_sha256 -or $remote.Exit -ne 0 -or $remote.Out -notmatch ('^' + $local + ' ')) {
            throw "REFUSED: evidence digest mismatch: local=$local logged=$($run.evidence_sha256) remote=$($remote.Out)"
        }
        Test-B6Archive $tar
        $out = Join-Path $RunDir 'evidence-extracted'
        New-Item -ItemType Directory -Path $out | Out-Null
        $x = Invoke-B6Process $script:B6.Tar @('-xzf', $tar, '-C', $out)
        if ($x.Exit -ne 0) { throw 'tar extraction failed' }
        $count = Test-B6EvidenceTree (Join-Path $out 'evidence')
        $summary = Get-Content -LiteralPath (Join-Path $out 'evidence\summary.json') -Raw | ConvertFrom-Json
        if ($summary.run_id -cne $run.run_id -or $summary.clone_uuid -cne $s.uuid) { throw 'REFUSED: archive is not bound to this run and clone' }
        @{ run_id = $run.run_id; run_dir = $RunDir; clone_uuid = $s.uuid; tar_sha256 = $local; logged_sha256 = $run.evidence_sha256
           remote_sha256 = $local; files_verified = $count; verified = (Get-Date).ToString('o') } |
            ConvertTo-Json | Set-Content -LiteralPath (Join-Path $RunDir 'evidence-verified.json') -Encoding ASCII
        Write-Host "Evidence verified: run $($run.run_id), $count files, tarball sha256 $local"
        Write-Host "PASS=$($summary.PASS) FAIL=$($summary.FAIL) NOT_TESTED=$($summary.NOT_TESTED) failed: $($summary.failed -join ', ')"
    } finally { Exit-B6Gate }
}

function Remove-B6ProofClone([Parameter(Mandatory = $true)][string]$RunDir, [Parameter(Mandatory = $true)][string]$DisposalRecord,
                             [switch]$Confirmed) {
    if (-not $Confirmed) { throw 'Pass -Confirmed: this deletes the disposable clone and its disks' }
    Enter-B6Gate 'remove'
    try {
        $s = Assert-B6Clone 'poweroff'
        $RunDir = (Resolve-Path -LiteralPath $RunDir).Path
        $run = Get-B6RunRecord $RunDir $s
        $v = Get-Content -LiteralPath (Join-Path $RunDir 'evidence-verified.json') -Raw | ConvertFrom-Json
        $tarSha = Get-B6Sha256 (Join-Path $RunDir 'b6proof-evidence.tar.gz')
        if ($v.run_id -cne $run.run_id -or $v.run_dir -ne $RunDir -or $v.clone_uuid -ne $s.uuid -or
            $v.tar_sha256 -ne $run.evidence_sha256 -or $v.logged_sha256 -ne $run.evidence_sha256 -or $tarSha -ne $run.evidence_sha256) {
            throw 'REFUSED: verified evidence is not bound to this run, clone and logged digest'
        }
        [void](Test-B6EvidenceTree (Join-Path $RunDir 'evidence-extracted\evidence'))
        $script:Flags['evidence'] = $s.uuid
        $auth = Get-Content -LiteralPath $DisposalRecord -Raw
        if ($auth -notmatch [regex]::Escape($s.uuid) -or $auth -notmatch 'Aditya' -or $auth -notmatch '(?i)dispos') {
            throw 'REFUSED: disposal record must name this clone UUID and carry Aditya''s disposal decision'
        }
        Assert-B6DeletionSet $s
        @{ run_id = $run.run_id; clone_uuid = $s.uuid; disposal_record = $DisposalRecord
           disposal_record_sha256 = (Get-B6Sha256 $DisposalRecord); removed = (Get-Date).ToString('o') } |
            ConvertTo-Json | Set-Content -LiteralPath (Join-Path $RunDir 'removal.json') -Encoding ASCII
        Invoke-B6VBox @('unregistervm', $s.uuid, '--delete') | Out-Null
        Move-Item -LiteralPath $script:B6.State -Destination (Join-Path $script:B6.Runs ('clone-state.removed-' + (Get-Date).ToString('yyyyMMdd-HHmmss') + '.json'))
        Write-Host "Clone $($s.uuid) unregistered and deleted; original VM untouched"
    } finally { Exit-B6Gate }
}

Export-ModuleMember -Function New-B6ProofClone, Start-B6ProofClone, Stop-B6ProofClone, Invoke-B6Proof,
                              Get-B6ProofEvidence, Remove-B6ProofClone
}
Import-Module $b6ProofModule -Global -Force -DisableNameChecking
Remove-Variable b6ProofModule
