"""Resolve git conflict hunks in one file by keeping the 'theirs' side inside each marker block only. Run with python -I."""
import sys

path = sys.argv[1]
raw = open(path, "rb").read().decode("utf-8")
nl = "\r\n" if "\r\n" in raw else "\n"
out, state, hunks = [], None, 0
for line in raw.split(nl):
    if line.startswith("<<<<<<< "):
        state, hunks = "ours", hunks + 1
        continue
    if line.startswith("=======") and state == "ours":
        state = "theirs"
        continue
    if line.startswith(">>>>>>> ") and state == "theirs":
        state = None
        continue
    if state == "ours":
        continue
    out.append(line)
if state is not None:
    sys.exit("unterminated conflict block")
open(path, "wb").write(nl.join(out).encode("utf-8"))
print("resolved hunks:", hunks)
