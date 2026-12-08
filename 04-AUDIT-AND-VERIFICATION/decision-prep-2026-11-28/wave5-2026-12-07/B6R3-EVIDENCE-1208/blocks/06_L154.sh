{ hostnamectl --static; systemd-detect-virt; uname -r; systemctl --version | head -n 1; python3 -VV
  python3 -I -c 'import sqlite3; print("sqlite", sqlite3.sqlite_version)'; date -u -Is; } 2>&1 | tee /root/b6m/header.txt
