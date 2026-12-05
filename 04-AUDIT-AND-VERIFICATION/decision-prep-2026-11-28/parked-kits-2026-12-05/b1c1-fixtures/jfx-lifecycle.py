"""Installation, read-only holds, and teardown boundaries for the fixture clone."""
import hashlib
import importlib
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import sys
import uuid

HERE = Path(__file__).resolve().parent


def _trusted_code_directory(directory):
    """Root may only run kit code from the installed tree or a bootstrap-verified root stage."""
    staged = directory.parent == Path("/run") and re.fullmatch(r"jfx-root-stage-[A-Za-z0-9_]+", directory.name)
    if directory != Path("/srv/jfx") and not staged:
        raise RuntimeError(f"kit code must run from /srv/jfx or a bootstrap root stage, not {directory}")
    for item in (directory, *directory.iterdir()):
        info = item.lstat()
        if info.st_uid != 0 or info.st_gid != 0 or info.st_mode & 0o022 or stat.S_ISLNK(info.st_mode):
            raise RuntimeError(f"kit code path is not root-owned and non-writable: {item}")
    return bool(staged)


STAGED = _trusted_code_directory(HERE)
sys.path.insert(0, str(HERE))
J = importlib.import_module("jfx-common")
SOURCE = "fd58d61b-91ee-467e-a515-ed868298330d"
PIN = "aec1c878fde45c68620283d60f312f44b1f5aeeb"
SEAL = J.ETC / "jfx-owned.json"
WORK = Path("/srv/jfx")
DATA = Path("/var/lib/jfx")
SYSTEM = Path("/etc/systemd/system")
ENABLE = SYSTEM / "multi-user.target.wants/jfx-boot-guard.service"
ROOTS = (J.ETC, WORK, DATA, J.RUN, J.EVIDENCE)
REAL = {"jarvis.service": "disabled", "jarvis-reconciliation-sweep.service": "static",
        "jarvis-reconciliation-sweep.timer": "disabled"}
RECOVERY = "JARVIS_AUTORECOVER_SERVICES"
PRODUCTION = J.ETC / "jfx-production.sha256"
SCRIPTS = ("jfx-common.py", "jfx-verifier", "jfx-maintenance.py", "jfx-witness.py", "jfx-lifecycle.py")
INSTALL = {**{name: WORK / name for name in SCRIPTS},
           **{unit: SYSTEM / unit for unit in J.UNITS},
           "jfx-stage.conf": J.ETC / "jfx-policy", "jfx-apparmor": J.ETC / "jfx-apparmor"}
# No shell wrappers: every root phase enters through jfx-bootstrap.py (sent from the host).
FILES = set(INSTALL) | {"README.md", "jfx-host.ps1", "jfx-bootstrap.py", "jfx-archive.py", "jfx-host-test.ps1"}
BOOT_UNIT = "jfx-boot-guard.service"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def absent(path):
    return not os.path.lexists(path)


def host_identity(clone, baseline):
    J.need(str(uuid.UUID(clone)) == clone and str(uuid.UUID(baseline)) == baseline
           and clone != SOURCE and baseline != SOURCE and clone != baseline, "invalid clone/source/snapshot UUIDs")
    J.need(Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower() == clone,
           "clone DMI identity mismatch")


def mount_paths():
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        fields = line.split()
        yield tuple(Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), fields[i]))
                    for i in (3, 4))


def safe_path(path):
    J.need(not any(p.is_symlink() for p in (path, *path.parents)), f"symlink path: {path}")
    for source, target in mount_paths():
        J.need(not target.is_relative_to(path) and not source.is_relative_to(path),
               f"mountpoint or mount alias crosses {path}: {source} -> {target}")
        J.need(target == Path("/") or not path.is_relative_to(target)
               or (target == Path("/run") and source == Path("/")),
               f"unexpected ancestor mount for {path}: {target}")


def trusted_parents(path):
    for parent in path.parents:
        info = parent.lstat()
        J.need(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and info.st_gid == 0 and
               (not info.st_mode & 0o022 or parent == Path("/var/tmp") and info.st_mode & stat.S_ISVTX),
               f"untrusted parent directory: {parent}")


