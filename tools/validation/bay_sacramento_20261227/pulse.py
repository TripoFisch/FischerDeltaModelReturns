"""Assess crest sequence and volumes only across common, measured hours."""
from pathlib import Path
import json
import numpy as np

import comparison as c


def integrate(y):
    return (y[:1]*.5+y[-1:]*.5+y[1:-1].sum(axis=0,keepdims=True))[0]*3600


def evaluate():
    study=c.evaluate()
    tables={}
    for point,station in study["series"].items():
        values={row[0]:row[1:] for row in station["rows"]}
        if "zero" in station["pairing"]:
            values[0]=station["pairing"]["zero"][1:]
        tables[point]=values
    hours=sorted(set.intersection(*(set(v) for v in tables.values())))
    future=[h for h in hours if h>0]
    result=dict(n=len(future),qualified=len(future)>=48,includes_origin=0 in hours,
                columns=c.NAMES,sites=list(c.SITES),days={},hash=study["sha256"])
    result["hash"][Path(__file__).name]=c.digest(Path(__file__))
    if not result["qualified"]:
        return result
    sites=list(tables)
    def compare(t):
        return np.array([[tables[k][h] for k in sites] for h in t])
    post=compare(future)
    result["peaks"]={p:c.scores([[h,*tables[p][h]] for h in future],48) for p in sites}
    result["reaches"]={}
    for j,(a,b) in enumerate(zip(sites,sites[1:])):
        metrics={}
        for method in c.NAMES:
            up,down=[result["peaks"][k][method] for k in (a,b)]
            ok=not any(m["edge"] or m["tied"] for m in (up,down))
            metrics[method]=dict(signed_delay=down["hour"]-up["hour"],interior_unique=ok,
                                 crest_difference=down["peak"]-up["peak"])
        result["reaches"][a+"-"+b]=metrics
    result["mean_flow"]=post.mean(axis=0).tolist()
    result["net_flow"]=np.diff(post.mean(axis=0),axis=0).tolist()
    for day in range(1,1+(c.END-c.START)//c.DAY):
        ticks=list(range(24*(day-1),24*day+1))
        if not set(ticks).issubset(hours):
            result["days"][str(day)]=dict(skipped=sorted(set(ticks)-set(hours)))
            continue
        volume=integrate(compare(ticks))
        result["days"][str(day)]=dict(volume=volume.tolist(),net=np.diff(volume,axis=0).tolist(),
                                     errors=(volume-volume[:,:1]).tolist())
    return result


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
