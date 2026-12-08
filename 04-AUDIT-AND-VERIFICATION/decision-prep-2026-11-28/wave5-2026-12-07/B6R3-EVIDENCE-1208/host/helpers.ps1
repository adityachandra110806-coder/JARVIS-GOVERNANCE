$Global:B6D='D:\jarvis-work\wave5-2026-12-07\b6r3-evidence'
$Global:SSHO='-i D:\jarvis-vm\access\id_ed25519 -o BatchMode=yes -o UserKnownHostsFile=D:\jarvis-vm\access\known_hosts_cleanbase'
function Send-B6File($local,$remote){ cmd /c "scp $SSHO -P 2222 `"$local`" jarvisadmin@127.0.0.1:$remote 2>&1" }
function Invoke-B6User($cmdline,$outname){ $o="$B6D\host\out\$outname.txt"; cmd /c "ssh $SSHO -p 2222 jarvisadmin@127.0.0.1 `"$cmdline`" > `"$o`" 2>&1 < NUL"; Get-Content -Raw -Encoding UTF8 $o }
function Invoke-B6Root($cmdline,$outname){ $o="$B6D\host\out\$outname.txt"; cmd /c "ssh $SSHO -p 2222 jarvisadmin@127.0.0.1 `"sudo -S -p '' $cmdline`" < D:\jarvis-vm\access\vm-password-cleanbase.txt > `"$o`" 2>&1"; Get-Content -Raw -Encoding UTF8 $o }
function Invoke-B6Block($name,$mode){ Send-B6File "$B6D\blocks\$name" "blocks/$name" | Out-Null; Invoke-B6Root "bash /home/jarvisadmin/run.sh $name $mode" $name }
function Show-B6($t){ $o=@(); $skip=$false; foreach($l in $t.Split("`n")){ if($l -like '##### BASH_ENV*'){ $skip=$true; $o+=$l; continue }; if($skip){ if($l -like 'p4obs(){*'){ $skip=$false }; continue }; $o+=$l }; $o -join "`n" }
function Run-B6($name,$mode='env'){ Show-B6 (Invoke-B6Block $name $mode) }