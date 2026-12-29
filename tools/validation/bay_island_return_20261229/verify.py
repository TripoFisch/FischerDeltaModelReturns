"""Check the published station ledgers without the solver or its private inputs."""
from pathlib import Path
from statistics import mean
import os
import sys

HERE=Path(__file__).resolve().parent
VAL=Path(os.environ.get("VAL",HERE.parent))
PREV=VAL/"bay_drain_history_20261229"
BASE=VAL/"bay_supply_origin_20261229"
sys.path.insert(0,str(PREV))
import review as old
from field_check import main as field_check

# Use the tested regional archive comparison procedure, writing only here.
old.HERE=HERE
old.TARGET="OBI MDM SRH GLE GLC DGL OH4 TPP VCU VIC ORI WCI".split()
ARMS="first second both center envelope paired shared guard minimal area capacity store bounded observed".split()
FOCUS="OBI MDM GLE GLC DGL OH4 SRH VCU TPP".split()
read=old.read
store=old.store
digest=old.receipt


def trials():
    old.loads("trial",ARMS)
    records=read(HERE/"trial-records.json")
    original=read(BASE/"loading-records.json")
    official=read(HERE/"trial-summary.json")["methods"]
    assert set(records)==set(old.CASES)
    all_rows={}; closure=[]; report={}
    for case,runs in records.items():
        assert len(runs)==15
        base=runs["control"]
        assert all(base[k]==original[case]["control"][k] for k in ("water","times","base","observed","run"))
        assert all(v["pool"]["minimum"]>=0 and v["residual"]<1e-6 for v in runs.values())
        block=all_rows[case]={}
        for n in ARMS:
            arm=runs[n]
            site=block[n]={"pool":arm["pool"]["mean"]-base["pool"]["mean"]}
            for s in FOCUS:
                at=arm["bands"]["whole"][s]
                if at["n"]>=24:site[s]=at["shift"]
            if n in ("store","bounded","observed"):
                for z in arm["audit"]["areas"].values():
                    e=z["inflow"]-z["outflow"]-z["retained"]
                    assert abs(e)/max(z["inflow"],z["initial"]*z["volume"],1)<1e-6
            if n in ("guard","shared","minimal","area","capacity"):
                assert all(x["gap"]<1e-12 for x in arm["audit"]["areas"].values())
        for s,total in block["both"].items():
            closure.append(abs(total-block["first"][s]-block["second"][s]))
    for n in ARMS:
        sites={s:mean(v[n][s] for v in all_rows.values() if s in v[n]) for s in FOCUS+["pool"]}
        r=official[n]
        assert r["bands"]["whole"]["all"]["periods"]==233 and not r["unsupported_aligned"]
        assert all(z["periods"]==21 for z in r["aligned"].values())
        changed=set()
        overall=[]
        ratios=[]
        max_step=[]
        for case,runs in records.items():
            a=runs[n]
            if n in ARMS[:3]:continue
            for region,details in a["audit"]["areas"].items():
                if details["source"]>0:
                    ratios.append(details["delta"]/details["source"])
                for port,dx in details["ports"].items():
                    if dx["changed"]:changed.add(port)
                max_step.append(details["gap"])
            if "60_JONES_TRACT_UPPER" in a["audit"]["areas"]:
                j=a["audit"]["areas"]["60_JONES_TRACT_UPPER"]
                overall.append(dict(case=case,original=j["source"],delta=j["delta"]))
        report[n]=dict(shifts=sites,changed=sorted(changed),largest_step=max(max_step,default=None),
                       jones_loads=overall,range=[min(ratios),max(ratios)] if ratios else None)
        print(n,"MDM",round(sites["MDM"],3),"OBI",round(sites["OBI"],3),
              "pool",round(sites["pool"],3),"ports",len(changed))
    same={k:[c for c,r in records.items() if r[k]["run"]==r["shared"]["run"]] for k in ("guard","minimal","area","capacity")}
    store("response",dict(all=all_rows,max_source_gap=max(closure),methods=report,identical_to_shared=same))


