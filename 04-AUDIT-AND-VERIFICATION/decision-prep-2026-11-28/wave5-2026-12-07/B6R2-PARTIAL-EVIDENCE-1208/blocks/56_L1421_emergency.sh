install -o root -g root -m 0644 /root/b6m/HALT.orig /etc/jarvis/HALT && cmp /etc/jarvis/HALT /root/b6m/HALT.orig && stat -c '%n %U:%G %a' /etc/jarvis/HALT