def file_kind(path, owner=0, mode=None, directory=False, group=0):
    info = path.lstat()
    J.need(info.st_uid == owner and info.st_gid == group and (mode is None or stat.S_IMODE(info.st_mode) == mode)
           and (stat.S_ISDIR(info.st_mode) if directory else
                stat.S_ISREG(info.st_mode) and info.st_nlink == 1), f"unsafe ownership/type/mode: {path}")
    J.need(not {"system.posix_acl_access", "system.posix_acl_default"}.intersection(os.listxattr(path)),
           f"fixture path has an extra ACL: {path}")
    return info


def holds(*, capture=False):
    mount_types = {line.split(" - ", 1)[1].split()[0] for line in Path("/proc/self/mountinfo").read_text().splitlines()}
    J.need(not mount_types.intersection({"vboxsf", "9p", "cifs", "smb3", "nfs", "nfs4", "virtiofs", "fuse.sshfs"}),
           "shared guest filesystem is mounted")
    halt = Path("/etc/jarvis/HALT")
    environment = Path("/etc/jarvis/jarvis.env")
    for path in (halt, environment):
        safe_path(path)
        J.need(not file_kind(path).st_mode & 0o022, f"real hold file is writable by non-root: {path}")
    evidence = {"HALT": {"path": str(halt), "mode": oct(stat.S_IMODE(halt.stat().st_mode))}}
    manager = J.must(J.sysctl("show-environment"))
    J.need(not any(line.startswith(RECOVERY + "=") and line != RECOVERY + "="
                   for line in manager.splitlines()), "manager recovery override")
    rows = environment.read_text().splitlines()
    J.need(not any(line.rstrip().endswith("\\") for line in rows), "continued real environment directives require review")
    assignments = [line for line in rows if re.match(rf"^\s*{RECOVERY}\s*=", line)]
    J.need(len(assignments) == 1 and re.fullmatch(rf"\s*{RECOVERY}\s*=\s*(?:''|\"\")?\s*", assignments[0]),
           "real service-recovery allowlist is missing or nonempty")
    halt_rows = [row for row in rows if re.match(r"^\s*JARVIS_HALT_FILE\s*=", row)]
    J.need(len(halt_rows) == 1 and halt_rows[0].strip() == "JARVIS_HALT_FILE=/etc/jarvis/HALT",
           "the real runtime HALT path differs from the asserted marker")
    evidence["recovery"] = {"allowlist": "empty", "environment_sha256": sha(environment)}
    reviewed = {"environment_sha256": sha(environment), "units": {}}
    for unit, enabled in REAL.items():
        names = ["LoadState", "ActiveState", "SubState", "UnitFileState", "NeedDaemonReload"]
        if unit.endswith(".service"):
            names += ["Environment", "EnvironmentFiles", "PassEnvironment", "UnsetEnvironment",
                      "ExecCondition", "ExecStart", "ExecStartPre", "ExecStartPost", "ExecReload",
                      "ExecStop", "ExecStopPost",
                      "ControlGroup", "MainPID", "User", "WorkingDirectory", "OnFailure",
                      "ExecMainStartTimestampMonotonic", "ActiveEnterTimestampMonotonic"]
        facts = J.properties(unit, *names)
        J.need(all(facts[key] == value for key, value in dict(
            LoadState="loaded", ActiveState="inactive", SubState="dead", UnitFileState=enabled,
            NeedDaemonReload="no").items()), f"real hold failed: {unit} {facts}")
        effective = J.must(J.sysctl("cat", unit))
        if unit.endswith(".service"):
            module = "main" if unit == "jarvis.service" else "core.reconciliation_sweep"
            J.need(facts["User"] == "jarvis" and facts["WorkingDirectory"] == "/srv/jarvis/app"
                   and not facts["OnFailure"] and "JARVIS-HALT-REFUSAL" in facts["ExecStartPre"] and
                   "/etc/jarvis/HALT" in facts["ExecStartPre"] and
                   facts["ExecStart"].startswith(f"{{ path=/srv/jarvis/venv/bin/python ; argv[]=/srv/jarvis/venv/bin/python -m {module} ;") and
                   "\n" not in facts["ExecStart"] and "\n" not in facts["ExecStartPre"] and
                   facts["EnvironmentFiles"] == "/etc/jarvis/jarvis.env (ignore_errors=no)"
                   and facts["MainPID"] == "0" and not facts["ControlGroup"]
                   and facts["ExecMainStartTimestampMonotonic"] == "0"
                   and facts["ActiveEnterTimestampMonotonic"] == "0"
                   and RECOVERY not in facts["Environment"]
                   and RECOVERY not in facts["PassEnvironment"]
                   and RECOVERY not in facts["ExecStart"]
                   and RECOVERY not in facts["UnsetEnvironment"]
                   and "JARVIS_HALT_FILE" not in facts["UnsetEnvironment"]
                   and "JARVIS_HALT_FILE" not in facts["Environment"]
                   and "JARVIS_HALT_FILE" not in facts["PassEnvironment"]
                   and RECOVERY not in effective, f"unreviewed effective recovery environment: {unit}")
            for line in effective.splitlines():
                J.need(not re.match(r"^\s*ExecStart\s*=.*(?:/bin/(?:sh|bash)|\benv\b)", line),
                       f"unreviewed service environment wrapper: {unit}")
        reviewed["units"][unit] = {"cat": effective, "policy": {
            key: re.sub(r" ; start_time=.*? \}", " }", facts[key]) for key in names[5:]
            if key not in ("MainPID", "ControlGroup") and "Timestamp" not in key}}
        evidence[unit] = {key: facts[key] for key in names[:5]}
    queued = J.must(J.sysctl("list-jobs", "--no-legend", "--no-pager", "--full"))
    J.need(not any(word.startswith("jarvis") for word in queued.split()), "real JARVIS job queued")
    evidence["real_jobs"] = []
    evidence["production_sha256"] = J.digest(reviewed)
    if capture:
        evidence["review"] = reviewed
    else:
        expected = os.environ.get("JFX_PRODUCTION")
        if not absent(PRODUCTION):
            trusted_parents(PRODUCTION)
            file_kind(PRODUCTION, mode=0o600)
            installed = PRODUCTION.read_text().strip()
            J.need(expected is None or installed == expected, "approved production baseline changed")
            expected = installed
        J.need(expected == evidence["production_sha256"], "production policy differs from reviewed baseline")
    return evidence


