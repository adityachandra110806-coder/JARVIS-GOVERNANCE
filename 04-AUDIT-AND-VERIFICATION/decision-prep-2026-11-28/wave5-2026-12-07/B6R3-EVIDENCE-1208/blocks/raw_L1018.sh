R reset halt
JT p2-trip p2-trip | tee "$EV/rows/P2-TRIP.json"
PID=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["pid"])' "$EV/rows/P2-TRIP.json")
R strace-opens "$EV/strace/p2-trip.strace" "$PID" | tee "$EV/rows/P2-FD-TRIP.json"
J p2-status | tee "$EV/rows/P2-STATUS-AFTER-TRIP.json"
R reset halt
