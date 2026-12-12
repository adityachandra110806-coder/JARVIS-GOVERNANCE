# RESULT: PR #84 trial2 (c3ad34b) + Linux with Stage 4 deps - 2026-12-11

STATUS: PARTIAL. Trial is built and the Windows suite is green. The Linux run has NOT STARTED yet: as of
14:26 its launcher was waiting for free RAM >= 3 GB (free RAM was 1.4-2.5 GB, no VM running). No VM had been
created. No Linux result exists yet.

## 1. Trial
- Worktree D:\jarvis-work\m1\seqtrial2, NEW branch `trial/merge-order-1211-b`, base master aec1c878fde45c68620283d60f312f44b1f5aeeb. Local only, not pushed.

| Order | PR | Head SHA | Trial merge commit | Result |
|---|---|---|---|---|
| 1 | #82 | 1d5df913e872faf70f32a22545f73eca7948329c | 0f381034a34d7645f62dc063142ff59f8c9fcd37 | clean |
| 2 | #86 | ed3db74ab702e04ad5e12c921750e22a5347abb7 | 82884906d0d8456e3dce9d09f11ca93bdd34c1bf | clean |
| 3 | #81 | 7bada3ffb3ffaa3f4e319c92a6eba5c3361bb652 | b8bf74e5d8273d4ccc9e29a7182a69d1e494e006 | clean |
| 4 | #87 | 10de2ceb1ba9474fc52cfe36e569b94829e1da85 | fbea1ff2ff58254dccb5224a6364fe1acc34d1b2 | clean |
| 5 | #85 | 6087fc1c20b6cb572b059d1f7a24fb72bef3891c | acfddbec7e502c80d62bed7fdb5ac5702eed50a5 | clean |
| 6 | #80 | 7d966cb8e983c47591c074f32134980008ed0614 | 1b11504298bcabdf058e974dc4e396b9cf8db9a4 | clean |
| 7 | #83 | 9174a462375dfcdd9c3e79a7eb3ae2d29cee86ae | 5a2b2b8722c41023aa18ec7a5eb0d4f04a42666b | clean |
| 8 | cand/pr84-1211 | c3ad34b1e0e54cec1d6c04f44aea210d69f794cc | **2544d9d0968ab5c4239fcfdaa1517d48ac2bbc15** | clean |

All merges were git ort auto-merges; none needed manual resolution. #83 merged before #84.

## 2. Tree comparison
- After #83: tree 22dacbc9dcbea4007e74412786f3ca5272e5023d. This is the same tree as a5d8c50 in the earlier trial (identical).
- `git diff --stat f5a4f93 2544d9d`: only `01-CORE-ENGINE/tests/platform/conftest.py`, 1 file, +2/-1. This is the docstring-close change from 21532d6 to c3ad34b. Final tip tree is 939fe10441cc9231ac2107e63fb53dcbcaf2414e.

## 3. Windows: GREEN (tip 2544d9d)
Script D:\jarvis-work\scripts\Run-P6WindowsChunked-MemGate-1211.ps1; logs in D:\jarvis-work\m1\logs\trial2-final\ (SUMMARY.txt, per-chunk files, console at ..\trial2-final-console.txt). Ran 13:30-14:21. The RAM gate waited 26, 8, 1 and 1 min.
All 18 chunks exited rc=0:
kernel 2360 passed/22 skipped/5 xfailed; capabilities 315 passed/6 skipped/22 deselected; top 11; ambient 11; api 83;
approval 92/4s; brain 53; core 99; daemon 66; deploy 43/1s; infra 19/2s; p4world 12; planner 18/1s/2 desel; sim 61;
tier3build 49/5s; tier3ops 26; tools1 285/9s/1 desel; tools2 94.
Totals: 3697 passed, 50 skipped, 5 xfailed, 25 deselected (live), 0 failed, 0 errors. These totals are the same as f5a4f93.