def reload_checked():
    before = holds()
    J.must(J.sysctl("daemon-reload"))
    after = holds()
    J.need(before == after, "production hold or policy changed on daemon-reload")
    return {"before": before, "after": after}


def isolation():
    nic, address, mac = (os.environ[key] for key in ("JFX_NIC", "JFX_ADDRESS", "JFX_MAC"))
    J.need(re.fullmatch(r"[a-zA-Z0-9_-]+", nic) and nic != "lo", "invalid isolated NIC")
    links = json.loads(J.must(J.command("ip", "-json", "address", "show")))
    J.need({row["ifname"] for row in links} == {"lo", nic}, "unexpected guest interfaces")
    link = next(row for row in links if row["ifname"] == nic)
    addresses = [ipaddress.ip_interface(f"{a['local']}/{a['prefixlen']}") for a in link["addr_info"]]
    v4 = [a for a in addresses if a.version == 4]
    J.need(len(v4) == 1 and str(v4[0].ip) == address and
           all(a.version == 4 or a.ip.is_link_local for a in addresses) and
           link["address"].replace(":", "").lower() == mac and "master" not in link,
           "guest address, link-local IPv6, MAC or bridge gate failed")
    result = {"links": links, "rules": {}, "routes": {}, "forwarding": {}}
    for family in ("4", "6"):
        for scope in ("all", "default", "lo", nic):
            path = Path(f"/proc/sys/net/ipv{family}/conf/{scope}/forwarding")
            result["forwarding"][str(path)] = path.read_text().strip()
        rules = json.loads(J.must(J.command("ip", "-json", "-" + family, "rule", "show")))
        allowed = {0: "local", 32766: "main", 32767: "default"}
        J.need({row["priority"]: row["table"] for row in rules} ==
               {k: allowed[k] for k in ([0, 32766, 32767] if family == "4" else [0, 32766])}
               and len(rules) == (3 if family == "4" else 2)
               and all(row.get("src") == "all" and not set(row).difference(
                   {"priority", "table", "src", "protocol"}) for row in rules),
               f"unreviewed IPv{family} policy rules: {rules}")
        routes = json.loads(J.must(J.command("ip", "-json", "-" + family, "route", "show", "table", "all")))
        networks = [a.network for a in addresses] + [ipaddress.ip_network(x) for x in
                    ("127.0.0.0/8", "::1/128", "fe80::/64", "ff00::/8")]
        for row in routes:
            destination = row.get("dst", "default")
            J.need(destination != "default" and row.get("dev") in {"lo", nic} and
                   not set(row).intersection({"gateway", "via", "multipath", "nhid", "encap"}) and
                   any(ipaddress.ip_network(destination, strict=False).subnet_of(n)
                       for n in networks if n.version == int(family)), f"unreviewed IPv{family} route: {row}")
        result["rules"][family], result["routes"][family] = rules, routes
    result["forwarding"]["ipv4.ip_forward"] = Path("/proc/sys/net/ipv4/ip_forward").read_text().strip()
    J.need(set(result["forwarding"].values()) == {"0"}, "guest forwarding enabled")
    return result


