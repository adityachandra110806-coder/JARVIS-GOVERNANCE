install -d -o root -g jarvis -m 0750 /run/b6m
mkfifo -m 0620 /run/b6m/req && chown root:jarvis /run/b6m/req
mkfifo -m 0640 /run/b6m/ack && chown root:jarvis /run/b6m/ack
stat -c '%n %U:%G %a %F' /run/b6m /run/b6m/req /run/b6m/ack
sysctl fs.protected_regular fs.protected_fifos fs.protected_hardlinks fs.protected_symlinks
