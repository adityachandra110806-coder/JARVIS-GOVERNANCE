install -o root -g root -m 0644 /root/b6m/50-b6proof-mountinfo.conf /etc/systemd/system/jarvis.service.d/50-b6proof-mountinfo.conf
systemctl daemon-reload
R verify-units