def prerequisites():
    J.need(os.geteuid() == 0 and Path("/proc/1/comm").read_text().strip() == "systemd"
           and Path("/sys/fs/cgroup/cgroup.controllers").is_file(), "requires root, PID 1 systemd and cgroup v2")
    os_info = dict(line.split("=", 1) for line in Path("/etc/os-release").read_text().splitlines() if "=" in line)
    J.need(os_info["ID"] == "ubuntu" and os_info["VERSION_ID"].strip('"') == "24.04"
           and J.must(J.sysctl("--version")).startswith("systemd 255 ")
           and sys.version_info[:2] == (3, 12) and sqlite3.sqlite_version_info >= (3, 37, 0)
           and shutil.which("sqlite3"), "Ubuntu 24.04, systemd 255 and Python 3.12 with sqlite3 required")


def sources(directory, wanted):
    manifest = directory / "jfx-manifest.sha256"
    J.need(sha(manifest) == wanted, "reviewed manifest digest mismatch")
    files = {}
    for line in manifest.read_text("ascii").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([\w.-]+)", line, re.ASCII)
        J.need(match and match[2] not in files, f"invalid manifest entry: {line}")
        files[match[2]] = match[1]
    J.need(files.keys() == FILES and {p.name for p in directory.iterdir()} == FILES | {manifest.name},
           "staging must contain exactly the reviewed files")
    payloads = {}
    for name, expected in files.items():
        path = directory / name
        J.need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1, f"unsafe staged file: {name}")
        payload = path.read_bytes()
        J.need(hashlib.sha256(payload).hexdigest() == expected, f"staged hash mismatch: {name}")
        payloads[name] = payload
    return files, payloads


def accounts(expected=None):
    import grp
    import pwd
    users = {entry.pw_name: entry for entry in pwd.getpwall()}
    groups = {entry.gr_name: entry for entry in grp.getgrall()}
    identities = {}
    for name in (*J.UID_NAMES, "jfx-clients"):
        group = groups.get(name)
        user = users.get(name)
        if expected is None:
            J.need(not group and not user, f"account/group collision: {name}")
            continue
        J.need(group and group.gr_gid == expected[name]["gid"] and group.gr_gid != 0
               and sum(g.gr_gid == group.gr_gid for g in groups.values()) == 1, f"group drift: {name}")
        if name == "jfx-clients":
            J.need(not user and sorted(group.gr_mem) == ["jfx-jarvis", "jfx-sweep"]
                   and all(u.pw_gid != group.gr_gid for u in users.values()), "socket group drift")
            continue
        J.need(user and 100 <= user.pw_uid < 1000 and user.pw_uid == expected[name]["uid"]
               and user.pw_gid == group.gr_gid and user.pw_dir == "/nonexistent"
               and user.pw_shell == "/usr/sbin/nologin" and not group.gr_mem
               and sum(u.pw_uid == user.pw_uid for u in users.values()) == 1
               and sum(u.pw_gid == group.gr_gid for u in users.values()) == 1
               and all(name not in g.gr_mem for g in groups.values() if g.gr_name != "jfx-clients"),
               f"fixture user drift: {name}")
        shadow = [row.split(":")[1] for row in Path("/etc/shadow").read_text().splitlines()
                  if row.startswith(name + ":")]
        J.need(len(shadow) == 1 and shadow[0].startswith(("!", "*")), f"fixture login is unlocked: {name}")
        identities[name] = user.pw_uid
    return identities


