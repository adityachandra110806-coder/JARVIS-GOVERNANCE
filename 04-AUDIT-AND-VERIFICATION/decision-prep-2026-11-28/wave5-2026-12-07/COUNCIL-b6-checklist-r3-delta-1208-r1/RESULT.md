# COUNCIL-b6-checklist-r3-delta-1208-r1 - RESULT (FINAL)

Ruled by: Council (Claude agent, delegated by Aditya, G-3 EDIT 12-04). This is a read-only delta review. Aditya may overrule.

Under review: W-b6-manual-checklist-1208-r3/CHECKLIST.md. Its sha256 is 4B9E74F2CF7D1D8C43FF0E107EE1CB161BC098227F6EEA43F1B2A7486D6CFA4A (recomputed, matches). It was compared with r2 using difflib (51 diff lines). The evidence is b6r2-evidence/host/out/diag-mountinfo-after-5.1.txt.

## VERDICT: RUNNABLE

| # | Question | Ruling |
|---|---|---|
| 1 | Do the three lines prevent all four extra entries, with no others possible? | YES. Every extra entry comes from a mount placed on a fixture bind in peer group shared:1. 346 is 345 on 337, copied to / (28). 412 and 413 are 411 on 403, copied to 361 (root m-src) and to 28 at /srv/b6p1/m-src. 452 is 451 on 442, copied to 28. In r3, 337, 403 and 442 are made private before anything is mounted on them. So 345, 411 and 451 no longer propagate. The new binds whose source is a private mount are private too. No other mount is placed on a bind: tmpfs, overlay and the other binds sit on 28, and no peer's root covers their mountpoints. That leaves exactly the 13 expected lines. Their order matches the diagnostic order after removing 346, 412 and 413 (and 452). |
| 2 | Does private propagation change any P1-MP row? | NO. `MountEntry.idmapped()` searches the optional fields only for "idmap", and "shared:N" never matched it. Admission uses device, root, mountpoint and mnt_id only. The awk prints $3, $4, $5, fstype and the idmapped flag. Its `$i != "-"` loop still works when a mount has no optional fields (it stops at field 7). |
| 3 | Does the 5.4 cleanup still leave nothing behind? | YES. The unmount order is unchanged. Umount propagation follows the parent (28, shared), so copies in other namespaces are still removed. The LEFTOVER awk check stays. |
| 4 | Are P3 and /srv/jarvis affected? | NO. Only the three /srv/b6p1 fixture mounts change. These mounts are removed in 5.4, before P3, which builds a new namespace from the host's. |
| 5 | Is the diff limited to Section 14? | YES. The diff contains only: the version line, the three `--make-private` lines, the Expected sentence, the explanation paragraph and Section 14. The driver hash was recomputed and is unchanged: 78ac06ff...8cf4. |

Condition (operational, not an edit): the r2 VM still holds the 17 mounts. Run r3 on a fresh linked clone, or from the `pre-b6-manual` snapshot. Do not continue on the stopped VM.

The ruling's 89/89 PASS plus verified-archive draft-exit rule still applies. Any FAIL or NOT EXECUTED keeps #49 in draft.
