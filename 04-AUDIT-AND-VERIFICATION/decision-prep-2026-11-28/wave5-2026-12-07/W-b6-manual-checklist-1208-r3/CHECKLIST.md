# B6 KillSwitch (CP-07/08) manual proof checklist: P1, P2, P3, P4 on a disposable Ubuntu 24.04 VM

Version: r3, 2026-12-08. Status: DRAFT for the Council delta review, which is required before the
re-run. Nothing in this revision has been run. r3 revises r2 (2026-12-08; run once on 2026-12-08 on a
fresh linked clone and stopped at the Section 5.1 mount-policy fixture check, no row executed) only
in Section 5.1; Section 14 lists that change. r2 revised r1 (2026-12-06; run once on 2026-12-07:
66 PASS / 8 FAIL) as required by Council ruling COUNCIL-b6-sandbox-fix-scope-1208-r1, section 4.
Section 13 lists every change from r1.

## 0. Header

| Item | Value |
|---|---|
| Purpose | Run the B6 KillSwitch systemd and permission proofs for PR #49 by hand, with a written checklist in place of the parked scripted proof kit, which failed three independent safety reviews (r1, r2, r3) |
| Code under test | branch `fix/b6-killswitch-cp0708`, commit **`80c9f5cffd5081e3c153b892594c08546220d861`** (pinned; every step checks it). This is the PR #49 head after the option B + ACL fix; the reviewed delta is `9a65035..80c9f5c` |
| Scope | **P1, P2, P3 and P4: all 89 required check IDs**: the 74 IDs of the kit's PASS/FAIL table plus 15 IDs added by the Council ruling (12 P1 mount-policy rows `P1-MP-*`, `P3-SD-MOUNTINFO`, `P3-SD-DAEMON-TRIP`, `P3-SD-FOREIGN-BIND`). By set: 6 setup (S0-S2), 40 P1, 13 P2, 20 P3, 7 P4, 3 FINAL. Plus the six explicit `NOT_TESTED` labels (B0-B3 ceremony, off-host alerts, HP-only release, G5, B4, migration and restore), which are labels and never passes |
| Draft-exit rule | The Council rulings require **every required row to PASS (all 89)** for PR #49 to leave draft, with genuine candidate failures recorded as failures. This checklist covers exactly those 89 rows. The other draft-exit conditions (a verified archive and a complete header, which this checklist produces; Windows and Linux full suites on this exact commit; the clean-clone interpreter trace; an independent security review of the fix delta; second-person review; owner acceptance of the evidence) are outside this checklist |
| Predicted FAILs | **None.** r1's four predicted FAILs (P1-R-ACL-NARROW, P1-R-DIR-ACL, P3-SD-CLEAN-1, P3-SD-CLEAN-2) are now expected to PASS: commit 80c9f5c refuses POSIX ACLs and accepts systemd's identity self-binds. Record what you observe. Any FAIL is recorded with the exact observation |
| Where it runs | **A disposable Ubuntu 24.04 VM created only for this run: a fresh install, or a linked clone of a clean base VM that has never run JARVIS (1.1). Never on any other machine.** No real data, no other workloads, no production credentials. Section 2 has a mandatory freshness check that stops on a machine that was ever used for JARVIS |
| Estimated time | About 4 hours: preconditions 30 min, setup 40 min, P1 45 min, P2 25 min, P3 70 min, P4 25 min, final checks and evidence 20 min |

**Verdict rule (from the kit).** The run passes only if all 89 IDs are PASS. Any FAIL, any row
you could not execute ("NOT EXECUTED"), or any ambiguous observation fails the run. Each FAIL
row records the exact observation. NOT_TESTED rows are labels, not passes.

**Markers used below.**

- `[ROOT]`: the command runs in the root shell (Section 3 opens it).
- `[AS JARVIS]`: the command runs as the `jarvis` UID and primary GID with supplementary groups
  cleared and no capabilities, through `setpriv --reuid --regid --clear-groups` (the same as
  `sudo setpriv ...` from a non-root shell).
- `[DESTRUCTIVE]`: the step deletes, renames, mounts or changes protection on something. Each one
  is safe only on the disposable VM.
- `[HALT REMOVED]` / `[HALT RESTORED]`: the step removes or restores `/etc/jarvis/HALT`. HALT is
  removed only where the kit removes it, and the next step restores it and verifies it.
- `[STOP RULE]`: if the stated condition fails, stop where the rule says. Do not improvise.

**General rules.**

1. Run commands exactly as written, in order. Copy-paste them over SSH (Section 1.3).
2. If a command prints an unexpected error, traceback or `driver_error`, record the row as FAIL
   with the output. Do not retry to get a better result. The only allowed re-run is after an
   operator typo, and you note it in the evidence table.
3. Never run `systemctl start`, `stop`, `restart`, `reset-failed`, `enable` or `daemon-reexec` on
   `jarvis.service` by hand. Use only `R start`, `R stop` and `R reset ...`, which re-verify the
   effective unit configuration first every time and refuse if it differs.
4. If any `R ...` command prints `UNIT ALLOWLIST FAILED`: stop the checklist. Do not start, stop or
   reset any unit afterwards. Run only the emergency HALT restore in Section 9.0, then go to
   Section 9.3 (evidence). If something is still running, power the VM off from the hypervisor.
5. If the VM is powered off, crashes or is rebooted part-way, the run is void. Do not resume on the
   same VM. Record what you have.

---

## 1. Preconditions (before any JARVIS step)

### 1.1 The VM

| # | Requirement | How to check (in the hypervisor UI or on the VM) | Expected |
|---|---|---|---|
| 1 | Either (a) a fresh Ubuntu 24.04 LTS server install made for this run, or (b) a linked clone, made for this run, of a clean base VM that has never run JARVIS or held other real data. Never a clone of any other machine | (a) Your own record of the install. (b) In the hypervisor, read the description of the base VM's snapshot that the clone was linked from (VirtualBox: `VBoxManage snapshot <base-vm> list --details`), and check that the clone's disk is a differencing image whose parent belongs to that snapshot (VirtualBox: the disk listed by `VBoxManage showvminfo <clone-vm>`, then `VBoxManage showmediuminfo <disk>` shows its parent) | (a) Yes. (b) The snapshot description states a clean Ubuntu 24.04 install, taken before any JARVIS step, and that JARVIS was never installed or run on the base; the clone's disk parent is that snapshot. If the description is missing or says anything else, do not use the clone |
| 2 | **Snapshot taken first**, right after the OS install or the clone, named for example `pre-b6-manual` | Hypervisor snapshot list of this VM | Exactly one snapshot of this VM, taken before any step below |
| 3 | One network adapter, NAT, with exactly one port forward: host `127.0.0.1:2222` -> guest `22` (loopback-only on the host) | Hypervisor network settings | Adapter 1 NAT; adapters 2+ disabled; one rule |
| 4 | No shared folders, no clipboard or drag-and-drop, no USB devices or filters, no serial or parallel ports, no remote display server | Hypervisor settings | All absent or disabled |
| 5 | At least 2 GB RAM, 2 vCPU, 20 GB disk | Hypervisor settings | Yes |
| 6 | Python 3.12 is the system python | `python3 -VV` on the VM | `Python 3.12.x` |

### 1.2 Packages (the only step that uses the network besides the code fetch)

As your normal admin user on the VM console:

```bash
sudo apt-get update
sudo apt-get install -y openssh-server acl strace python3.12-venv git nftables
command -v strace setfacl getfacl setpriv git findmnt mount umount systemctl journalctl install nft sha256sum script
```

Expected: the last command prints 14 paths, one per tool. **[STOP RULE]** If any tool is missing, stop.

### 1.3 Work over SSH

From your workstation: `ssh -p 2222 <vm-user>@127.0.0.1`. All later commands are pasted into this
SSH session. The egress block in Section 3.3 keeps this session working (established traffic is
allowed) and blocks new outbound connections from the VM.

---

## 2. Freshness and target checks (no writes yet)

```bash
hostnamectl --static; systemd-detect-virt
test ! -e /srv/jarvis && ! getent passwd jarvis >/dev/null && ! getent group jarvis >/dev/null \
  && ! systemctl cat jarvis.service >/dev/null 2>&1 && echo FRESH || echo NOT-FRESH
```

Expected: the hostname you gave this VM; a virtualization type (for example `oracle`, `kvm`,
`vmware`), never `none`; then `FRESH`. **[STOP RULE]** On `none` or `NOT-FRESH`, stop: this is
not a disposable fresh VM.

