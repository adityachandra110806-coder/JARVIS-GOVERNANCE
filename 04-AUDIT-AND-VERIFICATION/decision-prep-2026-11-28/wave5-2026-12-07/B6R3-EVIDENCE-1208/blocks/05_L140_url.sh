export PINNED=80c9f5cffd5081e3c153b892594c08546220d861
git clone --no-checkout https://github.com/adityachandra110806-coder/JARVIS.git /root/b6m/src
git -C /root/b6m/src fetch origin fix/b6-killswitch-cp0708
git -C /root/b6m/src checkout --detach "$PINNED"
git -C /root/b6m/src rev-parse HEAD
git -C /root/b6m/src status --porcelain | wc -l
