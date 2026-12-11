## B1 — Night Shift approved-repository location

**RULING** — AMEND. Use `/srv/jarvis-repos/<name>` and have the owner register the exact clone path in root-owned `/etc/jarvis/jarvis.env`.

**REASONS** — At `m1/host-pins` (`45430f1`), the documented path `/srv/jarvis/data/repos/<name>` is inside both `JARVIS_HOME` and `JARVIS_DATA`. The deny list takes precedence over approval. CLI submit, API submit, and worktree preparation enforce the policy. The platform unit has no dedicated writable repository location, and the deployment instructions omit registration. The daemon needs to write Git objects and task branches to the clone’s `.git`. [Repository policy](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/workspace/approved_repos.py:14) · [Platform unit](D:/jarvis-work/m1/nproc/deploy/systemd/jarvis-platform.service:50) · [Owner checklist](D:/jarvis-work/m1/nproc/deploy/nightshift/OWNER-CHECKLIST.md:131)

**CONDITIONS**

1. Provision `/srv/jarvis-repos` before the platform unit is verified or started. Set both the directory and the dedicated clone to `jarvis:jarvis`, mode `0750`. Use these commands for the example, with the owner’s chosen clone source in `REPO_SOURCE`.

   ```bash
   install -d -o jarvis -g jarvis -m 0750 /srv/jarvis-repos
   runuser -u jarvis -- git clone "$REPO_SOURCE" /srv/jarvis-repos/approved-repo
   chmod 0750 /srv/jarvis-repos/approved-repo
   ```

2. In `OWNER-CHECKLIST.md` step 7, have the owner run `nano /etc/jarvis/jarvis.env` as root and set the following entry. Preserve any other deliberately approved paths as colon-separated entries and keep this setting in that file so later environment files do not override it. Use the same clone path in `/etc/jarvis/nightshift.conf` and `nightshift.conf.example`. The directory itself must resolve to the intended clone outside the protected trees.

   ```ini
   JARVIS_APPROVED_REPOS=/srv/jarvis-repos/approved-repo
   NIGHTSHIFT_REPO=/srv/jarvis-repos/approved-repo
   ```

   The first line goes in `jarvis.env`. The second goes in the Night Shift config. After editing, run this check as root using the staged checkout from the checklist. Require exit `0` and `approved: /srv/jarvis-repos/approved-repo`.

   ```bash
   bash -c '
     source /root/jarvis-stage/src/deploy/nightshift/lib-nightshift.sh
     ns_load_all_env
     ns_jarvis_py -m jarvis_platform.workspace.approved_repos check /srv/jarvis-repos/approved-repo
   '
   ```

3. Record the Decision 44 change and set the platform unit’s `ReadWritePaths` to the following on the M1 branch.

   ```ini
   ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /srv/jarvis/safety /var/lib/jarvis-interlock /srv/jarvis-repos
   ```

   When integrated with F-093 R1, use this exact platform setting and carry forward the contract’s state-writer socket ordering.

   ```ini
   ReadWritePaths=/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock /srv/jarvis-repos
   ```

   In each branch, copy the complete unit into the Stage 9 `UNIT-OF-RECORD` block byte-for-byte and update the exact-line assertion in `test_deploy_runbook_sync.py`. The current Stage 9 block and all three `DEPLOY-SYNC` bodies match their files after the test’s CRLF normalization. Keep the clone root out of the nightly and state-writer units’ writable paths. Apply R1’s removal of `/srv/jarvis/safety` from the nightly unit when integrating R1. Keep the sandbox’s single writable worktree mount and its read-only `.git` overlay. [Sync tests](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/tests/test_deploy_runbook_sync.py:300) · [F-093 contract](D:/jarvis-work/blockers/CONTRACT-B6-R1.md:1489)

4. Update the two host-script dry-run assertions to the new sample path. On POSIX, prove that the sample path clears `deny_reason` under the documented layout, that an existing clone there is refused before exact registration and accepted afterward, and that the old location stays denied even when explicitly registered. Keep the existing deny-list tests and run the runbook sync tests. [Host-script tests](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/tests/deploy_nightshift/test_nightshift_host_scripts.py:359)

## S2 — `CLAUDE.md` stale lines

**RULING** — AMEND. Approve the branch-only text below. Remove all four `<!-- LEAD: adjust … -->` comments.

**REASONS** — The report verifier returns `0`, `1`, or `64`. Exit `2` belongs to rendering without `--verify`. API audit coverage depends on the request and outcome. The task wiring and unified key are present, and the end-to-end test exercises them with a fake runner. Bootstrap preflight still omits the engine check. The Linux clone runs exercised the POSIX tests. `deploy/nightshift/README.md` has 33 lines at this tip, so the corresponding edit is in its opening paragraph. [Report CLI](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/report/morning.py:917) · [Task API](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/api/server.py:612) · [Intake audit](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/jarvis_platform/daemon/intake.py:164) · [Wiring test](D:/jarvis-work/m1/nproc/01-CORE-ENGINE/tests/platform/daemon/test_night_shift_e2e_m1.py:268) · [Linux run log](D:/jarvis-work/m1/LOGBOOK-M1.md:335)

