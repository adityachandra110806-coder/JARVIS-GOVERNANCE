RULING: COUNCIL-b6r1-interlock-v2-r3

**Adopt option (a).** The non-root Linux interlock gate requires **10 named functions and 19 pytest nodes** at reviewed tip `1573d9c`. The same ten `test_l_` functions, with the same parameter variants, appear at `f2060f0` and `07282b1`. Eight functions collect one node each. `test_l_marker_refusals` collects five and `test_l_hostile_marker_entries_are_refused_never_followed` collects six. No additional cases are required to resolve the count discrepancy. This ruling verifies the source inventory. Linux pass evidence is still required. [Reviewed test source](D:/jarvis-work/b6r1/final/01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py:62)

The review’s **12** is an unsupported count. The implementation record defines `T2L` as the single `test_cp0708_interlock_v2_linux.py` file and also reports “12 L + 3 LR.” The review lists `test_cp0708_interlock.py` separately. That file has **three** explicitly Linux-only tests: `test_real_host_mountinfo_parses`, `test_real_pin_directory_refuses_directory_with_posix_acl`, and `test_real_posix_acl_on_linux`. The record identifies no pair from that file as part of T2L. The separately reported three `test_lr_` functions and the later root-only integration file also supply no basis for twelve. [Implementation record](D:/jarvis-work/b6r1/RESULT-interlock-code.md:10) · [Review count](D:/jarvis-work/b6r1/REVIEW-interlock-code.md:86) · [Review test grouping](D:/jarvis-work/b6r1/REVIEW-interlock-code.md:234)

**Exact replacement for the count sentence in contract r3.1 L1651**

> Require every `test_l_` function in `01-CORE-ENGINE/tests/test_cp0708_interlock_v2_linux.py` at the final independently reviewed tip, and every pytest node for those functions including all parameter variants, to pass on non-root Linux with zero skips, using the reviewed inventory of 10 named functions and 19 pytest nodes at `1573d9c`.

**Exact requirement for `g07i-interlock-linux.sh l`**

> Run the reviewed non-root set as `jarvisadmin` on the diagnostic clone with unified cgroup v2 and systemd 255. At `1573d9c`, require the following 10 names and all 19 expected pytest node IDs. Require the collected node IDs to match the reviewed inventory and require one recorded `PASSED` result for each expected node. Require pytest exit status 0 and successful evidence capture. Stop the gate on any missing, unexpected or duplicate node, skip, xfail, xpass, failure, error or failed capture.

| Required function | Expected nodes or parameter IDs |
|---|---|
| `test_l_marker_written_atomically_and_privately` | 1 |
| `test_l_marker_never_replaces_an_entry` | 1 |
| `test_l_marker_refusals` | `mode-0750`, `symlinked-dir`, `leftover-tmp`, `bad-boot`, `bad-invocation` |
| `test_l_valid_marker_is_claimed_and_accepted` | 1 |
| `test_l_hostile_marker_entries_are_refused_never_followed` | `symlink`, `fifo`, `hardlink`, `mode-0640`, `directory`, `oversized` |
| `test_l_run_bounded_kills_the_whole_group_on_timeout` | 1 |
| `test_l_run_bounded_output_limit` | 1 |
| `test_l_trip_child_emits_one_bounded_json_line` | 1 |
| `test_l_read_cgroup_is_unified` | 1 |
| `test_l_i2_t19_units_parse` | 1 |

The current `l` gate compares a distinct-function count derived from source and reconstructs pytest’s exit status from the output summary. To enforce this ruling, replace the stale `IL_L_CASES=12` and its diagnostic wording, verify the reviewed node IDs, and preserve pytest’s actual exit status. Correct the kit r13 C8 row and resolve its final discrepancy bullet against this inventory. [Kit script](D:/jarvis-work/b6r1/vmproof/guest/g07i-interlock-linux.sh) · [Kit r13 record](D:/jarvis-work/b6r1/RESULT-interlock-kit.md:95)

Condition 8 contains the only use of **12** as a test count in the r2 ruling. The Stage 12 references concern uninstall and restore. Apply this correction to the count sentence alone. Condition 8’s full-suite, three-case Linux-root, live-proof, timing and evidence requirements continue to apply. [R2 ruling](D:/jarvis-work/council/COUNCIL-b6r1-interlock-v2-r2-RULING.md:104)

END OF RULING