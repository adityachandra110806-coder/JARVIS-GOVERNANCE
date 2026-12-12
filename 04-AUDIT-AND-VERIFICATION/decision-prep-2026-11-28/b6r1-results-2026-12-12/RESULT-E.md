# RESULT-E: WP-E `b6r1/e-ops-runbook` (ops + runbook): BUILT, Windows hermetic green on affected files; nothing run on Linux/VM

Date: 2026-12-11. Contract: `D:\jarvis-work\blockers\CONTRACT-B6-R1.md` r2.3 (+ Council N-2 text that r2.4 adopts).
Worktree `D:\jarvis-work\b6r1\e`; branch `b6r1/e-ops-runbook` from `m1/review-fixes` @ `9a3908e` (as instructed).
Nothing pushed, nothing merged, master untouched.

## Commits
1. `af11832` deploy/state: import WP-B writer units byte-identical (**drop when stacking**: same blobs as
   `b6r1/b-state-writer` a7ffec2/dd17309 and `b6r1/c-client`; this base lacks WP-B and the sync test needs the files).
2. `a96a6b8` WP-E main commit (all items below).
3. `9092207` REVIEW-E (PASS-WITH-FIXES) fixes: M-1, M-2, M-3, L-1, L-2, L-5, I-1, I-2, I-3, I-5, I-7 (details in the section 'REVIEW-E fixes' below).

## Done (by contract item)
- **8.1 Stage 2**: (a) jarvis group predicate, **written as valid bash** (deviation D-E1 below); (b) jarvis-state
  account block verbatim; (c) `sudo -l -U jarvis-state`; (d) store `root:jarvis-state 1771` + emptiness STOP,
  `/srv/jarvis/state` 0710, `/srv/jarvis/backups-protected` 0700; (e) stat checks + `/srv/jarvis/state` in ACL list;
  (f) non-mutating HALT write check for both accounts; (g) ptrace_scope gate. Also updated the Stage 2 layout table and
  the "store must be exactly" sentence to layout v2 (consistency; D-E2).
- **8.2 Stage 5**: DEPLOY-SYNC block + `deploy/env/jarvis.env.template` verbatim; `JARVIS_SAFETY_DB` line kept; R1
  paragraph after the store paragraph; Stage 9 "Known gaps" CODEX/SYSTEMCTL bullet deleted. Added: REVIEW-X F-4 note
  (`executable_identity_bound=True`/`FD_BOUND` with `codex=DISABLED` = systemctl bound, Codex disabled; enforcement_check
  consumers), and WP-D's strict jarvis.env rule (RESULT-D notes 4/5).
- **8.3 Stage 5b**: replaced verbatim; additions: exact invocation (`sudo /usr/bin/python3 -I <fixed path>`), no
  interlock before enrollment, Step 0 hash only from the review record (RESULT-D note 1), and the **Council
  COUNCIL-b6r1-verify-a27-r1 N-2 exact sentence** after Step 4's expected result.
- **8.4 Stage 5c**: text verbatim + writer journal lines/startup requirements (RESULT-B) + accepted TRIP/SWEEP_PASS
  journal note (WP-B adding; marked) + install of tripwire units (not enabled) + verify-stopped/tripwire description;
  four DEPLOY-SYNC blocks: writer socket/service (WP-B files, unchanged), tripwire service/timer (new).
- **8.5 Stage 6**: PASS paragraph, pre-5b/5c expectation, run-as line, F-093 STOP box per contract. "Current preflight
  cannot meet this condition" sentence replaced with "UNVERIFIED until clone A A17" (D-E3).
- **8.6 Stage 9**: unit of record (root file and runbook block identical): After/Wants writer socket; comment per
  contract; ReadWritePaths = the COUNCIL-m1-hostfix-r1 R1 line
  `/srv/jarvis/app/workspace /srv/jarvis/data /srv/jarvis/backups /var/lib/jarvis-interlock /srv/jarvis-repos`;
  "What changed" note. The 4 exact-line assertions updated (+ the same line in `tests/deploy_nightshift/test_nightshift_host_scripts.py`).
