R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-CLEAN.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-1.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-1.json"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-2.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-2.json"
jrn "$CUR" | tee "$EV/rows/P3-SD-CLEAN.journal"; grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-CLEAN.journal"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
