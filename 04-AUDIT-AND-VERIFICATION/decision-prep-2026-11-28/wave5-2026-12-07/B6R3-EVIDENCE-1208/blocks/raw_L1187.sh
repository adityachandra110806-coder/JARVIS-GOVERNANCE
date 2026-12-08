install -o root -g root -m 0644 /root/b6m/30-b6proof-nosandbox.conf /etc/systemd/system/jarvis.service.d/30-b6proof-nosandbox.conf
systemctl daemon-reload
R verify-units
