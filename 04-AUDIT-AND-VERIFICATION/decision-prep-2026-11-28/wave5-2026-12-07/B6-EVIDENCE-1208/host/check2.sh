echo "jarvis passwd: $(getent passwd jarvis || echo none)"; echo "jarvis group: $(getent group jarvis || echo none)"
ls -ld /etc/jarvis /srv/jarvis 2>&1
systemctl list-units --all 'jarvis*' --no-pager; systemctl cat jarvis.service >/dev/null 2>&1 && echo UNIT-EXISTS || echo no-unit
awk '$5 ~ /^\/srv/ {print "MOUNT", $5}' /proc/self/mountinfo; echo mounts-checked
nft list table inet b6proof | grep -c 'policy drop'
pgrep -af 'run.sh|bash -v' || echo no-runner
ss -tnp state established '( sport = :22 )'