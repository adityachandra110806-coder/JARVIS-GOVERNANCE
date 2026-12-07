R reset halt
row P3-RB-ABSENT rbc
R flag RESTART_BLOCK
rcpt "$BLOCK" | tee "$EV/rows/P3-block-receipt.txt"
row P3-RB-PRESENT rbc
chmod 0600 "$BLOCK"                                    # [DESTRUCTIVE]
row P3-RB-BADMODE rbc
rm -f "$BLOCK"                                         # [DESTRUCTIVE]
chmod 0775 /usr/local/libexec/jarvis-safety-maintenance   # [DESTRUCTIVE] weakens a helper: restore on the next lines
row P3-RB-UNPROTECTED-0775 rbc
chmod 0755 /usr/local/libexec/jarvis-safety-maintenance
row P3-RB-UNPROTECTED-0755 rbc
stat -c '%n %U:%G %a' /usr/local/libexec/jarvis-safety-maintenance
