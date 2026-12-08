umount /srv/b6p1/store/mnt.w
umount /srv/b6p1/d-bind
umount /srv/b6p1/m-nf/store
umount /srv/b6p1/m-nf
umount /srv/b6p1/m-nest/store
umount /srv/b6p1/m-nest
umount /srv/b6p1/m-stack
umount /srv/b6p1/m-stack
for m in m-self m-diff m-sub m-par/child m-tmpfs m-ovl m-idmap; do umount "/srv/b6p1/$m"; done
awk '$5 ~ /^\/srv\/b6p1(\/|$)/ {print "LEFTOVER", $5}' /proc/self/mountinfo; echo "mount check done"
