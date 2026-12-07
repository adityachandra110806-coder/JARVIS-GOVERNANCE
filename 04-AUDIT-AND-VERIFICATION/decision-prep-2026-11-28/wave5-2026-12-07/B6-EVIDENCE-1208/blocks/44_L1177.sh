R reset halt
row FINAL-HALT bash -c 'cmp /etc/jarvis/HALT /root/b6m/HALT.orig && echo SAME-BYTES; stat -c "%n %U:%G %a %F" /etc/jarvis/HALT'
row FINAL-DAEMON bash -c 'echo "is-enabled=[$(systemctl is-enabled jarvis.service)] is-active=[$(systemctl is-active jarvis.service)]"'
row FINAL-MOUNTS awk '$5=="/"{r++} $5 ~ /^\/srv\/b6p1(\/|$)/ {print "LEFTOVER", $5} END {print "root_mount_rows=" r+0}' /proc/self/mountinfo
