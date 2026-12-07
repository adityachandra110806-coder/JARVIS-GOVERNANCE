tail -n 25 /root/b6m/session.log; echo ---PROCS; pgrep -af 'run.sh|nft|timeout|bash -v'; echo ---RULES; nft list ruleset | head -30
