umount /srv/b6p1/store/mnt.w
umount /srv/b6p1/d-bind
awk '$5 ~ /^\/srv\/b6p1(\/|$)/ {print "LEFTOVER", $5}' /proc/self/mountinfo; echo "mount check done"
