"""Guest-only evidence and fixture state helpers."""
import contextlib
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import subprocess
import sys
import tempfile
import time
import traceback

ETC = Path("/etc/jfx")
RUN = Path("/run/jfx")
ROOT = Path("/var/lib/jfx/jfx-root")
EVIDENCE = Path("/var/tmp/jfx-evidence")
CGROUP = Path("/sys/fs/cgroup")
BOOT = Path("/proc/sys/kernel/random/boot_id")
UNITS = (
    "jfx-boot-guard.service", "jfx-verifier.service", "jfx-stage6.service",
    "jfx-stage15.service", "jfx-executor.service", "jfx-probe.service",
    "jfx-sweep.service", "jfx-operational.service", "jfx-c-endpoint.socket",
    "jfx-c-endpoint.service", "jfx-c-blocker.service", "jfx-c-worker.service",
)
C_UNITS = (*UNITS[-4:], "jfx-c-generated.service")
REBOOT_TRIAL = ("jfx-reboot-trigger.timer", "jfx-reboot-failsafe.timer",
                "jfx-reboot-trigger.service", "jfx-reboot-failsafe.service")
TRANSIENT = (*REBOOT_TRIAL, C_UNITS[-1])
UID_NAMES = ("jfx-jarvis", "jfx-sweep", "jfx-reserved")


class Void(Exception):
    pass


def need(condition, evidence):
    if not condition:
        raise RuntimeError(evidence)
    return evidence


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def load(path):
    return json.loads(Path(path).read_bytes())


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def save(path, value):
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix="jfx-tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical(value) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        sync_dir(path.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)


def marker(name):
    save(ETC / name, {"boot": boot(), "time": time.time_ns()})
    (ETC / name).chmod(0o644)


def boot():
    return BOOT.read_text().strip()


def command(*args, **kwargs):
    return subprocess.run(args, text=True, capture_output=True, timeout=35, **kwargs)


def sysctl(*args):
    return command("systemctl", *args)


def must(result):
    need(result.returncode == 0, f"{result.args}: {result.returncode} {result.stderr.strip()}")
    return result.stdout.strip()


def properties(unit, *names):
    args = [option for name in names for option in ("-p", name)]
    values = {}
    for line in must(sysctl("show", unit, *args)).splitlines():
        key, sep, value = line.partition("=")
        if sep:
            values[key] = values[key] + "\n" + value if key in values else value
    return values


def jobs():
    return [line.split() for line in must(sysctl("list-jobs", "--no-legend", "--no-pager", "--full")).splitlines()
            if len(line.split()) >= 4 and line.split()[1].startswith("jfx-")]


def inventory(*names):
    reserved = {pwd.getpwnam(name).pw_uid for name in names}
    matches = []
    for status in Path("/proc").glob("[0-9]*/status"):
        try:
            lines = status.read_text(errors="replace").splitlines()
            uids = next(line for line in lines if line.startswith("Uid:")).split()[1:]
            if reserved.intersection(map(int, uids)):
                group = status.with_name("cgroup").read_text().strip()
                matches.append([int(status.parent.name), uids, group])
        except (FileNotFoundError, ProcessLookupError, StopIteration):
            continue
    return matches


def control_group(unit):
    return properties(unit, "ControlGroup").get("ControlGroup", "")


def populations(units, former=None):
    result = {}
    for unit in units:
        group = control_group(unit) or (former or {}).get(unit, "")
        if not group:
            result[unit] = "unallocated"
            continue
        need(group.startswith("/") and ".." not in Path(group).parts, group)
        events = CGROUP / group.lstrip("/") / "cgroup.events"
        try:
            result[unit] = dict(line.split() for line in events.read_text().splitlines())["populated"]
        except FileNotFoundError:
            result[unit] = "absent"
    return result


def empty(units, *uids, former=None):
    states = {unit: v for unit in units
              if (v := properties(unit, "ActiveState")["ActiveState"]) not in ("inactive", "failed")}
    pending = [j for j in jobs() if j[1] in units]
    groups = populations(units, former)
    processes = inventory(*uids)
    facts = dict(states=states, jobs=pending, cgroup=groups, uids=processes)
    need(not states and not pending and not processes and
         all(value in ("0", "absent", "unallocated") for value in groups.values()), facts)
    return facts


