R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-MOUNTINFO.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-MOUNTINFO.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-MOUNTINFO.journal"
R mountinfo "$CUR" | tee "$EV/rows/P3-SD-MOUNTINFO.json"
R stop                                           # verifies the MI variant, then stops
rm /etc/systemd/system/jarvis.service.d/50-b6proof-mountinfo.conf
systemctl daemon-reload
R verify-units                                   # must print plain "UNIT OK"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
