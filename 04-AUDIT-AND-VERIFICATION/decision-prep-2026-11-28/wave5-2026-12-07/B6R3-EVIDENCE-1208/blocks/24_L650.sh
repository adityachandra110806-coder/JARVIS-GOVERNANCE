env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/local/libexec/jarvis-safety-maintenance prepublication /srv/jarvis/safety/jarvis_safety.db "$JU" "$JG" > "$EV/manifest.json"
cat "$EV/manifest.json"
install -o root -g root -m 0644 "$EV/manifest.json" /etc/jarvis/safety-manifest.json
R enroll | tee "$EV/rows/enroll.json"
ls -la /srv/jarvis/safety
cp -a "$DB" "$WIT" "$EV/pristine/"
rcpt /etc/jarvis /etc/jarvis/HALT /etc/jarvis/safety-manifest.json /etc/jarvis/alert-transport /srv/jarvis/safety "$DB" "$WIT" \
  /srv/jarvis/data /var/lib/jarvis-interlock "$RECORD" /usr/local/libexec/jarvis-* | tee "$EV/rows/receipt-installed.txt"
