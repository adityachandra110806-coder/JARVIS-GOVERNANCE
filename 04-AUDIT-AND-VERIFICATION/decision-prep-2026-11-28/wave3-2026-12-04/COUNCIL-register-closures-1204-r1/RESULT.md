RULING: Credit the official Gate B PASS and hold F-092 closure pending the required review record, partially close F-017 for Linux link-test coverage, and confirm Low severity for F-138, F-139, and F-140 with the merge conditions below.

Ruled by: Council (delegated by Aditya, G-3). Second-person check pending with Javed. Aditya may overrule. (`JARVIS-OPEN-DECISIONS-2026-11-27.md:157–161`)

## 1. F-092 — Gate B satisfied, closure pending review

**CONFIRMED.** PR #1 merge commit `b592535` is an ancestor of the required checkout, `aec1c87`. Aditya designated the Ubuntu 24.04.5 VM runs as the official G-1(b) Gate B. The logs show 40/40 A1–A10 cases in each of five runs on `56ab895`, `aec1c87`, and combined tree `57a3ece`. The VM also recorded HALT refusal and reboot passes. The owner accepted the documented VM deviations, including NAT, bundle installation, and a fixture-only Test 10. (`JARVIS-OPEN-DECISIONS-2026-11-27.md:253–254,286`; `GATE-B-VM-SUMMARY.md:1,7–9,24–31`; `t1-f092-f017.log:1–19`; `r1-master.log:27–32`; `r3-combined.log:26–31`; `COUNCIL-f093-o2v3-disposition-1204-r1/RESULT.md:18`)

**INSUFFICIENT EVIDENCE** for Javed’s recorded review and a passing independent implementation security review covering the merged drain and accepted evidence. G-1(b) requires Javed’s review, and the later P1 ruling expressly retains the independent security review and Council disposition. Record the Gate B pass now. Close the remediation row once those reviews are evidenced and any material findings are resolved. UNC-009 remains open for causation. (`JARVIS-OPEN-DECISIONS-2026-11-27.md:26,286,304`; `COUNCIL_RULING_F092-remedy-design.md:9,21–23`; `COUNCIL-f094-design-auth-1204-r1/RESULT.md:15`; `FINDINGS.md:275`)

**Exact register wording now**

> **OPEN — fix merged in PR #1 (`b592535`); official Linux Gate B PASS credited 2026-12-04.** On Ubuntu 24.04.5 VM `jarvis-gateb2`, F-092 A1–A10 passed 40/40 in each of five runs on `56ab895`, `aec1c87`, and combined tree `57a3ece`. HALT refusal and reboot checks passed within the owner-accepted VM scope. Closure awaits the recorded Javed review and independent implementation security review. The original transport-failure mechanism remains unconfirmed under UNC-009.

Once the review condition is met, replace the status with **“CLOSED — bounded unauthenticated-body drain merged in PR #1 and verified within the owner-accepted Linux Gate B scope”**, cite the review record, and retain the UNC-009 sentence. Production-host evidence remains under B4, and the F-093 PARK and F-094 holds continue to govern activation and Stage 15. (`COUNCIL_RULING_F092-remedy-design.md:21–23`; `JARVIS-OPEN-DECISIONS-2026-11-27.md:286,292,303–304`)

## 2. F-017 — PARTIALLY CLOSED, High

**CONFIRMED.** The Linux symlink/hardlink self-skip gap is resolved for the tested VM. None of the reported skips was a link-creation self-skip. The initial run’s 74 skips included two other causes, missing `pdftotext` and the IPv6-zone resolver case. The initial run also recorded the separate F-138 pytest capture failure in a hardlink regression. The extended-length Windows path correction was already recorded. (`f017_rs_skips.txt:30–42,50–74`; `r1-master-aec1c87/suite.txt:72–97`; `r2-combined-4461ef1/suite.txt:88–112`; `r3-combined-57a3ece/suite.txt:31–55`; `FINDINGS.md:128`)

**INSUFFICIENT EVIDENCE** to close either permission sub-claim. ScopeGuard still calls `os.access(W_OK)` for protected entries and their parents. The Linux logs supply no NTFS ACL evidence. The positive ScopeGuard tests cited here simulate protection, and all three VM preflights returned `scope_guard_os_enforced = False`. The VM’s HALT-file permission-denial result concerns the KillSwitch. (`01-CORE-ENGINE/security/scope_guard.py:282–307`; `01-CORE-ENGINE/tests/test_h0.py:274–332`; `01-CORE-ENGINE/tests/test_fable_periph_scope_guard.py:266–285`; `r1-master-aec1c87/preflight.txt:4–5`; `r2-combined-4461ef1/preflight.txt:4–5`; `r3-combined-57a3ece/preflight.txt:4–5`; `GATE-B-VM-SUMMARY.md:24`)

**Exact register wording**

> **PARTIALLY CLOSED — High.** Linux-host symlink/hardlink self-skip verification is complete on the 2026-12-04 Ubuntu Gate B VM. The Windows extended-length path sub-claim was resolved previously under CR-4/F-075. OPEN: the NTFS `os.access(W_OK)` limitation and positive ScopeGuard `os_enforced=True` evidence under real permissions without monkeypatching. VM preflight reported ScopeGuard advisory. F-006’s production Linux enforcement evidence remains due.

