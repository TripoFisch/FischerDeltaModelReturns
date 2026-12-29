"""Repeat established point and area comparisons including remote tracer changes."""
import inspect
import json
import sys
from unittest.mock import patch

import numpy as np
import tp_operator as op
import gate_scores as gs
from marsh import HERE,MC,CASES,save,sha,clock
from node197_geometry import normalize


def station(c,arms):
    path=gs.PRIOR/(c+"-observed.npz")
    start,end=clock(c)
    with np.load(path) as data:
        t=data["t"]
        names=data["names"].tolist()
        col=names.index(op.ci.TP)
        actual=data["actual"]
        held=data["hold"]
    hours=(t-start)/3600.
    with np.load(MC/(c+"-base.npz")) as data:reference=data["y"]
    predictions={"legacy":reference[:,col]}
    broader={"legacy":reference}
    sources={}
    for a in arms:
        key=c+"-"+a
        q=json.loads((HERE/(key+"-trace.json")).read_bytes())
        source=MC/(key+".npz")
        assert q["valid"] and q["clock"]==sha(source)
        assert q["target"]==col
        sources[a]=sha(HERE/(key+"-trace.json"))
        with np.load(source) as f:
            np.testing.assert_array_equal(f["t"],t)
            y=f["y"]
            x=f["p"]
        sampling=dict(zip(q["names"],x.T,strict=True))
        for k,v in sampling.items():
            predictions[a+"_"+k]=v
            if k in ("legacy","platform","first_cell"):
                matrix=y.copy()
                matrix[:,col]=v
                broader[a+"_"+k]=matrix
    regional={}
    for b,(lo,hi) in op.WINDOWS.items():
        ok=(hours>lo)&(hours<=hi)
        valid=np.isfinite(actual)&ok[:,None]
        n=valid.sum(axis=0)
        mask=n>=24
        def errors(y):
            diff=np.where(valid,y-actual,0.)
            raw=np.sqrt(np.sum(diff**2,axis=0)/np.maximum(n,1))
            return raw
        hold=errors(held)
        ref=errors(reference)
        paired=mask&np.isfinite(held)
        scores=regional[b]={}
        for k,y in broader.items():
            e=errors(y)
            scores[k]=dict(n=mask.sum(),hold=paired.sum(),mean=e[mask].mean(),
                hold_wins=(e[paired]<hold[paired]).sum(),
                losses={site:e[j]/max(ref[j],1.e-8)-1 for j,site in enumerate(names)
                      if mask[j] and e[j]>ref[j]*1.05})
    with patch.object(op,"split_response",lambda *a:None),patch.object(op,"profile",
              lambda *a:(predictions,sources,None)):
        detail=op.case(c)
    return dict(local=detail,regional=regional)


def report(name,dates,arms):
    runs={c:station(c,arms) for c in dates}
    selected={c:r["local"] for c,r in runs.items()}
    f=inspect.getsource(op.review)
    i=f.index("    for key in (")
    env={}
    exec(compile(f[:i]+"    return summary\n","<local-review>","exec"),vars(op),env)
    summary=env["review"](selected)
    resolution={}
    for k in summary:
        summary[k].pop("regional_mean")
        summary[k].pop("regional_wins")
    for key in runs[dates[0]]["regional"]["whole"]:
        data=[r["regional"]["whole"][key] for r in runs.values()]
        total=sum(x["n"] for x in data)
        weighted=sum(x["mean"]*x["n"] for x in data)/total
        row=summary[key]
        row.update(regional_count=total,regional_mean=weighted,
                   regional_wins=sum(x["hold_wins"] for x in data))
        print(key,round(row["mean"],2),row["wins"],row["hold"],round(weighted,4),
            len(row["loss_over_five"]),row["passes"])
    legal=[c for c,v in selected.items() if v["n"]>=24]
    for a,b in zip(arms,arms[1:]):
        eligible=resolution[a+"-"+b]={}
        for pos in ("legacy","platform","first_cell"):
            delta={}
            for c in legal:
                q=selected[c]["details"]["whole"]["values"]
                delta[c]=q[b+"_"+pos]["rmse"]/q[a+"_"+pos]["rmse"]-1
            eligible[pos]=dict(relative=delta,within=all(abs(v)<.05 for v in delta.values()))
    for a in arms:
        for d in (10,50):
            summary[a+"_platform"]["stable"+str(d)]=all(
                summary[a+"_platform"+str(d)+v]["passes"] for v in ("lo","hi"))
    save(name+"-all.json",normalize(runs))
    save(name+"-review.json",normalize(dict(details=sha(HERE/(name+"-all.json")),dates=dates,
                              supported=legal,summary=summary,transition=resolution)))


if __name__=="__main__":report(sys.argv[1],sys.argv[2].split(","),sys.argv[3:])