@contextlib.contextmanager
def lock(name):
    with (ROOT / name).open("a+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield stream


def wait_for(probe, seconds=8):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if value := probe():
            return value
        time.sleep(0.05)
    raise RuntimeError("timed out waiting for fixture observation")


class Evidence:
    def __init__(self, experiment):
        self.experiment = experiment
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        self.path = EVIDENCE / f"jfx-{now}-{experiment}-{os.getpid()}"
        self.path.mkdir(mode=0o700)
        self.counts = dict(PASS=0, FAIL=0, VOID=0)
        self.sequence = 0
        self.reported = set()
        self.passed = set()
        seal = load(ETC / "jfx-owned.json")
        self.boot = boot()
        self.raw("phase-identity", {"phase": experiment, "boot": self.boot, "target": seal["target"]})

    def context(self):
        lifecycle = __import__("jfx-lifecycle")
        seal = load(lifecycle.SEAL)
        self.raw("director-verified-pin-and-kit", seal)
        self.raw("boot", boot())
        self.raw("real-holds", lifecycle.holds())
        for label, result in (("kernel", command("uname", "-r")),
                              ("systemd", sysctl("--version")),
                              ("effective-units", sysctl("cat", *UNITS)),
                              ("loaded-properties", sysctl("show", *UNITS))):
            self.raw(label, result)
            need(bool(must(result)), f"no {label} evidence")
        return f"clone={seal['target'][0]} boot={boot()}"

    def fill(self, ids):
        for check_id in ids:
            if check_id not in self.reported:
                self.report("VOID", check_id, "phase interrupted or prerequisite failed")

    def capture(self, label, fn, *, observe=None):
        try:
            result = fn()
            self.raw(label, result)
            output = must(result)
            if observe is not None:
                need(observe(output), f"missing required observation in {label}")
        except Exception as error:
            self.raw(label + "-capture-error", repr(error))
            raise

    def raw(self, label, value):
        if isinstance(value, subprocess.CompletedProcess):
            data = f"argv={value.args!r}\nexit={value.returncode}\n{value.stdout}\n{value.stderr}"
        elif isinstance(value, str):
            data = value
        else:
            data = json.dumps(value, indent=2, default=str)
        self.sequence += 1
        (self.path / f"jfx-{self.sequence:04d}-{label}.txt").write_text(data + "\n", encoding="utf-8")

    def report(self, result, check_id, detail):
        need(check_id not in self.reported, f"duplicate verdict: {check_id}")
        self.reported.add(check_id)
        if result == "PASS":
            self.passed.add(check_id)
        self.counts[result] += 1
        line = f"{result} {check_id} {' '.join(str(detail).splitlines())}"
        self.result_line(line)
        return result == "PASS"

    def result_line(self, line):
        print(line, flush=True)
        with (self.path / "jfx-results.txt").open("a", encoding="utf-8") as stream:
            stream.write(line + "\n")

    def limit(self, check_id, detail):
        self.result_line(f"INSUFFICIENT EVIDENCE {check_id} {detail}")

    def check(self, check_id, fn):
        try:
            detail = fn()
        except Void as error:
            return self.report("VOID", check_id, error)
        except Exception as error:
            self.raw(f"{check_id}-exception", traceback.format_exc())
            return self.report("FAIL", check_id, error)
        return self.report("PASS", check_id, detail)

    def finish(self):
        result = " ".join(f"{key}={value}" for key, value in self.counts.items())
        line = f"SUMMARY {self.experiment} {result} evidence={self.path}"
        with (self.path / "jfx-results.txt").open("a", encoding="utf-8") as stream:
            stream.write(line + "\n")
        members = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.path.iterdir()}
        member_path = self.path / "jfx-members.json"
        save(member_path, members)
        print(f"JFX-MEMBERS {hashlib.sha256(member_path.read_bytes()).hexdigest()} boot={self.boot}", flush=True)
        print(line, flush=True)
        return 1 if self.counts["FAIL"] else 2 if self.counts["VOID"] else 0


def start_job_observed(output, unit, marker=None):
    for line in output.splitlines():
        row = json.loads(line)
        if (row.get("_PID") == "1" and row.get("UNIT") == unit and row.get("JOB_TYPE") == "start"
                and row.get("JOB_RESULT") == "done" and row.get("JOB_ID", "").isdigit()
                and (marker is None or marker in row.get("MESSAGE", ""))):
            return True
    return False


def condition_refusal(ev, unit, operation, expected):
    must(command("journalctl", "--sync"))
    prior = json.loads(must(command("journalctl", "-b", "-n", "1", "-o", "json", "--no-pager")))
    action = sysctl(operation, unit)
    ev.raw(f"{unit}-{operation}", action)
    must(action)
    must(command("journalctl", "--sync"))
    journal = command("journalctl", "-b", "--after-cursor=" + prior["__CURSOR"],
                      "-o", "json", "--no-pager", "UNIT=" + unit, "_PID=1")
    ev.raw(f"{unit}-fresh-condition", journal)
    rows = [json.loads(line) for line in must(journal).splitlines()]
    matches = [row for row in rows if "skipped" in row.get("MESSAGE", "")
               and f"(ConditionPathExists=!{expected})" in row.get("MESSAGE", "")
               and row.get("JOB_RESULT") == "done" and row.get("JOB_TYPE") == "start"
               and row.get("JOB_ID", "").isdigit()]
    need(len(matches) == 1, f"missing fresh, exact condition skip for {unit}: {expected}")
    facts = empty((unit,))
    need(properties(unit, "ActiveState")["ActiveState"] == "inactive", unit)
    return {"journal_cursor": matches[0]["__CURSOR"], "inactive": facts}
