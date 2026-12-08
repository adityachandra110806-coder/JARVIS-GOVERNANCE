python3 -I -m venv /srv/jarvis/venv
chown -hR root:root /srv/jarvis/venv
find /srv/jarvis/venv -type d -exec chmod 0755 {} +
find /srv/jarvis/venv -type f -exec chmod u=rwX,go=rX {} +
/srv/jarvis/venv/bin/python -I -c 'import sys,sqlite3;print(sys.version,sqlite3.sqlite_version)'
readlink -f /srv/jarvis/venv/bin/python