## 4. Linux: NOT RUN YET
- Launcher D:\jarvis-work\scripts\Start-Pr84Trial2Linux.ps1 (new file). It waits until free RAM >= 3 GB and no VM is running, checking every 60 s with a 60 min cap (exits 3 on timeout). Then it runs
  `Invoke-CloneTests-Venv3.ps1 -SpecFile D:\jarvis-work\linux-runs\specs\pr84-trial2-deps.json -Memory 2048 -IsolatedVenv -ExtraWheelDir D:\jarvis-work\pins\cap-wheels`.
  It was started 14:21 as a background job of this agent. Console log: D:\jarvis-work\linux-runs\pr84-trial2-deps-console.txt (ends with `exit=N`).
  If this agent stops, the job may die with it. Re-run the launcher by hand if no `exit=` line and no D:\jarvis-work\linux-runs\pr84-trial2-deps\ folder exist.
- Spec: label pr84-trial2-deps, tree trial2 @ 2544d9d0968ab5c4239fcfdaa1517d48ac2bbc15, run "full", args `--continue-on-collection-errors -rs -rfE`.
- Output (when run): D:\jarvis-work\linux-runs\pr84-trial2-deps\out\trial2-full.txt, venv-setup.txt (pip list + import check), SHA256SUMS.txt, runner.log.
- -IsolatedVenv was chosen to match Stage 4. Stage 4 builds the venv without system site-packages.
- Free RAM on this host stays around 2.3-2.6 GB, with Memory Compression at about 2.4 GB plus Opera and MsMpEng. The 3 GB gate may not open within 60 min. If it times out, the operator must free RAM (for example, close the browser) and re-run the launcher.

## 5. Venv3 runner
D:\jarvis-work\scripts\Invoke-CloneTests-Venv3.ps1 is a copy of Venv2. Venv2 is untouched (sha256 C1335D1C...85AA4). Parses with 0 errors. NOT YET EXECUTED.
Changes:
- New params: -ExtraWheelDir, -ExtraPackages (default pytest==9.2.0 pytest-cov Pillow==12.3.0 opencv-python-headless==5.0.0.93 numpy==2.5.2 playwright==1.62.0), and -ImportCheck (pytest pytest_cov PIL cv2 numpy playwright).
- Host side: validates wheel names, refuses win32/win_amd64/macosx wheels, logs the sha256 of every wheel, tars them to wheels.tar (its sha256 is logged too), and requires a pip wheel.
- Guest side (inside venv-setup.sh, `set -eu`): untars to ~/wheels, then bootstraps pip with `$VPY ~/wheels/pip-*.whl/pip install --no-index --find-links ~/wheels pip.whl`. Next it runs `$VPY -I -m pip install --no-index --find-links ~/wheels <ExtraPackages>`, `pip list`, and the import check, then prints EXTRA-WHEELS-OK. The host throws if that marker is missing. Pip config is /dev/null and the version check is off.
- All Venv2 safety properties are kept: forbidden VM names, linked clone of jarvis-cleanbase@clean-base only, base never started, port 2222 preflight, no sudo, sha256 verification, and clone deleted unless kept or unverified.

