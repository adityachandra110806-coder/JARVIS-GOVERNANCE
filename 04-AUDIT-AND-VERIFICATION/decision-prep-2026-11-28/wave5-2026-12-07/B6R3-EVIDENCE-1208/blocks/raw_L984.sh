JT p2-status-wal p2-status-wal | tee "$EV/rows/P2-WAL.json"
PID=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["pid"])' "$EV/rows/P2-WAL.json")
R strace-opens "$EV/strace/p2-status-wal.strace" "$PID" | tee "$EV/rows/P2-FD-READ.json"
