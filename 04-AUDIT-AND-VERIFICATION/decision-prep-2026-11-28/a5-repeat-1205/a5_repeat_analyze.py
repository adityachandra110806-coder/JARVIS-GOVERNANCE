import json,sys,statistics
rows=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8") if l.strip()]
ok=[r for r in rows if "harness_error" not in r]
el=[r["elapsed"] for r in ok]
print("traced",len(rows),"pass",sum(r["pass_all"] for r in ok),"min/med/max %.3f/%.3f/%.3f"%(min(el),statistics.median(el),max(el)))
late=0; maxhold=0
for r in ok:
    mono=[m[0] for m in r["handler_monotonic"]]
    D=mono[0]+1.0 if mono else None
    reads=[e for e in r["events"] if e["ev"]=="read1_enter"]
    if D and any(e["t"]>=D for e in reads): late+=1
    acq=[s for s in r["slot_events"] if s[0]=="acquire" and s[2]]; rel=[s for s in r["slot_events"] if s[0]=="release"]
    if acq and rel: maxhold=max(maxhold,rel[-1][1]-acq[0][1])
    if not r["pass_all"]:
        print("FAIL run",r["run"],"elapsed %.3f"%r["elapsed"],"D-start %.3f"%(D-r["started"]),"slot hold %.3f"%(rel[-1][1]-acq[0][1] if acq and rel else -1),[(round(e["t"]-r["started"],3),e["ev"],e.get("nbytes",e.get("exc",e.get("value","")))) for e in r["events"]][-6:])
print("late read starts",late,"max slot hold %.3f"%maxhold)