## 6. Wheels (D:\jarvis-work\pins\cap-wheels; list also in D:\jarvis-work\pins\cap-wheels-SHA256.txt)
Downloaded with pip download (manylinux 2_17/2014/2_28, cp312) from capabilities/requirements.txt plus pytest==9.2.0, pytest-cov and pip (the Stage 4 pins).
| wheel | sha256 |
|---|---|
| colorama-0.4.6-py2.py3-none-any.whl | 4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6 |
| coverage-7.18.0-cp312-cp312-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl | d1a1a25e4b1090df14e09d75f6d9d72540533861ddc1c42e496aa00a92a49155 |
| greenlet-3.5.6-cp312-cp312-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl | 975736b002ed080d124cf81a79cb7e05cb26d6b3f5c7a7b651c0fcce70353aa1 |
| iniconfig-2.3.1-py3-none-any.whl | 9121e2c1fdb355232495be3194c8dfe87ccc2d5dee45947b78e68f499790d7a7 |
| numpy-2.5.2-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl | 3cdec01fa790a186d430433fdd4d4ffb70eed6f0eeb4bf05c8dbe2dce0a9bcb8 |
| opencv_python_headless-5.0.0.93-cp37-abi3-manylinux2014_x86_64.manylinux_2_17_x86_64.whl | 09a872a157c1376ab922a69bbf22f9a95bcc7b658a9d8b436a60212b02b2eeb4 |
| packaging-26.4-py3-none-any.whl | 81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2 |
| pillow-12.3.0-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl | 78cb2c6865a35ab8ff8b75fd122f6033b92a62c82801110e48ddd6c936a45d91 |
| pip-26.3.1-py3-none-any.whl | 5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb |
| playwright-1.62.0-py3-none-manylinux1_x86_64.whl | ba33bae6a13b3d9d354c751cb618af357d20fe1d57767cbcce52079bbef17ad3 |
| pluggy-1.7.0-py3-none-any.whl | 7dd7b0d8832ba3cb632c306926ded123429211b83641b35dc5c41ad2d34f9bec |
| pyee-13.0.1-py3-none-any.whl | af2f8fede4171ef667dfded53f96e2ed0d6e6bd7ee3bb46437f77e3b57689228 |
| pygments-2.21.0-py3-none-any.whl | 2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9 |
| pytest_cov-7.1.0-py3-none-any.whl | a0461110b7865f9a271aa1b51e516c9a95de9d696734a2f71e3e78f46e1d4678 |
| pytest-9.2.0-py3-none-any.whl | 07acdcf88ec174f907dc01af70bf52d49b014bbab03faeeade31c96b18c2e588 |
| typing_extensions-4.16.0-py3-none-any.whl | 481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8 |
Marker check: colorama is Windows-only (pytest's win32 marker); pip downloaded it because it resolved markers for this Windows host. It is pure Python and harmless. The guest pip resolves markers for Linux, so colorama is not installed. No Linux-only dependency is missing: py3.12 pytest needs no exceptiongroup or tomli, and playwright gets greenlet, pyee and typing_extensions. Playwright browsers were not downloaded, by design. Any test that launches a real browser must be recorded as an environment gap.

## 7. Remaining
1. Linux run: gate -> clone -> offline install -> full suite. Check that venv-setup.txt shows EXTRA-WHEELS-OK. Read trial2-full.txt for passed/failed/errors/skipped. Any containment denial for a stdlib extension counts as a failure. If the result is not green, STOP and report; do not fix code.
2. Then update this file with the Linux result and attach it, the Windows summary and the Opus review to the Council 8a evidence.
3. Nothing has been pushed. PR #84, bundle/platform and master are untouched.

## FINAL: Linux run with Stage 4 deps (recorded 2026-12-11 16:22 by the VM queue agent)
- Run: label pr84-trial2-deps, tree trial2 @ 2544d9d0968ab5c4239fcfdaa1517d48ac2bbc15 (trial tip containing cand/pr84-1211 c3ad34b), run "full", args `--continue-on-collection-errors -rs -rfE` (the later `-rfE` overrides `-rs`, so skip reasons are not itemized in the log).
- Guest: clean linked clone of jarvis-cleanbase, Ubuntu 24.04.5 LTS, kernel 6.8.0-155, 2 CPUs / 2048 MB, Python 3.12.3, isolated venv (include-system-site-packages = false), pytest 9.2.0, offline wheels Pillow 12.3.0, opencv-python-headless 5.0.0.93, numpy 2.5.2, playwright 1.62.0, pytest-cov 7.1.0. venv-setup.txt shows EXTRA-WHEELS-OK and VENV-SETUP-OK.
- **Result: 3619 passed, 0 failed, 0 errors, 131 skipped, 25 deselected, 2 xfailed, 8 warnings in 767.34 s; exit=0.** Driver ran 10:35:48Z to 10:48:39Z.
- Failures: none. No containment denial for a stdlib extension (no failure or error lines; grep for containment/denied/refused in the log finds nothing). Warnings are the 8 capabilities DEPRECATED / runpy notices.
- Evidence: D:\jarvis-work\linux-runs\pr84-trial2-deps\out\trial2-full.txt sha256 9b1db3d4db0c2b51b46d651562b03a7b0f3fe5b3040bb31c54901c664e32ba1a (listed in SHA256SUMS.txt; runner.log: "hash verification PASS for 2 guest output files"). runner.log ends "=== end"; clone deleted, base untouched.
- Note: D:\jarvis-work\linux-runs\pr84-trial2-deps-console.txt was last written 15:13:45 (RAM-gate wait lines) and has no `exit=` line; the run itself is recorded in runner.log and out\.
- Linux status for the exact #84 candidate: GREEN.