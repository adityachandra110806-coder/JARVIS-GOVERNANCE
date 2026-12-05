# Controlled inputs only. No VM, SSH, host network or privileged command runs.
$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSEdition -ne 'Desktop' -or $PSVersionTable.PSVersion.ToString() -notlike '5.1.*') {
    throw 'Windows PowerShell 5.1 required'
}
. (Join-Path $PSScriptRoot 'jfx-host.ps1')
$JfxClone = '11111111-1111-4111-8111-111111111111'
$JfxBaseline = '22222222-2222-4222-8222-222222222222'
$snapshot = '33333333-3333-4333-8333-333333333333'
$old = '44444444-4444-4444-8444-444444444444'
$new = '55555555-5555-4555-8555-555555555555'
$base = '66666666-6666-4666-8666-666666666666'
$JfxHost = Join-Path $PSScriptRoot ('jfx-test-' + [Guid]::NewGuid().ToString('N'))
$JfxReviewedManifest = 'a' * 64
$null = New-Item -ItemType Directory -Path $JfxHost
$state = @{ checks = 0; data = $null; hash = $null }
$utf8 = New-Object Text.UTF8Encoding($false)

function Confirm($Condition, [string]$Name) {
    if (-not $Condition) { throw "FAILED $Name" }
    $state.checks++
    Write-Host "PASS $Name"
}
function Reject([string]$Name, [scriptblock]$Action, [string]$Pattern = '.') {
    $failure = ''
    try { $null = & $Action } catch { $failure = "$_" }
    Confirm ($failure -match $Pattern) "$Name [$failure]"
}
function Write-TestFile($Path, $Text) { [IO.File]::WriteAllText($Path, $Text, $utf8) }
function Response($Output, $Exit = 0, $Bytes = @()) {
    [pscustomobject]@{ Text = $Output; Error = ''; Exit = $Exit; Bytes = [byte[]]$Bytes }
}
function Invoke-JfxRemote($Command, $InputBytes, $Label, [switch]$Binary) {
    if ($Label -in @('receive','export')) { return $state.data }
    $state.hash
}
function Invoke-JfxBootstrap($Mode, $Extra, $Production, [switch]$AllowFailure) {
    Invoke-JfxProcess (Join-Path $JfxHost 'jfx-nonexistent.exe') @() -Label 'launch-test'
}
function Attempt($Phase, $Boot) {
    @{ phase = $Phase; boot = $Boot; exit = $null; stdout = @(); stderr = ''; directory = ''
       index = ''; results = ''; passed = $false }
}
function PhaseFiles($Root, $Phase, $Boot, $Extra = @{}) {
    $leaf = "jfx-test-$Phase"
    $dir = Join-Path $Root "jfx-evidence\$leaf"
    $null = New-Item -ItemType Directory -Path $dir -Force
    $verdicts = @($JfxPhaseIds[$Phase] | ForEach-Object { "PASS $_ controlled observation" })
    $verdicts += @($JfxLimitIds[$Phase] | Where-Object { $_ } | ForEach-Object { "INSUFFICIENT EVIDENCE $_ controlled limit" })
    $summary = "SUMMARY $Phase PASS=$($JfxPhaseIds[$Phase].Count) FAIL=0 VOID=0 evidence=/var/tmp/jfx-evidence/$leaf"
    $Extra['jfx-results.txt'] = ($verdicts + $summary) -join "`n"
    $Extra['jfx-0001-phase-identity.txt'] = @{ phase = $Phase; boot = $Boot
         target = @($JfxClone,$JfxBaseline,$JfxReviewedManifest,$JfxCheckout) } | ConvertTo-Json -Compress
    $hashes = @{}
    foreach ($key in $Extra.Keys) {
        $file = Join-Path $dir $key
        Write-TestFile $file ($Extra[$key] + "`n")
        $hashes[$key] = Get-JfxSha $file
    }
    $index = Join-Path $dir 'jfx-members.json'
    Write-TestFile $index ($hashes | ConvertTo-Json -Compress)
    $attempt = Attempt $Phase $Boot
    $null = Read-JfxPhaseResult $attempt (Response (($verdicts + "JFX-MEMBERS $(Get-JfxSha $index) boot=$Boot" + $summary) -join "`n"))
    $JfxPhases.Add($attempt)
    $attempt
}
function Pack($Root, $Name) {
    $archive = Join-Path $JfxHost "jfx-$Name.tgz"
    $null = Invoke-JfxProcess $JfxTarExe @('-C', $Root, '-czf', $archive, 'jfx-evidence') -Label 'test-tar'
    $archive
}

