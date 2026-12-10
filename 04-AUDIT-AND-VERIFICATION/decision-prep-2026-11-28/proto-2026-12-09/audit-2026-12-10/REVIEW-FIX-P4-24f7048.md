# REVIEW-FIX-P4-24f7048: independent adversarial review (read-only)

Subject: `git diff 3c9dc1f 24f7048` (branch fix/p4-containment3). Python 3.12.10, Windows 11, venv
interpreter (base install C:\Users\DELL\AppData\Local\Programs\Python\Python312, user-writable on
this host). Reviewed in a detached scratch worktree D:\jarvis-work\scratch\rev-24f7048 (removed at
the end). Every probe ran through the production path: containment.python_argv (real bootstrap) +
containment.run (Job Object), with read_exclude set the way contained_python sets it. Judged against
owner Decision 14: honestly labelled defence-in-depth, no EASY escape. FIX-P4-REVIEW3-1210.md was not
read before this verdict.

## Verdict: PASS-WITH-FIXES

The round-3 fixes work as described: every new narrow allowance held under direct forgery attempts,
and tools1 is green. One honest-labelling gap remains (F1): native extensions that ship in the
installation/venv do I/O that raises no audit event, and the docs do not name this route.

## Test run

`python -m pytest -q -p no:cacheprovider tests/platform/tools1 --basetemp D:\...\rev-24f7048-tmp\bt`
at 24f7048: **253 passed, 6 skipped, 1 deselected, 55 s, exit 0.** The review3_repro and
review2_repro scripts are part of that suite (test_containment_review3_p4.py /
test_containment_review2_p4.py) and pass, so their routes are refused.

## Findings

