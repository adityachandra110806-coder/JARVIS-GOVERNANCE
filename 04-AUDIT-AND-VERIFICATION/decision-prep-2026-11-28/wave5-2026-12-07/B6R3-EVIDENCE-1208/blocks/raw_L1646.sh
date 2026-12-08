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
