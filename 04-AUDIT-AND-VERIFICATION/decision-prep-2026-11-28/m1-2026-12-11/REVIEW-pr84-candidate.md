# REVIEW: PR #84 candidate cand/pr84-1211 (Council ruling 8a) - 2026-12-11

Reviewer: Claude (Opus), independent and read-only. I made no repo edits, commits or pushes, and ran no adversarial probes.
Method: `git -C C:\Users\DELL\Downloads\jarvis-h0 diff/show/diff-tree/grep` on the candidate, plus the earlier review
records. Diff reviewed: `git diff 3b2c206 21532d6` (108 files, +9189/-309).

## VERDICT: PASS-WITH-FIXES

I found no code defect that blocks the push. No safety gate is loosened beyond what earlier reviews accepted. No
production path reaches the B6 test fixture. The deploy scripts never remove HALT and do not widen privilege. The
conftest union is correct. One gate remains, and it is about evidence, not code: the Linux run of the trial tip is
not finished (finding 1).

**SHA note.** `cand/pr84-1211` has moved since the brief. It now points at **c3ad34b**, one commit on top of 21532d6.
That commit changes only `tests/platform/conftest.py`: the closing `"""` of the module docstring moves to its own line,
with no code change. I reviewed that delta too. This verdict covers both 21532d6 and c3ad34b. The tested trial tip
f5a4f93 (Windows 3697 passed / 0 failed; Linux run in progress) was built from 21532d6.

## Coverage map: what had an earlier review, and what this review adds

| Range | Earlier review | This review |
|---|---|---|
| 3b2c206..43c261f (P4 features: computer, memory, world, voice/phone, containment v1) | REVIEW-P4-1210, PASS-WITH-FIXES | spot-checked wiring, scopes and labels |
| 43c261f..a4763ac, a4763ac..38f7479 | REVIEW-FIX-P4-a4763ac FAIL, then REVIEW-FIX-P4-38f7479 PASS-WITH-FIXES | not repeated |
| 3c9dc1f (deploy sync, Decision 24) | **none** (38f7479 review says "NOT reviewed") | **reviewed, OK** |
| 24f7048, 2bc18dd (containment rounds 3-4) | REVIEW-FIX-P4-24f7048 PASS-WITH-FIXES; re-check of 2bc18dd FAIL (R1 _tkinter) | not repeated |
| **2f12eeb (round 5, explicit stdlib extension allowlist)** | **none** (PROGRESS-LOG: "needs a DEFENSIVE re-check") | **reviewed statically, OK (finding 3)** |
| 0839afd / ed1e487 (B6 fixture + its fixes) | REVIEW-P4-B6-FIXTURE-0839afd PASS-WITH-NITS; ed1e487 not re-reviewed | **ed1e487 reviewed, OK** |
| 66425b4 / d795003 (WSL deploy + fixes F1-F12) | REVIEW-P4-WSL-DEPLOY-66425b4 PASS-WITH-NITS; d795003 not re-reviewed | **d795003 reviewed (full scripts at tip), OK** |
| e2e2076 / b8a579d / 4df8364 (containment4-linux) | REVIEW-wp00a PASS-WITH-FIXES; FIX-wp00a | 4df8364 reviewed, OK |
| 5 merge commits + conftest resolution | none | **reviewed, OK (section 4)** |

## 1. Containment (`jarvis_platform/tools/containment.py`, `_containment_boot.py`, `_common.py`)

Checked at 21532d6:
- **Fail-closed paths hold:**
  - `_common.run_cmd` (l.244-249) turns `ContainmentUnavailable` into `ToolError`, and nothing runs.
  - `containment.spawn` (l.256-282): on Windows, a CREATE_SUSPENDED child is killed if job assignment or resume fails. On POSIX, a `preexec_fn` that raises makes Popen raise, which surfaces as `ContainmentUnavailable`.
  - `_check_platform` refuses an unknown `os.name`.