UPDATE = Path("/run/systemd/system/jfx-c-endpoint.service.d/50-jfx-update.conf")
UPDATE_BYTES = b"[Service]\nTimeoutStopSec=17s\n"


def check_units(installed, *, updating=False, draining=False):
    all_paths = J.must(J.command("systemd-analyze", "unit-paths")).splitlines()
    for directory in map(Path, all_paths):
        for path in directory.glob("jfx-*"):
            if installed and draining and directory == Path("/run/systemd/transient") and path.name in J.TRANSIENT:
                trusted_parents(path)
                J.need(not file_kind(path).st_mode & 0o022, f"unsafe transient fragment: {path}")
                continue
            if installed and updating and path == UPDATE.parent:
                trusted_parents(UPDATE)
                file_kind(UPDATE, mode=0o644)
                J.need(set(path.iterdir()) == {UPDATE} and UPDATE.read_bytes() == UPDATE_BYTES,
                       "unexpected endpoint update")
                continue
            J.need(installed and path.parent == SYSTEM and path.name in J.UNITS,
                   f"unknown fixture fragment/drop-in/alias: {path}")
        for path in (*directory.glob("*.wants/jfx-*"), *directory.glob("*.requires/jfx-*")):
            J.need(installed and path == ENABLE and path.is_symlink()
                   and path.resolve(strict=True) == SYSTEM / BOOT_UNIT, f"unknown enablement: {path}")
    if installed:
        if not absent(ENABLE):
            trusted_parents(ENABLE)
        for unit in J.UNITS:
            actual = J.properties(unit, "LoadState", "FragmentPath", "DropInPaths", "NeedDaemonReload", "Names")
            J.need(actual == dict(LoadState="loaded", FragmentPath=str(SYSTEM / unit),
                                  DropInPaths=str(UPDATE) if updating and unit == "jfx-c-endpoint.service" else "",
                                  NeedDaemonReload="no", Names=unit),
                   f"unexpected effective fixture policy: {unit} {actual}")


def inspect_tree(path, identities):
    safe_path(path)
    for child in path.iterdir():
        info = child.lstat()
        J.need(child.name.startswith("jfx-") or child in (J.ETC / "HALT", WORK / "jfx-verifier"),
               f"unowned name: {child}")
        allowed = {0}
        if child.is_relative_to(DATA / "jfx-diagnostic"):
            allowed.add(identities["jfx-jarvis"])
        J.need(info.st_uid in allowed and not info.st_mode & 0o002
               and (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode) and info.st_nlink == 1),
               f"unsafe fixture entry: {child}")
        if stat.S_ISDIR(info.st_mode):
            inspect_tree(child, identities)


def verify(clone, baseline, wanted, checkout, *, inspect=True, units=True):
    host_identity(clone, baseline)
    J.need(checkout == PIN, "wrong verified checkout")
    for path in ROOTS:
        safe_path(path)
        trusted_parents(path)
        if path != J.RUN or path.exists():
            file_kind(path, mode=0o755 if path in (J.ETC, WORK, DATA, J.RUN) else 0o700, directory=True)
    file_kind(SEAL, mode=0o600)
    state = J.load(SEAL)
    J.need(state["target"] == [clone, baseline, wanted, checkout], "installed identity mismatch")
    identities = accounts(state["accounts"])
    if units:
        check_units(True)
    J.need(set(state["files"]) == FILES, "installed manifest inventory mismatch")
    for name, path in INSTALL.items():
        safe_path(path)
        trusted_parents(path)
        file_kind(path, mode=0o644 if name not in SCRIPTS else 0o755)
        J.need(sha(path) == state["files"][name], f"installed manifest drift: {path}")
    file_kind(J.ROOT, mode=0o700, directory=True)
    file_kind(DATA / "jfx-heartbeat", mode=0o700, directory=True)
    file_kind(DATA / "jfx-diagnostic", owner=identities["jfx-jarvis"], mode=0o770, directory=True,
              group=state["accounts"]["jfx-jarvis"]["gid"])
    file_kind(J.ETC / "jfx-mac-canary", mode=0o644)
    J.need((J.ETC / "jfx-mac-canary").read_bytes() == b"jfx-inert\n", "MAC canary drift")
    if inspect:
        for path in ROOTS:
            if path.exists():
                inspect_tree(path, identities)
    return state


def create_file(path, payload, mode):
    with path.open("xb") as stream:
        stream.write(payload)
    path.chmod(mode)


