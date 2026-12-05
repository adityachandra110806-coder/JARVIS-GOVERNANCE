# Dot-source in Windows PowerShell 5.1 after independent approval. See README.md for the variables.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$JfxProtected = 'fd58d61b-91ee-467e-a515-ed868298330d'
$JfxProtectedName = 'jarvis-gateb2'
$JfxCheckout = 'aec1c878fde45c68620283d60f312f44b1f5aeeb'
$JfxVBox = 'C:\Program Files\Oracle\VirtualBox\VBoxManage.exe'
$JfxSshExe = Join-Path $env:WINDIR 'System32\OpenSSH\ssh.exe'
$JfxTarExe = Join-Path $env:WINDIR 'System32\tar.exe'
$JfxKitDir = $PSScriptRoot
# Mutable trial state. These collections are filled in place, never reassigned, so every
# function sees them under strict mode even when a phase failed before setting a variable.
$JfxPhases = New-Object System.Collections.Generic.List[object]
$JfxTrialSnapshots = New-Object System.Collections.Generic.List[string]
$JfxArchives = @{}
$JfxEvidenceState = @{ latest = ''; final = ''; lastGate = ''; restored = ''; restoreVerified = $false; snapshot = $null; whole = $null; b1 = '' }
$JfxWholeAdmission = @('c1-whole-request', 'c1-whole-admit')
$JfxWholeRestored = @('c1-whole-recover-request', 'c1-whole-verify')
$JfxCounter = @{ n = 0 }
$JfxPhaseIds = @{
    'setup' = @('JFX-INSTALL')
    'b1-run' = @('JFX-BOUNDARY', 'B1-S6', 'B1-RECEIPTS', 'B1-FD', 'B1-MAC', 'B1-S15', 'B1-IMPERSONATION',
                 'B1-HEARTBEAT', 'B1-HANDOFF-END', 'B1-HELPER-LOSS', 'B1-EVIDENCE')
    'b1-arm-reboot' = @('JFX-BOUNDARY', 'B1-BOOT-INJECT', 'B1-EVIDENCE')
    'b1-post-reboot' = @('JFX-BOUNDARY', 'B1-POST-REBOOT', 'B1-EVIDENCE')
    'c1-run' = @('JFX-BOUNDARY', 'C1-COHERENT-BASELINE', 'C1-PENDING', 'C1-UID', 'C1-WRITER', 'C1-INCOMPLETE',
                 'C1-INHIBIT', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-coherent-admit' = @('JFX-BOUNDARY', 'C1-POST-SNAPSHOT', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-coherent-restore' = @('JFX-BOUNDARY', 'C1-COHERENT-RESTORE', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-coherent-verify' = @('JFX-BOUNDARY', 'C1-COHERENT', 'C1-WITNESS-FAIL', 'C1-POLICY', 'C1-ACK',
                             'C1-HALT-FIRST', 'C1-KILL-FIRST', 'C1-REARM', 'C1-SESSION-LOSS', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-whole-prepare' = @('JFX-BOUNDARY', 'C1-WHOLE-BASELINE', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-whole-request' = @('JFX-BOUNDARY', 'C1-WHOLE-PREBOOT', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-whole-admit' = @('JFX-BOUNDARY', 'C1-WHOLE-ADMIT', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-whole-recover-request' = @('JFX-BOUNDARY', 'C1-WHOLE-POSTBOOT', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
    'c1-whole-verify' = @('JFX-BOUNDARY', 'C1-WHOLE-ROLLBACK', 'C1-WITNESS-FAIL', 'C1-POLICY', 'C1-ACK',
                          'C1-HALT-FIRST', 'C1-KILL-FIRST', 'C1-REARM', 'C1-SESSION-LOSS', 'C1-FINAL-DRAIN', 'C1-EVIDENCE')
}

$JfxLimitIds = @{
    'c1-run' = @('C1-PENDING','C1-UID','C1-WRITER','C1-INCOMPLETE','C1-INHIBIT')
    'c1-coherent-admit' = @('C1-POST-SNAPSHOT')
    'c1-whole-admit' = @('C1-WHOLE-ADMIT')
    'c1-coherent-verify' = @('C1-WITNESS-FAIL','C1-REARM','C1-SESSION-LOSS')
    'c1-whole-verify' = @('C1-WITNESS-FAIL','C1-REARM','C1-SESSION-LOSS')
}

function Test-JfxSameSet($Left, $Right) {
    # Compare-Object fails on empty input in PowerShell 5.1; compare sorted ordinal joins instead.
    $a = @($Left | ForEach-Object { [string]$_ } | Sort-Object -CaseSensitive) -join "`n"
    $b = @($Right | ForEach-Object { [string]$_ } | Sort-Object -CaseSensitive) -join "`n"
    $a -ceq $b
}

function Invoke-JfxNative([string]$Program, [string[]]$Arguments) {
    $result = Invoke-JfxProcess $Program $Arguments -Label 'native'
    if ($result.Text) {
        # VBoxManage separates media records with blank lines.
        $result.Text.TrimEnd([char]13, [char]10) -split '\r?\n'
    }
}

function Get-JfxSha([string]$Path) {
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-JfxBytesSha([byte[]]$Bytes) {
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try { -join ($algorithm.ComputeHash($Bytes) | ForEach-Object { $_.ToString('x2') }) } finally { $algorithm.Dispose() }
}

function Assert-JfxUuid([string]$Id) {
    if ($Id -cnotmatch '^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$' -or $Id -eq $JfxProtected) {
        throw "Invalid or protected UUID: $Id"
    }
}

function New-JfxHostPath([string]$Phase, [string]$Extension) {
    if ($Phase -cnotmatch '^[A-Za-z0-9_.-]+$') { throw "Bad record label: $Phase" }
    $JfxCounter.n++
    $stamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffffffZ')
    $path = Join-Path $JfxHost ('jfx-{0}-{1:D5}-{2}.{3}' -f $stamp, $JfxCounter.n, $Phase, $Extension)
    if (Test-Path -LiteralPath $path) { throw 'Host record collision' }
    $path
}

function Write-JfxRecord([string]$Phase, $Body) {
    $path = New-JfxHostPath $Phase 'json'
    [ordered]@{ clone = $JfxClone; baseline = $JfxBaseline; phase = $Phase; data = $Body } |
        ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $path -Encoding UTF8
}

function ConvertTo-JfxArg([string]$Value) {
    # Windows CommandLineToArgvW quoting, so embedded quotes reach ssh.exe intact under PowerShell 5.1.
    if ($Value -ne '' -and $Value -notmatch '[\s"]') { return $Value }
    $out = New-Object System.Text.StringBuilder
    [void]$out.Append('"')
    $slashes = 0
    foreach ($ch in $Value.ToCharArray()) {
        if ($ch -eq [char]'\') { $slashes++; continue }
        if ($ch -eq [char]'"') { [void]$out.Append('\' * (2 * $slashes + 1)) } else { [void]$out.Append('\' * $slashes) }
        [void]$out.Append($ch)
        $slashes = 0
    }
    [void]$out.Append('\' * (2 * $slashes))
    [void]$out.Append('"')
    $out.ToString()
}

function Invoke-JfxProcess([string]$Program, [string[]]$Arguments, [byte[]]$InputBytes = $null,
                           [string]$Label = 'process', [switch]$Binary, [switch]$AllowFailure) {
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $Program
    $info.Arguments = (@($Arguments | ForEach-Object { ConvertTo-JfxArg $_ }) -join ' ')
    $info.UseShellExecute = $false
    $info.RedirectStandardInput = $true
    $info.RedirectStandardOutput = $true
    $info.RedirectStandardError = $true
    $info.CreateNoWindow = $true
$transcript = New-JfxHostPath "transcript-$Label" 'txt'
    $stdin = if ($null -ne $InputBytes) { "<stdin: $($InputBytes.Length) bytes sha256=$(Get-JfxBytesSha $InputBytes)>" } else { '<none>' }
    Set-Content -LiteralPath $transcript -Encoding UTF8 -Value @(
        "program=$Program", "arguments=$($info.Arguments)", "stdin=$stdin", 'status=starting')
    $process = $null
    $buffer = $null
    $inputError = ''
    try {
        $process = [System.Diagnostics.Process]::Start($info)
        if ($null -eq $process) { throw 'Native process did not start' }
        $buffer = New-Object System.IO.MemoryStream
        $copy = $process.StandardOutput.BaseStream.CopyToAsync($buffer)
        $errors = $process.StandardError.ReadToEndAsync()
        try {
            if ($null -ne $InputBytes) { $process.StandardInput.BaseStream.Write($InputBytes, 0, $InputBytes.Length) }
        } catch { $inputError = "$_" }
        finally {
            try { $process.StandardInput.Close() } catch { $inputError += "$_" }
        }
        $process.WaitForExit()
        $copy.Wait()
        $errors.Wait()
        $bytes = $buffer.ToArray()
        $result = [pscustomobject]@{ Exit = $process.ExitCode; Bytes = $bytes
            Text = [Text.Encoding]::UTF8.GetString($bytes); Error = $errors.Result; InputError = $inputError }
        $stdout = if ($Binary) { "<binary stdout: $($bytes.Length) bytes sha256=$(Get-JfxBytesSha $bytes)>" } else { $result.Text }
        Add-Content -LiteralPath $transcript -Encoding UTF8 -Value @(
            "stdin_error=$inputError", "exit=$($result.Exit)", '--- stdout', $stdout, '--- stderr', $result.Error)
    } catch {
        Add-Content -LiteralPath $transcript -Encoding UTF8 -Value "status=failed started=$($null -ne $process) error=$_"
        Write-JfxRecord "failed-$Label" @{ transcript = $transcript; started = ($null -ne $process); error = "$_" }
        throw
    } finally {
        if ($null -ne $buffer) { $buffer.Dispose() }
        if ($null -ne $process) { $process.Dispose() }
    }
    if ($inputError -or ($result.Exit -ne 0 -and -not $AllowFailure)) {
        Write-JfxRecord "failed-$Label" @{ transcript = $transcript; started = $true; exit = $result.Exit; input_error = $inputError }
        throw "$Label failed with exit $($result.Exit); transcript $transcript"
    }
    $result
}

function Split-JfxLines([string]$Text) {
    $Text -split '\r?\n' | Where-Object { $_ -ne '' }
}

function Get-JfxSingleLine([string]$Text) {
    # Remove one record terminator. Blank or extra records are invalid.
    if ($Text -notmatch '\A([^\r\n]+)(?:\r?\n)?\z') { throw 'Expected exactly one response record' }
    $Matches[1]
}

function Assert-JfxTransferHash($Result, [string]$Path, [string]$Expected) {
    if ($Result.Exit -ne 0) { throw "SHA-256 command failed for $Path" }
    $record = Get-JfxSingleLine $Result.Text
    if ($record -cnotmatch ('\A([a-f0-9]{64})  ' + [regex]::Escape($Path) + '\z') -or $Matches[1] -cne $Expected) {
        throw "Invalid or mismatched SHA-256 record for $Path"
    }
}

function Assert-JfxKitLocal {
    # Re-verifies the approved kit on Windows before any upload or bootstrap send.
    $manifest = Join-Path $JfxKitDir 'jfx-manifest.sha256'
    if ((Get-JfxSha $manifest) -cne $JfxReviewedManifest) { throw 'Kit manifest is not the approved one' }
    $hashes = @{}
    foreach ($line in [IO.File]::ReadAllLines($manifest)) {
        if ($line -cnotmatch '^([a-f0-9]{64})  ([A-Za-z0-9][A-Za-z0-9_.-]*)$' -or $hashes.ContainsKey($Matches[2])) {
            throw 'Bad manifest record'
        }
        $hashes[$Matches[2]] = $Matches[1]
        if ((Get-JfxSha (Join-Path $JfxKitDir $Matches[2])) -cne $Matches[1]) { throw "Kit hash mismatch: $($Matches[2])" }
    }
    $present = @(Get-ChildItem -LiteralPath $JfxKitDir -Force | ForEach-Object Name)
    if (-not (Test-JfxSameSet $present (@($hashes.Keys) + 'jfx-manifest.sha256'))) { throw 'Kit directory has extra or missing files' }
    $hashes
}

function Get-JfxVmInfo {
    Assert-JfxUuid $JfxClone
    $raw = @(Invoke-JfxNative $JfxVBox @('showvminfo', $JfxClone, '--machinereadable'))
    $info = @{}
    foreach ($row in $raw) {
        if ($row -match '^"?([^"=]+)"?=(.*)$') { $info[$Matches[1]] = $Matches[2].Trim('"') }
    }
    if ($info['UUID'] -ne $JfxClone -or $info['name'] -eq $JfxProtectedName) { throw 'VM identity gate failed' }
    @{ Raw = $raw; Info = $info }
}

function Get-JfxHdds {
    $blocks = @()
    $current = @{}
    foreach ($line in @(Invoke-JfxNative $JfxVBox @('list', 'hdds')) + '') {
        if ($line -match '^\s*$') { if ($current.Count) { $blocks += ,$current }; $current = @{}; continue }
        if ($line -match '^([^:]+):\s*(.*)$') { $current[$Matches[1]] = $Matches[2] }
    }
    $blocks
}

function Get-JfxCloneMedia([string]$CloneDir) {
    @(Get-JfxHdds | Where-Object { $_.ContainsKey('Location') -and
        [IO.Path]::GetFullPath($_['Location']).StartsWith($CloneDir, [StringComparison]::OrdinalIgnoreCase) } |
        ForEach-Object { [pscustomobject]@{ uuid = $_['UUID']; location = $_['Location'] } })
}

function Assert-JfxHostIsolation([string]$Phase) {
    # Executable host-side isolation: adapter exclusivity, Windows forwarding, ICS, sharing and bridge bindings.
    $adapter = @(Get-NetAdapter -IncludeHidden | Where-Object { $_.InterfaceDescription -ceq $JfxAdapter })
    if ($adapter.Count -ne 1) { throw 'Dedicated host-only adapter not found exactly once' }
    $ip = @(Get-NetIPInterface -InterfaceIndex $adapter[0].ifIndex)
    if (-not $ip.Count -or @($ip | Where-Object { [string]$_.Forwarding -ne 'Disabled' }).Count) {
        throw 'Windows IP forwarding is enabled on the host-only adapter'
    }
    $bindings = @(Get-NetAdapterBinding -Name $adapter[0].Name -AllBindings |
        Where-Object { $_.ComponentID -in @('ms_server', 'ms_bridge', 'ms_l2bridge') -and $_.Enabled })
    if ($bindings.Count) { throw 'File sharing or bridge binding is enabled on the host-only adapter' }
    $share = New-Object -ComObject HNetCfg.HNetShare
    foreach ($connection in $share.EnumEveryConnection) {
        if ($share.INetSharingConfigurationForINetConnection.Invoke($connection).SharingEnabled) {
            throw 'Internet Connection Sharing is enabled on a host connection'
        }
    }
# An empty result is evidence only after a successful query.
    $null = Get-Command Get-NetNat -CommandType Cmdlet,Function -ErrorAction Stop
    $nat = @(Get-NetNat -ErrorAction Stop -WarningAction Stop)
    if ($nat.Count) { throw 'Windows NAT is configured' }

    foreach ($row in @(Invoke-JfxNative $JfxVBox @('list', 'runningvms'))) {
        if ($row -notmatch ('\{' + [regex]::Escape($JfxClone) + '\}$')) { throw "Another VM is running: $row" }
    }
    $others = @()
    $protectedObserved = $false
    foreach ($row in @(Invoke-JfxNative $JfxVBox @('list', 'vms'))) {
        if ($row -notmatch '\{([a-f0-9-]+)\}$') { throw "Unparsed VM list row: $row" }
        $id = $Matches[1]
if ($id -eq $JfxClone) { continue }
        # Read-only adapter membership, including the protected source. VM mutations still use the checked clone UUID.
        $other = @(Invoke-JfxNative $JfxVBox @('showvminfo', $id, '--machinereadable'))
        if (@($other -cmatch ('^UUID="' + [regex]::Escape($id) + '"$')).Count -ne 1 -or
            @($other -cmatch '^nic1="[^"]+"$').Count -ne 1) {
            throw "Missing VM identity or NIC inventory: $id"
        }
        foreach ($row in @($other -cmatch '^nic[0-9]+="(hostonly|bridged|hostonlynet)"$')) {
            $nic = [regex]::Match($row, '^nic([0-9]+)="([^"]+)"$')
            $slot = $nic.Groups[1].Value
            $mode = $nic.Groups[2].Value
            if ($mode -eq 'hostonlynet') { throw "Unresolved host-only network membership: $id NIC $slot" }
            $key = if ($mode -eq 'bridged') { "bridgeadapter$slot" } else { "hostonlyadapter$slot" }
            $membership = @($other -cmatch ("^$key=" + '"[^"]+"$'))
            if ($membership.Count -ne 1) { throw "Unobserved adapter membership: $id NIC $slot" }
            if ($membership[0].Split('"')[1] -in @($JfxAdapter, $adapter[0].Name)) {
                throw "Another VM is attached to the dedicated adapter: $id"
            }
        }
        if ($id -eq $JfxProtected) {
            if ($other -cnotcontains ('name="' + $JfxProtectedName + '"')) { throw 'Protected source name was not observed' }
            $protectedObserved = $true
        }
        $others += @{ uuid = $id; adapters = @($other -cmatch '^(nic|hostonlyadapter|bridgeadapter)[0-9]+=') }
    }
    if (-not $protectedObserved) { throw 'Protected source adapter nonmembership was not observed' }
    Write-JfxRecord "$Phase-host-isolation" @{ adapter = $adapter[0].Name
        forwarding = @($ip | ForEach-Object { "$($_.AddressFamily)=$($_.Forwarding)" })
        windows_nat_count = $nat.Count; protected_nonmember = $JfxProtected; checked_vms = $others }
}

function Get-JfxManagerState([string]$Phase, [string]$Required) {
    Assert-JfxUuid $JfxClone
    Assert-JfxUuid $JfxBaseline
    if ($JfxClone -eq $JfxBaseline) { throw 'Clone and baseline UUIDs must differ' }
    $version = @(Invoke-JfxNative $JfxVBox @('--version'))
    if ($version.Count -ne 1 -or $version[0] -cne $JfxVBoxBuild) { throw "VirtualBox build differs from the pinned parser build: $version" }
    $vm = Get-JfxVmInfo
    $raw = $vm.Raw
    $info = $vm.Info
    if ($info['name'] -notmatch '^jfx-[a-z0-9-]+$' -or $info['hardwareuuid'] -ne $JfxClone -or
        $info['VMState'] -ne $Required) { throw 'VM identity, DMI UUID or power-state gate failed' }
    if ($info['nic1'] -ne 'hostonly' -or $info['hostonlyadapter1'] -cne $JfxAdapter -or
        ([string]$info['macaddress1']).ToLowerInvariant() -cne $JfxMac -or
        $info['cableconnected1'] -ne 'on' -or $info['clipboard'] -ne 'disabled' -or
        $info['draganddrop'] -ne 'disabled' -or $info['vrde'] -ne 'off' -or
        @('usb', 'ehci', 'xhci' | Where-Object { $info.ContainsKey($_) -and $info[$_] -eq 'on' }).Count -or
        @($info.Keys | Where-Object { $_ -match '^nic(?:[2-9]|[1-9]\d+)$' -and $info[$_] -ne 'none' }).Count -or
        @($info.Keys | Where-Object { $_ -match '^(SharedFolder(Name|Path)|Forwarding)' }).Count) {
        throw 'VirtualBox isolation gate failed'
    }
    # Full snapshot inventory: only snapshots taken by this trial may exist (empty at the start).
    $snapshots = @($info.Keys | Where-Object { $_ -match '^SnapshotUUID(-[0-9-]+)?$' } | ForEach-Object { $info[$_] })
    if (-not (Test-JfxSameSet $snapshots $JfxTrialSnapshots)) { throw 'Clone snapshot tree differs from this trial''s snapshots' }
    if (-not $JfxSourceDisks.Count -or -not $JfxBaseDisks.Count) { throw 'Source or clone disk inventory missing' }
    $attached = @($info.Keys | Where-Object { $_ -match '-ImageUUID-\d+-\d+$' } | ForEach-Object { $info[$_] })
    if ($attached.Count -eq 0 -or $attached.Count -ne $JfxBaseDisks.Count) { throw 'Unexpected attached media inventory' }
    if (@($info.Keys | Where-Object { $_ -match '^[^-]+-\d+-\d+$' -and
            $info[$_] -notin @('none', 'emptydrive') -and $info[$_] -notmatch '\.(vdi|vmdk|vhd)$' }).Count) {
        throw 'Removable or unexpected media attached'
    }
    $base = @()
    $media = @()
    $cloneDir = [IO.Path]::GetDirectoryName($info['CfgFile']) + '\'
    $hostDir = [IO.Path]::GetFullPath($JfxHost).TrimEnd('\') + '\'
    if ($hostDir.StartsWith($cloneDir, [StringComparison]::OrdinalIgnoreCase) -or
        $cloneDir.StartsWith($hostDir, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Host evidence directory overlaps clone storage'
    }
    foreach ($leaf in $attached) {
        $disk = $leaf
        $seen = @()
        while ($true) {
            Assert-JfxUuid $disk
            if ($disk -in $seen -or $disk -in $JfxSourceDisks) { throw 'Shared or circular media ancestry' }
            $seen += $disk
            $lines = @(Invoke-JfxNative $JfxVBox @('showmediuminfo', 'disk', $disk))
            $media += ,$lines
            $values = @{}
            foreach ($line in $lines) {
                if ($line -match '^([^:]+):\s*(.*)$') { $values[$Matches[1]] = $Matches[2] }
            }
            if ($values['UUID'] -ne $disk -or $values['Type'] -notmatch '^normal(?:\s|\(|$)' -or
                -not $values['Location'] -or -not $values['Parent UUID']) {
                throw 'Unverified, non-normal or non-disk medium'
            }
            $location = [IO.Path]::GetFullPath($values['Location'])
            if (-not $location.StartsWith($cloneDir, [StringComparison]::OrdinalIgnoreCase)) {
                throw 'Disk is outside the independent clone directory'
            }
            for ($item = Get-Item -LiteralPath $location; $null -ne $item; ) {
                if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse path: $location" }
                $item = if ($item -is [IO.FileInfo]) { $item.Directory } else { $item.Parent }
            }
            if ($values['Parent UUID'] -eq 'base') { $base += $disk; break }
            $disk = $values['Parent UUID'].ToLowerInvariant()
        }
    }
    if (-not (Test-JfxSameSet $base $JfxBaseDisks)) { throw 'Clone base disk UUID list changed' }
    Write-JfxRecord $Phase @{ vm = $raw; media = $media; bases = $base; state = $Required; snapshots = $snapshots }
    @{ Info = $info; CloneDir = $cloneDir }
}

function Get-JfxGuard {
    # Same SSH connection as the payload: the clone DMI UUID is checked before the command or upload runs.
    'test "$(sudo -n cat /sys/class/dmi/id/product_uuid | tr A-F a-f)" = ' + "'$JfxClone'" + ' || exit 90; '
}

function Invoke-JfxRemote([string]$Command, [byte[]]$InputBytes = $null, [string]$Label = 'ssh',
                          [switch]$Binary, [switch]$AllowFailure) {
    $null = Get-JfxManagerState "$Label-before" 'running'
    Assert-JfxHostIsolation $Label
    Invoke-JfxProcess $JfxSshExe ($JfxSsh + @('-T', $JfxGuest, ((Get-JfxGuard) + $Command))) $InputBytes $Label -Binary:$Binary -AllowFailure:$AllowFailure
}

function Assert-JfxRemote([string]$Command, [string]$Label = 'ssh') {
    Split-JfxLines (Invoke-JfxRemote $Command -Label $Label).Text
}

function Send-JfxBytes([byte[]]$Bytes, [string]$Remote, [string]$Label) {
    if ($Remote -cnotmatch '^/home/[a-z_][a-z0-9_-]*/(jfx-kit|jfx-xfer)/[A-Za-z0-9][A-Za-z0-9_.-]*$') { throw 'Unsafe upload path' }
    $result = Invoke-JfxRemote "set -euo pipefail; umask 077; set -C; cat > '$Remote'; sha256sum -- '$Remote'" $Bytes $Label
    Assert-JfxTransferHash $result $Remote (Get-JfxBytesSha $Bytes)
}

function Send-JfxKit {
    $hashes = Assert-JfxKitLocal
    $null = Assert-JfxRemote "set -euo pipefail; umask 077; mkdir -- '$JfxKit' '$JfxXfer'" 'stage-mkdir'
    $names = @($hashes.Keys) + 'jfx-manifest.sha256'
    foreach ($name in $names) {
        Send-JfxBytes ([IO.File]::ReadAllBytes((Join-Path $JfxKitDir $name))) "$JfxKit/$name" "stage-$name"
    }
    $listing = Assert-JfxRemote "set -euo pipefail; cd -- '$JfxKit'; sha256sum --strict --quiet -c jfx-manifest.sha256; ls -A" 'stage-verify'
    if (-not (Test-JfxSameSet $listing $names)) { throw 'Staged kit inventory differs' }
    Write-JfxRecord 'stage' @{ files = $names; manifest = $JfxReviewedManifest }
}

function Invoke-JfxBootstrap([string]$Mode, [string[]]$Extra = @(), [string]$Production = '', [switch]$AllowFailure) {
    $hashes = Assert-JfxKitLocal
    $bytes = [IO.File]::ReadAllBytes((Join-Path $JfxKitDir 'jfx-bootstrap.py'))
    if ((Get-JfxBytesSha $bytes) -cne $hashes['jfx-bootstrap.py']) { throw 'Bootstrap bytes differ from the approved manifest' }
    if (-not $Production) { $Production = $JfxProduction }
    if ($Production -cnotmatch '^([a-f0-9]{64}|-)$') { throw 'Reviewed production baseline required' }
    if ($JfxNic -cnotmatch '^[a-zA-Z0-9_-]{1,15}$' -or $JfxMac -cnotmatch '^[a-f0-9]{12}$') { throw 'Bad NIC or MAC input' }
    foreach ($value in $Extra) { if ($value -cnotmatch '^[A-Za-z0-9_./-]+$' -or $value -match '\.\.') { throw "Unsafe phase argument: $value" } }
    $command = "sudo -n /usr/bin/python3 -I -B - '$JfxKit' $Mode $JfxClone $JfxBaseline $JfxReviewedManifest $JfxCheckout " +
        "$Production $JfxNic $JfxAddress $JfxMac " + ($Extra -join ' ')
    Invoke-JfxRemote $command $bytes "bootstrap-$Mode" -AllowFailure:$AllowFailure
}

function Read-JfxHold($Result, [string]$Expected = '') {
    if ($Result.Exit -ne 0) { throw 'Hold gate command failed' }
    $line = Get-JfxSingleLine $Result.Text
    if ($line -cnotmatch '\A\{.*\}\z') { throw 'Expected one hold JSON object' }
    $parsed = Invoke-JfxProcess 'python.exe' @('-I', '-B', (Join-Path $JfxKitDir 'jfx-archive.py'), '--hold') ([Text.Encoding]::UTF8.GetBytes($line)) 'hold-json'
    $gate = ConvertFrom-Json -InputObject (Get-JfxSingleLine $parsed.Text)
    if ($gate.check -cne 'JFX-HOLDS' -or $gate.status -cne 'PASS' -or
        $gate.clone -cne $JfxClone -or $gate.baseline -cne $JfxBaseline -or
        $gate.boot -cnotmatch '\A[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\z' -or
        $gate.holds.production_sha256 -cnotmatch '\A[a-f0-9]{64}\z' -or
        ($Expected -and $gate.holds.production_sha256 -cne $Expected)) {
        throw 'Hold-gate status, target, boot or production baseline mismatch'
    }
    $gate
}

function Invoke-JfxHolds([ValidateSet('capture', 'gate')][string]$Mode, [string]$Label) {
    $production = if ($Mode -eq 'capture') { '-' } else { $JfxProduction }
    $expected = if ($Mode -eq 'gate') { $JfxProduction } else { '' }
    $null = Assert-JfxKitLocal
    $gate = Read-JfxHold (Invoke-JfxBootstrap $Mode @() $production) $expected
    if ($Mode -eq 'capture' -and $null -eq $gate.holds.PSObject.Properties['review']) {
        throw 'Hold capture lacks the effective production review'
    }
    Write-JfxRecord $Label $gate
    if ($Mode -eq 'gate') { $JfxEvidenceState.lastGate = $gate.boot }
    $gate
}

function Invoke-JfxGate([string]$Label) { Invoke-JfxHolds gate $Label }

function Read-JfxPhaseResult($Attempt, $Result) {
    $experiment = $Attempt.phase
    $lines = @(Split-JfxLines $Result.Text)
    $lines | ForEach-Object { Write-Host $_ }
    if ($Result.Error) { Write-Host $Result.Error }
    $Attempt.exit = $Result.Exit
    $Attempt.stdout = $lines
    $Attempt.stderr = $Result.Error
    $summary = '^SUMMARY (\S+) PASS=(\d+) FAIL=(\d+) VOID=(\d+) evidence=(/var/tmp/jfx-evidence/jfx-[A-Za-z0-9.-]+)$'
    $tail = @($lines | Where-Object { $_ -cmatch $summary })
    $anchor = '^JFX-MEMBERS ([a-f0-9]{64}) boot=' + [regex]::Escape($Attempt.boot) + '$'
    $index = @($lines | Where-Object { $_ -cmatch $anchor })
    if ($tail.Count -eq 1 -and $tail[0] -cmatch $summary -and $Matches[1] -ceq $experiment) {
        $Attempt.directory = $Matches[5]
        if ($index.Count -eq 1 -and $index[0] -cmatch $anchor) { $Attempt.index = $Matches[1] }
        $recorded = @($lines | Where-Object { $_ -cnotmatch '^JFX-MEMBERS ' })
        $Attempt.results = Get-JfxBytesSha ([Text.Encoding]::UTF8.GetBytes(($recorded -join "`n") + "`n"))
    }
    if ($Result.Exit -ne 0) { throw "Phase $experiment exited $($Result.Exit); evidence and transcript retained" }
    if (-not $Attempt.directory -or -not $Attempt.index -or $lines[-1] -cne $tail[0] -or
        $lines[-2] -cne $index[0] -or @($lines -cmatch '^JFX-MEMBERS ').Count -ne 1 -or $tail[0] -cnotmatch $summary -or $Matches[3] -ne '0' -or $Matches[4] -ne '0') {
        throw 'Missing complete all-PASS summary and members digest for the exact phase'
    }
    $passCount = [int]$Matches[2]
    $verdicts = @($lines | Where-Object { $_ -cmatch '^(PASS|FAIL|VOID) [A-Z0-9-]+ .+$' })
    $ids = @($verdicts | ForEach-Object { ($_ -split ' ')[1] })
    $unrecognized = @($lines | Where-Object { $_ -cnotmatch '^(PASS [A-Z0-9-]+ .+|INSUFFICIENT EVIDENCE C1-[A-Z-]+ .+|SUMMARY .*|JFX-MEMBERS [a-f0-9]{64} boot=[a-f0-9-]+)$' })
    if ($unrecognized.Count -or @($lines -cmatch '^SUMMARY ').Count -ne 1 -or
        @((Split-JfxLines $Result.Error) -match '^\s*(FAIL|VOID)\b').Count -or
        -not $JfxPhaseIds.ContainsKey($experiment) -or -not (Test-JfxSameSet $ids $JfxPhaseIds[$experiment]) -or
        $ids.Count -ne $passCount) {
        throw "Phase $experiment did not report exactly its required check IDs as PASS"
    }
    $limits = @($lines -cmatch '^INSUFFICIENT EVIDENCE ' | ForEach-Object { ($_ -split ' ')[2] })
    if (-not (Test-JfxSameSet $limits $JfxLimitIds[$experiment])) { throw "Evidence credit labels differ for $experiment" }
    $Attempt.passed = $true
    $Attempt.directory
}

function Invoke-JfxPhase([ValidateSet('setup', 'b1', 'c1', 'teardown')][string]$Mode, [string[]]$Extra = @()) {
    if ($Mode -in @('b1', 'c1') -and $Extra.Count -lt 1) { throw 'Phase mode argument required' }
    $experiment = if ($Mode -in @('b1', 'c1')) { "$Mode-$($Extra[0])" } else { $Mode }
    if ($Mode -eq 'teardown') {
        if ($Extra.Count -ne 1) { throw 'Final archive token required' }
        Assert-JfxFinalArchive $Extra[0]
    } else {
        if (-not $JfxEvidenceState.lastGate) { throw 'A successful hold gate is required on this boot' }
        if ($Mode -eq 'c1' -and -not @($JfxPhases | Where-Object phase -like 'c1-*').Count) {
            $null = Get-JfxArchiveReceipt $JfxEvidenceState.b1
        }
        if ($experiment -in $JfxWholeAdmission -and
            ($null -eq $JfxEvidenceState.whole -or $JfxEvidenceState.whole.admission_boot -cne $JfxEvidenceState.lastGate -or
             $JfxEvidenceState.restored)) { throw 'Whole admission branch was not recorded on this boot' }
        if ($experiment -in $JfxWholeRestored -and
            ($null -eq $JfxEvidenceState.whole -or -not $JfxEvidenceState.whole.restored_boot -or
             $JfxEvidenceState.whole.restored_boot -cne $JfxEvidenceState.lastGate)) {
            throw 'Whole restored branch was not recorded on this boot'
        }
        $JfxEvidenceState.final = ''
    }
    $attempt = @{ phase = $experiment; boot = $JfxEvidenceState.lastGate; exit = $null; stdout = @()
        stderr = ''; directory = ''; index = ''; results = ''; passed = $false; error = '' }
    if ($Mode -ne 'teardown') { $JfxPhases.Add($attempt) }
    try {
        $result = Invoke-JfxBootstrap $Mode $Extra -AllowFailure
        if ($Mode -eq 'teardown') {
            $attempt.exit = $result.Exit
            $attempt.stdout = @(Split-JfxLines $result.Text)
            $attempt.stderr = $result.Error
            if ($result.Exit -ne 0 -or $attempt.stdout.Count -ne 1 -or
                $attempt.stdout[0] -cne "PASS JFX-TEARDOWN export_sha256=$($Extra[0])" -or $result.Error) {
                throw 'Exact teardown verdict missing'
            }
            $attempt.passed = $true
            $attempt.stdout | Write-Host
        } else {
            Read-JfxPhaseResult $attempt $result
        }
    } catch {
        $attempt.error = "$_"
        throw
    } finally {
        Write-JfxRecord "phase-$experiment" $attempt
    }
}

function Receive-JfxArtifact([string]$GuestPath, [string]$Local) {
    if ($GuestPath -cnotmatch '^/(var/tmp/jfx-evidence|home/[a-z_][a-z0-9_-]*/jfx-xfer)/[a-zA-Z0-9./_-]+$' -or
        $GuestPath -match '\.\.' -or (Test-Path -LiteralPath $Local)) { throw 'Unsafe or reused transfer path' }
    if ((Split-Path -Leaf $Local) -cnotmatch '^jfx-[a-zA-Z0-9.-]+$') { throw 'Wrong transfer name' }
    # Download over the DMI-guarded connection itself; no separate scp session.
    $result = Invoke-JfxRemote "set -euo pipefail; sudo -n cat -- '$GuestPath'" -Label 'receive' -Binary
    if ($result.Exit -ne 0) { throw 'Download failed' }
    $hash = Invoke-JfxRemote "set -euo pipefail; sudo -n sha256sum -- '$GuestPath'" -Label 'receive-hash'
    $expected = Get-JfxBytesSha $result.Bytes
    Assert-JfxTransferHash $hash $GuestPath $expected
    $stream = New-Object System.IO.FileStream($Local, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
    try { $stream.Write($result.Bytes, 0, $result.Bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
    if ((Get-JfxSha $Local) -cne $expected) { throw 'Transfer SHA-256 mismatch on disk' }
    Write-JfxRecord 'receive' @{ remote = $GuestPath; local = $Local; sha256 = Get-JfxSha $Local }
}

function Send-JfxArtifact([string]$Local) {
    $leaf = Split-Path -Leaf $Local
    if ($leaf -cnotmatch '^jfx-[a-zA-Z0-9.-]+$') { throw 'Wrong upload name' }
    $remote = "$JfxXfer/$leaf"
    Send-JfxBytes ([IO.File]::ReadAllBytes($Local)) $remote "send-$leaf"
    Write-JfxRecord 'send' @{ remote = $remote; sha256 = Get-JfxSha $Local }
}


function Read-JfxArchive([string]$Local) {
    $hash = Get-JfxSha $Local
    $scan = Invoke-JfxProcess 'python.exe' @('-I', '-B', (Join-Path $JfxKitDir 'jfx-archive.py'), $Local) -Label 'archive-inspect'
    $content = ConvertFrom-Json -InputObject (Get-JfxSingleLine $scan.Text)
    if ((Get-JfxSha $Local) -cne $hash) { throw 'Archive changed during inspection' }
    @{ path = $Local; hash = $hash; verified = $content.verified; incomplete = $content.incomplete
       clone = $JfxClone; baseline = $JfxBaseline; manifest = $JfxReviewedManifest }
}

function Get-JfxArchiveReceipt([string]$Token) {
    if ($Token -cnotmatch '^[a-f0-9]{64}$' -or -not $JfxArchives.ContainsKey($Token)) {
        throw 'Verified in-session evidence archive required'
    }
    $archive = $JfxArchives[$Token]
    if ($archive.clone -cne $JfxClone -or $archive.baseline -cne $JfxBaseline -or
        $archive.manifest -cne $JfxReviewedManifest -or (Get-JfxSha $archive.path) -cne $Token) {
        throw 'Verified archive changed or belongs to another target'
    }
    $archive
}

function Get-JfxPhaseMember($Archive, $Attempt) {
    if (-not $Attempt.directory -or -not $Attempt.index) { throw "Missing evidence anchor: $($Attempt.phase)" }
    $leaf = $Attempt.directory.Substring('/var/tmp/jfx-evidence/'.Length)
    $property = $Archive.verified.PSObject.Properties[$leaf]
    if ($null -eq $property) { throw "Missing or unverified phase: $($Attempt.phase) ($leaf)" }
    $entry = $property.Value
    $target = @($JfxClone, $JfxBaseline, $JfxReviewedManifest, $JfxCheckout)
    if ($entry.index -cne $Attempt.index -or $entry.members.'jfx-results.txt' -cne $Attempt.results -or
        $entry.identity.phase -cne $Attempt.phase -or $entry.identity.boot -cne $Attempt.boot -or
        ($entry.identity.target -join ' ') -cne ($target -join ' ')) {
        throw "Anchor, target, phase or boot mismatch: $leaf"
    }
    $entry
}

function Get-JfxPassedAttempt([string]$Phase) {
    $attempts = @($JfxPhases | Where-Object phase -ceq $Phase)
    if ($attempts.Count -ne 1 -or -not $attempts[0].passed) { throw "Exactly one passed attempt required: $Phase" }
    $attempts[0]
}

function Get-JfxWholeAdmissionProof($Archive) {
    $request = Get-JfxPhaseMember $Archive (Get-JfxPassedAttempt 'c1-whole-request')
    $admit = Get-JfxPhaseMember $Archive (Get-JfxPassedAttempt 'c1-whole-admit')
    $branch = $JfxEvidenceState.whole
    if ($request.identity.boot -cne $branch.admission_boot -or $admit.identity.boot -cne $branch.admission_boot -or
        $request.challenge.lineage -cne $branch.lineage -or $request.challenge.boot -cne $branch.admission_boot -or
        $request.challenge.purpose -cne 'admit' -or
        $request.members.'jfx-challenge.json' -cne $admit.proof_challenge_sha256) {
        throw 'Whole admission archive does not bind the request and exact proof to the admission boot'
    }
    $admit.members.'jfx-admission-proof.json'
}

function Get-JfxCoverageIssues($Archive, $Retained) {
    $left = if ($null -ne $Retained) { $Retained.verified } else { $null }
    $known = @{}
    foreach ($attempt in $JfxPhases) {
        if ($attempt.directory) {
            $leaf = $attempt.directory.Substring('/var/tmp/jfx-evidence/'.Length)
            if ($known.ContainsKey($leaf)) { "Conflicting phase directory: $leaf" }
            $known[$leaf] = $true
        }
        try {
            $source = $Archive
            if ($null -ne $left -and $attempt.phase -in $JfxWholeAdmission) {
                $source = $Retained
                if ($attempt.directory -and $null -ne $Archive.verified.PSObject.Properties[$leaf]) { throw 'Admission branch present in restored archive' }
            }
            $entry = Get-JfxPhaseMember $source $attempt
            if ($null -ne $left -and $source -eq $Archive -and $null -ne $left.PSObject.Properties[$leaf] -and
                $left.PSObject.Properties[$leaf].Value.index -cne $entry.index) { throw 'Conflicting retained member index' }
        } catch { "$($attempt.phase): $_" }
    }
    foreach ($property in $Archive.incomplete.PSObject.Properties) {
        "Incomplete $($property.Name): $($property.Value)"
    }
    foreach ($property in $Archive.verified.PSObject.Properties) {
        if (-not $known.ContainsKey($property.Name)) { "Unrecorded phase directory: $($property.Name)" }
    }
}

function Start-JfxWholeBranch([string]$Snapshot) {
    $prepared = Get-JfxPassedAttempt 'c1-whole-prepare'
    $snap = $JfxEvidenceState.snapshot
    $boot = $JfxEvidenceState.lastGate
    if ($null -ne $JfxEvidenceState.whole -or $null -eq $snap -or $Snapshot -cne $snap.id -or
        $prepared.boot -cne $snap.boot -or -not $boot -or $boot -ceq $snap.boot -or
        -not $JfxTrialSnapshots.Contains($Snapshot)) { throw 'Whole branch snapshot or admission boot was not established' }
    $branch = @{ clone = $JfxClone; baseline = $JfxBaseline; trial = 'whole'; lineage = "jfx-whole-$JfxClone"
        snapshot = $Snapshot; baseline_boot = $snap.boot; admission_boot = $boot; restored_boot = ''
        retained = ''; proof = ''; head = '' }
    $JfxEvidenceState.whole = $branch
    Write-JfxRecord 'whole-branch-start' $branch
}

function Save-JfxWholeArchive([string]$Token, [string]$Proof, [string]$Ledger, [string]$Key) {
    $archive = Get-JfxArchiveReceipt $Token
    $branch = $JfxEvidenceState.whole
    if ($null -eq $branch -or $branch.retained -or $JfxEvidenceState.restored) { throw 'Whole branch is missing or already sealed' }
    $proofHash = Get-JfxWholeAdmissionProof $archive
    if ((Get-JfxSha $Proof) -cne $proofHash) { throw 'Downloaded proof differs from the archived admission proof' }
    $head = @(Invoke-JfxNative 'python.exe' @((Join-Path $JfxKitDir 'jfx-witness.py'), 'head', $Ledger, $Key, $Proof))
    if ($head.Count -ne 1 -or $head[0] -cnotmatch '^[a-f0-9]{64}$' -or (Get-JfxSha $Proof) -cne $proofHash) {
        throw 'Retained ledger does not close the exact archived proof'
    }
    $branch.retained = $Token
    $branch.proof = $proofHash
    $branch.head = $head[0]
    Write-JfxRecord 'whole-retained-archive' $branch
}

function Set-JfxWholeRestoredBoot {
    $branch = $JfxEvidenceState.whole
    $boot = $JfxEvidenceState.lastGate
    if ($null -eq $branch -or -not $JfxEvidenceState.restoreVerified -or $JfxEvidenceState.restored -cne $branch.snapshot -or $branch.restored_boot -or
        -not $boot -or $boot -in @($branch.baseline_boot, $branch.admission_boot)) {
        throw 'Verified restore and distinct restored boot required'
    }
    $branch.restored_boot = $boot
    Write-JfxRecord 'whole-restored-branch' $branch
}

function Get-JfxRestoredArchiveIssues($Archive) {
    $branch = $JfxEvidenceState.whole
    try {
        if ($null -eq $branch -or $branch.clone -cne $JfxClone -or $branch.baseline -cne $JfxBaseline -or
            $branch.trial -cne 'whole' -or $branch.snapshot -cne $JfxEvidenceState.restored -or
            -not $JfxTrialSnapshots.Contains($branch.snapshot) -or
            -not $branch.restored_boot -or $branch.restored_boot -in @($branch.baseline_boot, $branch.admission_boot)) {
            throw 'Clone, trial, snapshot or branch boot binding is incomplete'
        }
        $retained = Get-JfxArchiveReceipt $branch.retained
        if ((Get-JfxWholeAdmissionProof $retained) -cne $branch.proof) { throw 'Retained proof hash differs' }
        $request = Get-JfxPhaseMember $Archive (Get-JfxPassedAttempt 'c1-whole-recover-request')
        $verify = Get-JfxPhaseMember $Archive (Get-JfxPassedAttempt 'c1-whole-verify')
        if ($request.identity.boot -cne $branch.restored_boot -or $verify.identity.boot -cne $branch.restored_boot -or
            $request.challenge.boot -cne $branch.restored_boot -or $request.challenge.lineage -cne $branch.lineage -or
            $request.challenge.purpose -cne 'restore' -or $verify.rollback.lineage -cne $branch.lineage -or
            $verify.rollback.admission_boot -cne $branch.admission_boot -or $verify.rollback.restored_boot -cne $branch.restored_boot -or
            $verify.rollback.proof_sha256 -cne $branch.proof -or $verify.rollback.witness_head -cne $branch.head -or
            $verify.rollback.restore_challenge_sha256 -cne $request.members.'jfx-challenge.json') {
            throw 'Restored request or reconciled witness link does not match the retained admission branch'
        }
    } catch { "Whole rollback: $_" }
}

function Register-JfxArchive($Archive, [switch]$Final) {
    $retained = $null
    $issues = @()
    if ($JfxEvidenceState.restored) {
        try { $retained = Get-JfxArchiveReceipt $JfxEvidenceState.whole.retained }
        catch { $issues += "Retained admission archive: $_" }
        $issues += @(Get-JfxRestoredArchiveIssues $Archive)
    }
    $issues += @(Get-JfxCoverageIssues $Archive $retained)
    if (-not $JfxPhases.Count) { $issues += 'No recorded phase evidence' }
    $body = @{ path = $Archive.path; sha256 = $Archive.hash; attempts = @($JfxPhases.ToArray())
        missing_or_invalid = $issues; whole = $JfxEvidenceState.whole; final = [bool]$Final }
    if ($issues.Count) {
        Write-JfxRecord 'archive-partial' $body
        throw "Archive kept at $($Archive.path); coverage incomplete: $($issues -join ' | ')"
    }
    Write-JfxRecord 'archive-complete' $body
    $Archive.attempt_count = $JfxPhases.Count
    $Archive.restored = $JfxEvidenceState.restored
    $JfxArchives[$Archive.hash] = $Archive
    $JfxEvidenceState.latest = $Archive.hash
    if ($Final) { $JfxEvidenceState.final = $Archive.hash }
    if ((Test-JfxSameSet @($JfxPhases | ForEach-Object { $_.phase }) @('setup','b1-run','b1-arm-reboot','b1-post-reboot')) -and
        -not @($JfxPhases | Where-Object { -not $_.passed }).Count) {
        $setup = Get-JfxPassedAttempt 'setup'
        $run = Get-JfxPassedAttempt 'b1-run'
        $arm = Get-JfxPassedAttempt 'b1-arm-reboot'
        $post = Get-JfxPassedAttempt 'b1-post-reboot'
        if ($setup.boot -ceq $run.boot -and $arm.boot -ceq $run.boot -and $post.boot -cne $run.boot) {
            $JfxEvidenceState.b1 = $Archive.hash
        }
    }
    $Archive.hash
}

function Export-JfxEvidence([string]$Local, [switch]$Final) {
    if ((Test-Path -LiteralPath $Local) -or (Split-Path -Leaf $Local) -cnotmatch '^jfx-[a-zA-Z0-9.-]+\.tgz$') { throw 'Unsafe archive path' }
    $JfxEvidenceState.final = ''
    $null = Assert-JfxKitLocal
    try {
        $result = Invoke-JfxRemote 'set -euo pipefail; sudo -n tar -C /var/tmp -czf - jfx-evidence' -Label 'export' -Binary -AllowFailure
        $stream = New-Object System.IO.FileStream($Local, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
        try { $stream.Write($result.Bytes, 0, $result.Bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
        if ($result.Exit -ne 0) { throw "Archive transfer exited $($result.Exit)" }
        $archive = Read-JfxArchive $Local
    } catch {
        Write-JfxRecord 'archive-partial' @{ path = $Local; missing_or_invalid = "$_"; attempts = @($JfxPhases.ToArray()) }
        throw
    }
    Register-JfxArchive $archive -Final:$Final
}

function Assert-JfxFinalArchive([string]$Token) {
    $archive = Get-JfxArchiveReceipt $Token
    if ($Token -cne $JfxEvidenceState.final -or $Token -cne $JfxEvidenceState.latest -or
        $archive.attempt_count -ne $JfxPhases.Count -or $archive.restored -cne $JfxEvidenceState.restored) {
        throw 'Stale or non-final archive coverage; teardown and disposal blocked'
    }
    $retained = $null
    if ($JfxEvidenceState.restored) {
        $issues = @(Get-JfxRestoredArchiveIssues $archive)
        if ($issues.Count) { throw ($issues -join ' | ') }
        $retained = Get-JfxArchiveReceipt $JfxEvidenceState.whole.retained
    }
    $issues = @(Get-JfxCoverageIssues $archive $retained)
    if ($issues.Count) { throw ($issues -join ' | ') }
}

function Wait-JfxPoweroff {
    Assert-JfxUuid $JfxClone
    for ($attempt = 0; $attempt -lt 90; $attempt++) {
        $state = (Get-JfxVmInfo).Info['VMState']
        if ($state -eq 'poweroff') { $null = Get-JfxManagerState 'poweroff-verified' 'poweroff'; return }
        if ($state -in @('saved', 'aborted', 'aborted-saved', 'paused')) { throw "Unexpected VM state while waiting for clean poweroff: $state" }
        Start-Sleep -Seconds 2
    }
    throw 'Timed out waiting for clone poweroff; use the verified clone console'
}

function Stop-JfxClone {
    # A lost SSH acknowledgement is resolved by the same clone's manager state, never by retrying blindly.
    $result = Invoke-JfxRemote 'sudo -n systemctl --no-block poweroff' -Label 'poweroff' -AllowFailure
    if ($result.Exit -eq 90) { throw 'DMI guard refused the poweroff target' }
    if ($result.Exit -ne 0) { Write-JfxRecord 'poweroff-ack-lost' @{ exit = $result.Exit; stderr = $result.Error } }
    Wait-JfxPoweroff
}

function Invoke-JfxVm([ValidateSet('boot', 'snapshot', 'restore', 'dispose')][string]$Action, [string]$Token = '') {
    $before = Get-JfxManagerState "$Action-before" 'poweroff'
    if ($Action -eq 'boot') {
        $JfxEvidenceState.final = ''
        $JfxEvidenceState.lastGate = ''
        Assert-JfxHostIsolation 'boot'
        $null = Invoke-JfxNative $JfxVBox @('startvm', $JfxClone, '--type', 'gui')
    } elseif ($Action -eq 'snapshot') {
        if ($Token -notmatch '^jfx-[a-z0-9-]+$') { throw 'Supply a unique fixture snapshot label' }
        $null = Invoke-JfxNative $JfxVBox @('snapshot', $JfxClone, 'take', $Token)
        $info = (Get-JfxVmInfo).Info
        $id = [string]$info['CurrentSnapshotUUID']
        Assert-JfxUuid $id
        if ($info['CurrentSnapshotName'] -cne $Token -or $JfxTrialSnapshots.Contains($id) -or $id -eq $JfxBaseline) { throw 'Snapshot UUID absent or reused' }
        $JfxTrialSnapshots.Add($id)
        $null = Get-JfxManagerState 'snapshot-after' 'poweroff'
        $JfxEvidenceState.final = ''
        $JfxEvidenceState.snapshot = @{ id = $id; boot = $JfxEvidenceState.lastGate }
        Write-JfxRecord 'snapshot-id' @{ snapshot = $id; label = $Token; boot = $JfxEvidenceState.lastGate }
        $id
    } elseif ($Action -eq 'restore') {
        Assert-JfxUuid $Token
        if ($Token -eq $JfxBaseline -or $Token -eq $JfxClone) { throw 'Refusing baseline or clone UUID as snapshot' }
        if (-not $JfxTrialSnapshots.Contains($Token)) { throw 'Only a snapshot taken by this trial may be restored' }
        $branch = $JfxEvidenceState.whole
        if ($null -eq $branch -or $Token -cne $branch.snapshot -or $JfxEvidenceState.restored -or
            (Get-JfxWholeAdmissionProof (Get-JfxArchiveReceipt $branch.retained)) -cne $branch.proof) {
            throw 'Restore requires the recorded whole snapshot and retained closed admission proof'
        }
        $JfxEvidenceState.final = ''
        $JfxEvidenceState.restored = $Token
        $null = Invoke-JfxNative $JfxVBox @('snapshot', $JfxClone, 'restore', $Token)
        $after = Get-JfxManagerState 'restore-after' 'poweroff'
        if ($after.Info['CurrentSnapshotUUID'] -ne $Token) { throw 'Restore target not current' }
        $JfxEvidenceState.restoreVerified = $true
        Write-JfxRecord 'restore-id' @{ snapshot = $Token; admission_boot = $branch.admission_boot; archive = $branch.retained }
    } else {
        Assert-JfxFinalArchive $Token
        $cloneDir = $before.CloneDir
        $name = $before.Info['name']
        $media = @(Get-JfxCloneMedia $cloneDir)
        if (-not $media.Count) { throw 'Clone media inventory is empty' }
        $null = Invoke-JfxNative $JfxVBox @('unregistervm', $JfxClone, '--delete')
        $registered = @(Invoke-JfxNative $JfxVBox @('list', 'vms'))
        if ($registered -match [regex]::Escape($JfxClone) -or $registered -match ('^"' + [regex]::Escape($name) + '"')) { throw 'Clone still registered' }
        $left = @(Get-JfxHdds | Where-Object { $_['UUID'] -in @($media | ForEach-Object uuid) -or
            ($_.ContainsKey('Location') -and [IO.Path]::GetFullPath($_['Location']).StartsWith($cloneDir, [StringComparison]::OrdinalIgnoreCase)) })
        if ($left.Count) { throw 'Clone media still registered' }
        foreach ($medium in $media) { if (Test-Path -LiteralPath $medium.location) { throw "Clone medium still on disk: $($medium.location)" } }
        if ((Test-Path -LiteralPath $cloneDir) -and @(Get-ChildItem -LiteralPath $cloneDir -Force -Recurse -File).Count) {
            throw 'Clone directory still holds files'
        }
        Write-JfxRecord 'disposed' @{ archive_sha256 = $Token; media_removed = $media; clone_dir = $cloneDir }
    }
}

function Assert-JfxArchiveFile([string]$Token, [string]$GuestPath, [string]$Hash) {
    if ($GuestPath -cnotmatch '^(/var/tmp/jfx-evidence/(jfx-[A-Za-z0-9.-]+))/([A-Za-z0-9_.-]+)$') {
        throw 'Invalid archive member'
    }
    $directory = $Matches[1]
    $name = $Matches[3]
    $archive = Get-JfxArchiveReceipt $Token
    $attempts = @($JfxPhases | Where-Object directory -ceq $directory)
    if ($attempts.Count -ne 1) { throw "Missing or ambiguous phase for $GuestPath" }
    $entry = Get-JfxPhaseMember $archive $attempts[0]
    $member = $entry.members.PSObject.Properties[$name]
    if ($null -eq $member -or $member.Value -cne $Hash) { throw "Archive member missing or hash mismatch: $GuestPath" }
}
