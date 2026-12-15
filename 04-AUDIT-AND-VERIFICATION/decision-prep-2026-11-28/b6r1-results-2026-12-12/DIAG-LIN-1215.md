# DIAG-LIN-1215: Linux interlock gate failures in diag run jarvis-b6r1-diag-261215-20261214T185740Z

Diagnostician: Claude (Opus), READ-ONLY (no file changed except this report; no VM action).
Run: D:\jarvis-work\b6r1\vmproof\runs\jarvis-b6r1-diag-261215-20261214T185740Z (RUN below), runner log D:\jarvis-work\b6r1\diag-1215.out.
Code under test: b4a6f08 (= 1573d9c code). Kit: D:\jarvis-work\b6r1\vmproof\guest\ (the copy shipped is RUN\kit\).

## Summary

| Gate | Failing assertion | Root cause | Class | Repo change? |
|---|---|---|---|---|
| D-IL-LIN-L | test_l_i2_t19_units_parse, FileNotFoundError on `<copy>/deploy/systemd/jarvis-platform.service` | private copy in /var/tmp/b6r1-il-linux is built from app.tar only (01-CORE-ENGINE); the test reads the repo-root unit of record | KIT BUG (staging) | No |
| D-IL-LIN-LR | test_lr_2 `env == {"PATH": ...}` sees extra `LC_CTYPE=C.UTF-8` | the probe child is itself CPython; PEP 538 C-locale coercion (on by default, not disabled by -I) sets LC_CTYPE in its own environ before `os.environ` is built. run_bounded passed exactly `{"PATH": ...}` | TEST BUG | YES (test file) |
| D-IL-LIN-LR / D-IL-INTEGRATION (judge) | no verdict rows at all; `sed: -e expression #1, char 70/76: unknown option to 's'` in 22-*.err / 33-*.err | judge_nodes uses `s/.../` with `$T` = `tests/test_...py` containing `/`; under `set -euo pipefail` the script dies there | KIT BUG (command) | No |
| D-IL-INTEGRATION | test_integration_literal_onfailure_instance_journal_only_refusal, `assert 0 == 1` at line 218 (no JARVIS-HALT-REFUSAL line) | the proof-only probe drop-in 20-b6r1-probe.conf (variant `fixture`, which resets ExecStartPre and removes the unit HALT line) installed by D-IL-ARMED (step 31) was never removed, so the platform started with the admission fixture, not the unit of record | KIT BUG (step state / ordering) | No |

No PRODUCT DEFECT was found in any of the three. Only the LR fix changes the repo (tests/test_cp0708_interlock_v2_linux.py), which moves the final tip and forces the full suites to re-run.

## 1. D-IL-LIN-L - KIT BUG (staging copy lacks the repo-root unit)

Evidence:
- RUN\out\steps\21-D-IL-LIN-L.out:58 `shutil.copy(repo / "deploy/systemd/jarvis-platform.service", units)` at tests/test_cp0708_interlock_v2_linux.py:222; :102 `FileNotFoundError ... '/var/tmp/b6r1-il-linux/deploy/systemd/jarvis-platform.service'`. The other 18 nodes PASSED; judge lines :129-133.
- Test at b4a6f08, tests/test_cp0708_interlock_v2_linux.py:29 `ENGINE = Path(__file__).resolve().parents[1]`, :221 `repo = ENGINE.parent`: the test reads the repo-root `deploy/systemd/jarvis-platform.service` (git ls-tree b4a6f08: that file exists only at repo root, not under 01-CORE-ENGINE/deploy/systemd).
- g07i-interlock-linux.sh:48 extracts only `app.tar` into `$H` (app.tar = `01-CORE-ENGINE/...` only; `tar -tf RUN\app.tar` has no top-level `deploy/`).
- The repo-root file IS shipped: Send-Payload (lib\B6R1-Common.ps1:329) sends app.tar, units.tar, rootfiles.tar to `~jarvisadmin/b6r1/`; rootfiles.tar contains `deploy/systemd/jarvis-platform.service` and is H3 hash-verified (B6R1-Common.ps1:336-339). g28-hermetic.sh:12-13 already uses exactly this pattern ("r11b: repo-root test inputs").

Fix (D:\jarvis-work\b6r1\vmproof\guest\g07i-interlock-linux.sh, mode `l`, after line 48):

```bash
  rec runuser -u jarvisadmin -- tar -x -C "$H" -f /home/jarvisadmin/b6r1/app.tar
  # repo-root test inputs (deploy/systemd/jarvis-platform.service, read via ENGINE.parent) - same as A28 r11b
  rec runuser -u jarvisadmin -- tar -x -C "$H" -f /home/jarvisadmin/b6r1/rootfiles.tar
```

Optionally fold the two rc values into CAP (`[ "$REC_RC" = 0 ] || CAP=0` after each) so a failed extraction fails the gate rather than surfacing as a test failure. No repo change. (units.tar would also work but is not H3-hash-checked; rootfiles.tar is.)

