# P4-HALT-PRESENT
R reset halt; R write-record "$(R newid)"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-HALT-PRESENT.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-HALT-PRESENT "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-HALT-PRESENT.after"
p4obs P4-HALT-PRESENT "$INV" "$OFF"

# P4-HALT-ABSENT
R reset nohalt; R write-record "$(R newid)"            # [HALT REMOVED]: the helper must recreate it
rcpt "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-HALT-ABSENT.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-HALT-ABSENT "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-HALT-ABSENT.after"
p4obs P4-HALT-ABSENT "$INV" "$OFF"

# P4-F2
R reset halt; R write-record "$(R newid)"              # [HALT RESTORED]
chmod 0600 /etc/jarvis/HALT
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F2.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F2 "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-F2.after"
p4obs P4-F2 "$INV" "$OFF"

# P4-F3
R reset halt; R write-record "$(R newid)"
chmod 0600 /etc/jarvis/HALT; chmod 0600 "$WIT"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F3.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F3 "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-F3.after"
p4obs P4-F3 "$INV" "$OFF"
J readstate | tee "$EV/rows/P4-F3-readstate.json"

# P4-F4 (and P4-ORDER from the same trace)
R reset halt; R write-record "$(R newid)"
chmod 0600 /etc/jarvis/HALT; R witness-foreign; chmod 0640 "$DB"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F4.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F4 "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" "$WIT.quarantine.$INV" > "$EV/rows/P4-F4.after"
p4obs P4-F4 "$INV" "$OFF"

# P4-F4-NOSYNC (strace fault injection: first fsync of the traced helper returns EIO)
R reset halt; R write-record "$(R newid)"
chmod 0600 /etc/jarvis/HALT; R witness-foreign; chmod 0640 "$DB"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F4-NOSYNC.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F4-NOSYNC "$INV" -e inject=fsync:error=EIO:when=1
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" "$WIT.quarantine.$INV" > "$EV/rows/P4-F4-NOSYNC.after"
p4obs P4-F4-NOSYNC "$INV" "$OFF"

R reset halt                                            # [HALT RESTORED]: check "halt_equals_orig": true
