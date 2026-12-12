# REVIEW-D (PARTIAL) - WP-D jarvis-safety-enroll

Reviewer: independent read-only reviewer (Claude Opus 5.5). Date: 2026-12-11.
Diff: `f2a18966c024b570c1cad49d2e2c3e44b9e9192e..e62e78f` (branch b6r1/d-enroll), single commit e62e78f.
Status: **PARTIAL.** The lead told me to stop early because credits were running out. I read all of
`deploy/cp0708/jarvis-safety-enroll` (1723 lines) against CONTRACT-B6-R1 r2.1 sections 4.1-4.9, plus the helper's
`_load_installed_core`/`assert_flag`. I did NOT reach the tests, the README, or the cross-checks listed under "Not reached".

## VERDICT (provisional): PASS-WITH-FIXES

I found no safety weakening in the script. Two exit-code classification defects go against 4.3/4.6
("post-commit live-verification failure" must be exit 4). No path writes HALT. No path lets a
non-root identity enroll.

Line numbers below refer to `01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` at e62e78f.

## Findings

### F-1 MEDIUM (BLOCKING): step 13 verify-child exceptions in `commit` exit 3, not 4
- Where: `:102` (`FATAL_CHILD_STAGES = {"post_commit_check","halt_recheck"}`), `:1330-1338` (`_interrupted`), `:1572`
  (`_run_step(ctx, "13 verify", _verify_before)`).
- What happens: if verify child #1 or #2 raises (for example `require_reader()` fails at stage `identity`, `KillSwitch`
  raises at stage `killswitch`, `load_binding` mismatch at stage `binding`, or `CapInh != 0` at stage `privilege_drop`),
  `ChildFailed.stage` is not in the fatal set. `_detect` then returns S5, and the run ends
  `INTERRUPTED ... state S5` with exit 3 ("re-run the same command"). Contract 4.3/4.6 step 13: a post-commit
  live-verification failure is exit 4 STOP. Only the non-exception path (`_verify_children` problems, `:1433-1434`) is
  correctly STOP. `cmd_verify` gets this right (`:1626-1629`), so the two subcommands also disagree.
- Fix: in `cmd_commit`, replace `_run_step(ctx, "13 verify", _verify_before)` with
  ```python
  ctx.step_time("13 verify")
  try:
      _verify_before(ctx)
  except Outcome:
      raise
  except Exception as exc:
      raise Stop(f"post-commit live verification failed at step 13 ({_why(exc)})") from None
  ```
  Then add a test that injects a ChildFailed from the reader child (stage `identity`) and asserts exit 4.

### F-2 LOW-MEDIUM (BLOCKING unless the contract/Council accepts exit 3): post-commit read-back failures exit 3
- Where: `_child_p1` stage `read_back` `:975-977`; `_child_active` stage `read_back` `:1031-1033`; stage `after_commit`
  `:968`/`:1021`. None of these is in `FATAL_CHILD_STAGES` (`:102`).
- Contract 4.6 step 10: "a post-commit failure → exit 4". A read-back disagreement after the commit has been
  confirmed is a post-commit verification failure. Today it maps to exit 3 whenever `_detect` recognizes S3/S5.
  (A SIGKILL after the commit leaves no JSON, so the stage is `unknown`, and exit 3 by fresh state read is
  defensible as crash/resume. An *in-child reported* read-back mismatch is not a crash.)
- Fix: add `"read_back"` to the fatal set for steps 10 and 12. Either key on `(step, stage)`, or have the children
  raise a dedicated stage name such as `post_commit_read_back` and add that name to `FATAL_CHILD_STAGES`.
  Leave `after_commit` (the test interruption seam) non-fatal only if D-T23 explicitly expects exit 3 there.
  Confirm against D-T23 (not reached).