- **8.7 Stage 9b**: Wants/After lines (unit + runbook); STOP box; HALT paragraph. Plus the stale comment fix from
  REVIEW-P1 note 4 ("the sweep preflight role (F-094/P1, Decision 48) does not require a writable workspace").
- **8.8 Stage 12**: inhibit loop covers writer socket+service; stop order timer, platform, sweep, writer socket, writer
  service; writer ControlGroup captured before stop (default `/system.slice/jarvis-state-writer.service` when empty);
  `pgrep -u jarvis-state`; `jarvis-verify-stopped`. Protected-state backup as a **separate root block** (D-E4) into
  `/srv/jarvis/backups-protected/<utc>/` with owner/mode/SHA-256 list to archive off-host. Instruction (4) = **Council
  N-2 exact text**. B6 "Not covered" box rewritten for R1.
- **8.9 Stage 13**: R1-1..R1-7 paragraph verbatim. **8.10 Stage 15**: list replaced verbatim.
- **Night Shift**: unit drops `/srv/jarvis/safety` (comment updated); `ns_jarvis_no_extra_groups` accepts exactly
  `{gid}` or `{gid, jarvis-stateread}`; 3 caller labels "in no extra group except jarvis-stateread". OWNER-CHECKLIST:
  no change needed (Stage 5b STOP line stays, F13).
- **WSL** provision/bootstrap: jarvis-state + jarvis-stateread (+ membership, linger, sudo checks), store 1771,
  state 0710, ptrace_scope reported (warn, never changed), HALT checks now non-mutating for both accounts (R-6
  spirit; the old `rm -f HALT` attempts are gone). Not run.
