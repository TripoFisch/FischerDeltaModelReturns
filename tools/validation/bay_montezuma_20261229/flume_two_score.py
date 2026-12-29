"""Join all attempted native block runs. Failed runs remain visible."""
import json
import sys
import numpy as np

from flume_two import SCHEMES, FOLDER, NAMES, SCENARIOS
from marsh import HERE,save,sha

FOLLOW=[k for k in SCENARIOS if k not in ("reference","fine")]


def read(name):
    return json.loads((HERE/name).read_bytes())


def get(c,method,key):
    f=FOLDER/(c+"-"+method+"-"+key+".json")
    r=json.loads(f.read_bytes())
    assert (r["case"],r["scheme"],r["scenario"])==(c,method,key)
    assert r["source"]==sha(HERE/"flume-sections.json")
    if key=="still":
        for name in ("stage_mm","errors_mm","missing_spread","observed_fraction","bounds","in_window","error_points"):
            r.pop(name,None)
    return r


def physical(v):
    return v.get("status")=="steady" and not v["reverse"] and v["continuity"]<1.e-6


def aggregate(records):
    vals=list(records.values())
    ok=[r for r in vals if physical(r)]
    r=dict(attempts=len(vals),valid=len(ok),all_forward=len(ok)==3,
           accepted_edges=sum(bool(v.get("edge_ok")) for v in ok),
           measured_band=sum(bool(v.get("in_window")) for v in ok))
    if len(ok)!=3:return r
    r.update(mean_points=np.mean([abs(v["error_points"]) for v in ok]),
             mean_stage=np.mean([v["stage_mm"] for v in ok]),
             worst_water_ppm=1.e6*max(v["continuity"] for v in ok))
    old=read("flume-one-summary.json")["aggregate"]["reference"]["jet"]
    r["better"]=r["mean_points"]<min(old["mean_points"],old["equal_mean_points"]) and r["mean_stage"]<old["stage_mm"]
    return r


def guard(method):
    p=get("med",method,"still")
    a=get("med",method,"reference")
    b=get("med",method,"mirror")
    result=dict(still=p,mirror=b,still_ok=False,mirror_ok=False)
    if p.get("status")=="steady":
        err=max(abs(p[key]-p["tail_levels_m"][0]) for key in ("min_m","max_m"))
        result.update(still_max_m=err,still_ok=err<=1e-8 and p["peak_balance_m3"]<1e-8)
    if all("branch" in r for r in (a,b)):
        share=abs(a["branch"]-b["branch"])*100
        mm=np.max(abs(np.array(a["profiles_mm"])-b["profiles_mm"]))
        result.update(mirror_points=share,mirror_max_mm=mm,
                 mirror_ok=bool(share<.05 and mm<.05 and a["status"]==b["status"]=="steady"))
    return result


def nominal():
    rows={}
    for method in SCHEMES:
        g=guard(method)
        fields=["reference","fine"]+(["quick"] if method=="explicit" else [])
        detailed={k:{c:get(c,method,k) for c in NAMES} for k in fields}
        metrics={key:aggregate(data) for key,data in detailed.items()}
        admission=metrics["reference"]["all_forward"]
        row=rows[method]=dict(guard=g,cases=detailed,metrics=metrics,sensitivity=admission,changes={})
        for key in fields[1:]:
            changes={c:100*(detailed[key][c]["branch"]-detailed["reference"][c]["branch"])
                     for c in NAMES if physical(detailed[key][c]) and physical(detailed["reference"][c])}
            row["changes"][key]=dict(values=changes,
                   within_limit=len(changes)==3 and max(map(abs,changes.values()))<.5)
        print(method,admission,g["still_ok"],g["mirror_ok"],[(k,x["valid"],x.get("mean_points"),x.get("mean_stage"))
                  for k,x in metrics.items()],row["changes"])
    save("flume-two-nominal.json",rows)


def review():
    decision={}
    eligible=read("flume-two-nominal.json")
    for method in SCHEMES:
        first=eligible[method]
        follow=first["sensitivity"]
        trials={k:{c:get(c,method,k) for c in NAMES} for k in FOLLOW} if follow else {}
        counts={key:aggregate(data) for key,data in trials.items()}
        def success(name):
            x={**first["metrics"],**counts}.get(name,{})
            return bool(x.get("all_forward") and x["accepted_edges"]==3 and x["better"])
        g=first["guard"]
        tests=dict(still=g["still_ok"],mirror=g["mirror_ok"],nominal=success("reference"),
                   fine=success("fine"),roughness=success("rough") and success("smooth"),
                   grid=first["changes"]["fine"]["within_limit"],
                   in_band=first["metrics"]["reference"]["measured_band"]==3)
        if method=="explicit":
            tests["short"]=success("quick") and first["changes"]["quick"]["within_limit"]
        else:
            assert "quick" not in first["metrics"]
        decision[method]=dict(cases=trials,metrics=counts,tests=tests,passed=all(tests.values()))
        print(method,tests)
    decision["qualifies"]=all(r["passed"] for r in decision.values())
    save("flume-two-review.json",decision)


if __name__=="__main__":
    if sys.argv[1]=="nominal":nominal()
    elif sys.argv[1]=="review":review()
    else:raise ValueError("choose nominal or review")
