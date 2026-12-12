# PR-b6r1 blocker draft PR: read-only checks and the commands to run later

Run 2026-12-12 (~03:45 IST) by the PR-prep agent. Read-only only: no push, no PR created, no branch or worktree changed, no VM touched. Repository `C:\Users\DELL\Downloads\jarvis-h0`. Body file: `D:\jarvis-work\prs\PR-b6r1-blockers-v2.md` (supersedes `PR-b6r1-blockers.md`; UTF-8 without BOM, LF only, 49374 bytes, checked).

## 1. Results of the checks run now

| # | Check | Command | Result | Status |
|---|---|---|---|---|
| 1 | #93 head | `gh pr view 93 --repo adityachandra110806-coder/JARVIS --json headRefOid,headRefName,baseRefName,isDraft,state` | `headRefOid 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575`, head `m1/review-fixes`, base `m1/host-pins`, isDraft true, OPEN | PASS (== 5d5a40d) |
| 2 | origin `m1/review-fixes` | `git ls-remote --heads origin m1/review-fixes`; `git rev-parse origin/m1/review-fixes` | both `5d5a40d0cefe5078ae9a0a7fc9a64cac645be575` | PASS |
| 3 | Blocker head (local) | `git rev-parse b6r1/integration-final` | `9025f8702aa7cf1590f536c656a9194af8593ab7` (tree `4c29bd788bc895db5ce98be2aad9fbd4cc3381b9`) | NOTE: not `6fbec6f` any more (see section 2) |
| 4 | #93 head is an ancestor | `git merge-base --is-ancestor 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575 b6r1/integration-final` | rc=0 | PASS |
| 5 | No merge commits | `git log --merges --oneline 5d5a40d..b6r1/integration-final` | empty; `rev-list --merges --count` = 0 | PASS |
| 6 | Commit count | `git rev-list --count 5d5a40d..b6r1/integration-final` | 33 (= the 30 of `6fbec6f` + `35b4241`, `d9d8215`, `9025f87`) | PASS (PUSH-PLAN Step 7 still expects 30: update it) |
| 7 | Diff scope | `git diff --shortstat 5d5a40d b6r1/integration-final`; `git diff --name-status ...` | 83 files changed, +18345/-447. Paths below. | PASS: every path is b6r1 work |
| 8 | master on origin | `git ls-remote origin refs/heads/master` | `aec1c878fde45c68620283d60f312f44b1f5aeeb` | PASS (unchanged) |
| 9 | Head not yet on origin | `git ls-remote --heads origin b6r1/integration-final` | prints nothing | PASS |
| 10 | Uncommitted AppArmor fix | `git -C D:\jarvis-work\b6r1\final status --short` | ` M deploy/apparmor/jarvis-state`, ` M tests/test_apparmor_profile_static.py` (+1 line each) | OPEN: must be committed, reviewed, and proven before push |
| 11 | `deploy/cp0708/.gitattributes` | `git show b6r1/integration-final:01-CORE-ENGINE/deploy/cp0708/.gitattributes` | does not exist (rc=128); repo `core.autocrlf=true` | FINDING (disclosed in the body; not fixed) |

### Diff paths (`git diff --name-status 5d5a40d b6r1/integration-final`) and their work package

All 83 paths match the WP file lists in the PR body. **Nothing is outside the b6r1 work.**

