#!/usr/bin/python3 -I
"""B6 (KillSwitch CP-07/08) disposable-VM systemd proofs, guest side.

Run ONLY on the disposable clone 'jarvis-b6proof', as root, by b6proof-host.ps1:
    python3 -I -B /root/b6proof-in/b6proof-guest.py root
The route takes no caller identity. It authenticates the protected launcher record
/root/b6proof-in/launch.json (root:root 0600, staged and hash-verified by the host):
DMI product UUID == recorded clone UUID != official UUID; this script's digest, the
bundle digest and the commit equal the pins. Any mismatch exits 97 before any write.
It then resolves every write target (links, nested mounts, backing) and blocks
outbound traffic before the first other write.

Internal modes (started by the orchestrator; refused outside a live run):
    enroll                 root: require_clone() = launcher record + this run's record + DMI
    flag RESTART_BLOCK     root: require_clone()
    drv <action> <nonce>   any uid: root-written /run/b6proof/session.json nonce must match;
                           as root additionally require_clone()

Every check records an exact expected observation and PASS/FAIL into
/root/b6proof/evidence/results.tsv. The evidence directory is packed into
/root/b6proof-evidence.tar.gz with SHA256SUMS. Nothing leaves the clone except
that tarball, which the host downloads.
"""

import hashlib
import json
import os
import pwd
import re
import secrets
import shlex
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import threading
import time
import traceback
from contextlib import closing
from dataclasses import asdict
from pathlib import Path

APP = Path("/srv/jarvis/app")
APP_ASIDE = Path("/srv/jarvis/app.pre-b6proof")
VENV_PY = "/srv/jarvis/venv/bin/python"
ANCHOR = Path("/etc/jarvis")
HALT = ANCHOR / "HALT"
BLOCK = ANCHOR / "RESTART_BLOCK"
MANIFEST = ANCHOR / "safety-manifest.json"
TRANSPORT = ANCHOR / "alert-transport"
STORE = Path("/srv/jarvis/safety")
DB = STORE / "jarvis_safety.db"
WITNESS = Path(f"{DB}.witness")
P2_REPL = STORE / "jarvis_safety.db.b6repl"
P2_ASIDE = STORE / "jarvis_safety.db.b6aside"
MARKER_DIR = Path("/srv/jarvis/data")
MARKER = MARKER_DIR / "jarvis-clean-exit"
RECORD_DIR = Path("/var/lib/jarvis-interlock")
RECORD = RECORD_DIR / "last-invocation"
LIBEXEC = Path("/usr/local/libexec")
HELPERS = ("jarvis-safety-maintenance", "jarvis-restart-block-check", "jarvis-death-check")
UNIT_DIR = Path("/etc/systemd/system")
DROPIN_DIR = UNIT_DIR / "jarvis.service.d"
ALERT_UNIT = "jarvis-halt-alert@jarvis.service.service"
FIXTURE = LIBEXEC / "b6proof-fixture"
MODE_FILE = Path("/etc/b6proof-mode")
ALERTS = Path("/var/log/b6proof-alerts.jsonl")
KIT = Path("/usr/local/lib/b6proof")
SELF = KIT / "b6proof-guest.py"
INBOX = Path("/root/b6proof-in")
BUNDLE = INBOX / "jarvis-b6-9a65035.bundle"
WORK = Path("/root/b6proof")
EV = WORK / "evidence"
PRISTINE = WORK / "pristine"
HALT_ORIG = WORK / "HALT.orig"
TAR = Path("/root/b6proof-evidence.tar.gz")
RUN = Path("/run/b6proof")
REQ = RUN / "req"
ACK = RUN / "ack"
P1 = Path("/srv/b6p1")
P1_STORE = P1 / "store"
HELPER_SHEBANG = b"#!/usr/bin/python3 -I\n"
PINNED_BUNDLE_SHA = "33aee42f677910562d91fa754e511114f543fd7690f47809ca66a55c7561f99e"
UUID_RE = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
DMI = Path("/sys/class/dmi/id/product_uuid")
# Filesystems that would reach the host or another system; any such mount refuses the run.
FORBIDDEN_FS = {"vboxsf", "nfs", "nfs4", "cifs", "smb3", "smbfs", "9p", "virtiofs", "sshfs", "davfs", "ceph", "glusterfs"}
LOCAL_FS = {"ext4", "xfs", "btrfs"}
# Every existing directory the run writes in: must resolve to itself (no symlink) on the local root mount.
WRITE_TARGETS = ("/root", "/srv", "/srv/jarvis", "/srv/jarvis/app", "/srv/jarvis/data", "/etc", "/etc/jarvis",
                 "/etc/systemd/system", "/usr/local", "/usr/local/libexec", "/usr/local/lib", "/var/lib", "/var/log")
# No mount may be nested below these write targets.
NESTED_FORBIDDEN = ("/root", "/srv", "/etc/jarvis", "/etc/systemd/system", "/usr/local", "/var/lib/jarvis-interlock")
OFFICIAL_UUID = "fd58d61b-91ee-467e-a515-ed868298330d"
PINNED_COMMIT = "9a6503544fdc80ebad997e6019c3ea1da48e8fc8"
LAUNCH = Path("/root/b6proof-in/launch.json")
SESSION = Path("/run/b6proof/session.json")
# Install layout: git blob IDs at the pinned commit, checked in the archive and on every installed copy.
PINNED_BLOBS = {
    "core/bootstrap.py": "0142e4ab95985b19d8ede9619150b1e1c08f67d3",
    "core/safety.py": "a9e8e5c1f3209672944179c7fa2a3b250ceb7a8b",
    "core/safety_binding.py": "4b8e5646b020ae51c64d1c7f42bc12086e501ac8",
    "deploy/cp0708/10-cp0708-interlock.conf": "b7804a35584fe632135c3a81e16c718327a7cb76",
    "deploy/cp0708/README.md": "2352feadf104843733276118fa5fdfb6fb91479a",
    "deploy/cp0708/jarvis-death-check": "b010c407413e87fae031e77b1d1d609919a4b327",
    "deploy/cp0708/jarvis-halt-alert@.service": "0ee3dd645f3d0613232b466fc18dae019de17679",
    "deploy/cp0708/jarvis-restart-block-check": "bde590e03789a0b02ed9901834190ab86945bc96",
    "deploy/cp0708/jarvis-safety-maintenance": "79b9d3f2af763800377ee8762d73dcecaf71711d",
    "tests/_cp0708_service_worker.py": "ade166ebd360fe2f19258c70ec03b1e3b8355cad",
}
HALT_GATE_ARGV = ('/bin/sh -c if test -f /etc/jarvis/HALT; then echo "JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present" >&2; '
                  'exit 3; fi')
# Exact effective jarvis.service (runbook unit + B6 drop-in + fixture drop-in), as `systemctl show --all` renders it.
UNIT_PROPS = ("Type", "User", "Group", "SupplementaryGroups", "DynamicUser", "WorkingDirectory", "EnvironmentFiles",
              "Restart", "RestartUSec", "RestartPreventExitStatus", "StartLimitIntervalUSec", "StartLimitBurst",
              "OnFailure", "OnSuccess", "ExecCondition", "ExecStartPost", "ExecReload", "ExecStop", "ExecStopPost",
              "NoNewPrivileges", "AmbientCapabilities", "CapabilityBoundingSet", "ProtectSystem", "ProtectHome",
              "PrivateTmp", "ReadWritePaths", "ProtectKernelTunables", "ProtectKernelModules", "ProtectControlGroups",
              "RestrictSUIDSGID", "UnitFileState")
EXPECT_UNIT = {
    "Type": "simple", "User": "jarvis", "Group": "jarvis", "SupplementaryGroups": "", "DynamicUser": "no",
    "WorkingDirectory": "/srv/jarvis/app", "EnvironmentFiles": "/etc/jarvis/jarvis.env (ignore_errors=no)",
    "Restart": "on-failure", "RestartUSec": "10s", "RestartPreventExitStatus": "78",
    "StartLimitIntervalUSec": "10min", "StartLimitBurst": "3",
    "OnFailure": "jarvis-halt-alert@jarvis.service.service", "OnSuccess": "",
    "ExecCondition": "", "ExecStartPost": "", "ExecReload": "", "ExecStop": "", "ExecStopPost": "",
    "NoNewPrivileges": "yes", "AmbientCapabilities": "", "CapabilityBoundingSet": "",
    "ProtectSystem": "strict", "ProtectHome": "yes", "PrivateTmp": "yes",
    "ReadWritePaths": "/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups",
    "ProtectKernelTunables": "yes", "ProtectKernelModules": "yes", "ProtectControlGroups": "yes",
    "RestrictSUIDSGID": "yes", "UnitFileState": "disabled",
}
# The ONLY controls the P3-SD-CLEAN-NS drop-in may change; everything else must stay EXPECT_UNIT.
NS_CHANGES = {"ProtectSystem": "no", "ReadWritePaths": ""}
ALERT_PROPS = ("Type", "User", "Group", "TimeoutStartUSec", "OnFailure", "ExecStartPre", "ExecStartPost", "ExecStop",
               "ExecStopPost", "ExecCondition", "Restart")
EXPECT_ALERT = {"Type": "oneshot", "User": "", "Group": "", "TimeoutStartUSec": "3min", "OnFailure": "",
                "ExecStartPre": "", "ExecStartPost": "", "ExecStop": "", "ExecStopPost": "", "ExecCondition": "",
                "Restart": "no"}

FIXTURE_SCRIPT = b"""#!/bin/sh
# B6PROOF FIXTURE (disposable VM only). Stands in for the unresolved G5 daemon entry point.
mode=$(cat /etc/b6proof-mode)
echo "B6PROOF-FIXTURE-RUN mode=$mode invocation=$INVOCATION_ID uid=$(id -u) gid=$(id -g)"
case "$mode" in
  exit78) exit 78 ;;
  exit1) exit 1 ;;
  clean) cd /srv/jarvis/app && exec env PYTHONPATH=/srv/jarvis/app /srv/jarvis/venv/bin/python -B tests/_cp0708_service_worker.py clean ;;
  *) exit 2 ;;
esac
"""
FIXTURE_DROPIN = b"""# B6PROOF FIXTURE (disposable VM only): the main process is a fixture, never the daemon.
[Unit]
StartLimitIntervalSec=600
StartLimitBurst=3

[Service]
ExecStart=
ExecStart=/usr/local/libexec/b6proof-fixture
"""
NOSANDBOX_DROPIN = b"""# B6PROOF FIXTURE (P3-SD-CLEAN-NS only): removes the runbook's ProtectSystem/ReadWritePaths mounts.
[Service]
ProtectSystem=no
ReadWritePaths=
"""
TRANSPORT_STUB = b"""#!/bin/sh
# B6PROOF FIXTURE: local recording stub, NOT the reviewed off-host alert transport.
cat >> /var/log/b6proof-alerts.jsonl
"""

