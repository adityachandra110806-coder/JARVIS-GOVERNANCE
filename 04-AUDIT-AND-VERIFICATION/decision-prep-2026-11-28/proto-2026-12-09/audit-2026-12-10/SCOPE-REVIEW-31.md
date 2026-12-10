# Scope review: DAEMON_SCOPES (owner decision 3 follow-up)

Prepared by Claude, 2026-12-10, on branch feat/p4-computer-deprecate (from bundle/platform 3b2c206).
**This document changes nothing.** The recommendations are drafts for Aditya to decide. They are not decisions.
Second-person check: pending (Javed). Decision 3 defers this review until after 2026-12-21; this is the prepared input for it.

## Counts

- Decision 3 says "today's 29 scopes". At 3b2c206 `DAEMON_SCOPES` (jarvis_platform/tools/dispatcher.py) actually lists **31**. The text was out of date when it was written; this needs correcting in the records.
- This branch adds **one** scope, `desktop.control` (computer.* tools, decision 9), so the list on this branch has **32**. The table covers all 32 and marks the new one.
- Every scope in the list is required by at least one tool. No scope is unused (checked by `discover_tools() + ops_specs() + tier3.build TOOLS`, the same set the drift test uses).

## How a scope is used today

A scope is a coarse "may call this tool at all" grant held by the daemon's principal. It is not the main control. The **tier** is: tier 3 always goes to human approval through MissionRunner, and with no approver wired (F-102) every tier-3 tool is blocked in production. So trimming a scope that only tier-3 tools use changes nothing today. It matters once an approver exists, or if tiers are ever lowered.

## Table