Not verifiable read-only: whether `systemd-analyze verify` then reports no Unknown/Invalid lines for the drop-in/alert unit on this guest; expect PASS, the rest of the node set already passes.

## 2. D-IL-LIN-LR - TEST BUG (plus the judge KIT BUG in section 4)

Evidence:
- RUN\out\steps\22-D-IL-LIN-LR.out:90-95: `assert result["env"] == {"PATH": "/usr/bin:/bin"}` fails: `Left contains 1 more item: {'LC_CTYPE': 'C.UTF-8'}` (test line 263). test_lr_1 and test_lr_3 PASSED (:101-102).
- Test at b4a6f08 tests/test_cp0708_interlock_v2_linux.py:244-256: the probe is `/usr/bin/python3 -I -B -S -c probe` and reports `dict(os.environ)`.
- Product: deploy/cp0708/jarvis-death-check `run_bounded` (around line 911) passes `env` straight to `subprocess.Popen(..., **kwargs)`; it adds nothing. The extra variable is created inside the probe interpreter: with only PATH set the locale is C/POSIX, so CPython 3.12 performs PEP 538 locale coercion and `setenv("LC_CTYPE", "C.UTF-8")` during startup, before `os.environ` is snapshotted. `-I` (implies -E) only ignores PYTHONCOERCECLOCALE; coercion stays on. So the assertion measures the probe's own startup, not what run_bounded handed to execve. Not a product defect (a production TRIP child gaining LC_CTYPE=C.UTF-8 in its own process is harmless and not run_bounded's doing).
- This would fail identically in Clone A A7 (same command, same test).

Fix (repo, tests/test_cp0708_interlock_v2_linux.py, test_lr_2 probe): report the environment the kernel received at execve, which `/proc/self/environ` holds unchanged (glibc setenv never rewrites that area). Replace lines 247-250:

```python
             "fds = sorted(int(n) for n in os.listdir('/proc/self/fd'))\n"
             "print(json.dumps({'resuid': os.getresuid(), 'resgid': os.getresgid(),"
             " 'groups': os.getgroups(), 'caps': caps, 'cwd': os.getcwd(),"
             " 'env': dict(os.environ), 'fds': fds}))\n")
```

with:

```python
             "fds = sorted(int(n) for n in os.listdir('/proc/self/fd'))\n"
             "with open('/proc/self/environ', 'rb') as f:\n"
             "    env = dict(e.decode().split('=', 1) for e in f.read().split(b'\\0') if e)\n"
             "print(json.dumps({'resuid': os.getresuid(), 'resgid': os.getresgid(),"
             " 'groups': os.getgroups(), 'caps': caps, 'cwd': os.getcwd(),"
             " 'env': env, 'fds': fds}))\n")
```

(`b'\\0'` in the test source becomes `b'\0'` in the probe.) Line 263's assertion stays as is and becomes the stronger statement "execve received exactly PATH". fds are listed before the environ file is opened, so the fd assertion is unaffected. Weaker alternative (not recommended): drop a `LC_CTYPE == 'C.UTF-8'` key before comparing.

THIS IS A REPO CHANGE: new tip, re-run the full hermetic suites (Windows + Linux A28), the reviewed-hash records that pin this test file, and the LR gate.

## 3. D-IL-INTEGRATION - KIT BUG (proof-only probe drop-in left installed)

Evidence:
- RUN\out\steps\33-D-IL-INTEGRATION.out:33-38: line 218 `len([... startswith("JARVIS-HALT-REFUSAL: /etc/jarvis/HALT present")]) == 1` -> 0. The other 4 integration tests PASSED (:41-44).
- Base unit at b4a6f08 deploy/systemd/jarvis-platform.service: first ExecStartPre is the HALT line that echoes exactly that text and exits 3. The drop-in 10-cp0708-interlock.conf only appends ExecStartPre lines. So with the stock configuration the line must appear (and it did: 30-D-IL-V9.out:176 `JARVIS-HALT-REFUSAL lines by source ['halt-pre']` PASS).
- Kit il-lib.sh:420-433 `il_probe_on`: writes /etc/systemd/system/jarvis-platform.service.d/20-b6r1-probe.conf with `ExecStartPre=` (reset, removing the unit HALT line); variant `fixture` re-adds only `ExecStartPre=+/opt/b6r1proof/jarvis-death-check-admit-fixture`. Removal is only `il_probe_off` (il-lib.sh:478-483), called only by A27i-9 (g27i-interlock.sh:529) and D-IL-V9 (:578).
- D-IL-ARMED (g27i-interlock.sh:133-174) calls `fixture_on` -> `il_probe_on ... fixture` (:36-39) and never `il_probe_off`. Run trace: 31-D-IL-ARMED.out:6 installs 20-b6r1-probe.conf, :83 `effective ExecStartPre exactly 'ExecStartPre=+/opt/b6r1proof/jarvis-death-check-admit-fixture' (unit HALT line removed)`; no rm afterwards (grep of all step outputs: the only `rm -f -- .../20-b6r1-probe.conf` is 30-D-IL-V9.out:145). D-IL-ALERTCTX (32) does not touch it. So step 33 started the platform under the fixture probe: no HALT line, the fixture's admission refusal instead, hence 0 refusal lines.
- Same contamination explains 36-A27i-1.out (after 35-A27i-3d re-installed the fixture probe): `process-classes {'death-start': 1, 'death-post': 1}`, `pre-exit ... exit_status '1'`, `refusal-line ... [] (expect exactly ['halt-pre'])`. In Clone A order A27i-1 runs before any probe, so this is a diag-ordering defect only.
- Consequence: the step-33 start under the fixture produced an UNCORRELATED_STOP incident plus a real writer TRIP (cf. 36-A27i-1.out incident/TRIP rows for the same mechanism), so this clone's incident census is no longer the documented one. A clean rerun needs a fresh diag clone.
- Product classification check: death-check `post_stop` (b4a6f08 deploy/cp0708/jarvis-death-check:1223-1250) classifies REFUSED_START per invocation from the manager's precommand evidence, independent of other open incidents, so the test's expectations hold with the 3 prior incidents once the stock config is restored.

