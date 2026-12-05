"""Offline negative checks for gate 2 (guest identity, pins, write-target resolution). Windows-side.

Loads b6proof-guest.py as a module (a stub 'pwd' module is injected because Windows has none) and
exercises the pure validation functions plus every command-line route. Nothing on this machine is
written: on Windows the protected Linux paths (/root/b6proof-in/launch.json, /run/b6proof/session.json)
do not exist, so every route must refuse.
Run:  python -I D:\\jarvis-work\\b6-proofs\\b6proof-offline-checks.py D:\\jarvis-work\\b6-proofs\\b6proof-guest.py
"""

import importlib.util
import io
import os
import sys
import types
from contextlib import redirect_stderr, redirect_stdout

stub = types.ModuleType("pwd")
stub.getpwnam = lambda name: types.SimpleNamespace(pw_uid=998, pw_gid=998)
sys.modules["pwd"] = stub
spec = importlib.util.spec_from_file_location("b6guest", sys.argv[1])
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

CLONE = "11111111-2222-4333-8444-555555555555"
GOOD = {"run_id": "0" * 32, "clone_uuid": CLONE, "guest_sha256": "a" * 64,
        "bundle_sha256": g.PINNED_BUNDLE_SHA, "commit": g.PINNED_COMMIT}
results = []


def expect(cid, ok, observed):
    results.append((cid, bool(ok), observed))


def refuses(error):
    return isinstance(error, str) and bool(error)


expect("G2-LAUNCH-GOOD-ACCEPTED", g.check_launch(GOOD, CLONE, "a" * 64, g.PINNED_BUNDLE_SHA) is None, "valid record")
cases = {
    "G2-LAUNCH-OFFICIAL-CLONE": ({**GOOD, "clone_uuid": g.OFFICIAL_UUID}, g.OFFICIAL_UUID, "a" * 64, g.PINNED_BUNDLE_SHA),
    "G2-LAUNCH-OFFICIAL-DMI": (GOOD, g.OFFICIAL_UUID, "a" * 64, g.PINNED_BUNDLE_SHA),
    "G2-LAUNCH-DMI-MISMATCH": (GOOD, "22222222-2222-4333-8444-555555555555", "a" * 64, g.PINNED_BUNDLE_SHA),
    "G2-LAUNCH-SCRIPT-DIGEST": (GOOD, CLONE, "b" * 64, g.PINNED_BUNDLE_SHA),
    "G2-LAUNCH-BUNDLE-RECORD": ({**GOOD, "bundle_sha256": "c" * 64}, CLONE, "a" * 64, "c" * 64),
    "G2-LAUNCH-BUNDLE-FILE": (GOOD, CLONE, "a" * 64, "d" * 64),
    "G2-LAUNCH-COMMIT": ({**GOOD, "commit": "e" * 40}, CLONE, "a" * 64, g.PINNED_BUNDLE_SHA),
    "G2-LAUNCH-EXTRA-FIELD": ({**GOOD, "expected_uuid": CLONE}, CLONE, "a" * 64, g.PINNED_BUNDLE_SHA),
    "G2-LAUNCH-BAD-RUNID": ({**GOOD, "run_id": "xyz"}, CLONE, "a" * 64, g.PINNED_BUNDLE_SHA),
}
for cid, args in cases.items():
    error = g.check_launch(*args)
    expect(cid, refuses(error), error)

session = {"run_id": "0" * 32, "clone_uuid": CLONE, "nonce": "f" * 32}
expect("G2-SESSION-GOOD-ACCEPTED", g.check_session(session, "f" * 32) is None, "valid session")
for cid, (sess, nonce) in {"G2-SESSION-WRONG-NONCE": (session, "0" * 32),
                           "G2-SESSION-NO-NONCE": (session, None),
                           "G2-SESSION-OFFICIAL": ({**session, "clone_uuid": g.OFFICIAL_UUID}, "f" * 32)}.items():
    error = g.check_session(sess, nonce)
    expect(cid, refuses(error), error)

local = [("/", "ext4", "/dev/sda2"), ("/run", "tmpfs", "tmpfs"), ("/boot", "ext4", "/dev/sda1")]
expect("G2-PATHS-CLEAN-ACCEPTED", g.path_problems(local, exists=lambda p: True, realpath=lambda p: p) == [], "clean layout")
for cid, rows, realpath in (
        ("G2-PATHS-SYMLINK", local, lambda p: "/mnt/elsewhere" if p == "/srv/jarvis/data" else p),
        ("G2-PATHS-NESTED-MOUNT", local + [("/srv/jarvis/data", "ext4", "/dev/sdb1")], lambda p: p),
        ("G2-PATHS-HOST-SHARE", local + [("/media/sf_x", "vboxsf", "x")], lambda p: p),
        ("G2-PATHS-NONLOCAL-ROOT", [("/", "nfs4", "srv:/x"), ("/run", "tmpfs", "tmpfs")], lambda p: p),
        ("G2-PATHS-RUN-NOT-TMPFS", [("/", "ext4", "/dev/sda2")], lambda p: p)):
    problems = g.path_problems(rows, exists=lambda p: True, realpath=realpath)
    expect(cid, bool(problems), problems)

os.geteuid = lambda: 0          # pretend root on Windows: the root routes must still refuse
for cid, argv in (("G2-ROUTE-ROOT", ["root"]), ("G2-ROUTE-ROOT-CALLER-UUID", ["root", CLONE, "a" * 64, g.PINNED_COMMIT]),
                  ("G2-ROUTE-ENROLL", ["enroll"]), ("G2-ROUTE-FLAG", ["flag", "RESTART_BLOCK"]),
                  ("G2-ROUTE-DRV-ROOT", ["drv", "p1-root", "f" * 32])):
    sys.argv = ["b6proof-guest.py", *argv]
    sink = io.StringIO()
    try:
        with redirect_stdout(sink), redirect_stderr(sink):
            code = g.main()
    except SystemExit as exc:
        code = exc.code
    expect(cid, code not in (0, None), f"exit={code!r} {sink.getvalue().strip()[-120:]}")
os.geteuid = lambda: 998        # the jarvis service user: non-root drivers, including p2-trip
for cid, argv in (("G2-ROUTE-DRV-P2-TRIP", ["drv", "p2-trip", "f" * 32]), ("G2-ROUTE-DRV-NO-NONCE", ["drv", "p2-trip"]),
                  ("G2-ROUTE-DRV-READSTATE", ["drv", "readstate", "f" * 32])):
    sys.argv = ["b6proof-guest.py", *argv]
    sink = io.StringIO()
    try:
        with redirect_stdout(sink), redirect_stderr(sink):
            code = g.main()
    except SystemExit as exc:
        code = exc.code
    expect(cid, code not in (0, None) and "driver_error" not in sink.getvalue(), f"exit={code!r} {sink.getvalue().strip()[-120:]}")

width = max(len(c) for c, _, _ in results)
for cid, ok, observed in results:
    print(f"{cid:<{width}}  {'PASS' if ok else 'FAIL'}  {str(observed)[:110]}")
failed = [c for c, ok, _ in results if not ok]
print(f"OFFLINE GUEST CHECKS: {len(results) - len(failed)}/{len(results)} PASS")
sys.exit(1 if failed else 0)