def setup(directory, target):
    clone, baseline, wanted, checkout = target
    J.need(STAGED and directory == HERE, "setup must run from the bootstrap-verified root stage")
    files, payloads = sources(directory, wanted)
    facts = holds()
    if not absent(SEAL):
        # Retry after a failure that followed the seal: same approved bytes, idle and halted fixture,
        # then fall through to the checked enable/start below.
        state = verify(*target)
        J.need(state["files"] == files, "setup retry must use the exact sealed manifest")
        J.empty((*J.UNITS[1:], *J.TRANSIENT), *J.UID_NAMES)
        J.need((J.ETC / "HALT").is_file() and (J.ETC / "jfx-disarmed").is_file(),
               "setup retry requires an already safe idle fixture")
    else:
        # Clean-clone order: only existing system ancestors are lstat()ed here. The fixture roots
        # must be absent; they are created exclusively below and verified before being populated.
        for path in (*ROOTS, ENABLE):
            safe_path(path.parent if path == ENABLE else path)
            trusted_parents(path)
            J.need(absent(path), f"fresh fixture path collision: {path}")
        for path in INSTALL.values():
            J.need(path.parent in ROOTS or path.parent == SYSTEM, f"unexpected install parent: {path}")
            if path.parent == SYSTEM:
                trusted_parents(path)
                J.need(absent(path), f"fresh install destination collision: {path}")
        accounts()
        check_units(False)
        J.need(not J.jobs() and not any(r.startswith("jfx-fd-peer ") for r in loaded_profiles()),
               "fixture job or MAC profile collision")
        census()
        import grp
        import pwd
        for name in J.UID_NAMES:
            J.must(J.command("useradd", "--system", "--user-group", "--no-create-home", "--home-dir",
                             "/nonexistent", "--shell", "/usr/sbin/nologin", name))
        J.must(J.command("groupadd", "--system", "jfx-clients"))
        for name in ("jfx-jarvis", "jfx-sweep"):
            J.must(J.command("usermod", "-aG", "jfx-clients", name))
        identities = {name: {"uid": pwd.getpwnam(name).pw_uid, "gid": grp.getgrnam(name).gr_gid}
                      for name in J.UID_NAMES}
        identities["jfx-clients"] = {"gid": grp.getgrnam("jfx-clients").gr_gid}
        accounts(identities)
        for path in ROOTS:
            path.mkdir(mode=0o700 if path == J.EVIDENCE else 0o755)  # exclusive: FileExistsError on a race
            path.chmod(0o700 if path == J.EVIDENCE else 0o755)
        # Now that the roots exist, verify them and every destination before writing any payload.
        for path in (*ROOTS, *INSTALL.values()):
            safe_path(path)
            trusted_parents(path)
            if path in ROOTS:
                file_kind(path, mode=0o700 if path == J.EVIDENCE else 0o755, directory=True)
            else:
                J.need(absent(path), f"fresh install destination collision: {path}")
        create_file(PRODUCTION, (facts["production_sha256"] + "\n").encode(), 0o600)
        J.ROOT.mkdir(mode=0o700)
        (DATA / "jfx-heartbeat").mkdir(mode=0o700)
        diagnostic = DATA / "jfx-diagnostic"
        diagnostic.mkdir(mode=0o700)
        os.chown(diagnostic, identities["jfx-jarvis"]["uid"], identities["jfx-jarvis"]["gid"])
        diagnostic.chmod(0o770)
        for name, path in INSTALL.items():
            create_file(path, payloads[name], 0o755 if name in SCRIPTS else 0o644)
        create_file(J.ETC / "jfx-mac-canary", b"jfx-inert\n", 0o644)
        for name in ("HALT", "jfx-disarmed", "jfx-killswitch"):
            J.marker(name)
        J.must(J.command("systemd-analyze", "verify", *[str(SYSTEM / unit) for unit in J.UNITS]))
        reload_checked()
        J.save(SEAL, {"target": target, "accounts": identities, "files": files})
        verify(*target)
    holds()
    J.must(J.sysctl("enable", "--no-reload", BOOT_UNIT))
    reload_checked()
    J.must(J.sysctl("start", BOOT_UNIT))
    J.need(J.properties(BOOT_UNIT, "ActiveState", "UnitFileState", "Result") ==
           {"ActiveState": "active", "UnitFileState": "enabled", "Result": "success"},
           "fixture boot guard did not enable and start")
    ev = J.Evidence("setup")
    ev.raw("pre-install-holds", facts)
    ev.check("JFX-INSTALL", ev.context)
    return ev.finish()