Fix (kit, no repo change), D:\jarvis-work\b6r1\vmproof\guest\g27i-interlock.sh:
(a) end of the D-IL-ARMED path - after line 173 `refused_again "$S-a-again"`, before `fi` at 174:

```bash
  if [ "$S" = D-IL-ARMED ]; then
    il_probe_off
    check D-IL-ARMED-probe-off "proof-only probe drop-in and mode file removed (unit of record + reviewed drop-in only)" \
      bash -c "[ ! -e '$PROBE_DROPIN' ] && [ ! -L '$PROBE_DROPIN' ] && [ ! -e '$PROBE_MODE' ]"
  fi
```

(b) same for the diag-only split rows that leave the probe on before A27i-1: at the end of the `A27i-3hc` early exit (line 158) and after the A27i-3d block (line 187), call `il_probe_off` when `$S` is A27i-3hc / A27i-3d.
(c) guard, so this cannot recur silently: at the start of `A27i-1)` (line 118) and in g07i-interlock-linux.sh mode `ti` before the pytest run, FAIL (STOP) if /etc/systemd/system/jarvis-platform.service.d/20-b6r1-probe.conf exists, e.g. in g07i ti:

```bash
  if [ -e /etc/systemd/system/jarvis-platform.service.d/20-b6r1-probe.conf ] || [ -L /etc/systemd/system/jarvis-platform.service.d/20-b6r1-probe.conf ]; then
    verdict "$S" FAIL "proof-only probe drop-in present: the literal OnFailure row needs the unit of record -> STOP"; halt_guard "$S-HALT"; finish
  fi
```

Optional (repo, NOT required): line 218's assertion carries no message; adding `, platform` would have made this diagnosis immediate. Do not make it unless the tip is moving anyway for section 2.

## 4. Additional KIT BUG found: judge_nodes sed delimiter (affects LR and INTEGRATION verdicts)

- RUN\out\steps\22-D-IL-LIN-LR.err and 33-D-IL-INTEGRATION.err: `sed: -e expression #1, char 70: unknown option to 's'` / `char 76`. Neither step output contains a D-IL-LIN-LR / D-IL-INTEGRATION verdict, the lr post-scan, the -no-cache check or halt_guard.
- g07i-interlock-linux.sh:23 `sed -E "s/^PASSED $T::([A-Za-z0-9_]+).*/\1/"`, with T=tests/test_cp0708_interlock_v2_linux.py (or the integration file): the `/` in `$T` ends the s-expression. lib.sh:9 `set -euo pipefail` makes the failing pipeline in the `funcs=$(...)` assignment abort the script. sed rejects the expression before reading input, so this happens even when every test passes: these two gates could never PASS as written.
- Fix: line 23 use another delimiter: `sed -E "s|^PASSED $T::([A-Za-z0-9_]+).*|\1|"`. No repo change.

## Rerun checklist

1. Kit: sections 1, 3, 4 fixes; refresh kit.sha256 / reviewed-kit hashes as your kit-review process requires.
2. Repo: section 2 test change -> new tip; re-run full hermetic suites and refresh interlock.reviewed.sha256 entries that cover tests/test_cp0708_interlock_v2_linux.py; rebuild app.tar at the new commit.
3. Fresh diag clone (the current one has an extra UNCORRELATED_STOP incident and TRIP from step 33).
4. Expect then: D-IL-LIN-L 19/19, D-IL-LIN-LR 3/3, D-IL-INTEGRATION 5/5 with census incidents as computed at run time.
