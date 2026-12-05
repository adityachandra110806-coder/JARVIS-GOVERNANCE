"""Append the 2026-12-05 Council A5 note to the F-092 row on #48. Run with python -I."""
import sys

path = r"D:\jarvis-work\wt-regclose\02-DOCUMENTATION\04-reports-and-reviews\FINDINGS.md"
raw = open(path, "rb").read().decode("utf-8")
nl = "\r\n" if "\r\n" in raw else "\n"
lines = raw.split(nl)
idx = [i for i, l in enumerate(lines) if l.startswith("| F-092 |")]
if len(idx) != 1:
    sys.exit(f"expected one F-092 row, found {len(idx)}")
row = lines[idx[0]]
cols = row.split("|")
if len(cols) != 7:
    sys.exit(f"unexpected column count {len(cols)}")
note = (" **Disposition note (2026-12-05):** Council COUNCIL-f092-a5-repeat-result-1205-r1 (ruled by Council, delegated by Aditya, G-3; "
        "second-person check pending, Javed): RULING INSUFFICIENT EVIDENCE; provisional TEST-TIMING retained. Final note wording: "
        "**F-092 A5 timing evidence - Low, observed, cause unresolved.** The F-107 patched Linux run failed A5 at 3.646 s with three bytes consumed. "
        "The December 4 diagnostic passed 298/299 valid traced attempts after excluding one operator-paused attempt, and 120/120 plain attempts. "
        "The remaining traced outlier took 10.876 s under concurrent host and guest load; its last observed read entered before the estimated deadline "
        "with about 1.0 s of socket timeout. The December 5 repeat on a quiet host passed 50/50 traced and 20/20 plain attempts, with zero read-wrapper "
        "entries at or after the handler deadline. The earlier overrun remains unexplained. Retain the 1.0 s drain budget and 1.0-1.2 s A5 assertion. "
        "No new finding ID; the r4 BrokenPipeError stays a separate observation under F-092 (link to the reported 2.03 s unverified). "
        "F-092 stays OPEN (official Linux Gate B PASS credited; UNC-009 open); closure still requires Javed's recorded review and the independent "
        "implementation security review, both addressing the A5 evidence.")
cols[5] = cols[5].rstrip() + note + " "
lines[idx[0]] = "|".join(cols)
open(path, "wb").write(nl.join(lines).encode("utf-8"))
print("F-092 row updated")
