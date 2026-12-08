cat > /root/b6m/env.sh <<'EOF'
export PINNED=80c9f5cffd5081e3c153b892594c08546220d861
export JU=$(id -u jarvis) JG=$(id -g jarvis)
export PY=/srv/jarvis/venv/bin/python DRV=/usr/local/lib/b6manual/drv.py EV=/root/b6m
export DB=/srv/jarvis/safety/jarvis_safety.db WIT=/srv/jarvis/safety/jarvis_safety.db.witness
export RECORD=/var/lib/jarvis-interlock/last-invocation BLOCK=/etc/jarvis/RESTART_BLOCK
export ALERTS=/var/log/b6proof-alerts.jsonl
cd /   # same working directory as the kit's runs
# Root route of the driver, system python (the kit's root orchestrator interpreter).
R()  { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3 -I -B "$DRV" "$@"; }
# Root route of the driver, venv python (the kit's root driver interpreter, P1 root probes).
RV() { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 "$PY" -I -B "$DRV" "$@"; }
# [AS JARVIS]: jarvis UID and primary GID, supplementary groups cleared, no capabilities.
J()  { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 setpriv --reuid="$JU" --regid="$JG" --clear-groups -- "$PY" -I -B "$DRV" "$@"; }
# [AS JARVIS] under strace, P2 trace set (kit drv(trace=...)).
JT() { local name=$1; shift; strace -f -yy -tt -o "$EV/strace/$name.strace" -e trace=open,openat,close,dup,dup2,dup3,fcntl \
       env -i PATH=/usr/bin:/bin LANG=C.UTF-8 setpriv --reuid="$JU" --regid="$JG" --clear-groups -- "$PY" -I -B "$DRV" "$@"; }
# One check row: prints a header, runs the command, saves output and exit code.
row() { local id=$1; shift; echo "===== $id $(date -Is)"; "$@" 2>&1 | tee -a "$EV/rows/$id.txt"; local rc=${PIPESTATUS[0]}; echo "rc=$rc" | tee -a "$EV/rows/$id.txt"; }
# Receipts (kit receipt()).
rcpt() { stat -c '%n|%F|%U:%G|%u:%g|%a|ino=%i|nlink=%h|dev=%d' "$@" 2>&1; getfacl -p -n "$@" 2>&1; }
cur()  { journalctl -n 1 --show-cursor -o cat --no-pager | sed -n 's/^-- cursor: //p'; }
jrn()  { sleep 2; journalctl --after-cursor "$1" -u jarvis.service -u jarvis-halt-alert@jarvis.service.service -o short-precise --no-pager; }
props(){ systemctl show jarvis.service -p ActiveState,SubState,Result,NRestarts,ExecMainStatus,ExecMainCode,InvocationID; }
settle_unit() { for i in $(seq 60); do s=$(systemctl show -p ActiveState --value jarvis.service); case "$s" in inactive|failed) echo "settled: $s"; return 0;; esac; sleep 2; done; echo "NOT SETTLED after 120 s"; }
rbc()  { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/local/libexec/jarvis-restart-block-check; }
dc()   { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 INVOCATION_ID="$1" /usr/local/libexec/jarvis-death-check; }
# P4: death-check as root under strace (kit p4_case trace set); extra strace args (inject) go before env.
p4run(){ local id=$1 inv=$2; shift 2; strace -f -yy -tt -o "$EV/strace/$id.strace" \
         -e trace=execve,openat,newfstatat,statx,rename,renameat,renameat2,fsync,unlinkat,setuid,setresuid,setgroups "$@" \
         env -i PATH=/usr/bin:/bin LANG=C.UTF-8 INVOCATION_ID="$inv" /usr/local/libexec/jarvis-death-check 2> "$EV/rows/$id.err"
         local rc=$?; echo "$rc" > "$EV/rows/$id.rc"; echo "rc=$rc"; cat "$EV/rows/$id.err"; }
p4obs(){ R p4-observe "$EV/strace/$1.strace" "$EV/rows/$1.err" "$(cat "$EV/rows/$1.rc")" "$2" "$3" | tee "$EV/rows/$1.json"; }
EOF
. /root/b6m/env.sh
echo "JU=$JU JG=$JG"
