# COUNCIL-b6-checklist-r2-delta-1208-r1 - RESULT (FINAL)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). Read-only delta review. Aditya may overrule.

Under review: W-b6-manual-checklist-1208-r2/CHECKLIST.md, sha256 79830689AB4A223A852C31CFCAD2AC1F7880A7491E18596C8F174094022D292C (recomputed, matches), compared with r1 (wave4 1206-r1) using a difflib unified diff (682 lines). Code: 80c9f5cffd5081e3c153b892594c08546220d861 (delta from 9a65035).

## VERDICT: POSTABLE / RUNNABLE

| # | Check | Result |
|---|---|---|
| D1 | Every change the ruling requires is present | PASS. The 3 regexes now use `\)\s+=`. `systemctl --version` is in the 3.2a header and in header.txt. The re-pin to 80c9f5c is in every place. All 10 blob pins were recomputed with `git rev-parse 80c9f5c:01-CORE-ENGINE/<path>` and all 10 match (the 6 changed, the 4 unchanged). All 6 fixture/drop-in sha256 values were recomputed from the heredocs and match. ReadWritePaths was updated to match runbook Stage 9 at 80c9f5c. P1 ACL rows and CLEAN-1/2 are expected PASS, and the messages match the `POSIX ACL present:` source text. The NS controls are kept. The 12 P1-MP rows cover every ruling case, and each expected message matches the order of `check_identity_self_bind`. MOUNTINFO, DAEMON-TRIP and FOREIGN-BIND rows are present. The refusal rows check str(exc), and the messages match the death-check and restart-block-check delta |
| D2 | Regexes tested offline on the 11 r1 traces | PASS. The new setuid pattern matches P4-F3 line 592 `setuid(999)       = 0` (r1's pattern matched nothing), and also P4-F4 and P4-F4-NOSYNC. The execve and open patterns match exactly the same lines as r1's patterns. No `= -1` line matches. Synthetic padded and unpadded success lines match, and failure lines do not |
| D3 | The 3 changes beyond the ruling | PASS, each justified, none weakens a check. (a) The SafetyBinding field `mount_policy` is real; it is the last field, and the driver call puts it in the matching position. (b) The EXIT1 checker change is supported by the r1 evidence: the `jarvis.service: ` prefix appears in P3-SD-CLEAN.journal. The check still requires I1, COMMAND None or ExecStart (which excludes the ExecStartPre "Control process" lines), and EXIT_CODE/STATUS. (c) Section 2 now refuses btrfs and requires the root field "/". Both make the check stricter |
| D4 | New rows can fail, and are safe | PASS. A mount that does not happen gives NOT EXECUTED, which fails the run. All 13 mounts are unmounted, then a LEFTOVER check runs. Each FB/MI drop-in is installed one at a time and checked as an exact variant. After removal, `verify-units` must print plain `UNIT OK`, and BindPaths must be empty. If systemd does not apply BindPaths/ReadWritePaths to the `+` helper, the row FAILs; it cannot falsely PASS. DAEMON-TRIP: the worker exits 137 only when both sinks are CONFIRMED, and readstate checks this a second time |
| D5 | Driver hash and change scope | PASS. The heredoc body hashes to 78ac06ff...8cf4. The driver diff covers only the items listed in Section 13 |
| D6 | Precondition 1 (linked clone) | Acceptable. Hypervisor checks you can verify (the snapshot description and the parent of the differencing disk), plus the Section 2 freshness check. Optional suggestion: write the base VM's name in the header. The official VM stays off and must not be the base |
| D7 | Public safety | PASS. No personal paths, emails, credentials or names. Only `<vm-user>` placeholders |

The draft-exit rule is unchanged: the run must reach 89/89 PASS (the 6 NOT_TESTED rows stay labels), with a verified archive and a complete header, plus every other condition in ruling section 5. Any FAIL or NOT EXECUTED keeps #49 in draft. The r1 verdict stays FAIL, and P4-F3 is not re-scored.
