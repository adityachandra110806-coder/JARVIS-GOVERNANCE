# F-092 A5 timing trace: results (Claude, 2026-12-04; NON-INDEPENDENT)

Authorized by Council `COUNCIL-f092-a5-diagnosis-1204-r1b` (RUN TRACE). Run on `jarvis-a5trace`, a linked clone of the official Gate B VM `jarvis-gateb2` made from an offline snapshot `pre-a5-trace-1204` (the original VM was powered off cleanly first and is untouched). Fixture diagnostics only: scratch trees under `~/a5trace`, loopback A5 test, no install, no service change. Read-only receipts at start: `/etc/jarvis/HALT` present (root, 0644), `jarvis.service` disabled and inactive.

## Inputs (receipts in `a5-trace-run.log`)
- Trees: `aec1c878fde45c68620283d60f312f44b1f5aeeb`, `b04d8be0fa7c2ced491087bcffd8b3ceeb6b8f45` (git archive, autocrlf=false), and aec1c87 + the F-107 D1 patch (sha256 `f0942f4c...5167`, copied from the earlier uncommitted scratch tree).
- In all three trees `capabilities/cross_device_sync.py` = `94c33f82...e5e7` and `tests/test_f092_unauth_drain.py` = `c8f6f955...349f` (identical).
- Guest: Ubuntu 24.04.5, kernel 6.8.0-151, 2 vCPU, Python 3.12.3, pytest 9.2.0.
- Instrumentation: `a5_trace.py` wraps only the TEST helpers (`CountingReader.read1`, `ObservedConnection.settimeout`); production handler, the 1.0 s budget and the 1.0-1.2 s bound unchanged. Plain runs: `pytest -q tests/test_f092_unauth_drain.py -k a5_slow_body`, 20 fresh processes per tree per condition.
- Conditions: quiet, then loaded (two `python3 -c 'while True: pass'` busy loops, one per vCPU).

## Results (`ANALYSIS.txt`)

| Condition / tree | traced pass | elapsed min / median / max (s) | > 1.2 s | late read start | plain pass |
|---|---|---|---|---|---|
| quiet / aec1c87 | 50/50 | 1.001 / 1.006 / 1.177 | 0 | 0 | 20/20 |
| quiet / b04d8be | 50/50 | 1.001 / 1.006 / 1.162 | 0 | 0 | 20/20 |
| quiet / aec1c87+F-107 | 50/50 | 1.001 / 1.005 / 1.079 | 0 | 0 | 20/20 |
| loaded / aec1c87 | 48/50 | 1.001 / 1.002 / (see below) | 2 | 0 | 20/20 |
| loaded / b04d8be | 50/50 | 1.001 / 1.002 / 1.023 | 0 | 0 | 20/20 |
| loaded / aec1c87+F-107 | 50/50 | 1.000 / 1.002 / 1.005 | 0 | 0 | 20/20 |

Total: 298/300 traced and 120/120 plain passed. **No traced run entered a read at or after the deadline.**

The two non-passing traced runs (loaded / aec1c87):
- **Run 12: 18,860 s.** The clone was paused by the operator (Aditya asked for a pause) for about 5.2 hours during this block. The read had entered 0.002 s after the start with a 0.998 s socket timeout and returned when the VM resumed. **Invalid sample** (guest frozen).
- **Run 7: 10.876 s.** The second read entered 0.000 s after the start with socket timeout 0.9998 s and raised `TimeoutError` only at 10.876 s. The read started well before the deadline and the timeout passed to the socket was correct; the socket wait itself returned about 9.9 s late. During this block the Windows host was also running a full pytest suite and several Codex jobs, and the guest was under the synthetic load. This is consistent with the guest not being scheduled (vCPU starvation) rather than with a late read start or a stale timeout chosen by the handler. A guest-side stall cannot be told apart from a kernel timer delay with these timestamps.
- In both, the client's later paced send hit `BrokenPipeError` (the server had already finished).

## Limits
- The quiet block started about 30 s after boot (load average 2.07 falling to 0.56).
- The loaded block straddled the operator pause and concurrent host load; run 12 is invalid and run 7 coincides with host contention.
- Slot acquisition/release and the 401-send gap are not instrumented (test-side wrapper only).
- Full-suite reruns were held (Aditya's 12-04 "no full-size VM rerun").

## Interpretation against the Council table (for Council to rule)
No late read start in 300 runs; the handler always passed the remaining budget; every overrun is a socket wait that ended long after its correct timeout during guest freeze or heavy host contention. This matches the row "overrun accounted for by scheduler delay with timely read entry", i.e. **TEST-TIMING**, with the caveat that run 7 is a single uncontrolled-contention sample.