### F-3 LOW (non-blocking, spec clarification): `verify` re-runs B0 and will STOP once the state writer is enabled
- Where: `_final_inventory` `:1471-1473`, called by `cmd_verify` `:1630`.
- Contract 4.8 says "14 (read-only parts)". B0 is read-only, so this is arguably compliant. Problem: after Stage 5c
  enables `jarvis-state-writer.socket`, or any jarvis-state process runs, `verify` exits 4 ("B0 finding at the final
  inventory") on a correctly enrolled host. Verify child #1 also requires `sources == [halt_file]`, so `verify` fails
  after the clone-B HALT removal too.
- Fix: decide in the runbook/contract whether `verify` is a pre-5c-only check. If so, document it in the README and
  Stage 5b. If not, skip the B0 portion in `verify`.

### F-4 INFO: D-1 extra read after `PRAGMA journal_mode=WAL` (`_open_wal`, `:811-822`): safe, no weakening
- Council APPROVED D-1 (`COUNCIL-b6r1-d1-sidecar-r1-RULING.md`). My independent assessment agrees:
  - The read runs on a connection whose DB-file identity has already passed `_verify_open(..., {}, before)` at the
    open boundary (`:777`), with `trusted_schema=OFF` (`:778`).
  - It changes no DB bytes. Its only on-disk effect is creating/initializing `-wal`/`-shm`, which the transaction
    would do anyway. Both are then checked by the contract's own pre-transaction `_trip_sidecars(..., {})` +
    `_verify_open(info, sc, before)` (`:962-963`, `:1015-1016`) before any write.
  - Step 10 also adds `count != 0` → refuse (`:821-822`), which is stricter. In step 12 the schema parse adds no
    surface beyond what `_transition` would parse.
  - Without the read, the specified live check cannot run, so this is the minimum change and not a substituted
    weaker check.
  - Residual: a planted same-uid (jarvis-state) `-wal` would be read before the sidecar check. That risk is inherent to
    the design (the transaction reads it too), not introduced by D-1, and B0 (`:1566`) mitigates it.

### F-5 INFO (no action): checks that passed
1. **Root-only:** `getresuid/getresgid == (0,0,0)` (`:195-203`) runs before anything else (`main` `:1692`). The anchor flock
   is a dup of the pinned anchor fd (`:280-294`). The lock fd is closed in children (`:853-854`); because flock is per open
   file description, the parent keeps the lock. Nothing invokes the command except root.
2. **Privilege drop order** (`:853-859`): closerange 3..w and w+1..MAX, then `setgroups([G])` or `[reader_gid, stateread_gid]`,
   then `setresgid`, `setresuid`, `chdir("/")`, `CapInh == 0`. After the drop, `require_daemon`/`require_reader` run
   (`:861-864`), and the child always ends in `os._exit` (`:876`). `suid_dumpable != 1` and `ptrace_scope >= 1` are
   refused/required (`:483-497`).
3. **HALT:** no create/remove/rename anywhere in the script. HALT plus RESTART_BLOCK are re-checked before connect (`:1005-1007`)
   and after the ACTIVE commit (`:1026-1028`, mapped to STOP `:1332-1333`). HALT identity and SHA-256 are compared to the C4
   snapshot at step 14 (`:1451-1456`). `_detect` requires a verified HALT (`:1130`).
4. **Helper:** one O_NOFOLLOW fd with dev/ino match (`:236-245`). The hash is computed over those same bytes in memory
   and exactly those bytes are compiled and executed (`:255-261`), so there is no TOCTOU between hash and exec.
   Executable-path checks (`:217-233`) cover the interpreter realpath, systemctl, the script, the helper (nlink 1) and the
   cp0708 ancestors. `core/` and the sources get ownership checks in the helper `_load_installed_core` and ACL checks in
   `_require_app_acl_free` (`:264-277`).
5. **Refusals:**
   - C7 legacy names (`:467-476`).
   - C8 processes, units, halt-alert@, cron/linger/atjobs, and W21 interlock files plus drop-ins (`:532-649`).
   - C6 env file: root:root 0644, no symlink, size cap, strict exact lines, continuation refused (`:420-459`). I checked
     systemd comment-continuation semantics and found no bypass.
   - C5 state dir (`:407-417`). C3 accounts parsed from the files and cross-checked against NSS (`:339-394`).
6. **States:** S0-S5 come from disk only (`:1125-1183`). Foreign entries, `-journal` (hot journal), witness tmp, manifest
   tmp, `-shm` without `-wal`, and wrong policy all go to X and exit 4. Every step is entered only from its state, and
   any unexpected state afterwards → STOP (`:1563-1570`). `_as_daemon` is never called while the parent holds a pinned
   directory (`:1144-1166`).
7. **SQLite:** `{}` at the open boundary, sidecar checks afterwards, and `conn.close()` in `finally` (`:973-974`, `:1029-1030`).
   The probe uses `ro`/`ro&immutable=1` per kernel rule and checks that identities are unchanged (`:785-808`).
8. **Evidence:** stdout only, no on-host file. Required: `--custodian-confirmation-sha256`; `"acknowledgement":"operator-attested"`
   and `"custody":"attested-not-verified"` are present (`:1494-1531`, `:1315-1327`). Prepare prints the manifest and INTENT
   before publishing (`:1246-1259`), so a broken stdout prevents the publish.
9. **Manifest:** comes from `binding.manifest_bytes(protocol=2, ...)` (`:1240-1241`). The store is pinned with
   `STORE_MODE_V2` + `SELF_BIND` (`:679-682`). Post-publish `load_binding` equality is checked (`:1262-1272`).

## Not reached (must be completed by a follow-up reviewer)
- (9) tests: `tests/test_cp0708_enroll.py` (1403 lines) and `tests/test_cp0708_enroll_linux.py` (335 lines). Not yet
  checked: the mapping to D-T1..D-T28, the D-T23 interruption expectations (affects F-2), and that the Linux/root tests
  never touch `/etc/jarvis`.
- `deploy/cp0708/README.md` diff, and the 8.3 Stage 5b text alignment.
- RESULT-D D-2..D-14 deviations (only D-1 was assessed).
- Cross-check against Council Q1-Q7, contract-r1 CQ-10 wording, and design review F1-F13 (checked only implicitly via
  contract section 4).
- Kernel internals relied on (`Directory.regular` nlink, `_trip_sidecars` acceptance of pre-existing sidecars on
  S2 resume, `writable`).
- Contract sections 0, 1.1-1.2, 2 W19, 6 WP-D PASS criteria text, 7.2 A3-A13.

## Summary
Path: D:\jarvis-work\b6r1\REVIEW-D.md
Verdict: PASS-WITH-FIXES (PARTIAL review)
BLOCKING: F-1 (step 13 child exception → exit 3 instead of 4); F-2 (post-commit read-back → exit 3, unless D-T23/contract
accepts). Tests are unreviewed, so the verdict cannot become final until they are reviewed.
