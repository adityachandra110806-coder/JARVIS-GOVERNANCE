hostnamectl --static; systemd-detect-virt
test ! -e /srv/jarvis && ! getent passwd jarvis >/dev/null && ! getent group jarvis >/dev/null \
  && ! systemctl cat jarvis.service >/dev/null 2>&1 && echo FRESH || echo NOT-FRESH
