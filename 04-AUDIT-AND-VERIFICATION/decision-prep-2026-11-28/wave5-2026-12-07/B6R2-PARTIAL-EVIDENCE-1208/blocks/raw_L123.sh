sudo -i
umask 022
mkdir -m 0700 /root/b6m /root/b6m/strace /root/b6m/pristine /root/b6m/rows
script -f /root/b6m/session.log
