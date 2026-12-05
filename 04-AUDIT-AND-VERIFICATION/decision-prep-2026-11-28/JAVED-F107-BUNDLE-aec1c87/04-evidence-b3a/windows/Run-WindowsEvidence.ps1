# F-107 B3-a evidence at aec1c87, Windows (Claude, 2026-12-04). NON-INDEPENDENT. Scratch trees only; no git repo, no commit.
$base = 'D:\jarvis-work\f107-b3a-aec1c87'
$out = "$base\windows"; New-Item -ItemType Directory -Force $out | Out-Null
"python: $(python --version 2>&1)  pytest: $(python -m pytest --version 2>&1)  sqlite: $(python -c 'import sqlite3;print(sqlite3.sqlite_version)')" | Out-File -Encoding utf8 "$out\versions.txt"
foreach ($t in 'unpatched', 'patched') {
    Push-Location "$base\$t"
    python -m pytest -q -rs -p no:cacheprovider --basetemp "D:\pytest-tmp\f107-$t" *> "$out\win-$t.txt"
    "exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 "$out\win-$t.txt"
    Pop-Location
}
Push-Location "$base\patched\01-CORE-ENGINE"
foreach ($i in 1..3) {
    python -m pytest -v -p no:cacheprovider --basetemp "D:\pytest-tmp\f107-wo$i" tests/test_f107_writer_order.py *> "$out\win-patched-writer-order-run$i.txt"
    "exit=$LASTEXITCODE" | Out-File -Append -Encoding utf8 "$out\win-patched-writer-order-run$i.txt"
}
Pop-Location
"DONE $(Get-Date -Format s)" | Out-File -Encoding utf8 "$out\DONE.txt"
