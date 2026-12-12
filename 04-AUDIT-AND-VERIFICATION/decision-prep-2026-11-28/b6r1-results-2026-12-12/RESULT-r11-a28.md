# RESULT r11 / r11b - A28 hermetic suite: repo-root test inputs (proof kit D:\jarvis-work\b6r1\vmproof)

Date 2026-12-12. No VM started. Repo D:\jarvis-work\b6r1\final only read (ls-tree, show, archive).
Final commit: f234d72e2f1041b06682e3a2d11f31e0ba36ec2f (= b6r1/integration-final tip; vs 3dd8b5b adds only
01-CORE-ENGINE/deploy/cp0708/.gitattributes).

## 1. Cause
A28 (guest\g28-hermetic.sh) extracts only app.tar (01-CORE-ENGINE) into /var/tmp/b6r1-hermetic. Several tests
read the repo root (one level above 01-CORE-ENGINE). test_api_contract_p7.py opens ROOT/apps/contract/api-contract.json
at import, so the whole run stopped at collection (s4 imports p7).

## 2. Inventory: every repo-root read in tests/ and capabilities/tests/ (static scan of all 227 test .py files at f234d72
for parents[N] / ".." chains / .parent chains that leave 01-CORE-ENGINE, ENGINE.parent, and root-dir literals)
| repo-root path read | test file(s) | without it (app.tar only, measured on Windows) |
|---|---|---|
| apps/contract/api-contract.json, apps/desktop/src/api.ts, apps/desktop/src/App.tsx, apps/phone/app.js | platform/api/test_api_contract_p7.py (+ _tasks_s4.py imports it) | collection ERROR (stops the whole suite) |
| apps/phone/{app.js,index.html,sw.js,sync.js} | platform/tools2/test_voice_phone_p4.py | 6 failed |
| deploy/systemd/jarvis-platform.service, deploy/wsl/*, deploy/check/* | platform/ambient/test_ambient_p3.py | 3 failed |
| deploy/compose/docker-compose.yml | platform/infra/test_infra_p1.py | 8 failed |
| deploy/sandbox, deploy/nightshift | test_sandbox_no_state_mounts.py | 1 failed |
| deploy/**, apps/desktop/src-tauri/**, deploy/installer/** | platform/deploy/test_enforcement_check_fix.py | 11 skipped (layout skip) |
| deploy/**, deploy/.gitattributes, apps/desktop/src/*, apps/phone/app.js, 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md | platform/deploy/test_wsl_deploy_w8_w9.py | 34 skipped (layout skip) |
| deploy/env/jarvis-platform.env.example | platform/deploy/test_env_example_fake_planner_aud1211.py | 1 skipped |
| deploy/nightshift/**, deploy/wsl/**, deploy/systemd/jarvis-platform.service | deploy_nightshift/test_nightshift_host_scripts.py | 94 skipped (layout skip) |
| 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md, deploy/systemd, deploy/nightshift | test_deploy_runbook_sync.py | module skipped |
| .github/workflows/hermetic-tests.yml, the runbook | test_dev_requirements_parity.py | 3 skipped |
| deploy/ (REPO/deploy checked alongside ENGINE/deploy) | platform/test_b6_test_binding_scope.py | 11 passed either way |
No test reads any other root path. test_steps_2_5.py names .claude/03-WORKSPACE/05-BACKUP, but only inside tmp_path fixtures.

## 3. Change (r11b): apps.tar -> rootfiles.tar
`$script:RootFilesPaths = @('apps','deploy','02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md','.github/workflows/hermetic-tests.yml')`
(whole apps/ and deploy/ directories; 71 files, about 0.4 MB.)
- lib\B6R1-Common.ps1, New-CommitArchives: `git -C $repo -c core.autocrlf=false -c core.eol=lf archive --format=tar -o <Root>\rootfiles.tar <commit> <RootFilesPaths>`, and logs its sha256. The app.tar and units.tar commands are unchanged.
- lib\B6R1-Common.ps1, Send-Payload: sends rootfiles.tar. Guest runs `sha256sum b6r1/app.tar b6r1/units.tar b6r1/rootfiles.tar`, and both app.tar and rootfiles.tar are compared with the host (hard throw on mismatch).
- guest\g28-hermetic.sh: `rec runuser -u jarvisadmin -- tar -x -C "$H" -f /home/jarvisadmin/b6r1/rootfiles.tar` runs right after the app.tar extraction. The file is LF with no BOM.
- In r11 (before the r12 coordination rule), the DRYRUN H3 text in Invoke-B6R1-CloneA.ps1 and Invoke-B6R1-CloneB-V9.ps1 and the README H3 and A-19 rows were changed to name rootfiles.tar. Those files have since been edited by the r12 agents (.bak-r12); my lines are intact.
- No other `apps.tar` references remain anywhere in the kit.

## 4. sha256
| file | current (after r12 agents' edits, 11:37) | my r11b result (10:41) | .bak-r11b (= r11) | .bak-r11 (original) |
|---|---|---|---|---|
| lib\B6R1-Common.ps1 | 3cc2b3635766ab768764e0218b0c6bd73140f29cf0af562dc665bd5347b0b546 | c5dd0d976c9b3d155e79a010a5ccd0852aed53d6437c185aa16f4d65029560e9 | 317c8e04bb56f5087e3811f44b219226bebb6c388a5a0278b082e80724bddce1 | 9090c68e6e7f89ac241f9eda29b0ae4f7c8092094aadacfaf7a69b58f42a7b13 |
| guest\g28-hermetic.sh | d5f456da582f76fb1468061d7246fbd933806ef64415fa6677f15eb2655ddc23 | same | 337aa91c80871a135d72b025811783ea7fd928241da4fb3733a6ba42d23dae9d | 1d5034413c5bfaae4ad19b45a44a9a95f34173ac17d5835bf81d5dc9f3145bae |
| Invoke-B6R1-CloneA.ps1 | 240b8627075086a4f17d454f6316891456ead7ed854fd569930f8e89c6b0525d | 89a568133d70e7ad2e4d0c26c71536689db48be665d4e0bb13c3f1998d1be023 | dc1894a459b22cbbee90f8f2c8932800ebf39a40e7c98948dde6beb5e8362a80 | daba67c829059053332c1051411938b24983b6ae1e1b7606d13e1d39c2bc94ce |
| Invoke-B6R1-CloneB-V9.ps1 | 3a435c2b82f0e7078446e3594923b992bcba064ff9240801a21039bdf19d01d0 | e416aaa6c56a13bba487316e75e5aa14804c13a8a8b3ab0b9f38202e5062cd38 | 64be9a4ab03a1c1274250d9eb5be668a05f4ae85fd787a09e6319a93c8a896f9 | 81b947c4047d5cafd98e0131fd096ad85cad7301540b0a5033e34fe7ab5de0c0 |
| README.md | 1dc09b024026e0c980cd18f2476330ac693c9a36dd15e5c70f5e332e514b364d | same | 0e4cded5fab9ca39f96e3fb7dbd8b1b4b044c58f5fc98a0e71c7941af7d8e86f | 969951dd9458e36797af9727f30e457a5ea236afe7d76b189a91519a45b00fc4 |

Payload archives:
- 3dd8b5b: app.tar 3af70b98cefa6083715ba268efb140014abc0752038479cb7677f451e71d2d51. This is unchanged and byte-identical to the pre-r11 runs, so the build method is unchanged. rootfiles.tar eb42d29e8cf06a813ac5019b08f23959cd229ae612d9bdbcd0f6ae6def0b20c8.
- f234d72: app.tar d5c7f450222694e607c7c907bf333e6065997c354ccba1572f50ad18dd25d3fa. It differs from 3dd8b5b only by the one new member 01-CORE-ENGINE/deploy/cp0708/.gitattributes (tar member lists compared). rootfiles.tar 06c51799aabf554e4dd5abc3e1f5076737ac5723c41fe4162f444e9cbf0e6efb.

## 5. Dry runs at f234d72, re-run after the r12 agents' edits (logs D:\jarvis-work\b6r1\r11b-final-dry-{A,B,D}.txt)
| driver | exit | FAIL count | HALT lint | rootfiles.tar sent + in guest sha256 |
|---|---|---|---|---|
| Invoke-B6R1-CloneA.ps1 -DryRun -Commit f234d72... -Repo ...\final | ok | 0 | PASS | yes |
| Invoke-B6R1-CloneB-V9.ps1 -DryRun -CloneName jarvis-b6r1-v9-261212 -HpAuthorizationRecord ...V9C-261212.txt ... | ok | 0 | PASS | yes |
| Invoke-B6R1-Diag.ps1 -Pass2 -DryRun -VmMemoryMB 1536 ... | ok | 0 | PASS | yes |

## 6. Windows simulation of the whole A28 selection (tree D:\jarvis-work\b6r1\r11b\sim = app.tar + rootfiles.tar from the Clone A f234d72 dry run)
Command (g28): `python -B -m pytest -p no:cacheprovider -q` from 01-CORE-ENGINE (governed pytest.ini: testpaths tests capabilities/tests, -m "not live"); JARVIS_* unset.
- (a) Exact args on Windows: 5689 errors, all `PermissionError [WinError 5] C:\Users\DELL\AppData\Local\Temp\pytest-of-DELL`. This is a Windows host temp-dir ACL problem and does not happen on the guest. So the runs below add `--basetemp D:\...` and `-rfEs`. Neither changes which tests are selected.
- (b) Full dev venv (Pillow, numpy and so on installed): **5633 passed, 0 failed, 0 errors, 170 skipped, 25 deselected (live), 5 xfailed; rc 0; 28 min.** Log: r11b\sim-full.txt.
- (c) Guest-like env: Python 3.12.10 `venv --without-pip` (stdlib only), with the 5 proof wheels (D:\jarvis-work\pins\proof-wheels) only on PYTHONPATH, which matches g28 `PYTHONPATH=/srv/jarvis/prooftools/site`. Result: **18 failed, 5555 passed, 204 skipped, 5 xfailed; rc 1.** Log: r11b\sim-guestlike.txt.
- All 13 root-reading files pass with rootfiles.tar present. Their only skips are 4 Windows-only ones (bash/POSIX sh/symlink/POSIX path) and infra_p1:86 (no yaml).

### 6.1 The 18 guest-like failures: not root-file related; predicted to fail on the guest too
- tests/test_bootstrap_state_paths.py: 2 tests.
- tests/test_cp0708_enroll.py: t11 plus 14 t12 crash/resume cases.
- tests/test_cp0708_interlock.py::test_exit_78_has_no_clean_marker.

These tests start child Pythons with `env = {**os.environ, "PYTHONPATH": str(ENGINE)}`, which REPLACES the outer PYTHONPATH. The child then runs `import pytest` (probe scripts, _cp0708_service_worker.py) and gets ModuleNotFoundError. On the guest, pytest is reachable only through the command-scoped PYTHONPATH (CQ-11), so the same 18 will fail there.

The fix is proven on Windows but **NOT applied**, because it changes how A28 provides the CQ-11 wheels and needs a decision. Run A28 with a private jarvisadmin venv in /var/tmp instead of $VPY. Its .pth file points at the wheel site, and /srv/jarvis/venv is never touched:
```
rec runuser -u jarvisadmin -- /usr/bin/python3 -m venv --without-pip "$H/.venv"
sh_rec "runuser -u jarvisadmin -- sh -c 'echo /srv/jarvis/prooftools/site > $H/.venv/lib/python3.12/site-packages/b6r1-prooftools.pth'"
# then use $H/.venv/bin/python instead of $VPY (PYTHONPATH can stay or be dropped)
```
Windows proof: the same three files, run through such a venv with no PYTHONPATH, gave **352 passed, 4 skipped, 0 failed**. Side effect: tests that skip because "pytest is not importable by python -I" (about 14) would then run. Whether they pass on Linux is unproven.

### 6.2 Skips: what will also skip on the guest (guest-like run, 204)
- Missing optional packages (the guest has no capabilities/requirements.txt packages): Pillow, opencv/cv2, numpy, playwright, yaml, anthropic, openpyxl, pdftotext. Same on the guest.
- `pytest is not importable by python -I`: about 14 (build_pipeline_p5, build_tools_p7, containment_p4/review3, audit_fixes_p4, sim_runall_p7). Same on the guest under the current g28 design.
- requires_docker: 26 (test_sandbox_validation_docker, sandbox_test_run_m1). Same on the guest (no engine).
- Linux root-only / Clone-A-only (A28 runs as non-root jarvisadmin, JARVIS_B6R1_CLONE_A unset): r1_linux, safety_layout_v2, state_writer_linux. Same on the guest. These run in A7.
- test_safety_layout_v2.py:540 "not a git checkout with the helper at HEAD": the A28 tree is not a git checkout. Same on the guest. This is a layout skip that cannot be fixed by shipping files.
- research.py:645 resolver-dependent SSRF cases: Windows resolver rejects them; glibc on the guest may run them.
- Windows-only skips (these will RUN on the guest and were therefore not exercised here): every "Linux-only / POSIX / AF_UNIX / SO_PEERCRED / rlimit / /proc / mkfifo / dir_fd" skip, every "symlink privilege WinError 1314" skip, test_wsl_deploy_w8_w9:238 (bash), test_infra_p1:204 (POSIX sh), nightshift :509 (/srv paths), test_observation_sources openssl (5), test_bootstrap:1149 (F-115 Windows worker). The Linux-specific outcome of these can only be shown by the guest run itself.

## 7. Left open
1. Decision needed on the 18 subprocess-PYTHONPATH failures (6.1): accept them as known A28 failures, apply the private-venv .pth change to g28, or fix the tests in the repo.
2. Windows cannot prove the Linux-only tests. The A28 VM run is the real check.
