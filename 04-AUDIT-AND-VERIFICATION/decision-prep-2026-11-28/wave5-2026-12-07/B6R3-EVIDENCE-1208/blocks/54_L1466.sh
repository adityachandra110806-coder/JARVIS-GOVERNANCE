pgrep -af 'b6manual/drv.py' || echo "no driver process"
pgrep -af b6proof-fixture || echo "no fixture process"
systemctl list-units --all 'jarvis*' --no-pager
rm -f /run/b6m/req /run/b6m/ack && rmdir /run/b6m           # [DESTRUCTIVE] only the FIFOs this checklist made
nft list table inet b6proof | grep -c 'policy drop'
