# REVIEW: M1 review-fix delta (`m1/review-fixes`, `git diff 4c1ad15 m1/review-fixes`)

- Reviewer: independent Opus reviewer, read-only, 2026-12-11. I wrote none of this code. I made no edit, commit or checkout in the repo; only `git log/diff/show/grep` against `C:\Users\DELL\Downloads\jarvis-h0`. One scratch script (outside the repo) did the CLAUDE.md verbatim check.
- Commits (confirmed with `git log --oneline 4c1ad15..m1/review-fixes`), oldest first:
  - c76cf42: AC7 released-worktree cross-check, hardened AC7 git, `project_run` guard test;
  - 835b081: docs outside CLAUDE.md;
  - 384413a: NITs 5, 6, 9, 10, 11;
  - 9a3908e: CLAUDE.md Council text.
- Inputs:
  - REVIEW-M1-fixes.md (BLOCKING 1, findings 2-11, "Stale docs");
  - RESULT-fix-ac7.md;
  - COUNCIL-claudemd-m1fix-r1-RULING.md.
- **Nothing was run, no tests.** The fixer did not re-run `tests/platform/daemon` (only the new guard test). Line numbers are at the m1/review-fixes tip.

## VERDICT: PASS-WITH-FIXES (0 BLOCKING)

- **BLOCKING 1 is resolved.**
  - AC7 can now pass on a real DONE task whose worktree was released. It checks that the branch tip equals the report's head, and that the summary of `git apply --stat` of `<JARVIS_DATA>/task_worktrees/_patches/<suffix>.patch` equals the report's summary.
  - In the empty-diff case the patch must be an empty regular file.
  - Every mismatch I could construct still FAILs.
  - The HALT-kept (live worktree) path is unchanged apart from the hardening.
- **CLAUDE.md:** all 11 ruled lines match the Council ruling **verbatim**, and no unruled line changed. I checked this mechanically myself (see section 4).
- **The other changes:**
  - The guard test is real.
  - The NITs are correct, and none weakens a check. NIT 5 is a tightening.
  - The docs match the code.
- **Main residual issue (SHOULD-FIX, not blocking):** the released-worktree path never checks the report's **base commit** and never ties the patch to it. Its "independent" half therefore only checks that the daemon's report agrees with the daemon's own patch file. A daemon bug that captured against the wrong base would still PASS. The disclosure in DIFF_MSG is honest but understates this. Finding A gives a cheap fix.

---

## 1. BLOCKING 1 (AC7) re-check

### Pass path (released worktree), `deploy/nightshift/run-acceptance.sh:183-210`

- **Branch tip.** `git rev-parse --verify --quiet refs/heads/$branch^{commit}` (:188) must equal the report's `head`.
  - Correct: `release()` (isolation.py) removes the worktree and prunes, but keeps the branch.
  - `capture_diff`'s `head` is the worktree HEAD, which is that branch's tip.
- **Patch path.** The script uses `${JARVIS_DATA:-/srv/jarvis/data}/task_worktrees/_patches/${branch#jarvis/night/}.patch` (:192-193).
  - This matches `capture_diff`, which writes `<dirname(ws.path)>/_patches/<ws.task_id>.patch`:
    - the worktree root is `JARVIS_DATA/task_worktrees` (`WORKTREES_DIR_NAME`, `PATCH_DIR`);
    - `ws.branch` is `BRANCH_PREFIX + task_id`, so a `-rN` suffix is part of both names.
  - `JARVIS_DATA` comes from `ns_load_all_env` (:461), which reads jarvis.env / jarvis-platform.env.
- **Empty diff.** `capture_diff` always writes the file (`patch or b""`), so "report says empty" means an empty patch. The script requires `-f`, `! -L`, and `! -s` (:194-198). This is correct.
- **Summary comparison.**
  - The report's summary is the last line of `git diff --cached --stat <base>`.
  - The patch comes from the same command with `--binary`, on the same temporary index.
  - Both the `git apply --stat` and `git diff --stat` summaries come from git's `print_stat_summary`, so the text is identical. That includes the "N files changed, X insertions(+), Y deletions(-)" wording, renames counted once, binary files counted with 0/0, and mode-only changes.
  - Both sides use the same whitespace normalisation.
- **`git apply --stat` applies nothing.** It runs as jarvis and only reads the patch.

### Fail paths

| Case | Result |
|---|---|
| Tip missing or different | FAIL (:189-191) |
| Patch missing, a symlink, or not a regular file | FAIL (:194-196) |
| Report empty but patch non-empty | FAIL |
| `git apply` cannot parse the patch | FAIL |
| Summary differs | FAIL |
| No "diff captured" line, or neither summary nor "empty" | FAIL (unchanged) |
| Driver list unreadable, longer than 200 entries, or holding a bad name | FAIL before any git runs |

