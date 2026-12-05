# A5 repeat (Council COUNCIL-f092-a5-trace-result-1204-r1b): loaded/aec1c87 block only, 50 traced + 20 plain, idle host.
set -u
B=$HOME/a5trace; PY=/srv/jarvis/venv/bin/python
echo "== receipts =="; uname -a; nproc; $PY --version; $PY -m pytest --version; ls -l /etc/jarvis/HALT 2>&1; systemctl is-enabled jarvis.service 2>&1; systemctl is-active jarvis.service 2>&1
cd "$B/t-aec1c87/01-CORE-ENGINE" || exit 1
sha256sum capabilities/cross_device_sync.py tests/test_f092_unauth_drain.py "$HOME/gateb/a5_trace2.py"
echo "== settle 120 s =="; sleep 120; cat /proc/loadavg
echo "== start synthetic load: 2 busy loops =="
for i in 1 2; do ( python3 -c 'while True: pass' & echo $! >> "$B/load2.pids" ); done
sleep 5; cat /proc/loadavg; vmstat 1 3
echo "== traced x50 =="; date +%s.%N
$PY "$HOME/gateb/a5_trace2.py" 50 repeat-loaded-t-aec1c87 > "$B/repeat-trace-loaded-t-aec1c87.jsonl" 2> "$B/repeat-trace.err"
cat /proc/loadavg; vmstat 1 3
echo "== plain x20 =="
: > "$B/repeat-plain-loaded-t-aec1c87.txt"
for i in $(seq 1 20); do
  printf 'run %s: ' "$i" >> "$B/repeat-plain-loaded-t-aec1c87.txt"
  $PY -m pytest -q -p no:cacheprovider tests/test_f092_unauth_drain.py -k a5_slow_body > "$B/repeat-plain-$i.log" 2>&1
  echo "rc=$? $(tail -1 "$B/repeat-plain-$i.log")" >> "$B/repeat-plain-loaded-t-aec1c87.txt"
done
kill $(cat "$B/load2.pids") 2>/dev/null; rm -f "$B/load2.pids"
cat /proc/loadavg; date +%s.%N
echo "== done =="; cat "$B/repeat-plain-loaded-t-aec1c87.txt" | grep -c 'rc=0'
