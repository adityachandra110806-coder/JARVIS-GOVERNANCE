# RESULT — Phase 4 lane F4 (test infra + docs), Decision 45

Status: **DONE** (docs and the runner script). Nothing pushed, merged or rebased. No Linux run
(the lead runs Linux). No code, unit, test or protected file changed.

- Worktree: `D:\jarvis-work\m1\p4f4`, branch `m1/test-infra-docs` (from `integrate/m1-night-shift` c488431)
- Commit: **`51f9250`** "docs: Night Shift section, runbook Stage 4 fix, audit doc items (Decision 45)"
- Working tree clean after the commit.

## 1. New clone runner (outside the repo, NOT RUN)

`D:\jarvis-work\scripts\Invoke-CloneTests-Venv.ps1` (sha256 `6ECAA96E...2F81A`), a copy of
`Invoke-CloneTests-UserSite.ps1`. The original is untouched (sha256 `9162E72A...8258` before and after).

What differs from the original:

- In the clone it runs a generated `lr-venv-setup.sh` (sent by scp, so nothing is quoted through
  cmd/ssh): `python3 -I -m venv --without-pip --system-site-packages ~/lrvenv`, then extracts the
  same offline `pydeps.tar` into the venv's own site-packages (path asked from the venv and
  refused if it is outside `~/lrvenv`). No pip, no network, no `PYTHONPATH`, nothing in `~/.local`.
- Setup fails closed: it must print `VENV-SETUP-OK`, which needs
  `~/lrvenv/bin/python -I -c "import pytest"` to work. Output goes to `out\venv-setup.txt`
  (replaces `pytest-version.txt`).
- Every pytest run uses `~/lrvenv/bin/python -m pytest ...`; the driver unsets `PYTHONPATH`.
- New switch `-IsolatedVenv`: drops `--system-site-packages` (closest to runbook Stage 4). The
  default keeps system packages visible so results compare with the earlier UserSite runs.
- Header comment explains the difference.

Unchanged (same lines as the original): forbidden VM names and the protected-VM guard in
`Invoke-VB`, linked clone of `jarvis-cleanbase` @ `clean-base` only, base never started,
port 2222 checks (one run at a time), `-Memory`/`-Cpus`, sha256 verification, power-off and
`unregistervm --delete`, no sudo, label rules.

Checks made without running it: PowerShell parser reports 0 errors; the three generated shell
texts (driver head, venv setup, per-run block) were rendered with dummy values and pass `sh -n`.

**Unproven:** everything on the guest. Risks for the first run:
- `python3 -m venv --without-pip` on the clean base (the WP-00a venv test did this on the clone
  and passed, so it should work).
- `--system-site-packages` under tool containment has not been tried; if contained children
  misbehave, re-run with `-IsolatedVenv`.
- Expected result: the 14 isolated-pytest tests RUN instead of skipping. They may pass or fail;
  either is new information. Do not record them as passing before the run.

Suggested call: `...\Invoke-CloneTests-Venv.ps1 -SpecFile <spec.json> -Memory 2048` (unique label).

## 2. Docs changed (6 files, +197 / -18)

| File | Change |
|---|---|
| `02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md` | Stage 4 text (was line 424): collection no longer imports Pillow/OpenCV/Playwright; the install stays mandatory because a skip is not a pass. Added: pytest must be in the venv itself for `python -I` children; platform requirements not installed. Stage 9 notes: Decision 46 pointer; new "Night Shift sandbox engine" note (rootful engine = ADVISORY; unit hardening vs rootless engine UNVERIFIED, needs a Gate-B VM test; pointer to `deploy/nightshift/OWNER-CHECKLIST.md`). **No command and no DEPLOY-SYNC / UNIT-OF-RECORD block was touched.** |
| `CLAUDE.md` | Commands (submit/list/cancel/report, `python -m jarvis_platform.report <id> --verify` with exit codes; bootstrap CLI note). New "Night Shift" section: commands, Morning Report, approved repositories, isolation, budgets, sandbox requirements, sandboxed test-run class, rootful = ADVISORY, unit hardening vs rootless engine, halt, wiring status, task key, honest labels, enforcement level per claim (table), checklist pointer. Layout row, Environment (budget and sandbox variables), Testing (requirements-dev, `requires_docker`, isolated-pytest skips, `tests/deploy_nightshift`), Status (sandbox wording, stale sim report, register lag). |
| `README.md` | "Night Shift" section (same topics, short), Quick start (pin, optional packages, requirements-dev), layout row, Honest status. |
| `02-DOCUMENTATION/03-governance/NOT_DONE_YET.md` | Addendum 2026-12-11, record only: B-1, B-2, B-6, C-4, F-2, H-1 and F-1 read against the tree with the platform code. No verdict or count edited. |
| `deploy/systemd/README.md` | Decision 46 pointer; hardening vs rootless engine (UNVERIFIED). |
| `deploy/sandbox/README.md` | One host-check bullet: the same hardening risk. |