The tests cover every row above (`test_nightshift_host_scripts.py:629-722`, 12 variants) except the positive empty-diff case and the symlinked patch (finding D).

### HALT-kept path (:211-226)

- The logic is unchanged.
- The worktree is still found from `git worktree list` and not from the report; HEAD must equal the head; the stat is recomputed through a throw-away index.
- The only changes:
  - the hardened options are passed as `"$@"` after `wt`/`base`;
  - `ac7_hardening` is recomputed for `$wt`.
- The `halt-kept` test variant takes this path even though a saved patch exists. Correct.

### Can a forged or daemon-written patch make AC7 pass falsely? (honest assessment)

- **The model cannot forge it.**
  - The model's container mounts only the task workspace (`deploy/sandbox/README.md`, `--mount source=<task workspace>`).
  - `_patches/` is a sibling directory outside that mount.
  - The patch is written by the daemon's host-side `capture_diff`, which uses hardened git and first checks that the worktree's `.git` still points at the original repository.
- **The daemon (jarvis uid) can forge everything AC7 reads in the released path:** the patch, the branch ref in the clone's `.git`, and the mission and audit databases that `--verify` re-derives from. A compromised daemon can make both halves agree. That was already partly true of the live path, since jarvis owns the worktree.
- **A buggy daemon would also pass the released path.**
  - `stat_txt` and the patch come from the same `git diff` on the same index, so they always agree with each other.
  - A capture against the wrong base, or of the wrong tree, yields a self-consistent patch and summary.
  - The script reads `base` (:172) but never uses it in the released path.
  - The live path would catch such a bug, because it recomputes against `base` itself.
- **What the released path does catch:**
  - report rendering or storage drift of the stat summary;
  - a head that disagrees with the real branch ref;
  - a missing or truncated patch.
- So the released path checks consistency, not independent truth. DIFF_MSG says "weaker independence than a live worktree". That is true but understated. See finding A.

### Hardened git (NIT 8): does it really blank filters and drivers?

- **Drivers.** The script lists `^(filter|diff|merge)\..*\.(clean|smudge|process|command|textconv|driver)$` with `git config -z --name-only --get-regexp`.
  - Reading config runs no program, and includes are followed, so included drivers are found too.
  - Each key is set to empty with `-c key=`. Command-line config wins over repository, global and system config.
  - `filter.<name>.required=false` is added, so a required filter with an empty command does not abort `add`.
  - Subsection names with dots work, because git splits a key at its first and last dots.
  - A failure to list the drivers fails closed.