def census():
    markers = tuple(str(p).encode() for p in ROOTS)
    found = []
    for proc in Path("/proc").glob("[0-9]*"):
        if proc.name == str(os.getpid()):
            continue
        try:
            args = (proc / "cmdline").read_bytes().split(b"\0")
            if not args:
                continue
            refs = [os.fsencode(os.readlink(proc / "cwd"))] if (proc / "cwd").exists() else []
            for fd in (proc / "fd").iterdir():
                try:
                    refs.append(os.fsencode(os.readlink(fd)))
                except FileNotFoundError:
                    continue
            if any(value == marker or value.startswith(marker + b"/")
                   for value in (*args, *refs) for marker in markers):
                found.append(proc.name)
        except (FileNotFoundError, ProcessLookupError):
            continue
    J.need(not found, f"fixture processes/descriptors still present: {found}")
    return found


def teardown(target, archive_hash):
    J.need(re.fullmatch(r"[0-9a-f]{64}", archive_hash), "verified host export hash required")
    if absent(SEAL):
        J.need(all(absent(path) for path in ROOTS) and absent(ENABLE), "partial installation; stop and dispose clone")
        accounts()
        check_units(False)
        print(f"PASS JFX-TEARDOWN export_sha256={archive_hash}")
        return 0
    verify(*target, inspect=False, units=False)
    for name in ("HALT", "jfx-disarmed", "jfx-inhibit"):
        J.marker(name)
    check_units(True, draining=True)
    drain_units((*J.UNITS, *J.TRANSIENT))
    check_units(True)
    census()
    verify(*target)
    J.need(not any(r.startswith("jfx-fd-peer ") for r in loaded_profiles()
                   if r != "jfx-fd-peer (enforce)"), "unexpected fixture MAC mode")
    if "jfx-fd-peer (enforce)" in loaded_profiles():
        J.must(J.command("apparmor_parser", "-K", "-R", str(J.ETC / "jfx-apparmor")))
        J.need(not any(r.startswith("jfx-fd-peer ") for r in loaded_profiles()), "fixture profile still loaded")
    J.must(J.sysctl("disable", "--no-reload", BOOT_UNIT))
    for unit in J.UNITS:
        (SYSTEM / unit).unlink()
    reload_checked()
    check_units(False)
    for name in J.UID_NAMES:
        J.must(J.command("userdel", name))
        import grp
        if any(group.gr_name == name for group in grp.getgrall()):
            J.must(J.command("groupdel", name))
    J.must(J.command("groupdel", "jfx-clients"))
    accounts()
    for path in (WORK, DATA, J.RUN, J.EVIDENCE, J.ETC):
        safe_path(path)
        if path.exists():
            shutil.rmtree(path)
    print(f"PASS JFX-TEARDOWN export_sha256={archive_hash}")
    return 0


def drain_units(units):
    former = {unit: J.control_group(unit) for unit in units}
    outcomes = []
    for group in (tuple(unit for unit in units if unit.endswith(".timer")),
                  tuple(unit for unit in units if not unit.endswith(".timer"))):
        if not group:
            continue
        for job in J.jobs():
            if job[1] in group:
                J.must(J.sysctl("cancel", job[0]))
        found = [unit for unit in group if J.properties(unit, "LoadState")["LoadState"] != "not-found"]
        if found:
            outcomes.append(J.must(J.sysctl("stop", *found)))
    return {"stops": outcomes, "empty": J.empty(units, *J.UID_NAMES, former=former)}


