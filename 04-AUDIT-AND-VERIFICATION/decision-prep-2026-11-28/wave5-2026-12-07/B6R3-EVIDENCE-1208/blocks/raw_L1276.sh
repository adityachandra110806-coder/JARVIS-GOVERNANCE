R reset nohalt                                   # [HALT REMOVED]
R set-mode trip
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-DAEMON-TRIP.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-DAEMON-TRIP.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-DAEMON-TRIP.journal"
R unit-trip "$CUR" | tee "$EV/rows/P3-SD-DAEMON-TRIP.json"
J readstate | tee "$EV/rows/P3-SD-DAEMON-TRIP-readstate.json"
R show-state | tee "$EV/rows/P3-SD-DAEMON-TRIP-state.json"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
