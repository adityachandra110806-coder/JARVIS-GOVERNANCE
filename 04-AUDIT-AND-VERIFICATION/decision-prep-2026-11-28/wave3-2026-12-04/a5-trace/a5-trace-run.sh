# A5 trace on the snapshot clone jarvis-a5trace (Council COUNCIL-f092-a5-diagnosis-1204-r1b: RUN TRACE).
# Fixture diagnostics only: scratch trees under ~/a5trace, loopback A5 test, no install, no service changes.
set -u
B=$HOME/a5trace; mkdir -p "$B"; cd "$B"
echo "== host =="; uname -a; nproc; python3 --version; /srv/jarvis/venv/bin/python -m pytest --version
echo "== HALT and units (read-only evidence) =="; ls -l /etc/jarvis/HALT 2>&1; systemctl is-enabled jarvis.service 2>&1; systemctl is-active jarvis.service 2>&1
PY=/srv/jarvis/venv/bin/python
mk() { # name commit
  rm -rf "$B/$1"; mkdir -p "$B/$1"
  git -C "$HOME/JARVIS" -c core.autocrlf=false archive "$2" | tar -x -C "$B/$1"
  echo "tree $1 = $2"
}
mk t-aec1c87 aec1c878fde45c68620283d60f312f44b1f5aeeb
mk t-b04d8be b04d8be0fa7c2ced491087bcffd8b3ceeb6b8f45
rm -rf "$B/t-f107"; cp -a "$HOME/f107/patched" "$B/t-f107"; echo "tree t-f107 = aec1c87 + F-107 D1 patch (copied from ~/f107/patched)"
sha256sum "$HOME/gateb/F-107-D1-PROPOSED.patch"
for t in t-aec1c87 t-b04d8be t-f107; do
  echo "== receipt $t =="; sha256sum "$B/$t/01-CORE-ENGINE/capabilities/cross_device_sync.py" "$B/$t/01-CORE-ENGINE/tests/test_f092_unauth_drain.py"
done
run_block() { # condition
  for t in t-aec1c87 t-b04d8be t-f107; do
    cd "$B/$t/01-CORE-ENGINE"
    echo "== $1 $t traced x50 =="; uptime
    $PY "$HOME/gateb/a5_trace.py" 50 "$1-$t" > "$B/trace-$1-$t.jsonl" 2> "$B/trace-$1-$t.err"
    echo "== $1 $t plain x20 =="
    : > "$B/plain-$1-$t.txt"
    for i in $(seq 1 20); do
      printf 'run %s: ' "$i" >> "$B/plain-$1-$t.txt"
      $PY -m pytest -q -p no:cacheprovider tests/test_f092_unauth_drain.py -k a5_slow_body > "$B/plain-$1-$t-$i.log" 2>&1
      echo "rc=$? $(tail -1 "$B/plain-$1-$t-$i.log")" >> "$B/plain-$1-$t.txt"
    done
    cat /proc/loadavg
  done
}
run_block quiet
echo "== start synthetic load: 2 busy loops (one per vCPU) =="
for i in 1 2; do ( python3 -c 'while True: pass' & echo $! >> "$B/load.pids" ) ; done
sleep 5; cat /proc/loadavg
run_block loaded
kill $(cat "$B/load.pids") 2>/dev/null; rm -f "$B/load.pids"
echo "== done =="; ls -l "$B"/*.jsonl