try {
    Write-Host "Windows PowerShell $($PSVersionTable.PSVersion)"
    $native = @(Invoke-JfxNative 'python.exe' @('-I','-B','-c','print("first\n\nsecond")'))
    Confirm ($native.Count -eq 3 -and $native[1] -ceq '') 'native output preserves manager record separators'
    $bytes = [byte[]]@(0, 5, 10, 13, 255)
    $digest = Get-JfxBytesSha $bytes
    foreach ($operation in @('upload','download')) {
        $remote = "/home/ubuntu/jfx-xfer/jfx-$operation.bin"
        $good = "$digest  $remote"
        $state.data = Response '' 0 $bytes
        $action = if ($operation -eq 'upload') {
            { Send-JfxBytes $bytes $remote 'upload-test' }
        } else {
            { Receive-JfxArtifact $remote (New-JfxHostPath 'download' 'bin') }
        }
        $state.hash = Response "$good`r`n"
        $null = & $action
        Confirm $true "$operation accepts one exact record"
        foreach ($bad in @('', "$good`n$good", "$good`n`n", "$digest junk", "$digest  /wrong", "$('0' * 64)  $remote")) {
            $state.hash = Response $bad
            Reject "$operation rejects invalid record" $action 'record|SHA-256'
        }
        $state.hash = Response $good 7
        Reject "$operation rejects failed digest command" $action 'command failed'
        if ($operation -eq 'download') {
            $state.hash = Response $good
            $state.data = Response '' 9 $bytes
            Reject 'download rejects failed byte transfer' $action 'Download failed'
        }
    }
    $expected = Get-JfxBytesSha ($utf8.GetBytes('{"unit":"fixture"}'))
    $hold = '{"check":"JFX-HOLDS","status":"PASS","clone":"' + $JfxClone + '","baseline":"' + $JfxBaseline +
        '","boot":"' + $old + '","holds":{"production_sha256":"' + $expected + '","review":{"unit":"fixture"}}}'
    $parsed = Read-JfxHold (Response "$hold`n") $expected
    Confirm ($parsed.clone -ceq $JfxClone) 'hold accepts exact identity, PASS and review digest'
    foreach ($bad in @('', '{', "$hold`n$hold", "$hold`n`n", ($hold.Replace('"PASS"', '"FAIL"')),
                      ($hold.Replace($JfxClone,$JfxBaseline)), ($hold.Replace($JfxBaseline,$JfxClone)),
                      ($hold.Replace($old,'invalid')), ($hold.Replace($expected,'x')),
                      ($hold.Replace('"fixture"','"other"')), ($hold.Replace('"status":', '"status":"FAIL","status":')))) {
        Reject 'hold rejects invalid record' { Read-JfxHold (Response $bad) $expected }
    }
    Reject 'hold rejects other approved digest' { Read-JfxHold (Response $hold) ('0' * 64) } 'mismatch'
    Reject 'hold rejects failed process' { Read-JfxHold (Response $hold 9) $expected } 'command failed'

    $JfxEvidenceState.lastGate = $base
    Reject 'phase with native launch failure' { Invoke-JfxPhase setup } 'cannot find'
    $launch = @(Get-ChildItem -LiteralPath $JfxHost -Filter '*transcript-launch-test.txt')
    $failure = @(Get-ChildItem -LiteralPath $JfxHost -Filter '*failed-launch-test.json')
    $phaseRecord = @(Get-ChildItem -LiteralPath $JfxHost -Filter '*phase-setup.json')
    Confirm ($launch.Count -eq 1 -and (Get-Content -Raw $launch[0].FullName) -match 'started=False' -and
        $failure.Count -eq 1 -and $phaseRecord.Count -eq 1 -and
        -not (Get-Content -Raw $phaseRecord[0].FullName | ConvertFrom-Json).data.passed) 'launch failure retains all three records'
    $JfxPhases.Clear()

    $results = "PASS JFX-INSTALL observed`nJFX-MEMBERS $('0' * 64) boot=$base`nSUMMARY setup PASS=1 FAIL=0 VOID=0 evidence=/var/tmp/jfx-evidence/jfx-test"
    Confirm ((Read-JfxPhaseResult (Attempt 'setup' $base) (Response $results)) -like '*jfx-test') 'exact phase summary and IDs pass'
    foreach ($bad in @(($results.Replace('SUMMARY setup','SUMMARY b1-run')), ($results.Replace('PASS=1','PASS=0')),
                      ($results.Replace('FAIL=0','FAIL=1')), ($results.Replace('VOID=0','VOID=1')),
                      ($results.Replace("PASS JFX-INSTALL observed`n",'')), ("PASS JFX-INSTALL twice`n$results"),
                      ($results.Replace('PASS JFX-INSTALL','VOID JFX-INSTALL')), ($results.Replace('PASS JFX-INSTALL','FAIL JFX-INSTALL')),
                      ($results.Replace('JFX-INSTALL','WRONG-ID')), ($results.Replace(('0' * 64),'bad')), ($results.Replace($base,$old)))) {
        Reject 'phase rejects invalid result' { Read-JfxPhaseResult (Attempt 'setup' $base) (Response $bad) } 'summary|required check IDs'
    }
    Reject 'phase rejects nonzero exit with PASS output' { Read-JfxPhaseResult (Attempt 'setup' $base) (Response $results 1) } 'exited 1'

    $journalTest = @'
import ast, json, pathlib, sys
source = ast.parse(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
observe = next(node for node in source.body if isinstance(node, ast.FunctionDef) and node.name == "start_job_observed")
namespace = {"json": json}
exec(compile(ast.Module(body=[observe], type_ignores=[]), "jfx-common.py", "exec"), namespace)
check = namespace["start_job_observed"]
unit = "jfx-c-endpoint.service"
marker = "(ConditionPathExists=!/etc/jfx/jfx-inhibit)"
row = {"UNIT": unit, "_PID": "1", "JOB_ID": "17", "JOB_TYPE": "start",
       "JOB_RESULT": "done", "MESSAGE": "Skipped " + marker}
assert check(json.dumps(row), unit, marker)
assert not check("", unit, marker)
for change in ({"UNIT": "jfx-c-worker.service"}, {"_PID": "32"}, {"JOB_RESULT": "failed"},
               {"JOB_ID": ""}, {"MESSAGE": "Unrelated job output"}):
    assert not check(json.dumps(row | change), unit, marker)
'@
    $null = Invoke-JfxNative 'python.exe' @('-I','-B','-c',$journalTest,(Join-Path $PSScriptRoot 'jfx-common.py'))
    Confirm $true 'journal predicate rejects absent or unrelated observations'

    $pre = Join-Path $JfxHost 'pre'
    $final = Join-Path $JfxHost 'final'
    $null = PhaseFiles $pre 'c1-whole-prepare' $base
    $JfxTrialSnapshots.Add($snapshot)
    $JfxEvidenceState.snapshot = @{ id = $snapshot; boot = $base }
    $JfxEvidenceState.lastGate = $old
    Start-JfxWholeBranch $snapshot
    $lineage = "jfx-whole-$JfxClone"
    $challenge = '{"attempt":"jfx-synthetic","boot":"' + $old + '","intent":"jfx-test-intent","lineage":"' + $lineage + '","purpose":"admit"}'
    $challengeFile = Join-Path $JfxHost 'jfx-challenge.json'
    $proofFile = Join-Path $JfxHost 'jfx-proof.json'
    $ledger = Join-Path $JfxHost 'jfx-ledger.json'
    $key = Join-Path $JfxHost 'jfx-key.json'
    $reserve = Join-Path $JfxHost 'jfx-reserve.json'
    $witness = Join-Path $PSScriptRoot 'jfx-witness.py'
    Write-TestFile $challengeFile ($challenge + "`n")
    $null = Invoke-JfxNative 'python.exe' @($witness,'init',$ledger,$key,$lineage)
    $null = Invoke-JfxNative 'python.exe' @($witness,'reserve',$ledger,$key,$challengeFile,$reserve)
    $sign = @'
import hashlib, hmac, json, pathlib, sys
def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
key = json.loads(pathlib.Path(sys.argv[1]).read_bytes())["key"]
challenge = json.loads(pathlib.Path(sys.argv[2]).read_bytes())
body = {"type": "jfx-guest-admitted", "challenge": challenge, "attempt": challenge["attempt"],
        "db_hashes": {name: "e" * 64 for name in ("o2", "f108", "intent")}}
proof = {"body": body, "mac": hmac.new(bytes.fromhex(key), canonical(body), hashlib.sha256).hexdigest()}
print(canonical(proof).decode())
'@
    $proof = Invoke-JfxNative 'python.exe' @('-I','-B','-c',$sign,$key,$challengeFile)
    Write-TestFile $proofFile ($proof + "`n")
    $null = PhaseFiles $pre 'c1-whole-request' $old @{ 'jfx-challenge.json' = $challenge }
    $adm = PhaseFiles $pre 'c1-whole-admit' $old @{ 'jfx-admission-proof.json' = $proof }
    $prepDir = Join-Path $final 'jfx-evidence'
    $null = New-Item -ItemType Directory -Path $prepDir -Force
    Copy-Item -LiteralPath (Join-Path $pre 'jfx-evidence\jfx-test-c1-whole-prepare') -Destination $prepDir -Recurse
    $prePath = Pack $pre 'retained'
    $preToken = Register-JfxArchive (Read-JfxArchive $prePath) -Final
    Assert-JfxFinalArchive $preToken
    $branch = $JfxEvidenceState.whole
    Reject 'open reservation cannot seal admission archive' { Save-JfxWholeArchive $preToken $proofFile $ledger $key } 'native failed'
    $null = Invoke-JfxNative 'python.exe' @($witness,'close',$ledger,$key,$proofFile)
    Save-JfxWholeArchive $preToken $proofFile $ledger $key
    Confirm ($branch.retained -ceq $preToken -and $branch.proof -ceq (Get-JfxSha $proofFile) -and
        $branch.head -cmatch '^[a-f0-9]{64}$') 'retained archive binds actual signed proof and closed witness head'
    Assert-JfxArchiveFile $preToken ($adm.directory + '/jfx-admission-proof.json') $branch.proof
    Reject 'wrong exact proof hash' { Assert-JfxArchiveFile $preToken ($adm.directory + '/jfx-admission-proof.json') ('c' * 64) } 'mismatch'
    $JfxEvidenceState.restored = $snapshot
    $JfxEvidenceState.restoreVerified = $true
    $JfxEvidenceState.lastGate = $new
    Set-JfxWholeRestoredBoot
    Reject 'pre-rollback archive stale at restore' { Assert-JfxFinalArchive $preToken } 'Stale'
    $restoredChallenge = '{"boot":"' + $new + '","lineage":"' + $lineage + '","purpose":"restore"}'
    $null = PhaseFiles $final 'c1-whole-recover-request' $new @{ 'jfx-challenge.json' = $restoredChallenge }
    $link = @{ lineage = $lineage; admission_boot = $old; restored_boot = $new
        proof_sha256 = $branch.proof; witness_head = $branch.head
        restore_challenge_sha256 = Get-JfxBytesSha ($utf8.GetBytes($restoredChallenge + "`n")) } | ConvertTo-Json -Compress
    $null = PhaseFiles $final 'c1-whole-verify' $new @{ 'jfx-rollback-link.json' = $link }

    $finalPath = Pack $final 'restored'
    $finalToken = Register-JfxArchive (Read-JfxArchive $finalPath) -Final
    Assert-JfxFinalArchive $finalToken
    Confirm ($finalToken -cne $preToken) 'real tar inputs combine both branches, exact proof and witness link'
    Reject 'earlier archive is stale once restored evidence exists' { Assert-JfxFinalArchive $preToken } 'Stale'
    Reject 'retained archive alone cannot provide final coverage' { Register-JfxArchive (Read-JfxArchive $prePath) -Final } 'coverage incomplete'
    $branch.snapshot = $JfxBaseline
    Reject 'wrong snapshot rejected' { Assert-JfxFinalArchive $finalToken } 'snapshot'
    $branch.snapshot = $snapshot
    $saved = $branch.proof
    $branch.proof = 'd' * 64
    Reject 'conflicting retained proof rejected' { Assert-JfxFinalArchive $finalToken } 'proof'
    $branch.proof = $saved
    $branch.restored_boot = $base
    Reject 'wrong branch boot rejected' { Assert-JfxFinalArchive $finalToken } 'boot'
    $branch.restored_boot = $new
    $branch.clone = $JfxBaseline
    Reject 'wrong branch clone rejected' { Assert-JfxFinalArchive $finalToken } 'Clone'
    $branch.clone = $JfxClone

    $dir = Join-Path $final 'jfx-evidence\jfx-test-c1-whole-verify'
    $savedResult = [IO.File]::ReadAllText((Join-Path $dir 'jfx-results.txt'))
    Write-TestFile (Join-Path $dir 'jfx-results.txt') 'changed'
    $badPath = Pack $final 'wrong-member'
    Reject 'corrupt member yields partial coverage' { Register-JfxArchive (Read-JfxArchive $badPath) -Final } 'member inventory|SHA-256'
    Write-TestFile (Join-Path $dir 'jfx-results.txt') $savedResult
    Move-Item -LiteralPath $dir -Destination (Join-Path $JfxHost 'held-verify')
    $badPath = Pack $final 'missing-phase'
    Reject 'missing phase yields partial coverage' { Register-JfxArchive (Read-JfxArchive $badPath) -Final } 'Missing or unverified phase'
    Move-Item -LiteralPath (Join-Path $JfxHost 'held-verify') -Destination $dir
    Copy-Item -LiteralPath (Join-Path $pre 'jfx-evidence\jfx-test-c1-whole-admit') -Destination $prepDir -Recurse
    $badPath = Pack $final 'wrong-branch'
    Reject 'restored archive cannot contain admission phase' { Register-JfxArchive (Read-JfxArchive $badPath) -Final } 'Admission branch present'
    Confirm (@(Get-ChildItem -LiteralPath $JfxHost -Filter '*archive-partial.json').Count -ge 3) 'partial coverage diagnostics retained'
    [IO.File]::AppendAllText($prePath, 'tampered')
    Reject 'changed retained archive blocks teardown and disposal' { Assert-JfxFinalArchive $finalToken } 'archive changed'
    Write-Host "PASS controlled Windows PowerShell 5.1 checks=$($state.checks)"
} finally {
    $resolved = (Get-Item -LiteralPath $JfxHost).FullName
    if ([IO.Path]::GetDirectoryName($resolved) -ceq $PSScriptRoot -and (Split-Path -Leaf $resolved) -cmatch '^jfx-test-[a-f0-9]{32}$') {
        Remove-Item -LiteralPath $resolved -Recurse
    }
}