## 3. Agent-5 items

| Item | Status |
|---|---|
| D3 runbook stage for the platform daemon | Mostly done earlier by WP-00c (Stage 9 installs the unit of record). Added the Stage 4 and Stage 9 notes. **Not done:** a stage that installs platform requirements (file is not pinned; no network) and the compose unit's WorkingDirectory (unit file, not a doc). |
| D4 unit confinement | Already in the unit (safety path, MemoryMax/CPUQuota/TasksMax; checked). Documented what is still UNVERIFIED (Gate-B VM): ExecStartPre exit 3 and the rootless engine. |
| D8 register hygiene | **No status changed** (statuses need an owner decision). The lag is listed in CLAUDE.md: F-109, F-144, F-145, F-146 still OPEN with fixes in code; F-098; F-002 wording; unregistered AUD-1211 candidates, the f108_clock latch race, the `/usr` read root. Owner decision needed. |
| D9 fresh sim report | **Not done**: needs a sim run (not a doc/sync test) and the file is under `jarvis_platform/sim/` (code lanes; F3 is editing sim). Flagged as stale in CLAUDE.md and README. |
| D11 NOT_DONE_YET | Addendum added (record only). |
| D12 bootstrap CLI | Documented the current behaviour (any word other than `status` runs preflight). The fix is a protected kernel change: not made. |
| D13 platform requirements | Documented the real state: 2 of 16 lines pinned, 14 PIN PENDING, no hashes, Pillow/NumPy not listed. Pinning needs a network host. |
| D14 enforcement level per claim | Table in CLAUDE.md. The `BUILD-NOTES.md` / `VERIFY-FIXES-P7.md` files under `jarvis_platform/` were **not edited** (outside this lane's file list); CLAUDE.md says how to read them. |

## 4. For the lead to adjust after the other lanes merge

CLAUDE.md has **four** `<!-- LEAD: adjust ... -->` comments (the commit message says three; four is
right). Each sentence describes c488431 and says it depends on another lane:

1. Approved repositories: says intake accepted any directory at c488431 and the registry is the
   safety-hardening change (lane F2). Replace with the real rule. README has one matching sentence.
2. Rootful engine: says preflight did not yet call `engine_enforcement_report()` (lane F2).
3. Wiring status: says routing/binding/procs registration/diff were not connected (lane F1).
4. Task key: written generically (owner-facing key = the queue task id; one unified key "defined
   by the wiring change"). Put in F1's actual key and form.

Also: the runbook and `deploy/systemd/README.md` still say the deny list names only `jarvis` and
`jarvis-daemon`, plus a Decision 46 pointer that is true either way. After lane F3 merges the
first half can be shortened.

## 5. Tests run

From `D:\jarvis-work\m1\p4f4\01-CORE-ENGINE`, TMP/TEMP = `D:\jarvis-work\m1\pt\p4f4`, pytest 9.1.1:

```
python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\m1\pt\p4f4\bt tests/test_deploy_runbook_sync.py tests/test_dev_requirements_parity.py tests/deploy_nightshift tests/platform/deploy
```

Result: **120 passed, 1 skipped, 0 failed** (68 s). The skip is in an existing file; reason not
looked up. This covers the runbook sync blocks, the "collection imports Pillow" parity check and
the tests that read the deploy READMEs and the checklist. Nothing else was run.

## 6. Risks and limits

- The Night Shift text was written from the code at c488431 and from the RESULT/REVIEW/SPOTCHECK
  files, not from a running system. Facts checked in code: verbs and exit codes, report CLI and
  exit codes, budget defaults and ceilings, sandbox variables, test-command allowlist, worktree
  path and branch prefix, API routes. Facts taken from the review files without re-reading every
  line: the redaction coverage, the git verb limits inside a task, the fingerprint coverage.
- The runbook is a governance document; the edits are explanatory notes only, but they still
  deserve the owner's read (Decision record: Decision 45; second-person check pending).
- `git diff --check` was clean; line endings of the edited files are unchanged (LF in the index).
