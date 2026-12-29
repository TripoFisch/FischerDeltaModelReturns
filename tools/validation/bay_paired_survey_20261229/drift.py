"""Stress the observation after launch, keeping each original forecast fixed."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from issue import samples, stamp, sealed
from seal import profile, label


def test(info,views,pred,mask,out):
    a=np.stack([y[mask] for y in views.values()])
    assert mask.sum()>=.8*14*240 and np.isfinite(a).all()
    target=label(a,.02)
    obs=np.eye(3)[target+1]
    any_change=(target!=target[0]).any(0)
    def loss(k):
        return ((pred[k][None,mask]-obs)**2).sum(2)
    for ref in ("history","spin"):
        d=loss("paired")-loss(ref)
        bounds={"best":d.min(0),"worst":d.max(0)} if len(views)>1 else {}
        for name,values in (dict(zip(views,d))|bounds).items():
            out.append(dict(**info,ref=ref,view=name,n=mask.sum(),uncertain=any_change.sum(),
                            difference=values.mean()))


def main():
    rows=[]
    proof=json.loads(Path("predictions.json").read_text())
    for record in json.loads(Path("histories.json").read_text()):
        site=record["site"]
        if site not in proof:
            continue
        meta=dict(site=site,group="bay" if site.startswith("SFB") else "external")
        issue=stamp(record["start"])+28*1440
        a=samples(record,True)
        t=a[0]
        q=sealed(site,"primary",proof)
        i=t-issue
        p=dict(paired=q["paired2"][i],history=q["history2"][i],
               spin=np.eye(3)[label(q["spin"][i,:,0],.02)+1])
        x=profile(a,"primary")[:,:,0]
        ok=np.isfinite(x).all(1)
        angles=dict(original=x,minus=profile(a,"minus")[:,:,0],plus=profile(a,"plus")[:,:,0])
        assert np.array_equal(ok,np.isfinite(np.stack(list(angles.values()))).all((0,2)))
        test(dict(**meta,kind="heading"),angles,p,ok,rows)
        if "inner" in proof[site]:
            y=profile(a,"inner")[:,:,0]
            test(dict(**meta,kind="bins"),dict(original=x,inner=y),p,ok&np.isfinite(y).all(1),rows)
        w=np.zeros_like(ok)
        w[1:-1]=ok[1:-1]&ok[:-2]&ok[2:]&(np.diff(t)[:-1]<=7)&(np.diff(t)[1:]<=7)
        test(dict(**meta,kind="time"),dict(original=x,earlier=np.roll(x,1,0),
             later=np.roll(x,-1,0)),p,w,rows)
        for day in range(14):
            test(dict(**meta,kind="omission",day=day+1),dict(original=x),p,ok&(i//1440!=day),rows)
    d=pd.DataFrame(rows)
    old=pd.read_csv("opposition.csv").query('span=="two_weeks" and view=="primary" and cm==2')
    orig=old.pivot(index="site",columns="method",values="brier")
    for ref in ("history","spin"):
        z=d.query('kind=="heading" and view=="original" and ref==@ref').set_index("site")
        np.testing.assert_allclose(z.loc[orig.index].difference,orig.paired-orig[ref],rtol=0,atol=1e-12)
    d.to_csv("observation.csv",index=False)
    print(d.query('kind!="omission"').pivot_table(index=["kind","view"],columns=["group","ref"],
                                                  values="difference").round(6))
    print(d.query('kind!="omission" and view=="original" and ref=="history"').groupby(
          ["kind","group"])[["n","uncertain"]].sum())
    print(d.query('kind=="omission"').groupby(["group","ref","day"]).difference.mean().groupby(
          ["group","ref"]).agg(["min","max"]))


if __name__=="__main__":
    main()