- **The containment opt-out is not reachable from a step:**
  - `configure(containment=...)` in code.py, app_builder.py and terminal.py stores `containment is not False`, so any non-False value stays contained.
  - `contained_python` and `run_cmd` disable containment only when `containment is not True`.
  - Outside tests, no code passes `containment=False` (repo grep).
  - A disabled run carries `DISABLED_LABEL`.
- **Round 5 (2f12eeb), defensive static re-check:**
  - The import rule (`_t_check`, l.623-654) applies its checks in this order: banned module names, banned module prefixes, banned file prefixes, the path must resolve inside the BASE stdlib extension dir and not inside the write, read or temp roots, and only then the new file-stem allowlist.
  - Stems are case-sensitive and debug builds (`_x_d.pyd`) are not listed. Both fail closed.
  - The allowlist is passed through `_seal` in the slot that `_t_check` unpacks (`ext_names`).
  - This closes the re-check's R1 class (_tkinter/Tcl). `winsound`, `_msi`, `_ssl`, `_sqlite3`, `_wmi` and `_test*` are refused by name and by file prefix, and test_containment_review5_p4.py pins this behaviourally through the production path.
  - I went through each of the 14 Windows stems for path-taking native I/O without an audit event. Path I/O in lzma, bz2, zoneinfo and xml goes through Python `open`, which is audited. `_socket` constructor, connect, bind and DNS calls are audited. I found nothing reachable except the POSIX note on `_multiprocessing` (finding 4).
- **The Linux POSIX allowlist (e2e2076) loosens nothing beyond what REVIEW-wp00a verified:**
  - `fcntl.ioctl`, `resource.setrlimit`/`prlimit` and `mmap.__new__` stay refused because their events are unlisted.
  - `_posixsubprocess` and `_posixshmem` are not listed.
  - `cpython.PyInterpreterState_Clear` moved to allowed, but subinterpreter creation is still refused, both by event (`PyInterpreterState_New`) and by module name.
- **Audit-hook policy:** compared with the reviewed rounds, there is no new entry in `_ALLOWED_EVENTS` other than `PyInterpreterState_Clear`.
- **Labels are honest everywhere:** "best-effort, NOT a security sandbox". The allowlist is stated as "reviewed by hand, not proven complete".

## 2. B6 fixture (TEST/SIM only)
- `tests/platform/_b6_test_binding.py` patches only a caller-owned MonkeyPatch and raises if none is given. It is a no-op when `core.safety_binding` is absent.
- Outside tests, it is referenced only by `jarvis_platform/sim/harness.py` (repo grep over jarvis_platform, core, capabilities, deploy and root deploy/).
- Nothing outside `jarvis_platform/sim/` imports the sim. The only other mention is a doc line in INTEGRATION-P7.md.
- The daemon entry point never imports it. `test_b6_test_binding_scope.py` checks statically that production code does not reference it, and behaviourally that a production Runtime and `python -m jarvis_platform once` are HALTED (exit 3) with B6 present.
- `Sim.close()` (ed1e487) undoes the patch in nested `finally` blocks, and `__enter__` closes on a failed boot. This is correct.
- Residual: tests/ ships inside JARVIS_APP, so an operator could run the sim on a production host. The emulation would then apply only inside that sim process, on its own temp layout. It cannot affect the daemon process (NIT 8).

## 3. WSL deploy (`deploy/wsl/*`, units, env)
- **HALT is never removed:**
  - `bootstrap-in-wsl.sh` creates HALT as root:root 0644 with `chown -h`.
  - It re-checks `/etc/jarvis` (root:root 755, not a symlink) right before the write.
  - It verifies that jarvis can neither remove HALT nor write in `/etc/jarvis`.
  - The final text states that the host stays halted. It never runs `rm` on HALT as root and installs or starts no unit.
