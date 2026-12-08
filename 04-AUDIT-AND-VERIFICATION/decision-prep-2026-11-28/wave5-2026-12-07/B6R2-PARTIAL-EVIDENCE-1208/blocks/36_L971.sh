R reset halt
cp -a "$DB" "$DB.b6repl"
R coord 2 &
JT p2-sub-status p2-sub-status | tee "$EV/rows/P2-SUB-STATUS.json"
wait