- **The rest.**
  - `core.hooksPath=/dev/null`.
  - `core.fsmonitor=` (git's `maybe_bool("")` is false).
  - Pager, editor, askpass and credential helper off; `--no-pager`.
  - The live diff keeps `--no-ext-diff --no-textconv`.
  - No submodule descent; `protocol.allow=never`.
- The `*-driver-blanked` tests configure a required clean/smudge filter in `.git/config` plus `info/attributes` and assert the marker is never created. The fixer reports a control run showing that unhardened git does run the filter.
- **Minor gap against the claim "the same switches isolation uses"** (finding E): AC7 omits `GIT_CONFIG_NOSYSTEM=1`, `GIT_CEILING_DIRECTORIES`, `gpg.*program` and `core.sshCommand`. None of these can fire for `worktree list` / `rev-parse` / `apply --stat` / `add` / `diff --stat` with transport off, so this is wording only.

## 2. `project_run` guard test (finding 3): real

`tests/platform/daemon/test_project_run_not_wired.py`:
- It resets `projects._engine_factory` to `None`, then calls the real `__main__.build_daemon()`.
- It asserts `_engine_factory is None`. If `build_daemon` ever calls `projects.configure(...)`, this assertion fails.
- It then asserts that the production dispatcher's `project_run` raises "no Mission Engine configured" (`tools/projects.py:64-65`).
- Grep confirms `sim/harness.py:270` is the only `projects.configure` caller.
- Limit: a wiring done outside `build_daemon` (for example in `api` startup) would not be caught. No such path exists today. Acceptable.
- The N1 disclosure text for the PR body (RESULT-fix-ac7 section 2) is accurate.

## 3. NITs (384413a)

- **NIT 5.** `sandbox/__init__.py:242-248`: `grp_member` that is not `False` (`None`, or an exception mapped to `None`) returns UNVERIFIED and evicts the cache entry. A host with no `docker` group still returns `False` (KeyError, :292), so rootless Podman on Linux is unaffected.
  - This is a tightening and correct.
  - Side effect (finding B): on Windows there is no `grp` module (`ImportError` gives `None`, :290). Tier-1 `sandbox_test_run` therefore now always refuses there, including with rootless Podman Machine.
- **NIT 6.** `_endpoint_sockets` adds the `(dev, inode)` of:
  - the DOCKER_HOST / CONTAINER_HOST `unix://` paths;
  - `$XDG_RUNTIME_DIR/docker.sock` and `podman/podman.sock`;
  - `/var/run/docker.sock`.
  - A missing socket is recorded as `("absent",)`, which is stable. A changed socket only forces a re-verification and never yields a cached ROOTLESS.
  - The fingerprint is re-taken after the probe, as before. Correct.
  - The test keeps the old inode alive so it cannot be reused. Good.
- **NIT 9.** The docstrings and intake USAGE are updated. The USAGE text is slightly loose (finding C).
- **NIT 10.** `morning.py:924-926`: `--report` without `--verify` returns 64 with USAGE. Tested through the platform verb. Correct.
- **NIT 11.** Docstring only. Accurate.
- **Weakening:** none. No existing assertion was removed. The only changed test (AC7) has a strictly larger case set, and its old no-worktree case now asserts the more specific "branch tip is 'missing'".

## 4. Docs, and CLAUDE.md verbatim

- **CLAUDE.md, mechanical check.**
  - Method: rebuild CLAUDE.md at 4c1ad15 with each ruled line (72, 74, 148, 149, 150, 151, 152, 154, 155, 157, 159) replaced by the ruling's code block, then compare line by line with `git show m1/review-fixes:CLAUDE.md`.
  - Result: 266 = 266 lines, 0 differences, no CR, no BOM. **PASS.** The curly quotes in lines 148/150 (‘Commands’, JARVIS’s) are applied as ruled.
- **Ruled text against the code:**
  - line 72/149 `[--out FILE | --verify [--report FILE]]` now matches NIT 10;
  - line 151's HALT and cleanup text matches S3;
  - line 154 matches the S2 gate. It does not mention the docker-group refusal, but "UNVERIFIED ... refuse" covers NIT 5's result.
- **835b081:**
  - the HARDWARE_RUNBOOK line (outside the sync blocks);
  - OWNER-CHECKLIST steps 4, 7, 9 and 11, where the cleanup commands use the same `/srv/jarvis-repos/approved-repo` as step 7;
  - `deploy/sandbox/README.md`: the controller label, daemon-only reaping (this is the NIT 7 disclosure), and the S2 sentence.
  - All three match the code.
  - `run-acceptance.sh` header lines 25-34 and dry-run plan lines 294-295 now describe both AC7 paths accurately.

## 5. Anything else stale

- `deploy/nightshift/README.md:19` ("AC1-AC7 on the real host") is still accurate.
- No other stale text found in the delta.
- The RESULT note "nothing in production calls `isolation.release`" was from the earlier RESULT-fix-host. It is not repeated here.

---

## Findings

### A. SHOULD-FIX: the released-path AC7 never checks the report's base commit or ties the patch to it

- **Where:** `deploy/nightshift/run-acceptance.sh:183-210`. `base` is parsed at :172 but unused in this branch.
- **Effect:** a self-consistent but wrong capture (wrong base, wrong tree) passes AC7. Only the live path recomputes against `base`. AC7 fails safe in every case I could construct, but its "independent" half is reduced to report-vs-patch-file consistency.
- **Fix:** after the tip check and before the stat check, add the following (all through `ns_as_jarvis git "${AC7_HARD[@]}" -C "$REPO"`):
  ```bash
  git ... cat-file -e "$base^{commit}" && git ... merge-base --is-ancestor "$base" "$tip" ||
    { DIFF_MSG="base commit $base is not an ancestor of the branch tip $tip"; return 1; }
  # the patch must apply cleanly to the base (binds it to the reported base)
  idx=$(mktemp -u) ; GIT_INDEX_FILE="$idx" git ... read-tree "$base" &&
    GIT_INDEX_FILE="$idx" git ... apply --cached --check "$patch" || { rm -f "$idx"; DIFF_MSG="the saved patch does not apply to base $base"; return 1; }
  rm -f "$idx"
  ```
  - Run it as one `ns_as_jarvis bash -c`, the way the live path does, so the index env applies.
  - Skip the `apply --check` when the patch is empty.
  - Add `committed-only stat: $(git ... diff --shortstat "$base" "$tip")` to DIFF_MSG for the owner.
  - Add test variants "released-wrong-base" (base = an unrelated commit) and "released-patch-not-applicable".
  - Update the DIFF_MSG and header wording to: "the patch and the summary come from the same daemon capture; this checks consistency with the reported base and head, not an independent recomputation".

### B. SHOULD-FIX (disclosure): NIT 5 makes tier-1 `sandbox_test_run` always refuse on Windows

- **Where:** `sandbox/__init__.py:242-248` together with `_in_docker_group`, which returns `None` on `ImportError` (:290).
- **Effect:**
  - On the Windows laptop path (investor goal), every `sandbox_test_run` returns UNVERIFIED, even with rootless Podman Machine.
  - This is fail-closed and defensible: the Windows `docker-users` group is the rootful-equivalent and is not checked.
  - But it is a behaviour change that the commit message calls only "a tightening".
- **Fix:**
  - State it in the PR body and in the S2 Decision: "on Windows docker-group membership cannot be determined, so tier-1 sandboxed test runs always refuse (UNVERIFIED)".
  - Optionally add a one-line note to `deploy/sandbox/README.md` after the S2 sentence.
  - Do not relax the code without a Council ruling.

### C. NIT: intake USAGE does not show the flag constraints

- **Where:** `daemon/intake.py:39` (and the comment at :360) reads `report <id> [--verify] [--report FILE] [--out FILE]`.
- **Problem:** after NIT 10, and as the Council-ruled CLAUDE.md line 72 says, the real grammar is `[--out FILE | --verify [--report FILE]]`.
- **Fix:** use `report <id> [--out FILE | --verify [--report FILE]]` in both places. Optionally apply the same change to `report/morning.py:888` USAGE.

### D. NIT: AC7 test gaps

- **Where:** `test_nightshift_host_scripts.py:629-638`.
- **Fix:** add these variants:
  - `released-empty-agree`: an empty patch file plus a "diff stat: empty" report must give RC=0, the positive empty-diff case the task asked about;
  - `released-patch-symlink`: `7.patch` as a symlink to a valid patch must give RC=1 "is missing".

### E. NIT: AC7 hardening comment overstates parity, and the branch is not validated before building a path

- **Where:** `run-acceptance.sh:126-131` says "the same switches ... isolation.hardened_git_args uses".
  - **Fix:** change it to "the subset of ... that applies to these read-only commands (no gpg / sshCommand / GIT_CONFIG_NOSYSTEM: none can run here)". Or export `GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0` inside `ns_as_jarvis` for AC7.
- **Where:** `:193` builds the patch path from the report's `branch`.
  - **Fix:** before use, add
    `[[ "$branch" =~ ^jarvis/night/[0-9A-Za-z_-]+$ ]] || { DIFF_MSG="unexpected branch name '$branch' in the report"; return 1; }`.
  - This blocks `../` in a daemon-written report. Impact is low, since only `-f`/`-s` run as root and the read is as jarvis.
- **Where:** `:192` hard-codes `/srv/jarvis/data`.
  - **Fix:** use `${JARVIS_DATA:-${JARVIS_HOME:-/srv/jarvis}/data}` to match the daemon's default. A mismatch today is a false FAIL only.

### F. SHOULD-FIX (process): run the daemon suite before marking ready

- The fixer stopped before `tests/platform/daemon`. NIT 5 touches the S2 gate.
- The only daemon test that reaches the gate (`test_night_shift_e2e_m1.py:148`) patches `_in_docker_group` to `False`. Grep finds no other test using the gate outside `tools1`, which did run. A regression is therefore unlikely, but it is unproven.
- **Fix:** run `python -m pytest -q tests/platform/daemon` from `01-CORE-ENGINE` on Windows and in the Linux clone, together with REVIEW-M1-fixes finding 2 (the Linux full run with the POSIX S4 and sample-path tests passed, not skipped). Cite both in the PR body.

### Still open from REVIEW-M1-fixes (not part of this delta)

- Finding 2: the Linux full-suite run.
- The PR-body items:
  - the N1 disclosure (the text is ready in RESULT-fix-ac7);
  - the S2 Decision, plus finding B;
  - the NIT 7 optional part, deferred.

---

## Summary

- File: `D:\jarvis-work\m1\REVIEW-M1-fixes-delta.md`
- VERDICT: **PASS-WITH-FIXES**
- BLOCKING: **none.** The earlier BLOCKING 1 (AC7) is resolved.
- SHOULD-FIX:
  - A: released-path AC7 should check the base commit and that the patch applies to it, and state the consistency-only nature;
  - B: disclose that NIT 5 makes Windows `sandbox_test_run` always refuse;
  - F: daemon suite plus the Linux run before ready.
- NITs:
  - C: USAGE grammar;
  - D: positive empty-diff and symlinked-patch test variants;
  - E: hardening wording, branch-name validation, JARVIS_HOME default.
