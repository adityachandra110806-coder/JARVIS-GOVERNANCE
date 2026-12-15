# COUNCIL-b6r1-interlock-v2-r6 - question sheet (prepared by Claude, 2026-12-15)

You are the JARVIS Council: independent and READ-ONLY. Change no file. Decision 58 delegates every interlock design
question to you under G-3 (owner may overrule). Owner Decision 65 (2026-12-15): fix this now, no corners cut.
Second-person check: pending (Javed).

PRODUCT DEFECT found by the HALT-held diag rehearsal (clone jarvis-b6r1-diag-261215b, commit aa265c2; code = 1573d9c
plus a test-only change). Read D:\jarvis-work\b6r1\DIAG2-1215.md section 2 fully (evidence, mechanism, options a/b/c,
test gap). Director-verified: the collected guest logs contain 145 ADMISSION_ERROR records, all
`detail=BindingError: unexpected file mount: jarvis-clean-exit`, and zero real admissions. Code:
git -C D:\jarvis-work\b6r1\final show aa265c2:01-CORE-ENGINE/deploy/cp0708/jarvis-death-check (open_marker_dir ~597-610,
claim rename ~591, admit ~1150-1216, resolve_admitted), 01-CORE-ENGINE/core/safety_binding.py (Directory.open ~296-297,
policies ~221-260), the drop-in 01-CORE-ENGINE/deploy/cp0708/10-cp0708-interlock.conf, the base unit
deploy/systemd/jarvis-platform.service (ReadWritePaths, ProtectSystem=strict, PrivateTmp). Your rulings r1-r5 in
D:\jarvis-work\council\ (r1 set the marker /var/lib/jarvis-clean-exit jarvis 0700, record dir /var/lib/jarvis-interlock,
claim-by-rename). Contract D:\jarvis-work\blockers\CONTRACT-B6-R1.md r3.3.

Rule on:
1. The layout fix. Option (a) one shared root-owned parent (e.g. /var/lib/jarvis-interlock-v2/ root:root 0755 with
   records/ root:root 0700 and clean-exit/ jarvis:jarvis 0700) as the platform unit's only interlock ReadWritePaths
   entry, so both dirs are one self-bind mount and the claim rename stays atomic; or (b)/(c) or another design. Give
   exact paths, owners, modes, ReadWritePaths lines for the base unit and the drop-in, env names (JARVIS_CLEAN_EXIT_DIR),
   and whether the old paths must be refused/cleaned (Stage 9i residue, Stage 12, C8 inventory).
2. Whether the base unit of record (deploy/systemd/jarvis-platform.service, Decision 44 text) may change, and the exact
   replacement lines; whether protected-file rules apply to any file touched (list them).
3. Required tests: the Linux-root integration test running admit() through systemd-run with the PLATFORM unit's exact
   namespace properties, requiring ADMITTED, PENDING, marker claim, CLEAN; plus any LR/L test changes. Say whether the
   Council r3 inventory (10 test_l_ / 19 nodes, 3 test_lr_) may change and how.
4. Exact replacement texts for the contract (r3.4) and the runbook (Stage 9i, Stage 12, Stage 13, inventory) where
   paths/modes change, and the review/re-pin requirements (the 4 reviewed hashes will change).
5. Whether the earlier proven parts of PR #94 (3dd8b5b) are affected (we believe not: the interlock is new in the
   unproven commits).

Reply format: start with "RULING: COUNCIL-b6r1-interlock-v2-r6", end with the line "END OF RULING".
