mkd() { mkdir "$1" && chown "$2" "$1" && chmod "$3" "$1"; }
mkf() { ( set -C; umask 077; printf 'b6proof\n' > "$1" ) && chown "$2" "$1" && chmod "$3" "$1"; }
mkd /srv/b6p1/m-src root:jarvis 1770
mkd /srv/b6p1/m-src/inner root:jarvis 1770
for d in m-self m-diff m-sub m-tmpfs m-ovl m-stack m-idmap; do mkd "/srv/b6p1/$d" root:jarvis 1770; done
mkd /srv/b6p1/m-par root:root 0755
mkd /srv/b6p1/m-par/child root:jarvis 1770
mkd /srv/b6p1/m-nest root:root 0755
mkd /srv/b6p1/m-nest/store root:jarvis 1770
mkd /srv/b6p1/m-nf root:root 0755
mkd /srv/b6p1/m-nf/store root:jarvis 1770
mkd /srv/b6p1/ov root:root 0755
mkd /srv/b6p1/ov/lower root:root 0755
mkd /srv/b6p1/ov/upper root:jarvis 1770
mkd /srv/b6p1/ov/work root:root 0700
mkf /srv/b6p1/mi-malformed root:root 0644
mkf /srv/b6p1/mi-unreadable root:root 0600
stat -c '%n %U:%G %a %F' /srv/b6p1/m-* /srv/b6p1/m-src/inner /srv/b6p1/m-par/child /srv/b6p1/m-nest/store \
  /srv/b6p1/m-nf/store /srv/b6p1/ov /srv/b6p1/ov/* /srv/b6p1/mi-* | tee "$EV/rows/P1-MP-fixtures-stat.txt"
