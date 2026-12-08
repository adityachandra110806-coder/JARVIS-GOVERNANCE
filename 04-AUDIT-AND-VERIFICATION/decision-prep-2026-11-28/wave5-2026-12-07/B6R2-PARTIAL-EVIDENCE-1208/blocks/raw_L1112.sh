R reset nohalt                                   # [HALT REMOVED]
R set-mode exit78
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-EXIT78.cursor"
R start
sleep 25
props | tee "$EV/rows/P3-SD-EXIT78.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-EXIT78.journal"
grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-EXIT78.journal"; grep -c 'Scheduled restart job' "$EV/rows/P3-SD-EXIT78.journal"
R show-state | tee "$EV/rows/P3-MARKER-RECORD.json"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
