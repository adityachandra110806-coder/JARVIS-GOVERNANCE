R coord 1 &
row P1-R-REPLACED J p1 P1-R-REPLACED
wait
cat "$EV/coordinator.log"
stat -c '%n %U:%G %a ino=%i' /srv/b6p1/repl /srv/b6p1/repl.old
