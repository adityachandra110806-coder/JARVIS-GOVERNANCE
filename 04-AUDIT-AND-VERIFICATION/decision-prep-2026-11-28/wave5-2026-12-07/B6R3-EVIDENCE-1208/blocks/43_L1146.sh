R reset nohalt                                   # [HALT REMOVED]
R set-mode exit1
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-EXIT1.cursor"
R start
sleep 35
props | tee "$EV/rows/P3-SD-EXIT1.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-EXIT1.journal"
R exit1 "$CUR" | tee "$EV/rows/P3-SD-EXIT1.json"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