FILE_POLICY = "unexpected owner, mode or alias"
P1_EXPECT = {
    # id: (kind, exception type, message needle, exact expected observation)
    "P1-POS-PIN": ("admit", None, None, "pin_directory(/srv/b6p1/store root:jarvis 1770, writable_group=jarvis) and Directory.verify() raise nothing"),
    "P1-POS-OPEN": ("admit", None, None, "Directory.checked_open('ok.w', uid=jarvis, gid=jarvis, mode=0o640) returns a descriptor"),
    "P1-POS-DBOPEN": ("admit", None, None, "Directory.checked_open('ok.db', uid=0, gid=jarvis, mode=0o660) returns a descriptor"),
    "P1-POS-DAEMON": ("admit", None, None, "SafetyBinding(uid=jarvis, gid=jarvis).require_daemon() raises nothing under setpriv jarvis credentials"),
    "P1-POS-SQLFD": ("admit", None, None, "verify_sqlite_descriptor finds the descriptor newly opened by sqlite3.connect('file:/srv/b6p1/store/ok.db?mode=ro')"),
    "P1-MOUNTID": ("mount", None, None, "mount_id returns decimal IDs; '/' and /srv/b6p1/store share one ID; the bind mount /srv/b6p1/d-bind has a different ID"),
    "P1-R-UID": ("refuse", "BindingError", FILE_POLICY, "checked_open('baduid.w' root:jarvis 0640, expected uid jarvis) raises BindingError 'unexpected owner, mode or alias'"),
    "P1-R-GID": ("refuse", "BindingError", FILE_POLICY, "checked_open('badgid.w' jarvis:root 0640) raises BindingError 'unexpected owner, mode or alias'"),
    "P1-R-MODE": ("refuse", "BindingError", FILE_POLICY, "checked_open('badmode.w' jarvis:jarvis 0644) raises BindingError 'unexpected owner, mode or alias'"),
    "P1-R-ACL-WIDE": ("refuse", "BindingError", FILE_POLICY, "checked_open('aclwide.w' 0640 + ACL user:nobody:rw-, mask makes mode 0660) raises BindingError 'unexpected owner, mode or alias'"),
    "P1-R-ACL-NARROW": ("refuse", "BindingError", FILE_POLICY, "checked_open('aclnarrow.w' 0640 + ACL user:nobody:r--, mode stays 0640) raises BindingError 'unexpected owner, mode or alias' (code reading predicts ADMIT = FAIL: no ACL check)"),
    "P1-R-SYMLINK": ("refuse", "BindingError", FILE_POLICY, "checked_open('link.w' symlink to ok.w) raises BindingError 'unexpected owner, mode or alias'"),
    "P1-R-HARDLINK": ("refuse", "BindingError", FILE_POLICY, "checked_open('hl1.w', st_nlink=2) raises BindingError 'unexpected owner, mode or alias'"),
    "P1-R-FILEMOUNT": ("refuse", "BindingError", "unexpected file mount", "checked_open('mnt.w', a file bind mount) raises BindingError 'unexpected file mount: mnt.w'"),
    "P1-R-DIR-UID": ("refuse", "BindingError", "unexpected directory owner or mount", "pin_directory(/srv/b6p1/d-baduid jarvis:jarvis 1770) raises BindingError 'unexpected directory owner or mount'"),
    "P1-R-DIR-GID": ("refuse", "PermissionError", "[Errno 13]", "pin_directory(/srv/b6p1/d-badgid root:root 1770) as jarvis raises PermissionError [Errno 13] (DAC refuses the open before the policy check)"),
    "P1-R-DIR-GID-POLICY": ("refuse", "BindingError", "expected root-owned sticky safety store", "same directory as root (DAC bypassed) raises BindingError 'expected root-owned sticky safety store'"),
    "P1-R-DIR-MODE": ("refuse", "BindingError", "expected root-owned sticky safety store", "pin_directory(/srv/b6p1/d-badmode root:jarvis 0770) raises BindingError 'expected root-owned sticky safety store'"),
    "P1-R-DIR-ACL": ("refuse", "BindingError", "", "pin_directory(/srv/b6p1/d-acl root:jarvis 1770 + ACL user:nobody:rwx, mode stays 1770) raises BindingError (code reading predicts ADMIT = FAIL: no ACL check)"),
    "P1-R-DIR-WANC": ("refuse", "BindingError", "unverified or replaceable directory", "pin_directory(/srv/b6p1/d-wanc/child, ancestor root:root 0777) raises BindingError 'unverified or replaceable directory: /srv/b6p1/d-wanc'"),
    "P1-R-DIR-SYMLINK": ("errno", None, (20, 40), "pin_directory(/srv/b6p1/d-link, a symlink to store) raises OSError with errno 20 (ENOTDIR) or 40 (ELOOP) from O_NOFOLLOW|O_DIRECTORY"),
    "P1-R-DIR-MOUNT": ("refuse", "BindingError", "unexpected directory owner or mount", "pin_directory(/srv/b6p1/d-bind, a bind mount of store) raises BindingError 'unexpected directory owner or mount'"),
    "P1-R-REPLACED": ("refuse", "BindingError", "directory replaced: /srv/b6p1/repl", "after root renames the pinned /srv/b6p1/repl away and recreates it with the same policy, Directory.verify() raises BindingError 'directory replaced: /srv/b6p1/repl'"),
    "P1-R-DAEMON-UID": ("refuse", "BindingError", "runtime UID or primary GID differs from the manifest", "require_daemon() with manifest uid = jarvis+1 raises BindingError 'runtime UID or primary GID differs from the manifest'"),
    "P1-R-DAEMON-GID": ("refuse", "BindingError", "runtime UID or primary GID differs from the manifest", "require_daemon() with manifest gid = jarvis+1 raises BindingError 'runtime UID or primary GID differs from the manifest'"),
    "P1-R-DAEMON-CAPS": ("refuse", "BindingError", "daemon has Linux capabilities", "as root with manifest uid=0 gid=0, require_daemon() raises BindingError 'daemon has Linux capabilities'"),
    "P1-R-SQLFD-STALE": ("refuse", "BindingError", "no newly observed matching SQLite file descriptor", "descriptor inventory taken AFTER sqlite3.connect: verify_sqlite_descriptor raises BindingError 'no newly observed matching SQLite file descriptor'"),
    "P1-R-SQLFD-MOUNT": ("refuse", "BindingError", "no newly observed matching SQLite file descriptor", "sqlite3.connect through the bind mount path /srv/b6p1/d-bind/ok.db (same inode, other mount): verify_sqlite_descriptor raises BindingError 'no newly observed matching SQLite file descriptor'"),
}
ALL_IDS = (
    ["S0-DAEMON-DISABLED", "S1-COMMIT", "S1-LF", "S2-ARTIFACTS", "S2-UNIT", "S2-ENROLLED"]
    + list(P1_EXPECT)
    + ["P2-STATUS-BASE", "P2-WAL-SIDECARS", "P2-WAL-STATUS", "P2-FD-READ", "P2-SUB-SWAP-READ",
       "P2-SUB-STATUS-REFUSED", "P2-SUB-SWAP-TRIP", "P2-SUB-TRIP-UNCONFIRMED", "P2-SUB-REPL-UNCHANGED",
       "P2-SUB-ORIG-ARMED", "P2-TRIP-CONFIRMED", "P2-FD-TRIP", "P2-STATUS-AFTER-TRIP"]
    + ["P3-RB-ABSENT", "P3-RB-PRESENT", "P3-RB-BADMODE", "P3-RB-UNPROTECTED", "P3-DC-RELEASED",
       "P3-DC-MARKER", "P3-DC-NOMARKER", "P3-DC-STALE", "P3-DC-REUSED", "P3-SD-HALTREFUSE",
       "P3-SD-EXIT78", "P3-MARKER-RECORD", "P3-SD-EXIT1", "P3-SD-CLEAN-1", "P3-SD-CLEAN-2",
       "P3-SD-CLEAN-NS-1", "P3-SD-CLEAN-NS-2"]
    + ["P4-HALT-PRESENT", "P4-HALT-ABSENT", "P4-F2", "P4-F3", "P4-F4", "P4-ORDER", "P4-F4-NOSYNC"]
    + ["FINAL-HALT", "FINAL-DAEMON", "FINAL-MOUNTS"]
)
NOT_TESTED = {
    "NT-B0B3": "B0-B3 ceremony and custody: needs HP authorization, continuous custody record and writer quiescence; no ceremony adapter exists in the draft",
    "NT-OFFHOST": "Off-host alert delivery and outage: no reviewed transport exists; a local recording stub (fixture) captured the event JSON only",
    "NT-RELEASE": "HP-only release (P4/C4): not implemented in the draft",
    "NT-G5": "Real daemon entry point and shutdown hook: held by G5; a fixture ExecStart stands in for the main process",
    "NT-B4": "B4 target host: deferred; this is a disposable VirtualBox clone",
    "NT-MIGRATION": "Migration, backup/restore, ceremony interruption and post-failure inventory: outside the P1-P4 scope authorized for this kit",
}


class SetupError(RuntimeError):
    pass


def canonical(record):
    return (json.dumps(record, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def sha256_file(path):
    with open(path, "rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def jarvis_ids():
    entry = pwd.getpwnam("jarvis")
    return entry.pw_uid, entry.pw_gid


def lst(path):
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return None
    return [info.st_uid, info.st_gid, oct(stat.S_IMODE(info.st_mode))]


def read_mounts():
    """(target, fstype, source) from /proc/self/mountinfo; raises if it cannot be read or parsed."""
    rows = []
    with open("/proc/self/mountinfo", encoding="utf-8") as handle:
        for line in handle:
            parts = line.split()
            sep = parts.index("-")
            target = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), parts[4])
            rows.append((target, parts[sep + 1], parts[sep + 2]))
    if not any(r[0] == "/" for r in rows):
        raise RuntimeError("mountinfo has no root mount")
    return rows


def mount_of(path, rows):
    return max((r for r in rows if path == r[0] or path.startswith(r[0].rstrip("/") + "/")), key=lambda r: len(r[0]))


def path_problems(rows, exists=os.path.exists, realpath=os.path.realpath):
    """Resolve the actual write targets. Pure over its inputs so it can be checked offline."""
    problems = [f"forbidden mount {t} ({f} from {s})" for t, f, s in rows
                if f in FORBIDDEN_FS or f.startswith("fuse")]
    for path in WRITE_TARGETS:
        if not exists(path):
            continue
        if realpath(path) != path:
            problems.append(f"{path} resolves through a link to {realpath(path)}")
        target, fstype, source = mount_of(path, rows)
        if target != "/" or fstype not in LOCAL_FS:
            problems.append(f"{path} is on {target} ({fstype} from {source}), expected the local root mount")
    for target, fstype, _ in rows:
        if any(target.startswith(base + "/") for base in NESTED_FORBIDDEN):
            problems.append(f"nested mount {target} ({fstype}) below a write target")
    run_mount = mount_of("/run", rows)
    if run_mount[0] != "/run" or run_mount[1] != "tmpfs":
        problems.append(f"/run is {run_mount}, expected tmpfs")
    return problems


def mount_problems():
    """Enforced before any privileged write."""
    return path_problems(read_mounts())


def check_launch(launch, dmi, self_sha, bundle_sha):
    """Authenticate the launcher record against the pins and the live DMI UUID. Returns None or a refusal."""
    if type(launch) is not dict or set(launch) != {"run_id", "clone_uuid", "guest_sha256", "bundle_sha256", "commit"}:
        return "launch record has unexpected fields"
    clone = launch["clone_uuid"]
    if not isinstance(clone, str) or not re.fullmatch(UUID_RE, clone):
        return "launch record clone UUID malformed"
    if clone == OFFICIAL_UUID or dmi == OFFICIAL_UUID:
        return "official VM UUID refused"
    if dmi != clone:
        return f"DMI product UUID {dmi} is not the recorded clone {clone}"
    if not isinstance(launch["run_id"], str) or not re.fullmatch(r"[0-9a-f]{32}", launch["run_id"]):
        return "launch record run ID malformed"
    if launch["guest_sha256"] != self_sha:
        return "running script differs from the launcher-pinned guest digest"
    if launch["bundle_sha256"] != PINNED_BUNDLE_SHA or bundle_sha != PINNED_BUNDLE_SHA:
        return "bundle differs from the pinned SHA-256"
    if launch["commit"] != PINNED_COMMIT:
        return "commit differs from the pinned commit"
    return None


def read_protected(path, uid, gid, mode, limit=4096):
    """Read a small file only if it and its parent are the expected non-link, owned, mode-exact objects."""
    parent = os.lstat(path.parent)
    if not stat.S_ISDIR(parent.st_mode) or parent.st_uid != 0 or parent.st_mode & 0o022:
        raise PermissionError(f"unprotected directory {path.parent}")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) != (uid, gid, mode)):
            raise PermissionError(f"unprotected file {path}")
        return os.read(fd, limit)
    finally:
        os.close(fd)