def pulses(make):
    original=read(BASE/"water-records.json")
    groups=("water","ec","excess")
    if make:
        merged={}
        for case in old.CASES:
            merged[case]={}
            for k in groups:
                source=HERE/(case+"-pulse-"+k+".json")
                if source.is_file():merged[case][k]=read(source)
        store("pulse-records",merged)
    merged=read(HERE/"pulse-records.json")
    kept=[]; rejected=[]; starts={}
    for case,arms in merged.items():
        ref=original[case]["incoming"]
        ok=True
        for n in groups:
            if n not in arms:
                rejected.append([case,n,"missing"])
                ok=False
                continue
            a=arms[n]
            assert a["arm"]==n and a["case"]==case
            assert a["times"]==ref["times"] and a["issue"]==ref["issue"] and a["end"]==ref["end"]
            assert a["water"]==read(HERE/"trial-records.json")[case]["control"]["water"]
            assert a["issue"]-a["start"]==604800 and a["columns"][:-1]==ref["columns"]
            b=a["budget"]
            assert abs(a["residual"]-abs(b["unaccounted"])/max(1.,b["in"]))<1e-15
            assert (a["minimum"]>=0 and a["residual"]<1e-6)==a["accepted"]
            if not a["accepted"]:
                rejected.append([case,n,a["minimum"],a["residual"]])
                ok=False
            for period,scores in a["stats"].items():
                assert scores["n"]==ref["scores"][period]["readings"]
        if ok:
            kept.append(case)
            starts[case]={k:{p:dict(zip(arms[k]["columns"],r["values"],strict=True))
                         for p,r in arms[k]["stats"].items()} for k in groups}
    result={}
    if kept:
        for s in FOCUS+["pool"]:
            result[s]={p:{k:mean(starts[c][k][p][s] for c in kept)
                      for k in groups} for p in ("whole","day1","early","late","day14")}
    store("pulse-summary",dict(cases=kept,unsupported=rejected,summary=result))
    print("Pulse",kept,"rejected",rejected)
    for s in ("MDM","OBI"):
        if s in result:print(s,result[s]["whole"],result[s]["day14"])


def main():
    make="--assemble" in sys.argv
    assert make!=("--public" in sys.argv)
    inputs=[BASE/"source_tag.py",BASE/"loading-records.json",BASE/"water-records.json",
            BASE/"receipts.json",PREV/"ownership.json",PREV/"chemistry.py",PREV/"review.py",
            old.REG,old.QUAL,VAL/"land_drains/stations.json",VAL/"land_drains/measured.csv"]
    scripts=["verify.py","units.py","lag_store.py","limits.py","island.py","pump.py","variants.py","field_check.py","aerial.py","earlier.py"]
    region=VAL.parents[1]/"regions/sf-bay-delta"
    summary=["trial-records","trial-summary","response","field-check","support","pumps","aerial"]
    field_check()
    trials()
    if "pulses" in sys.argv:
        pulses(make)
        summary.extend(["pulse-records","pulse-summary"])
    if "units" in sys.argv:
        rows=read(HERE/"underflow.json")
        assert rows["1"]["original"]==read(HERE/"pulse-records.json")["oct18"]["ec"]["digest"]
        for record in rows.values():
            assert record["equivalent"]==(record["maximum_difference"]<1e-6 and record["relative"]<1e-6)
        summary.append("underflow")
    out=dict(region={p:digest(region/p) for p in ["land.toml","land_units.json"]},inputs={str(p.relative_to(VAL).as_posix()):digest(p) for p in inputs},
             scripts={k:digest(HERE/k) for k in scripts},
             results={k:digest(HERE/(k+".json")) for k in summary})
    if make:store("receipts",out)
    else:
        assert out==read(HERE/"receipts.json")
        print("matched",len(summary),"ledgers",len(inputs),"earlier receipts",len(scripts),"scripts")


if __name__=="__main__":main()
