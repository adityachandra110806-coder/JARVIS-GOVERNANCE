mount --bind /srv/b6p1/other/src.w /srv/b6p1/store/mnt.w
mount --bind /srv/b6p1/store /srv/b6p1/d-bind
findmnt -n -o TARGET,SOURCE,FSTYPE /srv/b6p1/store/mnt.w
findmnt -n -o TARGET,SOURCE,FSTYPE /srv/b6p1/d-bind
awk '$5 ~ /^\/srv\/b6p1(\/|$)/ {print $5}' /proc/self/mountinfo
