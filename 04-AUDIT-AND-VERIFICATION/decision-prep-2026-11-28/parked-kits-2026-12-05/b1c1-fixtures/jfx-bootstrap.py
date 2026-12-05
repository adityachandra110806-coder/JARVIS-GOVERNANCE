"""Single root entry point. The Director hashes this file against the approved manifest on
Windows and sends its bytes on standard input over the DMI-guarded, key-pinned SSH channel:
    sudo -n /usr/bin/python3 -I -B - STAGING MODE CLONE BASELINE MANIFEST PIN PRODUCTION NIC ADDRESS MAC [ARGS]
Nothing from the SSH user's writable staging directory is executed or imported. Every staged
byte is read once into memory, checked against the approved manifest, written into a fresh
root-owned 0700 directory under /run, re-read from that root-owned copy and checked again.
Only then does root run jfx-lifecycle.py, from the root-owned copy, in isolated mode."""
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

PROTECTED = "fd58d61b-91ee-467e-a515-ed868298330d"
UUID = r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}"
MODES = ("capture", "gate", "setup", "b1", "c1", "teardown", "fixture-halt-recovery")
MANIFEST = "jfx-manifest.sha256"
LIMIT = 2_000_000


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def read_member(directory, name):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=directory)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f"unsafe member {name}")
        data = stream.read(LIMIT + 1)
        require(len(data) <= LIMIT, f"oversized member {name}")
        return data


def write_member(directory, name, data):
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o400,
                 dir_fd=directory)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def arguments(argv):
    require(len(argv) >= 10, "usage: STAGING MODE CLONE BASELINE MANIFEST PIN PRODUCTION NIC ADDRESS MAC [ARGS]")
    staging, mode, clone, baseline, wanted, pin, production, nic, address, mac, *extras = argv
    require(re.fullmatch(r"/home/[a-z_][a-z0-9_-]*/jfx-kit", staging), "invalid staging path")
    require(mode in MODES, "unknown mode")
    require(re.fullmatch(UUID, clone) and re.fullmatch(UUID, baseline) and clone != baseline
            and PROTECTED not in (clone, baseline), "invalid or protected clone/baseline UUID")
    require(re.fullmatch(r"[a-f0-9]{64}", wanted) and re.fullmatch(r"[a-f0-9]{40}", pin), "invalid manifest or pin")
    require(re.fullmatch(r"[a-f0-9]{64}", production) or (mode == "capture" and production == "-"),
            "a reviewed production baseline SHA-256 is required outside capture mode")
    require(re.fullmatch(r"[a-zA-Z0-9_-]{1,15}", nic) and nic != "lo"
            and re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", address) and re.fullmatch(r"[a-f0-9]{12}", mac),
            "invalid isolation inputs")
    require(all(re.fullmatch(r"[A-Za-z0-9_./-]{1,200}", value) and ".." not in value for value in extras),
            "unexpected phase argument characters")
    return staging, mode, clone, baseline, wanted, pin, production, nic, address, mac, extras


def main():
    staging, mode, clone, baseline, wanted, pin, production, nic, address, mac, extras = arguments(sys.argv[1:])
    # The clone's DMI identity is checked before any staged byte is read.
    require(os.geteuid() == 0, "root required")
    dmi = Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()
    require(dmi == clone and dmi != PROTECTED, "clone DMI mismatch")
    run = Path("/run")
    info = run.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and info.st_gid == 0 and
            not info.st_mode & 0o022, "untrusted /run")
    fd = os.open(staging, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        manifest = read_member(fd, MANIFEST)
        require(hashlib.sha256(manifest).hexdigest() == wanted, "unapproved manifest")
        expected = {}
        for line in manifest.decode("ascii").splitlines():
            entry = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9][A-Za-z0-9_.-]*)", line)
            require(entry and entry[2] not in expected and entry[2] != MANIFEST, "malformed manifest")
            expected[entry[2]] = entry[1]
        require({"jfx-lifecycle.py", "jfx-common.py", "jfx-bootstrap.py"} <= expected.keys(), "manifest incomplete")
        require(set(os.listdir(fd)) == set(expected) | {MANIFEST}, "staging must hold exactly the manifest files")
        payloads = {}
        for name, digest in expected.items():
            data = read_member(fd, name)
            require(hashlib.sha256(data).hexdigest() == digest, f"unapproved bytes {name}")
            payloads[name] = data
    finally:
        os.close(fd)
    # From here on only the in-memory, verified bytes are used.
    with tempfile.TemporaryDirectory(prefix="jfx-root-stage-", dir=run) as directory:
        target = Path(directory)
        info = target.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and info.st_gid == 0 and
                stat.S_IMODE(info.st_mode) == 0o700, "root stage is not a private root directory")
        dfd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
        try:
            for name, data in payloads.items():
                write_member(dfd, name, data)
            write_member(dfd, MANIFEST, manifest)
            os.fsync(dfd)
            # Verify every byte of the root-owned copy before anything executes.
            require(set(os.listdir(dfd)) == set(expected) | {MANIFEST}, "root stage inventory mismatch")
            require(hashlib.sha256(read_member(dfd, MANIFEST)).hexdigest() == wanted, "root stage manifest drift")
            for name, digest in expected.items():
                require(hashlib.sha256(read_member(dfd, name)).hexdigest() == digest, f"root stage drift {name}")
                member = os.stat(name, dir_fd=dfd, follow_symlinks=False)
                require(member.st_uid == 0 and member.st_gid == 0 and stat.S_IMODE(member.st_mode) == 0o400,
                        f"root stage member is not root-only: {name}")
        finally:
            os.close(dfd)
        os.chmod(directory, 0o500)
        env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C", "JFX_NIC": nic,
               "JFX_ADDRESS": address, "JFX_MAC": mac}
        if production != "-":
            env["JFX_PRODUCTION"] = production
        try:
            return subprocess.run(["/usr/bin/python3", "-I", "-B", str(target / "jfx-lifecycle.py"),
                                   mode, clone, baseline, wanted, pin, *extras],
                                  env=env, stdin=subprocess.DEVNULL, cwd="/").returncode
        finally:
            os.chmod(directory, 0o700)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        sys.exit(main())
    except Exception as error:
        print(f"FAIL JFX-BOOTSTRAP {error}", file=sys.stderr, flush=True)
        sys.exit(1)
