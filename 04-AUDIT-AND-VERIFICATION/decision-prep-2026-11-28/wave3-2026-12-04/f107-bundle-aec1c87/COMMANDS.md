# Commands and exit statuses for every run in this packet (Claude, 2026-12-04; NON-INDEPENDENT)

Provenance: the commands below are copied from the scripts in this folder and, for the two supplemental runs that were typed interactively, from Claude's session transcript (`C:\Users\DELL\.claude\projects\C--Users-DELL-Downloads-jarvis-h0\aeb39753-5080-41e5-9add-bf734bc69569.jsonl`). Each log ends with an `exit=` line where the run wrote one.

## Windows (Windows 11, Python 3.12.10, pytest 9.1.1)

1. Full suites, unpatched and patched, from each tree root, and the writer-order runs: `windows/Run-WindowsEvidence.ps1` (completed `DONE 2026-12-04T02:58:09`, `windows/DONE.txt`). Logs: `win-unpatched.txt`, `win-patched.txt` (both `exit=1`: the failures listed in the cover), `win-patched-writer-order-run{1,2,3}.txt` (each `exit=0`, 32 passed).
2. Supplemental patched full suite from `01-CORE-ENGINE` (typed interactively; exact command from the transcript):

   ```powershell
   Push-Location D:\jarvis-work\f107-b3a-aec1c87\patched\01-CORE-ENGINE
   python -m pytest -q -rs -p no:cacheprovider --basetemp D:\pytest-tmp\f107-patched-engine *> D:\jarvis-work\f107-b3a-aec1c87\windows\win-patched-from-engine.txt
   "exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 D:\jarvis-work\f107-b3a-aec1c87\windows\win-patched-from-engine.txt
   Pop-Location
   ```

   Log: `win-patched-from-engine.txt` (`exit=1`; only the two F-122 Windows XPASS failures).

## Linux (official Gate B VM, Ubuntu 24.04.5, Python 3.12.3, pytest 9.2.0)

`linux/f107-linux-evidence.sh` (inputs and hashes recorded in `linux/inputs.txt`, versions in `linux/versions.txt`). Logs: `linux-unpatched.txt`, `linux-patched.txt` (both `exit=1`: the failures listed in the cover), `linux-patched-writer-order-run{1,2,3}.txt` (each `exit=0`, 32 passed). Note: the script's `.git` probe checks only for a directory at the patched tree root.

## Interpreter trace (Windows, run 2026-12-04 by Claude while building this packet)

```powershell
cd D:\jarvis-work\f107-b3a-aec1c87\unpatched\01-CORE-ENGINE; python -m tools.interpreter_trace . > D:\jarvis-work\f107-b3a-aec1c87\trace-unpatched.txt 2>&1   # exit 0
cd D:\jarvis-work\f107-b3a-aec1c87\patched\01-CORE-ENGINE;   python -m tools.interpreter_trace . > D:\jarvis-work\f107-b3a-aec1c87\trace-patched.txt 2>&1     # exit 0
```

Both reports: 0 CRITICAL, 10 HIGH, 15 total; the two files are byte-identical.

## Not available

No per-test collection diff was produced; the +32 figure comes from aggregate outcome counts (2,088 unpatched and 2,120 patched outcomes per platform, including deselections), which the independent check `R-f107-evidence-verify-1204-r3` confirmed.