**CONDITIONS** — Apply the following exact replacements.

- **Line 74**  
  `                                         # exit 0 match, 1 MISMATCH (including a missing saved report), 64 usage or unreadable --report file`

- **Line 146**  
  “Night Shift is one bounded job. The owner queues a goal against one repository, the daemon works on it unattended within limits the model cannot change, and the owner reads a report in the morning that can be re-checked against the records. Owner Decisions 39 to 45 (second-person check pending). The hermetic suite ran in a Linux clone. Night Shift remains **UNVERIFIED-ON-HOST**, including real container-engine and systemd runs. AC1 to AC8 remain open pending acceptance on the real host.”

- **Line 148**  
  “**Commands** (`jarvis_platform/daemon/intake.py`, see ‘Commands’). The CLI verbs are `submit`, `list`, `cancel` and `report`. Platform exit codes are 0 ok, 1 failed, 2 refused, 3 halted, 64 usage and 78 configuration. `submit` prints the task id on its last stdout line, is refused while JARVIS is halted (exit 3), and changes nothing when the audit row cannot be written. `cancel` removes only a queued task. Use the halt to stop running work. The token-protected task API exposes `POST /api/tasks`, `GET /api/tasks`, `GET /api/tasks/<id>` and `POST /api/tasks/<id>/cancel`. Successful submits and cancels require an audit row with actor `api`. Repository-policy refusals attempt a denial audit row. GET requests, submits refused because of HALT, and cancels refused because the task is unknown, running or otherwise ineligible at the initial state check are unaudited. A cancel that loses the race after the authorization row attempts a follow-up audit row.”

- **Line 150**  
  “**Approved repositories.** Give JARVIS a dedicated clone at `/srv/jarvis-repos/<name>` and set `JARVIS_APPROVED_REPOS=/srv/jarvis-repos/<name>` in root-owned `/etc/jarvis/jarvis.env`. Run the approval check in `deploy/nightshift/OWNER-CHECKLIST.md` step 7 before submitting. Name the clone with `--repo`. The nightly script reads the same path from `NIGHTSHIFT_REPO` in root-owned `/etc/jarvis/nightshift.conf`. The registry approves exact resolved paths, and the deny list takes precedence, including for JARVIS’s own trees. Keep a separate copy of the repository.”

- **Line 155** — Replace the comment and the historical sentence following it with:  
  “The daemon reports engine enforcement at startup. `core.bootstrap` preflight still omits the engine check, so its enforcement labels can miss a rootful or unverifiable engine. Wiring the engine check and its label downgrades into preflight remains a deployment gate.”

- **Line 157** — Replace the last sentence with:  
  “The POSIX halt-watcher tests ran in the Linux clone. Host and systemd validation remains pending.”

- **Line 158**  
  “**Wiring status.** The mission runtime registers the linked task worktree with the sandbox router, binds it to the sandboxed test-run tool, registers the task with the process and container registry, and records the mission-end diff from isolation. The end-to-end test exercises this wiring with a fake runner. A real Night Shift run remains unverified.”

- **Line 159**  
  “**Task key.** For queued work, the shared key is the queue task id as a decimal string. For missions without a queue task, it is the mission id. The key binds the worktree, budget, process and container tracking, step evidence and report. The container label is `jarvis.task=<task id>` for queued work. On a worktree name collision, isolation adds a suffix such as `-r2` to the directory and branch names only. Mission records can also carry a separate mission id.”

- **`deploy/nightshift/README.md` opening paragraph**  
  “Ready-to-run host scripts for JARVIS Night Shift (roadmap M1, WP-11, Owner Decisions 34, 40, 44 and 45). The hermetic suite ran in a Linux clone, including dry runs and refusal checks for these scripts (`01-CORE-ENGINE/tests/deploy_nightshift/`). The scripts and units remain **UNVERIFIED-ON-HOST**, including real container-engine and systemd runs. Start with `OWNER-CHECKLIST.md`.”

## DISSENT / RISKS

- `/var/lib/jarvis-interlock` is writable in the current platform unit and is reserved for interlock records. The repository deny-list code does not explicitly name it. The verified B1 finding is the absence of a suitable dedicated writable location.
- The environment variable and the data-file registry are combined. The owner-controlled environment entry is the required Night Shift setup, and the existing registry remains an application-level control.
- B2 remains open. F-093/F-094, HALT, the engine-preflight gate and real-host acceptance still govern deployment. These rulings authorize branch fixes and review. Verification was read-only, and no files changed or tests were rerun.

Ruled by: Council (delegated by Aditya, G-3). Second-person check: pending (Javed).