"""A frozen local residual challenged outside the five original stations."""
import hashlib
import json
import math

from inlet_inputs import CASES,HERE,PRIOR,save
from inlet_salt import inputs,MODELS,regional,competitor,table,changed
from inlet_memory import forecast

RULES=("uncorrected","local","next_five","decay","all")
TRACE="14cbf1491332f3158a578fe1e10114f022df809704315f9c1b0581be2f3b339f"


def main():
    data,near,exclude,_=inputs()
    raw=(PRIOR/"oct03-oopen-trace.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==TRACE
    paths=json.loads(raw)["opening"]["distances"]
    distances={k:v["distance"] for k,v in paths.items() if v["distance"] is not None and math.isfinite(v["distance"])}
    order=sorted(distances,key=distances.get)
    assert set(order[:5])==near
    next_five=set(order[5:10])
    names=set(data["aug19"]["whole"])
    radius=max(distances[k] for k in near)
    assert radius>0. and all(set(g["whole"])==names for g in data.values())
    groups=dict(next_five=next_five,outer=names-near,remote=names-near-next_five,held_outer=exclude-near)
    inputs_by_case={}
    for c in CASES:
        past={t:data[t] for t in CASES[:CASES.index(c)]}
        rules=forecast(c,past,near,exclude)
        row=inputs_by_case[c]=dict(adjustments={})
        for m in MODELS:
            offset=rules["stations"].get(m,{}).get("offsets",{}).get("intersection",0.)
            slots=row["adjustments"][m]={}
            for s in sorted(names):
                decay=math.exp(-max(0.,distances[s]-radius)/radius) if s in distances else 0.
                slots[s]=dict(local=offset if s in near else 0.,
                    next_five=offset if s in near or s in next_five else 0.,
                    decay=offset*decay,all=offset)
    save("route-test",dict(original=TRACE,distance_m=distances,missing=sorted(names-set(distances)),
         radius_m=radius,groups={k:sorted(v) for k,v in groups.items()},choices=inputs_by_case))
    reg=regional(data,inputs_by_case,near,exclude,RULES,"distance")
    comp=competitor(inputs_by_case,RULES,"distance")
    original=json.loads((HERE/"memory-regional.json").read_bytes())
    outcome={}
    for m in MODELS:
        local=m+"/local"
        assert reg[local]==original[m+"/intersection"]
        for rule in RULES:
            key=m+"/"+rule
            cells={}
            for c in CASES:
                a=inputs_by_case[c]["adjustments"][m]
                for s,x in data[c]["whole"].items():
                    if not x["eligible"]:continue
                    delta=a[s].get(rule,0.)
                    cells[c,s]=dict(original=x[m]["rmse"],prior=x["prior"]["rmse"],
                         hold=x["hold"]["rmse"] if x["hold"] else None,
                         score=changed(x[m],delta),offset=delta)
            scores={k:table([v for (_,s),v in cells.items() if s in region]) for k,region in groups.items()}
            outside=scores["outer"]
            base=reg[local]["whole"]["all"]
            now=reg[key]["whole"]["all"]
            losses=sum(v["all"]["veto"] for v in reg[key].values())
            paired=all(comp[key][b]["wins"]>=v["wins"] and comp[key][b]["mean"]<=v["mean"]+1.e-9
                         for ref in (local,m+"/uncorrected") for b,v in comp[ref].items())
            qualified=(2*outside["gains"]>outside["applied"] and losses==0 and paired
                     and now["beats"]>=base["beats"] and now["score"]<base["score"])
            outcome[key]=dict(groups=scores,overall=now,losses=losses,qual=comp[key]["whole"]["mean"],
                  wins=comp[key]["whole"]["wins"],paired_safe=paired,passes=qualified)
            print(key,round(outside["score"],2),outside["gains"],outside["applied"],
                losses,now["beats"],comp[key]["whole"]["wins"],qualified)
    save("distance-decision",outcome)


if __name__=="__main__":
    main()
