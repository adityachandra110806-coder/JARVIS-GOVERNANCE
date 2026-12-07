grep -nE 'setuid|setresuid|setgroups|execve' /root/b6m/strace/P4-F3.strace | head -30; echo ---; grep -c . /root/b6m/strace/P4-F3.strace
