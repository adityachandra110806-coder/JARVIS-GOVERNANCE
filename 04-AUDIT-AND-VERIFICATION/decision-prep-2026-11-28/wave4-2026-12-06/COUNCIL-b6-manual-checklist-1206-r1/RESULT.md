VERDICT: POSTABLE WITH REQUIRED EDITS

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Second-person check: pending (Javed).
Subject: W-b6-manual-checklist-1206-r1/CHECKLIST.md (2245 lines, LF only). This ruling only authorizes posting the checklist after the edits below. It does not authorize merging, does not move PR #49 out of draft, and does not authorize any run. Aditya may overrule.

| # | Criterion | Result |
|---|---|---|
| C1 | Coverage | PASS. A script compared the IDs against the kit README table: 74 kit IDs, 74 rows with PASS/FAIL boxes, 74 template rows; each appears once, none missing, none extra. The 6 NT rows are always NOT_TESTED (L1336-1343) |
| C2 | Fidelity | PASS. Checked all 65 P1-P4 IDs plus S0-S2 and FINAL. P1 table L202-231 matches guest.py 506-517 line for line. P2 swap_ok, P3 rc and predicates, and P4 p4_case argv and predicates all match. The changes from the kit only make checks stricter: EXIT78 also requires no marker, EXIT1 adds order checks, there are 3 extra EXPECT_UNIT properties, and `<UNPARSED>` is rejected |
| C3 | Safety | PASS. HALT is removed only in the kit's 5 cases, and each is followed by `reset halt` with a `halt_equals_orig` check. `gate()` runs before every start, stop and reset. General rule 4 and L1171 cover the case where the gate fails. Cleanup is checked in 9.1 and 9.2 |
| C4 | Driver | PASS. I read every line. There is no shell=True, no rm -r and no network access. It writes only to documented paths, and its routes match the kit's. **Hash recomputed and it matches**: I took the lines strictly between `cat > /root/b6m/drv.py <<'B6DRV_EOF'` (L1351) and the terminator `B6DRV_EOF` (L2094), joined them with LF, added a trailing LF and hashed the result: d5850b1c...e230. The text has no tabs and no non-ASCII bytes. A bash 5.2 test showed that `!r` inside the quoted heredoc is not history-expanded |
| C5 | Pins | PASS. origin/fix/b6-killswitch-cp0708 = 9a65035...; all 10 blob pins match; `rev-parse HEAD` is checked at L136; the 4 fixture hashes equal the kit constants |
| C6 | P4 inject | PASS. Same argv as the kit (guest.py 1458-1459); the predicate requires exactly one INJECTED line on the store fd, so the check can fail |
| C7 | Public safety | PASS. No Windows paths, personal names, secrets, UUIDs or machine names |
| C8 | Usability | FAIL until edit 1 |

Required edits:
1. L102 (C8, blocking): on a stock Ubuntu 24.04 install, fusectl (`/sys/fs/fuse/connections`) matches `/^fuse/`. That prints FORBIDDEN and triggers the STOP rule. The kit has the same latent bug at guest.py 274. Change `$2 ~ /^fuse/` to `($2 ~ /^fuse/ && $2 != "fusectl")`, and note this in 12.2.
2. 9.3 (ruling evidence list: "local alert records"): before `tar`, add `cp -a /var/log/b6proof-alerts.jsonl /root/b6m/alerts.jsonl; journalctl -b -u jarvis.service -u 'jarvis-halt-alert@*' -o short-precise --no-pager > /root/b6m/journal-boot.txt`. This matches the kit's finalize(). Also add both files to the archive list in Section 11.

Recommended edits (not blocking):
- L1078-1079: with `-f`, strace's injection counter is kept per traced process. The wording should be "the helper and any child it forks", not "only the traced process".
- L325: cite runbook Stage 3 (L220) as the source of the workspace creation step.
- 3.5: add `cd /` so the run uses the same cwd as the kit (`cwd="/"`).

Worker's kit-gap claim: VALID. The unit's `ReadWritePaths` lists `/srv/jarvis/app/workspace` without the `-` prefix. That directory is not in the git tree, and the kit's `copytree` never creates it (`workspace` appears only at guest.py 131). Because the path is missing, systemd would fail the unit with 226/NAMESPACE. The checklist creates the directory exactly as runbook Stage 3 L220 does (`jarvis:jarvis 0750`), which is correct.

Advisory: `witness-foreign` and `chmod "$WIT"` follow symlinks in the jarvis-writable 1770 store. The kit does the same, and on a disposable VM with no adversarial process this is acceptable.