- WP-A: `M core/safety_binding.py`, `M core/safety.py`, `M tests/_cp0708_service_worker.py`, `A tests/test_safety_layout_v2.py`
- WP-P1: `M core/reconciliation_sweep.py`, `M core/bootstrap.py`, `M tests/test_bootstrap.py`, `A tests/test_preflight_roles.py`, `M tests/test_reconciliation_scheduler.py`, `M tests/test_route_entrypoint.py`
- WP-X: `M security/exec_verify.py`, `M core/route_entrypoint.py`, `M core/f108_supervision.py`, `A tests/test_codex_disabled.py`, `M tests/test_cp13_proposal.py`
- WP-D: `A deploy/cp0708/jarvis-safety-enroll`, `M deploy/cp0708/README.md`, `A tests/test_cp0708_enroll.py`, `A tests/test_cp0708_enroll_linux.py`
- WP-B: `A core/state_protocol.py`, `A core/state_writer.py`, `A deploy/state/jarvis-state-writer.service`, `A deploy/state/jarvis-state-writer.socket`, `A deploy/apparmor/jarvis-state`, `A deploy/apparmor/.gitattributes`, `A deploy/state/.gitattributes`, `A tests/fixtures/state_units/.gitattributes`, `A tests/fixtures/state_units/jarvis-state-writer.service`, `A tests/fixtures/state_units/jarvis-state-writer.socket`, `A tests/test_state_protocol.py`, `A tests/test_state_writer.py`, `A tests/test_state_writer_linux.py`, `A tests/test_apparmor_profile_static.py`
- WP-C: `M security/scope_guard.py`, `M security/protected_state_registry.py`, `A core/state_client.py`, `A core/safety_reader.py`, `M core/mission_runner.py`, `A 01-CORE-ENGINE/conftest.py`, `M jarvis_platform/__main__.py`, `M jarvis_platform/api/server.py`, `M jarvis_platform/daemon/intake.py`, `A jarvis_platform/r1_audit.py`, `M jarvis_platform/report/morning.py`, `M jarvis_platform/sim/harness.py`, `M jarvis_platform/tools/computer.py`, `M jarvis_platform/workspace/approved_repos.py`, `M capabilities/demo_harness.py`, `M capabilities/memory_documents_integration_harness.py`, `A capabilities/tests/test_r1_seam_capabilities.py`, `A tests/_r1_support.py`, `A tests/test_state_client.py`, `A tests/test_safety_reader.py`, `A tests/test_r1_runtime.py`, `A tests/test_r1_constructor_allowlist.py`, `A tests/test_r1_linux.py`, `A tests/platform/test_r1_platform_wiring.py`, `A tests/platform/report/test_report_evidence_rows_integ.py`
- WP-E: `M 02-DOCUMENTATION/03-governance/HARDWARE_RUNBOOK.md`, `M deploy/env/jarvis.env.template`, `A deploy/state/jarvis-state-tripwire`, `A deploy/state/jarvis-state-tripwire.service`, `A deploy/state/jarvis-state-tripwire.timer`, `A deploy/state/jarvis-verify-stopped`, `M deploy/systemd/jarvis-reconciliation-sweep.service`, root `M deploy/systemd/jarvis-platform.service`, root `M deploy/nightshift/{build-sandbox-image.sh, install-docker-in-wsl.sh, jarvis-nightshift.service, lib-nightshift.sh, run-acceptance.sh}`, root `M deploy/wsl/bootstrap-in-wsl.sh`, root `M deploy/wsl/provision-jarvis-kernel.sh`, `M tests/test_deploy_runbook_sync.py`, `A tests/test_sandbox_no_state_mounts.py`, `A tests/test_tripwire.py`, `A tests/test_verify_stopped.py`, `M tests/deploy_nightshift/test_nightshift_host_scripts.py`, `M tests/platform/deploy/test_wsl_deploy_w8_w9.py`, `M tests/platform/ambient/test_ambient_p3.py`, `M tests/platform/deploy/test_enforcement_check_fix.py`
- CLAUDE.md: `M CLAUDE.md` (Council-ruled text, `04a58f5`, `6fbec6f`)
- Proof-driven test fixes: `M tests/test_cp0708_maintenance.py` (`d9d8215`, `9025f87`), plus `test_state_writer.py`, `test_cp0708_enroll_linux.py`, `test_state_writer_linux.py` (already listed above)

(Paths without a leading section are under `01-CORE-ENGINE/`. "root" = repository root.)

Changes since `6fbec6f` (`git diff --stat 6fbec6f b6r1/integration-final`): 4 test files only, +14/-5.

## 2. Problems found

1. **The head is no longer `6fbec6f`.** It is `9025f87` today, and the AppArmor fix will add one more commit (`<APPARMOR-FIX-SHA>`). PUSH-PLAN Step 7 still pins `6fbec6f`, tree `3e922f4e...`, count 30 and the old placeholders. Use the guarded commands in section 3 instead of Step 7's.
2. **AppArmor fix is uncommitted** in `D:\jarvis-work\b6r1\final`. Before the push it must be committed, independently reviewed (`<APPARMOR-REVIEW>`), pass the diagnostic enforce retest and the formal Clone A proof, and the Linux full run must cover the final tip.
3. **Contract r2.9 is not written yet** (the file still says revision 2.8). The body uses `<CONTRACT-REV-FINAL>`.
4. **Tree equality with the reviewed `e0be1c6` no longer holds.** REVIEW-INTEGRATED covers `6fbec6f`; REVIEW-CLONEA-CANDIDATE covers `9025f87`; the AppArmor commit needs its own review. The body says so.
5. **Windows full suite was not re-run** after `6fbec6f` (test-only commits + profile lines). Disclosed in the body.
6. **Finding: `deploy/cp0708/` has no LF `.gitattributes` rule** while the repository has `core.autocrlf=true` (Clone A run 2). Disclosed as an open item.
7. **The Decision section** is now exactly the owner-approved line (Decision 54(b)). The longer Council 8f template text moved to the section "Scope, authority and conditions" just above it. If the Council or Javed wants the 8f text inside the Decision section itself, move it back under the heading, keeping the approved line last.
8. The old body's D-A2 said `test_cp0708_maintenance.py` is not edited. The v2 body corrects this: WP-A did not edit it, but the test-only proof fixes `d9d8215` and `9025f87` did.

