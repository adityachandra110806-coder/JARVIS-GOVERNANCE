# Cover brief: F-107 D1 r2 review packet for Javed, pinned at aec1c87

Prepared 2026-12-04 by Claude (the coding assistant) under Council rulings B3-a (APPROVE) and B3-b (EDIT), which carry out owner decision G-3. This is an internal review input. It is not a decision and it does not reopen anything. `core/audit_log.py` stays FROZEN (DEC-13).

**How the patch was handled (corrected statement).** The 2026-11-28 packet said the patch had not been committed anywhere. That was wrong: its runs applied the patch in a scratch git repository and committed it there (scratch commit `1788235`), which breached B3-a's no-commit condition. The independent check `R-f107-evidence-verify-1204-r2` found this, and found the caller census incomplete (verdict NOT VERIFIED). **This packet replaces those runs.** Here the patch was applied with `git apply` inside plain extracted trees that are not git repositories: no `.git` in either tree, and git discovers no repository from either root (confirmed by the independent check `R-f107-evidence-verify-1204-r3`). These runs made no commit. The statement is limited to the verified scratch trees and the run records in this packet (the Linux script's probe checks only for a `.git` directory at the patched root); it makes no claim about other repositories, branches or PRs. The old packet is history only (`05-HISTORY-POINTER.md`).

**Independent verification: VERIFIED** by `R-f107-evidence-verify-1204-r8c` (a separate, read-only Claude agent acting as verifier under owner decision G-3 EDIT 2026-12-04, because Codex was unavailable), against the standard set by Council `COUNCIL-f107-packet-disposition-1204-r1`. Full text: `followups\wave3-2026-12-04\R-f107-evidence-verify-1204-r8c\RESULT.md` (also in the JARVIS-GOVERNANCE records repository). Its three non-blocking corrections were applied before this seal.

**Independence label: everything Claude produced in this packet (the census, run outputs, summaries, this brief) is NON-INDEPENDENT. It needs independent verification before anyone relies on it.** Javed's formal D1 verdict should use this packet (B3-a).

## 1. What is under review

- **D1 package r2**, the F-107 audit-log writer-order change.
  - Patch: `02-patch/F-107-D1-PROPOSED.patch`, SHA-256 `f0942f4c8de7c74488c2675a20bac8aee776fce925163b088eb8316b499a5167` (17,272 bytes).
  - Its new test file `tests/test_f107_writer_order.py`, SHA-256 `1f0a06f94a74d05a9f92291b7651aa2bb73f5b78ce231bda48c8a860aa9b58d5`, is created by the patch (scratch copy in `02-patch/`).
  - Target-OS proof plan r2: SHA-256 `3a01ff296c162dac4ea897da012be512305ce7ee86e06acf72683d4d27a71deb`, in the original 38-file archive at `2/TARGET-OS-PROOF-PLAN.md`.
- **Review history.** D1 r1 failed its independent review on the proof plan's permissions. D1 r2 corrected this and **passed** independent review `R-f107-d1-package-r2`. Council B21-4 accepted D1 r2 as the G0 implementation-package record.
- **Pre-image.** `01-CORE-ENGINE/core/audit_log.py` at `aec1c87` is git blob `47c1c4d5c9788cce8bd64b3402bf50d9a280aef7` (unchanged since `f71582f`; the only commit touching the path since then is the pure rename `b409d6d`). Committed-bytes SHA-256 `ddef284776ec921e92cda21697dff0b66af95777f67dee48072369ed7b00a200` (29,379 bytes, LF). Copy at `01-target-aec1c87/core/audit_log.py`.

## 2. Corrections to the archived brief and earlier records

The archived brief (`8/16-D1-EXTERNAL-SECURITY-REVIEW-BRIEF.md`, original 38-file archive) is preserved untouched. Corrections:

1. **Patch digest typo.** Its section 3 drops `7c` from the patch SHA-256. The correct value is the one in section 1 above.
2. **Stale bundle reference.** Its section 9 names a "32-file" bundle. The delivered archive is the **38-file** `prestaged-2026-10-08/D1-EXTERNAL-REVIEW-BUNDLE-20261009-100810` (built at `f71582f`), still byte-identical to its own `SHA256SUMS`.
3. **Stale evidence references.** Its `noncodex-evidence-2026-10-08/` paths are in the archive at `4/`-`9/`. All of those runs are historical (they predate this pin).
4. **The 2026-11-28 packet** (`JAVED-F107-BUNDLE-87aaf21`): its runs breached B3-a (scratch commit) and its census was incomplete. Superseded by this packet.
5. **Reviewer framing.** Javed has repository access, so files listed by path and hash below can be read straight from `aec1c87`.