- **New scripts** (engine `deploy/state/`, LF via WP-B's `.gitattributes`): `jarvis-verify-stopped <unit> <cgroup>`
  and `jarvis-state-tripwire`, plus `jarvis-state-tripwire.service`/`.timer`. All roots parameterized (HALT, /proc,
  cgroup root, AppArmor-enabled file, cursor, journal socket/input). Both one-way; never remove HALT. UNVERIFIED until A22/A23.

## Deviations (please review)
- **D-E1 (F-ALIGN-4 / proof kit D-K1)**: contract 8.1(a) `! { ...; }` inside `[[ ]]` does not parse. Runbook Stage 2
  (and bootstrap-in-wsl.sh) use: `jarvis_groups=$(id -G jarvis)`, `stateread_gid=$(getent group jarvis-stateread | cut -d: -f3 || true)`,
  and inside `[[ ]]`: `( "$jarvis_groups" != "$gid" && "$jarvis_groups" != "$gid $stateread_gid" ) ||`. Same meaning.
- **D-E2**: Stage 2 table rows / "must be exactly" sentence updated to layout v2 (contract said keep other lines; they would be false).
- **D-E3**: Stage 6 "Current preflight cannot meet this condition under this layout" -> "Under the R1 layout this PASS shape is UNVERIFIED until the clone A proof (step A17)".
- **D-E4**: contract 8.8(3) says `jarvis-backup` copies state/safety as root. `jarvis-backup` runs as jarvis and reads
  `data/jarvis_audit.db`; I left it unchanged (it STOPs on an R1 host: audit pair missing — documented) and added a
  separate root block for state+safety. **Open item: an R1 data-only jarvis-backup variant is not written.**
- **D-E5 tripwire details** (contract leaves open): exit 1 on alert (unit shows failed), alert also on unreadable
  journal / unparsable line (fail closed); non-security jarvis-state denials (e.g. plain read) print
  `JARVIS-TRIPWIRE-NOTE` without HALT; allowlist = getattr + "disconnected path" + name `/dev/null`|`dev/null`|`pipe:[n]`|`socket:[n]`;
  extra flags `--since-boot` (so A23's `--dry-run --assume-halt-absent` can see the denial after the real run advanced
  the cursor) and `--journal-input FILE` (tests). Reads `journalctl -k -o json` (kernel transport only; journald-side
  suppression not covered — disclosed). Tripwire unit: root, ProtectSystem=strict + ReadWritePaths=/etc/jarvis,
  StateDirectory=jarvis-tripwire 0700.
- **D-E6 verify-stopped**: malformed ControlGroup (not absolute, `..`, not ending `/<unit>`) = unverifiable -> HALT + exit 1;
  usage error exit 2 writes nothing; also sends the line to journald's native socket (best effort) besides stdout/stderr.
- **D-E7 sync test**: deploy/state units are whole-file mirrors (no extraction header; they are install sources);
  `MIRROR_DIRS` unchanged; new exact-file-set test for `deploy/state`; unit-module test limited to header mirrors;
  one assertion skips while `core/state_writer.py` (WP-B) is absent on this branch.
- **D-E8 E-T3**: sweep unit diff = two ordering lines + the REVIEW-P1 comment (lead instruction), pinned by directive list.

## WP-C-CONFIRM list (non-CLAUDE files; HTML comments in the runbook)
1. Stage 5 R1 paragraph: startup refusals for JARVIS_STATE inside/overlap rules.
2. Stage 6 PASS paragraph: exact R1 preflight output via SAFETY_STATUS.
3. Stage 6: blocker wording `state writer unavailable: <code>`.
4. Stage 13 R1-1/R1-2/R1-7 blocker/result wording.
The WP-B-CONFIRM item is RESOLVED (REVIEW-E M-3): Stage 5c now carries the exact STATE-WRITER-TRIP / STATE-WRITER-SWEEP formats (WP-B 33f5bf2). REVIEW-E spot-checked the four WP-C items against b6r1/c-client as consistent; re-check on the integrated commit (item 1: C requires the DBs *directly* inside JARVIS_STATE).

## Text for others (not edited by me)
- **deploy/cp0708/README.md (WP-D owns)** — add verbatim (Council N-2): "Run `verify` before Stage 5c, with verified
  HALT asserted and all C8 (B0) conditions satisfied. After writer activation, use this check only in the authorized
  offline Stage 12 restore procedure."
- **CLAUDE.md (Council ruling needed)**, suggested: in "Environment" add `JARVIS_STATE` (R1: presence selects the
  state-writer mode; audit/autonomy DBs live under it), `JARVIS_CODEX_BIN` (`disabled` = Codex-disabled mode,
  Decision 49) and `JARVIS_SYSTEMCTL_BIN`; in "Status and Known Gaps": "HARDWARE_RUNBOOK.md now carries the R1 layout
  (Stage 2), Stage 5b enrollment at protocol 2 and a new Stage 5c (state writer, tripwire, stop verifier); every unit
  stays NOT AUTHORIZED; F-093/F-094 remain OPEN"; update "Stage 0 through Stage 15, plus an inserted Stage 9b ... 17
  sections" to include Stage 5c (18 sections). P1 line from RESULT-p1 §5 item 5 still pending.

## Tests (Windows 11, Python 3.12, from `D:\jarvis-work\b6r1\e\01-CORE-ENGINE`, TMP/TEMP=`D:\jarvis-work\b6r1\pt\e`)
`python -m pytest -q -p no:cacheprovider --basetemp D:\jarvis-work\b6r1\pt\e\bt-<label> <paths>`
- bt-r1: tests/test_verify_stopped.py tests/test_tripwire.py tests/test_sandbox_no_state_mounts.py
  tests/test_deploy_runbook_sync.py tests/platform/deploy/test_wsl_deploy_w8_w9.py
  tests/platform/deploy/test_enforcement_check_fix.py tests/platform/ambient/test_ambient_p3.py -> **145 passed, 2 skipped**
  (skips: state_writer module absent on this branch; one pre-existing).
- bt-ns: tests/deploy_nightshift/test_nightshift_host_scripts.py -> 77 passed, 1 skipped (before E-T10/E-T6 were appended);
  bt-et10 (`-k "e_t10 or e_t6 or static_rules"`) -> 18 passed (Git Bash).
- bt-misc: tests/test_dev_requirements_parity.py tests/platform/tools1/test_containment_linux_p4.py tests/deploy_nightshift/test_nightshift_host_scripts.py (full, incl. E-T10/E-T6) -> **114 passed, 4 skipped**
- Not run: full suite (memory limit), any Linux/VM run. E-T coverage: T1/T2/T3/T7/T8/T11 sync test; T4 verify_stopped;
  T5 tripwire; T6 WSL + nightshift files; T9 sandbox scan; T10 nightshift file.

## REVIEW-E fixes (commit 9092207)
- **M-1**: tripwire reads `journalctl -o json --no-pager -q _TRANSPORT=kernel + _TRANSPORT=audit` with `--after-cursor <c>` when a cursor exists, else `-b` (no `-k`, which implied `-b`). Stage 5c says coverage of other routes is UNVERIFIED until A23. Tests: argv shape; an audit-transport `AVC apparmor="DENIED"` record alerts.
- **M-2**: cursor written only when HALT is `created` or `present (untouched)`; test: missing HALT parent -> cursor unchanged, second run alerts again.
- **M-3**: Stage 5c placeholder replaced by REVIEW-E section 7 text verbatim; E-T8 asserts `STATE-WRITER-TRIP peer_uid=` and `STATE-WRITER-SWEEP peer_uid=` and no `WP-B-CONFIRM`.
- **L-1**: Stage 2 and `deploy/wsl/bootstrap-in-wsl.sh` now use the contract **r2.5** 8.1(a) text verbatim: `( "$(id -G jarvis)" != "$gid" && "$(id -G jarvis)" != "$gid $(getent group jarvis-stateread | cut -d: -f3)" ) ||`. **D-E1 is withdrawn** (no deviation vs r2.5).
- **L-2**: unreadable AppArmor-enabled file -> alert `apparmor state unreadable`, never NOT APPLICABLE; test.
- **L-5**: `test_vanished_process_is_skipped` is real (status read races with the pid dir removal); added a live-but-unreadable-status test (-> unverifiable); E-T10 test renamed `test_e_t10_the_three_callers_still_call_it` (it does not check host-pins pins; the host-pins hunks are untouched, see `git diff 45430f1`); E-T1 skip now guards only the WP-B module assertion.
- **I-1** closing `**` on the Stage 9b STOP box (contract 8.7 text needs the same in r2.6); **I-2** dry-run exit-1 comment; **I-3** newline-safe journal field in verify-stopped; **I-5** Stage 5c notes the proof's dry run needs `--since-boot` (**contract 7.2 A23 and the proof script must add it**); **I-7** "a set without SHA256SUMS is incomplete; never use it".
- Not changed (info): I-4 (threads not scanned; within contract text), I-6 (Night Shift unit has no writer-socket ordering: note for M2), I-8 (installed mode of jarvis-safety-enroll; invoked via `python3 -I <path>`).

## Recorded deviations added after review
- **D-E9 (REVIEW-E L-3)**: two files outside the WP-E list were edited because they pinned the old text: `tests/platform/ambient/test_ambient_p3.py` (ReadWritePaths exact line, one of the four the lead named) and `tests/platform/deploy/test_enforcement_check_fix.py` (ReadWritePaths line + the old rm-based HALT check in bootstrap-in-wsl.sh). `tests/platform/deploy/test_wsl_deploy_w8_w9.py` is in the contract list.
- **D-E4 (REVIEW-E L-4)** is a deviation: contract 8.8(3) says `jarvis-backup` copies state/safety as root; implemented as a separate root block instead. **OPEN ITEM: an R1 data-only `jarvis-backup` variant is not written** (the current script STOPs on an R1 host).

## Stacking note (REVIEW-E section 10)
`m1/review-fixes` moved `9a3908e` -> `451ae27`. Cherry-picking `a96a6b8` onto it conflicts at the end of `tests/deploy_nightshift/test_nightshift_host_scripts.py`: keep 451ae27's dict (with the four `released-*` entries) and asserts, then append E's E-T10/E-T6 block unchanged. Drop `af11832` when B is already stacked.

## Tests after the fixes (Windows, same command form)
- bt-fix1: verify_stopped, tripwire, sandbox scan, runbook sync, wsl_deploy_w8_w9, enforcement_check_fix, ambient_p3 -> **150 passed, 2 skipped**.
- bt-fix2: tests/deploy_nightshift/test_nightshift_host_scripts.py -> **88 passed, 1 skipped**.