Close the NTFS sub-claim on direct Windows/NTFS ACL evidence. Close the positive ScopeGuard sub-claim when an unmocked run under the intended service identity demonstrates real write and replacement denial for the protected paths and reports `os_enforced=True`. Preserve the existing preflight and production-host requirements. (`FINDINGS.md:83–91,128`; `01-CORE-ENGINE/security/scope_guard.py:282–307`; `JARVIS-OPEN-DECISIONS-2026-11-27.md:286,303`)

## 3. F-138, F-139, F-140 — Low, conditional closure

The three findings concern test isolation, test coverage, and default-suite selection. The reviewed fixes are test-only, with register edits in #45. The recorded owner-approved order is **#45 → #46 → #47**. The pytest pin in #47 follows the #45 fix. (`R-crosscheck-code-prs-1204-r1/RESULT.md:14–27`; `JARVIS-MERGE-ORDER-2026-12-04.md:11–12`)

### F-138 — Close after corrected #45 merges

**CONFIRMED.** The scoped fake fixes the pytest 9.2 capture collision, and the combined VM run passed with capture enabled. The current #45 assertion records a temporary-file `open()`. The independent review demonstrated that the test could still pass if the descriptor check ran after a payload write. Before merge, require an assertion that the injected `fstat` branch was reached and that no payload write preceded rejection. Preserve the rejection and cleanup assertions, and verify the corrected test on pytest 9.2.0 with capture enabled. (`baseline-and-trace.txt:30–52`; `bca917c:01-CORE-ENGINE/tests/test_a3_bounded_execution.py:569–601`; `01-CORE-ENGINE/core/executor.py:165–190`; `R-crosscheck-code-prs-1204-r1/RESULT.md:16–19,27`; `r3-combined.log:21–23`)

**Exact register wording after merge**

> **CLOSED — Low.** PR #45 fixed pytest 9.2 capture interference by limiting the `os.fstat` fake to the executor’s temporary descriptor and restoring the patch before capture. The regression verifies that the descriptor check is reached, rejects before payload writes, and cleans up. Verified on pytest 9.2.0 with capture enabled.

### F-139 — Close after #46 merges

**CONFIRMED.** On the original Ubuntu VM tree the IPv6-zone case skipped because the resolver rejected the hard-coded `eth0` zone. #46 prefers an existing loopback interface, retains the real resolver precheck and the rejection-before-socket assertion, and the case no longer appears in the combined VM skip list. Close when Javed verifies that the reviewed test lands. Limit the coverage statement to the verified Ubuntu environment. (`r1-master-aec1c87/suite.txt:96–97`; `a5431b8:01-CORE-ENGINE/capabilities/tests/test_research.py:618–655`; `R-crosscheck-code-prs-1204-r1/RESULT.md:21–23`; `r3-combined-57a3ece/suite.txt:31–55`)

**Exact register wording after merge**

> **CLOSED — Low.** PR #46 replaced the hard-coded IPv6 zone with host interface selection, preferring loopback. The IPv6-zone case ran on the Ubuntu Gate B VM in combined tree `57a3ece` and retained its assertion that the request is rejected before socket creation. Hosts whose resolvers reject the fixture still report a skip.

### F-140 — Close after #45 merges

**CONFIRMED.** The unmarked test attempted a real SSDP multicast send and failed with `EPERM` on the firewalled VM. Option A adds `@pytest.mark.live` and preserves the real call and list assertion. Both default pytest configurations deselect it. F-140 is ready on its merits and shares #45’s merge condition with F-138. (`r1-master-aec1c87/suite.txt:46–71`; `bca917c:01-CORE-ENGINE/capabilities/tests/test_smart_home.py:5–15`; `bca917c:FINDINGS.md:329`; `01-CORE-ENGINE/pytest.ini:22`; `pytest.ini:11`; `R-crosscheck-code-prs-1204-r1/RESULT.md:16–19`)

**Exact register wording after merge**

> **CLOSED — Low.** PR #45 implemented owner option A by marking the real SSDP multicast scan test `live`. The default Stage 8 hermetic baseline deselects it. Explicit live selection retains the real scan and list assertion. Stage 11 firewall policy is preserved.

## DISSENT

The case for immediate F-092 closure is that the fix is merged and the owner accepted the exact Linux gate previously outstanding. That supports recording the Gate B pass today. The later Council record still calls for the independent implementation security review, and G-1(b) separately calls for Javed’s review. This read-only ruling used existing test logs. Direct access to the PR #1 comment was unavailable, so its attribution comes from the owner record and the matching governance summary. (`JARVIS-OPEN-DECISIONS-2026-11-27.md:26,286,304`; `GATE-B-VM-SUMMARY.md:1`; `COUNCIL-f094-design-auth-1204-r1/RESULT.md:15`)

## QUESTIONS FOR JAVED

- Can you link your PR #1 review and the independent implementation security verdict covering the merged drain and the accepted Gate B evidence? (`JARVIS-OPEN-DECISIONS-2026-11-27.md:26,286`; `COUNCIL-f094-design-auth-1204-r1/RESULT.md:15`)
- What evidence can you supply for F-017’s NTFS ACL behavior and its unmocked positive ScopeGuard result under the intended service identity? (`FINDINGS.md:91,128`; `r3-combined-57a3ece/preflight.txt:4–5`)
- Can you confirm the final #45 head asserts the injected `fstat` hit and rejection before payload writes, and that #46 retains the exercised IPv6-zone case before #47 lands? (`R-crosscheck-code-prs-1204-r1/RESULT.md:16–27`; `JARVIS-MERGE-ORDER-2026-12-04.md:12`)