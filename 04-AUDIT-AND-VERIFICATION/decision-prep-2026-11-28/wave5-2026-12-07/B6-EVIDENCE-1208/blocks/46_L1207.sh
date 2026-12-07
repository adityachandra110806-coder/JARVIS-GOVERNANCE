exit                                  # ends the `script` recording shell; you are back in the root shell
sha256sum /root/b6m/session.log | tee /root/b6m/session.log.sha256
# Local alert records and the boot journal (required by the Council draft-exit condition; as the kit's finalize()).
cp -a /var/log/b6proof-alerts.jsonl /root/b6m/alerts.jsonl
journalctl -b -u jarvis.service -u 'jarvis-halt-alert@*' -o short-precise --no-pager > /root/b6m/journal-boot.txt
tar -C /root --exclude=b6m/src --exclude=b6m/tree -czf /root/b6m-evidence.tar.gz b6m
sha256sum /root/b6m-evidence.tar.gz
install -o "$SUDO_USER" -m 0644 /root/b6m-evidence.tar.gz "/home/$SUDO_USER/b6m-evidence.tar.gz"