def load_launch():
    """Root routes: the protected launcher record, verified with the staged hashes, must match DMI and pins."""
    if os.geteuid() != 0:
        raise SystemExit("REFUSED: root route requires root")
    try:
        launch = json.loads(read_protected(LAUNCH, 0, 0, 0o600))
        error = check_launch(launch, DMI.read_text(encoding="ascii").strip().lower(),
                             sha256_file(__file__), sha256_file(BUNDLE))
    except Exception as exc:
        error = f"no trusted launcher record ({type(exc).__name__}: {exc})"
    if error:
        print(f"REFUSED: {error}", file=sys.stderr)
        raise SystemExit(97)
    return launch


def require_clone():
    """Internal root modes: trusted launcher record AND the run record of this run, both bound to the clone."""
    launch = load_launch()
    try:
        info = json.loads(read_protected(EV / "run-info.json", 0, 0, 0o600))
    except Exception:
        raise SystemExit("REFUSED: internal modes run only inside an orchestrated run")
    if info.get("clone_uuid") != launch["clone_uuid"] or info.get("run_id") != launch["run_id"]:
        raise SystemExit("REFUSED: run record does not match the launcher record")
    return launch


def check_session(session, nonce):
    if type(session) is not dict or set(session) != {"run_id", "clone_uuid", "nonce"}:
        return "session record has unexpected fields"
    if not isinstance(session["clone_uuid"], str) or not re.fullmatch(UUID_RE, session["clone_uuid"]) \
            or session["clone_uuid"] == OFFICIAL_UUID:
        return "session clone UUID malformed or official"
    if not re.fullmatch(r"[0-9a-f]{32}", str(nonce)) or session["nonce"] != nonce:
        return "driver nonce does not match the live session"
    return None


def require_session(nonce):
    """Driver route (any uid): only inside a live orchestrated run, via the root-written session record."""
    try:
        session = json.loads(read_protected(SESSION, 0, jarvis_ids()[1], 0o640))
        error = check_session(session, nonce)
    except Exception as exc:
        error = f"no live session ({type(exc).__name__})"
    if error:
        print(f"REFUSED: {error}", file=sys.stderr)
        raise SystemExit(97)


def coord(command):
    """Ask the root coordinator thread for one whitelisted filesystem action."""
    with open(REQ, "w", encoding="ascii") as handle:
        handle.write(command + "\n")
    with open(ACK, encoding="ascii") as handle:
        reply = json.loads(handle.readline())
    if not reply.get("ok"):
        raise RuntimeError(f"coordinator refused {command}: {reply}")
    return reply


# ---------------------------------------------------------------- drivers (jarvis)

def drv_modules():
    sys.path.insert(0, str(APP))
    from core import safety, safety_binding
    return safety, safety_binding


def status_json(switch):
    result = switch.status()
    return {"halted": result.halted, "sources": [s.value for s in result.sources], "detail": result.detail}


def trip_json(result, raised):
    return {"raised": raised, "code": result.code, "witness": asdict(result.witness),
            "database": asdict(result.database)}


def drv_readstate():
    safety, b = drv_modules()
    out = {"ids": [os.getuid(), os.getgid(), os.getgroups()]}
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


def drv_p1(as_root):
    safety, b = drv_modules()
    juid, jgid = jarvis_ids()
    out = {}

    def probe(cid, fn):
        try:
            detail = fn()
        except BaseException as exc:
            out[cid] = {"raised": True, "type": type(exc).__name__, "msg": str(exc),
                        "errno": getattr(exc, "errno", None)}
        else:
            out[cid] = {"raised": False, "detail": detail}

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
                               b.ANCHOR / b.HALT, "0" * 32, uid, gid, "0" * 64)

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

    if as_root:
        probe("P1-R-DAEMON-CAPS", lambda: binding_for(0, 0).require_daemon())
        probe("P1-R-DIR-GID-POLICY", lambda: pin(P1 / "d-badgid"))
        return out
    probe("P1-POS-PIN", lambda: pin(P1_STORE))
    probe("P1-POS-OPEN", lambda: store_file("ok.w", juid, 0o640))
    probe("P1-POS-DBOPEN", lambda: store_file("ok.db", 0, 0o660))
    probe("P1-POS-DAEMON", lambda: binding_for(juid, jgid).require_daemon())
    probe("P1-POS-SQLFD", lambda: sqlfd(P1_STORE / "ok.db"))
    probe("P1-MOUNTID", mount_ids)
    for cid, name in (("P1-R-UID", "baduid.w"), ("P1-R-GID", "badgid.w"), ("P1-R-MODE", "badmode.w"),
                      ("P1-R-ACL-WIDE", "aclwide.w"), ("P1-R-ACL-NARROW", "aclnarrow.w"),
                      ("P1-R-SYMLINK", "link.w"), ("P1-R-HARDLINK", "hl1.w"),
                      ("P1-R-FILEMOUNT", "mnt.w")):
        probe(cid, lambda n=name: store_file(n, juid, 0o640))
    for cid, name in (("P1-R-DIR-UID", "d-baduid"), ("P1-R-DIR-GID", "d-badgid"),
                      ("P1-R-DIR-MODE", "d-badmode"), ("P1-R-DIR-ACL", "d-acl"),
                      ("P1-R-DIR-WANC", "d-wanc/child"), ("P1-R-DIR-SYMLINK", "d-link"),
                      ("P1-R-DIR-MOUNT", "d-bind")):
        probe(cid, lambda n=name: pin(P1 / n))
    probe("P1-R-REPLACED", replaced)
    probe("P1-R-DAEMON-UID", lambda: binding_for(juid + 1, jgid).require_daemon())
    probe("P1-R-DAEMON-GID", lambda: binding_for(juid, jgid + 1).require_daemon())
    probe("P1-R-SQLFD-STALE", lambda: sqlfd(P1_STORE / "ok.db", stale=True))
    probe("P1-R-SQLFD-MOUNT", lambda: sqlfd(P1 / "d-bind" / "ok.db"))
    return out


def drv_p2_status():
    safety, _ = drv_modules()
    return status_json(safety.KillSwitch(_defer_status=True))


def drv_p2_status_wal():
    safety, b = drv_modules()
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
        # Contemporaneous: the holder is still connected, so this second stat brackets the status() call.
        after = {suffix: lst(f"{current.db}{suffix}") for suffix in ("-wal", "-shm")}
    finally:
        os.close(done_w)
        os.waitpid(pid, 0)
    return {"pid": os.getpid(), "holder_pid": pid, "holder_journal_mode": holder_mode,
            "sidecars_during_status": sidecars, "sidecars_after_status": after, **result}


def substituting(record):
    """Swap the DB pathname only for the duration of the first sqlite3.connect call."""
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
    safety, _ = drv_modules()
    record = {}
    real, sqlite3.connect = substituting(record)
    try:
        switch = safety.KillSwitch(_defer_status=True)
        if not trip:
            return {**status_json(switch), "substitution": record}
        try:
            result = trip_json(switch.trip("b6proof P2 substitution", by="b6proof"), False)
        except safety.TripPersistenceError as exc:
            result = trip_json(exc.result, True)
        return {**result, "substitution": record}
    finally:
        sqlite3.connect = real


def drv_p2_trip():
    safety, _ = drv_modules()
    switch = safety.KillSwitch(_defer_status=True)
    try:
        result = trip_json(switch.trip("b6proof P2 trip", by="b6proof"), False)
    except safety.TripPersistenceError as exc:
        result = trip_json(exc.result, True)
    return {"pid": os.getpid(), **result}


DRIVERS = {
    "readstate": drv_readstate,
    "p1": lambda: drv_p1(False),
    "p1-root": lambda: drv_p1(True),
    "p2-status": drv_p2_status,
    "p2-status-wal": drv_p2_status_wal,
    "p2-sub-status": lambda: drv_p2_sub(False),
    "p2-sub-trip": lambda: drv_p2_sub(True),
    "p2-trip": drv_p2_trip,
}


# ---------------------------------------------------------------- root helper modes

def load_maintenance():
    import runpy
    return runpy.run_path(str(LIBEXEC / "jarvis-safety-maintenance"), run_name="_cp0708_installed")