| # | Scope | Tools that require it (tier) | What it allows | Recommendation |
|---|---|---|---|---|
| 1 | camera | vision.look (t3) | Take a webcam frame and send it to the remote vision API | **keep**. Already tier 3. |
| 2 | code.check | code_write (t1) | Syntax-check source without running it | **keep** |
| 3 | communication.draft | comm.draft (t1), comm.tone (t0), comm.context (t0) | Draft messages and read contact context from memory. Nothing is sent. | **keep** |
| 4 | cto.read | cto.report (t1) | Read-only CTO report over the repo and missions | **keep** |
| 5 | deploy.local | deploy_local (t3), deploy_local_bound (t3) | Publish a workspace dir inside the workspace root | **trim (consider)**. Once the digest-bound version is proven, drop unbound `deploy_local` from the daemon and keep only `deploy_local_bound`. |
| 6 | deploy.ssh | deploy_ssh (t3) | scp a workspace dir to user@host:/path | **trim**. No remote host or SSH key exists on this laptop (decision 10). Remove it from the daemon until a real deploy target is approved. |
| 7 | desktop.control (NEW, this branch) | computer.screenshot / move / click / type (all t3) | Read the screen; move the mouse, click and type on the local desktop | **keep, or split**. Screenshot only reads; click, type and move drive the machine. A possible split is `desktop.view` (screenshot) and `desktop.control` (input). All four stay tier 3 either way. |
| 8 | fs.read | security_scan (t1), vision.describe_image (t0), vision.describe_video (t0) | Read files under the workspace or an authorized root | **split**. The name hides that `vision.describe_*` **sends the file to a remote API** at tier 0. Suggest moving the vision tools to a scope like `net.upload.vision`, or adding `network` to them, so "read a file" and "upload a file" are separate grants. |
| 9 | fs.workspace.write | app_scaffold, doc_pdf, doc_pptx, doc_xlsx (t1), app_write_files (t2) | Write files inside the one workspace root | **keep** |
| 10 | infra.read | infra.health (t1) | Health of the configured services | **keep** |
| 11 | infra.write | infra.heal, infra.scale, infra.provision (t3) | Restart/scale configured services; provision cloud resources | **split**. Heal/scale act on locally configured services. Provision creates cloud resources, which do not exist here (decision 10; no provisioner is wired). Suggest `infra.provision` as its own scope, left off the daemon. |
| 12 | learning | learning.propose (t1), learning.log (t0) | Propose a strategy change, read the change log (no effect) | **keep** |
| 13 | learning.apply | learning.apply, learning.rollback (t3) | Apply or roll back a strategy change | **keep** (tier 3, reversible). Possibly merge with `self_improve` (row 27). |
| 14 | memory.read | memory_recall (t0) | Search memory, read-only | **keep** |
| 15 | messaging.email | comm.send_email (t3) | Send an email | **keep in the list** (tier 3). No email backend is wired today. |
| 16 | messaging.whatsapp | whatsapp.send (t3) | Send WhatsApp via WhatsApp Web | **keep** (tier 3; decision 5 covers unconfirmed sends) |
| 17 | mission.create | project_run (t2) | Turn a goal into a new mission (its steps still pass every gate) | **review**. Lets a mission start missions. The gates still apply, but this is a fan-out path. Keep only with a depth or count limit; otherwise trim. |
| 18 | net.fetch | research_synthesize (t1) | Fetch URLs (SSRF-guarded) and summarize | **keep**. Note that this is outbound network at tier 1. |
| 19 | net.listen.local | app_run (t3) | Listen on 127.0.0.1 | **keep** |
| 20 | network | sync.push, sync.pull (t2) | Talk to the one configured sync peer | **rename / split**. "network" is too broad for "the one configured sync peer". Suggest `sync.peer`. |
| 21 | proc.spawn | terminal_exec (t2), code_run, code_fix_loop, app_test, app_run, app_test_bound (t3) | Start processes: allowlisted commands, or model-written code (best-effort isolation, not a sandbox) | **split**. `terminal_exec` (allowlisted git/mkdir, t2) shares a scope with running arbitrary model code (t3). Suggest `proc.spawn` for the allowlisted commands and `code.exec` for code_run, code_fix_loop and app_test. |
| 22 | proc.spawn.admin | terminal_admin (t3) | push, pip install, systemctl, python -m pytest | **keep** (tier 3). Consider leaving it off the daemon until an approver exists. |
| 23 | proc.spawn.read | terminal_read (t1) | Read-only allowlisted commands | **keep** |
| 24 | reflection | self_improve.propose (t0), self_improve.apply, self_improve.revert (t3) | Propose / apply / revert strategy changes | **trim**. apply and revert also need `self_improve`, so `reflection` effectively only gates propose. Merge into one scope or rename to `reflection.propose`. |
| 25 | schedule | scheduling.add/complete/import_ics/check_due (t1), scheduling.list (t0) | Local reminders and to-dos | **keep** |
| 26 | security.scan | security_scan (t1) | Static secret scan in an authorized root (excerpts withheld) | **keep** |
| 27 | self_improve | self_improve.apply, self_improve.revert (t3) | Apply / revert strategy changes | **merge** with `learning.apply` (rows 13 and 24). There are two parallel "apply a strategy change" paths. |
| 28 | smarthome | smarthome.list (t0), smarthome.control (t2), smarthome.secure (t3) | List entities; tier 2 for light/switch/fan/media_player/input_boolean only (decision 4) | **keep**. No hub exists yet (decision 10). |
| 29 | smarthome.secure | smarthome.secure (t3) | Locks, alarms, covers, sirens, scenes, area/device targets | **keep** (tier 3). Consider leaving it off the daemon until a hub and approver exist. |
| 30 | sync | sync.put, sync.apply, sync.push, sync.pull (t2), sync.conflicts (t0) | Write and apply signed synced keys | **keep** |
| 31 | vision | vision.describe_image, vision.describe_video (t0), vision.look (t3) | Use the remote vision API | **keep** (see row 8 about uploading files at tier 0) |
| 32 | voice | voice.say, voice.turn (t1) | Speak text, run one conversation turn | **keep** |

## Summary for the decision

- **Keep:** 22 scopes (rows 1-4, 9, 10, 12-16, 18, 19, 22, 23, 25, 26, 28-32). Rows 13, 22, 29 and 31 come with notes.
- **Trim (off the daemon until the resource exists):** deploy.ssh, plus possibly proc.spawn.admin, smarthome.secure and unbound deploy_local.
- **Split / rename:** fs.read (read vs upload to the vision API), proc.spawn (allowlisted commands vs model code), infra.write (provision), network (sync.peer), optionally desktop.control.
- **Merge:** reflection, self_improve and learning.apply (two strategy-change paths).
- **Review:** mission.create (missions starting missions).

Any change here is a code change to `DAEMON_SCOPES` and the tool specs, and needs its own PR with a Decision section. Not part of this branch.
