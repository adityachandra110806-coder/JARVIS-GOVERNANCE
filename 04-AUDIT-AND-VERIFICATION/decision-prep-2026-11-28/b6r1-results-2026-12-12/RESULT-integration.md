# RESULT: B6 R1 integration (2026-12-11)

Status: DONE with 2 open items. 26 cherry-picks + 1 CLAUDE.md commit, linear. 1 mechanical conflict resolved. Tests: 16/17 targets green; test_r1_constructor_allowlist.py has 2 failures from a WP-B x WP-C stacking interaction that needs a decision (not fixed). Separately, a WP-C defect in morning.py `_s_evidence` was found and is reported, not fixed.

Worktree: D:\jarvis-work\b6r1\integ, branch b6r1/integration (local only, not pushed, no merge commits)
Base: m1/review-fixes @ 451ae275c22f702ee703a98319feab8c74a3ea90 (as expected)
Method: `git cherry-pick -x`, one commit at a time. `git rev-list --merges --count 451ae27..HEAD` = 0; 27 commits.

## Cherry-picks (old -> new)

| # | WP | Source | New SHA | Note |
|---|---|---|---|---|
| 1 | A | f2a18966c024b570c1cad49d2e2c3e44b9e9192e | 42c701f8ef58176bc7587a9f94016a293120bf01 | clean |
| 2 | A | 5b491b0bdf9c2fee3dd6a68f7daf77c55b23d4f6 | 18522b16b5072f708ea6e5eea3119f10239b6c48 | clean |
| 3 | P1 | e88029bb2401739c828667282d9ef3130ed631a9 | 5c6b5b0c284f9b886c0dc0832e191d66d5a68e4c | clean |
| 4 | P1 | 2613c27fc9935631be7521271147c0e6400b8092 | dc36c70464d677b0bdac925b5d883ac39694c822 | clean |
| 5 | X | 5a5d7d29dd0b01f112205019db30e72e49f83ec3 | 96e680b37285ccb04b99cadee2ce71d9f445d4ca | clean (bootstrap.py auto-merge) |
| 6 | X | 0c860ffae90c3c15c7fe266926586a284a2e4480 | 17cd4038cb46142011ebc3a59971672b3763ec1d | clean |
| 7 | D | e62e78ff62bdfd6ab2f7d728396d1db648e852a5 | c1029c2764c9e961e55f2fedbfe8614341719354 | clean |
| 8 | D | 15cabe08b009dfc602fb63ca77c4e52503e49b4e | 73a9088f350021d3a6626324b513ee9c55a31c4e | clean |
| 9 | D | 0ecc13794b524a50151af4b111564441fdf0ee4c | fe4a78907df5bafea07b07748d541e281f8df691 | clean |
| 10 | D | c9d8d2493695a8e501f634f74cd605d14e8fda14 | ce63a73d9046ad1e3c8b56c2c1574b4f7c47667f | clean |
| 11 | B | 2adb399f724cae62b9fda1b12f5ccd8e3252a1ee | b742cf38f2c7c399a1cd176eae7641a8ce7dba21 | clean |
| 12 | B | a7ffec205cab53870ec6d63cda7d0929c65cdd6e | b330dd8ee45f18695723eed4a08691aac05ce569 | clean |
| 13 | B | 70f07403206a888affa9ecf30b2d57893de51dd7 | 7466777ab582fd5617636ddee318c700a10ddb32 | clean |
| 14 | B | dd173092e70b934f54f480315ae2a5a8f717432d | df4429e9751294010c48ce97e4d53d7fa57e4d23 | clean |
| 15 | B | 33f5bf2840c601c95c7afcb04d6b5b2e66605d92 | 01bdddbc6e409ef9d51e7cad2c83df2bcaa32e1f | clean |
| 16 | C | f94f0acef7303af752c9ce53aa595ee9312fae5f | 6231969d2997d342bcb33f315fbda8e9722fa6fb | clean |
| 17 | C | 68e17477d07be9af8d93bfe5d76cb64489918712 | 892d6f7494cfa0dc6c5e525b5e8395812d08b1ad | clean |
| 18 | C | 0986fd1f290f728bef76e9cb02b7670c1f67783a | ad7f94812f11931c4640e3f1ed0f85cfe3a1b60f | clean |
| 19 | C | 1ff27309045db6bfcfe51f804da42d23aea34fd0 | 476a5fa1a7aa3c875db5a16eda8805eeb4e14838 | clean |
| 20 | C | 197a38952b2fc446ad28a28356a647fc812a9402 | adf2d67da8b5fa64d181140f0e061daf282eb96c | clean |
| 21 | C | 7265d84931016a84255af8730448e3c51cec66ae | b80dec69df16b51a03d5ca80ef00453a8ca02bbc | clean |
| 22 | C | 7b1428714ca9dfaa557612e5c050fb197536d8e6 | 54d4662e7a0904bf9b6f744a4eda6442fecad563 | clean |
| 23 | C | e30c7fa0a270be4b0c9243d565e72a6fd8d53de6 | c1aa043110fc108d7ba8963ca2e9a4c4fe3e7ccd | CONFLICT (morning.py), resolved mechanically, see below |
| 24 | C | fa0957cf22ce3f1a1c879f4a05ccdf11588ead53 | b85f24ec0ddacbabf617567eeae545aa6c89b79b | clean |
| 25 | E | a96a6b8f94993c0c3b7e94e9a082ae50160c2986 | e3a95b26ae42781eda7ac925d978d1f2775d7bbb | clean (expected conflict did not occur, see below) |
| 26 | E | 90922076e56db48a25e5bb0346f448ec272aed5b | d16633f839a13465aa4d581aa121a99f817540f7 | clean |
| 27 | - | CLAUDE.md Council rulings | 879dad23a1b28d2fbf63dd59a5dca1857d53908d | new commit |

