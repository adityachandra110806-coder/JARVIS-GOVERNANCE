install -o root -g root -m 0755 /root/b6m/b6proof-fixture /usr/local/libexec/b6proof-fixture
printf 'exit78\n' > /root/b6m/mode && install -o root -g root -m 0644 /root/b6m/mode /etc/b6proof-mode
install -o root -g root -m 0644 /root/b6m/20-b6proof-fixture.conf /etc/systemd/system/jarvis.service.d/20-b6proof-fixture.conf
install -o root -g root -m 0700 /root/b6m/alert-transport /etc/jarvis/alert-transport
install -o root -g root -m 0600 /dev/null /var/log/b6proof-alerts.jsonl
test ! -e /srv/jarvis/safety && install -d -o root -g jarvis -m 1770 /srv/jarvis/safety
chown root:jarvis /srv/jarvis/data && chmod 1770 /srv/jarvis/data
install -d -o root -g root -m 0700 /var/lib/jarvis-interlock
printf 'RELEASED\n' > /root/b6m/released && install -o root -g root -m 0600 /root/b6m/released /var/lib/jarvis-interlock/last-invocation
stat -c '%n %U:%G %a %F' /usr/local/libexec /usr/local/libexec/jarvis-* /usr/local/libexec/b6proof-fixture \
  /etc/systemd/system/jarvis.service.d/* /etc/systemd/system/jarvis-halt-alert@.service /etc/b6proof-mode \
  /etc/jarvis/alert-transport /var/log/b6proof-alerts.jsonl /srv/jarvis/safety /srv/jarvis/data \
  /var/lib/jarvis-interlock /var/lib/jarvis-interlock/last-invocation