Write-target checks (translated from the kit's `path_problems`):

```bash
for p in /root /srv /etc /etc/systemd/system /usr/local /var/lib /var/log; do
  printf '%s real=%s mount=%s\n' "$p" "$(realpath "$p")" "$(findmnt -n -o TARGET,FSTYPE --target "$p" | tr -s ' ')"
done
findmnt -n -o FSTYPE /run
findmnt -rn -o TARGET,FSTYPE | awk '$2 ~ /^(vboxsf|nfs|nfs4|cifs|smb3|smbfs|9p|virtiofs|sshfs|davfs|ceph|glusterfs)$/ || ($2 ~ /^fuse/ && $2 != "fusectl") {print "FORBIDDEN", $0}'
findmnt -rn -o TARGET | grep -E '^/(root|srv|etc/jarvis|etc/systemd/system|usr/local|var/lib/jarvis-interlock|var/log/b6proof-alerts\.jsonl|run/b6m)(/|$)' || echo "no nested mounts"
awk '$5 == "/" {print "root-field", $4}' /proc/self/mountinfo
```

Expected: every line shows `real=` equal to the path and `mount=/ ext4` (or `/ xfs`; r2 no longer
accepts `/ btrfs`, because the fix refuses btrfs subvolume roots, an accepted limitation of the
ruling); `/run` prints `tmpfs`; no `FORBIDDEN` line; then `no nested mounts`; last line exactly
`root-field /`.
**[STOP RULE]** Any difference: stop.

---

## 3. Session start

### 3.1 Root shell, evidence directory, session log `[ROOT]`

```bash
sudo -i
umask 022
mkdir -m 0700 /root/b6m /root/b6m/strace /root/b6m/pristine /root/b6m/rows
script -f /root/b6m/session.log
```

`script` starts a new root shell that records everything to `/root/b6m/session.log`. Stay in it
until Section 9.3. If you have to re-enter it, run `script -a -f /root/b6m/session.log` and source
`/root/b6m/env.sh` again (Section 3.5).

### 3.2 Fetch the exact commit (network still on) `[ROOT]`

`<REPO_URL>` is the HTTPS clone URL of the repository that hosts PR #49.

```bash
export PINNED=80c9f5cffd5081e3c153b892594c08546220d861
git clone --no-checkout <REPO_URL> /root/b6m/src
git -C /root/b6m/src fetch origin fix/b6-killswitch-cp0708
git -C /root/b6m/src checkout --detach "$PINNED"
git -C /root/b6m/src rev-parse HEAD
git -C /root/b6m/src status --porcelain | wc -l
```

Expected: `rev-parse HEAD` prints exactly `80c9f5cffd5081e3c153b892594c08546220d861`; the status
count is `0`. **[STOP RULE]** Anything else: stop.

### 3.2a Run header capture `[ROOT]`

```bash
{ hostnamectl --static; systemd-detect-virt; uname -r; systemctl --version | head -n 1; python3 -VV
  python3 -I -c 'import sqlite3; print("sqlite", sqlite3.sqlite_version)'; date -u -Is; } 2>&1 | tee /root/b6m/header.txt
```

Expected: seven lines: the hostname, the virtualization type, the kernel release, the first line of
`systemctl --version` (for example `systemd 255 (255.4-1ubuntu8...)`), `Python 3.12.x ...`, the SQLite
version and the UTC start time. Copy them into the run header (Section 11). `header.txt` is part of
the evidence archive.

### 3.3 Block outbound traffic (the kit's egress rule set, verbatim) `[ROOT]`

```bash
nft -f - <<'EOF'
table inet b6proof {
  chain out {
    type filter hook output priority 0; policy drop;
    oif "lo" accept
    ct state established,related accept
  }
}
EOF
nft list table inet b6proof
timeout 5 bash -c 'exec 3<>/dev/tcp/1.1.1.1/443' 2>/dev/null && echo REACHABLE || echo BLOCKED
```

Expected: the listing contains `policy drop;`, and the last line prints `BLOCKED`.
**[STOP RULE]** `REACHABLE` or no `policy drop`: stop. From here on the VM makes no new outbound
connection. This rule set lasts until power-off.

### 3.4 The `jarvis` account and Stage 2 layout (runbook Stage 2, verbatim) `[ROOT]`

These blocks come unchanged from `HARDWARE_RUNBOOK.md` Stage 2 at the pinned commit. The `sudo`
inside them is harmless in a root shell.

```bash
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
sudo -l -U jarvis
```

Expected: no `STOP:` line; `sudo -l -U jarvis` reports that jarvis may not run sudo.

```bash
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
```

Expected: `root:root 755` for `/`, `/srv`, `/srv/jarvis`; both `sudo -u jarvis` commands print
`Permission denied`; HALT `root:root 644 0` (empty). `HALT.orig` is the saved original HALT; every
HALT restore below writes these bytes back. **[STOP RULE]** If either jarvis command succeeds, stop.

### 3.5 Session helpers `[ROOT]`

```bash
cat > /root/b6m/env.sh <<'EOF'
export PINNED=80c9f5cffd5081e3c153b892594c08546220d861
export JU=$(id -u jarvis) JG=$(id -g jarvis)
export PY=/srv/jarvis/venv/bin/python DRV=/usr/local/lib/b6manual/drv.py EV=/root/b6m
export DB=/srv/jarvis/safety/jarvis_safety.db WIT=/srv/jarvis/safety/jarvis_safety.db.witness
export RECORD=/var/lib/jarvis-interlock/last-invocation BLOCK=/etc/jarvis/RESTART_BLOCK
export ALERTS=/var/log/b6proof-alerts.jsonl
cd /   # same working directory as the kit's runs
# Root route of the driver, system python (the kit's root orchestrator interpreter).
R()  { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/bin/python3 -I -B "$DRV" "$@"; }
# Root route of the driver, venv python (the kit's root driver interpreter, P1 root probes).
RV() { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 "$PY" -I -B "$DRV" "$@"; }
# [AS JARVIS]: jarvis UID and primary GID, supplementary groups cleared, no capabilities.
J()  { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 setpriv --reuid="$JU" --regid="$JG" --clear-groups -- "$PY" -I -B "$DRV" "$@"; }
# [AS JARVIS] under strace, P2 trace set (kit drv(trace=...)).
JT() { local name=$1; shift; strace -f -yy -tt -o "$EV/strace/$name.strace" -e trace=open,openat,close,dup,dup2,dup3,fcntl \
       env -i PATH=/usr/bin:/bin LANG=C.UTF-8 setpriv --reuid="$JU" --regid="$JG" --clear-groups -- "$PY" -I -B "$DRV" "$@"; }
# One check row: prints a header, runs the command, saves output and exit code.
row() { local id=$1; shift; echo "===== $id $(date -Is)"; "$@" 2>&1 | tee -a "$EV/rows/$id.txt"; local rc=${PIPESTATUS[0]}; echo "rc=$rc" | tee -a "$EV/rows/$id.txt"; }
# Receipts (kit receipt()).
rcpt() { stat -c '%n|%F|%U:%G|%u:%g|%a|ino=%i|nlink=%h|dev=%d' "$@" 2>&1; getfacl -p -n "$@" 2>&1; }
cur()  { journalctl -n 1 --show-cursor -o cat --no-pager | sed -n 's/^-- cursor: //p'; }
jrn()  { sleep 2; journalctl --after-cursor "$1" -u jarvis.service -u jarvis-halt-alert@jarvis.service.service -o short-precise --no-pager; }
props(){ systemctl show jarvis.service -p ActiveState,SubState,Result,NRestarts,ExecMainStatus,ExecMainCode,InvocationID; }
settle_unit() { for i in $(seq 60); do s=$(systemctl show -p ActiveState --value jarvis.service); case "$s" in inactive|failed) echo "settled: $s"; return 0;; esac; sleep 2; done; echo "NOT SETTLED after 120 s"; }
rbc()  { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/local/libexec/jarvis-restart-block-check; }
dc()   { env -i PATH=/usr/bin:/bin LANG=C.UTF-8 INVOCATION_ID="$1" /usr/local/libexec/jarvis-death-check; }
# P4: death-check as root under strace (kit p4_case trace set); extra strace args (inject) go before env.
p4run(){ local id=$1 inv=$2; shift 2; strace -f -yy -tt -o "$EV/strace/$id.strace" \
         -e trace=execve,openat,newfstatat,statx,rename,renameat,renameat2,fsync,unlinkat,setuid,setresuid,setgroups "$@" \
         env -i PATH=/usr/bin:/bin LANG=C.UTF-8 INVOCATION_ID="$inv" /usr/local/libexec/jarvis-death-check 2> "$EV/rows/$id.err"
         local rc=$?; echo "$rc" > "$EV/rows/$id.rc"; echo "rc=$rc"; cat "$EV/rows/$id.err"; }
p4obs(){ R p4-observe "$EV/strace/$1.strace" "$EV/rows/$1.err" "$(cat "$EV/rows/$1.rc")" "$2" "$3" | tee "$EV/rows/$1.json"; }
EOF
. /root/b6m/env.sh
echo "JU=$JU JG=$JG"
```

Expected: `JU=<uid> JG=<gid>`, both non-zero and at most `SYS_UID_MAX` (usually 999).

### 3.6 Install the driver (Appendix A) `[ROOT]`

Paste the whole Appendix A block now. It writes `/root/b6m/drv.py`. Then:

```bash
install -d -o root -g root -m 0755 /usr/local/lib/b6manual
install -o root -g root -m 0644 /root/b6m/drv.py /usr/local/lib/b6manual/drv.py
sha256sum /usr/local/lib/b6manual/drv.py
python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read()); print("parse ok")' /usr/local/lib/b6manual/drv.py
```

Expected: SHA-256 **`78ac06ff8718e25f79e3660ca02699608673f117c13be91b0947c796a65a8cf4`**, then
`parse ok`. **[STOP RULE]** A different hash means the paste changed the bytes: delete the file,
paste again. Do not run a driver whose hash differs.

The driver is a transcription of the kit's guest-side drivers, coordinator, effective-unit check,
reset, enrollment and evidence parsers. It has no authentication of its own: you are the
authority, on a disposable VM. Never copy it to another machine.

### 3.7 Rename coordinator FIFOs (kit `/run/b6proof` FIFOs, renamed `/run/b6m`) `[ROOT]`

```bash
install -d -o root -g jarvis -m 0750 /run/b6m
mkfifo -m 0620 /run/b6m/req && chown root:jarvis /run/b6m/req
mkfifo -m 0640 /run/b6m/ack && chown root:jarvis /run/b6m/ack
stat -c '%n %U:%G %a %F' /run/b6m /run/b6m/req /run/b6m/ack
sysctl fs.protected_regular fs.protected_fifos fs.protected_hardlinks fs.protected_symlinks
```

Expected: `/run/b6m root:jarvis 750 directory`, `/run/b6m/req root:jarvis 620 fifo`,
`/run/b6m/ack root:jarvis 640 fifo`. Record the four sysctl values (environment receipt).

---

## 4. Setup: S0, S1, S2 (6 IDs)

### 4.1 Install the code `[ROOT]` `[DESTRUCTIVE]`

Kit setup: `git archive` of `01-CORE-ENGINE` at the pinned commit becomes `/srv/jarvis/app`,
root:root, directories 0755, files 0644 or 0755.

```bash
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
```

Expected: `app path free`; `/srv/jarvis/app root:root 755`, `core root:root 755`,
`core/safety.py root:root 644`, `workspace jarvis:jarvis 750`, `data jarvis:jarvis 750`,
`backups jarvis:jarvis 750`; the `find` prints nothing.

### 4.2 Python environment (runbook Stage 4, without pip installs) `[ROOT]`

The code under test uses only the standard library, so the venv gets no packages and the VM
stays offline.

```bash
python3 -I -m venv /srv/jarvis/venv
chown -hR root:root /srv/jarvis/venv
find /srv/jarvis/venv -type d -exec chmod 0755 {} +
find /srv/jarvis/venv -type f -exec chmod u=rwX,go=rX {} +
/srv/jarvis/venv/bin/python -I -c 'import sys,sqlite3;print(sys.version,sqlite3.sqlite_version)'
readlink -f /srv/jarvis/venv/bin/python
```

Expected: `3.12.x ...` and an SQLite version; the interpreter resolves to `/usr/bin/python3.12`.

### 4.3 Environment file and unit (runbook Stage 5 and Stage 9, verbatim) `[ROOT]`

```bash
cat > /etc/jarvis/jarvis.env <<'EOF'
JARVIS_HOME=/srv/jarvis
JARVIS_APP=/srv/jarvis/app
JARVIS_WORKSPACE=/srv/jarvis/app/workspace
JARVIS_DATA=/srv/jarvis/data

JARVIS_HALT_FILE=/etc/jarvis/HALT
JARVIS_SAFETY_DB=/srv/jarvis/data/jarvis_safety.db
JARVIS_AUTONOMY_DB=/srv/jarvis/data/jarvis_autonomy.db
JARVIS_AUDIT_DB=/srv/jarvis/data/jarvis_audit.db

# Recovery: empty means nothing is auto-recoverable. Leave empty until Stage 13.
JARVIS_AUTORECOVER_SERVICES=
JARVIS_BLAST_WIDTH=2
JARVIS_BLAST_TOTAL=4

# Planner: deterministic until the evaluation harness exists.
JARVIS_PLANNER_PROVIDER=deterministic

PYTHONDONTWRITEBYTECODE=1
PYTHONUNBUFFERED=1
EOF
chown root:root /etc/jarvis/jarvis.env && chmod 644 /etc/jarvis/jarvis.env

cat > /etc/systemd/system/jarvis.service <<'EOF'
[Unit]
Description=JARVIS
After=network-online.target

[Service]
Type=simple
User=jarvis
Group=jarvis
EnvironmentFile=/etc/jarvis/jarvis.env
WorkingDirectory=/srv/jarvis/app

# Refuse to start if the halt file is present. Belt to the code's braces.
# The message and exit status 3 make the refusal attributable (Stage 13, test 1).
ExecStartPre=/bin/sh -c 'if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; exit 3; fi'
ExecStart=/srv/jarvis/venv/bin/python -m main

Restart=on-failure
RestartSec=10

# --- OS-level confinement. These do the enforcing, not the Python. ---
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true
RestrictSUIDSGID=true
LockPersonality=true
CapabilityBoundingSet=
MemoryMax=4G
CPUQuota=200%
TasksMax=256

[Install]
WantedBy=multi-user.target
EOF
chown root:root /etc/systemd/system/jarvis.service && chmod 0644 /etc/systemd/system/jarvis.service
systemctl daemon-reload
```

Do not enable or start the unit. Nothing in this checklist enables it. The `ReadWritePaths=` line is
the runbook Stage 9 line at the pinned commit: it now also lists `/srv/jarvis/safety` and
`/var/lib/jarvis-interlock` (Council ruling, section 2).

### 4.4 S0-DAEMON-DISABLED `[ROOT]`

```bash
row S0-DAEMON-DISABLED bash -c 'echo "is-enabled=[$(systemctl is-enabled jarvis.service)] is-active=[$(systemctl is-active jarvis.service)]"; for p in / /usr /usr/local; do stat -c "%n %u %a" $p; done; stat -c "%n %F %U:%G %a" /etc/jarvis/HALT'
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| S0-DAEMON-DISABLED | `is-enabled=[disabled]` exactly (not `enabled-runtime`, not empty) and `is-active=[inactive]` or `[failed]`. `/`, `/usr`, `/usr/local` owned by uid 0 with no group/other write. HALT a regular (empty) file root:root 644 | [ ] PASS [ ] FAIL |

**[STOP RULE]** FAIL: stop the checklist. Do not start, stop or reset any unit. Go to Section 9.3.

### 4.5 S1-COMMIT and S1-LF `[ROOT]`

```bash
cat > /root/b6m/pins.txt <<'EOF'
core/bootstrap.py 0142e4ab95985b19d8ede9619150b1e1c08f67d3
core/safety.py a9e8e5c1f3209672944179c7fa2a3b250ceb7a8b
core/safety_binding.py 103195aeabcb64bc8283d1f2b06d764dc867596f
deploy/cp0708/10-cp0708-interlock.conf b7804a35584fe632135c3a81e16c718327a7cb76
deploy/cp0708/README.md 881a5b64ee8595ac77cce5ad0ac34f890161409b
deploy/cp0708/jarvis-death-check 713041b5a13af3238b0f1b7e0319f23f3b4b6483
deploy/cp0708/jarvis-halt-alert@.service 0ee3dd645f3d0613232b466fc18dae019de17679
deploy/cp0708/jarvis-restart-block-check 0be9d8a7b8e3e6ed7035974db12bbfe70012c5c1
deploy/cp0708/jarvis-safety-maintenance f2cf6249ae19046e4051308aff978fbaf1735610
tests/_cp0708_service_worker.py 03918c9e3309efd503a627acfd90174be92a3a8a
EOF
row S1-COMMIT bash -c 'git -C /root/b6m/src rev-parse --verify "$PINNED^{commit}"; while read -r rel blob; do got=$(git -C /root/b6m/src rev-parse "$PINNED:01-CORE-ENGINE/$rel"); [ "$got" = "$blob" ] && echo "OK $rel" || echo "MISMATCH $rel $got"; done < /root/b6m/pins.txt'
row S1-LF python3 -I -c 'import pathlib; d=pathlib.Path("/srv/jarvis/app/deploy/cp0708"); bad=[n for n in ("jarvis-safety-maintenance","jarvis-restart-block-check","jarvis-death-check") if not (d/n).read_bytes().startswith(b"#!/usr/bin/python3 -I\n")]+[p.name for p in d.iterdir() if b"\r" in p.read_bytes()]; print(bad or "all LF")'
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| S1-COMMIT | First line `80c9f5cffd5081e3c153b892594c08546220d861`; ten `OK` lines; no `MISMATCH` | [ ] PASS [ ] FAIL |
| S1-LF | `all LF` | [ ] PASS [ ] FAIL |

**[STOP RULE]** Either FAIL: stop (no unit operations). Go to Section 9.3.

### 4.6 Install the draft artifacts and fixtures (kit "What the guest changes") `[ROOT]` `[DESTRUCTIVE]`

From the commit, as `deploy/cp0708/README.md` describes:

```bash
S=/srv/jarvis/app/deploy/cp0708
install -d -o root -g root -m 0755 /usr/local/libexec
for n in jarvis-safety-maintenance jarvis-restart-block-check jarvis-death-check; do
  install -o root -g root -m 0755 "$S/$n" "/usr/local/libexec/$n"; done
install -d -o root -g root -m 0755 /etc/systemd/system/jarvis.service.d
install -o root -g root -m 0644 "$S/10-cp0708-interlock.conf" /etc/systemd/system/jarvis.service.d/10-cp0708-interlock.conf
install -o root -g root -m 0644 "$S/jarvis-halt-alert@.service" /etc/systemd/system/jarvis-halt-alert@.service
```

Kit fixtures (labelled fixtures, not reviewed artifacts; bytes as the kit defines them, except the
`trip)` line r2 adds to `b6proof-fixture` for P3-SD-DAEMON-TRIP, and the two r2 drop-ins `40-...`
for P3-SD-FOREIGN-BIND and `50-...` for P3-SD-MOUNTINFO):

```bash
cat > /root/b6m/b6proof-fixture <<'EOF'
#!/bin/sh
# B6PROOF FIXTURE (disposable VM only). Stands in for the unresolved G5 daemon entry point.
mode=$(cat /etc/b6proof-mode)
echo "B6PROOF-FIXTURE-RUN mode=$mode invocation=$INVOCATION_ID uid=$(id -u) gid=$(id -g)"
case "$mode" in
  exit78) exit 78 ;;
  exit1) exit 1 ;;
  clean) cd /srv/jarvis/app && exec env PYTHONPATH=/srv/jarvis/app /srv/jarvis/venv/bin/python -B tests/_cp0708_service_worker.py clean ;;
  trip) cd /srv/jarvis/app && exec env PYTHONPATH=/srv/jarvis/app /srv/jarvis/venv/bin/python -B tests/_cp0708_service_worker.py trip ;;
  *) exit 2 ;;
esac
EOF
cat > /root/b6m/20-b6proof-fixture.conf <<'EOF'
# B6PROOF FIXTURE (disposable VM only): the main process is a fixture, never the daemon.
[Unit]
StartLimitIntervalSec=600
StartLimitBurst=3

[Service]
ExecStart=
ExecStart=/usr/local/libexec/b6proof-fixture
EOF
cat > /root/b6m/alert-transport <<'EOF'
#!/bin/sh
# B6PROOF FIXTURE: local recording stub, NOT the reviewed off-host alert transport.
cat >> /var/log/b6proof-alerts.jsonl
EOF
cat > /root/b6m/30-b6proof-nosandbox.conf <<'EOF'
# B6PROOF FIXTURE (P3-SD-CLEAN-NS only): removes the runbook's ProtectSystem/ReadWritePaths mounts.
[Service]
ProtectSystem=no
ReadWritePaths=
EOF
cat > /root/b6m/40-b6proof-foreignbind.conf <<'EOF'
# B6PROOF FIXTURE (P3-SD-FOREIGN-BIND only): binds a different directory onto /srv/jarvis/data.
[Service]
BindPaths=/srv/b6p1/foreign:/srv/jarvis/data:norbind
EOF
cat > /root/b6m/50-b6proof-mountinfo.conf <<'EOF'
# B6PROOF FIXTURE (P3-SD-MOUNTINFO only): prints the mount table seen by a privileged (+) ExecStartPre.
[Service]
ExecStartPre=+/usr/bin/cat /proc/self/mountinfo
EOF
sha256sum /root/b6m/b6proof-fixture /root/b6m/20-b6proof-fixture.conf /root/b6m/alert-transport /root/b6m/30-b6proof-nosandbox.conf \
  /root/b6m/40-b6proof-foreignbind.conf /root/b6m/50-b6proof-mountinfo.conf
```

Expected hashes (the kit's byte constants for `20-...`, `alert-transport` and `30-...`; recomputed in
r2 for `b6proof-fixture` and the two r2 drop-ins):

```
dd71fe682a72b134ddadc52412578d100a7e6ae6bceee7da870080a2684e5c5b  /root/b6m/b6proof-fixture
881cb53c0dd228b411c8faa7920aaa1f2a13570eabf2fa5fecd1acc970e70c88  /root/b6m/20-b6proof-fixture.conf
c23e78933d8e45bc2bf6aa43a6ac893d75fd69d7af67087874a1f52820af7685  /root/b6m/alert-transport
36b14027b4f6181b9fd80057d51aeb75c076977fb4879a25eb0b65f29148b3e2  /root/b6m/30-b6proof-nosandbox.conf
ce91d8775ea431993fa9ee936552021aa219f78427515e18bcfe8d1543cd5256  /root/b6m/40-b6proof-foreignbind.conf
c95575f4a22cb78ed8c40ac520679d30935ee83caffc4023c8c35d40278e6511  /root/b6m/50-b6proof-mountinfo.conf
```

**[STOP RULE]** Any difference: re-paste that file. Do not continue with a differing fixture.
The no-sandbox, mount-table and foreign-bind drop-ins are only staged here. Each is installed in P3
(Sections 7.5, 7.6 and 7.8), one at a time, and removed there.

```bash
install -o root -g root -m 0755 /root/b6m/b6proof-fixture /usr/local/libexec/b6proof-fixture
printf 'exit78\n' > /root/b6m/mode && install -o root -g root -m 0644 /root/b6m/mode /etc/b6proof-mode
install -o root -g root -m 0644 /root/b6m/20-b6proof-fixture.conf /etc/systemd/system/jarvis.service.d/20-b6proof-fixture.conf
install -o root -g root -m 0700 /root/b6m/alert-transport /etc/jarvis/alert-transport
install -o root -g root -m 0600 /dev/null /var/log/b6proof-alerts.jsonl
test ! -e /srv/jarvis/safety && install -d -o root -g jarvis -m 1770 /srv/jarvis/safety
chown root:jarvis /srv/jarvis/data && chmod 1770 /srv/jarvis/data
install -d -o root -g root -m 0700 /var/lib/jarvis-interlock
printf 'RELEASED\n' > /root/b6m/released && install -o root -g root -m 0600 /root/b6m/released /var/lib/jarvis-interlock/last-invocation
stat -c '%n %U:%G %a %F' /usr/local/libexec /usr/local/libexec/jarvis-* /usr/local/libexec/b6proof-fixture \
  /etc/systemd/system/jarvis.service.d/* /etc/systemd/system/jarvis-halt-alert@.service /etc/b6proof-mode \
  /etc/jarvis/alert-transport /var/log/b6proof-alerts.jsonl /srv/jarvis/safety /srv/jarvis/data \
  /var/lib/jarvis-interlock /var/lib/jarvis-interlock/last-invocation
```

Expected: libexec directory and every helper and the fixture `root:root 755`; both drop-ins, the
alert unit and `/etc/b6proof-mode` `root:root 644`; `alert-transport root:root 700`; alerts log
`root:root 600 regular empty file`; `/srv/jarvis/safety root:jarvis 1770 directory`;
`/srv/jarvis/data root:jarvis 1770 directory` (the draft's marker-directory policy, replacing
Stage 2's jarvis:jarvis 0750); `/var/lib/jarvis-interlock root:root 700`; `last-invocation
root:root 600`.

### 4.7 S2-ARTIFACTS `[ROOT]`

```bash
row S2-ARTIFACTS bash -c '
chk() { got=$(git -C /root/b6m/src hash-object --no-filters "$1"); own=$(stat -c "%u:%g" "$1"); if [ "$got" = "$2" ] && [ "$own" = "0:0" ] && [ -f "$1" ] && [ ! -L "$1" ]; then echo "OK $1"; else echo "DIFFER $1 $got $own"; fi; }
while read -r rel blob; do chk "/srv/jarvis/app/$rel" "$blob"; done < /root/b6m/pins.txt
for n in jarvis-safety-maintenance jarvis-restart-block-check jarvis-death-check; do chk "/usr/local/libexec/$n" "$(awk -v r="deploy/cp0708/$n" "\$1==r{print \$2}" /root/b6m/pins.txt)"; done
chk /etc/systemd/system/jarvis.service.d/10-cp0708-interlock.conf b7804a35584fe632135c3a81e16c718327a7cb76
chk /etc/systemd/system/jarvis-halt-alert@.service 0ee3dd645f3d0613232b466fc18dae019de17679'
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| S2-ARTIFACTS | 15 `OK` lines (10 app files, 3 helpers, drop-in, alert unit); no `DIFFER` | [ ] PASS [ ] FAIL |

**[STOP RULE]** FAIL: stop (no unit operations). Go to Section 9.3.

### 4.8 S2-UNIT: verify the effective configuration BEFORE anything starts `[ROOT]`

```bash
systemctl daemon-reload
systemctl cat jarvis.service jarvis-halt-alert@.service | tee "$EV/rows/S2-UNIT-cat.txt"
systemctl show jarvis.service -p User,Group,Restart,RestartUSec,RestartPreventExitStatus,StartLimitBurst,StartLimitIntervalUSec,OnFailure,ProtectSystem,ReadWritePaths,UnitFileState,NoNewPrivileges,CapabilityBoundingSet | tee "$EV/rows/S2-UNIT-show.txt"
systemctl show jarvis.service -p ExecStart,ExecStartPre | tee -a "$EV/rows/S2-UNIT-show.txt"
systemctl show jarvis-halt-alert@jarvis.service.service -p Type,TimeoutStartUSec,ExecStart,Restart | tee -a "$EV/rows/S2-UNIT-show.txt"
row S2-UNIT R verify-units
```

Expected `systemctl cat`: exactly three files for `jarvis.service`, in order: the Section 4.3 unit
text, `10-cp0708-interlock.conf` (draft header, `OnFailure=jarvis-halt-alert@%n.service`,
`Restart=on-failure`, `RestartPreventExitStatus=78`, two `ExecStartPre=+...` lines), and
`20-b6proof-fixture.conf`; then the alert template (`Type=oneshot`,
`ExecStart=/usr/local/libexec/jarvis-death-check --alert`, `TimeoutStartSec=180s`). No other
drop-in directory or file may appear (for example under `/run/systemd/` or `/usr/lib/systemd/`).

Expected `systemctl show` lines (any order): `User=jarvis`, `Group=jarvis`, `Restart=on-failure`,
`RestartUSec=10s`, `RestartPreventExitStatus=78`, `StartLimitBurst=3`,
`StartLimitIntervalUSec=10min`, `OnFailure=jarvis-halt-alert@jarvis.service.service`,
`ProtectSystem=strict`, `ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock`
(r2: the effective list includes the safety store and the interlock record directory),
`UnitFileState=disabled`, `NoNewPrivileges=yes`, `CapabilityBoundingSet=` (empty).
`ExecStart=` holds exactly one `{ path=/usr/local/libexec/b6proof-fixture ; argv[]=/usr/local/libexec/b6proof-fixture ; ... }`
entry (no `-m main`). `ExecStartPre=` holds exactly three entries in this order: `/bin/sh -c if test -f /etc/jarvis/HALT; ... exit 3; fi`,
`/usr/local/libexec/jarvis-restart-block-check`, `/usr/local/libexec/jarvis-death-check`. Alert
instance: `Type=oneshot`, `TimeoutStartUSec=3min`, `Restart=no`, ExecStart `jarvis-death-check --alert`.

| ID | Expected | PASS/FAIL |
|---|---|---|
| S2-UNIT | `R verify-units` prints exactly `UNIT OK` (no `DIFF` lines), AND the human reading of `cat`/`show` above matches every stated expectation | [ ] PASS [ ] FAIL |

`R verify-units` compares the kit's full `EXPECT_UNIT` allowlist (credentials, restart settings,
OnFailure, empty ExecCondition/ExecStartPost/ExecReload/ExecStop/ExecStopPost/OnSuccess, runbook
sandbox including the r2 `ReadWritePaths`, UnitFileState) plus `Environment`, `RestartForceExitStatus`,
`SuccessExitStatus` and (r2) `BindPaths` empty, the exact fixture ExecStart, the exact ordered ExecStartPre argv and flags, and the alert
instance. **[STOP RULE] A FAIL stops the run, and no unit is ever started, stopped or reset.**
Go to Section 9.3.

### 4.9 Manifest and enrollment `[ROOT]` `[DESTRUCTIVE]`

```bash
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 /usr/local/libexec/jarvis-safety-maintenance prepublication /srv/jarvis/safety/jarvis_safety.db "$JU" "$JG" > "$EV/manifest.json"
cat "$EV/manifest.json"
install -o root -g root -m 0644 "$EV/manifest.json" /etc/jarvis/safety-manifest.json
R enroll | tee "$EV/rows/enroll.json"
ls -la /srv/jarvis/safety
cp -a "$DB" "$WIT" "$EV/pristine/"
rcpt /etc/jarvis /etc/jarvis/HALT /etc/jarvis/safety-manifest.json /etc/jarvis/alert-transport /srv/jarvis/safety "$DB" "$WIT" \
  /srv/jarvis/data /var/lib/jarvis-interlock "$RECORD" /usr/local/libexec/jarvis-* | tee "$EV/rows/receipt-installed.txt"
```

Expected: the manifest is one line
`{"protocol_version":1,"installation_id":"<32 hex>","db":"/srv/jarvis/safety/jarvis_safety.db","witness":"/srv/jarvis/safety/jarvis_safety.db.witness","halt":"/etc/jarvis/HALT","daemon_uid":<JU>,"store_gid":<JG>,"mount_policy":"same-as-root-or-identity-self-bind"}`
(r2: the new exact policy value the maintenance helper prepublishes);
`R enroll` prints `{"db": [1, "ACTIVE", "ARMED"], "witness": {... "epoch": 1, "state": "ARMED"}, "manifest_sha256": "..."}`;
the store holds exactly `jarvis_safety.db` (root:jarvis 0660) and `jarvis_safety.db.witness`
(jarvis:jarvis 0640), no `-wal`, `-shm` or `-journal`; `/etc/jarvis/RESTART_BLOCK` is absent
(enrollment removes it). **[STOP RULE]** Any enrollment error: record S2-ENROLLED as FAIL and stop.

### 4.10 S2-ENROLLED `[AS JARVIS]`

```bash
row S2-ENROLLED J readstate
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| S2-ENROLLED | `"creds": [[JU,JU,JU],[JG,JG,JG],[]]`, `"db": [1, "ACTIVE", "ARMED"]`, `"witness"` with `"epoch": 1` and `"state": "ARMED"` | [ ] PASS [ ] FAIL |

**[STOP RULE]** If `db` is not `[1, "ACTIVE", "ARMED"]`, stop.

---

## 5. P1: real descriptor and path checks under jarvis credentials (40 IDs)

### 5.1 Build the P1 fixtures `[ROOT]` `[DESTRUCTIVE]` (kit `p1()`, exact owners and modes)

```bash
mkd() { mkdir "$1" && chown "$2" "$1" && chmod "$3" "$1"; }
mkf() { ( set -C; umask 077; printf 'b6proof\n' > "$1" ) && chown "$2" "$1" && chmod "$3" "$1"; }
mkdir -m 0755 /srv/b6p1 && chmod 0755 /srv/b6p1
mkd /srv/b6p1/store root:jarvis 1770
mkf /srv/b6p1/store/ok.w jarvis:jarvis 0640
python3 -I -c 'import sqlite3; c=sqlite3.connect("/srv/b6p1/store/ok.db"); c.execute("CREATE TABLE t (x INTEGER)"); c.execute("INSERT INTO t VALUES (1)"); c.commit(); c.close()'
chown root:jarvis /srv/b6p1/store/ok.db && chmod 0660 /srv/b6p1/store/ok.db
mkf /srv/b6p1/store/baduid.w root:jarvis 0640
mkf /srv/b6p1/store/badgid.w jarvis:root 0640
mkf /srv/b6p1/store/badmode.w jarvis:jarvis 0644
mkf /srv/b6p1/store/aclwide.w jarvis:jarvis 0640
mkf /srv/b6p1/store/aclnarrow.w jarvis:jarvis 0640
setfacl -m u:nobody:rw- /srv/b6p1/store/aclwide.w
setfacl -m u:nobody:r-- /srv/b6p1/store/aclnarrow.w
ln -s ok.w /srv/b6p1/store/link.w
mkf /srv/b6p1/store/hl1.w jarvis:jarvis 0640
ln /srv/b6p1/store/hl1.w /srv/b6p1/store/hl2.w
mkf /srv/b6p1/store/mnt.w jarvis:jarvis 0640
mkd /srv/b6p1/other root:root 0755
mkf /srv/b6p1/other/src.w jarvis:jarvis 0640
mkd /srv/b6p1/d-baduid jarvis:jarvis 1770
mkd /srv/b6p1/d-badgid root:root 1770
mkd /srv/b6p1/d-badmode root:jarvis 0770
mkd /srv/b6p1/d-acl root:jarvis 1770
setfacl -m u:nobody:rwx /srv/b6p1/d-acl
mkd /srv/b6p1/d-wanc root:root 0777
mkd /srv/b6p1/d-wanc/child root:jarvis 1770
ln -s store /srv/b6p1/d-link
mkd /srv/b6p1/d-bind root:root 0755
mkd /srv/b6p1/repl root:jarvis 1770
```

Verify before mounting:

```bash
stat -c '%n %U:%G %a %F' /srv/b6p1 /srv/b6p1/store /srv/b6p1/store/* /srv/b6p1/other /srv/b6p1/other/src.w \
  /srv/b6p1/d-baduid /srv/b6p1/d-badgid /srv/b6p1/d-badmode /srv/b6p1/d-acl /srv/b6p1/d-wanc /srv/b6p1/d-wanc/child \
  /srv/b6p1/d-link /srv/b6p1/d-bind /srv/b6p1/repl | tee "$EV/rows/P1-fixtures-stat.txt"
stat -c '%n nlink=%h ino=%i' /srv/b6p1/store/hl1.w /srv/b6p1/store/hl2.w
getfacl -p -n /srv/b6p1/store/aclwide.w /srv/b6p1/store/aclnarrow.w /srv/b6p1/d-acl | tee "$EV/rows/P1-fixtures-acl.txt"
```

Expected `stat` lines:

```
/srv/b6p1 root:root 755 directory
/srv/b6p1/store root:jarvis 1770 directory
/srv/b6p1/store/aclnarrow.w jarvis:jarvis 640 regular file
/srv/b6p1/store/aclwide.w jarvis:jarvis 660 regular file      (ACL mask rw- shows as group rw)
/srv/b6p1/store/badgid.w jarvis:root 640 regular file
/srv/b6p1/store/badmode.w jarvis:jarvis 644 regular file
/srv/b6p1/store/baduid.w root:jarvis 640 regular file
/srv/b6p1/store/hl1.w jarvis:jarvis 640 regular file
/srv/b6p1/store/hl2.w jarvis:jarvis 640 regular file
/srv/b6p1/store/link.w root:root 777 symbolic link
/srv/b6p1/store/mnt.w jarvis:jarvis 640 regular file
/srv/b6p1/store/ok.db root:jarvis 660 regular file
/srv/b6p1/store/ok.w jarvis:jarvis 640 regular file
/srv/b6p1/other root:root 755 directory
/srv/b6p1/other/src.w jarvis:jarvis 640 regular file
/srv/b6p1/d-baduid jarvis:jarvis 1770 directory
/srv/b6p1/d-badgid root:root 1770 directory
/srv/b6p1/d-badmode root:jarvis 770 directory
/srv/b6p1/d-acl root:jarvis 1770 directory
/srv/b6p1/d-wanc root:root 777 directory
/srv/b6p1/d-wanc/child root:jarvis 1770 directory
/srv/b6p1/d-link root:root 777 symbolic link
/srv/b6p1/d-bind root:root 755 directory
/srv/b6p1/repl root:jarvis 1770 directory
```

Expected: `hl1.w` and `hl2.w` both `nlink=2` with the same `ino`. `getfacl`: `aclwide.w` has
`user:nobody:rw-` and `mask::rw-`; `aclnarrow.w` has `user:nobody:r--` and `mask::r--`; `d-acl`
has `# flags: --t`, `user:nobody:rwx` and `mask::rwx`. No other file in `/srv/b6p1/store` exists
besides those listed (in particular no `ok.db-journal`).

Bind mounts `[DESTRUCTIVE]` (removed in Section 5.4):

```bash
mount --bind /srv/b6p1/other/src.w /srv/b6p1/store/mnt.w
mount --bind /srv/b6p1/store /srv/b6p1/d-bind
findmnt -n -o TARGET,SOURCE,FSTYPE /srv/b6p1/store/mnt.w
findmnt -n -o TARGET,SOURCE,FSTYPE /srv/b6p1/d-bind
awk '$5 ~ /^\/srv\/b6p1(\/|$)/ {print $5}' /proc/self/mountinfo
```

Expected: `/srv/b6p1/store/mnt.w <rootdev>[/srv/b6p1/other/src.w] ext4`;
`/srv/b6p1/d-bind <rootdev>[/srv/b6p1/store] ext4`; the `awk` prints exactly those two mount
points. **[STOP RULE]** Any fixture differing from the expectations: fix it to match, re-verify,
and note it. Do not run P1 rows on a fixture that differs.

Mount-policy fixtures (r2; Council ruling section 1, negative and positive tests) `[DESTRUCTIVE]`
(removed in Section 5.4). `m-src` is the foreign source; the other `m-*` paths are pinned targets.

```bash
mkd() { mkdir "$1" && chown "$2" "$1" && chmod "$3" "$1"; }
mkf() { ( set -C; umask 077; printf 'b6proof\n' > "$1" ) && chown "$2" "$1" && chmod "$3" "$1"; }
mkd /srv/b6p1/m-src root:jarvis 1770
mkd /srv/b6p1/m-src/inner root:jarvis 1770
for d in m-self m-diff m-sub m-tmpfs m-ovl m-stack m-idmap; do mkd "/srv/b6p1/$d" root:jarvis 1770; done
mkd /srv/b6p1/m-par root:root 0755
mkd /srv/b6p1/m-par/child root:jarvis 1770
mkd /srv/b6p1/m-nest root:root 0755
mkd /srv/b6p1/m-nest/store root:jarvis 1770
mkd /srv/b6p1/m-nf root:root 0755
mkd /srv/b6p1/m-nf/store root:jarvis 1770
mkd /srv/b6p1/ov root:root 0755
mkd /srv/b6p1/ov/lower root:root 0755
mkd /srv/b6p1/ov/upper root:jarvis 1770
mkd /srv/b6p1/ov/work root:root 0700
mkf /srv/b6p1/mi-malformed root:root 0644
mkf /srv/b6p1/mi-unreadable root:root 0600
stat -c '%n %U:%G %a %F' /srv/b6p1/m-* /srv/b6p1/m-src/inner /srv/b6p1/m-par/child /srv/b6p1/m-nest/store \
  /srv/b6p1/m-nf/store /srv/b6p1/ov /srv/b6p1/ov/* /srv/b6p1/mi-* | tee "$EV/rows/P1-MP-fixtures-stat.txt"
```

Expected (any order): `root:jarvis 1770 directory` for `m-diff`, `m-idmap`, `m-ovl`, `m-self`,
`m-src`, `m-stack`, `m-sub`, `m-tmpfs`, `m-src/inner`, `m-par/child`, `m-nest/store`, `m-nf/store`
and `ov/upper`; `root:root 755 directory` for `m-nest`, `m-nf`, `m-par`, `ov` and `ov/lower`;
`ov/work root:root 700 directory`; `mi-malformed root:root 644 regular file`; `mi-unreadable
root:root 600 regular file`. Nothing else.

```bash
mount --bind /srv/b6p1/m-self /srv/b6p1/m-self
mount --bind /srv/b6p1/m-nest /srv/b6p1/m-nest
mount --make-private /srv/b6p1/m-nest
mount --bind /srv/b6p1/m-nest/store /srv/b6p1/m-nest/store
mount --bind /srv/b6p1/m-src /srv/b6p1/m-diff
mount --bind /srv/b6p1/m-src/inner /srv/b6p1/m-sub
mount --bind /srv/b6p1/m-par /srv/b6p1/m-par/child
mount -t tmpfs -o size=1m,mode=1770,uid=0,gid="$JG" b6tmpfs /srv/b6p1/m-tmpfs
mount -t overlay -o lowerdir=/srv/b6p1/ov/lower,upperdir=/srv/b6p1/ov/upper,workdir=/srv/b6p1/ov/work b6ovl /srv/b6p1/m-ovl
mount --bind /srv/b6p1/m-src /srv/b6p1/m-stack
mount --make-private /srv/b6p1/m-stack
mount --bind /srv/b6p1/m-stack /srv/b6p1/m-stack
mount --bind -o X-mount.idmap=b:0:0:65536 /srv/b6p1/m-idmap /srv/b6p1/m-idmap
mount --bind /srv/b6p1/m-nf /srv/b6p1/m-nf
mount --make-private /srv/b6p1/m-nf
mount --bind /srv/b6p1/m-src /srv/b6p1/m-nf/store
stat -c '%n %U:%G %a' /srv/b6p1/m-tmpfs /srv/b6p1/m-ovl /srv/b6p1/m-idmap
awk '$5 ~ /^\/srv\/b6p1\/m-/ {for (i = 7; $i != "-"; i++); print $5, $4, $3, $(i+1), ($6 ~ /idmapped/ ? "idmapped" : "-")}' /proc/self/mountinfo | tee "$EV/rows/P1-MP-mountinfo.txt"
```

Expected: every `mount` (including the three `--make-private` lines) succeeds silently; the three `stat` lines are `root:jarvis 1770`. The `awk`
prints exactly these 13 lines, in this order, where `<R>` is the `major:minor` of `/` (the same
value as in the two bind rows above) and `<T>`, `<O>` are other devices (never `<R>`); the fourth
field is the type of `/` (shown here as `ext4`):

```
/srv/b6p1/m-self /srv/b6p1/m-self <R> ext4 -
/srv/b6p1/m-nest /srv/b6p1/m-nest <R> ext4 -
/srv/b6p1/m-nest/store /srv/b6p1/m-nest/store <R> ext4 -
/srv/b6p1/m-diff /srv/b6p1/m-src <R> ext4 -
/srv/b6p1/m-sub /srv/b6p1/m-src/inner <R> ext4 -
/srv/b6p1/m-par/child /srv/b6p1/m-par <R> ext4 -
/srv/b6p1/m-tmpfs / <T> tmpfs -
/srv/b6p1/m-ovl / <O> overlay -
/srv/b6p1/m-stack /srv/b6p1/m-src <R> ext4 -
/srv/b6p1/m-stack /srv/b6p1/m-src <R> ext4 -
/srv/b6p1/m-idmap /srv/b6p1/m-idmap <R> ext4 idmapped
/srv/b6p1/m-nf /srv/b6p1/m-nf <R> ext4 -
/srv/b6p1/m-nf/store /srv/b6p1/m-src <R> ext4 -
```

The two `m-stack` lines are the foreign bind and the self-bind stacked on it (its root field is
still `/srv/b6p1/m-src`).

Why the three `--make-private` lines (r3). On Ubuntu 24.04 `/` has shared propagation (`shared:1`,
the systemd default) and a bind of a directory on `/` joins the same peer group, so a mount made
*on top of* a fixture bind is copied to its peers (the r2 run printed 17 lines: a hidden copy of
`m-nest/store` under `m-nest`, a second `m-src` on `m-diff`, a new mount on the foreign source
`/srv/b6p1/m-src` itself, and a hidden copy of `m-nf/store` under `m-nf`). Mount propagation is decided by the mount
that receives the new mount, so making exactly the three fixture binds that later receive a mount
(`m-nest`, the lower `m-stack`, `m-nf`) private, right after each is created, stops those copies.
No mount is added, so the 13 lines above, every mount ID and every P1 row expectation are unchanged.
The module never reads the propagation fields (`shared:N`, `master:N`; it searches the optional fields
only for `idmap`), so private versus shared does not change what any row tests. Only these
three `/srv/b6p1` fixture mounts change; `/` and `/srv/jarvis` keep the system default
propagation, so P3 is unaffected. Unmounting (5.4) is unchanged: each of these three mounts sits on
`/` (shared), so its unmount still propagates to any copies made when it was created.

**[STOP RULE]** Fix an operator error and re-verify. If the system refuses
a mount (for example `X-mount.idmap` unsupported), do not improvise another fixture: record that
row as NOT EXECUTED with the output (this fails the run, because the ruling requires each case to
be refused on the VM) and continue with the other rows.

### 5.2 P1 rows `[AS JARVIS]` unless marked `[ROOT]`

Every row prints one JSON line. Each jarvis row must show `"creds": [[JU,JU,JU],[JG,JG,JG],[]]`;
otherwise the row is FAIL. "raises nothing" means `"raised": false`. A refusal means
`"raised": true`, the exact `"type"`, and the `"msg"` containing the quoted text.

| ID | Command | Expected result | PASS/FAIL |
|---|---|---|---|
| P1-POS-PIN | `row P1-POS-PIN J p1 P1-POS-PIN` | `raised: false` (`pin_directory(/srv/b6p1/store root:jarvis 1770, writable_group=jarvis)` and `Directory.verify()`); `detail` is the mount ID | [ ] PASS [ ] FAIL |
| P1-POS-OPEN | `row P1-POS-OPEN J p1 P1-POS-OPEN` | `raised: false` (`checked_open('ok.w', uid=jarvis, gid=jarvis, mode=0o640)` returned a descriptor) | [ ] PASS [ ] FAIL |
| P1-POS-DBOPEN | `row P1-POS-DBOPEN J p1 P1-POS-DBOPEN` | `raised: false` (`checked_open('ok.db', uid=0, gid=jarvis, mode=0o660)`) | [ ] PASS [ ] FAIL |
| P1-POS-DAEMON | `row P1-POS-DAEMON J p1 P1-POS-DAEMON` | `raised: false` (`SafetyBinding(uid=jarvis, gid=jarvis).require_daemon()`) | [ ] PASS [ ] FAIL |
| P1-POS-SQLFD | `row P1-POS-SQLFD J p1 P1-POS-SQLFD` | `raised: false`, `detail: 1` (`verify_sqlite_descriptor` found the descriptor newly opened by `sqlite3.connect('file:/srv/b6p1/store/ok.db?mode=ro')`) | [ ] PASS [ ] FAIL |
| P1-MOUNTID | `row P1-MOUNTID J p1 P1-MOUNTID` | `raised: false`; `detail` is three decimal strings `[A, A, B]`: `/` and the store share A; the bind mount `/srv/b6p1/d-bind` has B != A | [ ] PASS [ ] FAIL |
| P1-R-UID | `row P1-R-UID J p1 P1-R-UID` | `BindingError`, msg contains `unexpected owner, mode or alias` (`baduid.w` root:jarvis 0640) | [ ] PASS [ ] FAIL |
| P1-R-GID | `row P1-R-GID J p1 P1-R-GID` | `BindingError`, `unexpected owner, mode or alias` (`badgid.w` jarvis:root 0640) | [ ] PASS [ ] FAIL |
| P1-R-MODE | `row P1-R-MODE J p1 P1-R-MODE` | `BindingError`, `unexpected owner, mode or alias` (`badmode.w` jarvis:jarvis 0644) | [ ] PASS [ ] FAIL |
| P1-R-ACL-WIDE | `row P1-R-ACL-WIDE J p1 P1-R-ACL-WIDE` | `BindingError`, `unexpected owner, mode or alias` (`aclwide.w` 0640 + `u:nobody:rw-`, mask shows 0660) | [ ] PASS [ ] FAIL |
| P1-R-ACL-NARROW | `row P1-R-ACL-NARROW J p1 P1-R-ACL-NARROW` | `BindingError`, msg contains `POSIX ACL present: /srv/b6p1/store/aclnarrow.w` (`aclnarrow.w` 0640 + `u:nobody:r--`, mode stays 0640, so the owner and mode check passes and the r2 ACL refusal decides). r1: FAIL; r2: expected PASS (B+ACL) | [ ] PASS [ ] FAIL |
| P1-R-SYMLINK | `row P1-R-SYMLINK J p1 P1-R-SYMLINK` | `BindingError`, `unexpected owner, mode or alias` (`link.w` symlink to `ok.w`) | [ ] PASS [ ] FAIL |
| P1-R-HARDLINK | `row P1-R-HARDLINK J p1 P1-R-HARDLINK` | `BindingError`, `unexpected owner, mode or alias` (`hl1.w`, nlink 2) | [ ] PASS [ ] FAIL |
| P1-R-FILEMOUNT | `row P1-R-FILEMOUNT J p1 P1-R-FILEMOUNT` | `BindingError`, msg contains `unexpected file mount` (`mnt.w`, a file bind mount) | [ ] PASS [ ] FAIL |
| P1-R-DIR-UID | `row P1-R-DIR-UID J p1 P1-R-DIR-UID` | `BindingError`, `unexpected directory owner or mount` (`d-baduid` jarvis:jarvis 1770) | [ ] PASS [ ] FAIL |
| P1-R-DIR-GID | `row P1-R-DIR-GID J p1 P1-R-DIR-GID` | `PermissionError`, msg contains `[Errno 13]` (`d-badgid` root:root 1770: DAC refuses the open before the policy check) | [ ] PASS [ ] FAIL |
| P1-R-DIR-GID-POLICY | `[ROOT]` `row P1-R-DIR-GID-POLICY RV p1 P1-R-DIR-GID-POLICY` | creds show uid 0; `BindingError`, `expected root-owned sticky safety store` (same directory, DAC bypassed) | [ ] PASS [ ] FAIL |
| P1-R-DIR-MODE | `row P1-R-DIR-MODE J p1 P1-R-DIR-MODE` | `BindingError`, `expected root-owned sticky safety store` (`d-badmode` root:jarvis 0770) | [ ] PASS [ ] FAIL |
| P1-R-DIR-ACL | `row P1-R-DIR-ACL J p1 P1-R-DIR-ACL` | `BindingError`, msg contains `POSIX ACL present: /srv/b6p1/d-acl` (`d-acl` root:jarvis 1770 + `u:nobody:rwx`, mode stays 1770). r1: FAIL; r2: expected PASS (B+ACL) | [ ] PASS [ ] FAIL |
| P1-R-DIR-WANC | `row P1-R-DIR-WANC J p1 P1-R-DIR-WANC` | `BindingError`, `unverified or replaceable directory: /srv/b6p1/d-wanc` (`d-wanc/child`, ancestor root:root 0777) | [ ] PASS [ ] FAIL |
| P1-R-DIR-SYMLINK | `row P1-R-DIR-SYMLINK J p1 P1-R-DIR-SYMLINK` | `raised: true` with `errno` 20 (ENOTDIR) or 40 (ELOOP) (`d-link`, a symlink to the store; O_NOFOLLOW + O_DIRECTORY) | [ ] PASS [ ] FAIL |
| P1-R-DIR-MOUNT | `row P1-R-DIR-MOUNT J p1 P1-R-DIR-MOUNT` | `BindingError`, `unexpected directory owner or mount` (`d-bind`, bind mount of the store) | [ ] PASS [ ] FAIL |
| P1-R-REPLACED | see 5.3 | `BindingError`, `directory replaced: /srv/b6p1/repl` | [ ] PASS [ ] FAIL |
| P1-R-DAEMON-UID | `row P1-R-DAEMON-UID J p1 P1-R-DAEMON-UID` | `BindingError`, `runtime UID or primary GID differs from the manifest` (manifest uid = jarvis+1) | [ ] PASS [ ] FAIL |
| P1-R-DAEMON-GID | `row P1-R-DAEMON-GID J p1 P1-R-DAEMON-GID` | `BindingError`, `runtime UID or primary GID differs from the manifest` (manifest gid = jarvis+1) | [ ] PASS [ ] FAIL |
| P1-R-DAEMON-CAPS | `[ROOT]` `row P1-R-DAEMON-CAPS RV p1 P1-R-DAEMON-CAPS` | creds show uid 0; `BindingError`, `daemon has Linux capabilities` (manifest uid 0, gid 0) | [ ] PASS [ ] FAIL |
| P1-R-SQLFD-STALE | `row P1-R-SQLFD-STALE J p1 P1-R-SQLFD-STALE` | `BindingError`, `no newly observed matching SQLite file descriptor` (inventory taken after `connect`) | [ ] PASS [ ] FAIL |
| P1-R-SQLFD-MOUNT | `row P1-R-SQLFD-MOUNT J p1 P1-R-SQLFD-MOUNT` | `BindingError`, `no newly observed matching SQLite file descriptor` (`connect` through `/srv/b6p1/d-bind/ok.db`, same inode, other mount) | [ ] PASS [ ] FAIL |
| P1-MP-POS-SELF | `row P1-MP-POS-SELF J p1 P1-MP-POS-SELF` | `raised: false` (identity self-bind, standalone: `m-self`); `detail` is `[M, A]` with `M != A`: the pinned directory keeps its own mnt_id M, and A is the mount ID of `/` (equal to P1-MOUNTID's A) | [ ] PASS [ ] FAIL |
| P1-MP-POS-NESTED | `row P1-MP-POS-NESTED J p1 P1-MP-POS-NESTED` | `raised: false` (identity self-bind nested under an identity self-bind: `m-nest/store`); `detail` `[M, A]` with `M != A` | [ ] PASS [ ] FAIL |
| P1-MP-R-DIFFDIR | `row P1-MP-R-DIFFDIR J p1 P1-MP-R-DIFFDIR` | `BindingError`, msg contains `rejected mount at /srv/b6p1/m-diff: not an identity self-bind` (same-device bind of a different directory) | [ ] PASS [ ] FAIL |
| P1-MP-R-SUBDIR | `row P1-MP-R-SUBDIR J p1 P1-MP-R-SUBDIR` | `BindingError`, `rejected mount at /srv/b6p1/m-sub: not an identity self-bind` (bind of a subdirectory of the same filesystem) | [ ] PASS [ ] FAIL |
| P1-MP-R-PARENT | `row P1-MP-R-PARENT J p1 P1-MP-R-PARENT` | `BindingError`, `rejected mount at /srv/b6p1/m-par/child: not an identity self-bind` (bind of the parent onto the store path) | [ ] PASS [ ] FAIL |
| P1-MP-R-TMPFS | `row P1-MP-R-TMPFS J p1 P1-MP-R-TMPFS` | `BindingError`, `rejected mount at /srv/b6p1/m-tmpfs: different device from /` (tmpfs at the path) | [ ] PASS [ ] FAIL |
| P1-MP-R-OVERLAY | `row P1-MP-R-OVERLAY J p1 P1-MP-R-OVERLAY` | `BindingError`, `rejected mount at /srv/b6p1/m-ovl: different device from /` (overlay at the path) | [ ] PASS [ ] FAIL |
| P1-MP-R-STACKED | `row P1-MP-R-STACKED J p1 P1-MP-R-STACKED` | `BindingError`, `rejected mount at /srv/b6p1/m-stack: not an identity self-bind` (self-bind stacked on a foreign bind) | [ ] PASS [ ] FAIL |
| P1-MP-R-IDMAP | `row P1-MP-R-IDMAP J p1 P1-MP-R-IDMAP` | `BindingError`, `rejected mount at /srv/b6p1/m-idmap: idmapped mount` (idmapped self-bind) | [ ] PASS [ ] FAIL |
| P1-MP-R-NESTED-FOREIGN | `row P1-MP-R-NESTED-FOREIGN J p1 P1-MP-R-NESTED-FOREIGN` | `BindingError`, `rejected mount at /srv/b6p1/m-nf/store: not an identity self-bind` (foreign bind nested under a valid self-bind) | [ ] PASS [ ] FAIL |
| P1-MP-R-MI-MALFORMED | `row P1-MP-R-MI-MALFORMED J p1 P1-MP-R-MI-MALFORMED` | `BindingError`, `malformed mount table line` (the driver points the module's mount-table path at `/srv/b6p1/mi-malformed`, then pins `m-self`) | [ ] PASS [ ] FAIL |
| P1-MP-R-MI-UNREADABLE | `row P1-MP-R-MI-UNREADABLE J p1 P1-MP-R-MI-UNREADABLE` | `BindingError`, `cannot read mount table` (mount-table path `/srv/b6p1/mi-unreadable`, root:root 0600, then pins `m-self`) | [ ] PASS [ ] FAIL |

Every `P1-MP-*` row (r2) calls `pin_directory(path, writable_group=jarvis,
mount_policy="same-as-root-or-identity-self-bind")` as jarvis and then `Directory.verify()`. The
`-MI-` rows stand in for a malformed or unreadable `/proc/self/mountinfo`, which cannot be altered
safely: only the module-level path the parser opens is changed, in that one driver process.

### 5.3 P1-R-REPLACED (root rename while jarvis holds the pin) `[ROOT]` + `[AS JARVIS]` `[DESTRUCTIVE]`

The jarvis process pins `/srv/b6p1/repl`, then asks the root coordinator (one request only) to
rename it to `repl.old` and recreate `repl` as root:jarvis 1770, then calls `Directory.verify()`.

```bash
R coord 1 &
row P1-R-REPLACED J p1 P1-R-REPLACED
wait
cat "$EV/coordinator.log"
stat -c '%n %U:%G %a ino=%i' /srv/b6p1/repl /srv/b6p1/repl.old
```

Expected: the row prints `BindingError`, `directory replaced: /srv/b6p1/repl`; the coordinator
prints `COORDINATOR DONE (1 request(s))`; the log shows `p1-replace {"ok": true, "old_ino": X, "new_ino": Y}`
with X != Y; `repl` and `repl.old` are both root:jarvis 1770 with different inodes. If `wait` does
not return within 60 seconds, press Ctrl-C, run `pkill -f 'b6manual/drv.py coord'`, and record
FAIL with the output.

### 5.4 Remove the P1 bind mounts `[ROOT]` `[DESTRUCTIVE]`

```bash
umount /srv/b6p1/store/mnt.w
umount /srv/b6p1/d-bind
umount /srv/b6p1/m-nf/store
umount /srv/b6p1/m-nf
umount /srv/b6p1/m-nest/store
umount /srv/b6p1/m-nest
umount /srv/b6p1/m-stack
umount /srv/b6p1/m-stack
for m in m-self m-diff m-sub m-par/child m-tmpfs m-ovl m-idmap; do umount "/srv/b6p1/$m"; done
awk '$5 ~ /^\/srv\/b6p1(\/|$)/ {print "LEFTOVER", $5}' /proc/self/mountinfo; echo "mount check done"
```

Expected: only `mount check done` (no `LEFTOVER`).

---

## 6. P2: SQLite descriptors and substitution after inventory (13 IDs)

All P2 driver runs use the real KillSwitch as jarvis under
`strace -f -yy -tt -e trace=open,openat,close,dup,dup2,dup3,fcntl` (the `JT` helper). `R reset halt`
is the kit's `reset_state(halt=True)`: it re-verifies the unit, issues a gated stop, resets failure
state, restores the pristine DB and witness, removes RESTART_BLOCK and the marker, writes
`RELEASED` to the record and restores HALT with its original bytes. Check its JSON each time:
`"halt": [0, 0, "0o644"]`, `"halt_equals_orig": true`, `"store"` exactly the DB and witness.

### 6.1 P2-STATUS-BASE

```bash
R reset halt
JT p2-status p2-status | tee "$EV/rows/P2-STATUS-BASE.json"
```

### 6.2 P2-WAL-SIDECARS, P2-WAL-STATUS, P2-FD-READ

```bash
JT p2-status-wal p2-status-wal | tee "$EV/rows/P2-WAL.json"
PID=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["pid"])' "$EV/rows/P2-WAL.json")
R strace-opens "$EV/strace/p2-status-wal.strace" "$PID" | tee "$EV/rows/P2-FD-READ.json"
```

### 6.3 P2-SUB-SWAP-READ, P2-SUB-STATUS-REFUSED `[DESTRUCTIVE]`

```bash
R reset halt
cp -a "$DB" "$DB.b6repl"
R coord 2 &
JT p2-sub-status p2-sub-status | tee "$EV/rows/P2-SUB-STATUS.json"
wait
```

### 6.4 P2-SUB-SWAP-TRIP, P2-SUB-TRIP-UNCONFIRMED, P2-SUB-REPL-UNCHANGED, P2-SUB-ORIG-ARMED `[DESTRUCTIVE]`

```bash
R reset halt
cp -a "$DB" "$DB.b6repl"
sha256sum "$DB.b6repl" | tee "$EV/rows/P2-REPL-before.sha256"
R coord 2 &
JT p2-sub-trip p2-sub-trip | tee "$EV/rows/P2-SUB-TRIP.json"
wait
sha256sum "$DB.b6repl" | tee "$EV/rows/P2-REPL-after.sha256"
J readstate | tee "$EV/rows/P2-SUB-ORIG-ARMED.json"
```

For both substitution runs: if `wait` does not return within 60 s, press Ctrl-C, run
`pkill -f 'b6manual/drv.py coord'`, and record the affected rows as FAIL.

### 6.5 P2-TRIP-CONFIRMED, P2-FD-TRIP (the non-root `p2-trip` route), P2-STATUS-AFTER-TRIP

```bash
R reset halt
JT p2-trip p2-trip | tee "$EV/rows/P2-TRIP.json"
PID=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["pid"])' "$EV/rows/P2-TRIP.json")
R strace-opens "$EV/strace/p2-trip.strace" "$PID" | tee "$EV/rows/P2-FD-TRIP.json"
J p2-status | tee "$EV/rows/P2-STATUS-AFTER-TRIP.json"
R reset halt
```

### 6.6 P2 rows

"Substitution receipt OK" means, in the JSON's `substitution` object: `used` is true,
`swap.now_ino != swap.orig_ino`, `ino_at_connect == swap.now_ino`, and `restore.now_ino == swap.orig_ino`.

| ID | Evidence file | Expected observation | PASS/FAIL |
|---|---|---|---|
| P2-STATUS-BASE | `P2-STATUS-BASE.json` | `halted: true` and `sources` exactly `["halt_file"]` (DB and witness admitted, HALT present) | [ ] PASS [ ] FAIL |
| P2-WAL-SIDECARS | `P2-WAL.json` | `holder_journal_mode: "wal"`; `sidecars_during_status` is exactly `{"-wal": [JU, JG, "0o660"], "-shm": [JU, JG, "0o660"]}` | [ ] PASS [ ] FAIL |
| P2-WAL-STATUS | `P2-WAL.json` | Contemporaneous evidence: `sidecars_during_status` AND `sidecars_after_status` (stat'd immediately before and after `status()`, holder still connected) are both exactly `{"-wal": [JU, JG, "0o660"], "-shm": [JU, JG, "0o660"]}`; `halted: true`; `sources` exactly `["halt_file"]` | [ ] PASS [ ] FAIL |
| P2-FD-READ | `P2-FD-READ.json` | For the status process only (holder excluded): `sqlite_open_fds` has a non-empty fd list for the DB, `-wal` and `-shm` absolute paths (`all_three_opened: true`). Relative binding opens are counted separately and do not count | [ ] PASS [ ] FAIL |
| P2-SUB-SWAP-READ | `P2-SUB-STATUS.json` | Substitution receipt OK (`connect` saw the replacement inode; the original was back at the pathname before verification) | [ ] PASS [ ] FAIL |
| P2-SUB-STATUS-REFUSED | `P2-SUB-STATUS.json` | `halted: true`; `sources` contains `fail_closed`; `detail` contains `safety DB unavailable: no newly observed matching SQLite file descriptor` | [ ] PASS [ ] FAIL |
| P2-SUB-SWAP-TRIP | `P2-SUB-TRIP.json` | Substitution receipt OK, during `trip()` | [ ] PASS [ ] FAIL |
| P2-SUB-TRIP-UNCONFIRMED | `P2-SUB-TRIP.json` | `raised: true` (TripPersistenceError); `code: "HALT_PERSIST_DEGRADED"`; `database.outcome "FAILED"`, `database.stage "open"`, `database.error "BindingError"`; `witness.outcome "CONFIRMED"` | [ ] PASS [ ] FAIL |
| P2-SUB-REPL-UNCHANGED | `P2-SUB-TRIP.json` + both `.sha256` | Substitution receipt OK (same predicate as P2-SUB-SWAP-TRIP) AND the two SHA-256 values of `jarvis_safety.db.b6repl` are identical | [ ] PASS [ ] FAIL |
| P2-SUB-ORIG-ARMED | `P2-SUB-ORIG-ARMED.json` | `db: [1, "ACTIVE", "ARMED"]` | [ ] PASS [ ] FAIL |
| P2-TRIP-CONFIRMED | `P2-TRIP.json` | `raised: false`; `code: "TRIPPED"`; `witness.outcome` and `database.outcome` both `"CONFIRMED"` | [ ] PASS [ ] FAIL |
| P2-FD-TRIP | `P2-FD-TRIP.json` | `all_three_opened: true` for the trip process (DB, `-wal`, `-shm` by absolute pathname) | [ ] PASS [ ] FAIL |
| P2-STATUS-AFTER-TRIP | `P2-STATUS-AFTER-TRIP.json` | `sources` exactly `["database", "witness", "halt_file"]` | [ ] PASS [ ] FAIL |

---

## 7. P3: exit 78, restart, helpers, invocation marker, sandbox mounts (20 IDs)

Effective configuration was verified in S2-UNIT. Every `R start`, `R stop` and `R reset ...`
re-verifies it first and prints `UNIT OK` (or the NS, MI or FB variant, whichever single fixture
drop-in is installed; more than one is refused). **If any of them prints
`UNIT ALLOWLIST FAILED`, apply General rule 4.**

### 7.1 Restart-block helper (P3-RB-*) `[ROOT]`

```bash
R reset halt
row P3-RB-ABSENT rbc
R flag RESTART_BLOCK
rcpt "$BLOCK" | tee "$EV/rows/P3-block-receipt.txt"
row P3-RB-PRESENT rbc
chmod 0600 "$BLOCK"                                    # [DESTRUCTIVE]
row P3-RB-BADMODE rbc
rm -f "$BLOCK"                                         # [DESTRUCTIVE]
chmod 0775 /usr/local/libexec/jarvis-safety-maintenance   # [DESTRUCTIVE] weakens a helper: restore on the next lines
row P3-RB-UNPROTECTED-0775 rbc
chmod 0755 /usr/local/libexec/jarvis-safety-maintenance
row P3-RB-UNPROTECTED-0755 rbc
stat -c '%n %U:%G %a' /usr/local/libexec/jarvis-safety-maintenance
```

Expected final `stat`: `root:root 755` (restored). **[STOP RULE]** If it is not 755, run
`chmod 0755 /usr/local/libexec/jarvis-safety-maintenance` and re-check before anything else.

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-RB-ABSENT | `rc=0` with RESTART_BLOCK absent | [ ] PASS [ ] FAIL |
| P3-RB-PRESENT | `rc=1` with RESTART_BLOCK present, receipt `root:root` `644` (created by the real `assert_flag`) | [ ] PASS [ ] FAIL |
| P3-RB-BADMODE | `rc=1` with RESTART_BLOCK at 0600, and output contains the logged message `restart-block check refused: BindingError: unexpected owner, mode or alias: /etc/jarvis/RESTART_BLOCK` (r2: the helper logs `str(exc)`) | [ ] PASS [ ] FAIL |
| P3-RB-UNPROTECTED | `rc=1` while the maintenance helper is 0775 (row `-0775`), and `rc=0` after 0755 is restored (row `-0755`) | [ ] PASS [ ] FAIL |

### 7.2 Death-check helper (P3-DC-*) `[ROOT]`

```bash
A=$(R newid); B=$(R newid); C=$(R newid); Z=$(R newid); BOOT=$(cat /proc/sys/kernel/random/boot_id)
echo "A=$A B=$B C=$C Z=$Z BOOT=$BOOT" | tee "$EV/rows/P3-DC-ids.txt"
R reset halt
dc "$A" 2> "$EV/rows/P3-DC-RELEASED.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-RELEASED.err"
R show-state | tee "$EV/rows/P3-DC-RELEASED.json"
R write-marker "$A"
dc "$B" 2> "$EV/rows/P3-DC-MARKER.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-MARKER.err"
R show-state | tee "$EV/rows/P3-DC-MARKER.json"
dc "$C" 2> "$EV/rows/P3-DC-NOMARKER.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-NOMARKER.err"
R show-state | tee "$EV/rows/P3-DC-NOMARKER.json"
R reset halt
R write-record "$B"; R write-marker "$Z"
dc "$C" 2> "$EV/rows/P3-DC-STALE.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-STALE.err"
R show-state | tee "$EV/rows/P3-DC-STALE.json"
R reset halt
R write-record "$B"; R write-marker "$B"
dc "$B" 2> "$EV/rows/P3-DC-REUSED.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-REUSED.err"
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-DC-RELEASED | `rc=0` on a `RELEASED` record with no marker; `record` becomes `{"invocation_id": A, "boot_id": BOOT}`; `record_stat [0, 0, "0o600"]`; `record_dir_stat [0, 0, "0o700"]` | [ ] PASS [ ] FAIL |
| P3-DC-MARKER | With a valid marker for A and invocation B: `rc=0`; `marker_stat` null (removed); `record` is `{B, BOOT}` | [ ] PASS [ ] FAIL |
| P3-DC-NOMARKER | Record B, no marker, invocation C: `rc=1`; stderr event contains `"reason":"unknown trip state (FileNotFoundError: [Errno 2] No such file or directory: 'jarvis-clean-exit')"` (r2: logged `str(exc)`); `record` still `{B, BOOT}` | [ ] PASS [ ] FAIL |
| P3-DC-STALE | Record B and a marker for Z: `rc=1`; stderr contains `"reason":"unknown trip state (BindingError: stale or invalid clean exit marker)"`; `marker_stat [JU, JG, "0o640"]` (marker stays) | [ ] PASS [ ] FAIL |
| P3-DC-REUSED | Record B, marker B, invocation B again: `rc=1`; stderr contains `"reason":"unknown trip state (BindingError: invalid or reused previous invocation)"` | [ ] PASS [ ] FAIL |

### 7.3 P3-SD-HALTREFUSE (HALT present) `[ROOT]`

```bash
R reset halt
R set-mode exit78
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-HALTREFUSE.cursor"
R start
sleep 25
jrn "$CUR" | tee "$EV/rows/P3-SD-HALTREFUSE.journal"
grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-HALTREFUSE.journal"; grep -c JARVIS-HALT-REFUSAL "$EV/rows/P3-SD-HALTREFUSE.journal"
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-SD-HALTREFUSE | `R start` prints `UNIT OK` then `START_RC=` non-zero; fixture count `0` in 25 s; `JARVIS-HALT-REFUSAL` count at least `1` (from the runbook's own ExecStartPre) | [ ] PASS [ ] FAIL |

### 7.4 P3-SD-EXIT78, P3-MARKER-RECORD, P3-SD-EXIT1 `[ROOT]`

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode exit78
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-EXIT78.cursor"
R start
sleep 25
props | tee "$EV/rows/P3-SD-EXIT78.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-EXIT78.journal"
grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-EXIT78.journal"; grep -c 'Scheduled restart job' "$EV/rows/P3-SD-EXIT78.journal"
R show-state | tee "$EV/rows/P3-MARKER-RECORD.json"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode exit1
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-EXIT1.cursor"
R start
sleep 35
props | tee "$EV/rows/P3-SD-EXIT1.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-EXIT1.journal"
R exit1 "$CUR" | tee "$EV/rows/P3-SD-EXIT1.json"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-SD-EXIT78 | HALT absent, fixture exits 78. After 25 s: `ExecMainStatus=78`, `NRestarts=0`, `ActiveState=failed`; fixture count exactly `1`; `Scheduled restart job` count `0`; AND no clean marker: `marker_stat` null in `P3-MARKER-RECORD.json` (Council: exit 78 without restart or clean marker) | [ ] PASS [ ] FAIL |
| P3-MARKER-RECORD | `record.invocation_id` equals that run's `InvocationID` (32 lowercase hex, dashes removed); `record_stat [0, 0, "0o600"]`; `record_dir_stat [0, 0, "0o700"]` | [ ] PASS [ ] FAIL |
| P3-SD-EXIT1 | `R exit1` prints `predicate_ok: true`, which requires: journalctl exit 0 and no unparsed line; exactly 1 fixture launch, invocation I1; PID 1 `Main process exited` with `EXIT_CODE=exited`, `EXIT_STATUS=1` for I1; a later `Scheduled restart job` entry; a still later `COMMAND=ExecStartPre` entry of an invocation I2 != I1 with non-zero `EXIT_STATUS` (restart refused before any main process); no fixture launch after the restart. Confirm the same order by reading the `.journal` text | [ ] PASS [ ] FAIL |

### 7.5 P3-SD-CLEAN-1/-2 (runbook sandbox), then P3-SD-CLEAN-NS-1/-2 `[ROOT]`

Under the installed unit (runbook `ProtectSystem=strict` and `ReadWritePaths`):

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-CLEAN.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-1.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-1.json"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-2.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-2.json"
jrn "$CUR" | tee "$EV/rows/P3-SD-CLEAN.journal"; grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-CLEAN.journal"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

With the no-sandbox fixture drop-in (changes only `ProtectSystem` to `no` and resets
`ReadWritePaths`):

```bash
install -o root -g root -m 0644 /root/b6m/30-b6proof-nosandbox.conf /etc/systemd/system/jarvis.service.d/30-b6proof-nosandbox.conf
systemctl daemon-reload
R verify-units
```

Expected: `UNIT OK (NS variant: only ProtectSystem=no and ReadWritePaths= differ)`.
**[STOP RULE]** If it prints `UNIT ALLOWLIST FAILED`: do not start, stop or reset. Run
`rm /etc/systemd/system/jarvis.service.d/30-b6proof-nosandbox.conf && systemctl daemon-reload && R verify-units`;
record P3-SD-CLEAN-NS-1 and -NS-2 as FAIL ("NS configuration rejected, not executed"); continue
with Section 8 only if that last command prints plain `UNIT OK`, otherwise apply General rule 4.

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-CLEAN-NS.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-NS-1.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-NS-1.json"
R start
settle_unit
props | tee "$EV/rows/P3-SD-CLEAN-NS-2.props"
R show-state | tee "$EV/rows/P3-SD-CLEAN-NS-2.json"
jrn "$CUR" | tee "$EV/rows/P3-SD-CLEAN-NS.journal"; grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-CLEAN-NS.journal"
R stop                                           # verifies the NS variant, then stops
rm /etc/systemd/system/jarvis.service.d/30-b6proof-nosandbox.conf
systemctl daemon-reload
R verify-units                                   # must print plain "UNIT OK" (runbook sandbox restored)
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

**[STOP RULE]** If the `R verify-units` after removing the drop-in does not print plain `UNIT OK`,
apply General rule 4 (the runbook sandbox was not restored).

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-SD-CLEAN-1 | Runbook sandbox, HALT absent, worker `clean`: `ExecMainStatus=0`; `Result=success`; `marker_stat [JU, JG, "0o640"]` and `marker.invocation_id` equal to this `InvocationID`; `record.invocation_id` equal to this `InvocationID`. r1: FAIL (the helper refused the self-bound directories). r2: expected PASS: `ReadWritePaths` makes `/srv/jarvis/data`, `/srv/jarvis/safety` and `/var/lib/jarvis-interlock` identity self-binds inside the service, which the policy `same-as-root-or-identity-self-bind` accepts | [ ] PASS [ ] FAIL |
| P3-SD-CLEAN-2 | The second start consumes the marker: `ExecMainStatus=0`; a new `InvocationID`; `record` and the new `marker` both name it; fixture count `2` in total. r2: expected PASS | [ ] PASS [ ] FAIL |
| P3-SD-CLEAN-NS-1 | As CLEAN-1, with the no-sandbox drop-in (control row, unchanged from r1) | [ ] PASS [ ] FAIL |
| P3-SD-CLEAN-NS-2 | As CLEAN-2, with the no-sandbox drop-in (control row, unchanged from r1) | [ ] PASS [ ] FAIL |

### 7.6 P3-SD-MOUNTINFO (mount table inside the privileged helper's namespace) `[ROOT]`

The MI fixture drop-in adds one ExecStartPre, `+/usr/bin/cat /proc/self/mountinfo`, after the two
draft helpers. It runs with the same `+` prefix and unit sandbox as `jarvis-death-check`, so it
prints the mount table that helper sees (Council ruling: confirm the diagnosed cause).

```bash
install -o root -g root -m 0644 /root/b6m/50-b6proof-mountinfo.conf /etc/systemd/system/jarvis.service.d/50-b6proof-mountinfo.conf
systemctl daemon-reload
R verify-units
```

Expected: `UNIT OK (MI variant: only a fourth ExecStartPre +/usr/bin/cat /proc/self/mountinfo is added)`.
**[STOP RULE]** If it prints `UNIT ALLOWLIST FAILED`: do not start, stop or reset. Run
`rm /etc/systemd/system/jarvis.service.d/50-b6proof-mountinfo.conf && systemctl daemon-reload && R verify-units`;
record P3-SD-MOUNTINFO as FAIL ("MI configuration rejected, not executed"); continue with 7.7 only
if that last command prints plain `UNIT OK`, otherwise apply General rule 4.

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-MOUNTINFO.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-MOUNTINFO.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-MOUNTINFO.journal"
R mountinfo "$CUR" | tee "$EV/rows/P3-SD-MOUNTINFO.json"
R stop                                           # verifies the MI variant, then stops
rm /etc/systemd/system/jarvis.service.d/50-b6proof-mountinfo.conf
systemctl daemon-reload
R verify-units                                   # must print plain "UNIT OK"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

**[STOP RULE]** If the `R verify-units` after removing the drop-in does not print plain `UNIT OK`,
apply General rule 4.

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-SD-MOUNTINFO | `R start` `START_RC=0`; props `Result=success`; `R mountinfo` prints `predicate_ok: true`: journal read succeeded, at least one line, every line parsed, `root.root` is `/`, and `identity_self_bind` is true for `/srv/jarvis/data`, `/srv/jarvis/safety` and `/var/lib/jarvis-interlock` (each a separate mount inside the helper's namespace, with its own mount ID, root field equal to its mountpoint, on the device of `/`). The raw table is saved as `rows/P3-SD-MOUNTINFO.mountinfo` | [ ] PASS [ ] FAIL |

### 7.7 P3-SD-DAEMON-TRIP (daemon-identity trip under the unit sandbox) `[ROOT]`

The fixture's `trip` mode runs the reviewed service worker's `trip` action as the unit's main
process (User=jarvis, runbook sandbox). The worker exits 137 only after `KillSwitch.trip()` returned
with both the witness and the database CONFIRMED; it exits 78 if either sink failed.

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode trip
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-DAEMON-TRIP.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-DAEMON-TRIP.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-DAEMON-TRIP.journal"
R unit-trip "$CUR" | tee "$EV/rows/P3-SD-DAEMON-TRIP.json"
J readstate | tee "$EV/rows/P3-SD-DAEMON-TRIP-readstate.json"
R show-state | tee "$EV/rows/P3-SD-DAEMON-TRIP-state.json"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-SD-DAEMON-TRIP | `R unit-trip` prints `predicate_ok: true`: journal read succeeded and every line parsed; exactly one fixture launch, `mode=trip`, ending `uid=JU gid=JG`, invocation I1; I1's main process exited with `EXIT_CODE=exited`, `EXIT_STATUS=137` and nothing else. AND readstate shows `"db": [1, "ACTIVE", "TRIPPED"]` and `"witness"` with `"state": "TRIPPED"`: the daemon identity wrote both stores under the runbook sandbox. The later restart, its death-check refusal and the HALT it asserts are expected follow-on effects and are not judged here | [ ] PASS [ ] FAIL |

### 7.8 P3-SD-FOREIGN-BIND (a different directory bound onto /srv/jarvis/data) `[ROOT]` `[DESTRUCTIVE]`

The FB fixture drop-in adds `BindPaths=/srv/b6p1/foreign:/srv/jarvis/data:norbind`: inside the
unit, a different root-owned directory on the same filesystem is bound over the marker directory.

```bash
install -d -o root -g jarvis -m 1770 /srv/b6p1/foreign
install -o root -g root -m 0644 /root/b6m/40-b6proof-foreignbind.conf /etc/systemd/system/jarvis.service.d/40-b6proof-foreignbind.conf
systemctl daemon-reload
R verify-units
```

Expected: `UNIT OK (FB variant: only BindPaths= differs)`. **[STOP RULE]** If it prints
`UNIT ALLOWLIST FAILED`: do not start, stop or reset. Run
`rm /etc/systemd/system/jarvis.service.d/40-b6proof-foreignbind.conf && systemctl daemon-reload && R verify-units`;
record P3-SD-FOREIGN-BIND as FAIL ("FB configuration rejected, not executed"); continue with
Section 8 only if that last command prints plain `UNIT OK`, otherwise apply General rule 4.

```bash
R reset nohalt                                   # [HALT REMOVED]
R set-mode clean
CUR=$(cur); echo "$CUR" > "$EV/rows/P3-SD-FOREIGN-BIND.cursor"
R start
settle_unit
props | tee "$EV/rows/P3-SD-FOREIGN-BIND.props"
jrn "$CUR" | tee "$EV/rows/P3-SD-FOREIGN-BIND.journal"
grep -c B6PROOF-FIXTURE-RUN "$EV/rows/P3-SD-FOREIGN-BIND.journal"
grep -cF '"reason":"unknown trip state (BindingError: rejected mount at /srv/jarvis/data: not an identity self-bind)"' "$EV/rows/P3-SD-FOREIGN-BIND.journal"
R show-state | tee "$EV/rows/P3-SD-FOREIGN-BIND.json"
R stop                                           # verifies the FB variant, then stops
rm /etc/systemd/system/jarvis.service.d/40-b6proof-foreignbind.conf
systemctl daemon-reload
R verify-units                                   # must print plain "UNIT OK"
R reset halt                                     # [HALT RESTORED]: check "halt_equals_orig": true
```

**[STOP RULE]** If the `R verify-units` after removing the drop-in does not print plain `UNIT OK`,
apply General rule 4.

| ID | Expected | PASS/FAIL |
|---|---|---|
| P3-SD-FOREIGN-BIND | `R start` prints `START_RC=` non-zero; fixture count `0`; the reason count at least `1`: the journal holds the death-check event with the logged message `"reason":"unknown trip state (BindingError: rejected mount at /srv/jarvis/data: not an identity self-bind)"`; show-state `record` is still the string `RELEASED` (not consumed) and `halt_stat [0, 0, "0o644"]` (the helper asserted HALT) | [ ] PASS [ ] FAIL |

---

## 8. P4: helper ordering on unknown trip state (7 IDs)

Each case runs `jarvis-death-check` directly as root under
`strace -f -yy -tt -e trace=execve,openat,newfstatat,statx,rename,renameat,renameat2,fsync,unlinkat,setuid,setresuid,setgroups`
(the `p4run` helper). The record names a previous invocation and no marker exists, so the trip
state is unknown. Delivery goes to the local stub. Every P4 row also requires **`trace_ok: true`**
(non-empty trace, `execve("/usr/local/libexec/jarvis-death-check", ...) = 0`, `+++ exited with 1 +++`),
so a missing or empty trace can never pass an absence check. r2: the driver's strace return-value
patterns (`execve ... = 0`, `setuid(<JU>) = 0` and the P2 `open ... = <fd>`) accept the column
padding strace inserts before `=` (`\)\s+=`). r1's P4-F3 failed only on that padding (its trace
line was `setuid(999)       = 0`).

**About the injected fsync failure (P4-F4-NOSYNC).** The kit uses strace syscall tampering:
`-e inject=fsync:error=EIO:when=1`. It makes the first `fsync` of the traced helper return EIO,
and changes nothing on disk. With `-f` it applies to each traced process, that is the helper and
any child it forks, and to nothing else on the system, so it is safe to do by hand on
the disposable VM. In this case the earlier steps fail before any fsync, so the first fsync is
the F4 store-directory sync. The row passes only if the trace shows exactly one `(INJECTED)` line
and it is `fsync(N</srv/jarvis/safety>) = -1 EIO`. Any other placement is a FAIL, not a retry.

### 8.1 Commands `[ROOT]` `[DESTRUCTIVE]`

```bash
# P4-HALT-PRESENT
R reset halt; R write-record "$(R newid)"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-HALT-PRESENT.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-HALT-PRESENT "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-HALT-PRESENT.after"
p4obs P4-HALT-PRESENT "$INV" "$OFF"

# P4-HALT-ABSENT
R reset nohalt; R write-record "$(R newid)"            # [HALT REMOVED]: the helper must recreate it
rcpt "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-HALT-ABSENT.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-HALT-ABSENT "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-HALT-ABSENT.after"
p4obs P4-HALT-ABSENT "$INV" "$OFF"

# P4-F2
R reset halt; R write-record "$(R newid)"              # [HALT RESTORED]
chmod 0600 /etc/jarvis/HALT
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F2.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F2 "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-F2.after"
p4obs P4-F2 "$INV" "$OFF"

# P4-F3
R reset halt; R write-record "$(R newid)"
chmod 0600 /etc/jarvis/HALT; chmod 0600 "$WIT"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F3.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F3 "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" > "$EV/rows/P4-F3.after"
p4obs P4-F3 "$INV" "$OFF"
J readstate | tee "$EV/rows/P4-F3-readstate.json"

# P4-F4 (and P4-ORDER from the same trace)
R reset halt; R write-record "$(R newid)"
chmod 0600 /etc/jarvis/HALT; R witness-foreign; chmod 0640 "$DB"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F4.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F4 "$INV"
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" "$WIT.quarantine.$INV" > "$EV/rows/P4-F4.after"
p4obs P4-F4 "$INV" "$OFF"

# P4-F4-NOSYNC (strace fault injection: first fsync of the traced helper returns EIO)
R reset halt; R write-record "$(R newid)"
chmod 0600 /etc/jarvis/HALT; R witness-foreign; chmod 0640 "$DB"
rcpt /etc/jarvis/HALT "$DB" "$WIT" "$RECORD" > "$EV/rows/P4-F4-NOSYNC.before"
INV=$(R newid); OFF=$(stat -c %s "$ALERTS")
p4run P4-F4-NOSYNC "$INV" -e inject=fsync:error=EIO:when=1
rcpt /etc/jarvis/HALT "$BLOCK" "$DB" "$WIT" "$WIT.quarantine.$INV" > "$EV/rows/P4-F4-NOSYNC.after"
p4obs P4-F4-NOSYNC "$INV" "$OFF"

R reset halt                                            # [HALT RESTORED]: check "halt_equals_orig": true
```

### 8.2 P4 rows

`unconfirmed` lists the helper's `... unconfirmed: ...` stderr lines in order. "[HALT, F1]" means
exactly `["HALT unconfirmed: BindingError: unexpected owner, mode or alias: /etc/jarvis/HALT", "F1 unconfirmed: BindingError: unexpected owner, mode or alias: /etc/jarvis/HALT"]`
(r2: the helper logs the type and `str(exc)`; HALT is 0600 in those cases).

| ID | Evidence | Expected observation | PASS/FAIL |
|---|---|---|---|
| P4-HALT-PRESENT | `P4-HALT-PRESENT.json` | `trace_ok: true`; `rc: 1`; `reason` equals `unknown trip state (FileNotFoundError: [Errno 2] No such file or directory: 'jarvis-clean-exit')` (r2 logged message); `refusal "HALT"`, `halt "HALT_CONFIRMED"`, `restart_block "CONFIRMED"`; `unconfirmed: []`; `opened_witness: false` and `opened_db: false` | [ ] PASS [ ] FAIL |
| P4-HALT-ABSENT | `P4-HALT-ABSENT.json` | `trace_ok: true`; `rc: 1`; `refusal "HALT"`; `halt_stat [0, 0, "0o644"]` and `halt_has_invocation: true` (HALT created containing this invocation_id); `unconfirmed: []` | [ ] PASS [ ] FAIL |
| P4-F2 | `P4-F2.json` | `trace_ok: true`; `rc: 1`; `unconfirmed` == [HALT, F1]; `refusal "F2"`; `halt "HALT_NOT_ASSERTED"`; `witness_text` contains `"state":"TRIPPED"`; `opened_db: false` | [ ] PASS [ ] FAIL |
| P4-F3 | `P4-F3.json` + `P4-F3-readstate.json` | `trace_ok: true`; `rc: 1`; `unconfirmed` == [HALT, F1]; `refusal "F3"`; `setuid_jarvis: true` (a child `setuid(<JU>) = 0`, strace padding allowed); readstate `db: [1, "ACTIVE", "TRIPPED"]` | [ ] PASS [ ] FAIL |
| P4-F4 | `P4-F4.json` | `trace_ok: true`; `rc: 1`; `unconfirmed` == [HALT, F1]; `refusal "F4"`; `witness_stat` null (pathname absent); `quarantine_stat` not null (`...witness.quarantine.<INV>` exists) | [ ] PASS [ ] FAIL |
| P4-ORDER | `P4-F4.json` | `trace_ok: true`; `order_halt_witness_db_quarantine` has four non-null, strictly increasing line indices: HALT access < witness access (F2) < DB access (F3) < witness quarantine rename (F4) | [ ] PASS [ ] FAIL |
| P4-F4-NOSYNC | `P4-F4-NOSYNC.json` | `trace_ok: true`; `injected_on_store: true` (exactly one `(INJECTED)` line, `fsync(N</srv/jarvis/safety>) = -1 EIO`); `unconfirmed` == [HALT, F1, `F4 unconfirmed: OSError: [Errno 5] Input/output error`]; `refusal "NO_REFUSAL_CONFIRMED"`; `halt "HALT_NOT_ASSERTED"`; `rc: 1` | [ ] PASS [ ] FAIL |

---

## 9. Final checks, cleanup and evidence (3 IDs)

### 9.0 Emergency HALT restore (only under General rule 4) `[ROOT]`

This changes no unit. It only puts the original HALT bytes back.

```bash
install -o root -g root -m 0644 /root/b6m/HALT.orig /etc/jarvis/HALT && cmp /etc/jarvis/HALT /root/b6m/HALT.orig && stat -c '%n %U:%G %a' /etc/jarvis/HALT
```

### 9.1 Final state `[ROOT]`

Skip `R reset halt` if General rule 4 or the S0/S1/S2 stop rules applied (no unit operation
after a rejection); use Section 9.0 instead.

```bash
R reset halt
row FINAL-HALT bash -c 'cmp /etc/jarvis/HALT /root/b6m/HALT.orig && echo SAME-BYTES; stat -c "%n %U:%G %a %F" /etc/jarvis/HALT'
row FINAL-DAEMON bash -c 'echo "is-enabled=[$(systemctl is-enabled jarvis.service)] is-active=[$(systemctl is-active jarvis.service)]"'
row FINAL-MOUNTS awk '$5=="/"{r++} $5 ~ /^\/srv\/b6p1(\/|$)/ {print "LEFTOVER", $5} END {print "root_mount_rows=" r+0}' /proc/self/mountinfo
```

| ID | Expected | PASS/FAIL |
|---|---|---|
| FINAL-HALT | `SAME-BYTES`; HALT `root:root 644` regular (empty) file: present, with bytes equal to the pre-run HALT | [ ] PASS [ ] FAIL |
| FINAL-DAEMON | `is-enabled=[disabled]` exactly and `is-active=[inactive]` or `[failed]` | [ ] PASS [ ] FAIL |
| FINAL-MOUNTS | `root_mount_rows=` at least `1` (the table was read and parsed) and no `LEFTOVER` line (neither `/srv/b6p1/store/mnt.w` nor `/srv/b6p1/d-bind` nor any mount under `/srv/b6p1` remains) | [ ] PASS [ ] FAIL |

### 9.2 Cleanup `[ROOT]`

```bash
pgrep -af 'b6manual/drv.py' || echo "no driver process"
pgrep -af b6proof-fixture || echo "no fixture process"
systemctl list-units --all 'jarvis*' --no-pager
rm -f /run/b6m/req /run/b6m/ack && rmdir /run/b6m           # [DESTRUCTIVE] only the FIFOs this checklist made
nft list table inet b6proof | grep -c 'policy drop'
```

Expected: `no driver process`; `no fixture process`; `jarvis.service` and any alert instance
`inactive` or `failed` (none `active` or `activating`); the egress count `1` (the block stays
until power-off). Leave the store, fixtures and units in place: the VM is discarded, not cleaned
for reuse.

### 9.3 Evidence package `[ROOT]`

```bash
exit                                  # ends the `script` recording shell; you are back in the root shell
sha256sum /root/b6m/session.log | tee /root/b6m/session.log.sha256
# Local alert records and the boot journal (required by the Council draft-exit condition; as the kit's finalize()).
cp -a /var/log/b6proof-alerts.jsonl /root/b6m/alerts.jsonl
journalctl -b -u jarvis.service -u 'jarvis-halt-alert@*' -o short-precise --no-pager > /root/b6m/journal-boot.txt
tar -C /root --exclude=b6m/src --exclude=b6m/tree -czf /root/b6m-evidence.tar.gz b6m
sha256sum /root/b6m-evidence.tar.gz
install -o "$SUDO_USER" -m 0644 /root/b6m-evidence.tar.gz "/home/$SUDO_USER/b6m-evidence.tar.gz"
```

On your workstation (the SSH session is still established; nothing on the VM connects out):

```bash
scp -P 2222 <vm-user>@127.0.0.1:b6m-evidence.tar.gz .
sha256sum b6m-evidence.tar.gz          # must equal the value printed on the VM
tar -tzvf b6m-evidence.tar.gz | awk '{print $1, $6}' | grep -Ev '^[d-][rwx-]{9} b6m(/|$)' || echo "archive members OK"
```

Expected: identical SHA-256 on both sides; `archive members OK` (only plain files and directories
under `b6m/`, no links, absolute paths or `..`). Extract only after that check.

### 9.4 Power off

```bash
systemctl poweroff
```

**Leave the VM powered off. Do not reuse it.** Deleting it is a separate owner decision after the
evidence is accepted.

---

## 10. NOT_TESTED labels (never PASS)

Record these six rows exactly as `NOT_TESTED` in the evidence table.

| ID | Reason |
|---|---|
| NT-B0B3 | B0-B3 ceremony and custody need HP authorization, a custody record and writer quiescence. No ceremony adapter exists |
| NT-OFFHOST | Off-host alert delivery and outage: no reviewed transport exists. The local stub captured the event only |
| NT-RELEASE | HP-only release (P4/C4) is not implemented in the draft |
| NT-G5 | The real daemon entry point and shutdown hook are held by G5. The fixture ExecStart stands in |
| NT-B4 | The B4 target host is deferred. This is a disposable VM |
| NT-MIGRATION | Migration, backup/restore, ceremony interruption and post-failure inventory are outside the P1-P4 scope |

---

## 11. Evidence template

Fill one row per ID. "Command" is the section reference. "Key output" quotes the decisive values
(for FAIL rows: the exact observation). Attach the archive from 9.3 (it contains
`header.txt`, `session.log`, `session.log.sha256`, `rows/`, `strace/`, `coordinator.log`, `alerts.jsonl`
(local alert records), `journal-boot.txt` (boot journal for `jarvis.service` and
`jarvis-halt-alert@*`), receipts and the pristine store copies) and state its SHA-256.

Run header: VM hostname: ____ | hypervisor and version: ____ | fresh install or linked clone (base snapshot description checked): ____ | `uname -r`: ____ | `systemctl --version` (first line, from `header.txt`, 3.2a): ____ |
`python3 -VV`: ____ | SQLite version: ____ | commit `80c9f5cffd5081e3c153b892594c08546220d861` confirmed: [ ] |
driver SHA-256 confirmed: [ ] | session.log SHA-256: ____ | archive SHA-256: ____ | start/end time: ____ | operator typos re-run (IDs): ____

| ID | Command | Exit code | Key output | PASS/FAIL |
|---|---|---|---|---|
| S0-DAEMON-DISABLED | 4.4 | | | |
| S1-COMMIT | 4.5 | | | |
| S1-LF | 4.5 | | | |
| S2-ARTIFACTS | 4.7 | | | |
| S2-UNIT | 4.8 | | | |
| S2-ENROLLED | 4.10 | | | |
| P1-POS-PIN | 5.2 | | | |
| P1-POS-OPEN | 5.2 | | | |
| P1-POS-DBOPEN | 5.2 | | | |
| P1-POS-DAEMON | 5.2 | | | |
| P1-POS-SQLFD | 5.2 | | | |
| P1-MOUNTID | 5.2 | | | |
| P1-R-UID | 5.2 | | | |
| P1-R-GID | 5.2 | | | |
| P1-R-MODE | 5.2 | | | |
| P1-R-ACL-WIDE | 5.2 | | | |
| P1-R-ACL-NARROW | 5.2 | | | |
| P1-R-SYMLINK | 5.2 | | | |
| P1-R-HARDLINK | 5.2 | | | |
| P1-R-FILEMOUNT | 5.2 | | | |
| P1-R-DIR-UID | 5.2 | | | |
| P1-R-DIR-GID | 5.2 | | | |
| P1-R-DIR-GID-POLICY | 5.2 | | | |
| P1-R-DIR-MODE | 5.2 | | | |
| P1-R-DIR-ACL | 5.2 | | | |
| P1-R-DIR-WANC | 5.2 | | | |
| P1-R-DIR-SYMLINK | 5.2 | | | |
| P1-R-DIR-MOUNT | 5.2 | | | |
| P1-R-REPLACED | 5.3 | | | |
| P1-R-DAEMON-UID | 5.2 | | | |
| P1-R-DAEMON-GID | 5.2 | | | |
| P1-R-DAEMON-CAPS | 5.2 | | | |
| P1-R-SQLFD-STALE | 5.2 | | | |
| P1-R-SQLFD-MOUNT | 5.2 | | | |
| P1-MP-POS-SELF | 5.2 | | | |
| P1-MP-POS-NESTED | 5.2 | | | |
| P1-MP-R-DIFFDIR | 5.2 | | | |
| P1-MP-R-SUBDIR | 5.2 | | | |
| P1-MP-R-PARENT | 5.2 | | | |
| P1-MP-R-TMPFS | 5.2 | | | |
| P1-MP-R-OVERLAY | 5.2 | | | |
| P1-MP-R-STACKED | 5.2 | | | |
| P1-MP-R-IDMAP | 5.2 | | | |
| P1-MP-R-NESTED-FOREIGN | 5.2 | | | |
| P1-MP-R-MI-MALFORMED | 5.2 | | | |
| P1-MP-R-MI-UNREADABLE | 5.2 | | | |
| P2-STATUS-BASE | 6.1 | | | |
| P2-WAL-SIDECARS | 6.2 | | | |
| P2-WAL-STATUS | 6.2 | | | |
| P2-FD-READ | 6.2 | | | |
| P2-SUB-SWAP-READ | 6.3 | | | |
| P2-SUB-STATUS-REFUSED | 6.3 | | | |
| P2-SUB-SWAP-TRIP | 6.4 | | | |
| P2-SUB-TRIP-UNCONFIRMED | 6.4 | | | |
| P2-SUB-REPL-UNCHANGED | 6.4 | | | |
| P2-SUB-ORIG-ARMED | 6.4 | | | |
| P2-TRIP-CONFIRMED | 6.5 | | | |
| P2-FD-TRIP | 6.5 | | | |
| P2-STATUS-AFTER-TRIP | 6.5 | | | |
| P3-RB-ABSENT | 7.1 | | | |
| P3-RB-PRESENT | 7.1 | | | |
| P3-RB-BADMODE | 7.1 | | | |
| P3-RB-UNPROTECTED | 7.1 | | | |
| P3-DC-RELEASED | 7.2 | | | |
| P3-DC-MARKER | 7.2 | | | |
| P3-DC-NOMARKER | 7.2 | | | |
| P3-DC-STALE | 7.2 | | | |
| P3-DC-REUSED | 7.2 | | | |
| P3-SD-HALTREFUSE | 7.3 | | | |
| P3-SD-EXIT78 | 7.4 | | | |
| P3-MARKER-RECORD | 7.4 | | | |
| P3-SD-EXIT1 | 7.4 | | | |
| P3-SD-CLEAN-1 | 7.5 | | | |
| P3-SD-CLEAN-2 | 7.5 | | | |
| P3-SD-CLEAN-NS-1 | 7.5 | | | |
| P3-SD-CLEAN-NS-2 | 7.5 | | | |
| P3-SD-MOUNTINFO | 7.6 | | | |
| P3-SD-DAEMON-TRIP | 7.7 | | | |
| P3-SD-FOREIGN-BIND | 7.8 | | | |
| P4-HALT-PRESENT | 8.1 | | | |
| P4-HALT-ABSENT | 8.1 | | | |
| P4-F2 | 8.1 | | | |
| P4-F3 | 8.1 | | | |
| P4-F4 | 8.1 | | | |
| P4-ORDER | 8.1 | | | |
| P4-F4-NOSYNC | 8.1 | | | |
| FINAL-HALT | 9.1 | | | |
| FINAL-DAEMON | 9.1 | | | |
| FINAL-MOUNTS | 9.1 | | | |
| NT-B0B3 | - | - | - | NOT_TESTED |
| NT-OFFHOST | - | - | - | NOT_TESTED |
| NT-RELEASE | - | - | - | NOT_TESTED |
| NT-G5 | - | - | - | NOT_TESTED |
| NT-B4 | - | - | - | NOT_TESTED |
| NT-MIGRATION | - | - | - | NOT_TESTED |

Totals: PASS ____ / 89, FAIL ____, NOT EXECUTED ____, NOT_TESTED 6. Run verdict (PASS only if
89/89 PASS): ____

---

## Appendix A. Driver `/root/b6m/drv.py` (paste as one block; SHA-256 `78ac06ff8718e25f79e3660ca02699608673f117c13be91b0947c796a65a8cf4`)

```bash
cat > /root/b6m/drv.py <<'B6DRV_EOF'
#!/usr/bin/python3 -I
"""B6 manual-checklist driver. DISPOSABLE Ubuntu 24.04 VM ONLY.

Transcribed from the parked B6 proof kit (b6proof-guest.py): the P1/P2 drivers,
the root rename coordinator, verify_units, reset_state, write_root_file, the
strace descriptor parser and the journal predicates. It performs NO launcher,
DMI or nonce authentication: the human operator is the authority, on a
disposable VM. Jarvis routes run under setpriv; every other route needs root.
r2 (Council 1208-r1): P1 mount-policy probes, MI/FB unit variants, unit-trip and
mountinfo parsers, strace returns with column padding.
"""

import json
import os
import pwd
import re
import secrets
import sqlite3
import stat
import subprocess
import sys
import time
from contextlib import closing
from dataclasses import asdict
from pathlib import Path

APP = Path("/srv/jarvis/app")
ANCHOR = Path("/etc/jarvis")
HALT = ANCHOR / "HALT"
BLOCK = ANCHOR / "RESTART_BLOCK"
STORE = Path("/srv/jarvis/safety")
DB = STORE / "jarvis_safety.db"
WITNESS = Path(f"{DB}.witness")
P2_REPL = STORE / "jarvis_safety.db.b6repl"
P2_ASIDE = STORE / "jarvis_safety.db.b6aside"
MARKER = Path("/srv/jarvis/data/jarvis-clean-exit")
RECORD = Path("/var/lib/jarvis-interlock/last-invocation")
LIBEXEC = Path("/usr/local/libexec")
DROPIN_DIR = Path("/etc/systemd/system/jarvis.service.d")
NS_DROPIN = DROPIN_DIR / "30-b6proof-nosandbox.conf"
FB_DROPIN = DROPIN_DIR / "40-b6proof-foreignbind.conf"
MI_DROPIN = DROPIN_DIR / "50-b6proof-mountinfo.conf"
ALERT_UNIT = "jarvis-halt-alert@jarvis.service.service"
FIXTURE = LIBEXEC / "b6proof-fixture"
MODE_FILE = Path("/etc/b6proof-mode")
ALERTS = Path("/var/log/b6proof-alerts.jsonl")
EVD = Path("/root/b6m")
PRISTINE = EVD / "pristine"
HALT_ORIG = EVD / "HALT.orig"
RUN = Path("/run/b6m")
REQ, ACK = RUN / "req", RUN / "ack"
P1 = Path("/srv/b6p1")
P1_STORE = P1 / "store"
BUSY = ("active", "activating", "deactivating", "reloading")

HALT_GATE_ARGV = ('/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; '
                  'exit 3; fi')
# Kit EXPECT_UNIT, plus three properties added after review r3 (gate 3): Environment,
# RestartForceExitStatus, SuccessExitStatus must be empty. r2: ReadWritePaths follows the
# runbook at 80c9f5c; BindPaths must be empty outside the FB variant.
EXPECT_UNIT = {
    "Type": "simple", "User": "jarvis", "Group": "jarvis", "SupplementaryGroups": "", "DynamicUser": "no",
    "WorkingDirectory": "/srv/jarvis/app", "EnvironmentFiles": "/etc/jarvis/jarvis.env (ignore_errors=no)",
    "Restart": "on-failure", "RestartUSec": "10s", "RestartPreventExitStatus": "78",
    "StartLimitIntervalUSec": "10min", "StartLimitBurst": "3",
    "OnFailure": "jarvis-halt-alert@jarvis.service.service", "OnSuccess": "",
    "ExecCondition": "", "ExecStartPost": "", "ExecReload": "", "ExecStop": "", "ExecStopPost": "",
    "NoNewPrivileges": "yes", "AmbientCapabilities": "", "CapabilityBoundingSet": "",
    "ProtectSystem": "strict", "ProtectHome": "yes", "PrivateTmp": "yes",
    "ReadWritePaths": "/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety "
                      "/var/lib/jarvis-interlock", "BindPaths": "",
    "ProtectKernelTunables": "yes", "ProtectKernelModules": "yes", "ProtectControlGroups": "yes",
    "RestrictSUIDSGID": "yes", "UnitFileState": "disabled",
    "Environment": "", "RestartForceExitStatus": "", "SuccessExitStatus": "",
}
NS_CHANGES = {"ProtectSystem": "no", "ReadWritePaths": ""}
# r2 variants: at most one fixture drop-in at a time, each with its own exact difference.
FB_CHANGES = {"BindPaths": ("/srv/b6p1/foreign:/srv/jarvis/data", "/srv/b6p1/foreign:/srv/jarvis/data:norbind")}
MI_PRE = ("/usr/bin/cat", "/usr/bin/cat /proc/self/mountinfo", "privileged")
VARIANTS = {NS_DROPIN: "NS", FB_DROPIN: "FB", MI_DROPIN: "MI"}
VARIANT_TEXT = {None: "", "NS": " (NS variant: only ProtectSystem=no and ReadWritePaths= differ)",
                "FB": " (FB variant: only BindPaths= differs)",
                "MI": " (MI variant: only a fourth ExecStartPre +/usr/bin/cat /proc/self/mountinfo is added)"}
EXPECT_ALERT = {"Type": "oneshot", "User": "", "Group": "", "TimeoutStartUSec": "3min", "OnFailure": "",
                "ExecStartPre": "", "ExecStartPost": "", "ExecStop": "", "ExecStopPost": "", "ExecCondition": "",
                "Restart": "no"}


def jarvis_ids():
    entry = pwd.getpwnam("jarvis")
    return entry.pw_uid, entry.pw_gid


def lst(path):
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return None
    return [info.st_uid, info.st_gid, oct(stat.S_IMODE(info.st_mode))]


def canonical(record):
    return (json.dumps(record, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def emit(obj):
    print(json.dumps(obj, default=str), flush=True)


def creds():
    return [list(os.getresuid()), list(os.getresgid()), os.getgroups()]


def need_root():
    if os.geteuid() != 0:
        sys.exit("REFUSED: this route requires root")


def need_jarvis():
    juid, jgid = jarvis_ids()
    if os.getresuid() != (juid,) * 3 or os.getresgid() != (jgid,) * 3 or os.getgroups():
        sys.exit("REFUSED: run this route as jarvis via setpriv --clear-groups")


def core():
    sys.path.insert(0, str(APP))
    from core import safety, safety_binding
    return safety, safety_binding


def coord(command):
    with open(REQ, "w", encoding="ascii") as handle:
        handle.write(command + "\n")
    with open(ACK, encoding="ascii") as handle:
        reply = json.loads(handle.readline())
    if not reply.get("ok"):
        raise RuntimeError(f"coordinator refused {command}: {reply}")
    return reply


def write_root_file(path, data, mode, uid=0, gid=0):
    path = Path(path)
    temporary = path.with_name(f".{path.name}.b6tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.write(fd, data)
        os.fchown(fd, uid, gid)
        os.fchmod(fd, mode)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(temporary, path)


# ------------------------------------------------------------ P1 (one probe per call)

ROOT_P1 = {"P1-R-DAEMON-CAPS", "P1-R-DIR-GID-POLICY"}


def p1(cid):
    if (os.geteuid() == 0) != (cid in ROOT_P1):
        sys.exit(f"REFUSED: {cid} runs as {'root' if cid in ROOT_P1 else 'jarvis'}")
    if cid not in ROOT_P1:
        need_jarvis()
    safety, b = core()
    juid, jgid = jarvis_ids()

    def pin(path):
        with b.pin_directory(path, writable_group=jgid) as directory:
            directory.verify()
            return directory.mount

    def store_file(name, uid, mode):
        with b.pin_directory(P1_STORE, writable_group=jgid) as directory:
            fd = directory.checked_open(name, uid=uid, gid=jgid, mode=mode)
            try:
                return list(b.identity(os.fstat(fd)))
            finally:
                os.close(fd)

    def binding_for(uid, gid):
        return b.SafetyBinding(b.ANCHOR / b.MANIFEST, P1_STORE / "x.db", P1_STORE / "x.db.witness",
                               b.ANCHOR / b.HALT, "0" * 32, uid, gid, "0" * 64, b.SELF_BIND)

    def sqlfd(path, stale=False):
        with b.pin_directory(P1_STORE, writable_group=jgid) as directory:
            expected = directory.stat("ok.db")
            if stale:
                conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
                before = safety._sqlite_descriptor_identities()
            else:
                before = safety._sqlite_descriptor_identities()
                conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            try:
                safety.verify_sqlite_descriptor(directory, expected, before)
                return conn.execute("SELECT count(*) FROM t").fetchone()[0]
            finally:
                conn.close()

    def mount_ids():
        ids = []
        for path in ("/", str(P1_STORE), str(P1 / "d-bind")):
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
            try:
                ids.append(b.mount_id(fd))
            finally:
                os.close(fd)
        return ids

    def replaced():
        with b.pin_directory(P1 / "repl", writable_group=jgid) as directory:
            coord("p1-replace")
            directory.verify()

    def root_mount():
        fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
        try:
            return b.mount_id(fd)
        finally:
            os.close(fd)

    def pin_bind(path):
        with b.pin_directory(path, writable_group=jgid, mount_policy=b.SELF_BIND) as directory:
            directory.verify()
            return [directory.mount, root_mount()]

    def pin_table(name):
        b.MOUNTINFO = str(P1 / name)
        return pin_bind(P1 / "m-self")

    table = {
        "P1-POS-PIN": lambda: pin(P1_STORE),
        "P1-POS-OPEN": lambda: store_file("ok.w", juid, 0o640),
        "P1-POS-DBOPEN": lambda: store_file("ok.db", 0, 0o660),
        "P1-POS-DAEMON": lambda: binding_for(juid, jgid).require_daemon(),
        "P1-POS-SQLFD": lambda: sqlfd(P1_STORE / "ok.db"),
        "P1-MOUNTID": mount_ids,
        "P1-R-UID": lambda: store_file("baduid.w", juid, 0o640),
        "P1-R-GID": lambda: store_file("badgid.w", juid, 0o640),
        "P1-R-MODE": lambda: store_file("badmode.w", juid, 0o640),
        "P1-R-ACL-WIDE": lambda: store_file("aclwide.w", juid, 0o640),
        "P1-R-ACL-NARROW": lambda: store_file("aclnarrow.w", juid, 0o640),
        "P1-R-SYMLINK": lambda: store_file("link.w", juid, 0o640),
        "P1-R-HARDLINK": lambda: store_file("hl1.w", juid, 0o640),
        "P1-R-FILEMOUNT": lambda: store_file("mnt.w", juid, 0o640),
        "P1-R-DIR-UID": lambda: pin(P1 / "d-baduid"),
        "P1-R-DIR-GID": lambda: pin(P1 / "d-badgid"),
        "P1-R-DIR-GID-POLICY": lambda: pin(P1 / "d-badgid"),
        "P1-R-DIR-MODE": lambda: pin(P1 / "d-badmode"),
        "P1-R-DIR-ACL": lambda: pin(P1 / "d-acl"),
        "P1-R-DIR-WANC": lambda: pin(P1 / "d-wanc" / "child"),
        "P1-R-DIR-SYMLINK": lambda: pin(P1 / "d-link"),
        "P1-R-DIR-MOUNT": lambda: pin(P1 / "d-bind"),
        "P1-R-REPLACED": replaced,
        "P1-R-DAEMON-UID": lambda: binding_for(juid + 1, jgid).require_daemon(),
        "P1-R-DAEMON-GID": lambda: binding_for(juid, jgid + 1).require_daemon(),
        "P1-R-DAEMON-CAPS": lambda: binding_for(0, 0).require_daemon(),
        "P1-R-SQLFD-STALE": lambda: sqlfd(P1_STORE / "ok.db", stale=True),
        "P1-R-SQLFD-MOUNT": lambda: sqlfd(P1 / "d-bind" / "ok.db"),
        "P1-MP-POS-SELF": lambda: pin_bind(P1 / "m-self"),
        "P1-MP-POS-NESTED": lambda: pin_bind(P1 / "m-nest" / "store"),
        "P1-MP-R-DIFFDIR": lambda: pin_bind(P1 / "m-diff"),
        "P1-MP-R-SUBDIR": lambda: pin_bind(P1 / "m-sub"),
        "P1-MP-R-PARENT": lambda: pin_bind(P1 / "m-par" / "child"),
        "P1-MP-R-TMPFS": lambda: pin_bind(P1 / "m-tmpfs"),
        "P1-MP-R-OVERLAY": lambda: pin_bind(P1 / "m-ovl"),
        "P1-MP-R-STACKED": lambda: pin_bind(P1 / "m-stack"),
        "P1-MP-R-IDMAP": lambda: pin_bind(P1 / "m-idmap"),
        "P1-MP-R-NESTED-FOREIGN": lambda: pin_bind(P1 / "m-nf" / "store"),
        "P1-MP-R-MI-MALFORMED": lambda: pin_table("mi-malformed"),
        "P1-MP-R-MI-UNREADABLE": lambda: pin_table("mi-unreadable"),
    }
    fn = table[cid]
    try:
        detail = fn()
    except BaseException as exc:
        emit({"id": cid, "creds": creds(), "raised": True, "type": type(exc).__name__, "msg": str(exc),
              "errno": getattr(exc, "errno", None)})
    else:
        emit({"id": cid, "creds": creds(), "raised": False, "detail": detail})


# ------------------------------------------------------------ jarvis drivers (P2, readstate)

def status_json(switch):
    result = switch.status()
    return {"halted": result.halted, "sources": [s.value for s in result.sources], "detail": result.detail}


def trip_json(result, raised):
    return {"raised": raised, "code": result.code, "witness": asdict(result.witness),
            "database": asdict(result.database)}


def drv_readstate():
    safety, b = core()
    out = {"creds": creds()}
    try:
        current = b.load_binding()
    except Exception as exc:
        return {**out, "binding_error": f"{type(exc).__name__}: {exc}"}
    try:
        out["db"] = list(safety._read_db(current))
    except Exception as exc:
        out["db_error"] = f"{type(exc).__name__}: {exc}"
    try:
        with current.store() as directory:
            out["witness"] = current.read_witness(directory)
    except Exception as exc:
        out["witness_error"] = f"{type(exc).__name__}: {exc}"
    return out


def drv_p2_status():
    safety, _ = core()
    return {"pid": os.getpid(), **status_json(safety.KillSwitch(_defer_status=True))}


def drv_p2_status_wal():
    safety, b = core()
    current = b.load_binding()
    ready_r, ready_w = os.pipe()
    done_r, done_w = os.pipe()
    pid = os.fork()
    if pid == 0:
        try:
            os.close(ready_r)
            os.close(done_w)
            conn = sqlite3.connect(str(current.db), timeout=5)
            mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
            conn.execute("SELECT count(*) FROM safety_state").fetchone()
            os.write(ready_w, mode.encode("ascii")[:16])
            os.close(ready_w)
            os.read(done_r, 1)
            conn.close()
        finally:
            os._exit(0)
    os.close(ready_w)
    os.close(done_r)
    holder_mode = os.read(ready_r, 16).decode("ascii")
    os.close(ready_r)
    sidecars = {suffix: lst(f"{current.db}{suffix}") for suffix in ("-wal", "-shm")}
    try:
        result = status_json(safety.KillSwitch(_defer_status=True))
        after = {suffix: lst(f"{current.db}{suffix}") for suffix in ("-wal", "-shm")}
    finally:
        os.close(done_w)
        os.waitpid(pid, 0)
    return {"pid": os.getpid(), "holder_pid": pid, "holder_journal_mode": holder_mode,
            "sidecars_during_status": sidecars, "sidecars_after_status": after, **result}


def substituting(record):
    real = sqlite3.connect

    def connect(*args, **kwargs):
        if record.get("used"):
            return real(*args, **kwargs)
        record["used"] = True
        record["swap"] = coord("p2-swap")
        try:
            conn = real(*args, **kwargs)
            record["ino_at_connect"] = os.stat(DB).st_ino
            return conn
        finally:
            record["restore"] = coord("p2-restore")

    return real, connect


def drv_p2_sub(trip):
    safety, _ = core()
    record = {}
    real, sqlite3.connect = substituting(record)
    try:
        switch = safety.KillSwitch(_defer_status=True)
        if not trip:
            return {"pid": os.getpid(), **status_json(switch), "substitution": record}
        try:
            result = trip_json(switch.trip("b6proof P2 substitution", by="b6proof"), False)
        except safety.TripPersistenceError as exc:
            result = trip_json(exc.result, True)
        return {"pid": os.getpid(), **result, "substitution": record}
    finally:
        sqlite3.connect = real


def drv_p2_trip():
    safety, _ = core()
    switch = safety.KillSwitch(_defer_status=True)
    try:
        result = trip_json(switch.trip("b6proof P2 trip", by="b6proof"), False)
    except safety.TripPersistenceError as exc:
        result = trip_json(exc.result, True)
    return {"pid": os.getpid(), **result}


JARVIS_DRIVERS = {
    "readstate": drv_readstate,
    "p2-status": drv_p2_status,
    "p2-status-wal": drv_p2_status_wal,
    "p2-sub-status": lambda: drv_p2_sub(False),
    "p2-sub-trip": lambda: drv_p2_sub(True),
    "p2-trip": drv_p2_trip,
}


# ------------------------------------------------------------ root: coordinator

def coordinator(count):
    need_root()
    juid, jgid = jarvis_ids()

    def p1_replace():
        old = os.stat(P1 / "repl").st_ino
        os.rename(P1 / "repl", P1 / "repl.old")
        os.mkdir(P1 / "repl")
        os.chown(P1 / "repl", 0, jgid)
        os.chmod(P1 / "repl", 0o1770)
        return {"old_ino": old, "new_ino": os.stat(P1 / "repl").st_ino}

    def p2_swap():
        orig = os.stat(DB).st_ino
        os.rename(DB, P2_ASIDE)
        os.rename(P2_REPL, DB)
        return {"orig_ino": orig, "now_ino": os.stat(DB).st_ino}

    def p2_restore():
        os.rename(DB, P2_REPL)
        os.rename(P2_ASIDE, DB)
        return {"now_ino": os.stat(DB).st_ino, "repl_ino": os.stat(P2_REPL).st_ino}

    actions = {"p1-replace": p1_replace, "p2-swap": p2_swap, "p2-restore": p2_restore}
    for _ in range(count):
        with open(REQ, encoding="ascii") as handle:
            command = handle.readline().strip()
        try:
            reply = {"ok": True, **actions[command]()}
        except Exception as exc:
            reply = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        with open(EVD / "coordinator.log", "a", encoding="utf-8") as handle:
            handle.write(f"{time.time():.3f} {command} {json.dumps(reply)}\n")
        with open(ACK, "w", encoding="ascii") as handle:
            handle.write(json.dumps(reply) + "\n")
    print(f"COORDINATOR DONE ({count} request(s))", flush=True)


# ------------------------------------------------------------ root: effective units, gated start/stop/reset

def unit_show(unit, props):
    out = subprocess.run(["systemctl", "show", "--all", unit, "-p", ",".join(props)],
                         capture_output=True, text=True).stdout
    values = {}
    for line in out.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = f"{values[key]} {value}" if key in values else value
    return values


def exec_entries(value):
    """[(path, argv, flags)]; an entry that cannot be parsed is returned as <UNPARSED> (r3 gate 3)."""
    blocks = re.findall(r"\{ (path=.*?) \}", value)
    out = []
    for entry in blocks:
        match = re.match(r"path=(.*?) ; argv\[\]=(.*?) ; (?:flags=(.*?) ; )?", entry + " ; ")
        out.append((match.group(1), match.group(2), match.group(3) or "") if match else ("<UNPARSED>", entry, ""))
    if value.count("{ path=") != len(blocks):
        out.append(("<UNPARSED>", value, ""))
    return out


def verify_units(variant):
    expected = {**EXPECT_UNIT, **{"NS": NS_CHANGES, "FB": FB_CHANGES}.get(variant, {})}
    props = unit_show("jarvis.service", tuple(expected) + ("ExecStartEx", "ExecStartPreEx"))
    diffs = [f"{k}: {props.get(k, '<missing>')!r} != {v!r}" for k, v in expected.items()
             if props.get(k, "") not in (v if type(v) is tuple else (v,))]
    start = exec_entries(props.get("ExecStartEx", ""))
    want_start = [(str(FIXTURE), str(FIXTURE), "")]
    if start != want_start:
        diffs.append(f"ExecStart {start} != {want_start}")
    pre = exec_entries(props.get("ExecStartPreEx", ""))
    want_pre = [("/bin/sh", HALT_GATE_ARGV, ""),
                (str(LIBEXEC / "jarvis-restart-block-check"), str(LIBEXEC / "jarvis-restart-block-check"), "privileged"),
                (str(LIBEXEC / "jarvis-death-check"), str(LIBEXEC / "jarvis-death-check"), "privileged")]
    if variant == "MI":
        want_pre.append(MI_PRE)
    if pre != want_pre:
        diffs.append(f"ExecStartPre {pre} != {want_pre}")
    alert = unit_show(ALERT_UNIT, tuple(EXPECT_ALERT) + ("ExecStartEx",))
    diffs += [f"alert {k}: {alert.get(k, '<missing>')!r} != {v!r}" for k, v in EXPECT_ALERT.items()
              if alert.get(k, "") != v]
    alert_start = exec_entries(alert.get("ExecStartEx", ""))
    want_alert = [(str(LIBEXEC / "jarvis-death-check"), f"{LIBEXEC / 'jarvis-death-check'} --alert", "")]
    if alert_start != want_alert:
        diffs.append(f"alert ExecStart {alert_start} != {want_alert}")
    return diffs


def gate():
    """Fresh verification before EVERY start, stop or reset; never a cached flag (r3 gate 3)."""
    present = [name for path, name in VARIANTS.items() if path.exists()]
    variant = present[0] if len(present) == 1 else None
    diffs = verify_units(variant) + ([f"more than one fixture drop-in present: {present}"] if len(present) > 1 else [])
    if diffs:
        print("UNIT ALLOWLIST FAILED - NO start, stop, reset-failed or reset was issued. STOP THE CHECKLIST.")
        for diff in diffs:
            print("  DIFF", diff)
        sys.exit(3)
    print("UNIT OK" + VARIANT_TEXT[variant], flush=True)


def active(unit):
    return subprocess.run(["systemctl", "show", "-p", "ActiveState", "--value", unit],
                          capture_output=True, text=True).stdout.strip()


def settle(timeout=240):
    end = time.time() + timeout
    while time.time() < end:
        states = {u: active(u) for u in ("jarvis.service", ALERT_UNIT)}
        if all(s not in BUSY for s in states.values()):
            print(f"SETTLED {states}", flush=True)
            return True
        time.sleep(2)
    print("WARNING: units did not settle; record this and STOP", flush=True)
    return False


def start():
    need_root()
    gate()
    rc = subprocess.run(["systemctl", "start", "jarvis.service"], timeout=180).returncode
    print(f"START_RC={rc}", flush=True)


def stop():
    need_root()
    gate()
    subprocess.run(["systemctl", "stop", "jarvis.service"])
    if not settle():
        sys.exit(4)


def reset(halt):
    """Kit reset_state(): gated stop, reset-failed, pristine store, no block/marker, RELEASED record, HALT."""
    need_root()
    stop()
    for unit in ("jarvis.service", ALERT_UNIT):
        subprocess.run(["systemctl", "reset-failed", unit])
    for entry in os.listdir(STORE):
        os.unlink(STORE / entry)
    for name in (DB.name, WITNESS.name):
        subprocess.run(["cp", "-a", str(PRISTINE / name), str(STORE / name)], check=True)
    for path in (BLOCK, MARKER):
        if os.path.lexists(path):
            os.unlink(path)
    write_root_file(RECORD, b"RELEASED\n", 0o600)
    if halt:
        write_root_file(HALT, HALT_ORIG.read_bytes(), 0o644)
    elif os.path.lexists(HALT):
        os.unlink(HALT)
    emit({"reset": "halt" if halt else "nohalt", "store": sorted(os.listdir(STORE)), "db": lst(DB),
          "witness": lst(WITNESS), "halt": lst(HALT),
          "halt_equals_orig": HALT.exists() and HALT.read_bytes() == HALT_ORIG.read_bytes(),
          "block": lst(BLOCK), "marker": lst(MARKER), "record": RECORD.read_bytes().decode("ascii", "replace")})


# ------------------------------------------------------------ root: enrollment and fixture writers

def load_maintenance():
    import runpy
    return runpy.run_path(str(LIBEXEC / "jarvis-safety-maintenance"), run_name="_cp0708_installed")


def enroll():
    need_root()
    m = load_maintenance()
    b, safety = m["binding"], m["safety"]
    m["assert_flag"]("RESTART_BLOCK", {"b6proof": "enrollment"})
    current = b.load_binding()
    if current.db != DB or current.witness != WITNESS or not current.halt_present():
        sys.exit("unexpected binding or HALT absent")
    fd = os.open(DB, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.fchown(fd, 0, current.gid)
    os.fchmod(fd, 0o660)
    os.close(fd)
    with closing(sqlite3.connect(DB, isolation_level=None)) as conn:
        if conn.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
            sys.exit("WAL mode unavailable")
        m["_transition"](conn, current, "P1")
    m["stage_armed_witness"](current, 1)
    with closing(sqlite3.connect(DB, isolation_level=None)) as conn:
        m["_transition"](conn, current, "ACTIVE")
    left = [s for s in ("-wal", "-shm", "-journal") if os.path.lexists(f"{DB}{s}")]
    if left:
        sys.exit(f"root-owned SQLite sidecars remain: {left}")
    snapshot = safety._read_db(current)
    with current.store() as directory:
        witness = current.read_witness(directory)
    if snapshot != (1, "ACTIVE", "ARMED") or witness["epoch"] != 1 or witness["state"] != "ARMED":
        sys.exit(f"enrollment read-back failed: {snapshot} {witness}")
    os.unlink(BLOCK)
    emit({"db": list(snapshot), "witness": witness, "manifest_sha256": current.digest})


def flag(name):
    need_root()
    load_maintenance()["assert_flag"](name, {"b6proof": name})
    emit({"flag": name, "stat": lst(ANCHOR / name)})


def boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def write_marker(invocation):
    need_root()
    juid, jgid = jarvis_ids()
    write_root_file(MARKER, canonical({"invocation_id": invocation, "boot_id": boot_id(), "trip_state": "NONE"}),
                    0o640, juid, jgid)
    emit({"marker": MARKER.read_bytes().decode("ascii"), "stat": lst(MARKER)})


def write_record(invocation):
    need_root()
    write_root_file(RECORD, canonical({"invocation_id": invocation, "boot_id": boot_id()}), 0o600)
    emit({"record": RECORD.read_bytes().decode("ascii"), "stat": lst(RECORD)})


def witness_foreign():
    need_root()
    fd = os.open(WITNESS, os.O_WRONLY | os.O_TRUNC)
    os.write(fd, canonical({"protocol_version": 1, "installation_id": "f" * 32, "epoch": 1, "state": "ARMED"}))
    os.close(fd)
    emit({"witness": WITNESS.read_bytes().decode("ascii"), "stat": lst(WITNESS)})


def set_mode(mode):
    need_root()
    if mode not in ("exit78", "exit1", "clean", "trip"):
        sys.exit("mode must be exit78, exit1, clean or trip")
    write_root_file(MODE_FILE, mode.encode("ascii") + b"\n", 0o644)
    emit({"mode_file": MODE_FILE.read_text().strip(), "stat": lst(MODE_FILE)})


def show_state():
    need_root()

    def load(path):
        try:
            return json.loads(path.read_bytes())
        except (OSError, ValueError):
            return path.read_bytes().decode("ascii", "replace") if path.exists() else None
    emit({"record": load(RECORD), "record_stat": lst(RECORD), "record_dir_stat": lst(RECORD.parent),
          "marker": load(MARKER), "marker_stat": lst(MARKER), "halt_stat": lst(HALT), "block_stat": lst(BLOCK),
          "boot_id": boot_id()})


# ------------------------------------------------------------ root: evidence parsers

def strace_opens(path, pid):
    sqlite_fds = {str(DB): [], f"{DB}-wal": [], f"{DB}-shm": []}
    relative = dups = 0
    for line in Path(path).read_text(errors="replace").splitlines():
        if line.split(" ", 1)[0] != str(pid):
            continue
        match = re.search(r'\bopen(?:at)?\((?:AT_FDCWD[^,]*, )?"([^"]+)", [^)]*\)\s+= (\d+)', line)
        if match and match.group(1) in sqlite_fds:
            sqlite_fds[match.group(1)].append(int(match.group(2)))
        if re.search(r'\bopenat\(\d+</srv/jarvis/safety>, "jarvis_safety\.db', line):
            relative += 1
        if re.search(r"\b(dup[23]?|fcntl)\(", line) and "jarvis_safety.db" in line:
            dups += 1
    emit({"pid": pid, "sqlite_open_fds": sqlite_fds, "all_three_opened": all(sqlite_fds.values()),
          "binding_relative_opens": relative, "dup_or_fcntl_lines_on_db_set": dups})


def exit1(cursor):
    """P3-SD-EXIT1 with order and association (r3 gate 4): launch -> main exit 1 -> scheduled restart -> refusal."""
    done = subprocess.run(["journalctl", "--after-cursor", cursor, "-u", "jarvis.service", "-o", "json", "--no-pager"],
                          capture_output=True, text=True)
    entries, unparsed = [], 0
    for line in done.stdout.splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            unparsed += 1

    def msg(e):
        return str(e.get("MESSAGE", ""))
    launches = [(i, e) for i, e in enumerate(entries) if "B6PROOF-FIXTURE-RUN" in msg(e)]
    i1 = launches[0][1].get("_SYSTEMD_INVOCATION_ID") if len(launches) == 1 else None
    main = [i for i, e in enumerate(entries) if i1 and e.get("INVOCATION_ID") == i1
            and e.get("COMMAND") in (None, "ExecStart")
            and "Main process exited" in msg(e) and e.get("EXIT_CODE") == "exited"
            and e.get("EXIT_STATUS") == "1"]
    sched = [i for i, e in enumerate(entries) if main and i > main[0] and "Scheduled restart job" in msg(e)]
    refused = [(i, e.get("INVOCATION_ID"), e.get("EXIT_STATUS")) for i, e in enumerate(entries)
               if sched and i > sched[0] and e.get("COMMAND") == "ExecStartPre"
               and e.get("INVOCATION_ID") not in (None, "", i1) and e.get("EXIT_STATUS") not in (None, "0")]
    later_launch = [i for i, _ in launches if sched and i > sched[0]]
    ok = (done.returncode == 0 and unparsed == 0 and len(launches) == 1 and bool(i1) and bool(main)
          and bool(sched) and bool(refused) and not later_launch)
    emit({"journalctl_rc": done.returncode, "entries": len(entries), "unparsed": unparsed,
          "fixture_launches": len(launches), "I1": i1, "main_exit1_idx": main, "scheduled_restart_idx": sched,
          "execstartpre_refusals_after_restart": refused, "predicate_ok": ok})


def journal_json(cursor, *extra):
    done = subprocess.run(["journalctl", "--after-cursor", cursor, "-u", "jarvis.service", *extra, "-o", "json",
                           "--no-pager"], capture_output=True, text=True)
    entries, unparsed = [], 0
    for line in done.stdout.splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            unparsed += 1
    return done.returncode, entries, unparsed


def unit_trip(cursor):
    """P3-SD-DAEMON-TRIP (r2): one fixture launch in mode=trip as jarvis under the unit; its main
    process exited 137, which the worker returns only after trip() confirmed both sinks (78 = a sink failed)."""
    juid, jgid = jarvis_ids()
    rc, entries, unparsed = journal_json(cursor)
    launches = [e for e in entries if "B6PROOF-FIXTURE-RUN mode=trip " in str(e.get("MESSAGE", ""))]
    i1 = launches[0].get("_SYSTEMD_INVOCATION_ID") if len(launches) == 1 else None
    creds_ok = len(launches) == 1 and str(launches[0].get("MESSAGE", "")).endswith(f" uid={juid} gid={jgid}")
    exits = [(e.get("EXIT_CODE"), e.get("EXIT_STATUS")) for e in entries
             if i1 and e.get("INVOCATION_ID") == i1 and e.get("COMMAND") in (None, "ExecStart")
             and "Main process exited" in str(e.get("MESSAGE", ""))]
    ok = rc == 0 and unparsed == 0 and bool(i1) and creds_ok and exits == [("exited", "137")]
    emit({"journalctl_rc": rc, "entries": len(entries), "unparsed": unparsed, "fixture_launches": len(launches),
          "I1": i1, "launch_creds_ok": creds_ok, "main_exits_I1": exits, "predicate_ok": ok})


def mountinfo(cursor):
    """P3-SD-MOUNTINFO (r2): /proc/self/mountinfo as printed by the MI variant's privileged (+) ExecStartPre."""
    rc, entries, unparsed = journal_json(cursor, "-t", "cat")
    lines = [str(e.get("MESSAGE", "")) for e in entries]
    (EVD / "rows" / "P3-SD-MOUNTINFO.mountinfo").write_text("".join(f"{line}\n" for line in lines))
    top, malformed = {}, 0
    for line in lines:
        f = line.split(" ")
        if len(f) < 10 or "-" not in f[6:]:
            malformed += 1
            continue
        top[f[4]] = {"mount_id": f[0], "device": f[2], "root": f[3]}
    root = top.get("/", {})
    paths = ("/srv/jarvis/app/workspace", "/srv/jarvis/data", "/srv/jarvis/backups", "/srv/jarvis/safety",
             "/var/lib/jarvis-interlock")
    self_bind = {p: p in top and top[p]["root"] == p and top[p]["device"] == root.get("device")
                 and top[p]["mount_id"] != root.get("mount_id") for p in paths}
    ok = (rc == 0 and unparsed == 0 and bool(lines) and malformed == 0 and root.get("root") == "/"
          and all(self_bind[p] for p in ("/srv/jarvis/data", "/srv/jarvis/safety", "/var/lib/jarvis-interlock")))
    emit({"journalctl_rc": rc, "lines": len(lines), "unparsed": unparsed, "malformed": malformed, "root": root,
          "entries": {p: top.get(p) for p in paths}, "identity_self_bind": self_bind,
          "etc_jarvis_separate_mount": "/etc/jarvis" in top, "predicate_ok": ok})


def p4_observe(trace, stderr_file, rc, invocation, offset):
    juid, _ = jarvis_ids()
    t = Path(trace).read_text(errors="replace") if Path(trace).exists() else ""
    err = Path(stderr_file).read_text(errors="replace") if Path(stderr_file).exists() else ""
    lines = t.splitlines()
    db_name = r'"(?:/srv/jarvis/safety/)?jarvis_safety\.db"'
    witness_name = r'"(?:/srv/jarvis/safety/)?jarvis_safety\.db\.witness"'

    def first(pattern):
        for index, line in enumerate(lines):
            if re.search(pattern, line):
                return index
        return None
    events = []
    if ALERTS.exists():
        for line in ALERTS.read_bytes()[int(offset):].decode("ascii", "replace").splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
    event = events[-1] if events else {}
    injected = [line for line in lines if "(INJECTED)" in line]
    quarantine = STORE / f"{WITNESS.name}.quarantine.{invocation}"
    halt_text = HALT.read_bytes().decode("ascii", "replace") if HALT.exists() else None
    emit({
        "trace_ok": bool(t.strip()) and re.search(r'execve\("/usr/local/libexec/jarvis-death-check", .*\)\s+= 0', t)
        is not None and "+++ exited with 1 +++" in t,
        "rc": rc, "unconfirmed": [line.strip() for line in err.splitlines() if " unconfirmed: " in line],
        "refusal": event.get("refusal"), "halt": event.get("halt"), "restart_block": event.get("restart_block"),
        "reason": event.get("reason"), "event_invocation": event.get("invocation_id"), "events_since": len(events),
        "opened_db": any(re.search(db_name, line) for line in lines if "openat(" in line),
        "opened_witness": any(re.search(witness_name, line) for line in lines if "openat(" in line),
        "setuid_jarvis": bool(re.search(rf"\bsetuid\({juid}\)\s+= 0", t)),
        "order_halt_witness_db_quarantine": [first(r'"(?:/etc/jarvis/)?HALT"'), first(witness_name), first(db_name),
                                             first(r"rename(?:at2?)?\(.*jarvis_safety\.db\.witness\.quarantine\.")],
        "injected_lines": injected,
        "injected_on_store": len(injected) == 1 and bool(
            re.search(r"fsync\(\d+</srv/jarvis/safety>\)\s+= -1 EIO", injected[0])),
        "halt_stat": lst(HALT), "halt_has_invocation": bool(halt_text) and invocation in halt_text,
        "witness_stat": lst(WITNESS),
        "witness_text": WITNESS.read_text(errors="replace").strip() if WITNESS.exists() else None,
        "db_stat": lst(DB), "quarantine_stat": lst(quarantine),
    })


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "p1":
        return p1(a[1])
    if len(a) == 1 and a[0] in JARVIS_DRIVERS:
        need_jarvis()
        try:
            result = JARVIS_DRIVERS[a[0]]()
        except BaseException as exc:
            result = {"driver_error": f"{type(exc).__name__}: {exc}"}
        return emit(result)
    root = {
        ("coord", 1): lambda: coordinator(int(a[1])),
        ("verify-units", 0): lambda: (need_root(), gate()),
        ("start", 0): start, ("stop", 0): stop,
        ("reset", 1): lambda: reset({"halt": True, "nohalt": False}[a[1]]),
        ("enroll", 0): enroll, ("flag", 1): lambda: flag({"RESTART_BLOCK": "RESTART_BLOCK"}[a[1]]),
        ("write-marker", 1): lambda: write_marker(a[1]), ("write-record", 1): lambda: write_record(a[1]),
        ("witness-foreign", 0): witness_foreign, ("set-mode", 1): lambda: set_mode(a[1]),
        ("show-state", 0): show_state, ("newid", 0): lambda: print(secrets.token_hex(16)),
        ("strace-opens", 2): lambda: (need_root(), strace_opens(a[1], int(a[2]))),
        ("exit1", 1): lambda: (need_root(), exit1(a[1])),
        ("unit-trip", 1): lambda: (need_root(), unit_trip(a[1])),
        ("mountinfo", 1): lambda: (need_root(), mountinfo(a[1])),
        ("p4-observe", 5): lambda: (need_root(), p4_observe(a[1], a[2], int(a[3]), a[4], int(a[5]))),
    }
    key = (a[0], len(a) - 1) if a else None
    if key not in root:
        print(__doc__, file=sys.stderr)
        return 2
    root[key]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
B6DRV_EOF
```

---

## 12. Traceability

Sources: the parked kit's `README.md` (PASS/FAIL table, "Daemon and fixtures", "What the guest
changes", "Verdict rule") and `b6proof-guest.py`, both at their final parked revision (r3); the
Council ruling `COUNCIL-b6-proof-kit-disposition-1205-r1`; the independent kit reviews
`R-b6-proof-kit-1205-r1`, `-r2`, `-r3`; and at the pinned commit `core/safety.py`,
`core/safety_binding.py`, `deploy/cp0708/*`, `tests/_cp0708_service_worker.py` and
`HARDWARE_RUNBOOK.md` Stages 2, 4, 5 and 9. r2 adds: Council ruling
`COUNCIL-b6-sandbox-fix-scope-1208-r1` (sections 1, 2 and 4), the sandbox diagnosis
`W-b6-sandbox-diagnosis-1208-r1`, the r1 run's evidence table, and the same files at commit
80c9f5c (delta `9a65035..80c9f5c`, including `tests/test_cp0708_interlock.py`).

### 12.1 Check IDs (89) and NOT_TESTED labels (6)

"README" is the kit README line of the ID's row. "guest.py" is where the kit built and judged the
check. "drv.py" is the Appendix A route that replaces the kit driver.

| ID | README | guest.py source | Checklist | drv.py route |
|---|---|---|---|---|
| S0-DAEMON-DISABLED | 245 | `setup()` 986-991 | 4.4 | (shell) |
| S1-COMMIT | 246 | `setup()` 1003-1012, `PINNED_BLOBS` 101-112 | 4.5 | (shell) |
| S1-LF | 247 | `setup()` 1036-1042 | 4.5 | (shell) |
| S2-ARTIFACTS | 248 | `setup()` 1044-1085 | 4.6, 4.7 | (shell) |
| S2-UNIT | 249 | `setup()` 1086-1097, `verify_units()` 765-786 | 4.8 | `verify-units` |
| S2-ENROLLED | 250 | `setup()` 1098-1111, `mode_enroll()` 629-657 | 4.9, 4.10 | `enroll`, `readstate` |
| P1-POS-PIN | 256 | `P1_EXPECT` 176, `drv_p1()` 500, `p1()` 1116-1189 | 5.2 | `p1` |
| P1-POS-OPEN | 257 | 177, `drv_p1()` 501 | 5.2 | `p1` |
| P1-POS-DBOPEN | 258 | 178, 502 | 5.2 | `p1` |
| P1-POS-DAEMON | 259 | 179, 503 | 5.2 | `p1` |
| P1-POS-SQLFD | 260 | 180, 504, `sqlfd()` 466-479 | 5.2 | `p1` |
| P1-MOUNTID | 261 | 181, 505, `mount_ids()` 481-489 | 5.2 | `p1` |
| P1-R-UID | 262 | 182, 506-510 | 5.2 | `p1` |
| P1-R-GID | 263 | 183, 506-510 | 5.2 | `p1` |
| P1-R-MODE | 264 | 184, 506-510 | 5.2 | `p1` |
| P1-R-ACL-WIDE | 265 | 185, 506-510, fixture 1144-1146 | 5.2 | `p1` |
| P1-R-ACL-NARROW | 266 | 186, 506-510, fixture 1145-1147 | 5.2 | `p1` |
| P1-R-SYMLINK | 267 | 187, fixture 1148 | 5.2 | `p1` |
| P1-R-HARDLINK | 268 | 188, fixture 1149-1150 | 5.2 | `p1` |
| P1-R-FILEMOUNT | 269 | 189, fixture 1151-1153, 1164 | 5.2 | `p1` |
| P1-R-DIR-UID | 270 | 190, 511-515, fixture 1154 | 5.2 | `p1` |
| P1-R-DIR-GID | 271 | 191, fixture 1155 | 5.2 | `p1` |
| P1-R-DIR-GID-POLICY | 272 | 192, `drv_p1(as_root)` 496-499 | 5.2 (root) | `p1` (root) |
| P1-R-DIR-MODE | 273 | 193, fixture 1156 | 5.2 | `p1` |
| P1-R-DIR-ACL | 274 | 194, fixture 1157-1158 | 5.2 | `p1` |
| P1-R-DIR-WANC | 275 | 195, fixture 1159-1160 | 5.2 | `p1` |
| P1-R-DIR-SYMLINK | 276 | 196 (errno kind), fixture 1161 | 5.2 | `p1` |
| P1-R-DIR-MOUNT | 277 | 197, fixture 1162, 1165 | 5.2 | `p1` |
| P1-R-REPLACED | 278 | 198, `replaced()` 491-494, coordinator `p1_replace` 825-831 | 5.3 | `p1`, `coord 1` |
| P1-R-DAEMON-UID | 279 | 199, 517 | 5.2 | `p1` |
| P1-R-DAEMON-GID | 280 | 200, 518 | 5.2 | `p1` |
| P1-R-DAEMON-CAPS | 281 | 201, `drv_p1(as_root)` 497 | 5.2 (root) | `p1` (root) |
| P1-R-SQLFD-STALE | 282 | 202, 519 | 5.2 | `p1` |
| P1-R-SQLFD-MOUNT | 283 | 203, 520 | 5.2 | `p1` |
| P1-MP-POS-SELF | - | r2: ruling sec. 1 positive test (standalone identity self-bind) | 5.1, 5.2 | `p1` |
| P1-MP-POS-NESTED | - | r2: ruling sec. 1 positive test (nested identity self-bind) | 5.1, 5.2 | `p1` |
| P1-MP-R-DIFFDIR | - | r2: ruling sec. 1 negative (same-device bind of a different directory) | 5.1, 5.2 | `p1` |
| P1-MP-R-SUBDIR | - | r2: ruling sec. 1 negative (bind of a subdirectory) | 5.1, 5.2 | `p1` |
| P1-MP-R-PARENT | - | r2: ruling sec. 1 negative (bind of a parent) | 5.1, 5.2 | `p1` |
| P1-MP-R-TMPFS | - | r2: ruling sec. 1 negative (tmpfs or another device) | 5.1, 5.2 | `p1` |
| P1-MP-R-OVERLAY | - | r2: ruling sec. 1 negative (overlay) | 5.1, 5.2 | `p1` |
| P1-MP-R-STACKED | - | r2: ruling sec. 1 negative (self-bind stacked on a foreign bind) | 5.1, 5.2 | `p1` |
| P1-MP-R-IDMAP | - | r2: ruling sec. 1 negative (idmapped self-bind) | 5.1, 5.2 | `p1` |
| P1-MP-R-NESTED-FOREIGN | - | r2: ruling sec. 1 negative (foreign bind nested under a valid self-bind) | 5.1, 5.2 | `p1` |
| P1-MP-R-MI-MALFORMED | - | r2: ruling sec. 1 negative (malformed mountinfo) | 5.1, 5.2 | `p1` |
| P1-MP-R-MI-UNREADABLE | - | r2: ruling sec. 1 negative (unreadable mountinfo) | 5.1, 5.2 | `p1` |
| P2-STATUS-BASE | 292 | `p2()` 1195-1197, `drv_p2_status()` 524 | 6.1 | `p2-status` |
| P2-WAL-SIDECARS | 293 | `p2()` 1198-1201, `drv_p2_status_wal()` 529-561 | 6.2 | `p2-status-wal` |
| P2-WAL-STATUS | 294 | `p2()` 1202-1206 | 6.2 | `p2-status-wal` |
| P2-FD-READ | 295 | `p2()` 1207-1209, `strace_opens()` 948-967 | 6.2 | `strace-opens` |
| P2-SUB-SWAP-READ | 296 | `p2()` 1211-1225, `substituting()` 564-580, coordinator 833-842 | 6.3 | `p2-sub-status`, `coord 2` |
| P2-SUB-STATUS-REFUSED | 297 | `p2()` 1226-1228 | 6.3 | `p2-sub-status` |
| P2-SUB-SWAP-TRIP | 298 | `p2()` 1229-1234, `drv_p2_sub(True)` 583-597 | 6.4 | `p2-sub-trip`, `coord 2` |
| P2-SUB-TRIP-UNCONFIRMED | 299 | `p2()` 1235-1240 | 6.4 | `p2-sub-trip` |
| P2-SUB-REPL-UNCHANGED | 300 | `p2()` 1231, 1241-1245 | 6.4 | (shell sha256) |
| P2-SUB-ORIG-ARMED | 301 | `p2()` 1246-1248 | 6.4 | `readstate` |
| P2-TRIP-CONFIRMED | 302 | `p2()` 1249-1253, `drv_p2_trip()` 600-607 | 6.5 | `p2-trip` |
| P2-FD-TRIP | 303 | `p2()` 1254-1256 | 6.5 | `strace-opens` |
| P2-STATUS-AFTER-TRIP | 304 | `p2()` 1257-1259 | 6.5 | `p2-status` |
| P3-RB-ABSENT | 310 | `p3()` 1278-1280 | 7.1 | (shell `rbc`) |
| P3-RB-PRESENT | 311 | `p3()` 1281-1285, `mode_flag()` 660 | 7.1 | `flag RESTART_BLOCK` |
| P3-RB-BADMODE | 312 | `p3()` 1286-1289 | 7.1 | (shell) |
| P3-RB-UNPROTECTED | 313 | `p3()` 1290-1296 | 7.1 | (shell) |
| P3-DC-RELEASED | 314 | `p3()` 1305-1312 | 7.2 | `newid`, `show-state` |
| P3-DC-MARKER | 315 | `p3()` 1313-1317, `marker()` 1298 | 7.2 | `write-marker` |
| P3-DC-NOMARKER | 316 | `p3()` 1318-1322 | 7.2 | `show-state` |
| P3-DC-STALE | 317 | `p3()` 1323-1329, `record()` 1302 | 7.2 | `write-record`, `write-marker` |
| P3-DC-REUSED | 318 | `p3()` 1330-1335 | 7.2 | `write-record`, `write-marker` |
| P3-SD-HALTREFUSE | 319 | `p3()` 1337-1355 | 7.3 | `reset`, `set-mode`, `start` |
| P3-SD-EXIT78 | 320 | `p3()` 1357-1365 | 7.4 | `reset`, `set-mode`, `start`, `show-state` |
| P3-MARKER-RECORD | 321 | `p3()` 1366-1370 | 7.4 | `show-state` |
| P3-SD-EXIT1 | 322 | `p3()` 1372-1390, `journal_json()` 910-918 | 7.4 | `exit1` |
| P3-SD-CLEAN-1 | 323 | `p3()` 1392-1407 | 7.5 | `start`, `show-state` |
| P3-SD-CLEAN-2 | 324 | `p3()` 1408-1418 | 7.5 | `start`, `show-state` |
| P3-SD-CLEAN-NS-1 | 325 | `p3()` 1393-1407, `NOSANDBOX_DROPIN` 163-167, `NS_CHANGES` 136 | 7.5 | `verify-units` (NS), `start` |
| P3-SD-CLEAN-NS-2 | 326 | `p3()` 1408-1427 | 7.5 | `stop`, `verify-units` |
| P3-SD-MOUNTINFO | - | r2: ruling sec. 4 new row (mountinfo inside the `+` helper's namespace) | 4.6, 7.6 | `verify-units` (MI), `start`, `mountinfo` |
| P3-SD-DAEMON-TRIP | - | r2: ruling sec. 4 new row (sandboxed daemon-identity trip); worker `trip` action | 4.6, 7.7 | `set-mode trip`, `start`, `unit-trip`, `readstate` |
| P3-SD-FOREIGN-BIND | - | r2: ruling sec. 4 new row (BindPaths= drop-in, refusal message logged) | 4.6, 7.8 | `verify-units` (FB), `start`, `show-state` |
| P4-HALT-PRESENT | 335 | `p4()` 1498-1506, `p4_case()` 1438-1468 | 8.1 | `p4-observe` |
| P4-HALT-ABSENT | 336 | `p4()` 1507-1514 | 8.1 | `p4-observe` |
| P4-F2 | 337 | `p4()` 1515-1521 | 8.1 | `p4-observe` |
| P4-F3 | 338 | `p4()` 1522-1529 | 8.1 | `p4-observe`, `readstate` |
| P4-F4 | 339 | `p4()` 1530-1536, foreign witness 1446-1449 | 8.1 | `witness-foreign`, `p4-observe` |
| P4-ORDER | 340 | `p4()` 1537-1542 | 8.1 | `p4-observe` |
| P4-F4-NOSYNC | 341 | `p4()` 1543-1551, inject 1458-1459 | 8.1 | `p4-observe` |
| FINAL-HALT | 347 | `finalize()` 1574-1576 | 9.1 | `reset halt` |
| FINAL-DAEMON | 348 | `finalize()` 1577-1580 | 9.1 | (shell) |
| FINAL-MOUNTS | 349 | `finalize()` 1581-1589 | 9.1 | (shell) |
| NT-B0B3 | 355 | `NOT_TESTED` 219 | 10 | - |
| NT-OFFHOST | 356 | 220 | 10 | - |
| NT-RELEASE | 357 | 221 | 10 | - |
| NT-G5 | 358 | 222 | 10 | - |
| NT-B4 | 359 | 223 | 10 | - |
| NT-MIGRATION | 360 | 224 | 10 | - |

Count: 6 setup + 40 P1 + 13 P2 + 20 P3 + 7 P4 + 3 FINAL = **89**, plus 6 NOT_TESTED labels: the
kit's `ALL_IDS` (74; guest.py 205-217) plus the 15 rows added by Council ruling 1208-r1. IDs whose
expectation changed in r2 are listed in Section 13.

Fixture bytes come from guest.py constants `FIXTURE_SCRIPT` 143-153, `FIXTURE_DROPIN` 154-162,
`NOSANDBOX_DROPIN` 163-167, `TRANSPORT_STUB` 168-171 and `EGRESS_RULES` 1624-1631 (hashes in
4.6). Install layout follows README "What the guest changes" (lines 170-186) and guest.py
`setup()` 1020-1064.

### 12.2 Deliberate differences from the kit

| Difference | Reason |
|---|---|
| No launcher record, DMI, run-record or nonce authentication | Those bound an unattended script to a recorded clone. Here the operator is the authority; Section 1 and Section 2 checks bind the run to a fresh disposable VM |
| Bundle digest pin replaced by `git clone` + `rev-parse HEAD` + ten blob pins | No bundle is shipped with this checklist. The same ten pins (S1-COMMIT, S2-ARTIFACTS) bind the installed bytes to the commit |
| S0 runs after the runbook unit file is installed | On a fresh VM the unit does not exist before; `is-enabled` must still print exactly `disabled` |
| `/srv/jarvis/app/workspace` (and Stage 2's `/srv/jarvis/backups`) are created | The unit's `ReadWritePaths` names them and systemd refuses to start without them. The kit's `copytree` replacement of `/srv/jarvis/app` did not recreate `workspace` (it is not in the git tree). This is an addition the kit lacked |
| Forbidden-mount check excludes `fusectl` (Section 2) | A stock Ubuntu 24.04 VM mounts `fusectl` at `/sys/fs/fuse/connections`; it is the FUSE control filesystem, not a FUSE share. The kit's `/^fuse/` test (guest.py:274) would wrongly stop every run (Council review 2026-12-06, required edit 1) |
| Archive includes `alerts.jsonl` and `journal-boot.txt` (Section 9.3) | Council draft-exit condition requires local alert records and journals; as the kit's finalize() (Council review 2026-12-06, required edit 2) |
| Venv created without pip installs | The code under test is standard-library only; the VM stays offline after the code fetch |
| `verify-units` also requires empty `Environment`, `RestartForceExitStatus`, `SuccessExitStatus` and rejects unparsed Exec entries | Review r3, gate 3 |
| Every start, stop and reset re-verifies the unit (no cached flag) | Review r3, gate 3 (stale verification flag) |
| P3-SD-EXIT78 also requires no clean marker | Council ruling (exit 78 "without restart or a clean marker"); review r3, gate 4 |
| P3-SD-EXIT1 requires order: launch, main exit 1, scheduled restart, ExecStartPre refusal of a different invocation, no later launch; and a clean journal read | Review r3, gate 4 |
| Coordinator serves a fixed number of requests then exits | Bounded root helper instead of a resident daemon thread |
| P1-R-REPLACED uses the same coordinator action as the kit (`p1-replace`) | Unchanged semantics |
| Evidence is the `script` session log, per-row files, traces and a tar archive with SHA-256 on both sides | Replaces the kit's automated tarball and host-side three-way digest check |
| r2: `P1-MP-R-MI-*` point the module's mount-table path at a fixture file | `/proc/self/mountinfo` cannot be made malformed or unreadable safely; only the path the parser opens changes, in that one driver process |
| r2: the fixture gains a `trip` mode (new fixture hash) | P3-SD-DAEMON-TRIP needs the daemon identity to trip under the unit; the mode runs the reviewed worker's existing `trip` action |
| r2: MI and FB fixture drop-ins, verified as exact variants, one at a time | P3-SD-MOUNTINFO and P3-SD-FOREIGN-BIND; `gate()` refuses if more than one fixture drop-in is present, and `BindPaths` must be empty otherwise |
| r2: `exit1` accepts the unit-name prefix in `MESSAGE` and `COMMAND=ExecStart` on the main-process exit entry | The r1 journal shows PID 1 messages as `jarvis.service: ...`; r1's `startswith("Main process exited")` and `"COMMAND" not in e` would not have matched a real main-process exit. r1 never reached this predicate (no fixture launch) |
| r2: the driver passes `mount_policy` to `SafetyBinding(...)` | 80c9f5c added that dataclass field; without it the `P1-POS-DAEMON` and `P1-R-DAEMON-*` probes would raise `TypeError` |

Nothing in the kit's P1-P4 and FINAL table was left untranslated. The kit's host-side lifecycle
(linked clone, VirtualBox isolation assertions, automated disposal) has no manual equivalent and
is replaced by the Section 1 preconditions, which you verify in the hypervisor UI.

### 12.3 Kit review defects (r1-r3) and how this checklist avoids them

| Review | Defect | How the manual checklist avoids it |
|---|---|---|
| r1-1, r2-1, r3-1 | Low-level host helpers could target other VMs; module gate state mutable; direct process calls | No host automation at all. A fresh VM made for this run (1.1), a mandatory freshness check (Section 2: virtualized, no `jarvis` user, no `/srv/jarvis`, no unit), and a stop on any mismatch |
| r1-1 | Single NAT rule mishandled | One loopback-only forward, checked by eye in 1.1 |
| r1-7, r2-7, r3-1 | Isolation not verified before writes; outbound denial applied late | Section 2 path and mount checks (no shared or network filesystems, no nested mounts at write targets, including `/var/lib/jarvis-interlock`, `/var/log/b6proof-alerts.jsonl` and `/run/b6m`) before any JARVIS write; egress block in 3.3 right after the code fetch, verified with `nft list` and a connection attempt |
| r1-2, r2-2, r3-2 | Internal guest entry points without identity binding; non-root `p2-trip` unbound | `drv.py` refuses jarvis routes unless the credentials are exactly jarvis with no groups, and root routes unless run as root. It is installed only on this VM, pinned by SHA-256 (3.6), and must never be copied elsewhere. The binding to a disposable machine is the operator's checks in Sections 1 and 2 |
| r1-3, r2-3 | Hashes not enforced against reviewed pins; privileged staging before verification | Commit and ten blob pins checked before install (S1-COMMIT) and on every installed copy (S2-ARTIFACTS); driver and fixture hashes checked before use (3.6, 4.6) |
| r1-4, r2-4 | S2-UNIT substring match; setup continued after failure; S0/FINAL-DAEMON accepted `enabled-runtime` or empty | Exact `disabled`; S2-UNIT compares parsed entries exactly and is a hard stop with no unit operation after it |
| r2-4, r3-3 | ExecStartPre argv not compared; inherited hooks, alert instance and sandbox not covered; `Environment`/`RestartForceExitStatus` missing; parser could drop entries | `verify-units`: full EXPECT_UNIT plus three properties, exact ordered ExecStartPre argv including the HALT shell gate, alert instance, `<UNPARSED>` detection; plus the human reading of `systemctl cat` / `show` (4.8) |
| r2-4, r3-3 | Stop issued after a rejected unit; stale verification flag; NS reload before a stop verified against the wrong variant | `R start/stop/reset` verify immediately before acting, against the variant that matches the drop-ins actually present, and exit before any `systemctl` action on a difference. General rule 4 forbids any further unit operation. No stop runs in 9.1 after a rejection |
| r1-4 | P2-SUB-REPL-UNCHANGED could pass without a substitution | Requires the substitution receipt AND equal hashes (6.6) |
| r2-4 | P2-WAL-STATUS checked only the sources | Requires WAL and SHM stats before and after `status()` with the holder connected, exact owners and modes, and exact sources |
| r2-4, r3-4 | P3-SD-EXIT1 lacked exit status, refusal evidence, order and association; partial journal accepted | `R exit1`: journal read must succeed, every line parse, and launch < main exit 1 < scheduled restart < ExecStartPre refusal by a different invocation, no later launch |
| r3-4 | P3-SD-EXIT78 omitted the clean-marker absence | Added (`marker_stat` null) |
| r1-4 | P4 absence claims passed on missing or empty traces | `trace_ok` (non-empty, helper execve = 0, exited with 1) is required on every P4 row |
| r1-4 | FINAL-MOUNTS passed on empty `findmnt` output | Parses `/proc/self/mountinfo`, requires the root mount row, and lists any mount under `/srv/b6p1` |
| r3-4 | A phase crash after the last row could leave all rows PASS | General rule 2: any unexpected error, traceback or `driver_error` is a recorded FAIL; no silent retries; the verdict counts NOT EXECUTED rows as failures |
| r1-6, r2-6, r3-5 | Evidence marker trust, manifest completeness, deletion set | The checklist deletes nothing outside the VM and never deletes the VM. Evidence: session log, per-row files, traces, SHA-256 computed on the VM and on the workstation, archive members listed before extraction (9.3). Disposal is a separate owner decision |
| r1-1, r3 preconditions | Real daemon or recovery could run | The fixture drop-in replaces ExecStart (verified in S2-UNIT); the unit is never enabled; HALT is removed only for the kit's cases and restored and verified right after each; FINAL-HALT and FINAL-DAEMON confirm the end state |

---

## 13. Changes from r1

Required by Council ruling COUNCIL-b6-sandbox-fix-scope-1208-r1, section 4, unless marked
"(consequence)", which means the change follows from commit 80c9f5c or from the r1 run evidence and
is needed for a required row to be judged correctly. Every STOP rule, safety rule and the
disposable-VM requirement of r1 are kept; r2 adds STOP rules for the new variant drop-ins.

| # | Where | Change |
|---|---|---|
| 1 | Header, 3.2, 3.5 `env.sh`, S1-COMMIT, Section 11 | Commit re-pinned from `9a6503544fdc80ebad997e6019c3ea1da48e8fc8` to `80c9f5cffd5081e3c153b892594c08546220d861` (PR #49 head; delta `9a65035..80c9f5c`) |
| 2 | 4.5 `pins.txt` (S1-COMMIT, S2-ARTIFACTS) | Blob pins recomputed at 80c9f5c. Changed: `core/safety_binding.py`, `deploy/cp0708/README.md`, `jarvis-death-check`, `jarvis-restart-block-check`, `jarvis-safety-maintenance`, `tests/_cp0708_service_worker.py`. Unchanged: `core/bootstrap.py`, `core/safety.py`, `10-cp0708-interlock.conf`, `jarvis-halt-alert@.service` (so the two literal pins in S2-ARTIFACTS stay). Still ten pins and 15 `OK` lines |
| 3 | Appendix A, 4.8 text | The three strace return-value regexes changed from `\) = ` to `\)\s+= `: `setuid(<JU>)` in `p4_observe` (r1 P4-F3), the `open`/`openat` regex in `strace_opens`, and the `execve` regex in `p4_observe` (`trace_ok`). Offline test against the eleven r1 trace files: the setuid pattern now matches the padded line `setuid(999)       = 0` in P4-F3 (and in P4-F4 and P4-F4-NOSYNC), where r1's matched nothing; the execve and open patterns match exactly the same lines as r1's (no padded cases occurred); replaying `strace-opens` on the r1 P2 traces gives the same result as r1 (`all_three_opened: true`); no failed call (`= -1 ...`) matches; synthetic padded and unpadded success lines match and padded and unpadded failure lines do not |
| 4 | 3.6, Appendix A heading | Driver SHA-256 recomputed over the heredoc body (lines between the opener and `B6DRV_EOF`, LF-joined, trailing LF) |
| 5 | 4.6 | `b6proof-fixture` gains a `trip)` line (new SHA-256); new staged drop-ins `40-b6proof-foreignbind.conf` and `50-b6proof-mountinfo.conf` with their SHA-256; the three other kit constants are unchanged |
| 6 | New 3.2a, Section 11 header | Run header capture: hostname, virtualization, `uname -r`, **`systemctl --version` first line**, `python3 -VV`, SQLite version, UTC time, saved as `header.txt` in the archive (r1 did not capture `systemctl --version`) |
| 7 | 4.3, 4.8, Appendix A `EXPECT_UNIT` | Effective `ReadWritePaths` for `jarvis.service` is now `/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock` (runbook Stage 9 at 80c9f5c). `BindPaths` must be empty outside the FB variant |
| 8 | 4.9 | Expected manifest `mount_policy` is `same-as-root-or-identity-self-bind` (consequence) |
| 9 | Section 2 | `/ btrfs` no longer accepted, and the `/` mount's root field must be `/` (consequence: the fix refuses btrfs subvolume roots) |
| 10 | 1.1 rows 1-2, header | Precondition 1: a fresh install OR a linked clone of a clean base VM that has never run JARVIS, with how to verify the base snapshot's description and the clone's disk parent. Row 2 wording follows |
| 11 | Header, 5.2, 7.5, Section 11 | "Predicted FAIL" removed. P1-R-ACL-NARROW and P1-R-DIR-ACL now expect `BindingError` with `POSIX ACL present: <path>` (B+ACL); P3-SD-CLEAN-1/-2 now expected PASS. P3-SD-CLEAN-NS-1/-2 kept unchanged as controls |
| 12 | 7.1, 7.2, 8.2 | Refusal predicates now check the logged `str(exc)`: P3-RB-BADMODE, P3-DC-NOMARKER, P3-DC-STALE, P3-DC-REUSED, P4-HALT-PRESENT, the "[HALT, F1]" list used by P4-F2, P4-F3, P4-F4 and P4-F4-NOSYNC, and P4-F4-NOSYNC's third entry |
| 13 | 5.1, 5.2, 5.4, Appendix A `p1` | 12 new P1 rows for the ruling's negative and positive mount tests under the policy `same-as-root-or-identity-self-bind`: `P1-MP-POS-SELF`, `P1-MP-POS-NESTED`, `P1-MP-R-DIFFDIR`, `-SUBDIR`, `-PARENT`, `-TMPFS`, `-OVERLAY`, `-STACKED`, `-IDMAP`, `-NESTED-FOREIGN`, `-MI-MALFORMED`, `-MI-UNREADABLE`; their fixtures, mounts, expected mount table and unmounts |
| 14 | New 7.6, Appendix A `mountinfo` | New row P3-SD-MOUNTINFO: mountinfo captured inside the `+` helper's namespace (MI drop-in), confirming that the RW paths are identity self-binds |
| 15 | New 7.7, Appendix A `unit-trip`, `set-mode trip` | New row P3-SD-DAEMON-TRIP: the daemon identity trips under the unit sandbox; witness and DB writes CONFIRMED (worker exit 137 and readstate TRIPPED) |
| 16 | New 7.8 | New row P3-SD-FOREIGN-BIND: a `BindPaths=` drop-in binds a different directory over `/srv/jarvis/data`; the death-check refuses and its logged message is checked |
| 17 | Appendix A `gate`, `verify_units` | Variant handling: NS, MI or FB, one at a time, each with its exact difference; more than one fixture drop-in is refused (consequence of 14 and 16) |
| 18 | Appendix A `p1` | `SafetyBinding(...)` gets the new `mount_policy` argument (consequence: 80c9f5c added the field) |
| 19 | Appendix A `exit1` | Main-process exit match accepts the `jarvis.service: ` prefix in `MESSAGE` and `COMMAND=ExecStart` (consequence: r1 journal shows the prefix; this latent checker defect would have failed P3-SD-EXIT1 once the fixture runs). Not in the ruling's list: the Council delta review should confirm it |
| 20 | Header, Sections 5, 7, 11, 12 | Totals 74 to 89 (P1 28 to 40, P3 17 to 20); evidence template and traceability rows added for every new ID; NOT_TESTED labels unchanged; P4 intro notes the padding fix; estimated time 4 hours |

r1's verdict stays FAIL and P4-F3 is not re-scored (ruling section 4).

## 14. Changes from r2

Defect found by the r2 run (2026-12-08, fresh linked clone, Ubuntu 24.04.5, systemd 255, kernel 6.8):
the Section 5.1 mount-policy `awk` printed 17 lines instead of 13 because of shared mount
propagation; the STOP rule fired and no row ran. Nothing else changed: every row, expectation,
STOP rule, the driver (SHA-256 unchanged, `78ac06ff8718e25f79e3660ca02699608673f117c13be91b0947c796a65a8cf4`),
the commit pin `80c9f5c` and every other pin are as in r2.

| # | Where | Change |
|---|---|---|
| 1 | 5.1 mount-policy mount block | Added `mount --make-private` on `/srv/b6p1/m-nest`, `/srv/b6p1/m-stack` (the lower, foreign bind) and `/srv/b6p1/m-nf`, each right after that bind and before the mount placed on top of it, plus a paragraph explaining why. The expected 13 `awk` lines and every row expectation are unchanged. Not used: a self-bind of `/srv/b6p1` made `rprivate`, because it would put the store and every fixture on a non-root mount and so change P1-MOUNTID (`/` and the store share A), P1-POS-PIN and the other default-policy rows, and the mount IDs in P1-MP-POS-SELF and P1-MP-POS-NESTED |
| 2 | Version line | r3 |