def halt_recovery(target):
    """Console fallback for a failed B1 reboot injection on the verified clone (DMI checked by main).
    Fixture HALT is asserted first, before any generic unit or inventory verification can refuse,
    then the exact reboot trigger/failsafe timer and service set is cancelled and verified."""
    os.umask(0o077)
    safe_path(J.ETC)
    trusted_parents(J.ETC)
    file_kind(J.ETC, mode=0o755, directory=True)
    file_kind(SEAL, mode=0o600)
    J.need(J.load(SEAL)["target"] == target, "installed identity mismatch")
    J.marker("HALT")
    J.marker("jfx-disarmed")
    ev = J.Evidence("b1-console-recovery")
    ev.raw("fixture-halt-asserted", {"halt": (J.ETC / "HALT").is_file(), "boot": J.boot()})
    for name in ("jfx-reboot-trigger", "jfx-reboot-failsafe", "jfx-boot-injection"):
        path = J.ROOT / name
        ev.raw(f"{name}-outcome", path.read_text() if path.is_file() else "absent")

    def cancel():
        outcome = drain_units(J.REBOOT_TRIAL)
        ev.raw("timer-cancellation", outcome)
        for unit in J.REBOOT_TRIAL:
            facts = J.properties(unit, "LoadState", "ActiveState")
            J.need(facts["ActiveState"] in ("inactive", "failed") or facts["LoadState"] == "not-found",
                   f"reboot trial unit still active: {unit} {facts}")
        J.need(not [job for job in J.jobs() if job[1] in J.REBOOT_TRIAL], "reboot trial job still queued")
        return "fixture HALT asserted; reboot trigger and failsafe timers/services cancelled and inactive"

    ev.check("JFX-RECOVERY", cancel)
    def journal():
        ev.capture("trigger-failsafe-journal", lambda: J.command(
            "journalctl", "-b", "--no-pager", *[arg for unit in J.REBOOT_TRIAL for arg in ("-u", unit)]))
        return "journal query retained as context; trigger outcome and timer cancellation are recorded separately"

    ev.check("JFX-RECOVERY-EVIDENCE", journal)
    ev.check("JFX-RECOVERY-HOLDS", lambda: {"holds": holds(), "seal": verify(*target, inspect=False, units=False)["target"]})
    return ev.finish()


def loaded_profiles():
    path = Path("/sys/kernel/security/apparmor/profiles")
    return path.read_text().splitlines() if path.exists() else []


def main(args):
    mode, clone, baseline, wanted, checkout, *extras = args
    host_identity(clone, baseline)
    J.need(checkout == PIN, "incorrect verified checkout")
    if STAGED:
        # Defense in depth: the bootstrap already verified this root-owned copy byte for byte.
        sources(HERE, wanted)
    else:
        J.need(mode == "fixture-halt-recovery", "this mode must run through the bootstrap root stage")
    if mode == "fixture-halt-recovery" and not extras:
        return halt_recovery([clone, baseline, wanted, checkout])
    prerequisites()
    if mode in ("capture", "gate"):
        facts = holds(capture=mode == "capture")
        facts["guest_isolation"] = isolation()
        print(J.canonical({"check": "JFX-HOLDS", "status": "PASS", "clone": clone, "baseline": baseline,
                           "boot": J.boot(), "holds": facts}).decode())
        return 0
    os.umask(0o077)
    target = [clone, baseline, wanted, checkout]
    holds()
    isolation()
    if mode == "setup" and not extras:
        return setup(HERE, target)
    if mode == "teardown" and len(extras) == 1:
        if absent(SEAL):
            return teardown(target, extras[0])
        verify(*target, inspect=False, units=False)
        with J.lock("jfx-runner.lock"):
            return teardown(target, extras[0])
    if mode in ("b1", "c1"):
        verify(*target)
        J.empty((*J.UNITS[1:], *J.TRANSIENT), *J.UID_NAMES)
        census()
        if mode == "c1":
            for value in extras[1:]:
                if value.startswith("/"):
                    path = Path(value)
                    J.need(re.fullmatch(r"/home/[a-z_][a-z0-9_-]*/jfx-xfer/jfx-[a-zA-Z0-9.-]+", value),
                           "input must be a named fixture transfer")
                    safe_path(path)
                    J.need(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size < 1048576,
                           "invalid fixture transfer file")
        entry = WORK / ("jfx-verifier" if mode == "b1" else "jfx-maintenance.py")
        os.execv("/usr/bin/python3", ["/usr/bin/python3", "-E", "-B", str(entry), *extras])
    raise RuntimeError("unexpected lifecycle mode or arguments")


if __name__ == "__main__":
    # Python isolated mode drops the script directory. Only this reviewed directory is needed.
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as error:
        print(f"FAIL JFX-BOUNDARY {error}", file=sys.stderr, flush=True)
        sys.exit(1)
