param([string[]]$Watch, [string[]]$Queue, [int]$StopAfter = 3, [int]$MaxRunning = 5)
# Watches wave3 Codex jobs with shared-read log access (the runner holds the log open), dispatches queued keys while
# fewer than MaxRunning watched jobs are running, and exits after StopAfter completions or on a credit failure (exit 2).
$w = 'C:\Users\DELL\Downloads\jarvis-audit-2026-09-25\followups\wave3-2026-12-04'
function Read-Log([string]$k) {
    $p = "$w\$k\CLI-RUN.log"
    if (-not (Test-Path $p)) { return '' }
    try {
        $fs = [IO.File]::Open($p, 'Open', 'Read', 'ReadWrite'); $sr = New-Object IO.StreamReader($fs)
        $t = $sr.ReadToEnd(); $sr.Close(); return ($t -replace "`0", '')
    } catch { return '' }
}
$watching = [Collections.ArrayList]@($Watch); $q = [Collections.ArrayList]@($Queue); $done = @{}
while ($true) {
    $running = 0
    foreach ($k in @($watching)) {
        if ($done[$k]) { continue }
        $m = [regex]::Match((Read-Log $k), '(?m)^END \S+ (.*)$')
        if ($m.Success) {
            $done[$k] = $m.Groups[1].Value.Trim(); "$(Get-Date -Format T) DONE $k $($done[$k])"
            if ($done[$k] -match 'CREDIT') { 'CREDIT FAILURE'; exit 2 }
        } else { $running++ }
    }
    while ($q.Count -gt 0 -and $running -lt $MaxRunning) {
        $n = $q[0]; $q.RemoveAt(0)
        $args2 = @('-NoProfile', '-File', "$w\Start-CodexJob3.ps1", '-Key', $n)
        Start-Process powershell -WindowStyle Hidden -ArgumentList $args2
        [void]$watching.Add($n); $running++; "$(Get-Date -Format T) DISPATCHED $n"
    }
    if ($done.Count -ge $StopAfter) { exit 0 }
    Start-Sleep 30
}
