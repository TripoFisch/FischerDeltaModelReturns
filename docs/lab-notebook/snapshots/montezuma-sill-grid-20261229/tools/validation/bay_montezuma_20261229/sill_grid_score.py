"""Report all admitted and failed Dutch grid cases, including symmetry checks."""
import json
import sys
import numpy as np
from sill_grid import FOLDER,OPTIONS,OBS,DATA,sha
from marsh import HERE,save

NAMES=("reference","center","design")
CONTROL=("A1","D1","B2")


def one(case,tag):
    a=json.loads((FOLDER/(case+"-"+tag+".json")).read_bytes())
    assert a["case"]==case and a["tag"]==tag and a["source"]==sha(DATA)
    return a


def guards():
    out={}
    for c in ("B1","B2"):
        still=one(c,"sample")
        mirror=one(c,"mirror")
        base=one(c,"reference")
        row=out[c]=dict(still=still,mirror=mirror,reflection=False)
        if still["status"]=="quiet" and base["status"]==mirror["status"]=="steady":
            shift=abs(base["share"]-mirror["share"])*100
            height=abs(base["mean_approach"]-mirror["mean_approach"])*1000
            row.update(share=shift,head=height,reflection=shift<.05 and height<.05)
    return out


def review(tag):
    rows={c:one(c,tag) for c in OBS}
    passed={c:r for c,r in rows.items() if r["status"]=="steady" and r["level_ok"] and r["regime"]}
    if any("share" not in r for r in rows.values()):
        return dict(rows=rows,valid=list(passed),passes=False,matched=False)
    baseline=json.loads((HERE/"sill-pressure.json").read_bytes())["records"]["reference"]
    def subset(p):
        group=[v for c,v in rows.items() if c.endswith(p)]
        return dict(accepted=sum(v["in_span"] for v in group),points=np.mean([abs(v["error_points"]) for v in group]),
                    range_points=100*np.ptp([v["share"] for v in group]),
                    offset_points=100*np.mean([abs(v["share"]-v["alternate_share"]) for v in group]))
    metrics=dict(all=subset(""),low=subset("1"),high=subset("2"))
    y={c:r["share"] for c,r in rows.items()}
    r=baseline["conveyance"]
    gain=(y["A1"]-y["D1"])/(OBS["A1"]["fraction"]-OBS["D1"]["fraction"])
    tests=dict(physical=len(passed)==8,levels=all(t["level_ok"] for t in rows.values()),
               stable=all(t["status"]=="steady" for t in rows.values()),
               all=bool(metrics["all"]["points"]<min(r["all"]["points"],baseline["direction"]["all"]["points"])),
               low=bool(metrics["low"]["points"]<r["low"]["points"]),
               stronger=all(y[z+"2"]>y[z+"1"] for z in "ABCD"),
               span=metrics["high"]["accepted"]==4,flat=bool(metrics["high"]["range_points"]<5),
               low_order=all(y["D1"]<y[z+"1"]<y["A1"] for z in "BC"),low_loss=gain>=.75)
    return dict(rows=rows,valid=list(passed),metrics=metrics,tests=tests,contrast=gain,
                passes=all(tests.values()),matched=all(tests.values()) and metrics["all"]["accepted"]==8)


def coarse():
    control=guards()
    labels={t:review(t) for t in NAMES}
    short=[one(c,"explicit") for c in CONTROL]
    evidence=dict(symmetry=control,labels=labels,explicit=short,admitted=["reference"])
    for k,r in labels.items():
        if k!="reference" and r["passes"]:
            evidence["admitted"].append(k)
        print(k,r.get("metrics"),r.get("contrast"),r["valid"],r["passes"])
    save("sill-coarse.json",evidence)


def test():
    records=json.loads((HERE/"sill-coarse.json").read_bytes())
    outcome={}
    for name in records["admitted"]:
        base=records["labels"][name]
        fine="fine" if name=="reference" else name+"_fine"
        batch={c:one(c,fine) for c in CONTROL}
        changes={k:(v["share"]-base["rows"][k]["share"])*100 for k,v in batch.items() if "share" in v}
        fits=(len(changes)==3 and all(r["status"]=="steady" and r["level_ok"] and r["regime"] for r in batch.values())
              and max(map(abs,changes.values()))<=1.)
        gates=base["passes"] and fits and all(r["reflection"] for r in records["symmetry"].values())
        print(name,"grid sensitivity",changes,fits,"admit full",gates)
        outcome[name]=dict(rows=batch,change_points=changes,converges=fits,admit_full=gates)
    save("sill-refine.json",outcome)


if __name__=="__main__":
    if sys.argv[1]=="coarse":coarse()
    elif sys.argv[1]=="refine":test()
    else:raise ValueError("coarse or refine")
