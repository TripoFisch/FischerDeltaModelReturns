"""Report all legal held and regional scores with unchanged observation positions."""
import json,sys
import numpy as np

from tp_pair import ARMS
import tp_matched as matches
import tp_terminal as trial
import tp_operator as op
from marsh import MC,HERE,CASES,clock,sha,save
from node197_geometry import normalize


def case(c):
    t,y,hold,obs=trial.observations(c)
    start,end=clock(c)
    rows={}
    inputs={}
    record={}
    with np.load(op.PRIOR/(c+"-observed.npz")) as q:
        np.testing.assert_array_equal(q["t"],t)
        actual=q["actual"]
        held=q["hold"]
        labels=q["names"].tolist()
    arms=("tjbase",*ARMS)
    for a in arms:
        v,r,b=matches.record(c,a)
        np.testing.assert_array_equal(t,v["t"])
        inputs[a]=b
        if a in ARMS:
            f=HERE/(c+"-"+a+"-allocation.json")
            check=json.loads(f.read_bytes())
            assert check["new"]==b and check["previous"]==inputs["tjbase"]
            inputs[a+"_supply"]=sha(f)
        z=v["p"]
        h=v["y"]
        ix=r["target"]
        np.testing.assert_array_equal(h[:,ix],z[:,0])
        assert labels[ix]==op.ci.TP
        rows[a]=h
        record[a]=z
    comparison={}
    for pos,j in (("legacy",0),("platform",1)):
        before=record["tjbase"][:,j]
        group=comparison[pos]={}
        for a in arms:
            group[a]=trial.paired(t,y,before,record[a][:,j],hold)
    bands={}
    h=(t-start)/3600.
    for key,(lo,hi) in op.WINDOWS.items():
        window=(h>lo)&(h<=hi)
        scores=bands[key]={}
        for col,k in enumerate(labels):
            legal=window&np.isfinite(actual[:,col])
            if legal.sum()<24:continue
            s=actual[legal,col]
            result=scores[k]={a:op.rmse(arr[legal,col]-s) for a,arr in rows.items()}
            if np.isfinite(held[col]):result["hold"]=op.rmse(held[col]-s)
    return dict(inputs=inputs,supplemental=c=="nov19",observation=obs,
            local=comparison,regional=bands)


def main(label,dates):
    data={c:case(c) for c in dates}
    primary=[c for c in dates if c!="nov19"]
    arms=("tjbase",*ARMS)
    out={}
    regional=[row for f in data.values() for row in f["regional"]["whole"].values()]
    for k in arms:
        r=out[k]=dict(n=len(regional),mean=np.mean([q[k] for q in regional]),
                  hold=sum("hold" in q for q in regional),
                  beats=sum("hold" in q and q[k]<q["hold"] for q in regional),
                  veto=[[c,b,z,v[k]/v["tjbase"]-1.] for c,q in data.items()
                        for b,f in q["regional"].items() for z,v in f.items() if v[k]>1.05*v["tjbase"]])
        for pos in ("legacy","platform"):
            y={c:q["local"][pos][k] for c,q in data.items()}
            whole={c:q["whole"] for c,q in y.items()}
            rows=[whole[c] for c in primary]
            r[pos]=dict(n=len(rows),mean=np.mean([x["rmse"] for x in rows]),
                      wins=sum(x["rmse"]<x["original"] for x in rows),
                      loss=[[c,b,v["rmse"]/v["original"]-1.] for c,q in y.items() for b,v in q.items()
                            if v["rmse"]>1.05*v["original"]],
                      individual={c:q["rmse"] for c,q in whole.items()})
        print(k,r["mean"],r["beats"],r["legacy"]["mean"],r["legacy"]["wins"],len(r["veto"]),flush=True)
    save(label+"-scores.json",normalize(data))
    save(label+"-summary.json",normalize(dict(summary=out,scores=sha(HERE/(label+"-scores.json")))))


if __name__=="__main__":main(sys.argv[1],sys.argv[2:])
