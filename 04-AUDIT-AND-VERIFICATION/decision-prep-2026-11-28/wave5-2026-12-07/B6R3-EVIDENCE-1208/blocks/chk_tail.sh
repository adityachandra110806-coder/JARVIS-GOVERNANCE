tail -n 22 /root/b6m/session.log; echo ---PROCS; pgrep -af 'run.sh|bash -v' || echo no-runner
