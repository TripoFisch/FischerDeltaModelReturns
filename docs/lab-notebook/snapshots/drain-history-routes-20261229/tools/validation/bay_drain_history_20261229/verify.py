"""Check the small ledgers, budget thresholds and end-to-end comparisons."""
from statistics import mean
from review import HERE, OLD, CASES, SOURCES, read, receipt, store, loads
import identity
import os
import sys

ARRIVALS="bacon middle grant discovery other".split()
FOCUS="OBI MDM DGL GLE GLC TPP OH4 SRH".split()
VAL=OLD.parent
REF=VAL/"bay_supply_origin_20261229"


def archive():
    prior=read(REF/"loading-records.json")
    records=read(HERE/"load-records.json")
    assert set(records)==set(CASES)
    audits={}
    for c,parts in records.items():
        assert len(parts)==4
        tests={}
        for k,x in parts.items():
            assert x["residual"]<1e-6
            assert all(x[v]==prior[c]["control"][v] for v in ["base","water","times","observed"])
            if k=="control":
                assert x["run"]==x["base"]
                continue
            q=x["chemistry"]
            if k=="budget":assert q["max_step_fraction"]<1.e-12
            assert all(len(s["years"])>=4 and max(s["years"])<=2004 for s in q["inputs"].values())
            tests[k]=dict(ports=len(q["inputs"]),volume=q["selected_volume"]/q["all_drains_volume"],
                          max_step_fraction=q["max_step_fraction"],change_fraction=q["change_fraction"])
        audits[c]=tests
    store("chemistry-audit",audits)


def routes(make):
    rec=read(HERE/"route-records.json")
    before=read(REF/"loading-records.json")
    geom=({c:read(HERE/(c+"-paths.json")) for c in rec} if make else read(HERE/"geography.json"))
    if make:store("geography",geom)
    complete={};missing={}
    for c,r in rec.items():
        parts=geom[c]["parts"]
        assert 197 in geom[c]["pool_nodes"]
        for k,x in r.items():
            assert all(x[j]==before[c]["control"][j] for j in ["water","base","times","observed"])
            if k=="all":assert x["run"]==before[c]["drains"]["run"]
            if k in ARRIVALS:
                assert x["ports"]==sum(z["label"]==k for z in parts.values())
        if len(r)!=7:
            missing[c]=sorted(set(ARRIVALS+["all","control"])-set(r))
            continue
        assert abs(sum(r[k]["drained_m3"] for k in ARRIVALS)-r["all"]["drained_m3"])<1e-4
        block=complete[c]={}
        for s in FOCUS+["pool"]:
            if s!="pool" and r["control"]["bands"]["whole"][s]["n"]<24:continue
            d=block[s]={}
            for k in ARRIVALS+["all"]:
                if s=="pool":
                    d[k]=r[k]["pool"]["mean"]-r["control"]["pool"]["mean"]
                else:d[k]=r[k]["bands"]["whole"][s]["shift"]
            d["gap"]=d["all"]-sum(d[k] for k in ARRIVALS)
    assert complete
    summary={}
    for s in FOCUS+["pool"]:
        sample=[d[s] for d in complete.values() if s in d]
        if not sample:continue
        summary[s]={k:mean(d[k] for d in sample) for k in ARRIVALS+["all"]}
        summary[s].update(n=len(sample),max_gap=max(abs(d["gap"]) for d in sample))
    pop=next(iter(rec.values()))
    branches={k:[x["node"] for x in next(iter(geom.values()))["parts"].values()
                 if x["label"]==k and "node" in x] for k in ARRIVALS if k!="other"}
    store("transfers",dict(complete=complete,missing=missing,summary=summary,nodes=branches,
          displaced=sorted(k for k,d in next(iter(geom.values()))["parts"].items() if not d.get("named",True))))
    print("complete",len(complete),"missing",missing)
    for s in ("OBI","MDM","GLE","GLC","pool"):
        print(s,[round(v,4) for v in summary[s].values()])


def history(make):
    records="history-inputs"
    if make:
        files=sorted(p for p in HERE.glob("*.json") if any(k in p.stem for k in
                     ("-early-","-linked-","august-check","handoff-","-past-")))
        store(records,{p.stem:read(p) for p in files})
    d=read(HERE/(records+".json"))
    controls=read(REF/"water-records.json")
    tested={}; alarms=[]; steps={}
    for k,r in d.items():
        if "-linked-" in k:
            c=r["later"]
            assert r["times"]==controls[c]["incoming"]["times"]
            assert r["start"]==r["issue"]-7*86400
            first=d[c+"-early-"+r["tag"]]
            assert r["start"]==first["end"] and first["start"]==first["end"]-7*86400
            assert abs(r["budget"]["mass_start"]-first["budget"]["mass_end"]*(1+r["change"]))<1.e-4
            ok=r["residual"]<1e-6 and r["minimum"]>=0 and first["residual"]<1e-6
            assert ok==r["accepted"]
            if not ok:alarms.append(k)
            tested[k]=dict(accepted=ok,relative=r["residual"],mismatch=r["mismatch"],change=r["change"])
            if r["arm"]=="empty":assert r["maximum"]==0
        if k.startswith("handoff-"):
            assert r["times"]==controls[r.get("case","nov02")]["incoming"]["times"]
            for budget,e in zip((r["overlap"],r["last"]),r["errors"],strict=True):
                scale=max(1,budget["in"],budget["mass_start"])
                assert abs(e-abs(budget["unaccounted"])/scale)<1.e-15
            rates={}
            if r["passed"]:
                for s in FOCUS:
                    j=r["columns"].index(s)
                    rates[s]={b:v["mean"][j] for b,v in r["scores"].items()}
                    assert all([v["n"]==controls[r.get("case","nov02")]["incoming"]["scores"][b]["readings"]
                                for b,v in r["scores"].items()])
            steps[k]={a:r[a] for a in ("passed","errors","discard","flow_mismatch")}
            steps[k]["means"]=rates
    store("age-audit",dict(links=tested,failures=alarms,overlaps=steps))
    print("older",len(tested),len(alarms),"handoffs",list(steps))


def run():
    make="--public" not in sys.argv
    if make:assert "--assemble" in sys.argv
    checks=[]
    if "chemistry" in sys.argv:
        loads("load",SOURCES)
        archive()
        checks.extend(["load-records","load-summary","chemistry-audit"])
    if "history" in sys.argv:
        identity.main()
        history(make)
        checks.extend(["ownership","history-inputs","age-audit"])
    if "routes" in sys.argv:
        loads("route",ARRIVALS+["all"])
        routes(make)
        checks.extend(["route-records","route-summary","geography","transfers"])
    scripts=["identity.py","chemistry.py","bridge.py","attention.py","handoff.py","review.py","routes.py","verify.py"]
    inputs=[REF/x for x in ["source_tag.py","water-records.json","loading-records.json","receipts.json"]]
    inputs.extend([VAL/"land_drains/stations.json",VAL/"land_drains/measured.csv",
                   identity.UNITS,OLD/"discovery-transfer-regional.json",OLD/"discovery-transfer-competitor.json"])
    hashes=dict(results={n:receipt(HERE/(n+".json")) for n in checks},
                scripts={n:receipt(HERE/n) for n in scripts},
                inputs={str(p.relative_to(VAL.parents[1]).as_posix()):receipt(p) for p in inputs})
    if make:store("receipts",hashes)
    else:
        assert hashes==read(HERE/"receipts.json")
        print("matched",len(checks))


if __name__=="__main__":run()
