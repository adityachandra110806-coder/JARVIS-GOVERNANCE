( set -euo pipefail
# Governance directory: root owns it, jarvis may read, jarvis may NOT write.
sudo mkdir -p /etc/jarvis
sudo chown root:root /etc/jarvis
sudo chmod 755 /etc/jarvis

# Secure the ancestors first; never recursively give /srv/jarvis to jarvis.
sudo install -d -o root -g root -m 0755 /srv /srv/jarvis
stat -c '%U:%G %a %n' / /srv /srv/jarvis
# Expect root:root 755 for all three. STOP on any mismatch (including /).
for d in / /srv /srv/jarvis; do
  if sudo -u jarvis test -w "$d"; then
    echo "STOP: jarvis can write $d" >&2
    exit 1
  fi
done

# Only runtime storage is jarvis-owned. Workspace is created in Stage 3.
sudo install -d -o jarvis -g jarvis -m 0750 /srv/jarvis/data /srv/jarvis/backups

# Start HALTED. HALT is an application gate, not writer quiescence (Stage 12).
# Stage 15 remains blocked by F-093/F-094.
sudo touch /etc/jarvis/HALT
sudo chown root:root /etc/jarvis/HALT
)
sudo -u jarvis rm -f /etc/jarvis/HALT      # must print "Permission denied"
sudo -u jarvis touch /etc/jarvis/TEST      # must print "Permission denied"
chmod 0644 /etc/jarvis/HALT
cp /etc/jarvis/HALT /root/b6m/HALT.orig
stat -c '%n %U:%G %a %s' /etc/jarvis/HALT /root/b6m/HALT.orig
