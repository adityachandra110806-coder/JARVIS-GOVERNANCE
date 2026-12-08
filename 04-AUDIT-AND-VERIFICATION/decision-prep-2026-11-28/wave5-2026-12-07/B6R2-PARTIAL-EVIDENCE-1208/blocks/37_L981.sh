R reset halt
cp -a "$DB" "$DB.b6repl"
sha256sum "$DB.b6repl" | tee "$EV/rows/P2-REPL-before.sha256"
R coord 2 &
JT p2-sub-trip p2-sub-trip | tee "$EV/rows/P2-SUB-TRIP.json"
wait
sha256sum "$DB.b6repl" | tee "$EV/rows/P2-REPL-after.sha256"
J readstate | tee "$EV/rows/P2-SUB-ORIG-ARMED.json"
