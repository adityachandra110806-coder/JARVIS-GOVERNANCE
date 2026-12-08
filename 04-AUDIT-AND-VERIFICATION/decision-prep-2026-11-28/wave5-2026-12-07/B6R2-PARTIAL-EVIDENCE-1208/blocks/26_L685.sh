mkd() { mkdir "$1" && chown "$2" "$1" && chmod "$3" "$1"; }
mkf() { ( set -C; umask 077; printf 'b6proof\n' > "$1" ) && chown "$2" "$1" && chmod "$3" "$1"; }
mkdir -m 0755 /srv/b6p1 && chmod 0755 /srv/b6p1
mkd /srv/b6p1/store root:jarvis 1770
mkf /srv/b6p1/store/ok.w jarvis:jarvis 0640
python3 -I -c 'import sqlite3; c=sqlite3.connect("/srv/b6p1/store/ok.db"); c.execute("CREATE TABLE t (x INTEGER)"); c.execute("INSERT INTO t VALUES (1)"); c.commit(); c.close()'
chown root:jarvis /srv/b6p1/store/ok.db && chmod 0660 /srv/b6p1/store/ok.db
mkf /srv/b6p1/store/baduid.w root:jarvis 0640
mkf /srv/b6p1/store/badgid.w jarvis:root 0640
mkf /srv/b6p1/store/badmode.w jarvis:jarvis 0644
mkf /srv/b6p1/store/aclwide.w jarvis:jarvis 0640
mkf /srv/b6p1/store/aclnarrow.w jarvis:jarvis 0640
setfacl -m u:nobody:rw- /srv/b6p1/store/aclwide.w
setfacl -m u:nobody:r-- /srv/b6p1/store/aclnarrow.w
ln -s ok.w /srv/b6p1/store/link.w
mkf /srv/b6p1/store/hl1.w jarvis:jarvis 0640
ln /srv/b6p1/store/hl1.w /srv/b6p1/store/hl2.w
mkf /srv/b6p1/store/mnt.w jarvis:jarvis 0640
mkd /srv/b6p1/other root:root 0755
mkf /srv/b6p1/other/src.w jarvis:jarvis 0640
mkd /srv/b6p1/d-baduid jarvis:jarvis 1770
mkd /srv/b6p1/d-badgid root:root 1770
mkd /srv/b6p1/d-badmode root:jarvis 0770
mkd /srv/b6p1/d-acl root:jarvis 1770
setfacl -m u:nobody:rwx /srv/b6p1/d-acl
mkd /srv/b6p1/d-wanc root:root 0777
mkd /srv/b6p1/d-wanc/child root:jarvis 1770
ln -s store /srv/b6p1/d-link
mkd /srv/b6p1/d-bind root:root 0755
mkd /srv/b6p1/repl root:jarvis 1770
