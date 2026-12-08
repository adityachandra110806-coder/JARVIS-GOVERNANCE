R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-CLEAN-NS.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-NS-1.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-NS-1.json"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-NS-2.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-NS-2.json"
jrn "$CUR" | tee "$EV/rows/P3-SD-CLEAN-NS.journal"; grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-CLEAN-NS.journal"
R stop                                           # verifies the NS variant, then stops
rm /etc/systemd/system/jarvis.service.d/30-b6proof-nosandbox.conf
systemctl daemon-reload
R verify-units                                   # must print plain "UNIT OK" (runbook sandbox restored)
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
