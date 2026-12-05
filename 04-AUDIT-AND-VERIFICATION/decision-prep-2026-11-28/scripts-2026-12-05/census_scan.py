"""Lexical census of AuditLog call sites in an extracted tree (read-only)."""
import re, sys, pathlib, collections

root = pathlib.Path(sys.argv[1])
methods = ("record_intent", "record_authorization", "record_approval", "record_outcome",
           "reconstruct_step", "reconstruct", "verify_chain", "close", "conn", "_conn", "_append")
pat_ctor = re.compile(r"\bAuditLog\s*\(")
pat_imp = re.compile(r"^\s*(from\s+core\.audit_log\s+import\s+.*|import\s+core\.audit_log.*)$")
# receivers that are AuditLog instances by construction in this repo
pat_call = re.compile(r"\b((?:self\.)?rt(?:_ref)?\.audit|runtime\.audit|self\.audit|audit|log|alog|a|al|audit_log|reopened|log2|other)\s*\.\s*(" + "|".join(methods) + r")\b")
rows = []
for p in sorted(root.rglob("*.py")):
    rel = p.relative_to(root).as_posix()
    if rel.startswith("core/audit_log.py"):
        continue
    try:
        lines = p.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        continue
    text = "\n".join(lines)
    if "AuditLog" not in text and "audit_log" not in text and ".audit." not in text and "rt.audit" not in text:
        continue
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("#"):
            continue
        if pat_imp.match(line):
            rows.append((rel, i, "import", s))
        if pat_ctor.search(line) and not s.startswith(("\"", "'")):
            rows.append((rel, i, "AuditLog()", s))
        for m in pat_call.finditer(line):
            rows.append((rel, i, m.group(2), s))

def area(rel):
    if rel.startswith("tests/") or "/tests/" in rel:
        return "test"
    return "production/harness"

print("| Area | Site | Kind | Expression |")
print("|---|---|---|---|")
for rel, i, kind, s in rows:
    s = s.replace("|", "\\|")
    if len(s) > 140:
        s = s[:137] + "..."
    print(f"| {area(rel)} | `{rel}:{i}` | {kind} | `{s}` |")
cnt = collections.Counter((area(r[0]), r[2]) for r in rows)
files = collections.Counter(area(r[0]) for r in {(r[0],) + (None,) for r in rows} for _ in [0])
print()
print("Counts by area and kind:")
print()
for (a, k), n in sorted(cnt.items()):
    print(f"- {a} / {k}: {n}")
fset = collections.defaultdict(set)
for r in rows:
    fset[area(r[0])].add(r[0])
for a, s in sorted(fset.items()):
    print(f"- distinct files ({a}): {len(s)}")