## 3. Commands to run later (only when every placeholder is filled)

Placeholders that must all be filled: `<FINAL-TIP-SHA>`, `<APPARMOR-FIX-SHA>`, `<APPARMOR-FINAL-RULES>`, `<APPARMOR-REVIEW>`, `<CONTRACT-REV-FINAL>`, `<LINUX-FULL-FINAL>`, `<DIAG-REHEARSAL>`, `<CLONE-A-RESULT>`, `<CLONE-B-V9-RESULT>`.

```powershell
$repo = 'C:\Users\DELL\Downloads\jarvis-h0'
$body = 'D:\jarvis-work\prs\PR-b6r1-blockers-v2.md'
$finalTip = '<FINAL-TIP-SHA>'   # the full 40-hex SHA of the reviewed + proven tip
git -C $repo fetch origin
# Head and base identity
git -C $repo rev-parse b6r1/integration-final                       # must equal $finalTip
gh pr view 93 --repo adityachandra110806-coder/JARVIS --json headRefOid   # must be 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575
git -C $repo rev-parse origin/m1/review-fixes                       # 5d5a40d0cefe5078ae9a0a7fc9a64cac645be575
git -C $repo merge-base --is-ancestor origin/m1/review-fixes b6r1/integration-final; "rc=$LASTEXITCODE"   # must be 0
git -C $repo log --merges --oneline origin/m1/review-fixes..b6r1/integration-final                       # must print nothing
git -C $repo rev-list --count origin/m1/review-fixes..b6r1/integration-final                             # 34 expected (33 + the AppArmor commit); explain any other number
git -C $repo diff --name-only 9025f8702aa7cf1590f536c656a9194af8593ab7 b6r1/integration-final            # only deploy/apparmor/jarvis-state + tests/test_apparmor_profile_static.py (+ contract-ruled files, if any)
git -C $repo ls-remote --heads origin b6r1/integration-final        # must print nothing
git -C $repo ls-remote origin refs/heads/master                     # must be aec1c878fde45c68620283d60f312f44b1f5aeeb
# Body: no placeholder left (must print nothing)
Select-String -Path $body -Pattern '<FINAL-TIP-SHA>|<APPARMOR-FIX-SHA>|<APPARMOR-FINAL-RULES>|<APPARMOR-REVIEW>|<CONTRACT-REV-FINAL>|<LINUX-FULL-FINAL>|<DIAG-REHEARSAL>|<CLONE-A-RESULT>|<CLONE-B-V9-RESULT>|<LINUX-FULL-6fbec6f>'
# Body: required texts present (each must print True)
$t = [IO.File]::ReadAllText($body)
$t.Contains('Decided by: Aditya (owner) 2026-12-11/12: build and propose under Decisions 47-53 (incl. Decision 53 AI-attested custody for the VM proofs). Second-person check: pending (Javed).')
$t.Contains('custody: AI-attested, not independent (owner overrule of CQ-10, Decision 53)')
$t.EndsWith("https://claude.ai/code/session_019qUH42WPkuJduC1azDgBY6`n")
# Body: UTF-8 without BOM, LF only, under GitHub's 65536-character limit (must print False False True)
$bytes = [IO.File]::ReadAllBytes($body); ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF); ($bytes -contains 13); ($t.Length -lt 65536)

# --- only after every check above passes ---
git -C $repo push -u origin b6r1/integration-final
gh pr create --repo adityachandra110806-coder/JARVIS --draft --base m1/review-fixes --head b6r1/integration-final --title "B6 enrollment + F-093/F-094 R1 remedy, P1 sweep preflight, Codex-disabled mode (DRAFT, stacked on #93)" --body-file $body
gh pr list --repo adityachandra110806-coder/JARVIS --head b6r1/integration-final --json number,isDraft,baseRefName,headRefName,headRefOid
# expect isDraft=true, base m1/review-fixes, head b6r1/integration-final, headRefOid = $finalTip
git -C $repo ls-remote origin refs/heads/master                     # must still be aec1c878fde45c68620283d60f312f44b1f5aeeb
```

Rules: no `--force`, no merge, never master, keep draft. Afterwards record the PR number in LOGBOOK-M1 and sync the records per the records-branch rule.
