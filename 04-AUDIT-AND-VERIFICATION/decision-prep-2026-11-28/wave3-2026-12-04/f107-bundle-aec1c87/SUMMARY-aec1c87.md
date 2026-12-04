# F-107 D1 r2: B3-a evidence redone at aec1c87 (2026-12-04)

Run by Claude (the coding assistant). **NON-INDEPENDENT: needs independent verification.** Default-suite test runs only, with a disclosed live-network exception: on the VM one test attempted a real SSDP multicast send (F-140), recorded EPERM under UFW, and Council accepted the runs as a one-time exception (COUNCIL-f107-packet-disposition-1204-r1); no target-host permission proof. Redone because the independent check `R-f107-evidence-verify-1204-r2` found the 11-28 run committed the patch in a scratch repo (against Council B3-a) and its caller census incomplete.

## Method (compliant with B3-a)
- Source: `git -c core.autocrlf=false archive aec1c878fde45c68620283d60f312f44b1f5aeeb` -> `src-aec1c87.tar` (sha256 `1ffc583877a29fd3e87ac4f0610a40b20bc67ab29bc8f91e0476d66c2539e79a`), extracted twice (`unpatched\`, `patched\`).
- Patch `F-107-D1-PROPOSED.patch` sha256 `f0942f4c8de7c74488c2675a20bac8aee776fce925163b088eb8316b499a5167` (matches B3-a).
- `git -c core.autocrlf=false apply --check` and `apply --directory=01-CORE-ENGINE` in `patched\`: rc 0, 0. **No git repository, no commit** in either tree (`patched\.git` absent). Applied diff: `APPLIED-DIFF-aec1c87.diff`.
- Patched `core/audit_log.py` sha256 `c75d9a72...001520f` and `tests/test_f107_writer_order.py` `1f0a06f9...58d5`: byte-identical to the 11-28 patched files. Unpatched `audit_log.py` `ddef2847...a200` (= blob 47c1c4d).
- Same inputs copied to the Gate B VM and applied there the same way (`linux\inputs.txt`).

## Results
| Platform | Tree | Passed | Failed | Notes |
|---|---|---|---|---|
| Windows 11, Python 3.12.10, pytest 9.1.1, SQLite 3.49.1 | unpatched (tree root) | 2023 | 2 | both = F-122 Windows strict XPASS (fixed by PR #37) |
| Windows | patched (tree root) | 2054 | 3 | the 2 above + `test_post_crash_inspection` (cwd-dependent, see below) |
| Windows | patched (from `01-CORE-ENGINE`, the 11-28 method; one supplemental run) | 2055 | 2 | only the 2 F-122 XPASS in this one Windows run; both root runs record the patch-added test's failure (finding 1) |
| Linux VM Ubuntu 24.04.5, Python 3.12.3, pytest 9.2.0, SQLite 3.45.1, uid jarvisadmin, UFW active | unpatched (tree root) | 1964 | 4 | F-138 fstat, F-122 POSIX XPASS, F-140 SSDP under UFW, `test_pipe_holding_descendant_has_bounded_reader_wait` (timing) |
| Linux VM | patched (tree root) | 1995 | 5 | F-138, F-122, F-140, `test_post_crash_inspection` (cwd), `test_a5_slow_body_has_a_total_server_side_deadline` (F-092 timing; see the new candidate below) |

Writer-order tests (`tests/test_f107_writer_order.py`, 32 tests) alone in the patched tree, 3 runs each: Windows 32/32 x3, Linux 32/32 x3. Patched collects exactly 32 more tests than unpatched on both platforms.

## Findings for Javed's review
1. **Test portability defect in the patch's own test:** `test_post_crash_inspection` starts a child with `cwd=os.getcwd()`; from the repository root the child fails with `ModuleNotFoundError: No module named 'core'` (exit 1 instead of 73) on both Windows and Linux. It passed in the one supplemental Windows run from `01-CORE-ENGINE`; no Linux engine-directory run exists. Not an AuditLog behaviour change.
2. **F-092 A5 timing (not attributed to the patch: the unpatched Linux run did not hit it, but one run cannot show it is patch-independent; cause unresolved):** the Linux patched log in this packet records 3.646 s against the 1.2 s bound; a separate 2.03 s figure was reported earlier in the session tracker; which run produced it was not recorded, and the recovered raw r4/r5 logs do not contain it. Council ruled TEST-TIMING with the cause unresolved and authorized a trace. Disclosed on PR #1.
3. Shared baseline failures (F-122, F-138, F-140) are fixed by open PRs #37/#38, #45.

## Status of the handoff checklist (updated 2026-12-04 after R-f107-evidence-verify-1204-r3)
- Done: caller census re-derived at aec1c87 (r3: reflection writer path, harness preflight verification, the five missed test calls, launcher worker start, bootstrap main, route main); r4 adds the indirect test drivers, the corrected Runtime() count, qualified error-handling rows and the test-file delta.
- Done: packet rebuilt at aec1c87 (`JAVED-F107-BUNDLE-aec1c87`), MANIFEST and SHA256SUMS regenerated, cover commit statement corrected and scoped, pinned bootstrap/route_entrypoint/mission_runner references added to the manifest, every command and exit status recorded (`04-evidence-b3a/COMMANDS.md`).
- Note: the A5 failure in the Linux patched log is 3.646 s; the 2.03 s figure is a separately reported result whose run was not recorded.
- Pending: a further independent verification of the corrected packet; Council disposition if the post-crash test portability fix needs a patch change.

Raw outputs: `windows\`, `linux\`.