C list check: `git log --oneline e955839..fa0957c` = 11 commits: the 9 WP-C-own above plus the WP-B duplicates 12f0b24 and a02dbdc (skipped; their originals 70f0740/dd17309 are in the stack). Nothing else is WP-C-own.
E: af11832 (WP-B unit import) dropped as instructed.

## Conflicts and resolutions

1. e30c7fa, 01-CORE-ENGINE/jarvis_platform/report/morning.py, in `main()`:
   - HEAD (451ae27, m1 review fixes): `src = sources if sources is not None else Sources(data_dir=opts.get("data-dir"))` (the trusted in-process `sources` parameter).
   - WP-C: `src = Sources(data_dir=...)` followed by a new `try: return _main_records(task_id, src, opts) except R1StateMissing/R1Undetermined -> EXIT_CONFIG`, and the rest of `main()` moved into `_main_records(task_id, src, opts)`.
   - Resolution (mechanical, both intents kept): HEAD's `src = sources if sources is not None else Sources(...)` line, then WP-C's try/except wrapper and `_main_records` split unchanged. `_main_records` uses only `src`, never `sources`, so the HEAD behaviour is preserved. py_compile OK; no markers left.
2. a96a6b8 (E) onto 451ae27 at the end of tests/deploy_nightshift/test_nightshift_host_scripts.py: the predicted conflict did NOT occur (git's merge applied it cleanly). Checked the result: 451ae27's variant dict (with the `released-*` entries) and its asserts (`assert not marker.exists(), ...`) are intact, and E's E-T10/E-T6 block is appended after them unchanged. This matches the resolution prescribed in RESULT-E.md / REVIEW-E.md.

## CLAUDE.md (commit 879dad2)

Applied by script (C:\Users\DELL\AppData\Local\Temp\claude\s\048233859787\scratchpad\apply_claudemd.py) that extracted the ruled text directly from COUNCIL-claudemd-b6r1-r1-RULING.md, so no hand retyping.
- P1 APPROVE: appended to the Bootstrap bullet. Verbatim: yes.
- WP-X AMEND: line 194 replaced by the two ruled bullets. Verbatim: yes (both).
- WP-E Environment AMEND: variable block line -> `JARVIS_STATE, JARVIS_CODEX_BIN, JARVIS_SYSTEMCTL_BIN`; R1 Stage 5 template bullet inserted after the WP-X bullets; DB paragraph second sentence opening -> "In the legacy layout, the audit and autonomy DBs are at `/srv/jarvis/data/jarvis_*.db`;" (rest of the paragraph untouched). Verbatim: yes (all three).
- WP-E deployment status AMEND: the three bullets (old lines 251-253) replaced by the two ruled bullets. Verbatim: yes.
- WP-E runbook count AMEND: parenthetical replaced; the old two-line wrap (lines 262-263) becomes one line because the ruled parenthetical contains no line break. Verbatim: yes.
- WP-E JARVIS_STATE runtime semantics DEFER: NOT applied. Pending re-submission to Council now that WP-C has landed in this stack (Council asked to verify selection, refusal, protocol-2-manifest-requires-R1 and DB path rules against landed code).
- Mechanical check: `git diff` = 9 insertions / 9 deletions, CLAUDE.md only. Every removed line is one of the ruled targets and every added line is a ruled line (or the ruled substitution inside the DB paragraph / the See-runbook line). No other line changed. Trailer as instructed.

## Tests (Windows, one target at a time, tip 879dad2)

TMP/TEMP = D:\jarvis-work\b6r1\pt\integ; `--basetemp D:\jarvis-work\b6r1\pt\integ\btN`; run from 01-CORE-ENGINE with `python -m pytest -q -p no:cacheprovider -rfE`. Logs: D:\jarvis-work\b6r1\pt\integ-logs\ (SUMMARY.txt + one log per target). The globs test_state_protocol*.py, test_state_client*.py, test_safety_reader*.py each matched a single file.

| # | Target | Result |
|---|---|---|
| 01 | tests/test_preflight_roles.py | 88 passed (dry-run test_t11 failure is gone, fixed by C's 1ff2730 as Council Q2 said) |
| 02 | tests/test_bootstrap.py | 231 passed, 3 skipped |
| 03 | tests/test_codex_disabled.py | 50 passed, 1 skipped |
| 04 | tests/test_safety_layout_v2.py | 89 passed, 27 skipped |
| 05 | tests/test_cp0708_enroll.py | 200 passed, 1 skipped |
| 06 | tests/test_state_writer.py | 112 passed, 1 skipped |
| 07 | tests/test_state_protocol.py | 31 passed |
| 08 | tests/test_r1_runtime.py | 49 passed, 3 skipped |
| 09 | tests/test_r1_constructor_allowlist.py | **2 FAILED**, 11 passed |
| 10 | tests/test_state_client.py | 44 passed |
| 11 | tests/test_safety_reader.py | 40 passed |
| 12 | tests/test_deploy_runbook_sync.py | 29 passed |
| 13 | tests/deploy_nightshift | 92 passed, 2 skipped |
| 14 | tests/platform/deploy | 46 passed, 1 skipped |
| 15 | tests/platform/daemon | 173 passed, 5 skipped |
| 16 | tests/platform/test_r1_platform_wiring.py | 22 passed, 3 warnings |
| 17 | tests/platform/report | 71 passed |

### Failure 1-2 (stacking interaction WP-B 33f5bf2 x WP-C C-T24 allowlist): needs a decision, NOT fixed
- `test_c_t24_every_store_constructor_hit_is_allowlisted`: unknown hits `core/state_writer.py:931 StateWriter._sweep_pass_admitted: _open_campaign_state_with_retry` and `:939 StateWriter._sweep_pass_admitted: RecoveryReservationStore`.
- `test_c_t24_stable_allowlist_entries_still_match`: stale entries `StateWriter._v_sweep_pass _open_campaign_state_with_retry` and `StateWriter._v_sweep_pass RecoveryReservationStore`.
- Cause: WP-B's F-ALIGN-3 commit 33f5bf2 (here 01bdddb) split `_v_sweep_pass` into a wrapper that writes the journal line and a new `_sweep_pass_admitted` that now holds the two constructor calls. WP-C's branch does not contain 33f5bf2 (`merge-base --is-ancestor 33f5bf2 fa0957c` = no), so its allowlist (tests/test_r1_constructor_allowlist.py:141-144) still names `_v_sweep_pass`. Same two calls, same writer role, only the enclosing function name changed. Neither branch fails alone.
- Not fixed because the test says allowlist entries change "only under review" (reviewed C-T24 guard). Proposed fix: one small commit changing the function name in those two entries from `StateWriter._v_sweep_pass` to `StateWriter._sweep_pass_admitted` (reason/reach unchanged), with reviewer or Council sign-off.

### Defect found in WP-C (not an integration conflict): morning report `_s_evidence`
WP-C e30c7fa (here c1aa043) changed the tail of the per-step loop in jarvis_platform/report/morning.py from `if not audit_available / elif rows / else: "the audit log has no row for it"` to `if / elif rows: ... ` followed by a NEW, separate `if cid in audit_rows_truncated: ... else: "the audit log has no row for it"`. Result: every step that HAS audit rows (and every step when the audit log is unavailable) now also prints "correlation id X; the audit log has no row for it", contradicting the "audit seqs ..." line. The intended shape is probably `elif cid in truncated: ... else: no-row`, or the truncation note nested under `elif rows:`. tests/platform/report (71 passed) does not catch it. Present identically on b6r1/c-client fa0957c, so it is WP-C's own code. Needs a WP-C fix + review; not touched here.

## Enroll script

`git cat-file -p 879dad2:01-CORE-ENGINE/deploy/cp0708/jarvis-safety-enroll` (git blob, LF) sha256 = 1e9bc3c135dfe5d472326073d090c0972b476d500f8582309c708095c2e197b1 (matches the value at c9d8d24 and the dry run).

## FINAL TIP

879dad23a1b28d2fbf63dd59a5dca1857d53908d (branch b6r1/integration; not pushed). Not yet green: 2 C-T24 allowlist failures await a decision (above).
