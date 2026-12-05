# A5 repeat (2026-12-05; Claude; NON-INDEPENDENT)
Authorized by COUNCIL-f092-a5-trace-result-1204-r1b (repeat only the loaded/aec1c87 block, 50 traced + 20 plain, quiet host, no pauses or concurrent jobs, extra probes).
- Host: no Codex jobs, no agents, no test suites running; the official VM jarvis-gateb2 was powered off; only the clone jarvis-a5trace ran (the two Codex desktop-app server processes stayed idle). No pause.
- Guest: Ubuntu 24.04.5, 2 vCPU, Python 3.12.3, pytest 9.2.0; HALT present, jarvis.service disabled/inactive; 120 s settle, then two python busy loops (load 1.37-2.27).
- Tree t-aec1c87, cross_device_sync.py sha256 94c33f82...e5e7 (unchanged). Wrapper a5_trace2.py: test-side only - adds a time proxy on the handler module (every monotonic() call: deadline set + remaining samples), a logging BoundedSemaphore (slot acquire/release), effective socket timeout after each settimeout; production code unchanged.
Results: traced 50/50 PASS, elapsed min/median/max 1.001/1.002/1.005 s; 0 late read starts (read entry at/after the real deadline = first handler monotonic + 1.0 s); max slot hold 1.005 s; plain pytest 20/20 PASS.
Interpretation for Council: the run-7 overrun (10.876 s under heavy host contention on 12-04) did not recur on an idle host with the same tree and synthetic guest load.
