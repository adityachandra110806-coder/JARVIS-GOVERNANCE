# Register candidates: still-open audit HIGHs (owner decision 7, 2026-12-10)

**STATUS: DRAFT, NOT REGISTERED.** Nothing goes into FINDINGS.md until Aditya approves this list (each candidate: APPROVE / EDIT / REJECT). F-numbers are assigned at registration (the register's last number is F-146).

- Source: ISSUES-BY-SEVERITY.md (audit of c888993), checked against the fixed code at 3b2c206 (FIXES-SUMMARY.md).
- Only HIGHs still open at 3b2c206 are listed. Fixed ones (H0, H2, H3, H5-H10, H12-H15, H17, H18) are recorded as fixed in the audit records and are not registered.

| # | Proposed title | Audit ref | Still open at 3b2c206 because | Overlaps existing | Suggested severity |
|---|---|---|---|---|---|
| C-1 | Platform has no Tier-3 approver in production; no Tier-3 flow can complete (fail-closed) | H1 | `__main__.build_daemon` wires no approver; the BrokerApprover works but is not wired; F-102 broker S2-S6 not built | F-102 (design/implementation) | High (capability gap, safe) |
| C-2 | Platform tools have no kernel-recorded risk tier (`core/tool_registry.py`); the tier floor lives only in platform code | H4 (residual) | The fix added a floor in the platform's planner adapter and dispatcher; the kernel still trusts self-declared tiers for unknown actions. Adding entries is a kernel change | F-030 (tier backstop covers 4 of 14 actions): could be recorded as an extension of F-030 instead of a new entry | High |
| C-3 | No sandbox for model-written code (code_run, code_fix_loop, app_run, approved pytest) | H11 | Confirmed again on 3b2c206: code_run reads/writes outside the workspace and opens sockets. Part 4 adds best-effort containment (not a security sandbox); real isolation needs WSL2/Docker | none | High |
| C-4 | Kernel preflight requires `JARVIS_CODEX_BIN` / `JARVIS_SYSTEMCTL_BIN`, which no env file sets, so a correctly built host fails preflight | H19 | Not fixed (kernel/deploy) | F-105 ("remaining deploy ..." executable bindings): likely the same; recommend adding evidence to F-105 rather than a new entry | High |
| C-5 | Platform backing stack (Postgres+pgvector, Redis, MinIO, metrics) is unwired and has never run against a real service | H21 | `build_daemon` uses SQLite + in-memory bus; no Docker here | none | High (roadmap/evidence gap) |
| C-6 | Memory "semantic" search is lexical; no real embedding model | H22 | HashEmbedder is the default (Part 4 replaces it with an improved lexical n-gram/TF-IDF embedder, still not semantic) | none | Medium-High (claim accuracy) |
| C-7 | World Model and ambient presence are not wired in production; world_alert initiative cannot fire | H23 | Not wired at 3b2c206 (Part 4 wires them) | none | High until wired |
| C-8 | No platform capability has completed a real task against a real backend; provider scoring never run for real | H20, H24 | Needs keys, accounts and devices (resource gap); every pass is fake or SIMULATED | none | High (evidence gap) |

**Recommendation:**
- C-2 and C-4: record as evidence added to F-030 and F-105, not as new findings.
- C-6 and C-7: register only if Part 4 does not close them.
- C-1, C-3, C-5 and C-8: register as new entries.

**Aditya:** reply with your decision for each candidate (e.g. "C-1 approve, C-2 add to F-030, ..."). Claude then edits FINDINGS.md on a branch, which goes into #80, for Javed.

## Added 2026-12-10 (not an audit HIGH; for Aditya's awareness)
- **C-9 (suggested Medium):** vision.describe_image and vision.describe_video upload workspace files to a remote vision API at **tier 0** under the fs.read scope, so there is no approval and it runs even at the lowest autonomy. This is the same privacy concern as vision.look, which the fixes raised to tier 3. It was found by the computer-control builder's scope review (SCOPE-REVIEW-31.md). Option: raise them to tier 2 or 3. This needs Aditya's decision; nothing has been changed.
