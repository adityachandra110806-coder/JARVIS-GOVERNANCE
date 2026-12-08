R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-FOREIGN-BIND.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-FOREIGN-BIND.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-FOREIGN-BIND.journal"
grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-FOREIGN-BIND.journal"
grep -cF '"reason":"unknown trip state (BindingError: rejected mount at /srv/jarvis/data: not an identity self-bind)"' "$EV/rows/P3-SD-FOREIGN-BIND.journal"
R show-state | tee "$EV/rows/P3-SD-FOREIGN-BIND.json"
R stop                                           # verifies the FB variant, then stops
rm /etc/systemd/system/jarvis.service.d/40-b6proof-foreignbind.conf
systemctl daemon-reload
R verify-units                                   # must print plain "UNIT OK"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