- **No privilege widening:**
  - The script refuses to run as root.
  - The jarvis account is checked: system UID range, nologin, locked password, no extra groups.
  - `sudo -l -U jarvis` must say "not allowed" and get the operator's YES.
  - The app and the venv are root-owned and jarvis cannot write them. Only the workspace is jarvis 0750.
  - Both units add `ReadWritePaths` for `/srv/jarvis/safety` (root:jarvis 1770, the B6 store, as #83's runbook requires) and `/var/lib/jarvis-interlock`. The latter is root:root 0700, so the daemon user still cannot write there. This matches Decision 24/34.
- **LF/BOM safety:**
  - Every installed blob at 21532d6 has 0 CR bytes and no BOM: bootstrap-in-wsl.sh, wsl.conf.template, jarvis-platform.env.example, jarvis.env.template, jarvis-platform.service. I checked each one with `git show` and a byte count.
  - `.gitattributes` forces `eol=lf` on `*.sh`, `*.service`, `env/*.example`, `wsl/*.template` and `01-CORE-ENGINE/deploy/env/*.template`.
  - The script installs only from the reviewed commit (`git show` / `git archive`) and refuses CR or a BOM at install time.
  - The two .ps1 files are pure ASCII, so the absence of a BOM is safe on PowerShell 5.1.
  - `copy-api-token.ps1` writes raw bytes with a protected ACL and checks the result by reading it back.
- **Env and runbook:**
  - `JARVIS_PLANNER_PROVIDER=fake` (owner decision 1).
  - `JARVIS_SAFETY_DB` points at `/srv/jarvis/safety` (Decision 24).
  - The runbook-sync test uses a strict xfail keyed to #83's Stage 5 line, and it is bounded by `test_only_the_decision_24_mirrors_are_out_of_sync`.

## 4. Merges and the conftest.py union
- I ran `git diff-tree -c --name-only` on the 5 merges. Only three files differ from all parents:
  - `tests/platform/conftest.py` (21532d6): the declared add/add resolution.
  - `tests/platform/tools1/test_computer_p4.py` (21532d6): git auto-merged it. The combined diff is the containment4 `skipif` plus the B6 `b6_binding` fixture lines, with no overlap.
  - `tests/platform/deploy/test_enforcement_check_fix.py` (fc26a5b): auto-merged. The combined diff is the B6 halt-dir layout plus the WSL ReadWritePaths/`chown -h` assertions.
- No other file carries a hidden edit.
- The conftest union keeps both docstrings, both import sets, and the `b6_binding`, `isolated_pytest_ok` and `needs_isolated_pytest` fixtures verbatim. No fixture name collides, no fixture overrides another, and the file is LF without a BOM.

## 5. feat/p4-integrate, other parts
- `desktop.control` was added to DAEMON_SCOPES. Every `computer.*` tool is tier 3 (owner decision 9, reviewed in REVIEW-P4-1210).
- `batch2_wiring` keeps `voice.turn` refused (Decision 15). `self_improve.apply`/`revert` stay tier 3 with no approver.
- In the sim harness, `JARVIS_AUTONOMY_DB` was split from the safety DB. This is a correct fix: the two databases had shared one file.
- The desktop and phone "DAEMON NOT RUNNING" hint never shows HALTED unless the daemon reports it.
- 3c9dc1f was previously unreviewed. I reviewed it now: two mirror lines plus the strict-xfail sync test. OK.

## Findings

1. **BLOCKING (evidence gate, not a code defect): the Linux result for the trial tip is not in yet.**
   - `D:\jarvis-work\linux-runs\pr84-trial-f5a4f93` has only venv-setup output (VENV-SETUP-OK; pytest 9.1.1 importable under `-I` from the venv). There is no test output yet.
   - This candidate adds the Linux POSIX allowlist and the `PyInterpreterState_Clear` change. Both are proven on Linux only through the wp00a-r2 run, which was on a different tree.
   - Fix: before the push, record the Linux full-suite result for f5a4f93 (the `<LINUX-RESULT>` placeholder in the #84 body). Every failure must either be fixed or be shown to come only from a host prerequisite that is explicitly excused (no PIL/cv2 on the clean base). A containment refusal line in a passing run (`[JARVIS-CONTAINMENT] denied: ... native extension ...` for a stdlib stem) is a FAIL for this gate. It means the POSIX allowlist is incomplete for Ubuntu 3.12.3.
2. **SHOULD-FIX: the NPROC defect on Linux is not fixed in this candidate. Disclose it in the #84 body.**
   - `containment.py:228-238` sets `RLIMIT_NPROC = max_processes`, and on Linux that limit counts every task of the uid. Under a daemon that already has more than 32 threads, contained children cannot create threads or processes. This fails closed, but it is a functional defect.
   - The fix lives on `m1/nproc-linux-fix` (reviewed PASS-WITH-FIXES in REVIEW-small-branches-1211.md), not here.
   - Fix: add one line to the #84 PR body: "Linux RLIMIT_NPROC counts all tasks of the uid; fixed separately in PR <nproc-linux-fix>; #84 alone is not Linux-production-ready."
3. **SHOULD-FIX (records): round 5 (2f12eeb) had no independent review before this one.**
   - My review is static and defensive (section 1), with no exploit probes.
   - Fix: record in the #84 body or the logbook that 2f12eeb was reviewed statically here, and that the allowlist is "reviewed by hand, not proven complete", as the docstring says. Do not describe it as adversarially re-tested.
4. **NIT/SHOULD-FIX (honest labelling): `_multiprocessing` on POSIX takes names.**
   - `_containment_boot.py:259-264` says "everything else here takes no paths".
   - On POSIX, `_multiprocessing.sem_unlink(name)`, `SemLock(..., name, ...)` and `SemLock._rebuild(..., name)` open, create and unlink named POSIX semaphores (`/dev/shm/sem.*`) of the same uid with no audit event.
   - Impact is low: no file content I/O, names are random, and nothing in jarvis_platform or core uses multiprocessing (grep).
   - Fix: change the comment to "...everything else here takes no paths (on POSIX, _multiprocessing can open/create/unlink named semaphores of the same uid with no audit event; low impact, kept for `import multiprocessing`)". Optionally add that to the honest-limits list.
5. **NIT: in the bootstrap, a HALT-removal probe that succeeds exits with no HALT.**
   - `deploy/wsl/bootstrap-in-wsl.sh`, the "Verify jarvis genuinely cannot clear its own halt" block: if `sudo -u jarvis rm -f /etc/jarvis/HALT` ever succeeds, the script STOPs but leaves the host without HALT.
   - It is practically unreachable, because `/etc/jarvis` is checked root:root 755 and ACL-free just before.
   - Fix: before `exit 1` in that branch, run `sudo touch /etc/jarvis/HALT && sudo chown -h root:root /etc/jarvis/HALT && sudo chmod 0644 /etc/jarvis/HALT`.
6. **NIT: an injected runner keeps the containment label.**
   - `_common.py:244-265`: with a `runner` injected through `configure(runner=...)`, OS limits are skipped, but the result still says `containment: best-effort...` because `containment is True`.
   - Only trusted wiring and tests inject a runner.
   - Fix: when `isolate and runner is not None`, use the label `"injected runner (trusted wiring/tests): OS limits not applied by containment.run"`.
7. **NIT (carry-over, already a pending candidate): the `/usr` read root on Linux.**
   - The base prefix `/usr` is a read root inside containment (REVIEW-wp00a finding 5).
   - LOGBOOK lists "/usr Low" as a candidate that Aditya still has to approve. No action in #84 beyond keeping it on the list.
8. **NIT: tests/ ships in JARVIS_APP.**
   - `python -m jarvis_platform.sim` on a production host would install the TEST-ONLY B6 emulation inside that sim process (it needs pytest). The daemon is unaffected.
   - Fix (optional): in `harness._boot`, refuse to run when `JARVIS_HOME` is `/srv/jarvis`, or simply document it in sim/README.
9. **NIT: SHA bookkeeping.**
   - The branch is c3ad34b; the trial and both test runs used f5a4f93, which is built from 21532d6.
   - Fix: the #84 body should give the pushed SHA (c3ad34b) and state "tested on f5a4f93 = 21532d6 + 7 PRs; c3ad34b differs only by a docstring newline in tests/platform/conftest.py".

## BLOCKING list
- #1: record the Linux result for f5a4f93 before pushing (evidence gate). No code-level BLOCKING finding.
