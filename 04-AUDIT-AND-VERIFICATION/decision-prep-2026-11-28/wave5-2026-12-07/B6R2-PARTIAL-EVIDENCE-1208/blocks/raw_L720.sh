stat -c '%n %U:%G %a %F' /srv/b6p1 /srv/b6p1/store /srv/b6p1/store/* /srv/b6p1/other /srv/b6p1/other/src.w \
  /srv/b6p1/d-baduid /srv/b6p1/d-badgid /srv/b6p1/d-badmode /srv/b6p1/d-acl /srv/b6p1/d-wanc /srv/b6p1/d-wanc/child \
  /srv/b6p1/d-link /srv/b6p1/d-bind /srv/b6p1/repl | tee "$EV/rows/P1-fixtures-stat.txt"
stat -c '%n nlink=%h ino=%i' /srv/b6p1/store/hl1.w /srv/b6p1/store/hl2.w
getfacl -p -n /srv/b6p1/store/aclwide.w /srv/b6p1/store/aclnarrow.w /srv/b6p1/d-acl | tee "$EV/rows/P1-fixtures-acl.txt"
