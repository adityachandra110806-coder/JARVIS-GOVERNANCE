# Auditor probes, before vs after (2026-12-10)

- **Before:** c888993, worktree wt-platform.
- **After:** fix/platform-audit-1210 7527a42, worktree wt-integrate.
- **Probe scripts:** C:\Users\DELL\AppData\Local\Temp\claude\s\664474459288\scratchpad\.
- **What was used:** the real platform code, with SIMULATED operators, a fake provider, a fake runner or a fake HTTP client where needed. No real LLM, Home Assistant or WhatsApp was used.

| Probe | Before | After |
|---|---|---|
| exp_fail_as_success: refused infra.heal | mission `done`, audit outcome `ok` | mission `failed`, audit outcome `error ToolSafetyRefused` |
| exp_fail_as_success: lock opened via a tier-2 action | `done` | `failed` (escalated) |
| exp_fail_as_success: invented reviewer "LLM-made-this-up" | heal ran (`ok: True`) | refused |
| exp_tier_bypass: tier-2 `python -m pytest` on model-written code | mission `done`, no approval asked | refused below tier 3 ("use terminal_admin") |
| exp_tier_bypass: tier-2 `python -m pip install` | argv reached the subprocess runner | nothing reached the runner |
| p2_e2e D: forged `risk_tier: 0` on app_run | 3 planner calls; "dispatch raised"; prompt tools "(none)" | stamped tier 3; denied at approval: "awaiting approval: no approver configured (F-102 pending)"; 1 planner call; prompt lists tools with tiers |
| p2_e2e E: made-up action `rm_rf_everything` | accepted by the planner, reached dispatch, 3 planner calls | "PlanRefused: not in allowed tools", 1 planner call |
| probe_batch2 hang: repeat_s=1e-9 | still running after 10 s | refused at creation; returns in 0.1 s |
| probe_batch2 poison: repeat_s="abc" | check_due raised TypeError; the good reminder never fired | bad row isolated; the good reminder fired |
| probe_batch2 smarthome: generic/script/button/device_id bypasses | all `ok`; 6 POSTs sent | all refused (tier 3 required); 0 POSTs |
| probe_batch2 sync: empty HMAC key, future timestamp | accepted; the future change won forever | empty key refused (ValueError); future timestamps rejected (fixer's run, FIX-P4B.md) |

The probes for P3/P6 (preflight bypass, halt keeping the API up, exit codes, cooldown after restart) were re-run by the P3/P6 fixer on its branch; see FIX-P3-P6.md. The same code is in the integrated branch, which passes the tests covering each of them (tests/platform: 677 passed, 15 skipped).

## CORRECTION and final re-run on the pushed HEAD 3b2c206 (02:58)
The table above was produced on 7527a42, which is BEFORE the review fixes. `probe_p4cap1.py` and `p6_live_server.py` had not been re-run on the integrated code at all; p6 had only been run on the P3/P6 branch.

All 4 named probes plus the exp_* probes were then run on the final pushed HEAD 3b2c206:
- **before:** a temporary c888993 worktree;
- **after:** D:\jarvis-work\bundle\platform.
The probe copies hard-wired to the auditor's removed worktree were re-pointed; every `res[...] = ...` line in probe_p4cap1 was wrapped so a clean refusal is recorded instead of aborting the run, and that wrapping was applied to both copies.

| Probe (3b2c206) | Before (c888993) | After (3b2c206) |
|---|---|---|
| probe_p4cap1: tier-2 `python -m pip install` | accepted | refused below tier 3 |
| probe_p4cap1: tier-2 `python -m pytest` | ran | refused below tier 3 |
| probe_p4cap1: bad params (fix-loop iterations -1, terminal timeout -1/"x") | raw ValueError/TypeError/FileNotFoundError | clean ToolError refusals |
| probe_p4cap1: security_scan on planted secrets | 2 found | 4 found (incl. GITHUB_TOKEN) |
| probe_p4cap1: tool call with no principal | ran | refused (missing required scopes) |
| probe_p4cap1: code_run writes outside the workspace | yes | **yes, UNCHANGED** (sandbox deferred) |
| probe_p4cap1: `app_write_files_in_prod` | false | false. **Probe artifact:** the probe builds its own dispatcher from discover_tools()+ops_specs() (the old wiring); the real `production_dispatcher()` has app_write_files + bound build tools (56 actions, checked directly). |
| p6_live_server: provider unset | exit 1, raw PlanRefused traceback | exit 78, clear config message |
| p6_live_server: /api/chat on this ADVISORY host | 200, a mission created without preflight | 503 "missions unavailable: preflight refused ..."; 0 missions created |
| p6_live_server: /api/audit after start | empty | "daemon.refused" row written |
| p6_live_server: chat after halt | 200, a mission created | 503 "halted by kill switch" |
| p6_live_server: auth / CORS / autonomy raise / LAN bind / approvals | correct | same (unchanged, correct) |
| exp_fail_as_success, exp_tier_bypass, p2_e2e_fixed, probe_batch2 hang/poison/smarthome | (see table above) | identical results on 3b2c206 |