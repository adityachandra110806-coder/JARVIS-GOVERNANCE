"""Summarise the A5 trace (Council COUNCIL-f092-a5-diagnosis-1204-r1b). Run: python -I a5_analyze.py <dir>."""
import glob, json, os, re, statistics, sys

d = sys.argv[1]
print("| Condition / tree | traced runs | traced pass | elapsed min / median / max (s) | runs > 1.2 s | runs < 1.0 s | late read start (read1 entered after deadline) | plain pytest pass |")
print("|---|---|---|---|---|---|---|---|")
detail = []
for cond in ("quiet", "loaded"):
    for tree in ("t-aec1c87", "t-b04d8be", "t-f107"):
        rows = [json.loads(l) for l in open(os.path.join(d, f"trace-{cond}-{tree}.jsonl"), encoding="utf-8") if l.strip()]
        ok = [r for r in rows if "harness_error" not in r]
        el = [r["elapsed"] for r in ok]
        over = [r for r in ok if r["elapsed"] > 1.2]
        under = [r for r in ok if r["elapsed"] < 1.0]
        late = 0
        for r in ok:
            dl = r.get("deadline_est")
            if dl is None:
                continue
            for e in r["events"]:
                if e["ev"] == "read1_enter" and e["t"] >= dl:
                    late += 1
                    break
        for r in over + under + [r for r in ok if not r["pass_all"] and r not in over and r not in under]:
            ev = r["events"]
            reads = [(round(e["t"] - r["started"], 3), e["ev"], e.get("nbytes", e.get("exc", e.get("value", "")))) for e in ev]
            detail.append((cond, tree, r["run"], round(r["elapsed"], 3), r["consumed"], r["timed_out"], r.get("send_error"), r.get("receive_error"),
                           round((r["deadline_est"] or 0) - r["started"], 3), reads[-6:]))
        plain = open(os.path.join(d, f"plain-{cond}-{tree}.txt"), encoding="utf-8").read().splitlines()
        ppass = sum(1 for p in plain if "rc=0" in p)
        print(f"| {cond} / {tree} | {len(rows)} | {sum(r['pass_all'] for r in ok)} | "
              f"{min(el):.3f} / {statistics.median(el):.3f} / {max(el):.3f} | {len(over)} | {len(under)} | {late} | {ppass}/{len(plain)} |")
print()
print("Non-passing traced runs (times relative to record.started; deadline_est = first budget settimeout time + value):")
for x in detail:
    print(x)
