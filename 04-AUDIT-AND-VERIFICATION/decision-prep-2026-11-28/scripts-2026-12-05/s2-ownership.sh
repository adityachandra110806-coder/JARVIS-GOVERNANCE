# RUNBOOK STAGE 2 verbatim (HARDWARE_RUNBOOK.md:96-160)
echo "== STAGE 2 block 1: account =="
( set -euo pipefail
# A service account with no shell and no sudo. JARVIS runs as this.
if ! getent passwd jarvis >/dev/null; then
  # Refuse an orphan/pre-existing group rather than silently reusing its access.
  if getent group jarvis >/dev/null; then
    echo 'STOP: jarvis group exists without the expected account' >&2
    exit 1
  fi
  sudo useradd --system --user-group --create-home \
    --home-dir /home/jarvis --shell /usr/sbin/nologin jarvis
fi
IFS=: read -r account _ uid gid _ account_home account_shell < <(getent passwd jarvis)
sys_uid_max=$(awk '$1 == "SYS_UID_MAX" {print $2}' /etc/login.defs)
sys_uid_max=${sys_uid_max:-999}
if [[ "$account" != jarvis || "$uid" -eq 0 || "$uid" -gt "$sys_uid_max" ||
      "$account_home" != /home/jarvis || "$account_shell" != /usr/sbin/nologin ||
      "$(id -gn jarvis)" != jarvis || "$(id -G jarvis)" != "$gid" ||
      "$(sudo passwd -S jarvis | awk '{print $2}')" != L ]]; then
  echo 'STOP: incompatible jarvis account; review it, do not silently alter it' >&2
  exit 1
fi
)
echo "block1-exit=$?"
echo "== manual review gate: sudo -l -U jarvis =="
sudo -l -U jarvis; echo "sudo-l-exit=$?"
echo "== STAGE 2 block 2: directories + HALT =="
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
echo "block2-exit=$?"
echo "== STAGE 2 verify: jarvis cannot clear its own halt =="
sudo -u jarvis rm -f /etc/jarvis/HALT;  echo "rm-HALT-exit=$?"
sudo -u jarvis touch /etc/jarvis/TEST;  echo "touch-TEST-exit=$?"
ls -l /etc/jarvis/
