mount --bind /srv/b6p1/m-self /srv/b6p1/m-self
mount --bind /srv/b6p1/m-nest /srv/b6p1/m-nest
mount --make-private /srv/b6p1/m-nest
mount --bind /srv/b6p1/m-nest/store /srv/b6p1/m-nest/store
mount --bind /srv/b6p1/m-src /srv/b6p1/m-diff
mount --bind /srv/b6p1/m-src/inner /srv/b6p1/m-sub
mount --bind /srv/b6p1/m-par /srv/b6p1/m-par/child
mount -t tmpfs -o size=1m,mode=1770,uid=0,gid="$JG" b6tmpfs /srv/b6p1/m-tmpfs
mount -t overlay -o lowerdir=/srv/b6p1/ov/lower,upperdir=/srv/b6p1/ov/upper,workdir=/srv/b6p1/ov/work b6ovl /srv/b6p1/m-ovl
mount --bind /srv/b6p1/m-src /srv/b6p1/m-stack
mount --make-private /srv/b6p1/m-stack
mount --bind /srv/b6p1/m-stack /srv/b6p1/m-stack
mount --bind -o X-mount.idmap=b:0:0:65536 /srv/b6p1/m-idmap /srv/b6p1/m-idmap
mount --bind /srv/b6p1/m-nf /srv/b6p1/m-nf
mount --make-private /srv/b6p1/m-nf
mount --bind /srv/b6p1/m-src /srv/b6p1/m-nf/store
stat -c '%n %U:%G %a' /srv/b6p1/m-tmpfs /srv/b6p1/m-ovl /srv/b6p1/m-idmap
awk '$5 ~ /^\/srv\/b6p1\/m-/ {for (i = 7; $i != "-"; i++); print $5, $4, $3, $(i+1), ($6 ~ /idmapped/ ? "idmapped" : "-")}' /proc/self/mountinfo | tee "$EV/rows/P1-MP-mountinfo.txt"
