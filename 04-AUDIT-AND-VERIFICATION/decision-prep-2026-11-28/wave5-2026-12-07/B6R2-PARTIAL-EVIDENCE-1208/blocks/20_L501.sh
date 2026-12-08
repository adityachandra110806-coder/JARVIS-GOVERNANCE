cat > /root/b6m/b6proof-fixture <<'EOF'
#!/bin/sh
# B6PROOF FIXTURE (disposable VM only). Stands in for the unresolved G5 daemon entry point.
mode=$(cat /etc/b6proof-mode)
echo "B6PROOF-FIXTURE-RUN mode=$mode invocation=$INVOCATION_ID uid=$(id -u) gid=$(id -g)"
case "$mode" in
  exit78) exit 78 ;;
  exit1) exit 1 ;;
  clean) cd /srv/jarvis/app && exec env PYTHONPATH=/srv/jarvis/app /srv/jarvis/venv/bin/python -B tests/_cp0708_service_worker.py clean ;;
  trip) cd /srv/jarvis/app && exec env PYTHONPATH=/srv/jarvis/app /srv/jarvis/venv/bin/python -B tests/_cp0708_service_worker.py trip ;;
  *) exit 2 ;;
esac
EOF
cat > /root/b6m/20-b6proof-fixture.conf <<'EOF'
# B6PROOF FIXTURE (disposable VM only): the main process is a fixture, never the daemon.
[Unit]
StartLimitIntervalSec=600
StartLimitBurst=3

[Service]
ExecStart=
ExecStart=/usr/local/libexec/b6proof-fixture
EOF
cat > /root/b6m/alert-transport <<'EOF'
#!/bin/sh
# B6PROOF FIXTURE: local recording stub, NOT the reviewed off-host alert transport.
cat >> /var/log/b6proof-alerts.jsonl
EOF
cat > /root/b6m/30-b6proof-nosandbox.conf <<'EOF'
# B6PROOF FIXTURE (P3-SD-CLEAN-NS only): removes the runbook's ProtectSystem/ReadWritePaths mounts.
[Service]
ProtectSystem=no
ReadWritePaths=
EOF
cat > /root/b6m/40-b6proof-foreignbind.conf <<'EOF'
# B6PROOF FIXTURE (P3-SD-FOREIGN-BIND only): binds a different directory onto /srv/jarvis/data.
[Service]
BindPaths=/srv/b6p1/foreign:/srv/jarvis/data:norbind
EOF
cat > /root/b6m/50-b6proof-mountinfo.conf <<'EOF'
# B6PROOF FIXTURE (P3-SD-MOUNTINFO only): prints the mount table seen by a privileged (+) ExecStartPre.
[Service]
ExecStartPre=+/usr/bin/cat /proc/self/mountinfo
EOF
sha256sum /root/b6m/b6proof-fixture /root/b6m/20-b6proof-fixture.conf /root/b6m/alert-transport /root/b6m/30-b6proof-nosandbox.conf \
  /root/b6m/40-b6proof-foreignbind.conf /root/b6m/50-b6proof-mountinfo.conf