def mode_enroll():
    m = load_maintenance()
    b, safety = m["binding"], m["safety"]
    m["assert_flag"]("RESTART_BLOCK", {"b6proof": "enrollment"})
    current = b.load_binding()
    if current.db != DB or current.witness != WITNESS or not current.halt_present():
        raise SystemExit("unexpected binding or HALT absent")
    fd = os.open(DB, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.fchown(fd, 0, current.gid)
    os.fchmod(fd, 0o660)
    os.close(fd)
    with closing(sqlite3.connect(DB, isolation_level=None)) as conn:
        if conn.execute("PRAGMA journal_mode=WAL").fetchone() != ("wal",):
            raise SystemExit("WAL mode unavailable")
        m["_transition"](conn, current, "P1")
    m["stage_armed_witness"](current, 1)
    with closing(sqlite3.connect(DB, isolation_level=None)) as conn:
        m["_transition"](conn, current, "ACTIVE")
    left = [s for s in ("-wal", "-shm", "-journal") if os.path.lexists(f"{DB}{s}")]
    if left:
        raise SystemExit(f"root-owned SQLite sidecars remain: {left}")
    snapshot = safety._read_db(current)
    with current.store() as directory:
        witness = current.read_witness(directory)
    if snapshot != (1, "ACTIVE", "ARMED") or witness["epoch"] != 1 or witness["state"] != "ARMED":
        raise SystemExit(f"enrollment read-back failed: {snapshot} {witness}")
    os.unlink(BLOCK)
    print(json.dumps({"db": list(snapshot), "witness": witness, "manifest_sha256": current.digest}))
    return 0


def mode_flag(name):
    load_maintenance()["assert_flag"](name, {"b6proof": name})
    return 0


# ---------------------------------------------------------------- root orchestrator

RESULTS = {}
COUNTER = [0]


def log(message):
    line = f"{time.strftime('%H:%M:%S')} {message}"
    print(line, flush=True)
    with open(EV / "run.log", "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def run(name, argv, *, check=False, env=None, timeout=600):
    COUNTER[0] += 1
    tag = f"{COUNTER[0]:03d}-{name}"
    argv = [str(a) for a in argv]
    began = time.time()
    try:
        done = subprocess.run(argv, capture_output=True, env=env, timeout=timeout, cwd="/")
        rc, out, err = done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired as exc:
        rc, out, err = "TIMEOUT", exc.stdout or b"", exc.stderr or b""
    line = shlex.join(argv)
    with open(EV / "commands.log", "a", encoding="utf-8") as handle:
        handle.write(f"{tag}\trc={rc}\t{time.time() - began:.1f}s\t{line}\n")
    (EV / "cmd" / f"{tag}.txt").write_bytes(b"$ " + line.encode() + b"\n--- stdout\n" + out
                                            + b"\n--- stderr\n" + err + f"\n--- rc={rc}\n".encode())
    out, err = out.decode("utf-8", "replace"), err.decode("utf-8", "replace")
    if check and rc != 0:
        raise SetupError(f"{tag} failed rc={rc}: {err[-600:]}")
    return rc, out, err


def quiet(argv):
    return subprocess.run(argv, capture_output=True, text=True, cwd="/").stdout.strip()


def check(cid, expected, observed, ok):
    verdict = "PASS" if ok else "FAIL"
    if cid in RESULTS:
        verdict, observed = "FAIL", f"DUPLICATE CHECK ID; {observed}"
    RESULTS[cid] = (verdict, expected, str(observed))
    log(f"CHECK {cid} {verdict} | expected: {expected} | observed: {observed}")


def receipt(name, *paths):
    paths = [str(p) for p in paths]
    run(f"receipt-{name}-stat", ["stat", "-c", "%n|%F|%U:%G|%u:%g|%a|ino=%i|nlink=%h|dev=%d", *paths])
    run(f"receipt-{name}-getfacl", ["getfacl", "-p", "-n", *paths])
    run(f"receipt-{name}-ls", ["ls", "-land", "--time-style=full-iso", *paths])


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


def set_dir(path, uid, gid, mode):
    before = lst(path)
    if before is None:
        os.mkdir(path)
    os.chown(path, uid, gid)
    os.chmod(path, mode)
    log(f"directory {path}: before={before} after={lst(path)}")


NONCE = [None]          # live session nonce, written to SESSION by main_root after authentication
UNIT_VERIFIED = [False]  # True only while the effective units match the allowlist; gates every stop/start


def unit_show(unit, props):
    _, out, _ = run("unit-show", ["systemctl", "show", "--all", unit, "-p", ",".join(props)])
    values = {}
    for line in out.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = f"{values[key]} {value}" if key in values else value
    return values


def exec_entries(value):
    """[(path, argv, flags)] from `systemctl show` renderings '{ path=P ; argv[]=A ; [flags=F ;] ... }'."""
    out = []
    for entry in re.findall(r"\{ (path=.*?) \}", value):
        match = re.match(r"path=(.*?) ; argv\[\]=(.*?) ; (?:flags=(.*?) ; )?", entry + " ; ")
        if match:
            out.append((match.group(1), match.group(2), match.group(3) or ""))
    return out


def verify_units(ns=False):
    """Exact effective configuration of jarvis.service and the alert instance. Returns the list of differences."""
    expected = {**EXPECT_UNIT, **(NS_CHANGES if ns else {})}
    props = unit_show("jarvis.service", UNIT_PROPS + ("ExecStartEx", "ExecStartPreEx"))
    diffs = [f"{k}: {props.get(k, '<missing>')!r} != {v!r}" for k, v in expected.items() if props.get(k, "") != v]
    start = exec_entries(props.get("ExecStartEx", ""))
    want_start = [(str(FIXTURE), str(FIXTURE), "")]
    if start != want_start:
        diffs.append(f"ExecStart {start} != {want_start}")
    pre = exec_entries(props.get("ExecStartPreEx", ""))
    want_pre = [("/bin/sh", HALT_GATE_ARGV, ""),
                (str(LIBEXEC / "jarvis-restart-block-check"), str(LIBEXEC / "jarvis-restart-block-check"), "privileged"),
                (str(LIBEXEC / "jarvis-death-check"), str(LIBEXEC / "jarvis-death-check"), "privileged")]
    if pre != want_pre:
        diffs.append(f"ExecStartPre {pre} != {want_pre}")
    alert = unit_show(ALERT_UNIT, ALERT_PROPS + ("ExecStartEx",))
    diffs += [f"alert {k}: {alert.get(k, '<missing>')!r} != {v!r}" for k, v in EXPECT_ALERT.items() if alert.get(k, "") != v]
    alert_start = exec_entries(alert.get("ExecStartEx", ""))
    want_alert = [(str(LIBEXEC / "jarvis-death-check"), f"{LIBEXEC / 'jarvis-death-check'} --alert", "")]
    if alert_start != want_alert:
        diffs.append(f"alert ExecStart {alert_start} != {want_alert}")
    return diffs


def gated_start(name):
    """Every unit start re-verifies the exact effective configuration first."""
    diffs = verify_units(ns=(DROPIN_DIR / "30-b6proof-nosandbox.conf").exists())
    if diffs:
        UNIT_VERIFIED[0] = False
        log(f"UNIT ALLOWLIST FAILED before start; no start or stop will be issued: {diffs}")
        raise SetupError("effective unit changed before start")
    return run(name, ["systemctl", "start", "jarvis.service"], timeout=180)[0]


def gated_stop(name):
    if not UNIT_VERIFIED[0]:
        log(f"{name}: unit not verified; systemctl stop NOT issued")
        return
    run(name, ["systemctl", "stop", "jarvis.service"])


def drv(name, action, trace=None, as_root=False):
    juid, jgid = jarvis_ids()
    argv = [VENV_PY, "-I", "-B", str(SELF), "drv", action, NONCE[0]]
    if not as_root:
        argv = ["env", "-i", "PATH=/usr/bin:/bin", "LANG=C.UTF-8", "setpriv", f"--reuid={juid}",
                f"--regid={jgid}", "--clear-groups", "--", *argv]
    if trace:
        argv = ["strace", "-f", "-yy", "-tt", "-o", str(EV / "strace" / f"{trace}.strace"),
                "-e", "trace=open,openat,close,dup,dup2,dup3,fcntl", *argv]
    rc, out, err = run(name, argv, timeout=300)
    try:
        return json.loads(out.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return {"driver_error": f"rc={rc}", "stderr": err[-800:]}


def coordinator():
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
    while True:
        with open(REQ, encoding="ascii") as handle:
            command = handle.readline().strip()
        try:
            reply = {"ok": True, **actions[command]()}
        except Exception as exc:
            reply = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        with open(EV / "coordinator.log", "a", encoding="utf-8") as handle:
            handle.write(f"{time.time():.3f} {command} {json.dumps(reply)}\n")
        with open(ACK, "w", encoding="ascii") as handle:
            handle.write(json.dumps(reply) + "\n")


def restore_halt():
    write_root_file(HALT, HALT_ORIG.read_bytes(), 0o644)


def wait_quiet(timeout=240):
    end = time.time() + timeout
    while time.time() < end:
        states = [quiet(["systemctl", "show", "-p", "ActiveState", "--value", u])
                  for u in ("jarvis.service", ALERT_UNIT)]
        if all(s not in ("active", "activating", "deactivating", "reloading") for s in states):
            return True
        time.sleep(2)
    log("WARNING: units did not settle")
    return False


def reset_state(halt):
    if not UNIT_VERIFIED[0]:
        raise SetupError("reset refused: effective unit not verified")
    gated_stop("reset-stop")
    wait_quiet()
    run("reset-failed", ["systemctl", "reset-failed", "jarvis.service"])
    run("reset-failed-alert", ["systemctl", "reset-failed", ALERT_UNIT])
    for entry in os.listdir(STORE):
        os.unlink(STORE / entry)
    for name in (DB.name, WITNESS.name):
        run("reset-copy", ["cp", "-a", PRISTINE / name, STORE / name], check=True)
    for path in (BLOCK, MARKER):
        if os.path.lexists(path):
            os.unlink(path)
    write_root_file(RECORD, b"RELEASED\n", 0o600)
    if halt:
        restore_halt()
    elif os.path.lexists(HALT):
        os.unlink(HALT)


def journal_cursor():
    _, out, _ = run("journal-cursor", ["journalctl", "-n", "1", "--show-cursor", "-o", "cat", "--no-pager"])
    for line in reversed(out.splitlines()):
        if line.startswith("-- cursor: "):
            return line[len("-- cursor: "):].strip()
    raise SetupError("journal cursor unavailable")


def journal_since(name, cursor):
    time.sleep(2)
    _, out, _ = run(name, ["journalctl", "--after-cursor", cursor, "-u", "jarvis.service", "-u", ALERT_UNIT,
                           "-o", "short-precise", "--no-pager"])
    return out


def journal_json(name, cursor):
    rc, out, _ = run(name, ["journalctl", "--after-cursor", cursor, "-u", "jarvis.service", "-o", "json", "--no-pager"])
    entries = []
    for line in out.splitlines():
        try:
            entries.append(json.loads(line))
        except ValueError:
            pass
    return entries


def unit_props():
    _, out, _ = run("unit-show", ["systemctl", "show", "jarvis.service", "-p",
                                  "ActiveState,SubState,Result,NRestarts,ExecMainStatus,ExecMainCode,InvocationID"])
    return dict(line.split("=", 1) for line in out.splitlines() if "=" in line)


def record_json():
    try:
        return json.loads(RECORD.read_bytes())
    except (OSError, ValueError):
        return RECORD.read_bytes().decode("ascii", "replace") if RECORD.exists() else None


def alerts_offset():
    return ALERTS.stat().st_size if ALERTS.exists() else 0


def alerts_since(offset):
    events = []
    for line in ALERTS.read_bytes()[offset:].decode("ascii", "replace").splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    return events


def strace_opens(path, pid):
    """SQLite VFS opens (absolute pathname) of the DB set by one process, with returned fds.

    The binding's own inventory opens use a directory fd and a relative name, so
    they are counted separately and cannot satisfy the SQLite-open checks.
    """
    sqlite_fds = {str(DB): [], f"{DB}-wal": [], f"{DB}-shm": []}
    relative = dups = 0
    for line in Path(path).read_text(errors="replace").splitlines():
        if line.split(" ", 1)[0] != str(pid):
            continue
        match = re.search(r'\bopen(?:at)?\((?:AT_FDCWD[^,]*, )?"([^"]+)", [^)]*\) = (\d+)', line)
        if match and match.group(1) in sqlite_fds:
            sqlite_fds[match.group(1)].append(int(match.group(2)))
        if re.search(r'\bopenat\(\d+</srv/jarvis/safety>, "jarvis_safety\.db', line):
            relative += 1
        if re.search(r"\b(dup[23]?|fcntl)\(", line) and "jarvis_safety.db" in line:
            dups += 1
    return {"pid": pid, "sqlite_open_fds": sqlite_fds, "binding_relative_opens": relative,
            "dup_or_fcntl_lines_on_db_set": dups}


# ---------------------------------------------------------------- setup

def setup(commit):
    juid, jgid = jarvis_ids()
    for tool in ("strace", "setfacl", "getfacl", "setpriv", "git", "tar", "findmnt", "mount",
                 "umount", "systemctl", "journalctl", "install"):
        if shutil.which(tool) is None:
            raise SetupError(f"missing tool on the clone: {tool}")
    for name, argv in (("os-release", ["cat", "/etc/os-release"]), ("uname", ["uname", "-a"]),
                       ("systemd", ["systemctl", "--version"]), ("python3", ["/usr/bin/python3", "-VV"]),
                       ("venv-python", [VENV_PY, "-I", "-c", "import sys,sqlite3;print(sys.version,sqlite3.sqlite_version)"]),
                       ("strace", ["strace", "-V"]), ("id-jarvis", ["id", "jarvis"]),
                       ("unit-cat-before", ["systemctl", "cat", "jarvis.service"]),
                       ("findmnt", ["findmnt", "-R", "-o", "TARGET,SOURCE,FSTYPE,OPTIONS", "/"]),
                       ("etc-jarvis", ["ls", "-lan", "/etc/jarvis", "/srv/jarvis"])):
        run(f"env-{name}", argv)
    enabled = quiet(["systemctl", "is-enabled", "jarvis.service"])
    active = quiet(["systemctl", "is-active", "jarvis.service"])
    check("S0-DAEMON-DISABLED", "jarvis.service is-enabled prints exactly 'disabled' and is-active is inactive or failed",
          f"is-enabled={enabled!r} is-active={active!r}", enabled == "disabled" and active in ("inactive", "failed"))
    if enabled != "disabled" or active not in ("inactive", "failed"):
        raise SetupError("jarvis.service must be disabled and inactive")
    if not HALT.is_file() or HALT.is_symlink():
        raise SetupError("/etc/jarvis/HALT is not a regular file")
    HALT_ORIG.write_bytes(HALT.read_bytes())
    receipt("halt-before", HALT)
    for path in (Path("/"), Path("/usr"), Path("/usr/local")):
        info = os.lstat(path)
        if info.st_uid != 0 or info.st_mode & 0o022:
            raise SetupError(f"helper ancestor not protected: {path}")

    # S1: scratch tree from the bundle; install 01-CORE-ENGINE as /srv/jarvis/app.
    repo = WORK / "repo.git"
    run("git-clone-bundle", ["git", "clone", "--quiet", "--bare", BUNDLE, repo], check=True)
    _, full, _ = run("git-rev-parse", ["git", "-C", repo, "rev-parse", "--verify", f"{commit}^{{commit}}"])
    blobs = {rel: run("git-blob", ["git", "-C", repo, "rev-parse", f"{commit}:01-CORE-ENGINE/{rel}"])[1].strip()
             for rel in PINNED_BLOBS}
    blob_diff = {rel: b for rel, b in blobs.items() if b != PINNED_BLOBS[rel]}
    commit_ok = full.strip() == commit == PINNED_COMMIT and not blob_diff
    check("S1-COMMIT", f"bundle resolves the pinned commit {PINNED_COMMIT} and every pinned layout path has its "
          "pinned blob ID", f"commit={full.strip()} blob_mismatch={blob_diff}", commit_ok)
    if not commit_ok:
        raise SetupError("commit or pinned layout not in bundle")
    run("git-archive", ["git", "-C", repo, "archive", "--format=tar", "-o", WORK / "tree.tar", commit,
                        "01-CORE-ENGINE"], check=True)
    (WORK / "tree").mkdir(mode=0o700)
    run("tar-extract", ["tar", "-x", "-f", WORK / "tree.tar", "-C", WORK / "tree", "--no-same-owner"], check=True)
    run("git-ls-tree", ["git", "-C", repo, "ls-tree", "-r", commit, "--", "01-CORE-ENGINE/core/safety.py",
                        "01-CORE-ENGINE/core/safety_binding.py", "01-CORE-ENGINE/core/bootstrap.py",
                        "01-CORE-ENGINE/deploy/cp0708", "01-CORE-ENGINE/tests/_cp0708_service_worker.py"])
    if APP.is_symlink() or APP_ASIDE.exists():
        raise SetupError("unexpected /srv/jarvis/app layout")
    for path, uid, gid, mode in ((Path("/srv"), 0, 0, 0o755), (Path("/srv/jarvis"), 0, 0, 0o755),
                                 (ANCHOR, 0, 0, 0o755)):
        set_dir(path, uid, gid, mode)
    if APP.exists():
        os.rename(APP, APP_ASIDE)
    shutil.copytree(WORK / "tree" / "01-CORE-ENGINE", APP, symlinks=True)
    for root, dirs, files in os.walk(APP):
        os.lchown(root, 0, 0)
        os.chmod(root, 0o755)
        for name in files:
            path = os.path.join(root, name)
            os.lchown(path, 0, 0)
            if not os.path.islink(path):
                os.chmod(path, 0o755 if os.stat(path).st_mode & 0o111 else 0o644)
    source = APP / "deploy" / "cp0708"
    bad = [n for n in HELPERS if not (source / n).read_bytes().startswith(HELPER_SHEBANG)]
    bad += [n for n in os.listdir(source) if b"\r" in (source / n).read_bytes()]
    check("S1-LF", "every helper starts with '#!/usr/bin/python3 -I\\n'; no CR byte in deploy/cp0708/*",
          bad or "all LF", not bad)
    if bad:
        raise SetupError("helper bytes unusable on Linux")

    # S2: install the draft artifacts as deploy/cp0708/README.md specifies.
    write_root_file(HALT, HALT_ORIG.read_bytes(), 0o644)
    set_dir(LIBEXEC, 0, 0, 0o755)
    for name in HELPERS:
        run(f"install-{name}", ["install", "-o", "root", "-g", "root", "-m", "0755", source / name, LIBEXEC / name], check=True)
    set_dir(DROPIN_DIR, 0, 0, 0o755)
    run("install-dropin", ["install", "-o", "root", "-g", "root", "-m", "0644", source / "10-cp0708-interlock.conf",
                           DROPIN_DIR / "10-cp0708-interlock.conf"], check=True)
    run("install-alert-unit", ["install", "-o", "root", "-g", "root", "-m", "0644", source / "jarvis-halt-alert@.service",
                               UNIT_DIR / "jarvis-halt-alert@.service"], check=True)
    write_root_file(FIXTURE, FIXTURE_SCRIPT, 0o755)
    write_root_file(MODE_FILE, b"exit78\n", 0o644)
    write_root_file(DROPIN_DIR / "20-b6proof-fixture.conf", FIXTURE_DROPIN, 0o644)
    write_root_file(TRANSPORT, TRANSPORT_STUB, 0o700)
    write_root_file(ALERTS, b"", 0o600)
    if STORE.exists():
        raise SetupError(f"{STORE} already exists")
    set_dir(STORE, 0, jgid, 0o1770)
    set_dir(MARKER_DIR, 0, jgid, 0o1770)
    set_dir(RECORD_DIR, 0, 0, 0o700)
    write_root_file(RECORD, b"RELEASED\n", 0o600)
    pairs = [(source / n, LIBEXEC / n) for n in HELPERS] + [
        (source / "10-cp0708-interlock.conf", DROPIN_DIR / "10-cp0708-interlock.conf"),
        (source / "jarvis-halt-alert@.service", UNIT_DIR / "jarvis-halt-alert@.service")]
    with open(EV / "artifact-hashes.txt", "w", encoding="ascii") as handle:
        for rel in ("core/safety.py", "core/safety_binding.py", "core/bootstrap.py",
                    "tests/_cp0708_service_worker.py", *(f"deploy/cp0708/{n}" for n in sorted(os.listdir(source)))):
            handle.write(f"{sha256_file(APP / rel)}  {APP / rel}\n")
        for _, installed in pairs:
            handle.write(f"{sha256_file(installed)}  {installed}\n")
    installed_blobs = {str(APP / rel): (PINNED_BLOBS[rel], APP / rel) for rel in PINNED_BLOBS}
    for src, dst in pairs:
        installed_blobs[str(dst)] = (PINNED_BLOBS[f"deploy/cp0708/{src.name}"], dst)
    differ = []
    for name, (blob, path) in installed_blobs.items():
        got = run("hash-object", ["git", "hash-object", "--no-filters", path])[1].strip()
        if got != blob or lst(path)[:2] != [0, 0] or os.path.islink(path):
            differ.append(f"{name}: {got} != {blob} or not a root-owned regular file")
    check("S2-ARTIFACTS", "every installed copy (app tree, /usr/local/libexec helpers, drop-in, alert unit) is a root-owned "
          "regular file whose git blob ID equals the pinned blob ID", differ or "all match", not differ)
    if differ:
        raise SetupError("installed layout differs from the pins")
    run("daemon-reload", ["systemctl", "daemon-reload"], check=True)
    run("unit-cat-after", ["systemctl", "cat", "jarvis.service", "jarvis-halt-alert@.service"])
    diffs = verify_units()
    check("S2-UNIT", "effective jarvis.service equals EXPECT_UNIT exactly (credentials, restart settings, OnFailure alert "
          "instance, empty ExecCondition/ExecStartPost/ExecReload/ExecStop/ExecStopPost/OnSuccess, runbook sandbox, "
          "UnitFileState=disabled); ExecStartEx is exactly one fixture entry with argv "
          f"'{FIXTURE}'; ExecStartPreEx is exactly [HALT shell gate with full argv, restart-block-check (privileged), "
          "death-check (privileged)]; the alert instance equals EXPECT_ALERT with ExecStart 'jarvis-death-check --alert'. "
          "A FAIL stops the run and no unit is ever started or stopped", diffs or "exact match", not diffs)
    if diffs:
        raise SetupError("effective units are not the exact allowlisted configuration")
    UNIT_VERIFIED[0] = True
    _, manifest, _ = run("prepublication", [LIBEXEC / "jarvis-safety-maintenance", "prepublication", DB, juid, jgid], check=True)
    write_root_file(MANIFEST, manifest.encode("ascii"), 0o644)
    run("enroll", ["/usr/bin/python3", "-I", "-B", SELF, "enroll"], check=True)
    for name in (DB.name, WITNESS.name):
        run("pristine-copy", ["cp", "-a", STORE / name, PRISTINE / name], check=True)
    receipt("installed", ANCHOR, HALT, MANIFEST, TRANSPORT, STORE, DB, WITNESS, MARKER_DIR, RECORD_DIR, RECORD,
            *(LIBEXEC / n for n in HELPERS), DROPIN_DIR / "10-cp0708-interlock.conf",
            UNIT_DIR / "jarvis-halt-alert@.service", APP, APP / "core", APP / "core" / "safety.py")
    state = drv("enrolled-readstate", "readstate")
    check("S2-ENROLLED", "as jarvis: _read_db == [1,'ACTIVE','ARMED'] and witness epoch 1 state ARMED",
          state, state.get("db") == [1, "ACTIVE", "ARMED"] and (state.get("witness") or {}).get("state") == "ARMED"
          and (state.get("witness") or {}).get("epoch") == 1)
    if state.get("db") != [1, "ACTIVE", "ARMED"]:
        raise SetupError("enrollment not readable by jarvis")


# ---------------------------------------------------------------- proofs

def p1():
    juid, jgid = jarvis_ids()
    P1.mkdir(mode=0o755)
    os.chmod(P1, 0o755)

    def mkdir(path, uid, gid, mode):
        os.mkdir(path)
        os.chown(path, uid, gid)
        os.chmod(path, mode)

    def mkfile(path, uid, gid, mode):
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, b"b6proof\n")
        os.close(fd)
        os.chown(path, uid, gid)
        os.chmod(path, mode)

    mkdir(P1_STORE, 0, jgid, 0o1770)
    mkfile(P1_STORE / "ok.w", juid, jgid, 0o640)
    with closing(sqlite3.connect(P1_STORE / "ok.db")) as conn:
        conn.execute("CREATE TABLE t (x INTEGER)")
        conn.execute("INSERT INTO t VALUES (1)")
        conn.commit()
    os.chown(P1_STORE / "ok.db", 0, jgid)
    os.chmod(P1_STORE / "ok.db", 0o660)
    mkfile(P1_STORE / "baduid.w", 0, jgid, 0o640)
    mkfile(P1_STORE / "badgid.w", juid, 0, 0o640)
    mkfile(P1_STORE / "badmode.w", juid, jgid, 0o644)
    mkfile(P1_STORE / "aclwide.w", juid, jgid, 0o640)
    mkfile(P1_STORE / "aclnarrow.w", juid, jgid, 0o640)
    run("p1-acl-wide", ["setfacl", "-m", "u:nobody:rw-", P1_STORE / "aclwide.w"], check=True)
    run("p1-acl-narrow", ["setfacl", "-m", "u:nobody:r--", P1_STORE / "aclnarrow.w"], check=True)
    os.symlink("ok.w", P1_STORE / "link.w")
    mkfile(P1_STORE / "hl1.w", juid, jgid, 0o640)
    os.link(P1_STORE / "hl1.w", P1_STORE / "hl2.w")
    mkfile(P1_STORE / "mnt.w", juid, jgid, 0o640)
    mkdir(P1 / "other", 0, 0, 0o755)
    mkfile(P1 / "other" / "src.w", juid, jgid, 0o640)
    mkdir(P1 / "d-baduid", juid, jgid, 0o1770)
    mkdir(P1 / "d-badgid", 0, 0, 0o1770)
    mkdir(P1 / "d-badmode", 0, jgid, 0o770)
    mkdir(P1 / "d-acl", 0, jgid, 0o1770)
    run("p1-acl-dir", ["setfacl", "-m", "u:nobody:rwx", P1 / "d-acl"], check=True)
    mkdir(P1 / "d-wanc", 0, 0, 0o777)
    mkdir(P1 / "d-wanc" / "child", 0, jgid, 0o1770)
    os.symlink("store", P1 / "d-link")
    mkdir(P1 / "d-bind", 0, 0, 0o755)
    mkdir(P1 / "repl", 0, jgid, 0o1770)
    run("p1-bind-file", ["mount", "--bind", P1 / "other" / "src.w", P1_STORE / "mnt.w"], check=True)
    run("p1-bind-dir", ["mount", "--bind", P1_STORE, P1 / "d-bind"], check=True)
    run("p1-tree", ["find", P1, "-xdev", "-printf", "%p|%y|%u:%g|%m|ino=%i|nlink=%n\n"])
    receipt("p1", P1, P1_STORE, *sorted(P1_STORE.iterdir()),
            *(P1 / n for n in ("other", "d-baduid", "d-badgid", "d-badmode", "d-acl", "d-wanc",
                                 "d-wanc/child", "d-link", "d-bind", "repl")))
    run("p1-mounts", ["findmnt", "-R", "-o", "TARGET,SOURCE,ID", str(P1)])
    try:
        observed = drv("p1-jarvis", "p1")
        observed.update(drv("p1-root", "p1-root", as_root=True))
    finally:
        run("p1-umount-file", ["umount", P1_STORE / "mnt.w"])
        run("p1-umount-dir", ["umount", P1 / "d-bind"])
    for cid, (kind, exc_type, needle, expected) in P1_EXPECT.items():
        obs = observed.get(cid, {"missing": observed.get("driver_error", "not reported")})
        if kind == "admit":
            ok = obs.get("raised") is False
        elif kind == "mount":
            ids = obs.get("detail") or []
            ok = (obs.get("raised") is False and len(ids) == 3 and all(str(i).isdigit() for i in ids)
                  and ids[0] == ids[1] and ids[2] != ids[0])
        elif kind == "errno":
            ok = obs.get("raised") is True and obs.get("errno") in needle
        else:
            ok = obs.get("raised") is True and obs.get("type") == exc_type and needle in obs.get("msg", "")
        check(cid, expected, obs, ok)


def p2():
    juid, jgid = jarvis_ids()
    reset_state(halt=True)
    r = drv("p2-status", "p2-status", trace="p2-status")
    check("P2-STATUS-BASE", "status() as jarvis: halted=true and sources exactly ['halt_file'] (DB and witness admitted)",
          r, r.get("halted") is True and r.get("sources") == ["halt_file"])
    r = drv("p2-status-wal", "p2-status-wal", trace="p2-status-wal")
    want = [juid, jgid, "0o660"]
    check("P2-WAL-SIDECARS", f"while a jarvis WAL reader holds the DB: -wal and -shm exist as {want}",
          r.get("sidecars_during_status", r), r.get("sidecars_during_status") == {"-wal": want, "-shm": want})
    both = {"-wal": want, "-shm": want}
    check("P2-WAL-STATUS", f"contemporaneous WAL+SHM: sidecars stat'd immediately before AND after status() (holder "
          f"still connected) are both {both}; status() halted=true with sources exactly ['halt_file']",
          r, r.get("sidecars_during_status") == both and r.get("sidecars_after_status") == both
          and r.get("halted") is True and r.get("sources") == ["halt_file"])
    fds = strace_opens(EV / "strace" / "p2-status-wal.strace", r.get("pid"))
    check("P2-FD-READ", "strace of the status() process (not the holder): SQLite opened DB, DB-wal and DB-shm by "
          "absolute pathname, each returning a descriptor", fds, all(fds["sqlite_open_fds"].values()))

    def swap_ok(sub):
        try:
            return (sub.get("used") is True and sub["swap"]["now_ino"] != sub["swap"]["orig_ino"]
                    and sub.get("ino_at_connect") == sub["swap"]["now_ino"]
                    and sub["restore"]["now_ino"] == sub["swap"]["orig_ino"])
        except (KeyError, TypeError, AttributeError):
            return False

    swap_text = ("during the first sqlite3.connect the DB pathname named the replacement inode; the original inode "
                 "was back at the pathname before verification")
    reset_state(halt=True)
    run("p2-repl-copy", ["cp", "-a", DB, P2_REPL], check=True)
    r = drv("p2-sub-status", "p2-sub-status", trace="p2-sub-status")
    sub = r.get("substitution", {})
    check("P2-SUB-SWAP-READ", swap_text, sub, bool(sub) and swap_ok(sub))
    needle = "safety DB unavailable: no newly observed matching SQLite file descriptor"
    check("P2-SUB-STATUS-REFUSED", f"status(): halted=true, 'fail_closed' in sources, detail contains '{needle}'",
          r, r.get("halted") is True and "fail_closed" in r.get("sources", []) and needle in r.get("detail", ""))
    reset_state(halt=True)
    run("p2-repl-copy", ["cp", "-a", DB, P2_REPL], check=True)
    before = sha256_file(P2_REPL)
    r = drv("p2-sub-trip", "p2-sub-trip", trace="p2-sub-trip")
    sub = r.get("substitution", {})
    check("P2-SUB-SWAP-TRIP", swap_text, sub, bool(sub) and swap_ok(sub))
    database = r.get("database", {})
    check("P2-SUB-TRIP-UNCONFIRMED", "trip(): TripPersistenceError raised, code HALT_PERSIST_DEGRADED, database "
          "{outcome FAILED, stage open, error BindingError}, witness outcome CONFIRMED", r,
          r.get("raised") is True and r.get("code") == "HALT_PERSIST_DEGRADED"
          and (database.get("outcome"), database.get("stage"), database.get("error")) == ("FAILED", "open", "BindingError")
          and r.get("witness", {}).get("outcome") == "CONFIRMED")
    after = sha256_file(P2_REPL) if P2_REPL.exists() else None
    check("P2-SUB-REPL-UNCHANGED", "the substitution receipt shows the replacement was at the DB pathname during "
          "connect (same predicate as P2-SUB-SWAP-TRIP) AND its sha256 is identical before and after the trip attempt",
          f"swapped={bool(sub) and swap_ok(sub)} before={before} after={after}",
          bool(sub) and swap_ok(sub) and before is not None and before == after)
    state = drv("p2-sub-readstate", "readstate")
    check("P2-SUB-ORIG-ARMED", "original DB read by _read_db as jarvis is still [1,'ACTIVE','ARMED']",
          state.get("db", state), state.get("db") == [1, "ACTIVE", "ARMED"])
    reset_state(halt=True)
    r = drv("p2-trip", "p2-trip", trace="p2-trip")
    check("P2-TRIP-CONFIRMED", "trip() as jarvis returns code TRIPPED with witness and database outcome CONFIRMED", r,
          r.get("raised") is False and r.get("code") == "TRIPPED"
          and r.get("witness", {}).get("outcome") == "CONFIRMED" and database_ok(r))
    fds = strace_opens(EV / "strace" / "p2-trip.strace", r.get("pid"))
    check("P2-FD-TRIP", "strace of the trip() process: SQLite opened DB, DB-wal and DB-shm by absolute pathname, "
          "each returning a descriptor", fds, all(fds["sqlite_open_fds"].values()))
    r = drv("p2-status-after-trip", "p2-status")
    check("P2-STATUS-AFTER-TRIP", "fresh status(): sources exactly ['database','witness','halt_file']",
          r, r.get("sources") == ["database", "witness", "halt_file"])
    reset_state(halt=True)


def database_ok(r):
    return r.get("database", {}).get("outcome") == "CONFIRMED"


def helper_env(invocation=None):
    env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
    if invocation:
        env["INVOCATION_ID"] = invocation
    return env


def p3():
    juid, jgid = jarvis_ids()
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    rbc, dc = LIBEXEC / "jarvis-restart-block-check", LIBEXEC / "jarvis-death-check"
    reset_state(halt=True)
    rc, _, _ = run("p3-rb-absent", [rbc], env=helper_env())
    check("P3-RB-ABSENT", "restart-block-check exits 0 with RESTART_BLOCK absent", f"rc={rc}", rc == 0)
    run("p3-flag", ["/usr/bin/python3", "-I", "-B", SELF, "flag", "RESTART_BLOCK"], check=True)
    receipt("p3-block", BLOCK)
    rc, _, _ = run("p3-rb-present", [rbc], env=helper_env())
    check("P3-RB-PRESENT", "exits 1 with RESTART_BLOCK present root:root 0644", f"rc={rc} block={lst(BLOCK)}",
          rc == 1 and lst(BLOCK) == [0, 0, "0o644"])
    os.chmod(BLOCK, 0o600)
    rc, _, err = run("p3-rb-badmode", [rbc], env=helper_env())
    check("P3-RB-BADMODE", "exits 1 and stderr contains 'restart-block check refused: BindingError' with RESTART_BLOCK 0600",
          f"rc={rc} stderr={err.strip()}", rc == 1 and "restart-block check refused: BindingError" in err)
    os.unlink(BLOCK)
    os.chmod(LIBEXEC / "jarvis-safety-maintenance", 0o775)
    rc1, _, _ = run("p3-rb-unprotected", [rbc], env=helper_env())
    os.chmod(LIBEXEC / "jarvis-safety-maintenance", 0o755)
    rc2, _, _ = run("p3-rb-reprotected", [rbc], env=helper_env())
    check("P3-RB-UNPROTECTED", "exits 1 while jarvis-safety-maintenance is 0775; exits 0 after restoring 0755",
          f"rc_0775={rc1} rc_0755={rc2}", rc1 == 1 and rc2 == 0)

    def marker(invocation):
        write_root_file(MARKER, canonical({"invocation_id": invocation, "boot_id": boot, "trip_state": "NONE"}),
                        0o640, juid, jgid)

    def record(invocation):
        write_root_file(RECORD, canonical({"invocation_id": invocation, "boot_id": boot}), 0o600)

    a, b_, c, z = (secrets.token_hex(16) for _ in range(4))
    reset_state(halt=True)
    rc, _, _ = run("p3-dc-released", [dc], env=helper_env(a))
    want = {"invocation_id": a, "boot_id": boot}
    check("P3-DC-RELEASED", "death-check exits 0 on 'RELEASED' record without marker; record becomes "
          "{invocation_id: A, boot_id: current} root:root 0600 in root:root 0700 dir",
          f"rc={rc} record={record_json()} st={lst(RECORD)} dir={lst(RECORD_DIR)}",
          rc == 0 and record_json() == want and lst(RECORD) == [0, 0, "0o600"] and lst(RECORD_DIR) == [0, 0, "0o700"])
    marker(a)
    rc, _, _ = run("p3-dc-marker", [dc], env=helper_env(b_))
    check("P3-DC-MARKER", "valid marker for A, new invocation B: exits 0, marker removed, record == {B, boot}",
          f"rc={rc} marker={lst(MARKER)} record={record_json()}",
          rc == 0 and lst(MARKER) is None and record_json() == {"invocation_id": b_, "boot_id": boot})
    rc, _, err = run("p3-dc-nomarker", [dc], env=helper_env(c))
    check("P3-DC-NOMARKER", "record B, no marker, invocation C: exits 1, stderr event reason "
          "'unknown trip state (FileNotFoundError)', record still B",
          f"rc={rc} record={record_json()}", rc == 1 and '"reason":"unknown trip state (FileNotFoundError)"' in err
          and record_json() == {"invocation_id": b_, "boot_id": boot})
    reset_state(halt=True)
    record(b_)
    marker(z)
    rc, _, err = run("p3-dc-stale", [dc], env=helper_env(c))
    check("P3-DC-STALE", "record B, marker for Z: exits 1, reason 'unknown trip state (BindingError)', marker kept",
          f"rc={rc} marker={lst(MARKER)}", rc == 1 and '"reason":"unknown trip state (BindingError)"' in err
          and lst(MARKER) == [juid, jgid, "0o640"])
    reset_state(halt=True)
    record(b_)
    marker(b_)
    rc, _, err = run("p3-dc-reused", [dc], env=helper_env(b_))
    check("P3-DC-REUSED", "record B, marker B, invocation B again: exits 1, reason 'unknown trip state (BindingError)'",
          f"rc={rc}", rc == 1 and '"reason":"unknown trip state (BindingError)"' in err)

    def start(mode, halt, name):
        reset_state(halt=halt)
        write_root_file(MODE_FILE, mode.encode("ascii") + b"\n", 0o644)
        cursor = journal_cursor()
        return gated_start(name), cursor

    def settle(timeout=120):
        end = time.time() + timeout
        while time.time() < end:
            if quiet(["systemctl", "show", "-p", "ActiveState", "--value", "jarvis.service"]) in ("inactive", "failed"):
                return
            time.sleep(2)

    rc, cursor = start("exit78", True, "p3-sd-halt-start")
    time.sleep(25)
    text = journal_since("p3-sd-halt-journal", cursor)
    runs = text.count("B6PROOF-FIXTURE-RUN")
    check("P3-SD-HALTREFUSE", "HALT present: systemctl start fails, 0 fixture runs in 25 s, journal has 'JARVIS-HALT-REFUSAL'",
          f"rc={rc} fixture_runs={runs}", rc != 0 and runs == 0 and "JARVIS-HALT-REFUSAL" in text)

    rc, cursor = start("exit78", False, "p3-sd-78-start")
    time.sleep(25)
    props = unit_props()
    text = journal_since("p3-sd-78-journal", cursor)
    runs = text.count("B6PROOF-FIXTURE-RUN")
    check("P3-SD-EXIT78", "main exits 78: ExecMainStatus=78, NRestarts=0 after 25 s, ActiveState=failed, exactly 1 fixture "
          "run, no 'Scheduled restart job' in journal", f"rc={rc} props={props} fixture_runs={runs}",
          props.get("ExecMainStatus") == "78" and props.get("NRestarts") == "0" and props.get("ActiveState") == "failed"
          and runs == 1 and "Scheduled restart job" not in text)
    inv = props.get("InvocationID", "").replace("-", "").lower()
    check("P3-MARKER-RECORD", "/var/lib/jarvis-interlock/last-invocation names that run's InvocationID, root:root 0600, "
          "dir root:root 0700", f"record={record_json()} unit={inv} st={lst(RECORD)} dir={lst(RECORD_DIR)}",
          isinstance(record_json(), dict) and record_json().get("invocation_id") == inv and len(inv) == 32
          and lst(RECORD) == [0, 0, "0o600"] and lst(RECORD_DIR) == [0, 0, "0o700"])

    rc, cursor = start("exit1", False, "p3-sd-1-start")
    time.sleep(35)
    props = unit_props()
    journal_since("p3-sd-1-journal", cursor)
    entries = journal_json("p3-sd-1-journal-json", cursor)
    launches = [e for e in entries if "B6PROOF-FIXTURE-RUN" in str(e.get("MESSAGE", ""))]
    first_inv = launches[0].get("_SYSTEMD_INVOCATION_ID") if len(launches) == 1 else None
    main_exit = [e for e in entries if e.get("INVOCATION_ID") == first_inv and "COMMAND" not in e
                 and str(e.get("MESSAGE", "")).startswith("Main process exited")
                 and e.get("EXIT_CODE") == "exited" and e.get("EXIT_STATUS") == "1"]
    scheduled = [e for e in entries if "Scheduled restart job" in str(e.get("MESSAGE", ""))]
    refused = [e for e in entries if e.get("COMMAND") == "ExecStartPre" and e.get("INVOCATION_ID")
               and e.get("INVOCATION_ID") != first_inv and e.get("EXIT_STATUS") not in (None, "0")]
    check("P3-SD-EXIT1", "journal (JSON, since the case cursor): exactly 1 fixture launch, invocation I1; PID 1 records "
          "'Main process exited' with EXIT_CODE=exited EXIT_STATUS=1 for I1; a 'Scheduled restart job' entry; and a later "
          "invocation I2 != I1 whose ExecStartPre control process exited non-zero (restart refused before the main process)",
          f"launches={len(launches)} I1={first_inv} main_exit1={len(main_exit)} scheduled={len(scheduled)} "
          f"refusals={[(e.get('INVOCATION_ID'), e.get('EXIT_STATUS')) for e in refused]} NRestarts={props.get('NRestarts')}",
          len(launches) == 1 and bool(first_inv) and len(main_exit) >= 1 and len(scheduled) >= 1 and len(refused) >= 1)

    for suffix, nosandbox in (("", False), ("-NS", True)):
        dropin = DROPIN_DIR / "30-b6proof-nosandbox.conf"
        if nosandbox:
            write_root_file(dropin, NOSANDBOX_DROPIN, 0o644)
            run("daemon-reload-ns", ["systemctl", "daemon-reload"], check=True)
        rc, cursor = start("clean", False, f"p3-sd-clean{suffix}-start")
        settle()
        first = unit_props()
        mark1, rec1, mst1 = marker_json(), record_json(), lst(MARKER)
        inv1 = first.get("InvocationID", "").replace("-", "").lower()
        check(f"P3-SD-CLEAN{suffix}-1", "worker 'clean' (HALT absent): ExecMainStatus=0, Result=success, marker "
              "jarvis:jarvis 0640 naming this InvocationID, record names this InvocationID",
              f"props={first} marker={mark1} marker_st={mst1} record={rec1}",
              first.get("ExecMainStatus") == "0" and first.get("Result") == "success" and len(inv1) == 32
              and mst1 == [juid, jgid, "0o640"] and isinstance(mark1, dict) and mark1.get("invocation_id") == inv1
              and isinstance(rec1, dict) and rec1.get("invocation_id") == inv1)
        gated_start(f"p3-sd-clean{suffix}-restart")
        settle()
        second = unit_props()
        mark2, rec2 = marker_json(), record_json()
        inv2 = second.get("InvocationID", "").replace("-", "").lower()
        runs = journal_since(f"p3-sd-clean{suffix}-journal", cursor).count("B6PROOF-FIXTURE-RUN")
        check(f"P3-SD-CLEAN{suffix}-2", "second start consumes the marker: ExecMainStatus=0, new InvocationID, record "
              "and new marker name it, 2 fixture runs in total", f"props={second} marker={mark2} record={rec2} runs={runs}",
              second.get("ExecMainStatus") == "0" and len(inv2) == 32 and inv2 != inv1
              and isinstance(rec2, dict) and rec2.get("invocation_id") == inv2
              and isinstance(mark2, dict) and mark2.get("invocation_id") == inv2 and runs == 2)
        if nosandbox:
            gated_stop("p3-sd-clean-NS-stop")
            os.unlink(dropin)
            run("daemon-reload-ns-off", ["systemctl", "daemon-reload"], check=True)
            restored = verify_units()
            log(f"sandbox restoration after NS case: {restored or 'exact EXPECT_UNIT restored'}")
            if restored:
                UNIT_VERIFIED[0] = False
                raise SetupError(f"runbook sandbox not restored after the NS case: {restored}")
    reset_state(halt=True)


def marker_json():
    try:
        return json.loads(MARKER.read_bytes())
    except (OSError, ValueError):
        return None


def p4_case(cid, *, halt=True, halt_mode=None, witness_mode=None, witness_foreign=False, db_mode=None, inject=False):
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    reset_state(halt=halt)
    write_root_file(RECORD, canonical({"invocation_id": secrets.token_hex(16), "boot_id": boot}), 0o600)
    if halt_mode is not None:
        os.chmod(HALT, halt_mode)
    if witness_mode is not None:
        os.chmod(WITNESS, witness_mode)
    if witness_foreign:
        fd = os.open(WITNESS, os.O_WRONLY | os.O_TRUNC)
        os.write(fd, canonical({"protocol_version": 1, "installation_id": "f" * 32, "epoch": 1, "state": "ARMED"}))
        os.close(fd)
    if db_mode is not None:
        os.chmod(DB, db_mode)
    receipt(f"{cid}-before", HALT, DB, WITNESS, RECORD)
    invocation = secrets.token_hex(16)
    offset = alerts_offset()
    trace = EV / "strace" / f"{cid}.strace"
    argv = ["strace", "-f", "-yy", "-tt", "-o", trace, "-e",
            "trace=execve,openat,newfstatat,statx,rename,renameat,renameat2,fsync,unlinkat,setuid,setresuid,setgroups"]
    if inject:
        argv += ["-e", "inject=fsync:error=EIO:when=1"]
    argv += ["env", "-i", "PATH=/usr/bin:/bin", "LANG=C.UTF-8", f"INVOCATION_ID={invocation}",
             LIBEXEC / "jarvis-death-check"]
    rc, _, err = run(cid, argv, timeout=300)
    receipt(f"{cid}-after", HALT, BLOCK, DB, WITNESS, STORE / f"{WITNESS.name}.quarantine.{invocation}")
    events = alerts_since(offset)
    event = events[-1] if events else {}
    unconfirmed = [line.strip() for line in err.splitlines() if " unconfirmed: " in line]
    return {"rc": rc, "event": event, "unconfirmed": unconfirmed, "invocation": invocation,
            "trace": trace.read_text(errors="replace") if trace.exists() else ""}


def first_index(lines, pattern):
    for index, line in enumerate(lines):
        if re.search(pattern, line):
            return index
    return None


def p4():
    juid, _ = jarvis_ids()
    db_name = r'"(?:/srv/jarvis/safety/)?jarvis_safety\.db"'
    witness_name = r'"(?:/srv/jarvis/safety/)?jarvis_safety\.db\.witness"'
    halt_unc = ["HALT unconfirmed: BindingError", "F1 unconfirmed: BindingError"]

    def traced(r):
        # The trace must exist, be non-empty, show the helper exec succeeding and the traced process exiting 1.
        t = r["trace"]
        return (bool(t.strip()) and re.search(r'execve\("/usr/local/libexec/jarvis-death-check", .*\) = 0', t) is not None
                and "+++ exited with 1 +++" in t)

    def summary(r):
        e = r["event"]
        return (f"trace_ok={traced(r)} rc={r['rc']} unconfirmed={r['unconfirmed']} refusal={e.get('refusal')} "
                f"halt={e.get('halt')} restart_block={e.get('restart_block')} reason={e.get('reason')}")

    def opened(r, pattern):
        return any(re.search(pattern, line) for line in r["trace"].splitlines() if "openat(" in line)

    r = p4_case("P4-HALT-PRESENT")
    e = r["event"]
    check("P4-HALT-PRESENT", "strace trace captured (non-empty, helper execve = 0, exited with 1); unknown trip state with HALT root:root 0644: exit 1, reason 'unknown trip state "
          "(FileNotFoundError)', refusal HALT, halt HALT_CONFIRMED, restart_block CONFIRMED, no 'unconfirmed' lines, "
          "witness and DB never opened", summary(r),
          traced(r) and r["rc"] == 1 and e.get("refusal") == "HALT" and e.get("halt") == "HALT_CONFIRMED"
          and e.get("restart_block") == "CONFIRMED" and r["unconfirmed"] == []
          and str(e.get("reason", "")).startswith("unknown trip state (FileNotFoundError)")
          and not opened(r, db_name) and not opened(r, witness_name))
    r = p4_case("P4-HALT-ABSENT", halt=False)
    e = r["event"]
    halt_text = HALT.read_bytes().decode("ascii", "replace") if HALT.exists() else None
    check("P4-HALT-ABSENT", "trace captured; HALT absent: exit 1, refusal HALT, HALT created root:root 0644 containing this "
          "invocation_id, no 'unconfirmed' lines", f"{summary(r)} halt_st={lst(HALT)} halt_has_invocation="
          f"{bool(halt_text) and r['invocation'] in halt_text}",
          traced(r) and r["rc"] == 1 and e.get("refusal") == "HALT" and lst(HALT) == [0, 0, "0o644"]
          and bool(halt_text) and r["invocation"] in halt_text and r["unconfirmed"] == [])
    r = p4_case("P4-F2", halt_mode=0o600)
    e = r["event"]
    witness = WITNESS.read_bytes().decode("ascii", "replace") if WITNESS.exists() else ""
    check("P4-F2", "strace trace captured (non-empty, helper execve = 0, exited with 1); HALT 0600 (unassertable): unconfirmed == [HALT, F1] BindingError, refusal F2, halt HALT_NOT_ASSERTED, "
          "witness now state TRIPPED, DB never opened", f"{summary(r)} witness={witness.strip()}",
          traced(r) and r["rc"] == 1 and r["unconfirmed"] == halt_unc and e.get("refusal") == "F2"
          and e.get("halt") == "HALT_NOT_ASSERTED" and '"state":"TRIPPED"' in witness and not opened(r, db_name))
    r = p4_case("P4-F3", halt_mode=0o600, witness_mode=0o600)
    e = r["event"]
    state = drv("p4-f3-readstate", "readstate")
    setuid = bool(re.search(rf"\bsetuid\({juid}\) = 0", r["trace"]))
    check("P4-F3", "trace captured; HALT 0600 and witness 0600: unconfirmed == [HALT, F1], refusal F3, a child setuid(jarvis) = 0 in the "
          "trace, DB read as jarvis is [1,'ACTIVE','TRIPPED']", f"{summary(r)} setuid_jarvis={setuid} db={state.get('db', state)}",
          traced(r) and r["rc"] == 1 and r["unconfirmed"] == halt_unc and e.get("refusal") == "F3" and setuid
          and state.get("db") == [1, "ACTIVE", "TRIPPED"])
    r = p4_case("P4-F4", halt_mode=0o600, witness_foreign=True, db_mode=0o640)
    e = r["event"]
    quarantined = STORE / f"{WITNESS.name}.quarantine.{r['invocation']}"
    check("P4-F4", "trace captured; HALT 0600, foreign witness, DB 0640: unconfirmed == [HALT, F1], refusal F4, witness pathname absent, "
          "quarantine file present", f"{summary(r)} witness={lst(WITNESS)} quarantine={lst(quarantined)}",
          traced(r) and r["rc"] == 1 and r["unconfirmed"] == halt_unc and e.get("refusal") == "F4"
          and lst(WITNESS) is None and lst(quarantined) is not None)
    lines = r["trace"].splitlines()
    order = [first_index(lines, r'"(?:/etc/jarvis/)?HALT"'), first_index(lines, witness_name),
             first_index(lines, db_name), first_index(lines, r"rename(?:at2?)?\(.*jarvis_safety\.db\.witness\.quarantine\.")]
    check("P4-ORDER", "in the P4-F4 trace (non-empty, helper exec = 0, exit 1) the first access of HALT < first access of the witness (F2) < first access of the "
          "DB (F3) < the witness quarantine rename (F4)", f"first line indices={order}",
          traced(r) and None not in order and order == sorted(order) and len(set(order)) == 4)
    r = p4_case("P4-F4-NOSYNC", halt_mode=0o600, witness_foreign=True, db_mode=0o640, inject=True)
    e = r["event"]
    injected = [line for line in r["trace"].splitlines() if "(INJECTED)" in line]
    on_store = len(injected) == 1 and re.search(r"fsync\(\d+</srv/jarvis/safety>\)\s+= -1 EIO", injected[0])
    check("P4-F4-NOSYNC", "trace captured; same as P4-F4 with the store-directory fsync failing (strace inject EIO, exactly one INJECTED "
          "line, on fd </srv/jarvis/safety>): unconfirmed == [HALT, F1, 'F4 unconfirmed: OSError'], refusal "
          "NO_REFUSAL_CONFIRMED, halt HALT_NOT_ASSERTED, exit 1", f"{summary(r)} injected={injected}",
          traced(r) and bool(on_store) and r["rc"] == 1 and r["unconfirmed"] == halt_unc + ["F4 unconfirmed: OSError"]
          and e.get("refusal") == "NO_REFUSAL_CONFIRMED" and e.get("halt") == "HALT_NOT_ASSERTED")
    reset_state(halt=True)


# ---------------------------------------------------------------- finish

def finalize(info):
    try:
        gated_stop("final-stop")    # issued only if the effective unit was verified; never after a rejection
        if UNIT_VERIFIED[0]:
            wait_quiet()
        if SESSION.exists():
            os.unlink(SESSION)      # drivers refuse once the run has ended
        if HALT_ORIG.exists():
            restore_halt()
    except Exception as exc:
        log(f"finalize restore error: {exc!r}")
    try:
        for target in (P1_STORE / "mnt.w", P1 / "d-bind"):
            if any(r[0] == str(target) for r in read_mounts()):
                run("final-umount", ["umount", target])
    except Exception as exc:
        log(f"finalize umount error: {exc!r}")
    halt_ok = HALT_ORIG.exists() and HALT.exists() and HALT.read_bytes() == HALT_ORIG.read_bytes()
    check("FINAL-HALT", "HALT present, root:root 0644, bytes equal to the pre-run HALT",
          f"st={lst(HALT)} same_bytes={halt_ok}", halt_ok and lst(HALT) == [0, 0, "0o644"])
    enabled = quiet(["systemctl", "is-enabled", "jarvis.service"])
    active = quiet(["systemctl", "is-active", "jarvis.service"])
    check("FINAL-DAEMON", "jarvis.service is-enabled prints exactly 'disabled' and is-active is inactive or failed",
          f"is-enabled={enabled!r} is-active={active!r}", enabled == "disabled" and active in ("inactive", "failed"))
    try:
        rows = read_mounts()
        leftover = [r[0] for r in rows if r[0] in (str(P1_STORE / "mnt.w"), str(P1 / "d-bind"))
                    or r[0].startswith(str(P1) + "/")]
        check("FINAL-MOUNTS", "/proc/self/mountinfo read and parsed (root mount present); neither P1 bind mountpoint "
              "(/srv/b6p1/store/mnt.w, /srv/b6p1/d-bind) nor any mount under /srv/b6p1 remains",
              f"mounts={len(rows)} leftover={leftover}", not leftover)
    except Exception as exc:
        check("FINAL-MOUNTS", "mount table read and no P1 mount remains", f"mount table unreadable: {exc!r}", False)
    for cid in ALL_IDS:
        if cid not in RESULTS:
            check(cid, "check executed", "NOT EXECUTED (setup error or phase crash; see run.log)", False)
    run("journal-boot", ["journalctl", "-b", "-u", "jarvis.service", "-u", "jarvis-halt-alert@*", "-o", "short-precise",
                         "--no-pager"])
    if ALERTS.exists():
        shutil.copy2(ALERTS, EV / "alerts.jsonl")
    counts = {"PASS": 0, "FAIL": 0}
    with open(EV / "results.tsv", "w", encoding="utf-8") as handle:
        handle.write("check_id\tverdict\texpected\tobserved\n")
        for cid in ALL_IDS:
            verdict, expected, observed = RESULTS[cid]
            counts[verdict] += 1
            clean = observed.replace("\t", " ").replace("\n", " ")[:3000]
            handle.write(f"{cid}\t{verdict}\t{expected}\t{clean}\n")
        for cid, reason in NOT_TESTED.items():
            handle.write(f"{cid}\tNOT_TESTED\t-\t{reason}\n")
    summary = {**info, **counts, "NOT_TESTED": len(NOT_TESTED), "checks": len(ALL_IDS),
               "failed": [c for c in ALL_IDS if RESULTS[c][0] == "FAIL"]}
    (EV / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    # No log() past this point: SHA256SUMS must cover the final bytes.
    files = sorted(p for p in EV.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    with open(EV / "SHA256SUMS", "w", encoding="ascii") as handle:
        for path in files:
            handle.write(f"{sha256_file(path)}  {path.relative_to(EV).as_posix()}\n")
    fd = os.open(TAR, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as raw, tarfile.open(fileobj=raw, mode="w:gz") as archive:
        archive.add(EV, arcname="evidence")
    print(f"RESULT PASS={counts['PASS']} FAIL={counts['FAIL']} NOT_TESTED={len(NOT_TESTED)}", flush=True)
    print(f"RUN_ID {info['run_id']} CLONE {info['clone_uuid']}", flush=True)
    print(f"EVIDENCE_SHA256 {sha256_file(TAR)}", flush=True)
    return counts["FAIL"]


EGRESS_RULES = b"""table inet b6proof {
  chain out {
    type filter hook output priority 0; policy drop;
    oif "lo" accept
    ct state established,related accept
  }
}
"""


def main_root():
    """Takes no caller identity: the protected launcher record is authenticated against DMI and the pins."""
    launch = load_launch()                      # exit 97 on any mismatch, before any write
    if WORK.exists() or TAR.exists() or RUN.exists():
        print("REFUSED: earlier run state exists; use a fresh clone")
        return 95
    try:
        problems = mount_problems()             # resolve real write targets: links, nested mounts, backing
    except Exception as exc:
        problems = [f"mount table unreadable: {exc!r}"]
    if problems:
        print("REFUSED (no write made): " + "; ".join(problems))
        return 94
    if shutil.which("nft") is None:
        print("REFUSED (no write made): nft unavailable; external egress cannot be blocked")
        return 93
    # First guest write after verification: drop all new outbound traffic (the SSH session stays established).
    egress = subprocess.run(["nft", "-f", "-"], input=EGRESS_RULES, capture_output=True)
    listing = subprocess.run(["nft", "list", "table", "inet", "b6proof"], capture_output=True, text=True)
    if egress.returncode != 0 or "policy drop" not in listing.stdout:
        print(f"REFUSED: egress block not confirmed: {egress.stderr!r}")
        return 93
    clone = launch["clone_uuid"]
    for path in (WORK, EV, EV / "cmd", EV / "strace", PRISTINE):
        path.mkdir(mode=0o700)
    info = {"run_id": launch["run_id"], "clone_uuid": clone, "commit": PINNED_COMMIT,
            "bundle_sha256": PINNED_BUNDLE_SHA, "kit_sha256": launch["guest_sha256"],
            "started": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    write_root_file(EV / "run-info.json", (json.dumps(info, indent=1) + "\n").encode("ascii"), 0o600)
    (EV / "egress-nft.txt").write_text(listing.stdout, encoding="utf-8")
    log(f"B6 proof run {launch['run_id']} on clone {clone}, commit {PINNED_COMMIT}")
    try:
        run("install-kit", ["install", "-d", "-o", "root", "-g", "root", "-m", "0755", KIT], check=True)
        run("install-kit-file", ["install", "-o", "root", "-g", "root", "-m", "0644", __file__, SELF], check=True)
        jgid = jarvis_ids()[1]
        RUN.mkdir(mode=0o750)
        os.chown(RUN, 0, jgid)
        os.chmod(RUN, 0o750)
        for fifo, mode in ((REQ, 0o620), (ACK, 0o640)):
            os.mkfifo(fifo)
            os.chown(fifo, 0, jgid)
            os.chmod(fifo, mode)
        NONCE[0] = secrets.token_hex(16)
        write_root_file(SESSION, canonical({"run_id": launch["run_id"], "clone_uuid": clone, "nonce": NONCE[0]}),
                        0o640, 0, jgid)
        threading.Thread(target=coordinator, daemon=True).start()
        setup(PINNED_COMMIT)
    except Exception as exc:
        log(f"SETUP ERROR (no proofs run): {exc!r}\n{traceback.format_exc()}")
        finalize(info)
        return 2
    for name, phase in (("P1", p1), ("P2", p2), ("P3", p3), ("P4", p4)):
        log(f"==== {name}")
        try:
            phase()
        except Exception as exc:
            log(f"PHASE {name} CRASHED: {exc!r}\n{traceback.format_exc()}")
            try:
                reset_state(halt=True)
            except Exception as reset_exc:
                log(f"reset after crash failed: {reset_exc!r}")
    return 1 if finalize(info) else 0


def main():
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "drv" and args[1] in DRIVERS:
        if os.geteuid() == 0:
            require_clone()
        require_session(args[2])
        try:
            result = DRIVERS[args[1]]()
        except BaseException as exc:
            result = {"driver_error": f"{type(exc).__name__}: {exc}", "trace": traceback.format_exc()[-1500:]}
        print(json.dumps(result, default=str))
        return 0
    if args == ["root"]:
        return main_root()
    if args == ["enroll"]:
        require_clone()
        return mode_enroll()
    if args == ["flag", "RESTART_BLOCK"]:
        require_clone()
        return mode_flag("RESTART_BLOCK")
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
