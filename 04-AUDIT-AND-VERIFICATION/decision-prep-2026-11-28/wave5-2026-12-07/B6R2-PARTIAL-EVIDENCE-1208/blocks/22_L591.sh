row S2-ARTIFACTS bash -c '
chk() { got=$(git -C /root/b6m/src hash-object --no-filters "$1"); own=$(stat -c "%u:%g" "$1"); if [ "$got" = "$2" ] && [ "$own" = "0:0" ] && [ -f "$1" ] && [ ! -L "$1" ]; then echo "OK $1"; else echo "DIFFER $1 $got $own"; fi; }
while read -r rel blob; do chk "/srv/jarvis/app/$rel" "$blob"; done < /root/b6m/pins.txt
for n in jarvis-safety-maintenance jarvis-restart-block-check jarvis-death-check; do chk "/usr/local/libexec/$n" "$(awk -v r="deploy/cp0708/$n" "\$1==r{print \$2}" /root/b6m/pins.txt)"; done
chk /etc/systemd/system/jarvis.service.d/10-cp0708-interlock.conf b7804a35584fe632135c3a81e16c718327a7cb76
chk /etc/systemd/system/jarvis-halt-alert@.service 0ee3dd645f3d0613232b466fc18dae019de17679'
