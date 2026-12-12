# REVIEW r7 kit change (VM memory override) -- independent read-only review, 2026-12-12

Scope: D:\jarvis-work\b6r1\vmproof\lib\B6R1-Common.ps1, Invoke-B6R1-CloneA.ps1 and Invoke-B6R1-CloneB-V9.ps1, each compared with its .bak-r7 using `git diff --no-index`, plus a byte-level BOM/CRLF/non-ASCII check. No files changed except this one. No VMs touched.

## SHA-256

| File | SHA-256 |
|---|---|
| lib\B6R1-Common.ps1 (r7) | 9090C68E6E7F89AC241F9EDA29B0AE4F7C8092094AADACFAF7A69B58F42A7B13 |
| lib\B6R1-Common.ps1.bak-r7 | 7481C56335232CE967F23872BF3A52E1C80D028F0B7F1D0DD1F7B38ECD6F9224 (matches the expected 7481c563...) |
| Invoke-B6R1-CloneA.ps1 (r7) | DABA67C829059053332C1051411938B24983B6AE1E1B7606D13E1D39C2BC94CE |
| Invoke-B6R1-CloneA.ps1.bak-r7 | 7B3545474B9C31392099791CCB3F4397CE0342FB7AB54879F05ED6112CBA14B9 |
| Invoke-B6R1-CloneB-V9.ps1 (r7) | 662BB7F3CED9E56773006A2A24B648F541CC7B4DDC0A172C6450795293E17E47 |
| Invoke-B6R1-CloneB-V9.ps1.bak-r7 | 648FE79B2B02CB57BFC08CE54D0A04C2F1810A8DCEBE8AB5E4B967F8F35A74EA |

## (1) Is the diff only this change?

- **Common:** yes, apart from one extra byte-level change. The intended changes are there: line 25 `if (-not (Test-Path variable:script:VmMemoryMB)) { $script:VmMemoryMB = 0 }`, and New-ProofClone lines 294-295 (a comment plus `if ($script:VmMemoryMB -gt 0) { Invoke-VB modifyvm $script:Clone --memory $script:VmMemoryMB | Out-Null; Write-Log ... }`). The modifyvm call comes after the NAT-rule lines and before `startvm`.
  - **Extra change:** the UTF-8 BOM (EF BB BF) was removed from line 1. Both files are pure ASCII (0 non-ASCII bytes after the BOM) and use LF line endings, so Windows PowerShell 5.1 parses them the same way. This has no effect on behaviour, but it is an undeclared byte change, and it is the reason the hash differs by more than the intended lines. It is not blocking. The record should say so.
- **CloneA:** yes. It adds the param line `[ValidateRange(0,8192)][int]$VmMemoryMB = 0,` and `$script:VmMemoryMB = $VmMemoryMB` right after the dot-source. Nothing else changed. The BOM state is the same in both versions (none).
- **CloneB-V9:** yes. It has the same two lines. Nothing else changed.
- **Cosmetic only:** the new param lines have no leading indentation.

## (2) Guards

`Invoke-VB` (Common lines 39-60) applies two guards when `$a[0] -eq 'modifyvm'`:
- the protected-name scan (any argument matching `^jarvis-(gateb2?|cleanbase)$` is refused for a non-read-only verb)
- `Assert-NotForbidden $a[1]`, then a refusal if `$a[1] -ne $script:Clone`

The new call is `modifyvm $script:Clone --memory N`. It therefore goes through both guards and can only ever modify this run's clone. The other arguments (`--memory` and an integer) cannot match a protected name. In DryRun mode the call is only logged. It can never touch jarvis-gateb, jarvis-gateb2 or jarvis-cleanbase.

## (3) Effect on safety and evidence logic

- No safety check, HALT handling, custody, step, or evidence logic was edited. The diff touches no other function.
- **Default value:** `-VmMemoryMB` defaults to 0. Then `-gt 0` is false, the modifyvm is skipped, and nothing extra is logged. The VBoxManage call sequence is exactly the r6 one.
- **Scoping:** the driver's param is already a script-scope variable when Common is dot-sourced. So the Test-Path default in Common is a no-op under the drivers. The explicit `$script:VmMemoryMB = $VmMemoryMB` is redundant but harmless.
- **Ordering:** the override runs inside New-ProofClone, after `$script:cloneCreated = $true` (line 288). If the modifyvm fails, it throws on a clone the run already owns, so the existing cleanup path still applies.

## (4) Can 1536 MB change a result rather than just speed?

I found no step whose pass or fail logic depends on how much RAM the guest has. A repo-wide grep of the drivers, lib and guest scripts for MemTotal, free, memory, oom and ulimit found:
- **g20-f094.sh `MemoryMax=512M`:** an absolute cgroup cap, still well below 1536 MB, so it behaves the same.
- **Wall-clock limits:**
  - pytest `timeout 5400` (g07) and `timeout 7200` (g28)
  - proofclient socket `--timeout` default 10 s
  - SSH ServerAlive 30 s x 6
  - SSH-wait loop 60 x 5 s

Memory pressure can only make these fail (timeout, OOM-kill, non-zero exit). It cannot turn a fail into a pass. So the residual risk is a false FAIL, which is fail-closed. Evidence: the Linux full suite already passed in a 1463 MB guest, and 1536 MB is more than that. No proof step asserts a RAM figure.

**Advisory (not blocking):** ValidateRange allows 1-1023, which would not boot Ubuntu or would OOM. That would make the run fail rather than give a wrong result. A floor of about 1024 would be tidier. The run record should note the value used: Write-Log already records it in the driver log, so evidence readers can see that the guest was not the 2048 MB base.

## VERDICT: PASS

No blocking items. Non-blocking notes:
- The undeclared BOM removal in Common changes bytes only, not parsing.
- The ValidateRange floor could be raised to about 1024.
- Pin the new Common hash 9090c68e... in place of 7481c563... in the kit records.

File: D:\jarvis-work\b6r1\REVIEW-r7-kit.md
