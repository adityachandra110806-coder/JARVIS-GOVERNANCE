mkdir -m 0700 /root/b6m/tree
git -C /root/b6m/src archive --format=tar "$PINNED" 01-CORE-ENGINE | tar -x -f - -C /root/b6m/tree --no-same-owner
test ! -e /srv/jarvis/app && test ! -L /srv/jarvis/app && echo "app path free"
cp -a /root/b6m/tree/01-CORE-ENGINE /srv/jarvis/app
chown -hR root:root /srv/jarvis/app
find /srv/jarvis/app -type d -exec chmod 0755 {} +
find /srv/jarvis/app -type f -perm /111 -exec chmod 0755 {} +
find /srv/jarvis/app -type f ! -perm /111 -exec chmod 0644 {} +
# Runbook Stage 3: the only writable subtree of the app. Needed by the unit's ReadWritePaths.
install -d -o jarvis -g jarvis -m 0750 /srv/jarvis/app/workspace
stat -c '%n %U:%G %a' /srv/jarvis/app /srv/jarvis/app/core /srv/jarvis/app/core/safety.py /srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups
find /srv/jarvis/app -path /srv/jarvis/app/workspace -prune -o \( ! -user root -o -perm /022 \) -print | head