## 3. Applying the patch (five-section layout and line endings)

```
git -c core.autocrlf=false archive aec1c87 > src-aec1c87.tar      # extract twice: unpatched\, patched\
cd patched
git -c core.autocrlf=false apply --check --directory=01-CORE-ENGINE F-107-D1-PROPOSED.patch   # rc 0
git -c core.autocrlf=false apply --directory=01-CORE-ENGINE F-107-D1-PROPOSED.patch           # rc 0; no commit
```

The archive must be taken with `-c core.autocrlf=false` (committed bytes are LF; a converted extraction makes the patch fail). The source tar SHA-256 is `1ffc583877a29fd3e87ac4f0610a40b20bc67ab29bc8f91e0476d66c2539e79a`. The patched `audit_log.py` and the new test file are byte-identical to the 2026-11-28 patched files.

## 4. Results (details: `04-evidence-b3a/SUMMARY-aec1c87.md`)

| Platform | Tree | Passed | Failed | Notes |
|---|---|---|---|---|
| Windows 11, Python 3.12.10, pytest 9.1.1 | unpatched (repo root) | 2023 | 2 | both = F-122 Windows strict XPASS (fixed by PR #37) |
| Windows | patched (repo root) | 2054 | 3 | the 2 above + `test_post_crash_inspection` (cwd-dependent) |
| Windows | patched (from `01-CORE-ENGINE`, supplemental run) | 2055 | 2 | only the 2 F-122 XPASS in this one recorded Windows run |
| Linux, official Gate B VM (Ubuntu 24.04.5, Python 3.12.3, pytest 9.2.0) | unpatched | 1964 | 4 | F-138 fstat, F-122 POSIX XPASS, F-140 SSDP under UFW, one timing test |
| Linux VM | patched | 1995 | 5 | F-138, F-122, F-140, `test_post_crash_inspection` (cwd), F-092 A5 deadline (3.646 s in this log) |

Writer-order tests alone (32 tests), patched tree, 3 runs each: Windows 32/32 x3, Linux 32/32 x3. The patched tree collects exactly 32 more tests than unpatched on both platforms. **SSDP exception (Council COUNCIL-f107-packet-disposition-1204-r1):** both Linux default-suite runs collected `capabilities/tests/test_smart_home.py::test_scan_completes_without_error_and_returns_a_list`, which attempted a real SSDP multicast send (F-140) and recorded `EPERM` under UFW; successful transmission is not established. Council accepted these runs for this internal D1 review as a one-time exception to B3-a's hermetic-suite condition at this pin; no rerun is required. A future hermetic refresh must verify the node is deselected (the #45 `live` marker, or an explicit exclusion).

Interpreter trace (`04-evidence-b3a/trace/`): both trees 0 CRITICAL, 10 HIGH, 15 total; the two files are byte-identical. Every command and exit status: `04-evidence-b3a/COMMANDS.md`. No per-test collection diff exists; the +32 figure comes from aggregate outcome counts (2,088 vs 2,120 per platform).

Findings for the reviewer:
1. **Test portability defect in the patch's own test:** `test_post_crash_inspection` starts its child with `cwd=os.getcwd()`. From the repository root the child fails with `ModuleNotFoundError: No module named 'core'` (exit 1 instead of 73) on both Windows (`win-patched.txt:62`) and Linux (`linux-patched.txt:89`). It passed in the one supplemental Windows run from `01-CORE-ENGINE`; no Linux engine-cwd run was made. Not an AuditLog behaviour change. If fixing it requires changing the pinned patch, that goes back to Council under B3-a.
2. **F-092 A5 deadline overshoot (not attributed to the patch: the unpatched Linux run did not hit it, but one run cannot show it is patch-independent; cause unresolved):** the Linux patched log in this packet records **3.646 s** against the 1.2 s upper bound (`linux-patched.txt:56-57`); a separate 2.03 s figure was reported earlier in the session tracker; which run produced it was not recorded, and the recovered raw r4/r5 logs do not contain it. Council ruled TEST-TIMING with the cause unresolved (COUNCIL-f092-a5-deadline-candidate-1204-r1): a Low note on F-092, diagnosis brief commissioned. Disclosed on PR #1.
3. Shared baseline failures F-122, F-138, F-140 are fixed by open PRs #37/#38 and #45.

## 5. Caller census (r8, `03-census/CALLER-CENSUS-aec1c87.md`)

Re-derived at `aec1c87` with every line re-cited (r3), then corrected after the independent check `R-f107-evidence-verify-1204-r3` (r4). Changes from the 87aaf21 r2 census (r3-r7):
- `capabilities/reflection.py:73` reaches the writers (`run_project` -> `demo_harness` `MissionRunner.run` -> `run_step`).
- Both harnesses reach `verify_chain` through `Runtime.preflight()` (`demo_harness.py:545`, `memory_documents_integration_harness.py:81`); neither blocks on the result.
- The five direct test calls missed by the old lexical scan (`tests/test_h0.py:902,1133,1150`; `tests/test_review_regressions.py:255,263`) are listed; the AST scanner `census_scan_v2.py` finds them.
- `core/f108_launcher.py:140-141` (`serve` -> `launch_one` -> worker `Popen`) is what actually starts the worker, so it reaches the writers on POSIX only (on Windows no worker is spawned, `:133-138`); `core/bootstrap.py:190` default `main` runs preflight; `core/route_entrypoint.py:591` production `main` calls `supervise(payload)`.
- r4: indirect test drivers are listed (15 test files have driver calls, 6 of them with no direct AuditLog site), e.g. `capabilities/tests/test_reflection.py:8,25` and `tests/test_spawn_boundary_integration.py:109,199`. Driver rows are lexical: some calls hit fakes.
- r4: the `Runtime()` constructor count is 5 (r3 said 6 but listed 5).
- r4: error handling is qualified: a pre-dispatch audit write failure becomes `BLOCKED` (via the `_refuse` write) or `ESCALATED` (`mission_runner.py:898-930`); only post-dispatch failures, a failed `_refuse` write, and halt/scope/autonomy errors propagate. With the D1 patch, a raised COMMIT (`commit_ambiguous`, patched `audit_log.py:528-534`) can leave a committed OUTCOME row, so the action status must be read from durable state rather than assumed `UNKNOWN`.
- Current-source delta 87aaf21 -> aec1c87: in production source only `capabilities/demo_harness.py` citations moved (F-008). In tests, `capabilities/tests/test_demo_harness.py:66-95` adds a runtime/audit-close test (shifting the later AuditLog citations in that file; see the census), and AuditLog citations shifted in `test_objection`, `test_f108_proposal` and `test_patch`; `test_review_regressions` citations did not shift (its only insertion, at line 287, follows the AuditLog test). Details in the census.
- r5 (after `R-f107-evidence-verify-1204-r4b`): adds the driver routes `memory_documents_integration_harness.main()` -> `run_development_integration_harness` and the continuous-cycle outer loop -> `run_one_continuous_cycle`; traces `BLOCKED`/`ESCALATED` results through the F-108 worker and launcher (the route reply carries the real status, the launcher accepts only `dispatched`, so the attempt ends `uncertain`); qualifies the launcher's verification requirement (the legacy terminal branch skips the AuditLog read).
- r6 (after `R-f107-evidence-verify-1204-r5`): module-entry links for the F-108 launcher (`__main__` -> `serve()`) and worker (`__main__` -> `work()` -> `_work()`); the six `m.run()` driver calls in `tests/test_continuous_cycle.py` (665, 714, 781, 793, 836, 847) and its supervise -> `run_one_step` seam; `WITHHELD_AT_EXECUTE_RECHECK` is not terminal, so the outer loop keeps cycling up to `max_cycles`; all shifted AuditLog lines in `capabilities/tests/test_demo_harness.py` mapped.
- r7 (Council `COUNCIL-f107-packet-disposition-1204-r1`): helper-invocation edges in `test_objection.py` (288, 304, 349), `test_review_regressions.py` (269, 271) and `test_h0.py` (process writer launched at 1178, checkpoint-lock holder at 1215, thread writers at 860 and 897); BLOCKED/ESCALATED followed downstream: `MissionRunner.run()` stops the current plan (`mission_runner.py:739-743, 833-834`), the memory/documents harness asserts DISPATCHED (104-106), reflection turns the result into a true/false ground-truth check and moves on (74-78, 96-101); nothing persists an admission hold.
- r8 (after `R-f107-evidence-verify-1204-r7`): direct AuditLog sites reconciled against a grep of every `AuditLog(` line at aec1c87 (`03-census/auditlog-constructions-grep.txt`): 35 lines = 33 real constructions, each listed with every use (public and private attributes), plus 2 docstring mentions (`core/audit_log.py:157`, `tests/test_h0.py:870`). The scanner now follows each constructed object to all its uses in the same file; an object passed to a function in another file would not be followed (none found).
- Coverage standard (per that ruling): exhaustive for direct AuditLog sites, non-test modules reaching them and production paths; indirect TEST drivers are the reproducible scanner output plus known real routes, NOT claimed exhaustive (scanner limits are listed in the census).
- Counts: 11 non-test modules reach AuditLog; 13 test files have direct AuditLog sites.
- Observation (not a ruling), unchanged: no production caller reads `AuditWriteError.admission_hold`, `.stage` or `.outcome`.

## 6. Questions for the reviewer

Retained verbatim from the archived brief section 5 and Council B21-4.

Answer each: holds / does not hold / cannot determine, with evidence.

1. **Ordering:** can publishing the witness after INSERT+read-back and before COMMIT create a state that is WORSE for tamper evidence than today (e.g. witness line for a row that then fails to commit; row committed without a witness line)? Enumerate crash points between each step; for each, what do `verify_chain` and the next writer see?
2. **Append-only assumption:** with the service identity unable to rewrite or truncate the witness (`chattr +a` or equivalent), can any D1 code path require an operation the service cannot perform? Can a service-account attacker (or a bug) use the new unterminated-tail refusal to cause a denial of service that today does not exist (an attacker appends one byte without a newline)? Is that exposure acceptable versus the wedge it removes, and how does the operator recover without truncation?
3. **V2 read-back:** is re-hashing stored values inside the transaction sufficient to prove the witnessed hash equals what the verifier will compute? Any SQLite type-affinity, collation, integer/real, or text-encoding case (lone surrogates, NUL, very large ints, -0.0, NaN/inf) that passes V1+V2 yet fails later verification, or the reverse?
4. **Fault reporting:** after write/flush/fsync failures, rollback failure, or COMMIT raising, does the code report "uncertain" rather than success? Can a caller mistake an ambiguous result for success and proceed (see `mission_runner` call sites)? Is the admission-hold behaviour fail-closed?
5. **Concurrency:** process lock plus cross-process lock plus SQLite locking: any deadlock, lock-order inversion, or window where two writers interleave checkpoints and rows?
6. **Permission evidence:** is the supplied target-OS proof plan (disposable file, service identity appends but cannot rewrite/truncate, `lsattr`/ownership/modes) sufficient to show the production boundary holds? What would you add (mount options, container/overlay behaviour, root-owned directory vs file attribute, backup/rotate procedures that need truncation)?
7. **What D1 does NOT fix** that a reader of the register might assume it fixes (F-103 simultaneous deletion of DB and witness is untouched; wedge by external actors; clock/timestamp trust).
8. **Frozen-module risk:** is the diff the minimum necessary? Any unrelated behaviour change?

### Additional scope required by Council B21-4 (retained verbatim)

Beyond questions 1-8: (a) the **parent directory and every replacement-capable ancestor** of the witness: ownership, mode/ACL, whether the service identity can rename the proof directory or substitute a path, symlink and mount behaviour, and whether the measured service token matches the intended deployment identity (the r2 probes test replacement inside the directory only); (b) the actual `rb` tail read and the append/refusal probes in the proof plan; (c) crash and power-loss limits (no power-loss claim is made); (d) whether exception details or caller behaviour could bypass the proposed admission hold (the hold is an error signal, not a persisted latch); (e) keep CP-11 anchoring, A/B implementation and C recovery as separate decisions.

## 7. Pending gates (not satisfied by this packet)

- **Independent verification of this packet** (evidence and census). Not done.
- **Target-OS permission proof: NOT RUN.** Separate gate under Aditya's host scope, disposable files only, never the production witness. The VM runs here are default-suite runs as an ordinary user, with the disclosed SSDP exception (section 4); they do not establish `chattr +a` behaviour or deployment permissions.
- Any implementation still requires the integrated A/B v5, C v3 and D1 decision **and** a separate bounded DEC-13 reopening ruling. Javed reviews and merges any eventual PR.
- If master moves past `aec1c87` before reopening, applicability and the runs must be refreshed at the new pin (B3-a).

## 8. Review context listed by path and committed-byte hash (read at aec1c87; unchanged since 87aaf21)

| Path at aec1c87 | SHA-256 (committed bytes) | Size | Git blob |
|---|---|---|---|
| `01-CORE-ENGINE/core/bootstrap.py` | `0e4c948a2c15831b532f03a054188f288503dac137bb88798997db5c6848c8d1` | 8,759 | `046f45cdfcf1246c9127635526c0d1e970a0c2ca` |
| `01-CORE-ENGINE/core/route_entrypoint.py` | `1239b9a06b3b5756ec15a83066e7c8bc678d156e1a417404c21f6ba1b94709dd` | 31,939 | `db8203626050378ba05447f9f2eeb6fcc4612c68` |
| `01-CORE-ENGINE/core/mission_runner.py` | `e3c059d127e01cff4374dd0353f6a668c9d7ce93cd92a659b1c00604139b2d7d` | 94,572 | `491133ebf037a2d80e9da969d79fb54d107d27d7` |

`MANIFEST.md` lists every file in this packet with its role and independence label. `SHA256SUMS` covers every file except itself.
