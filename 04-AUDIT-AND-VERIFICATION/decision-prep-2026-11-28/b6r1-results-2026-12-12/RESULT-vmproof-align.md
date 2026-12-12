# RESULT-vmproof-align: B6/R1 VM proof kit aligned to the built code (2026-12-11, Opus)

**Status: DONE (kit edited, dry runs only).** No VM was started, cloned or modified. No repo worktree was edited: the code was read with `git show` only. Only files under `D:\jarvis-work\b6r1\vmproof\` were edited. The original folder is backed up at `D:\jarvis-work\b6r1\vmproof-v1-backup` (created before any edit).

## What the kit was checked against

- **Contract:** `CONTRACT-B6-R1.md` r2.3 (15:55:12, sha256 3b6d7aec...0c130e).
- **Council ruling:** `COUNCIL-b6r1-verify-a27-r1-RULING.md` N-1 (A27).
- **Built branches:**
  - a-layout-v2 5b491b0
  - p1-sweep-preflight 2613c27
  - codex-disabled 0c860ff
  - d-enroll e62e78f
  - b-state-writer a7ffec2
- **Pending packages:**
  - **WP-C** (`b6r1/c-client` f94f0ac, partial): no `state_client.py`, `safety_reader.py` or `test_r1_linux.py` yet.
  - **WP-E**: not built. The `b6r1/e-ops-runbook` branch is old M1 work.

## Changes

1. **Prepare output parsing (A-05, real bug).** Real `prepare` prints `key=value` lines with `intent=<JSON>`. The v1 drivers looked for a bare INTENT JSON line, so both real runs would have thrown at A8.
   - `Get-PrepareFacts` moved to `lib\B6R1-Common.ps1` and was rewritten with full cross-checks. Both hashes are sha256(JSON+LF). The intent is rebuilt from the printed fields, and the manifest must be protocol 2 with a reader_uid.
   - A synthetic sample passes; a tampered sample is refused.
2. **A27 (Council N-1).**
   - `verify` must exit 4.
   - The identical `commit` re-run must exit 1 with the prefix `REFUSED: B0 writer/activation-route inventory:` and name `jarvis-state-writer.socket`.
   - Any `process <pid>` findings, including the writer PID, are recorded.
   - "Nothing written" is shown by g08 snapshots a27pre/a27post and a compare. The g08 compare label is now `UNCHANGED-<a>-<b>`.
   - `-ReviewedEnrollSha256` stays a required parameter (the WP-D N-3 relabel will change the hash).
3. **Heartbeat (A-08).** `hbstate.py` was rewritten for the exact row `resource_state['recovery_sweep_heartbeat']` in `jarvis_recovery_claims.db`. It opens the database read-only and calls the real `_heartbeat_admissible`.
   - V9-5 now checks the generation (a fresh row is 0, an existing row is +1), `last_swept_at` within the pass window ±5 s, and admissible true.
   - A20b and V9-6 compare the heartbeat row only. v1 compared whole files, which would have differed anyway.
4. **Writer journal (A-11).** The writer logs no accepted SWEEP_PASS or TRIP line, only REFUSAL, INTERNAL, STARTUP-REFUSED and FATAL.
   - A20b-admission, V9-5-journal and A27-journal are now **UNVERIFIED**. Their substitute checks are: no REFUSAL/INTERNAL/FATAL line, `swept:true`, and `updated_by jarvis-peer:proof`.
5. **Raw SWEEP_PASS shell probes (A20b, V9-6).** These are independent of the WP-C client, using the exact args from `state_protocol.py`:314.
6. **V9-7 (A-10).** `LEDGER_LOOKUP` now uses MissionRunner's own key: `step_id_for` + `step_payload`, built by a new `helpers.py ledger_args`.
7. **A7.** Added `-s` per the r2.2 contract command, plus a commit/Python/SQLite version record.
   - PASS now requires no failure or error, and the named LR tests must be PASSED: D-T17, D-T22, the sidecar facts test, real enrollment, D-T23, the hot-journal case, B-T5 and B-T24.
   - Skips that happen by design as root are listed in `A7-skipped.txt`.
8. **A1 (g01).** Contract 8.1(a) puts `! { ...; }` inside `[[ ]]`, which is invalid bash. The kit runs the equivalent predicate as deviation D-K1 and records `bash -n` of the verbatim fragment.
9. **Other check updates.**
   - A2: added an env check against WP-D's rule (only the two exact JARVIS_DATA/JARVIS_STATE lines, file root:root 0644).
   - A8: the manifest check now includes mount_policy, and RESTART_BLOCK must be 644.
   - A20: exact jget checks for role, `checks.workspace_writable` and swept.
10. **Clone B HP record check, now stricter.**
    - The default record is `hp-records\HP-AUTH-B6R1-V9-261212.txt`, and the record must sit in that folder.
    - It must start with its id line, name the clone as a whole word, cite Decision 50, and carry the owner `Approved:` line.
    - A real run needs `-CloneName jarvis-b6r1-v9-261212`.
11. **Housekeeping.** Fixed the literal `{0:...}` in the RESULTS.md header. Updated the revision labels and comments.
12. **README.** New header and a full **Assumption resolution** table (A-01 to A-25, with file:line evidence). Findings F-ALIGN-1 to 8 and the safety re-check were added; the v1 table is kept, renamed.

## Resolved / pending summary

| Status | IDs |
|---|---|
| RESOLVED (code-cited) | A-05 (was wrong, fixed), A-06 flags, A-08, A-09, A-10, A-11 (negative: no acceptance lines), A-13, A-14, A-18, A-20, A-21 raw framing, A-25 (read-through) |
| KEPT (operational) | A-01, A-02, A-12, A-17, A-19, A-23, A-24 |
| PENDING-WP-C | A-07 (StateClient constructor), A-21 SafetyReader, A4/A19b/A19h blocker texts, test_r1_linux.py for A7, V9-7 ordering risk (F-ALIGN-7), A17 doubled HALT detail (F-ALIGN-8) |
| PENDING-WP-E | A-03 (Stage 2 runbook text; plus D-K1), A-04 unit text, A-15 verify-stopped, A-16 tripwire, A-22 env template |
| OPEN-CONTRACT | F-ALIGN-3: no writer journal line for an accepted SWEEP_PASS or TRIP. Council N-1 still requires "journal records TRIP from uid jarvis". F-ALIGN-4: 8.1(a) bash syntax. Wording: F-ALIGN-5 (generation 0 on the first pass), F-ALIGN-6 (skips in A7) |

## Safety properties (kept)

- Forbidden VM names and the clone-name patterns are unchanged.
- Clone A HALT lint PASS on 24 files, and the V9 release files are still refused on Clone A.
- HALT is removed only by `v9-03-release.sh`, under its EXIT/HUP/INT/TERM trap. The controller `ls -ln` re-check and `v9-reassert.sh` are unchanged.
- The HP record check is stricter (see change 10). The custodian wait is unchanged.
- Guest files are LF with no BOM (checked; none contain CR or a BOM). The Python helpers AST-parse OK.

## Dry runs (no VBoxManage, ssh or scp call made)

- `Invoke-B6R1-CloneA.ps1 -DryRun`: completed. HALT lint PASS (24 files); CQ-11 5/5 wheels match lock 45430f1; FAIL count 0. It was re-run after the A27 change.
- `Invoke-B6R1-CloneB-V9.ps1 -DryRun -CloneName jarvis-b6r1-v9-261212`: completed. HP-record-names-clone=True; the HALT lint passes outside the release script.
- Same with the default name (today's date, 261211): HP-record-names-clone=False. The run logs "a real run REFUSES here", which is the expected behaviour.
- Run folders: jarvis-b6r1-a-261211-20261211T103744Z-dryrun, jarvis-b6r1-a-261211-20261211T104043Z-dryrun, jarvis-b6r1-v9-261211-20261211T103807Z-dryrun, jarvis-b6r1-v9-261212-20261211T103755Z-dryrun

## Syntax read-through (no bash on host)

All guest scripts were read. The kit's own scripts showed no syntax problem. The only parse error found is in the contract's 8.1(a) fragment; the kit handles it with D-K1 and records `bash -n` of it on the clone.
## Round 2 (REVIEW-INTEGRATED.md, integrated commit c5799d9 = b6r1/integration), 2026-12-11

The changed files were backed up first to `D:\jarvis-work\b6r1\vmproof-r1-backup`; the backup excludes the run folders. No VM action was taken and no repo was edited; the code was read with `git show c5799d9:...`. Guest files are LF with no BOM, and the Python helpers AST-parse OK.

| Item | Fix | Code evidence (c5799d9) |
|---|---|---|
| K-1 | `helpers.py reader` now uses `core.safety_reader.switch_for_environment()` for the reader and for the after-status call. In R1 this is a deferred `SafetyReader(StateClient.from_environment(), ..., _defer_status=True)`, so construction does not latch and A26 sees `["halt_file"]` | `core/safety_reader.py`:411-430 |
| K-2 | `helpers.py sweep_client` now uses `StateClient.from_environment().sweep_pass(report_sha256=...)`, so A20b-shell-peer and V9-6-shell can reach ERR_SWEEP_PEER. It also prints its pid and uid for the journal checks | `core/state_client.py`:410-418, 469 |
| K-3 | V9-7 now expects `"refused": "F108_NOT_AVAILABLE_IN_R1"` and the same `code`, `dispatched false`, no ledger row and no audit row. It also checks that the V9-4 preflight printed `codex dispatch: DISABLED ...`. **Contract 7.3 V9-7 still says CODEX_DISABLED and needs the matching amendment** | `core/f108_supervision.py`:285-293 (R1 refusal before the Codex-disabled check; contract 5.2, C-T15) |
| K-4 | These are now real full-line regex checks on `journalctl -o cat` (new `lib.sh wj_since`); the substitute checks are kept as extras. Details below the table | `core/state_writer.py`:731-744, 902-917; RESULT-B "Journal formats" |
| R-2 / X-T1-linux | g07 (A7, root) now also runs `tests/test_codex_disabled.py`. `test_x_t1_disabled_preflight_real_systemctl_binding_linux` must be PASSED | `tests/test_codex_disabled.py`:147-149 |
| README | A-07, A-10, A-11 and A-21 rows rewritten. F-ALIGN-3 is closed, F-ALIGN-7 confirmed and F-ALIGN-8 settled. The header is relabelled and a "Round 2" section added | n/a |

The K-4 journal checks:
- **A20b-journal-admission:** exactly one `STATE-WRITER-SWEEP` line. It must match in full for the transient-unit peer pid: `swept=false refused=HALTED heartbeat_at=-`.
- **A20b-journal-shell:** the shell pids have no SWEEP line, only a full-match `STATE-WRITER-REFUSAL code=ERR_SWEEP_PEER verb=SWEEP_PASS`.
- **V9-5-journal:** exactly one SWEEP line, a full match with `peer_uid=<jarvis>`, `peer_pid=<sweep ExecMainPID>`, the exact cgroup, `swept=true` and `refused=-`. The journal `heartbeat_at` must equal the stored `last_swept_at`.
- **A27-journal:** exactly one full-match `STATE-WRITER-TRIP` line with `peer_uid=<jarvis>`, `code=TRIPPED`, `reason_len=8` and `reason_sha256=sha256("vm proof")`.

The README run commands now use `-Commit c5799d941aa37ba01144e741fd4ec66652adcfd9` and `-ReviewedEnrollSha256 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1`. Clone B also needs `-CloneName jarvis-b6r1-v9-261212`. `-ReviewedEnrollSha256` stays a required parameter with no default.

**Dry runs (round 2):**
- Clone A `-DryRun`: completed. HALT lint PASS on 24 files; FAIL count 0.
- Clone B `-DryRun -CloneName jarvis-b6r1-v9-261212`: completed. HP-record-names-clone=True; the HALT lint passes outside the release script; FAIL count 0.

All safety properties are unchanged: the forbidden VM names, HALT never touched on Clone A, HALT removed only by `v9-03-release.sh` under its trap, the controller re-check and `v9-reassert.sh`, the strict HP record check, and the custodian step.

**Still open for the lead:**
- The contract 7.3 V9-7 amendment (K-3).
- E-1 (the full hermetic suite at c5799d9) is review evidence, not a kit item, and was not done here.