"""Apply COUNCIL-f107-packet-disposition-1204-r1 items 2-3 to the cover and summary. Run with python -I."""
import shutil, sys

B = r"D:\jarvis-work\f107-evidence\JAVED-F107-BUNDLE-aec1c87"
E = r"D:\jarvis-work\f107-b3a-aec1c87"


def edit(path, pairs):
    t = open(path, encoding="utf-8").read()
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            sys.exit(f"{path}: expected 1, found {n}: {old[:80]!r}")
        t = t.replace(old, new)
    open(path, "w", encoding="utf-8", newline="\n").write(t)


SSDP = ("**SSDP exception (Council COUNCIL-f107-packet-disposition-1204-r1):** both Linux default-suite runs collected "
        "`capabilities/tests/test_smart_home.py::test_scan_completes_without_error_and_returns_a_list`, which attempted a real "
        "SSDP multicast send (F-140) and recorded `EPERM` under UFW; successful transmission is not established. Council accepted "
        "these runs for this internal D1 review as a one-time exception to B3-a's hermetic-suite condition at this pin; no rerun "
        "is required. A future hermetic refresh must verify the node is deselected (the #45 `live` marker, or an explicit exclusion).")

edit(f"{B}\\COVER-BRIEF.md", [
    ("The VM runs here are default-suite runs as an ordinary user (the default suite is meant to be hermetic but sent one real SSDP multicast packet, F-140, which failed under UFW);",
     "The VM runs here are default-suite runs as an ordinary user, with the disclosed SSDP exception (section 4);"),
    ("Interpreter trace (`04-evidence-b3a/trace/`):",
     SSDP + "\n\nInterpreter trace (`04-evidence-b3a/trace/`):"),
])
edit(f"{E}\\SUMMARY-aec1c87.md", [
    ("Default-suite test runs only (meant to be hermetic, but one test sends a real SSDP multicast packet, F-140, which failed under UFW on the VM); no target-host permission proof.",
     "Default-suite test runs only, with a disclosed live-network exception: on the VM one test attempted a real SSDP multicast send (F-140), recorded EPERM under UFW, and Council accepted the runs as a one-time exception (COUNCIL-f107-packet-disposition-1204-r1); no target-host permission proof."),
])
shutil.copyfile(f"{E}\\SUMMARY-aec1c87.md", f"{B}\\04-evidence-b3a\\SUMMARY-aec1c87.md")
print("cover and summary updated")
