S=/srv/jarvis/app/deploy/cp0708
install -d -o root -g root -m 0755 /usr/local/libexec
for n in jarvis-safety-maintenance jarvis-restart-block-check jarvis-death-check; do
  install -o root -g root -m 0755 "$S/$n" "/usr/local/libexec/$n"; done
install -d -o root -g root -m 0755 /etc/systemd/system/jarvis.service.d
install -o root -g root -m 0644 "$S/10-cp0708-interlock.conf" /etc/systemd/system/jarvis.service.d/10-cp0708-interlock.conf
install -o root -g root -m 0644 "$S/jarvis-halt-alert@.service" /etc/systemd/system/jarvis-halt-alert@.service
