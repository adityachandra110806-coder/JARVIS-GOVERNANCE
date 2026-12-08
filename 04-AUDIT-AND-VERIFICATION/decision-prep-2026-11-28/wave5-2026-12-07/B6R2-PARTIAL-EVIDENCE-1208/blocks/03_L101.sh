for p in /root /srv /etc /etc/systemd/system /usr/local /var/lib /var/log; do
  printf '%s real=%s mount=%s\n' "$p" "$(realpath "$p")" "$(findmnt -n -o TARGET,FSTYPE --target "$p" | tr -s ' ')"
done
findmnt -n -o FSTYPE /run
findmnt -rn -o TARGET,FSTYPE | awk '$2 ~ /^(vboxsf|nfs|nfs4|cifs|smb3|smbfs|9p|virtiofs|sshfs|davfs|ceph|glusterfs)$/ || ($2 ~ /^fuse/ && $2 != "fusectl") {print "FORBIDDEN", $0}'
findmnt -rn -o TARGET | grep -E '^/(root|srv|etc/jarvis|etc/systemd/system|usr/local|var/lib/jarvis-interlock|var/log/b6proof-alerts\.jsonl|run/b6m)(/|$)' || echo "no nested mounts"
awk '$5 == "/" {print "root-field", $4}' /proc/self/mountinfo
