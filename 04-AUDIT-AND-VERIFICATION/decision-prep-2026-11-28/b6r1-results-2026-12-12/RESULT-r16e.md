# RESULT-r16e: test_lr_2 reads the probe child's execve environment

Fixer: Claude (Opus), r16e. Worktree D:\jarvis-work\b6r1\final, branch b6r1/integration-final.
Base b4a6f08 -> new local commit **aa265c2** (NOT pushed).
Commit message: "tests: test_lr_2 reads the probe child's execve environment (PEP 538 locale coercion)" + Co-Authored-By trailer.
Changed: only 01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py (14+/1-). No product code, protected file, CLAUDE.md or other test touched. LF, no BOM (git ls-files --eol: i/lf w/lf).

## Why (DIAG-LIN-1215 section 2)

The probe child is /usr/bin/python3; with only PATH set, CPython's PEP 538 C-locale coercion setenv()s
LC_CTYPE=C.UTF-8 in-process before os.environ is built (-I does not disable coercion), so `dict(os.environ)`
showed a variable run_bounded never passed (evidence 22-D-IL-LIN-LR.out:90-95).

## Product read (unchanged)

deploy/cp0708/jarvis-death-check: `run_bounded` (line 911) forwards `**kwargs` (incl. `env`) straight to
`subprocess.Popen`, which hands that dict to execve; the TRIP callers pass `env=dict(TRIP_ENV)` with
`TRIP_ENV = {"PATH": "/usr/bin:/bin"}` (line 97; calls at 661, 1036, 1050). /proc/self/environ is exactly the
block execve installed, so the new observation sees every variable the product (or Popen) could pass, and only
those; in-process setenv by the probe interpreter no longer counts.

## Strictness (assertion unchanged: `result["env"] == {"PATH": "/usr/bin:/bin"}`)

The new probe parse is at least as strict as dict(os.environ) for what execve received, and stricter on malformed input:
- unreadable /proc/self/environ -> exception, probe exits non-zero, no JSON -> json.loads fails -> test FAILS
- not NUL-terminated -> SystemExit -> test FAILS
- no entry is dropped (only the terminator's trailing empty split is removed); an empty or '='-less entry -> ValueError -> test FAILS (os.environ would silently skip '='-less entries)
- duplicate names -> SystemExit -> test FAILS (os.environ would silently collapse them)
- fds are still listed before the environ file is opened, so the fd assertion is unaffected.

## Diff

```diff
@@ -245,9 +245,22 @@ def test_lr_2_trip_child_credentials_are_exactly_the_reader():
              "caps = {k: v.strip() for k, _, v in (l.partition(':') for l in open('/proc/self/status'))"
              " if k in ('CapEff', 'CapPrm', 'CapAmb')}\n"
              "fds = sorted(int(n) for n in os.listdir('/proc/self/fd'))\n"
+             # The environment execve received, from /proc/self/environ, not
+             # os.environ: the probe is CPython, whose PEP 538 C-locale coercion
+             # setenv()s LC_CTYPE=C.UTF-8 in-process (-I does not disable it).
+             # Parsed strictly: NUL-terminated entries, none dropped, each must
+             # hold '=', no duplicate names; unreadable or malformed -> no JSON.
+             "with open('/proc/self/environ', 'rb') as f:\n"
+             "    raw = f.read()\n"
+             "if raw and not raw.endswith(b'\\0'):\n"
+             "    raise SystemExit('environ not NUL-terminated: %r' % raw)\n"
+             "entries = [e.decode('utf-8', 'surrogateescape') for e in raw.split(b'\\0')[:-1]]\n"
+             "env = dict(e.split('=', 1) for e in entries)\n"
+             "if len(env) != len(entries):\n"
+             "    raise SystemExit('duplicate environ names: %r' % entries)\n"
              "print(json.dumps({'resuid': os.getresuid(), 'resgid': os.getresgid(),"
              " 'groups': os.getgroups(), 'caps': caps, 'cwd': os.getcwd(),"
-             " 'env': dict(os.environ), 'fds': fds}))\n")
+             " 'env': env, 'fds': fds}))\n")
```

## Checks (Windows host)

- `python -m py_compile` on the test file: rc 0.
- From 01-CORE-ENGINE: `python -m pytest -q tests/test_cp0708_interlock_v2_linux.py --basetemp D:\jarvis-work\b6r1\r16e\pt` -> 22 skipped, rc 0 (Linux-only, as expected).
- Collection (`--collect-only`): 22 nodes = 19 test_l_ nodes + 3 test_lr_ nodes; source has 10 `def test_l_` + 3 `def test_lr_`, names identical to b4a6f08.
- Council r3 inventory (D:\jarvis-work\b6r1\vmproof\guest\il_lnodes.py `inventory()` / `FUNCS`): 19 expected node IDs == 19 collected test_l_ node IDs exactly; source test_l_ function set == FUNCS (10).
- Probe simulation (D:\jarvis-work\b6r1\r16e\sim.py: extracts the probe string from test_lr_2 via AST and runs its environ-parsing part on fake NUL-separated files):
  - `PATH=/usr/bin:/bin\0` (what execve received; LC_CTYPE coercion is in-process only, not in this block) -> {'PATH': ...} -> assert passes
  - `+HOME=/root\0` leaked -> test FAILS; `+LC_CTYPE=C.UTF-8\0` actually passed by execve -> test FAILS; empty env -> FAILS
  - duplicate PATH, '='-less entry, empty middle entry, missing terminator, unreadable file -> probe refuses (no JSON) -> test FAILS
- Not run here: the real test on Linux (needs root in the disposable VM, LR gate). Rerun D-IL-LIN-LR after the kit fixes in DIAG-LIN-1215 sections 1, 3, 4.

## Follow-ups (from DIAG-LIN-1215)

New tip aa265c2: rebuild app.tar, re-run full hermetic suites (Windows + Linux A28), refresh reviewed-hash records pinning this test file (interlock.reviewed.sha256), rerun LR gate on a fresh diag clone.