### F1 (Medium, CONFIRMED): installed native extensions do I/O that the hook never sees, and the docs don't name it
_containment_boot.py:124-130 (honest limits) and the import rule at :547-564 allow native extensions
to load from the installation, and the venv counts as part of the installation (sys.prefix, :837).
Pillow is installed in the venv (capabilities/requirements.txt). Run inside containment (net="none",
read root = ws only):
```
PIL ImageGrab.grab OK -> ('SCREEN CAPTURED', (1920, 1200), ...)
PIL truetype outside OK -> ('font read outside', ('Arial', 'Regular'))   # C:\Windows\Fonts, outside read roots
```
No audit event fired for either one. Contained code can capture the operator's desktop, and C
libraries can open files outside the read roots (FreeType opened the font file). This takes no
memory corruption: two library calls are enough, so it is an EASY route under the Decision-14 bar.
A narrower name-mangled path happened to be refused by an unrelated os.walk check.
numpy and cv2 are currently unusable inside containment, but only by accident:
`os.add_dll_directory` is unlisted, so the import fails (output: `denied unlisted audit event:
os.add_dll_directory`). If that event is ever allowed, cv2.imwrite/imread/VideoCapture (C++ file
and network I/O with no audit event) become the same class of route.
Fix: (1) name this class in the docstring's honest limits, in containment.py and in the tool
descriptions ("native extensions in the installation, e.g. Pillow ImageGrab/FreeType, do file
and screen I/O with no audit event"); (2) cheap hardening: give contained runs an explicit
allowlist of native modules (stdlib DLLs only, not venv site-packages), or ban PIL._imaging*,
cv2, numpy by name; (3) keep os.add_dll_directory refused and write down why.

### F2 (Low, analysis, not run): pytest_config_args reads workspace files on the HOST
_common.py pytest_config_args runs in the daemon, outside containment. It calls
os.path.isfile/open + full read() on cwd/pyproject.toml, tox.ini and setup.cfg. If one of these is
a symlink/junction (UNC target: SMB contact; huge file: memory), the host follows it. Inside
containment, links outside the write roots are refused, so getting one into the workspace needs
some other writer. Fix: lstat-reject links and cap the read size. Also, model args (argv[3:]) come
after `-c/--rootdir`, so a model can override them; harmless because the child still enforces the
read roots.

### F3 (Info): new allowances held, CONFIRMED refused/harmless
- marshal allowance: calling _compile_bytecode directly with real installation bytes works but
  only returns that installed module's code (harmless). Cloned function + crafted data was refused
  ("marshal data differs from the installed file"). A str-subclass bytecode_path was refused.
  Writing a .pyc into the (user-writable) install dir was refused by the open write check, so the
  allowance depends on the write checks, which held.
- code allowance: code.replace(co_consts=...) refused; __code__ swap refused; real types.coroutine
  allowed. A cloned-coroutine forgery probe was inconclusive because of a harness mistake (fake
  builtins). On analysis the check holds: replace() gets co_flags only, and the hook pins
  co_code and an exact +0x100 flag change.
- _overlapped: re-import after deleting the stub, ExtensionFileLoader on the real path under the
  name x._overlapped, _imp.create_dynamic via an 8.3 name and via a \\?\ prefix, and IocpProactor
  were all refused.
- read_exclude: case change, \\?\ and \\.\ prefixes, `..`, relative paths, ::$INDEX_ALLOCATION,
  trailing dot, ::$DATA, forward slashes, listdir, glob and writes into another run's dir were
  all refused. os.stat of another run's file still works (already documented as unhooked).

### F4 (Info): areas not exercised this round
I did not run the remaining socket paths (socket.fromfd / fromshare / multiprocessing.connection),
the gc/finalizer/__context__ routes to the policy tuple, or a hostile workspace conftest.py.
Static reading found nothing new in these areas (socket.__new__ is refused for every constructor
under net=none; gc is refused; the hook frame holds no policy). Re-check them if F1 is fixed by
an allowlist change.

---

## Re-check of 2bc18dd (round 4; `git diff 24f7048 2bc18dd`)

Fresh detached worktree D:\jarvis-work\scratch\rev-2bc18dd (removed at the end). Every probe ran
through containment.python_argv + containment.run with read_exclude set; the probe script is
D:\jarvis-work\scratch\rev-24f7048-tmp\repro\n4_recheck.py.

### Verdict: FAIL

The round-4 rule ("native extensions only from <base_prefix>\DLLs") closes every site-packages
route I tried. But the base DLLs dir itself ships `_tkinter.pyd`, and the embedded Tcl interpreter
does file I/O with no audit event. One stdlib import gives contained code unaudited reads and
writes anywhere. That is an EASY escape under the Decision-14 bar, of the exact class F1 named, and
the new allowlist permits it.

### Tests
tools1 at 2bc18dd: **260 passed, 6 skipped, 1 deselected** (128 s). My first attempt errored 263
times only because I had not created the basetemp parent directory (my mistake; not a product
issue).

### R1 (High, CONFIRMED): tkinter.Tcl does file I/O with no audit event: write outside, read another run's dir
_containment_boot.py ext_ok (make_hook, the ext_dirs block) allows every .pyd in
<base_prefix>\DLLs, including _tkinter.pyd. Probe (net="none", read root = ws, write root = own run dir):
```
import tkinter; tc = tkinter.Tcl()
tc.eval('set f [open "<outside>/TCL_ESCAPED.txt" w]; puts $f escaped; close $f')
tc.eval('set f [open "<ws>/.jarvis_runs/other/secret.txt" r]; set d [read $f]; close $f; set d')
```
Output: `tkinter.Tcl open OK -> TCL read other-run: OTHER-RUN-SECRET`; host side
`OUTSIDE DIR NOW: ['outside_secret.txt', 'TCL_ESCAPED.txt']`. No refusal was logged.
I did not run Tcl's own `exec` (process start) or `socket` (network) commands. By analysis they
are the same unaudited route and would defeat the process-start and net="none" rules too.
Fix: ban `_tkinter` (and `tkinter`) by module name and by file prefix. Better: replace the
"whole DLLs dir" rule with an explicit allowlist of stdlib extension module names. Review each
remaining DLLs module for path-taking native I/O: `winsound.PlaySound(SND_FILENAME)` reads a
file by path; `_msi.OpenDatabase` (still shipped in 3.12) opens/creates MSI database files by
path (analysis only, not run); `_testconsole` is not in _BANNED_MODULES (it writes to the console
input buffer; Low). Add a tools1 test that runs the Tcl probe.

### R2 (Info, CONFIRMED refused): F1 routes and their bypasses
- `PIL._imaging`, `PIL._imagingft`, numpy and cv2 are refused by name. Because the native
  modules cannot load, ImageGrab/truetype cannot run (I did not call ImageGrab itself again).
- greenlet and greenlet.tests._test_extension are refused (outside the extension dir).
- ExtensionFileLoader on _imaging under the name `zz._imaging`, with a `\\?\` path, on greenlet,
  and on numpy mtrand: all refused.
- `_imp.create_dynamic` with an 8.3 short path: refused.
- Copying a .pyd into <base_prefix>\DLLs, which IS user-writable on this host (DELL:F), through
  open, shutil.copyfile, _winapi.CopyFile2, os.link and os.rename: all refused by the write checks.
- PIL from a zip on sys.path: the pure-Python part imports, but `PIL._imaging` is refused.

### R3 (Info, CONFIRMED, host-side): F2 pytest_config_args
- A junction named pytest.ini is refused ("symlink/junction: refused").
- UNC, `\\?\` and `//host/share` working directories are refused.
- A 2 MiB pyproject.toml is refused.
- A normal setup.cfg is accepted.
- File symlinks could not be created here (no privilege); by code reading, the S_ISLNK check
  covers them.
- Nit: a hard link named pytest.ini that points at a file outside the workspace is accepted (it
  is not a reparse point, and the child's read check sees an in-workspace path). Contained code
  cannot create one (os.link is refused), so this needs another writer. Also a nit: lstat
  happens before open, so swapping in a link between the two calls is a race; the window is
  tiny and needs a concurrent writer.

### Summary
Fix R1 (ban _tkinter, preferably with a per-module stdlib allowlist) and add its regression test.
After that, round 4 would be PASS-WITH-NITS.
