R reset halt
R set-mode exit78
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-HALTREFUSE.cursor"
R start
sleep 25
jrn "$CUR" | tee "$EV/rows/P3-SD-HALTREFUSE.journal"
grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-HALTREFUSE.journal"; grep -c JARVIS-HALT-REFUSAL "$EV/rows/P3-SD-HALTREFUSE.journal"
